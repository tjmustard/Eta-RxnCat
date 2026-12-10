"""Transition-state validation and TS thermochemistry (v0.5.0, mission §5 "Validator and TS").

``validate_transition_state`` applies TJ's A2 gate ("Q2.  A": exactly one mode below
``-imag_tol_cm1``, that mode below ``cutoff_cm1``, mass-weighted active-core kinetic-energy
fraction >= 0.60) and the measured TS identity check of mission R3 (forming-stretch overlap,
in-phase forming bonds, forming distances in a window). Connectivity is never part of it.

``ts_thermochemistry`` is the minimum path's quasi-RRHO with the one imaginary mode excluded, sigma
from the TS's bond graph and no TS degeneracy (TJ Q-TJ2 "A"). The bonds are passed in: this module
imports neither ``eta_rxncat.mapping`` nor ``eta_rxncat.orchestrator``.
"""

from collections.abc import Sequence
from typing import Any, Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray

from eta_rxncat.core import (
    BOND_MOTION_NOISE_BAND,
    BondMotion,
    BondMotionCheck,
    MolecularState,
    ThermoAnalysisOptions,
    ThermoConfig,
    ThermoResult,
    TSValidation,
    TSValidationOptions,
)
from eta_rxncat.core.ts_models import forming_window_for
from eta_rxncat.optimize.prfo_bond_motion import prfo_basis_mode
from eta_rxncat.thermo.errors import ThermoInputError
from eta_rxncat.thermo.masses import atomic_masses_amu
from eta_rxncat.thermo.modes import NormalModes, normal_modes
from eta_rxncat.thermo.rrho import _thermochemistry, capped_sigma
from eta_rxncat.thermo.symmetry import rotational_symmetry_number_from_bonds

IMAGINARY_MATCH_TOL_CM1 = 1e-6
"""Largest allowed difference between the validated and the recomputed imaginary frequency."""


class TSValidationInputError(ThermoInputError):
    """A validator input that cannot be judged (mission R16): empty sets, bad pairs, tolerances."""


def _checked_bonds(
    state: MolecularState, forming_bonds: Sequence[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Return the forming bonds as sorted ``(min, max)`` pairs, or raise TSValidationInputError."""
    if not forming_bonds:
        raise TSValidationInputError(
            "no forming bonds given; a TS cannot be validated without them"
        )
    n_atoms = len(state.symbols)
    pairs: list[tuple[int, int]] = []
    for pair in forming_bonds:
        if (
            not isinstance(pair, Sequence)
            or len(pair) != 2
            or any(isinstance(a, bool) or not isinstance(a, int) for a in pair)
        ):
            raise TSValidationInputError(f"a forming bond must be two ints, not {pair!r}")
        i, j = pair
        if not (0 <= i < n_atoms and 0 <= j < n_atoms):
            raise TSValidationInputError(f"forming bond {pair!r} out of range for {n_atoms} atoms")
        if i == j:
            raise TSValidationInputError(f"forming bond {pair!r} joins an atom to itself")
        pairs.append((min(i, j), max(i, j)))
    if len(set(pairs)) != len(pairs):
        raise TSValidationInputError(f"duplicate forming bonds in {list(forming_bonds)}")
    return sorted(pairs)


def _unit_stretch(coords: NDArray[np.float64], i: int, j: int) -> NDArray[np.float64]:
    """One pair's unit stretch, flat: -u on i and +u on j (u the unit i->j vector) / sqrt(2)."""
    u = (coords[j] - coords[i]) / np.linalg.norm(coords[j] - coords[i])
    stretch = np.zeros_like(coords)
    stretch[i] -= u
    stretch[j] += u
    flat: NDArray[np.float64] = stretch.ravel() / np.sqrt(2.0)
    return flat


def _signed_scores(
    stretches: Sequence[tuple[tuple[int, int], int, NDArray[np.float64]]],
    mode: NDArray[np.float64],
) -> tuple[list[float], float]:
    """Per declared pair ``s (d_j - d_i).u_ij / sqrt(2)``, the mode's sign fixed so they sum >= 0.

    Returns the scores (in ``stretches`` order) and their sum. The sign fix reads the whole
    declared set, never the forming pairs alone (red team M-7 iii).
    """
    scores = [sign * float(stretch @ mode) for _, sign, stretch in stretches]
    total = sum(scores)
    if total < 0.0:
        scores = [-score for score in scores]
        total = -total
    return scores, total


def bond_motion_check(
    state: MolecularState,
    hessian_hartree_per_bohr2: ArrayLike,
    modes: NormalModes,
    *,
    forming: Sequence[tuple[int, int]],
    breaking: Sequence[tuple[int, int]],
    min_overlap: float,
    min_score: float,
) -> tuple[BondMotionCheck, list[str]]:
    """G-E's measures and reasons for one validation (v0.10.5, ADR-0103).

    d is A2's mode 0, the unit Cartesian displacement of ``normal_modes`` (the validator's basis).
    Per declared pair (i, j), s = -1 forming and +1 breaking, the score is
    ``s (d_j - d_i).u_ij / sqrt(2)``, d's sign fixed so the scores sum above zero. The signed
    overlap is ``|<v, d>|`` with v the unit sum of the per-pair unit stretches times s. Recorded
    beside them, never gating: the max-normalised shares, the mass-weighted cosine, the highest
    signed overlap of a real mode and the same scores on P-RFO's basis vector.

    Returns:
        The measures and the G-E reasons, sorted (``forming_overlap_below_threshold`` among them
        when the signed overlap is below ``min_overlap``).
    """
    coords = np.asarray(state.coordinates, dtype=np.float64)
    declared = sorted(
        [(pair, -1, "forming") for pair in forming] + [(pair, +1, "breaking") for pair in breaking]
    )
    stretches = [(pair, sign, _unit_stretch(coords, *pair)) for pair, sign, _ in declared]
    signed = np.sum([sign * stretch for _, sign, stretch in stretches], axis=0)
    signed /= np.linalg.norm(signed)
    mode = np.asarray(modes.modes_cartesian[:, 0], dtype=np.float64)
    scores, total = _signed_scores(stretches, mode)
    band = BOND_MOTION_NOISE_BAND
    largest = max(abs(score) for score in scores)
    eigenvalue, basis = prfo_basis_mode(coords, hessian_hartree_per_bohr2)
    basis_scores, _ = _signed_scores(stretches, basis)
    bonds = []
    for (pair, _, kind), score, basis_score in zip(declared, scores, basis_scores, strict=True):
        direction = (
            "undetermined" if abs(score) < band else "wrong_direction" if score < 0.0 else "ok"
        )
        bonds.append(
            BondMotion(
                i=pair[0],
                j=pair[1],
                kind=kind,
                score=score,
                share=score / largest if largest > 0.0 else 0.0,
                direction=direction,
                prfo_basis_score=basis_score,
            )
        )
    reasons: set[str] = set()
    if total < band or any(b.direction == "undetermined" for b in bonds):
        reasons.add("bond_motion_undetermined")
    if any(b.direction == "wrong_direction" for b in bonds):
        reasons.add("bond_wrong_direction")
    if any(b.direction == "ok" and b.score < min_score for b in bonds):
        reasons.add("bond_score_below_threshold")
    overlap = float(abs(signed @ mode))
    if overlap < min_overlap:
        reasons.add("forming_overlap_below_threshold")
    sqrt_m = np.repeat(np.sqrt(atomic_masses_amu(state.symbols)), 3)
    weighted_mode = sqrt_m * mode
    weighted_signed = sqrt_m * signed
    cosine = float(
        abs(weighted_signed @ weighted_mode)
        / (np.linalg.norm(weighted_signed) * np.linalg.norm(weighted_mode))
    )
    others = [
        float(abs(signed @ modes.modes_cartesian[:, k]))
        for k, frequency in enumerate(modes.frequencies_cm1)
        if k > 0 and frequency > 0.0
    ]
    check = BondMotionCheck(
        min_bond_motion_score=min_score,
        noise_band=band,
        signed_overlap=overlap,
        total_score=total,
        bonds=bonds,
        mass_weighted_signed_cosine=cosine,
        max_non_reaction_signed_overlap=max(others, default=None),
        prfo_basis_signed_overlap=float(abs(signed @ basis)),
        prfo_basis_eigenvalue_hartree_per_bohr2=eigenvalue,
        passed_bool=not reasons,
    )
    return check, sorted(reasons)


def validate_transition_state(
    state: MolecularState,
    hessian_hartree_per_bohr2: ArrayLike,
    *,
    forming_bonds: Sequence[tuple[int, int]],
    options: TSValidationOptions | None = None,
    analysis: ThermoAnalysisOptions | None = None,
    breaking_bonds: Sequence[tuple[int, int]] = (),
    min_bond_motion_score: float | None = None,
) -> TSValidation:
    """Judge whether ``state`` with its Cartesian Hessian is the intended first-order saddle.

    The reaction mode is the lowest-frequency normal mode. Its kinetic-energy fraction on the
    active atoms is ``sum_{a in active} m_a |d_a|^2 / sum_a m_a |d_a|^2`` (d the unit Cartesian
    displacement of ``normal_modes``, m from ``atomic_masses_amu``). Identity (R3): the overlap
    ``|<s, d>|`` with the unit forming stretch s (for each pair, -u on i and +u on j, u the unit
    i->j vector), every ``(d_j - d_i).u_ij`` of one sign, and every forming distance in the window.

    Args:
        state: The TS geometry (Angstrom); its ``active_atom_indices`` are the active core.
        hessian_hartree_per_bohr2: Cartesian Hessian (Eh/Bohr^2), 3N x 3N; not modified.
        forming_bonds: Pairs of atoms whose bond forms or breaks.
        options: The gate's thresholds.
        analysis: Normal-mode tolerances; ``imag_tol_cm1`` must equal ``options.imag_tol_cm1``.
        breaking_bonds: Pairs whose bond breaks; read only with ``min_bond_motion_score``.
        min_bond_motion_score: G-E's least per-bond score (v0.10.5, ADR-0103). Set, the template
            opts in: ``bond_motion_check`` records the signed overlap and every declared bond's
            score, the overlap check reads the signed overlap against
            ``options.min_forming_stretch_overlap``, and G-E's reasons join the identity. The
            distance window and the in-phase check stay forming-only. ``None`` (the default)
            leaves the validation exactly as before.

    Raises:
        TSValidationInputError: An empty active set, no forming bonds, a bad pair, or
            ``options.imag_tol_cm1 != analysis.imag_tol_cm1``; under G-E, no breaking bond or one
            that is also forming.
        ThermoInputError: If the Hessian or geometry cannot be analysed.
    """
    options = options if options is not None else TSValidationOptions()
    analysis = analysis if analysis is not None else ThermoAnalysisOptions()
    active = sorted(state.active_atom_indices)
    if not active:
        raise TSValidationInputError("state.active_atom_indices is empty")
    pairs = _checked_bonds(state, forming_bonds)
    breaking: list[tuple[int, int]] = []
    if min_bond_motion_score is not None:
        if not breaking_bonds:
            raise TSValidationInputError("G-E needs breaking bonds")
        breaking = _checked_bonds(state, breaking_bonds)
        if set(breaking) & set(pairs):
            raise TSValidationInputError(
                f"pairs {sorted(set(breaking) & set(pairs))} form and break"
            )
    if options.imag_tol_cm1 != analysis.imag_tol_cm1:
        raise TSValidationInputError(
            f"options.imag_tol_cm1 {options.imag_tol_cm1} != analysis.imag_tol_cm1 "
            f"{analysis.imag_tol_cm1}: the gate and the thermochemistry must agree"
        )
    modes = normal_modes(
        state.symbols, state.coordinates, hessian_hartree_per_bohr2, analysis=analysis
    )
    coords = np.asarray(state.coordinates, dtype=np.float64)
    units = {
        (i, j): (coords[j] - coords[i]) / np.linalg.norm(coords[j] - coords[i]) for i, j in pairs
    }
    distances = {f"{i}-{j}": float(np.linalg.norm(coords[j] - coords[i])) for i, j in pairs}
    # The distance window per forming bond: the element-pair table, else the global default.
    # Only the distance check uses it; overlap, phase and mode count stay global (ADR-0077).
    windows = {
        f"{i}-{j}": forming_window_for(state.symbols[i], state.symbols[j], options)
        for i, j in pairs
    }
    window_fields: dict[str, Any] = {}
    if any(source != "default" for _, _, source in windows.values()):
        window_fields = {
            "forming_windows_angstrom": {k: (lo, hi) for k, (lo, hi, _) in windows.items()},
            "forming_window_sources": {k: source for k, (_, _, source) in windows.items()},
        }
    frequencies = modes.frequencies_cm1
    n_imaginary = sum(1 for f in frequencies if f < -options.imag_tol_cm1)

    if n_imaginary == 0:
        return TSValidation(
            n_imaginary=0,
            imaginary_frequency_cm1=None,
            active_core_ke_fraction=None,
            forming_stretch_overlap=None,
            forming_bonds_in_phase_bool=None,
            forming_distances_angstrom=distances,
            options=options,
            active_atom_indices=active,
            mode_count_passed_bool=False,
            active_core_passed_bool=False,
            identity_passed_bool=False,
            passed_bool=False,
            reasons=["no_imaginary_mode"],
            **window_fields,
        )

    reasons: list[str] = []
    nu = float(frequencies[0])
    if n_imaginary > 1:
        reasons.append("multiple_imaginary_modes")
    if not nu < options.cutoff_cm1:
        reasons.append("imaginary_above_cutoff")
    mode_count_passed = n_imaginary == 1 and nu < options.cutoff_cm1

    d = modes.modes_cartesian[:, 0].reshape(-1, 3)
    weights = atomic_masses_amu(state.symbols) * np.sum(d * d, axis=1)
    fraction = float(weights[active].sum() / weights.sum())
    active_core_passed = fraction >= options.min_active_core_ke_fraction
    if not active_core_passed:
        reasons.append("active_core_fraction_below_threshold")

    stretch = np.zeros_like(coords)
    for (i, j), u in units.items():
        stretch[i] -= u
        stretch[j] += u
    stretch /= np.linalg.norm(stretch)
    overlap = float(abs(np.sum(stretch * d)))
    components = [float((d[j] - d[i]) @ u) for (i, j), u in units.items()]
    in_phase = all(c > 0.0 for c in components) or all(c < 0.0 for c in components)
    # under a per-TS threshold, record how near any other real mode comes to it (ADR-0094)
    overlap_fields: dict[str, Any] = {}
    default_overlap = TSValidationOptions.model_fields["min_forming_stretch_overlap"].default
    if options.min_forming_stretch_overlap != default_overlap:
        others = [
            float(abs(np.sum(stretch * modes.modes_cartesian[:, k].reshape(-1, 3))))
            for k, frequency in enumerate(frequencies)
            if k > 0 and frequency > 0.0
        ]
        overlap_fields["max_non_reaction_overlap"] = max(others, default=None)
    in_window = all(windows[key][0] <= value <= windows[key][1] for key, value in distances.items())
    if min_bond_motion_score is None:
        overlap_passed = overlap >= options.min_forming_stretch_overlap
        if not overlap_passed:
            reasons.append("forming_overlap_below_threshold")
    else:  # G-E: the signed overlap and every declared bond's score (ADR-0103)
        check, motion_reasons = bond_motion_check(
            state,
            hessian_hartree_per_bohr2,
            modes,
            forming=pairs,
            breaking=breaking,
            min_overlap=options.min_forming_stretch_overlap,
            min_score=min_bond_motion_score,
        )
        overlap_fields["bond_motion"] = check
        reasons.extend(motion_reasons)
        overlap_passed = check.passed_bool
    if not in_phase:
        reasons.append("forming_bonds_out_of_phase")
    if not in_window:
        reasons.append("forming_distance_out_of_window")
    identity_passed = overlap_passed and in_phase and in_window

    passed = mode_count_passed and active_core_passed and identity_passed
    return TSValidation(
        n_imaginary=n_imaginary,
        imaginary_frequency_cm1=nu,
        active_core_ke_fraction=fraction,
        forming_stretch_overlap=overlap,
        forming_bonds_in_phase_bool=in_phase,
        forming_distances_angstrom=distances,
        options=options,
        active_atom_indices=active,
        mode_count_passed_bool=mode_count_passed,
        active_core_passed_bool=active_core_passed,
        identity_passed_bool=identity_passed,
        passed_bool=passed,
        reasons=sorted(reasons),
        **window_fields,
        **overlap_fields,
    )


def ts_thermochemistry(
    state: MolecularState,
    hessian_hartree_per_bohr2: ArrayLike,
    electronic_energy_hartree: float,
    *,
    validation: TSValidation,
    bonds: Sequence[tuple[int, int]],
    energy_source: Literal["optimization", "single_point"],
    config: ThermoConfig | None = None,
    analysis: ThermoAnalysisOptions | None = None,
) -> ThermoResult:
    """Return the quasi-RRHO thermochemistry of a validated transition state.

    The one imaginary mode is excluded (as every imaginary mode is on the minimum path), sigma
    comes from ``bonds`` (the TS's perceived bond graph), and there is no TS degeneracy.

    Args:
        state: The TS geometry (Angstrom).
        hessian_hartree_per_bohr2: Cartesian Hessian (Eh/Bohr^2), 3N x 3N; not modified.
        electronic_energy_hartree: E (Eh).
        validation: The validator's verdict on this geometry and Hessian.
        bonds: The TS's bond graph, for sigma.
        energy_source: Where E comes from.
        config: Temperature, pressure, standard state and quasi-RRHO settings.
        analysis: Mode-classification and symmetry tolerances.

    Raises:
        ThermoInputError: The validation's mode count did not pass, or the recomputed imaginary
            list is not exactly the validated frequency (within 1e-6 cm^-1).
    """
    config = config if config is not None else ThermoConfig()
    analysis = analysis if analysis is not None else ThermoAnalysisOptions()
    if not validation.mode_count_passed_bool:
        raise ThermoInputError("ts_thermochemistry needs a validation whose mode count passed")
    sigma, provisional = capped_sigma(
        lambda: rotational_symmetry_number_from_bonds(state, bonds, analysis=analysis)
    )
    result = _thermochemistry(
        state,
        hessian_hartree_per_bohr2,
        electronic_energy_hartree,
        sigma,
        sigma_provisional_reason=provisional,
        energy_source=energy_source,
        config=config,
        analysis=analysis,
    )
    imaginary = result.imaginary_frequencies_cm1
    expected = validation.imaginary_frequency_cm1
    if (
        len(imaginary) != 1
        or expected is None
        or abs(imaginary[0] - expected) > IMAGINARY_MATCH_TOL_CM1
    ):
        raise ThermoInputError(
            f"imaginary frequencies {imaginary} do not match the validated {expected} cm^-1"
        )
    return result
