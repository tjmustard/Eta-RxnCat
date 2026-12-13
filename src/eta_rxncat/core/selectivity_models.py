"""Selectivity contracts: TS conformer ensemble, its options and the selectivity result (v0.6.0).

Data only: pydantic and the standard library, no numpy and no RDKit (mission G8). The sampler,
the ensemble runner and the scorer compute the values; these models check their shape, the
weights and the closed reason sets (mission R7, R8, R16-R19, R25, §5 "Contracts").
"""

import re
from collections.abc import Iterable
from typing import Annotated, Any, Literal, Self, get_args

from pydantic import (
    Field,
    FiniteFloat,
    SerializerFunctionWrapHandler,
    StrictBool,
    StrictInt,
    field_validator,
    model_serializer,
    model_validator,
)

from eta_rxncat.core.models import (
    CoreModel,
    EngineIdentity,
    NonNegativeInt,
    PositiveFiniteFloat,
    PositiveInt,
    omit_unset_provisional,
)
from eta_rxncat.core.results import NonNegativeFiniteFloat
from eta_rxncat.core.ts_models import BondMotionCheck, InitialModePick, UnitInterval

_WEIGHT_SUM_TOL = 1e-12
_SHA256 = r"^[0-9a-f]{64}$"
_PATHWAY = r"^[A-Za-z][A-Za-z0-9_.-]*$"

_SOURCE = re.compile(r"^(seed|(openconf|fragment_embed|perturb|crest):(0|[1-9][0-9]*))$")
_EXCLUSION_REASON = re.compile(
    r"^(ts_search_failed:\S.*|scf_convergence|engine_error|ts_validation_failed"
    r"|gate_failed:\S.*|face_mismatch|pre_relax_failed:\S.*|outside_window"
    r"|face_undetermined|connectivity_changed|orientation_mismatch"
    r"|orientation_ambiguous:[0-9]+=[0-9]+\.[0-9]+(,[0-9]+=[0-9]+\.[0-9]+)*"
    r"|seed_clash|frozen_drift|bond_changed:(pre_relax|ts)"
    r"|identity_changed:(h_count_differs|h_not_single_parent|protected_h_moved"
    r"|heavy_bonds_differ))$"
)

SelectivityKind = Literal["ee", "de", "regio"]
"""The selectivity quantity a result reports."""


IdentityRule = Literal["exact", "h_relabel"]
"""Which rule accepted a structure as its reference's chemistry (v0.10.0, slice 08)."""

IdentityReason = Literal[
    "heavy_bonds_differ", "h_not_single_parent", "h_count_differs", "protected_h_moved"
]
"""Why a structure is not its reference's chemistry, even with hydrogens relabelled."""


HMoved = tuple[NonNegativeInt, NonNegativeInt, NonNegativeInt]
"""``(H, reference parent, found parent)`` or, for a declared move, ``(H, from, to)`` (v0.10.4)."""

MetalContact = tuple[NonNegativeInt, NonNegativeInt, NonNegativeFiniteFloat, NonNegativeFiniteFloat]
"""``(i, j, d_ref_A, d_found_A)``: a metal-heavy pair gained or lost; recorded, never gated."""


class LastFrameIdentity(CoreModel):
    """What a failed TS search's last stored frame says about its chemistry (v0.10.4, RT-03).

    Recorded only; it never gates anything.

    Attributes:
        reason: The reason the frame is not the SI's chemistry, or ``None`` when it is.
        h_moved: ``(H, reference parent, found parent)`` for each H whose neighbour changed.
    """

    reason: IdentityReason | None = None
    h_moved: list[HMoved] = Field(default_factory=list)


def _check_identity(rule: str, pairs: list[tuple[int, int]]) -> None:
    """Raise unless ``pairs`` is empty for ``exact`` and ascending, non-empty for ``h_relabel``."""
    if (rule == "h_relabel") != bool(pairs):
        raise ValueError(f"identity_rule {rule!r} disagrees with {len(pairs)} relabelled pairs")
    if pairs != sorted(set(pairs)):
        raise ValueError(f"h_relabel pairs must be ascending and unique, got {pairs}")


def _omit_exact(data: dict[str, Any], rule_key: str, pairs_key: str) -> dict[str, Any]:
    """Drop the identity keys at their defaults, so an older dump keeps its bytes."""
    if data.get(rule_key) == "exact":
        data.pop(rule_key, None)
        data.pop(pairs_key, None)
    return data


def _signed_key(b: str, a: str) -> str:
    """Return the key of ``G_b - G_a`` in a signed-gap mapping: ``"<b>_vs_<a>"`` (mission R7)."""
    return f"{b}_vs_{a}"


def _check_signed_keys(keys: Iterable[str], pathways: Iterable[str]) -> None:
    """Raise unless every key is ``"<b>_vs_<a>"`` for two distinct names in ``pathways``."""
    names = list(pathways)
    allowed = {_signed_key(b, a) for b in names for a in names if a != b}
    unknown = sorted(set(keys) - allowed)
    if unknown:
        raise ValueError(f"signed_ddG_dagger_kcal_mol keys must be '<b>_vs_<a>' pairs: {unknown}")


def _check_source(value: str) -> str:
    if not _SOURCE.match(value):
        raise ValueError(
            "source must be 'seed', 'openconf:<k>', 'fragment_embed:<k>', 'perturb:<k>' or "
            f"'crest:<k>': {value!r}"
        )
    return value


FrozenReason = Literal["active", "face_closure", "selectivity"]
"""Why an atom is frozen around a TS (v0.10.0, R2), in this order."""

TSSampler = Literal["openconf", "etkdg", "crest"]
"""The TS conformer sampler a plan asks for (v0.10.0, R7; ``crest`` R24)."""

CrestMethod = Literal["gfnff", "gfn2"]
"""The method CREST proposes starts with (v0.10.0, T28); eta re-searches every start."""

OpenconfPreset = Literal[
    "rapid",
    "ensemble",
    "spectroscopic",
    "docking",
    "analogue",
    "macrocycle",
    "transition_metal",
]
"""openconf 0.0.21's presets (``core`` never imports openconf; a test compares the two)."""

SamplerUsedName = Literal["etkdg", "openconf", "etkdg_fallback", "crest", "seeds_only"]
"""Which sampler made an ensemble's samples; ``seeds_only``: none ran (v0.10.1)."""

DedupAtomsName = Literal["heavy_only_metal", "heavy_only_fallback", "pairing"]
"""The basis an ensemble's RMSDs were taken on. ``heavy_only_metal`` and ``heavy_only_fallback``
(v0.10.4, R12; ADR-0044 amended) are read from older records and never written again. ``pairing``
(v0.10.4, ADR-0098): the exact graph-consistent pairing over every atom, with the free-rotor H left
out; ``DedupPairingRecord`` says what it did."""

TS_OPENCONF_PRESET: OpenconfPreset = "rapid"
"""The TS default preset, chosen by PM1 on proline_N's ``N_Anti_12`` (v0.10.0, slice 03)."""

_TS_ADDED_KEYS = (
    "sampler",
    "openconf_preset",
    "openconf_max_out",
    "openconf_pool_max",
    "openconf_n_steps",
    "openconf_energy_window_kcal_mol",
    "openconf_torsion_supplement",
    "crest_method",
    "frozen_drift_max_angstrom",
    "crest_energy_window_kcal_mol",
    "crest_window_basis_kcal_mol",
    "crest_window_margin_kcal_mol",
    "research_initial_mode",
)
"""The option keys added since v0.10.0, each omitted from a dump at its default."""


class FrozenAtoms(CoreModel):
    """The atoms that never move around one TS template, with why (v0.10.0, R2).

    ``active`` is every forming-bond atom and the constrained core; ``face_closure`` is the atoms
    c, p, a, b of every defined forming-bond end, as the face check uses them; ``selectivity`` is
    the template's declared ``selectivity_atoms``. Frozen atoms are held while sampling and in the
    pre- and graft relaxation, never in the TS search itself.

    Attributes:
        indices: Ascending atom indices, each once.
        reasons: Per index, its reasons in the order ``active``, ``face_closure``, ``selectivity``.
    """

    indices: list[NonNegativeInt] = Field(min_length=1)
    reasons: dict[Annotated[int, Field(ge=0)], list[FrozenReason]]  # lax: JSON keys are text

    @model_validator(mode="after")
    def _check_frozen(self) -> Self:
        if self.indices != sorted(set(self.indices)):
            raise ValueError(f"frozen indices must be ascending and unique, got {self.indices}")
        if sorted(self.reasons) != self.indices:
            raise ValueError("frozen reasons must name exactly the frozen indices")
        order = get_args(FrozenReason)
        for index, reasons in self.reasons.items():
            if not reasons or reasons != [r for r in order if r in reasons]:
                raise ValueError(f"atom {index}: reasons {reasons} empty, repeated or unordered")
        return self


class SeedCheckDetail(CoreModel):
    """What a seed geometry check found (v0.7.0, slice 15).

    A ``clash`` sets the pair, its distance and its ratio (a graft's recorded contacts set only
    ``close_contact_count``); a ``bond_changed`` sets both bond lists.

    Attributes:
        check: ``clash`` or ``bond_changed``.
        pair: The clashing atom pair ``(i, j)`` with ``i < j``.
        distance_angstrom: Its distance.
        ratio_to_covalent_sum: The distance over the sum of the two covalent radii.
        bonds_formed: Bonds the geometry has that were not intended, sorted ``(i, j)`` pairs.
        bonds_broken: Intended bonds the geometry lacks, sorted ``(i, j)`` pairs.
        close_contact_count: Close contacts the graft recorded.
        identity_reason: Why the bonds are not the same chemistry even with hydrogens relabelled
            (v0.10.0); left out of the serialised form when ``None``.
    """

    check: Literal["clash", "bond_changed"]
    pair: tuple[NonNegativeInt, NonNegativeInt] | None = None
    distance_angstrom: NonNegativeFiniteFloat | None = None
    ratio_to_covalent_sum: NonNegativeFiniteFloat | None = None
    bonds_formed: list[tuple[NonNegativeInt, NonNegativeInt]] | None = None
    bonds_broken: list[tuple[NonNegativeInt, NonNegativeInt]] | None = None
    close_contact_count: NonNegativeInt | None = None
    identity_reason: IdentityReason | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_reason(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.identity_reason is None:
            data.pop("identity_reason", None)
        return data


class TSEnsembleOptions(CoreModel):
    """Every keyed number of the TS conformer search (mission R16-R18); all are recorded.

    ``sampler`` picks openconf's frozen-pose search (the default; samples only, no perturbation
    and no ETKDG embedding) or v0.9.0's per-fragment ETKDG plus perturbations (v0.10.0, R7). The
    keys added in v0.10.0 are omitted from a dump while they hold their defaults.

    Attributes:
        n_embed: Per-fragment ETKDG embeddings (ETKDG path and fallback only).
        n_perturb: Seeded perturbations of the non-frozen atoms (ETKDG path and fallback only).
        perturb_sigma_angstrom: Perturbation standard deviation (ETKDG path and fallback only).
        pre_dedup_rmsd_angstrom: RMSD below which two samples are one before the search.
        random_seed: Seed of the sampler (openconf needs at least 1).
        max_research: Samples re-searched with P-RFO, besides the seed.
        rmsd_dedup_angstrom: RMSD below which two validated members may merge.
        flag_dG_kcal_mol: Free-energy difference above which a merge is flagged.
        energy_window_kcal_mol: Members above the lowest by more than this are not summed.
        max_automorphisms: Cap on the automorphism count used by the RMSD comparison.
        sampler: ``openconf`` (default), ``etkdg`` or ``crest`` (opt-in, external binary).
        openconf_preset: openconf's named preset.
        openconf_max_out: Most conformers openconf returns; ``None`` is the preset's, and the
            pool size for a metal-containing seed.
        openconf_pool_max: openconf's largest pool; ``None`` is ``max(preset's, max_out)``.
        openconf_n_steps: openconf's exploration steps; ``None`` is the preset's.
        openconf_energy_window_kcal_mol: openconf's force-field window; ``None`` is the preset's.
        openconf_torsion_supplement: ``diene_v1`` (default) or ``none`` (openconf's own library).
        crest_method: CREST's method under ``sampler: crest``; CREST's threads, timeout and
            memory cap are runtime arguments, never plan keys.
        seeds_only_bool: Search the seed alone: no sampler runs, whatever ``sampler`` says
            (v0.10.1, R23). Omitted from the dump while ``False``, so a default plan and
            ensemble record keep their bytes.
        frozen_drift_max_angstrom: A CREST start whose frozen-set drift (``place_and_reset``'s,
            before the reset) exceeds this is refused as ``frozen_drift`` (v0.10.4, R14); ``None``
            is off. The shipped ensemble plans set 0.50: CREST moved the frozen core there and the
            reset snapped it back, stretching bonds whose partners are not frozen. The measured
            drifts: Ru max 0.294 (TS_cis) and 0.246 (TS_trans); CPA max 0.121; NHC passing
            148 starts top 0.305-0.346, then 0.429, then 0.595; NHC refused 17 starts
            0.570-0.739. 0.50 sits in the 0.429-0.570 gap, 0.21 A above Ru's maximum.
        crest_energy_window_kcal_mol: CREST's own energy window (``-ewin``), the pre-optimisation
            window (v0.10.4, R15); ``None`` leaves CREST's default and adds no flag. Keyed in the
            CREST stage as ``crest.ewin_kcal_mol`` when set. The plans set 8.7 (TJ): the largest
            measured GFN-FF to UMA re-ranking, 6.72, plus 2.
        crest_window_basis_kcal_mol: The measured re-ranking the window rests on (6.72). Recorded
            on the ensemble, never keyed: it changes no computation.
        crest_window_margin_kcal_mol: The margin over that basis (2.0). Recorded, never keyed.
        research_initial_mode: How an ensemble re-search picks its first mode (v0.10.4, slice 15,
            ADR-0101): ``forming_overlap`` (the default, P-RFO's forming-stretch overlap pick) or
            ``single_negative`` (follow the start's one projected eigenvalue below -1e-3
            Eh/Bohr^2, else the default pick). It reaches the re-search ``ts_opt`` key only; the
            seed's search is unchanged. Omitted from a dump at its default.

    Raises:
        pydantic.ValidationError: Naming ``openconf_option_with_etkdg``,
            ``openconf_option_with_crest``, ``crest_option_without_crest``,
            ``frozen_drift_without_crest``, ``openconf_seed_not_positive`` or
            ``openconf_max_out_exceeds_pool``.
    """

    n_embed: PositiveInt = 10
    n_perturb: PositiveInt = 10
    perturb_sigma_angstrom: PositiveFiniteFloat = 0.3
    pre_dedup_rmsd_angstrom: PositiveFiniteFloat = 0.125
    random_seed: StrictInt = 42
    max_research: PositiveInt = 10
    rmsd_dedup_angstrom: PositiveFiniteFloat = 0.125
    flag_dG_kcal_mol: PositiveFiniteFloat = 0.05
    energy_window_kcal_mol: PositiveFiniteFloat = 3.0
    max_automorphisms: PositiveInt = 100000
    seeds_only_bool: StrictBool = False
    sampler: TSSampler = "openconf"
    openconf_preset: OpenconfPreset = TS_OPENCONF_PRESET
    openconf_max_out: PositiveInt | None = None
    openconf_pool_max: PositiveInt | None = None
    openconf_n_steps: PositiveInt | None = None
    openconf_energy_window_kcal_mol: PositiveFiniteFloat | None = None
    openconf_torsion_supplement: Literal["diene_v1", "none"] = "diene_v1"
    crest_method: CrestMethod = "gfnff"
    frozen_drift_max_angstrom: PositiveFiniteFloat | None = None
    crest_energy_window_kcal_mol: PositiveFiniteFloat | None = None
    crest_window_basis_kcal_mol: PositiveFiniteFloat | None = None
    crest_window_margin_kcal_mol: PositiveFiniteFloat | None = None
    research_initial_mode: Literal["forming_overlap", "single_negative"] = "forming_overlap"

    @property
    def ensemble_records_bool(self) -> bool:
        """Whether the v0.10.4 coverage and window records are written (a plan asked for them)."""
        return (
            self.frozen_drift_max_angstrom is not None
            or self.crest_energy_window_kcal_mol is not None
        )

    def _given(self, prefix: str) -> list[str]:
        """The ``prefix`` keys a plan set to something other than ``None``."""
        return sorted(
            name
            for name in self.model_fields_set
            if name.startswith(prefix) and getattr(self, name) is not None
        )

    @model_validator(mode="after")
    def _check_sampler(self) -> Self:
        openconf_keys, crest_keys = self._given("openconf_"), self._given("crest_")
        if self.frozen_drift_max_angstrom is not None and self.sampler != "crest":
            raise ValueError(
                f"frozen_drift_without_crest: frozen_drift_max_angstrom with sampler "
                f"{self.sampler!r}"
            )
        match self.sampler:
            case "etkdg" if openconf_keys:
                raise ValueError(
                    f"openconf_option_with_etkdg: {openconf_keys} with sampler 'etkdg'"
                )
            case "crest" if openconf_keys:
                raise ValueError(
                    f"openconf_option_with_crest: {openconf_keys} with sampler 'crest'"
                )
            case "etkdg" | "openconf" if crest_keys:
                raise ValueError(
                    f"crest_option_without_crest: {crest_keys} with sampler {self.sampler!r}"
                )
            case "openconf":
                if self.random_seed < 1:
                    raise ValueError(f"openconf_seed_not_positive: random_seed={self.random_seed}")
                max_out, pool = self.openconf_max_out, self.openconf_pool_max
                if max_out is not None and pool is not None and max_out > pool:
                    raise ValueError(
                        f"openconf_max_out_exceeds_pool: max_out={max_out} pool_max={pool}"
                    )
        return self

    @model_serializer(mode="wrap")
    def _omit_defaults_added(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in _TS_ADDED_KEYS:
            if getattr(self, name) == type(self).model_fields[name].default:
                data.pop(name, None)
        if not self.seeds_only_bool:
            data.pop("seeds_only_bool", None)
        return data


class TSEnsembleMember(CoreModel):
    """One validated, face-consistent TS conformer that enters the Boltzmann sum.

    Attributes:
        index: Index of the member within its ensemble.
        source: ``seed``, ``fragment_embed:<k>`` or ``perturb:<k>``.
        start_sha256: Digest of the start geometry the search began from.
        G_hartree: Gibbs free energy (Eh).
        degeneracy: Symmetry degeneracy g (>= 1) of the member.
        rmsd_to_seed_angstrom: RMSD of the member to the seed TS.
        face: Face descriptor, one entry per forming bond, each +1 or -1.
        validation_passed_bool: Whether the TS validation passed.
        weight: Boltzmann weight in [0, 1]; the weights of an ensemble sum to 1.
        pre_relax_wall_time_s: Wall time of the pre-relaxation, if one ran (mission R25).
        identity_rule: ``h_relabel`` when the member is the seed's chemistry only with hydrogens
            relabelled (v0.10.0); its face and RMSDs are of the relabelled coordinates.
        h_relabel: The ``(label, found index)`` pairs that moved, ascending.
        min_forming_stretch_overlap: The member's per-TS identity overlap threshold (v0.10.3,
            ADR-0094); this and the two fields below are ``None`` under the default threshold.
        forming_stretch_overlap: Its imaginary mode's forming-stretch overlap.
        max_non_reaction_overlap: The highest overlap of a real mode with the same stretch.
        sampling_energy_rel_kcal_mol: A ``crest`` member's start energy at CREST's level,
            relative to the lowest of its block, in kcal/mol (v0.10.4, R16). Provenance only: it
            is never weighted, windowed by eta or thermo-used (ADR-0087).
        initial_mode: Which mode the member's re-search followed first (v0.10.4, slice 15);
            ``None`` unless the plan set ``research_initial_mode: single_negative``. A G-E
            template's seed records its search's pick here too (v0.10.5, ADR-0103).
        bond_motion: G-E's measures of the member's validation (v0.10.5, ADR-0103); ``None``
            unless its template opts in.

    ``identity_rule`` and ``h_relabel`` are omitted from a dump at ``exact``, and the three
    overlap fields, the sampling energy, ``initial_mode`` and ``bond_motion`` while ``None``.
    """

    index: NonNegativeInt
    source: str
    start_sha256: str = Field(pattern=_SHA256)
    G_hartree: FiniteFloat
    degeneracy: PositiveInt
    rmsd_to_seed_angstrom: NonNegativeFiniteFloat
    face: list[StrictInt] = Field(min_length=1)
    validation_passed_bool: bool
    weight: UnitInterval
    pre_relax_wall_time_s: NonNegativeFiniteFloat | None = None
    identity_rule: IdentityRule = "exact"
    h_relabel: list[tuple[NonNegativeInt, NonNegativeInt]] = Field(default_factory=list)
    sigma_provisional_reason: str | None = None
    min_forming_stretch_overlap: UnitInterval | None = None
    forming_stretch_overlap: NonNegativeFiniteFloat | None = None
    max_non_reaction_overlap: NonNegativeFiniteFloat | None = None
    sampling_energy_rel_kcal_mol: NonNegativeFiniteFloat | None = None
    initial_mode: InitialModePick | None = None
    bond_motion: BondMotionCheck | None = None

    @model_validator(mode="after")
    def _check_member_identity(self) -> Self:
        _check_identity(self.identity_rule, self.h_relabel)
        return self

    @model_serializer(mode="wrap")
    def _omit_exact_identity(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data = omit_unset_provisional(handler(self))
        for name in (
            "min_forming_stretch_overlap",
            "forming_stretch_overlap",
            "max_non_reaction_overlap",
            "sampling_energy_rel_kcal_mol",
            "initial_mode",
            "bond_motion",
        ):
            if getattr(self, name) is None:
                data.pop(name, None)
        return _omit_exact(data, "identity_rule", "h_relabel")

    @field_validator("source")
    @classmethod
    def _source(cls, value: str) -> str:
        return _check_source(value)

    @field_validator("face")
    @classmethod
    def _face(cls, value: list[int]) -> list[int]:
        if any(entry not in (-1, 1) for entry in value):
            raise ValueError(f"face entries must be +1 or -1, got {value}")
        return value


class TSEnsembleExclusion(CoreModel):
    """One sample left out of the sum, with the reason (mission R19).

    Attributes:
        index: Index of the sample.
        source: ``seed``, ``fragment_embed:<k>`` or ``perturb:<k>``.
        reason: ``ts_search_failed:<reason>``, ``scf_convergence``, ``engine_error``,
            ``ts_validation_failed``, ``gate_failed:<check>``, ``face_mismatch``,
            ``pre_relax_failed:<error>``, ``outside_window``, ``face_undetermined``,
            ``connectivity_changed``, ``orientation_mismatch``,
            ``orientation_ambiguous:<centre>=<|V|>[,...]`` (the near-flat centres and their
            volumes in A^3, v0.10.4 slice 14), ``seed_clash`` or
            ``bond_changed:<stage>`` (``pre_relax`` or ``ts``).
        pre_relax_wall_time_s: Wall time of the pre-relaxation, if one ran (mission R25).
        detail: What a seed check found; left out of the serialised form when ``None``.
        initial_mode: Which mode a converged re-search followed first, for a sample excluded
            after it converged (v0.10.4, slice 15); ``None`` otherwise, and then left out.
    """

    index: NonNegativeInt
    source: str
    reason: str
    pre_relax_wall_time_s: NonNegativeFiniteFloat | None = None
    detail: SeedCheckDetail | None = None
    initial_mode: InitialModePick | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_detail(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.detail is None:
            data.pop("detail", None)
        if self.initial_mode is None:
            data.pop("initial_mode", None)
        return data

    @field_validator("source")
    @classmethod
    def _source(cls, value: str) -> str:
        return _check_source(value)

    @field_validator("reason")
    @classmethod
    def _reason(cls, value: str) -> str:
        if not _EXCLUSION_REASON.match(value):
            raise ValueError(f"unknown exclusion reason {value!r}")
        return value


_PAIRING_MERGE_FIELDS = (
    "max_displacement_angstrom",
    "moved_atom",
    "displacement_margin_angstrom",
    "in_gap_bool",
)
"""The ``TSEnsembleMerge`` fields only a merge decided by the pairing carries (ADR-0098)."""


class TSEnsembleMerge(CoreModel):
    """Two members merged by the RMSD deduplication.

    Attributes:
        kept_index: Index of the member that stays.
        merged_index: Index of the member folded into it.
        dG_kcal_mol: Free-energy difference between the two (kcal/mol).
        rmsd_angstrom: Their RMSD (Angstrom).
        identity_rule: Which rule accepted the merged sample (v0.10.0).
        h_relabel: The merged sample's moved ``(label, found index)`` pairs, ascending.
        max_displacement_angstrom: The largest single-atom displacement of the pairing the merge
            was decided on (ADR-0098); ``None`` on a merge an older record holds.
        moved_atom: The atom that moved that far.
        displacement_margin_angstrom: ``D`` minus that displacement.
        in_gap_bool: Whether the displacement passes the lower end of the measured gap
            (``DISPLACEMENT_SAME_END_ANGSTROM``).

    ``identity_rule`` and ``h_relabel`` are omitted from a dump at ``exact``, and the four pairing
    fields while ``None``.
    """

    kept_index: NonNegativeInt
    merged_index: NonNegativeInt
    dG_kcal_mol: FiniteFloat
    rmsd_angstrom: NonNegativeFiniteFloat
    identity_rule: IdentityRule = "exact"
    h_relabel: list[tuple[NonNegativeInt, NonNegativeInt]] = Field(default_factory=list)
    max_displacement_angstrom: NonNegativeFiniteFloat | None = None
    moved_atom: NonNegativeInt | None = None
    displacement_margin_angstrom: FiniteFloat | None = None
    in_gap_bool: bool | None = None

    @model_validator(mode="after")
    def _distinct(self) -> Self:
        if self.kept_index == self.merged_index:
            raise ValueError("a member cannot merge into itself")
        _check_identity(self.identity_rule, self.h_relabel)
        return self

    @model_serializer(mode="wrap")
    def _omit_exact_identity(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data = handler(self)
        for name in _PAIRING_MERGE_FIELDS:  # ADR-0098: only a pairing merge carries them
            if getattr(self, name) is None:
                data.pop(name, None)
        return _omit_exact(data, "identity_rule", "h_relabel")


class RotorRefusalRecord(CoreModel):
    """One candidate free rotor that stayed in the comparison, with its reason (ADR-0098, 8).

    Attributes:
        centre: The CH3, NH3, SiH3 or CX3 (ADR-0105: CF3, CCl3) centre atom.
        reason: ``contact`` (a second atom within the perceiver's cutoff of one of its H),
            ``vdw_contact`` (a CX3: an atom more than three bonds from one of its X, closer than
            the sum of their van der Waals radii) or ``uncertain`` (the centre or an H or X is in
            the guard's uncertain set).
        atoms: ``contact``: the H and the second atom; ``vdw_contact``: the X and the second atom;
            ``uncertain``: the flagged atoms.
        distance_angstrom: ``contact`` and ``vdw_contact``: their distance; zero otherwise.
        cutoff_angstrom: ``contact``: the perceiver cutoff it fell under; ``vdw_contact``: the vdW
            sum it fell under; zero otherwise.
    """

    centre: NonNegativeInt
    reason: Literal["contact", "vdw_contact", "uncertain"]
    atoms: list[NonNegativeInt]
    distance_angstrom: NonNegativeFiniteFloat = 0.0
    cutoff_angstrom: NonNegativeFiniteFloat = 0.0


class DedupPairingRecord(CoreModel):
    """What the pairing did in one ensemble, species or sampler run (ADR-0098, decision 7).

    Attributes:
        displacement_max_angstrom: D, the displacement limit the run used.
        guard_B_angstrom: B, the heavy-contact spread the guard used.
        guard_B_H_angstrom: B_H, the H-contact spread the guard used.
        n_classes: Atom classes of the refined partition (the free-rotor H are not atoms of it);
            0 when the build was refused (``PairingError``, ADR-0104).
        largest_class: Atoms in the largest class; 0 when the build was refused.
        uncertain_atoms: The atoms the fail-safe guard made singleton parts, ascending.
        free_rotor_hydrogens: The rotor atoms left out of the comparison, ascending: the H of
            each free CH3, NH3 or SiH3 (decision 8) and the X of each free CX3 (ADR-0105).
        refused_rotors: Each candidate rotor kept in, with its reason.
        pairs_compared: Pairings the run computed.
        pairs_capped: Pairings whose alternation stopped at the iteration cap.
        pairs_refused: Pairs the pairing refused (``PairingError``, ADR-0104): each was judged not
            the same, so both structures were kept. Omitted at 0.
        pairs_prefiltered: Pairs the pre-filter's RMSD lower bound called not the same, with no
            pairing computed (ADR-0108); counted in no other field. Omitted at 0.
        prefilter_moment_tolerance_rel: The v0.10.5 pre-filter's tolerance, a relative
            principal-moment difference (dimensionless). Read from v0.10.5 records and no longer
            written (ADR-0108); omitted when unset.
        starts: Alternations the pairings began, summed over the pairs (ADR-0098, decision 7).
        iterations_total: Their steps, summed.
        iterations_max: The longest single alternation, in steps (the cap is 50).
        include_h_in_rmsd_false_bool: ``True`` when the options set ``include_h_in_rmsd`` false,
            which the pairing ignores; omitted otherwise.
    """

    displacement_max_angstrom: PositiveFiniteFloat
    guard_B_angstrom: PositiveFiniteFloat
    guard_B_H_angstrom: PositiveFiniteFloat
    n_classes: NonNegativeInt
    largest_class: NonNegativeInt
    uncertain_atoms: list[NonNegativeInt] = Field(default_factory=list)
    free_rotor_hydrogens: list[NonNegativeInt] = Field(default_factory=list)
    refused_rotors: list[RotorRefusalRecord] = Field(default_factory=list)
    pairs_compared: NonNegativeInt = 0
    pairs_capped: NonNegativeInt = 0
    pairs_refused: NonNegativeInt = 0
    pairs_prefiltered: NonNegativeInt = 0
    prefilter_moment_tolerance_rel: PositiveFiniteFloat | None = None
    starts: NonNegativeInt = 0
    iterations_total: NonNegativeInt = 0
    iterations_max: NonNegativeInt = 0
    include_h_in_rmsd_false_bool: bool | None = None

    @model_serializer(mode="wrap")
    def _omit_unset(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.include_h_in_rmsd_false_bool is None:
            data.pop("include_h_in_rmsd_false_bool", None)
        if self.pairs_refused == 0:
            data.pop("pairs_refused", None)  # ADR-0104: a record with no refusal keeps its bytes
        if self.pairs_prefiltered == 0:
            # ADR-0108: a record of a run that skipped nothing keeps its v0.10.4 bytes
            data.pop("pairs_prefiltered", None)
        if self.prefilter_moment_tolerance_rel is None:
            data.pop("prefilter_moment_tolerance_rel", None)  # ADR-0108: read, never written
        return data


class DedupMergeRecord(CoreModel):
    """One merge of a sampler's or a species' dedup, decided by the pairing (ADR-0098, 7).

    Attributes:
        kept: The sample or conformer that stays (a source label such as ``openconf:3`` or ``seed``,
            or a source id).
        merged: The one folded into it.
        rmsd_angstrom: Their RMSD over the atoms compared.
        max_displacement_angstrom: The largest single-atom displacement after the fit.
        moved_atom: The atom that moved that far.
        displacement_margin_angstrom: ``D`` minus that displacement.
        in_gap_bool: Whether it passes the lower end of the measured gap.
    """

    kept: str = Field(min_length=1)
    merged: str = Field(min_length=1)
    rmsd_angstrom: NonNegativeFiniteFloat
    max_displacement_angstrom: NonNegativeFiniteFloat
    moved_atom: NonNegativeInt
    displacement_margin_angstrom: FiniteFloat
    in_gap_bool: bool


class DedupRunRecord(CoreModel):
    """One dedup run's pairing record and its merges (a sampler's pre-dedup, a species' dedup).

    Attributes:
        pairing: What the pairing did.
        merges: Every merge it decided, in visit order.
    """

    pairing: DedupPairingRecord
    merges: list[DedupMergeRecord] = Field(default_factory=list)


class CrestRuntimeRecord(CoreModel):
    """The runtime arguments of the CREST run that made a block; recorded, never keyed.

    Attributes:
        threads: ``-T`` and ``OMP_NUM_THREADS``.
        timeout_s: The run's timeout.
        memory_max_mb: The child's memory cap, or ``None``.
    """

    threads: PositiveInt
    timeout_s: PositiveFiniteFloat
    memory_max_mb: PositiveInt | None = None


DedupBasisName = Literal["all_atoms", "heavy_only_metal", "heavy_only_fallback"]
"""The atoms an ensemble's RMSD table was taken over (``conformers._rmsd.DedupBasis``)."""


class TSCoverage(CoreModel):
    """How much of the conformer space one TS ensemble searched and kept (v0.10.4, R17, Q-I5 A).

    Written only when the plan asked for the v0.10.4 records (``TSEnsembleOptions
    .ensemble_records_bool``), so every older record keeps its bytes.

    Attributes:
        crest_conformers: Conformers CREST returned (``None`` when CREST did not run).
        distinct_starts: Starts left after the placement checks and the pre-dedup, before
            ``max_research`` cut them (the seed excluded).
        starts_searched: Starts actually pre-relaxed and searched (``<= max_research``).
        max_research_reached_bool: Whether ``max_research`` cut the starts.
        refused_starts_by_reason: Placed CREST starts the sampler refused, by reason
            (``frozen_drift``, ``identity_changed``, ``bond_changed`` or ``clash``); zero counts
            are left out.
        excluded_by_reason: Searched samples left out of the sum, by reason with its detail
            (``identity_changed:h_count_differs``, ``gate_failed:<check>``, ``outside_window`` ...).
        members_kept: Members left after the RMSD and face merge, before the energy window.
        members_in_window: Members summed (inside ``energy_window_kcal_mol``).
        lowest_is_seed_bool: Whether the seed is the lowest-G kept member.
        automorphism_count: The permutations of the RMSD table actually used (the graph's own,
            or its heavy-atom graph), ``None`` for a seeds-only ensemble (no table is built).
        dedup_basis: The atoms that table covers; ``None`` with ``automorphism_count``.
    """

    crest_conformers: NonNegativeInt | None = None
    distinct_starts: NonNegativeInt
    starts_searched: NonNegativeInt
    max_research_reached_bool: bool
    refused_starts_by_reason: dict[str, NonNegativeInt] = Field(default_factory=dict)
    excluded_by_reason: dict[str, NonNegativeInt] = Field(default_factory=dict)
    members_kept: NonNegativeInt
    members_in_window: NonNegativeInt
    lowest_is_seed_bool: bool
    automorphism_count: PositiveInt | None = None
    dedup_basis: DedupBasisName | None = None

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("crest_conformers", "automorphism_count", "dedup_basis"):
            if getattr(self, name) is None:
                data.pop(name, None)
        for name in ("refused_starts_by_reason", "excluded_by_reason"):
            if not getattr(self, name):
                data.pop(name, None)
        return data


class TSWindowRecord(CoreModel):
    """The pre-optimisation window of one ensemble and what it rests on (v0.10.4, R18, Q-I8 A).

    Attributes:
        pre_opt_window_kcal_mol: The window handed to CREST (8.7).
        pre_opt_window_basis_kcal_mol: The largest measured sampling-to-gated re-ranking (6.72).
        pre_opt_window_margin_kcal_mol: The margin over that basis (2.0).
        sampling_level: The level the starts were proposed at (CREST's method, ``gfnff``).
        gated_level: The engine whose free energies gate the rows (``uma``).
    """

    pre_opt_window_kcal_mol: PositiveFiniteFloat
    pre_opt_window_basis_kcal_mol: PositiveFiniteFloat | None = None
    pre_opt_window_margin_kcal_mol: PositiveFiniteFloat | None = None
    sampling_level: CrestMethod
    gated_level: str = Field(min_length=1)

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("pre_opt_window_basis_kcal_mol", "pre_opt_window_margin_kcal_mol"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data


CREST_ENSEMBLE_FIELDS = (
    "crest_version",
    "crest_binary_sha256",
    "crest_method",
    "n_crest_conformers",
    "crest_wall_s",
    "crest_cache_hit",
    "crest_block_key",
    "crest_frozen_drift_max_angstrom",
    "crest_translation_only_fit",
    "crest_excluded_bond_changed",
    "crest_excluded_clash",
    "crest_runtime",
)
"""The ``TSEnsemble`` fields only a ``crest`` ensemble sets (v0.10.0, R29)."""


class TSEnsemble(CoreModel):
    """The Boltzmann-summed TS conformers of one pathway.

    Attributes:
        pathway: The pathway label.
        temperature_k: Temperature of the sum (K).
        reactant_key: Sorted ``(SMILES, count)`` pairs of the reactants.
        recipe_identity: The engine (name, model, version) that scored every member.
        members: The summed members; their weights sum to 1 within 1e-12.
        excluded: Samples left out, each with its reason.
        merges: Deduplication merges.
        flagged_merges: Merges whose free-energy difference exceeded ``flag_dG_kcal_mol``.
        options: The keyed search options.
        G_pathway_hartree: Pathway free energy ``-RT ln sum g_i exp(-G_i/RT)`` (Eh); ``None``
            when the pathway failed.
        failed_reason: Why the pathway failed; ``None`` when it did not.
        failed_detail: What a seed check found on a failed seed; left out of the serialised form
            when ``None``.
        sampler_used: Which sampler made the samples (v0.10.0). ``None`` when nothing was sampled
            or on an ensemble written before v0.10.0, which used ETKDG (``sampler`` reads that).
            ``seeds_only``: the seed alone, no sampler ran (v0.10.1).
        sampler_fallback_reason: openconf's code behind an ``etkdg_fallback``.
        torsion_supplement: The openconf torsion supplement, when openconf made the samples.
        torsion_supplement_sha256: The sha256 of the supplement's rule (absent for ``none``).
        generated_before_truncation: Conformers openconf's pool held before the ``max_out`` cut.
        truncated_by_ff_energy: ``True`` when that cut dropped conformers, by openconf's
            force-field energy, which eta otherwise never uses.
        rmsd_heavy_atom_only: ``True`` for a metal-containing seed: every RMSD of the ensemble is
            over heavy atoms and the H-suppressed graph's automorphisms.
        dedup_atoms: ``heavy_only_fallback`` when the seed's graph with its hydrogens passed the
            automorphism cap and the ensemble's RMSDs (the pre-dedup and the merges) were taken on
            heavy atoms only, as for a metal (v0.10.4, R12). The 0.125 A threshold was calibrated
            with hydrogens, so a heavy-only RMSD merges more; each merge loses at most
            RT ln 2 of Boltzmann weight, and the merge flag is unchanged. ``None`` (left out of
            the dump) on every other ensemble, a metal-containing seed's included (see
            ``rmsd_heavy_atom_only``).
        seed_identity_rule: ``h_relabel`` when the seed check accepted the seed TS only with
            hydrogens relabelled against its start (v0.10.0, slice 08).
        seed_h_relabel: The seed's moved ``(label, found index)`` pairs, ascending.
        sigma_provisional_reason: Set exactly when a summed member's sigma is a provisional 1
            (v0.10.0, R12), so ``G_pathway_hartree`` carries it.
        crest_version: CREST's version (this and the fields below are set only under
            ``sampler: crest``, v0.10.0, R29).
        crest_binary_sha256: The sha256 of the CREST binary.
        crest_method: ``gfnff`` or ``gfn2``.
        n_crest_conformers: Conformers CREST returned.
        crest_wall_s: Wall time of the run that made the block, also on a cache hit.
        crest_cache_hit: Whether the block came from the store.
        crest_block_key: The store key of the CREST block (ADR-0098, slice 06's replay reads the
            block by it).
        crest_frozen_drift_max_angstrom: Largest frozen-atom RMSD to the seed over the block's
            conformers, after the fit and before the reset.
        crest_translation_only_fit: ``True`` when the frozen set (fewer than three atoms, or
            collinear) fixes no rotation, so the fit only translated.
        crest_excluded_bond_changed: Placed starts dropped because their chemistry is not the
            seed's (before the pre-dedup and ``max_research``).
        crest_excluded_clash: Placed starts dropped for a clash (same stage).
        crest_excluded_identity_changed: Placed starts dropped because they are not the SI's
            chemistry (v0.10.4); ``None`` while none was.
        seed_h_moved: ``(H, reference parent, found parent)`` of the accepted seed (v0.10.4).
        seed_h_move: The declared H moves the accepted seed made, ``(H, from, to)``.
        seed_metal_contacts_formed: ``(i, j, d_ref_A, d_found_A)`` the accepted seed gained.
        seed_metal_contacts_lost: The same for contacts it lost; recorded, never gated.
        last_frame_identity: A failed seed search's last stored frame against the SI (RT-03).
        crest_excluded_frozen_drift: Placed starts dropped for a frozen-set drift above
            ``frozen_drift_max_angstrom`` (v0.10.4, R14); ``None`` while the option is off.
        crest_start_drifts_angstrom: Every placed start's frozen-set drift, in CREST's order
            (omitted while the option is off).
        crest_start_energies_rel_kcal_mol: Every CREST start's energy at CREST's level relative to
            the block's lowest, in CREST's order (v0.10.4, R16); provenance only.
        dedup_pairing: What the pairing did in the ensemble's dedup (ADR-0098); ``None`` while
            the dedup compared nothing (a seeds-only ensemble, or the seed alone).
        sampler_dedup: The same for the sampler's pre-dedup, with each merge it made.
        coverage: What the search covered (v0.10.4, R17); ``None`` unless the plan asked.
        window: The pre-optimisation window record (v0.10.4, R18); ``None`` unless set.
        crest_runtime: Threads, timeout and memory cap of the run that made the block.

    The ``crest`` fields, the seven v0.10.0 sampling fields and ``sigma_provisional_reason`` are
    omitted from a dump while ``None``, and the two seed identity fields while the rule is
    ``exact``.
    """

    pathway: str = Field(pattern=_PATHWAY)
    temperature_k: PositiveFiniteFloat
    reactant_key: tuple[tuple[str, PositiveInt], ...]
    recipe_identity: EngineIdentity
    members: list[TSEnsembleMember] = Field(default_factory=list)
    excluded: list[TSEnsembleExclusion] = Field(default_factory=list)
    merges: list[TSEnsembleMerge] = Field(default_factory=list)
    flagged_merges: list[TSEnsembleMerge] = Field(default_factory=list)
    options: TSEnsembleOptions = Field(default_factory=TSEnsembleOptions)
    G_pathway_hartree: FiniteFloat | None = None
    failed_reason: str | None = Field(default=None, min_length=1)
    failed_detail: SeedCheckDetail | None = None
    sampler_used: SamplerUsedName | None = None
    sampler_fallback_reason: str | None = Field(default=None, min_length=1)
    torsion_supplement: str | None = Field(default=None, min_length=1)
    torsion_supplement_sha256: str | None = Field(default=None, pattern=_SHA256)
    generated_before_truncation: NonNegativeInt | None = None
    truncated_by_ff_energy: bool | None = None
    rmsd_heavy_atom_only: bool | None = None
    dedup_atoms: DedupAtomsName | None = None
    seed_identity_rule: IdentityRule = "exact"
    seed_h_relabel: list[tuple[NonNegativeInt, NonNegativeInt]] = Field(default_factory=list)
    seed_h_moved: list[HMoved] = Field(default_factory=list)
    seed_h_move: list[HMoved] = Field(default_factory=list)
    seed_metal_contacts_formed: list[MetalContact] = Field(default_factory=list)
    seed_metal_contacts_lost: list[MetalContact] = Field(default_factory=list)
    last_frame_identity: LastFrameIdentity | None = None
    sigma_provisional_reason: str | None = None
    crest_version: str | None = Field(default=None, min_length=1)
    crest_binary_sha256: str | None = Field(default=None, pattern=_SHA256)
    crest_method: CrestMethod | None = None
    n_crest_conformers: NonNegativeInt | None = None
    crest_wall_s: NonNegativeFiniteFloat | None = None
    crest_cache_hit: bool | None = None
    crest_block_key: str | None = Field(default=None, pattern=_SHA256)
    crest_frozen_drift_max_angstrom: NonNegativeFiniteFloat | None = None
    crest_translation_only_fit: bool | None = None
    crest_excluded_bond_changed: NonNegativeInt | None = None
    crest_excluded_clash: NonNegativeInt | None = None
    crest_excluded_identity_changed: NonNegativeInt | None = None
    crest_excluded_frozen_drift: NonNegativeInt | None = None
    crest_start_drifts_angstrom: list[NonNegativeFiniteFloat] | None = None
    crest_start_energies_rel_kcal_mol: list[NonNegativeFiniteFloat] | None = None
    coverage: TSCoverage | None = None
    window: TSWindowRecord | None = None
    crest_runtime: CrestRuntimeRecord | None = None
    dedup_pairing: DedupPairingRecord | None = None
    sampler_dedup: DedupRunRecord | None = None

    @property
    def sampler(self) -> SamplerUsedName:
        """The sampler of this ensemble; one without ``sampler_used`` reads as ETKDG."""
        return "etkdg" if self.sampler_used is None else self.sampler_used

    @model_serializer(mode="wrap")
    def _omit_absent_detail(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in (
            "failed_detail",
            "sampler_used",
            "sampler_fallback_reason",
            "torsion_supplement",
            "torsion_supplement_sha256",
            "generated_before_truncation",
            "truncated_by_ff_energy",
            "rmsd_heavy_atom_only",
            "dedup_atoms",
            "sigma_provisional_reason",
            "last_frame_identity",
            "crest_excluded_identity_changed",
            "crest_excluded_frozen_drift",
            "crest_start_drifts_angstrom",
            "crest_start_energies_rel_kcal_mol",
            "coverage",
            "window",
            "dedup_pairing",
            "sampler_dedup",
            *CREST_ENSEMBLE_FIELDS,
        ):
            if getattr(self, name) is None:
                data.pop(name, None)
        for name in (  # the v0.10.4 identity records, left out while empty
            "seed_h_moved",
            "seed_h_move",
            "seed_metal_contacts_formed",
            "seed_metal_contacts_lost",
        ):
            if not getattr(self, name):
                data.pop(name, None)
        return _omit_exact(data, "seed_identity_rule", "seed_h_relabel")

    @model_validator(mode="after")
    def _check_ensemble(self) -> Self:
        _check_identity(self.seed_identity_rule, self.seed_h_relabel)
        if (self.sigma_provisional_reason is not None) != any(
            m.sigma_provisional_reason is not None for m in self.members
        ):
            raise ValueError("sigma_provisional_reason disagrees with the members'")
        if self.G_pathway_hartree is not None and self.failed_reason is not None:
            raise ValueError("G_pathway_hartree and failed_reason are mutually exclusive")
        if not self.members and self.G_pathway_hartree is not None:
            raise ValueError("G_pathway_hartree needs at least one summed member")
        if self.members:
            total = sum(m.weight for m in self.members)
            if abs(total - 1.0) > _WEIGHT_SUM_TOL:
                raise ValueError(f"member weights sum to {total!r}, not 1 within 1e-12")
            indices = [m.index for m in self.members]
            if len(set(indices)) != len(indices):
                raise ValueError(f"duplicate member indices in {indices}")
        return self


class PruningDecision(CoreModel):
    """The outcome of evaluating one ``PathwayPruningRule`` (mission R7, G2).

    Attributes:
        rule_id: The rule evaluated.
        pathways: The two compared pathways.
        ddG_dagger_kcal_mol: Unsigned gap between the pathways, ``None`` when it could not be
            computed (a pathway had no valid member).
        signed_ddG_dagger_kcal_mol: ``"<b>_vs_<a>"`` -> ``G_b - G_a`` (kcal/mol) with ``(a, b)``
            in rule order (mission R7); empty when uncomputed.
        threshold_kcal_mol: The rule's threshold.
        pruned_node_ids: Ids of the pruned nodes, sorted and unique.
        reason: Why the decision came out this way.
        sigma_provisional_reason: Set when the gap rests on a provisional sigma (v0.10.0, R12);
            omitted from a dump while ``None``.
    """

    sigma_provisional_reason: str | None = None
    rule_id: str
    pathways: tuple[str, str]
    ddG_dagger_kcal_mol: NonNegativeFiniteFloat | None
    signed_ddG_dagger_kcal_mol: dict[str, FiniteFloat] = Field(default_factory=dict)
    threshold_kcal_mol: PositiveFiniteFloat
    pruned_node_ids: list[str] = Field(default_factory=list)
    reason: str = Field(min_length=1)

    @model_serializer(mode="wrap")
    def _omit_firm_sigma(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return omit_unset_provisional(handler(self))

    @field_validator("pruned_node_ids")
    @classmethod
    def _sorted_unique(cls, value: list[str]) -> list[str]:
        if value != sorted(set(value)):
            raise ValueError(f"pruned_node_ids must be sorted and unique, got {value}")
        return value

    @model_validator(mode="after")
    def _check_signed(self) -> Self:
        _check_signed_keys(self.signed_ddG_dagger_kcal_mol, self.pathways)
        return self


class PathwaySelectivity(CoreModel):
    """One pathway's line in a ``SelectivityResult``.

    Attributes:
        G_pathway_hartree: The pathway free energy (Eh).
        n_members: Members summed.
        n_excluded: Samples excluded.
        fraction: The pathway's share of the product, in [0, 1].
    """

    G_pathway_hartree: FiniteFloat
    n_members: NonNegativeInt
    n_excluded: NonNegativeInt
    fraction: UnitInterval


class SelectivityResult(CoreModel):
    """ΔΔG‡, the rate ratio and the selectivity of competing pathways (mission US-004).

    Attributes:
        ddG_dagger_kcal_mol: Gap between the minor and the major pathway (>= 0).
        signed_ddG_dagger_kcal_mol: ``"<b>_vs_<a>"`` -> ``G_b - G_a`` (kcal/mol), both names in
            ``per_pathway`` (mission R7); never empty.
        ratio: ``exp(ddG/RT)``, major over minor (>= 1); ``inf`` only when that overflows a float.
        selectivity_percent: ``100 (r - 1)/(r + 1)``, in [0, 100].
        kind: ``ee``, ``de`` or ``regio``.
        major_pathway: The lowest-barrier pathway.
        temperature_k: Temperature (K).
        per_pathway: Each pathway's free energy, counts and fraction.
        pruning: The pruning decision, if a rule was evaluated.
        sigma_provisional_reason: Set when a compared pathway rests on a provisional sigma
            (v0.10.0, R12); omitted from a dump while ``None``.
    """

    ddG_dagger_kcal_mol: NonNegativeFiniteFloat
    signed_ddG_dagger_kcal_mol: dict[str, FiniteFloat]
    ratio: Annotated[float, Field(ge=1.0, allow_inf_nan=True)]
    selectivity_percent: Annotated[float, Field(ge=0.0, le=100.0, allow_inf_nan=False)]
    kind: SelectivityKind
    major_pathway: str
    temperature_k: PositiveFiniteFloat
    per_pathway: dict[str, PathwaySelectivity] = Field(min_length=2)
    pruning: PruningDecision | None = None
    sigma_provisional_reason: str | None = None

    @model_serializer(mode="wrap")
    def _omit_firm_sigma(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return omit_unset_provisional(handler(self))

    @model_validator(mode="after")
    def _check_result(self) -> Self:
        if self.major_pathway not in self.per_pathway:
            raise ValueError(f"major_pathway {self.major_pathway!r} is not in per_pathway")
        if not self.signed_ddG_dagger_kcal_mol:
            raise ValueError("signed_ddG_dagger_kcal_mol must not be empty")
        _check_signed_keys(self.signed_ddG_dagger_kcal_mol, self.per_pathway)
        return self
