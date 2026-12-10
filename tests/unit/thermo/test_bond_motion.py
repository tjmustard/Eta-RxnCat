"""G-E, the signed bond-motion TS check, on A2's mode (v0.10.5, slice 02; ADR-0103).

T1 and T2 judge the real gas-phase S_N2 saddle (Cl- + CH3Cl, charge -1) that the resolve stage
measured (PM-C1, 12-10) at UMA and GFN2, opted in at TJ's marks (S_N2 page 1A, 12-10): signed
overlap 0.85, per-bond score 0.70, noise band 0.02. T3-T5 and the sign and band checks build an
analytic Hessian whose imaginary mode is a chosen, momentum-free Cartesian displacement, so the
mode ``normal_modes`` returns is that displacement (up to its sign) and the expected scores follow
from the geometry by hand.
"""

import dataclasses
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import numpy.typing as npt
import pytest

from eta_rxncat.core import (
    BOND_MOTION_NOISE_BAND,
    TS_VALIDATION_REASONS,
    MolecularState,
    ThermoAnalysisOptions,
    TSValidation,
    TSValidationOptions,
)
from eta_rxncat.thermo import validate_transition_state
from eta_rxncat.thermo.masses import atomic_masses_amu
from eta_rxncat.thermo.modes import _rigid_basis, normal_modes
from eta_rxncat.thermo.ts import TSValidationInputError, bond_motion_check

Array = npt.NDArray[np.float64]
DATA = Path(__file__).resolve().parents[2] / "data" / "bond_motion_sn2"
FORMING = [(1, 2)]
"""C1-Cl2 forms (0-based)."""
BREAKING = [(0, 1)]
"""Cl0-C1 breaks."""
MARKED = TSValidationOptions(min_forming_stretch_overlap=0.85)
"""TJ's signed-overlap threshold for the S_N2 TS (page 1A, 12-10)."""
SCORE = 0.70
"""TJ's per-bond score for the S_N2 TS (page 1A, 12-10)."""
# PM-C1's values (resolve, 12-10; the SPEC's T1/T2), and the tolerance the SPEC gives.
PMC1 = {"uma": (0.929, 0.805), "gfn2": (0.905, 0.784)}
TOL = 1e-3


def read_xyz(path: Path, charge: int = -1) -> MolecularState:
    """An XYZ file as a singlet state with the Cl-C-Cl core active."""
    rows = [line.split() for line in path.read_text(encoding="utf-8").splitlines()[2:] if line]
    return MolecularState(
        symbols=[row[0] for row in rows],
        coordinates=[[float(v) for v in row[1:4]] for row in rows],
        charge=charge,
        spin_multiplicity=1,
        active_atom_indices=[0, 1, 2],
    )


def sn2(level: str) -> tuple[MolecularState, Array]:
    """PM-C1's saddle at ``level`` and its Cartesian Hessian (Eh/Bohr^2)."""
    state = read_xyz(DATA / level / "ts_forming_only.xyz")
    hessian = np.load(DATA / level / "ts_forming_only.hessian.npy")
    return state, hessian


def validate(
    state: MolecularState,
    hessian: Array,
    forming: Sequence[tuple[int, int]] = FORMING,
    **kwargs: object,
) -> TSValidation:
    """The validator at TJ's signed-overlap mark, with the G-E keywords given."""
    return validate_transition_state(
        state,
        hessian,
        forming_bonds=forming,
        options=MARKED,
        **kwargs,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize("level", ["uma", "gfn2"])
def test_t1_t2_the_real_sn2_saddle_passes_at_tjs_marks(level: str) -> None:
    """T1 (UMA) and T2 (GFN2): it passes; signed overlap and both scores are PM-C1's."""
    state, hessian = sn2(level)
    verdict = validate(state, hessian, breaking_bonds=BREAKING, min_bond_motion_score=SCORE)
    signed, per_bond = PMC1[level]
    motion = verdict.bond_motion
    assert motion is not None
    assert verdict.passed_bool, verdict.reasons
    assert verdict.reasons == []
    assert motion.passed_bool
    assert motion.signed_overlap == pytest.approx(signed, abs=TOL)
    assert [(b.i, b.j, b.kind) for b in motion.bonds] == [(0, 1, "breaking"), (1, 2, "forming")]
    for bond in motion.bonds:
        assert bond.score == pytest.approx(per_bond, abs=TOL)
        assert bond.direction == "ok"
    assert motion.total_score == pytest.approx(2 * per_bond, abs=2 * TOL)
    assert (motion.min_bond_motion_score, motion.noise_band) == (SCORE, BOND_MOTION_NOISE_BAND)
    # one forming bond: its per-bond score is ADR-0035's forming-only overlap, made signed
    assert verdict.forming_stretch_overlap == pytest.approx(per_bond, abs=TOL)
    assert motion.max_non_reaction_signed_overlap is not None
    assert motion.max_non_reaction_signed_overlap < 0.05  # PM-C1: 0.003 (UMA), 0.016 (GFN2)
    assert 0.0 <= motion.mass_weighted_signed_cosine <= 1.0
    assert motion.prfo_basis_eigenvalue_hartree_per_bohr2 < 0.0
    assert TSValidation.model_validate_json(verdict.model_dump_json()) == verdict


def test_the_noise_band_is_tjs_mark() -> None:
    """0.02, the per-bond score unit (S_N2 page 1A; re-measured on a GFN2 saddle, R-4)."""
    assert BOND_MOTION_NOISE_BAND == 0.02


@pytest.mark.parametrize("level", ["uma", "gfn2"])
def test_an_opted_out_validation_is_byte_unchanged(level: str) -> None:
    """Without a score the validation ignores breaking bonds and dumps no G-E field."""
    state, hessian = sn2(level)
    plain = validate(state, hessian)
    ignored = validate(state, hessian, breaking_bonds=BREAKING)
    assert plain.bond_motion is None
    assert plain.model_dump_json() == ignored.model_dump_json()
    assert "bond_motion" not in plain.model_dump()
    # the forming-only overlap alone (0.80) fails 0.85: G-E is what passes this saddle
    assert plain.reasons == ["forming_overlap_below_threshold"]


def test_g_e_needs_a_breaking_bond_that_is_not_forming() -> None:
    """A score without breaking bonds, or a pair that both forms and breaks, is an input error."""
    state, hessian = sn2("uma")
    with pytest.raises(TSValidationInputError, match="needs breaking bonds"):
        validate(state, hessian, min_bond_motion_score=SCORE)
    with pytest.raises(TSValidationInputError, match="form and break"):
        validate(state, hessian, breaking_bonds=[(1, 2)], min_bond_motion_score=SCORE)


# --- analytic modes ------------------------------------------------------------------------------


def hessian_with_mode(
    symbols: Sequence[str], coords: Array, displacement: Array, eigenvalue: float = -0.05
) -> Array:
    """A Cartesian Hessian whose one negative mode is ``displacement`` (momentum-free).

    Mass-weighted: ``eigenvalue`` on the weighted displacement, 0.5 on the rest of the vibrational
    space, 0 on the six rigid motions; then unweighted with the masses ``normal_modes`` uses.
    """
    masses = atomic_masses_amu(symbols)
    sqrt_m = np.repeat(np.sqrt(masses), 3)
    q = sqrt_m * displacement.ravel()
    q /= np.linalg.norm(q)
    rigid, _ = np.linalg.qr(_rigid_basis(coords, masses))
    assert float(np.linalg.norm(rigid.T @ q)) < 1e-6, "the displacement must be momentum-free"
    q -= rigid @ (rigid.T @ q)  # the geometry's own 1e-8 off-axis residue
    q /= np.linalg.norm(q)
    n = q.size
    weighted = eigenvalue * np.outer(q, q) + 0.5 * (np.eye(n) - rigid @ rigid.T - np.outer(q, q))
    hessian: Array = np.diag(sqrt_m) @ weighted @ np.diag(sqrt_m)
    return hessian


def sn2_axial(cl0: float, cl2: float) -> tuple[MolecularState, Array]:
    """The UMA S_N2 saddle with Cl0 and Cl2 moving ``cl0`` and ``cl2`` along z (Cl0 at +z).

    C and the three H move together, by what keeps the momentum zero. All motion is along the
    Cl-C-Cl axis, so it carries no angular momentum (the H sit symmetrically about it).
    """
    state, _ = sn2("uma")
    coords = np.asarray(state.coordinates, dtype=np.float64)
    masses = atomic_masses_amu(state.symbols)
    rest = (masses[0] * cl0 + masses[2] * cl2) / -(masses[1] + masses[3:].sum())
    displacement = np.zeros_like(coords)
    displacement[:, 2] = [cl0, rest, cl2, rest, rest, rest]
    return state, hessian_with_mode(state.symbols, coords, displacement)


def check(
    state: MolecularState,
    hessian: Array,
    *,
    forming: Sequence[tuple[int, int]] = FORMING,
    breaking: Sequence[tuple[int, int]] = BREAKING,
    flip: bool = False,
) -> tuple[dict[str, tuple[float, str]], list[str], float, float]:
    """G-E on the analytic mode: per-kind (score, direction), reasons, total and signed overlap."""
    modes = normal_modes(
        state.symbols, state.coordinates, hessian, analysis=ThermoAnalysisOptions()
    )
    assert modes.frequencies_cm1[0] < 0.0 < modes.frequencies_cm1[1]
    if flip:
        flipped = modes.modes_cartesian.copy()
        flipped[:, 0] *= -1.0
        modes = dataclasses.replace(modes, modes_cartesian=flipped)
    result, reasons = bond_motion_check(
        state,
        hessian,
        modes,
        forming=list(forming),
        breaking=list(breaking),
        min_overlap=0.85,
        min_score=SCORE,
    )
    by_pair: dict[str, tuple[float, str]] = {
        f"{b.i}-{b.j}": (b.score, b.direction) for b in result.bonds
    }
    assert result.passed_bool is (not reasons)
    return by_pair, reasons, result.total_score, result.signed_overlap


def test_the_symmetric_transfer_mode_scores_both_bonds_alike() -> None:
    """Both Cl move +z, C the other way: Cl0 leaves as Cl2 arrives, by the same amount."""
    state, hessian = sn2_axial(cl0=1.0, cl2=1.0)
    by_pair, reasons, total, _ = check(state, hessian)
    assert by_pair["0-1"][1] == by_pair["1-2"][1] == "ok"
    assert by_pair["0-1"][0] == pytest.approx(by_pair["1-2"][0], abs=1e-9)
    assert total == pytest.approx(by_pair["0-1"][0] + by_pair["1-2"][0], abs=1e-12)
    assert not set(reasons) & {"bond_motion_undetermined", "bond_wrong_direction"}


def test_t3_heterolysis_the_forming_bond_does_not_move() -> None:
    """T3 (the 12-04 H-3 case): Cl0 leaves the rigid CH3Cl; the forming score is 0: undetermined."""
    state, _ = sn2("uma")
    masses = atomic_masses_amu(state.symbols)
    rest = -masses[0] / (masses[1:].sum())  # Cl2 moves with the CH3: re-made rigid below
    coords = np.asarray(state.coordinates, dtype=np.float64)
    displacement = np.zeros_like(coords)
    displacement[:, 2] = [1.0, rest, rest, rest, rest, rest]
    hessian = hessian_with_mode(state.symbols, coords, displacement)
    by_pair, reasons, _, _ = check(state, hessian)
    assert abs(by_pair["1-2"][0]) < 1e-9
    assert by_pair["1-2"][1] == "undetermined"  # inside the band, not "ok" below the score
    assert by_pair["0-1"][1] == "ok"
    assert "bond_motion_undetermined" in reasons
    assert set(reasons) & {"bond_motion_undetermined", "bond_score_below_threshold"}


def test_t4_the_breaking_bond_shortens() -> None:
    """T4: both Cl close on C; the forming bond leads, so the breaking bond is wrong_direction."""
    state, hessian = sn2_axial(cl0=-1.0, cl2=1.2)
    by_pair, reasons, total, _ = check(state, hessian)
    assert by_pair["1-2"][1] == "ok"
    assert by_pair["0-1"][1] == "wrong_direction"
    assert by_pair["0-1"][0] < -BOND_MOTION_NOISE_BAND
    assert total > BOND_MOTION_NOISE_BAND
    assert "bond_wrong_direction" in reasons


def test_the_sign_fix_reads_the_whole_declared_set() -> None:
    """Red team M-7 iii: the breaking bond leads, so the extending forming bond is the wrong one.

    A sign fixed on the forming bond alone would call the forming bond ``ok`` and the breaking
    bond ``wrong_direction``; the whole-set fix gives the reverse.
    """
    state, hessian = sn2_axial(cl0=1.0, cl2=-0.9)  # both Cl move out; Cl0 further
    by_pair, reasons, total, _ = check(state, hessian)
    assert by_pair["0-1"][1] == "ok"
    assert by_pair["1-2"][1] == "wrong_direction"
    assert by_pair["0-1"][0] > abs(by_pair["1-2"][0])
    assert total > 0.0
    assert "bond_wrong_direction" in reasons


@pytest.mark.parametrize(("cl0", "cl2"), [(-1.0, 1.2), (1.0, -0.9), (1.0, 1.0)])
def test_the_scores_do_not_depend_on_the_modes_arbitrary_sign(cl0: float, cl2: float) -> None:
    """The mode's sign is fixed by the declared set, so a flipped eigenvector scores the same."""
    state, hessian = sn2_axial(cl0=cl0, cl2=cl2)
    assert check(state, hessian) == check(state, hessian, flip=True)


def test_a_symmetric_stretch_is_undetermined_as_a_whole() -> None:
    """Both Cl move out equally: the scores cancel, so the whole TS is undetermined."""
    state, hessian = sn2_axial(cl0=1.0, cl2=-1.0)
    by_pair, reasons, total, _ = check(state, hessian)
    assert abs(by_pair["0-1"][0]) > BOND_MOTION_NOISE_BAND  # each bond moves, beyond the band
    assert abs(total) < BOND_MOTION_NOISE_BAND
    assert "bond_motion_undetermined" in reasons


def test_t5_three_centre_reductive_elimination_is_recorded() -> None:
    """T5: C-C forms while both Pd-C break; the forming-only and signed values are recorded.

    Ni's evidence for v0.11.0; no gate is asserted beyond the record.
    """
    symbols = ["Pd", "C", "C", "P"]
    coords = np.array([[0.0, 0.0, 0.0], [1.0, 1.6, 0.0], [-1.0, 1.6, 0.0], [0.0, -2.3, 0.0]])
    masses = atomic_masses_amu(symbols)
    displacement = np.array([[0.0, 0.0, 0.0], [-1.0, 0.3, 0.0], [1.0, 0.3, 0.0], [0.0, 0.0, 0.0]])
    displacement[[0, 3], 1] = -2 * masses[1] * 0.3 / (masses[0] + masses[3])
    hessian = hessian_with_mode(symbols, coords, displacement)
    state = MolecularState(
        symbols=symbols,
        coordinates=coords.tolist(),
        charge=1,  # 72 electrons: a closed-shell cation
        spin_multiplicity=1,
        active_atom_indices=[0, 1, 2],
    )
    verdict = validate(
        state,
        hessian,
        [(1, 2)],
        breaking_bonds=[(0, 1), (0, 2)],
        min_bond_motion_score=SCORE,
    )
    motion = verdict.bond_motion
    assert motion is not None
    assert [(b.i, b.j, b.kind) for b in motion.bonds] == [
        (0, 1, "breaking"),
        (0, 2, "breaking"),
        (1, 2, "forming"),
    ]
    # the record: the forming-only and signed values side by side (Ni's evidence for v0.11.0)
    assert verdict.forming_stretch_overlap is not None
    assert 0.0 <= verdict.forming_stretch_overlap <= 1.0
    assert 0.0 <= motion.signed_overlap <= 1.0
    assert motion.bonds[0].score == pytest.approx(motion.bonds[1].score, abs=1e-9)  # mirror pair
    assert motion.bonds[2].direction == "ok"  # the two C close on each other
    assert set(verdict.reasons) <= TS_VALIDATION_REASONS
