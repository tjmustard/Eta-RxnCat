"""Transition-state contracts: the P-RFO search, its validation and the TS record (v0.5.0).

Data only: pydantic and the standard library, no numpy and no optimizer imports. A TS is its own
record (mission R1): nothing here is added to ``OptimizationResult`` or ``ConformerRecord``.
"""

import math
import re
from typing import Annotated, Any, Literal, Self

from pydantic import (
    Field,
    FiniteFloat,
    SerializerFunctionWrapHandler,
    field_validator,
    model_serializer,
    model_validator,
)

from eta_rxncat.core.models import (
    CoreModel,
    MolecularState,
    NonNegativeInt,
    PositiveFiniteFloat,
    ScalarValue,
)
from eta_rxncat.core.optimization_models import OptimizerIdentity
from eta_rxncat.core.results import HessianMethod, NonNegativeFiniteFloat
from eta_rxncat.core.thermo_models import ThermoResult

BOND_MOTION_REASONS: frozenset[str] = frozenset(
    {"bond_motion_undetermined", "bond_score_below_threshold", "bond_wrong_direction"}
)
"""The reasons G-E adds (v0.10.5, ADR-0103); only an opted-in template's validation gives one."""

BOND_MOTION_NOISE_BAND: float = 0.02
"""G-E's noise band (TJ's mark, S_N2 page 1A, 12-10; ADR-0103), a per-bond score.

A bond whose |score| lies below it is ``undetermined``, and so is a TS whose summed score does. The
unit is the per-bond score's: ``s (d_j - d_i).u_ij / sqrt(2)`` on A2's unit Cartesian mode. It was
re-measured on a non-symmetric GFN2 saddle before it was built on (mission R-4: the largest score
difference between 0.005 and 0.010 Bohr FD Hessians, times 10, is 0.016). It changes only by TJ's
mark, through a new ADR.
"""

TS_VALIDATION_REASONS: frozenset[str] = frozenset(
    {
        *BOND_MOTION_REASONS,
        "active_core_fraction_below_threshold",
        "forming_bonds_out_of_phase",
        "forming_distance_out_of_window",
        "forming_overlap_below_threshold",
        "imaginary_above_cutoff",
        "multiple_imaginary_modes",
        "no_imaginary_mode",
    }
)
"""Every reason a ``TSValidation`` may give for failing."""

UnitInterval = Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
"""A finite float in [0, 1]."""

_PAIR_KEY = re.compile(r"^(0|[1-9][0-9]*)-(0|[1-9][0-9]*)$")


def _strictly_true(value: object) -> object:
    # Literal[True] alone accepts 1 and 1.0 (they compare equal to True).
    if value is not True:
        raise ValueError(f"converged must be True, not {value!r}")
    return value


def _check_sorted_unique(name: str, values: list[int]) -> None:
    """Raise unless ``values`` is strictly ascending (sorted, no duplicates)."""
    if any(a >= b for a, b in zip(values, values[1:], strict=False)):
        raise ValueError(f"{name} must be sorted and unique, got {values}")


class FormingBond(CoreModel):
    """A pair of atoms whose bond forms or breaks along the reaction (0-based, ``i < j``).

    Attributes:
        i: The lower atom index.
        j: The higher atom index.
    """

    i: NonNegativeInt
    j: NonNegativeInt

    @model_validator(mode="after")
    def _check_order(self) -> Self:
        if self.i >= self.j:
            raise ValueError(f"forming bond needs i < j, got i={self.i}, j={self.j}")
        return self


class TSStep(CoreModel):
    """One P-RFO iteration, accepted or rejected.

    Attributes:
        step: The step label, 0-based and equal to its position in the history.
        accepted_bool: Whether the step was accepted.
        energy_hartree: Energy at the step's geometry (Eh).
        max_gradient_hartree_per_bohr: Largest gradient component (Eh/Bohr).
        trust_radius_bohr: Trust radius in force for the step (Bohr).
        followed_eigenvalue_hartree_per_bohr2: Eigenvalue of the followed mode (Eh/Bohr^2).
        mode_overlap: |overlap| of the followed mode with the previous one, in [0, 1]; ``None``
            at step 0.
        hessian_source: Whether the step's Hessian was exact or a Bofill update.
        ratio: Actual over predicted energy change; ``None`` when not computed.
        coordinates_angstrom: The step's geometry (v0.7.0); ``None`` when not captured, and then
            left out of the serialised form.
    """

    step: NonNegativeInt
    accepted_bool: bool
    energy_hartree: FiniteFloat
    max_gradient_hartree_per_bohr: NonNegativeFiniteFloat
    trust_radius_bohr: PositiveFiniteFloat
    followed_eigenvalue_hartree_per_bohr2: FiniteFloat
    mode_overlap: UnitInterval | None
    hessian_source: Literal["exact", "bofill"]
    ratio: FiniteFloat | None
    coordinates_angstrom: list[list[FiniteFloat]] | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_coordinates(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        # A step without coordinates must serialise exactly as in v0.6.0.
        data: dict[str, Any] = handler(self)
        if self.coordinates_angstrom is None:
            data.pop("coordinates_angstrom", None)
        return data


class InitialModePick(CoreModel):
    """Which mode a search's first step followed, and why (v0.10.4, slice 15; ADR-0101).

    ``SingleNegativePRFOOptimizer`` and ``BondMotionPRFOOptimizer`` (v0.10.5, ADR-0103) record one.
    It rides in the ``ts_opt`` payload, so a cache hit reports it too.

    Attributes:
        rule: ``single_negative`` (the start had exactly one projected eigenvalue below the bar and
            it was followed), ``forming_overlap`` (the base pick was used) or
            ``signed_bond_motion`` (the best overlap with the signed reaction vector, G-E).
        n_negative: How many projected eigenvalues of the start lay below the bar.
        followed_index: Index of the followed mode among the ascending eigenvalues.
        followed_eigenvalue_hartree_per_bohr2: Its eigenvalue (Eh/Bohr^2).
        forming_overlap_followed: Its |overlap| with the projected forming stretch.
        forming_overlap_best: The largest |overlap| of any mode with that stretch, the one the
            base pick would have used; below ``min_initial_overlap`` when the base would refuse.
        forming_overlap_best_index: The mode that has it.
        signed_overlap_followed: The followed mode's |overlap| with the projected signed reaction
            vector (forming pairs contract, breaking pairs extend); set only by G-E's optimizer
            and left out of the dump while ``None``, so every v0.10.4 pick keeps its bytes.
        signed_overlap_best: The largest such overlap; set with the field above.
        signed_overlap_best_index: The mode that has it; set with the field above.
    """

    rule: Literal["single_negative", "forming_overlap", "signed_bond_motion"]
    n_negative: NonNegativeInt
    followed_index: NonNegativeInt
    followed_eigenvalue_hartree_per_bohr2: FiniteFloat
    forming_overlap_followed: NonNegativeFiniteFloat
    forming_overlap_best: NonNegativeFiniteFloat
    forming_overlap_best_index: NonNegativeInt
    signed_overlap_followed: NonNegativeFiniteFloat | None = None
    signed_overlap_best: NonNegativeFiniteFloat | None = None
    signed_overlap_best_index: NonNegativeInt | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_signed(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("signed_overlap_followed", "signed_overlap_best", "signed_overlap_best_index"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data

    @model_validator(mode="after")
    def _check_signed(self) -> Self:
        signed = (
            self.signed_overlap_followed,
            self.signed_overlap_best,
            self.signed_overlap_best_index,
        )
        if any(value is None for value in signed) and any(value is not None for value in signed):
            raise ValueError("the three signed_overlap fields are set together or not at all")
        if self.rule == "signed_bond_motion" and self.signed_overlap_best is None:
            raise ValueError("a signed_bond_motion pick records its signed overlaps")
        return self


class TSSearchResult(CoreModel):
    """A converged transition-state search; a failed search raises instead of returning.

    ``history`` is diagnostic and never compared between runs (mission R20). The followed
    eigenvalue is recorded, not judged: whether the result is a first-order saddle is decided by
    ``TSValidation`` from the final Hessian.

    Attributes:
        final_state: The saddle-point structure.
        final_energy_hartree: Energy of ``final_state`` (Eh).
        converged: Always ``True``.
        n_steps: Iterations taken.
        n_gradient_calls: Engine gradient evaluations.
        n_hessian_calls: Engine Hessian evaluations.
        n_hessian_refreshes: Exact Hessian refreshes after the first.
        n_rejected_steps: Steps rejected by the trust-region test.
        hessian_method: How the engine computed its Hessians.
        followed_eigenvalue_hartree_per_bohr2: Followed-mode eigenvalue at the end (Eh/Bohr^2).
        final_max_gradient_hartree_per_bohr: Largest gradient component at the end (Eh/Bohr).
        final_rms_gradient_hartree_per_bohr: RMS gradient at the end (Eh/Bohr).
        final_rigid_gradient_norm_hartree_per_bohr: Norm of the gradient's rigid-motion part at
            the end (Eh/Bohr).
        forming_bonds: The followed bonds, sorted by ``(i, j)``, unique, in range.
        optimizer: The optimizer name and version.
        options: The resolved optimizer options.
        history: Every step in order; ``history[k].step == k``. Never compared.
        initial_mode: The first step's pick, set only by ``SingleNegativePRFOOptimizer`` (v0.10.4);
            left out of the serialised form while ``None``, so every existing record keeps its
            bytes.
    """

    final_state: MolecularState
    final_energy_hartree: FiniteFloat
    converged: Literal[True]
    n_steps: NonNegativeInt
    n_gradient_calls: NonNegativeInt
    n_hessian_calls: NonNegativeInt
    n_hessian_refreshes: NonNegativeInt
    n_rejected_steps: NonNegativeInt
    hessian_method: HessianMethod
    followed_eigenvalue_hartree_per_bohr2: FiniteFloat
    final_max_gradient_hartree_per_bohr: NonNegativeFiniteFloat
    final_rms_gradient_hartree_per_bohr: NonNegativeFiniteFloat
    final_rigid_gradient_norm_hartree_per_bohr: NonNegativeFiniteFloat
    forming_bonds: list[FormingBond]
    optimizer: OptimizerIdentity
    options: dict[str, ScalarValue]
    history: list[TSStep]
    initial_mode: InitialModePick | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_initial_mode(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.initial_mode is None:
            data.pop("initial_mode", None)
        return data

    @field_validator("converged", mode="before")
    @classmethod
    def _strict_converged(cls, value: object) -> object:
        return _strictly_true(value)

    @model_validator(mode="after")
    def _check_search(self) -> Self:
        pairs = [(bond.i, bond.j) for bond in self.forming_bonds]
        if any(a >= b for a, b in zip(pairs, pairs[1:], strict=False)):
            raise ValueError(f"forming_bonds must be sorted by (i, j) and unique, got {pairs}")
        n_atoms = len(self.final_state.symbols)
        out_of_range = [pair for pair in pairs if pair[1] >= n_atoms]
        if out_of_range:
            raise ValueError(f"forming_bonds {out_of_range} out of range for {n_atoms} atoms")
        misplaced = [k for k, step in enumerate(self.history) if step.step != k]
        if misplaced:
            raise ValueError(f"history positions {misplaced} do not match their step labels")
        return self


class TSValidationOptions(CoreModel):
    """Thresholds of the transition-state validator.

    The mode-count and active-core numbers are TJ's A2 ("Q2.  A"); the identity numbers are the
    measured checks of mission R3.

    Attributes:
        imag_tol_cm1: Frequencies below ``-imag_tol_cm1`` count as imaginary modes.
        cutoff_cm1: The one imaginary mode must lie below this frequency.
        min_active_core_ke_fraction: Least kinetic-energy fraction of the imaginary mode on the
            active atoms, in (0, 1].
        min_forming_stretch_overlap: Least overlap of the imaginary mode with the forming-bond
            stretch, in (0, 1].
        forming_distance_min_angstrom: Shortest allowed forming-bond distance (Angstrom), for a
            pair without an entry in ``FORMING_DISTANCE_WINDOWS_ANGSTROM`` (C-C, for one).
        forming_distance_max_angstrom: Longest allowed forming-bond distance (Angstrom), for the
            same pairs.
    """

    imag_tol_cm1: PositiveFiniteFloat = 20.0
    cutoff_cm1: FiniteFloat = -50.0
    min_active_core_ke_fraction: FiniteFloat = 0.60
    min_forming_stretch_overlap: FiniteFloat = 0.50
    forming_distance_min_angstrom: PositiveFiniteFloat = 1.90
    forming_distance_max_angstrom: PositiveFiniteFloat = 2.90

    @model_validator(mode="after")
    def _check_thresholds(self) -> Self:
        if not self.cutoff_cm1 < -self.imag_tol_cm1:
            raise ValueError(
                f"cutoff_cm1 {self.cutoff_cm1} must be below -imag_tol_cm1 ({-self.imag_tol_cm1})"
            )
        for name in ("min_active_core_ke_fraction", "min_forming_stretch_overlap"):
            value = getattr(self, name)
            if not 0.0 < value <= 1.0:
                raise ValueError(f"{name} {value} must be in (0, 1]")
        if not self.forming_distance_min_angstrom < self.forming_distance_max_angstrom:
            raise ValueError(
                f"forming_distance_min_angstrom {self.forming_distance_min_angstrom} must be below "
                f"forming_distance_max_angstrom {self.forming_distance_max_angstrom}"
            )
        return self


FORMING_DISTANCE_WINDOWS_ANGSTROM: dict[tuple[str, str], tuple[float, float]] = {
    # C-N and C-O: the measured Tier 5 forming bonds are 1.68-1.83 Angstrom, below the global
    # 1.90 Angstrom minimum (ADR-0077, TJ Tier 5 Decision 2 "A: Default per element pair").
    # PENDING TJ CONFIRMATION of these two values; do not drop this marker until it is recorded.
    ("C", "N"): (1.55, 2.55),
    ("C", "O"): (1.55, 2.55),
    # H-C, for every forming H-C bond. 1.9 is TJ's value (TJ Q-HC1 A), ADR-0086 (amends ADR-0077).
    # 1.15: TJ, 2026-12-13, ADR-0111 (amends ADR-0086), so that every reference distance clears it
    # by 0.10 Angstrom.
    ("C", "H"): (1.15, 1.9),
}
"""Forming-distance window (min, max; Angstrom) per sorted forming-bond element pair.

A pair absent here (C-C, and every X-H pair other than C-H) uses the global window of
``TSValidationOptions``. The window governs the distance check only; overlap, phase and mode
count stay global. A change needs TJ's re-approval (``tests/unit/core/test_ts_windows.py``).
"""

FORMING_WINDOW_MIN_ANGSTROM = 1.0
FORMING_WINDOW_MAX_ANGSTROM = 3.5
FORMING_WINDOW_MAX_WIDTH_ANGSTROM = 1.0


def check_forming_window_table(table: dict[tuple[str, str], tuple[float, float]]) -> None:
    """Raise ``ValueError`` unless every entry sits inside the fixed envelope.

    The envelope (min >= 1.0, max <= 3.5, max - min <= 1.0 Angstrom, all finite, keys sorted
    element pairs) stops the table drifting wide enough to accept a non-TS.
    """
    for pair, (low, high) in table.items():
        if len(pair) != 2 or list(pair) != sorted(pair):
            raise ValueError(f"forming window key {pair!r} is not a sorted element pair")
        if not (math.isfinite(low) and math.isfinite(high)):
            raise ValueError(f"forming window {pair!r} is not finite: ({low}, {high})")
        if low < FORMING_WINDOW_MIN_ANGSTROM or high > FORMING_WINDOW_MAX_ANGSTROM:
            raise ValueError(
                f"forming window {pair!r} ({low}, {high}) leaves the envelope "
                f"[{FORMING_WINDOW_MIN_ANGSTROM}, {FORMING_WINDOW_MAX_ANGSTROM}] Angstrom"
            )
        if not low < high or high - low > FORMING_WINDOW_MAX_WIDTH_ANGSTROM:
            raise ValueError(
                f"forming window {pair!r} ({low}, {high}) must have 0 < width <= "
                f"{FORMING_WINDOW_MAX_WIDTH_ANGSTROM} Angstrom"
            )


check_forming_window_table(FORMING_DISTANCE_WINDOWS_ANGSTROM)


def forming_window_for(
    symbol_i: str, symbol_j: str, options: TSValidationOptions
) -> tuple[float, float, Literal["default", "element_pair"]]:
    """Return ``(min, max, source)`` of the forming-distance window for one forming bond."""
    entry = FORMING_DISTANCE_WINDOWS_ANGSTROM.get(
        (symbol_i, symbol_j) if symbol_i <= symbol_j else (symbol_j, symbol_i)
    )
    if entry is None:
        return (
            options.forming_distance_min_angstrom,
            options.forming_distance_max_angstrom,
            "default",
        )
    return entry[0], entry[1], "element_pair"


BondDirection = Literal["ok", "wrong_direction", "undetermined"]
"""G-E's three-state direction of one declared bond against the noise band."""


class BondMotion(CoreModel):
    """One declared bond's motion along the imaginary mode (v0.10.5, G-E, ADR-0103).

    Attributes:
        i: The lower atom index.
        j: The higher atom index.
        kind: ``forming`` (it should contract) or ``breaking`` (it should extend).
        score: ``s (d_j - d_i).u_ij / sqrt(2)`` on A2's unit Cartesian mode d, s = -1 forming and
            +1 breaking, u_ij the unit i->j vector, the mode's sign fixed so the declared scores
            sum above zero. Positive is the declared direction. For one bond alone it equals that
            bond's signed forming-stretch overlap (ADR-0035's measure, made signed and per bond).
        share: ``score`` over the largest |score| of the TS; recorded, never gating.
        direction: ``undetermined`` (|score| below the noise band), ``wrong_direction`` (score
            below zero) or ``ok``.
        prfo_basis_score: The same score on P-RFO's basis vector (the lowest eigenvector of the
            rigid-projected Cartesian Hessian), its sign fixed the same way; recorded only.
    """

    i: NonNegativeInt
    j: NonNegativeInt
    kind: Literal["forming", "breaking"]
    score: FiniteFloat
    share: FiniteFloat
    direction: BondDirection
    prfo_basis_score: FiniteFloat

    @model_validator(mode="after")
    def _check_order(self) -> Self:
        if self.i >= self.j:
            raise ValueError(f"a declared bond needs i < j, got i={self.i}, j={self.j}")
        return self


class BondMotionCheck(CoreModel):
    """G-E's measures of one validation: the signed overlap and every declared bond's score.

    Set only for a template that opts in (``breaking_bonds`` with both per-TS values); every other
    validation leaves it ``None`` and out of the dump, so no shipped record moves.

    Attributes:
        min_bond_motion_score: The template's least per-bond score (TJ's mark; not keyed).
        noise_band: The band the three-state direction used (``BOND_MOTION_NOISE_BAND``).
        signed_overlap: ``|<v, d>|`` with v the unit sum of the per-pair unit stretches, forming
            pairs contracting and breaking pairs extending, and d A2's unit Cartesian mode; read
            against the validation's ``min_forming_stretch_overlap``.
        total_score: The summed declared scores (>= 0 by the sign fix); below the band the whole
            TS is ``undetermined``.
        bonds: Every declared bond, sorted by ``(i, j)``.
        mass_weighted_signed_cosine: |cosine| of the mass-weighted mode with the mass-weighted
            signed vector; recorded, never gating.
        max_non_reaction_signed_overlap: The highest signed overlap of a real mode (ADR-0094
            item 5); ``None`` when the Hessian has none.
        prfo_basis_signed_overlap: The signed overlap of P-RFO's basis vector; recorded only.
        prfo_basis_eigenvalue_hartree_per_bohr2: That vector's projected eigenvalue (Eh/Bohr^2).
        passed_bool: No G-E reason: the signed overlap meets its threshold, and every bond and the
            total are determined, in the declared direction and at least the least score.
    """

    min_bond_motion_score: FiniteFloat
    noise_band: FiniteFloat
    signed_overlap: NonNegativeFiniteFloat
    total_score: FiniteFloat
    bonds: list[BondMotion] = Field(min_length=1)
    mass_weighted_signed_cosine: NonNegativeFiniteFloat
    max_non_reaction_signed_overlap: NonNegativeFiniteFloat | None
    prfo_basis_signed_overlap: NonNegativeFiniteFloat
    prfo_basis_eigenvalue_hartree_per_bohr2: FiniteFloat
    passed_bool: bool

    @model_validator(mode="after")
    def _check_bonds(self) -> Self:
        pairs = [(bond.i, bond.j) for bond in self.bonds]
        if pairs != sorted(set(pairs)):
            raise ValueError(f"bonds must be sorted by (i, j) and unique, got {pairs}")
        if not any(bond.kind == "breaking" for bond in self.bonds):
            raise ValueError("G-E needs at least one breaking bond")
        return self


class TSValidation(CoreModel):
    """The verdict of the transition-state validator on one final Hessian.

    Attributes:
        n_imaginary: Number of modes below ``-options.imag_tol_cm1``.
        imaginary_frequency_cm1: The lowest imaginary frequency; ``None`` without one.
        active_core_ke_fraction: The imaginary mode's kinetic-energy fraction on the active
            atoms; ``None`` without an imaginary mode.
        forming_stretch_overlap: Overlap of the imaginary mode with the forming-bond stretch;
            ``None`` without an imaginary mode.
        forming_bonds_in_phase_bool: Whether every forming bond stretches in phase; ``None`` when
            not evaluated.
        forming_distances_angstrom: Forming-bond distances keyed ``"i-j"`` (``i < j``, Angstrom).
        options: The thresholds used.
        active_atom_indices: The active atoms, sorted, unique, non-empty.
        mode_count_passed_bool: Exactly one imaginary mode, below ``options.cutoff_cm1``.
        active_core_passed_bool: The active-core fraction meets its threshold.
        identity_passed_bool: The forming-bond identity checks pass (mission R3).
        passed_bool: All three checks pass.
        reasons: Why it failed, sorted, unique, from ``TS_VALIDATION_REASONS``; empty iff passed.
        forming_windows_angstrom: The (min, max) distance window each forming bond was checked
            against, keyed ``"i-j"``; empty, and left out of the serialised form, when every bond
            used the global default.
        forming_window_sources: Where each bond's window came from, keyed ``"i-j"``; empty, and
            left out of the serialised form, when every bond used the global default.
        max_non_reaction_overlap: Highest forming-stretch overlap of a real mode (frequency
            above zero), the second number of the per-TS stop rule (v0.10.3, ADR-0094). Set only
            under an overlap threshold other than the default; left out of the serialised form
            when ``None``.
        bond_motion: G-E's measures (v0.10.5, ADR-0103), only for a template that opts in. Then
            ``forming_overlap_below_threshold`` reads its signed overlap, not the forming-only
            ``forming_stretch_overlap`` (still recorded), and its reasons join ``reasons``. Left
            out of the serialised form when ``None``.
    """

    n_imaginary: NonNegativeInt
    imaginary_frequency_cm1: FiniteFloat | None
    active_core_ke_fraction: FiniteFloat | None
    forming_stretch_overlap: FiniteFloat | None
    forming_bonds_in_phase_bool: bool | None
    forming_distances_angstrom: dict[str, PositiveFiniteFloat]
    options: TSValidationOptions
    active_atom_indices: list[NonNegativeInt] = Field(min_length=1)
    mode_count_passed_bool: bool
    active_core_passed_bool: bool
    identity_passed_bool: bool
    passed_bool: bool
    reasons: list[str]
    forming_windows_angstrom: dict[str, tuple[FiniteFloat, FiniteFloat]] = Field(
        default_factory=dict
    )
    forming_window_sources: dict[str, Literal["default", "element_pair"]] = Field(
        default_factory=dict
    )
    max_non_reaction_overlap: FiniteFloat | None = None
    bond_motion: BondMotionCheck | None = None

    @model_serializer(mode="wrap")
    def _omit_default_windows(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        # A validation whose bonds all used the global window serialises exactly as in v0.8.0.
        data: dict[str, Any] = handler(self)
        if not self.forming_windows_angstrom and not self.forming_window_sources:
            data.pop("forming_windows_angstrom", None)
            data.pop("forming_window_sources", None)
        if self.max_non_reaction_overlap is None:
            data.pop("max_non_reaction_overlap", None)
        if self.bond_motion is None:
            data.pop("bond_motion", None)
        return data

    @model_validator(mode="after")
    def _check_validation(self) -> Self:
        _check_sorted_unique("active_atom_indices", self.active_atom_indices)
        if set(self.forming_windows_angstrom) != set(self.forming_window_sources):
            raise ValueError("forming_windows_angstrom and forming_window_sources keys differ")
        if self.forming_windows_angstrom:
            if set(self.forming_windows_angstrom) != set(self.forming_distances_angstrom):
                raise ValueError("forming window keys differ from forming_distances_angstrom keys")
            if all(source == "default" for source in self.forming_window_sources.values()):
                raise ValueError("window fields are omitted when every bond used the default")
            for key, (low, high) in self.forming_windows_angstrom.items():
                if not 0.0 < low < high:
                    raise ValueError(f"forming window {key!r} ({low}, {high}) is not 0 < min < max")
        for key in self.forming_distances_angstrom:
            match = _PAIR_KEY.match(key)
            if match is None or int(match.group(1)) >= int(match.group(2)):
                raise ValueError(f"forming_distances_angstrom key {key!r} is not 'i-j' with i < j")
        checks = (
            self.mode_count_passed_bool,
            self.active_core_passed_bool,
            self.identity_passed_bool,
        )
        all_passed = all(checks)
        if self.passed_bool != all_passed:
            raise ValueError(
                f"passed_bool {self.passed_bool} disagrees with the three checks ({all_passed})"
            )
        if self.reasons != sorted(set(self.reasons)):
            raise ValueError(f"reasons must be sorted and unique, got {self.reasons}")
        unknown = sorted(set(self.reasons) - TS_VALIDATION_REASONS)
        if unknown:
            raise ValueError(f"unknown reasons: {unknown}")
        if self.passed_bool == bool(self.reasons):
            raise ValueError("reasons must be empty exactly when passed_bool is true")
        if self.n_imaginary == 0:
            given = [
                name
                for name in (
                    "imaginary_frequency_cm1",
                    "active_core_ke_fraction",
                    "forming_stretch_overlap",
                    "max_non_reaction_overlap",
                    "bond_motion",
                )
                if getattr(self, name) is not None
            ]
            if given:
                raise ValueError(f"no imaginary mode, but {given} are set")
        if self.bond_motion is None and set(self.reasons) & BOND_MOTION_REASONS:
            raise ValueError("a G-E reason needs the bond_motion measures")
        return self


class TransitionStateRecord(CoreModel):
    """A validated transition state: search, validation and thermochemistry of one saddle.

    Attributes:
        ts_id: Identifier of the transition state.
        state: The TS structure; equal to ``search.final_state``.
        search: The P-RFO search that found it.
        validation: The validator's verdict; its mode count must have passed.
        thermo: Thermochemistry with exactly one imaginary mode listed.
        degeneracy: Always 1: no enantiomeric-TS degeneracy (TJ Q-TJ2 "A").
    """

    ts_id: str = Field(min_length=1)
    state: MolecularState
    search: TSSearchResult
    validation: TSValidation
    thermo: ThermoResult
    degeneracy: Literal[1]

    @field_validator("degeneracy", mode="before")
    @classmethod
    def _strict_degeneracy(cls, value: object) -> object:
        # Literal[1] alone would accept True and 1.0.
        if type(value) is not int or value != 1:
            raise ValueError(f"degeneracy must be the integer 1, not {value!r}")
        return value

    @model_validator(mode="after")
    def _check_record(self) -> Self:
        if not self.validation.mode_count_passed_bool:
            raise ValueError("a TS record needs a validation whose mode count passed")
        n_imaginary = len(self.thermo.imaginary_frequencies_cm1)
        if n_imaginary != 1:
            raise ValueError(f"thermo lists {n_imaginary} imaginary modes, expected exactly 1")
        final = self.search.final_state
        for name in ("symbols", "charge", "spin_multiplicity", "coordinates"):
            if getattr(self.state, name) != getattr(final, name):
                raise ValueError(f"state.{name} differs from search.final_state.{name}")
        return self
