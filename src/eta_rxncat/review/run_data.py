"""The ``RunRecord`` exporter input and the versioned ``RunData`` v1 contract (v0.7.0, slice 07).

``RunData`` is the one public document every view reads (mission R12, R15): self-contained, every
unit in its key, ids referenced by id, reason **codes** only, never a message, path, user name,
host name or timestamp. It embeds no core model, so its JSON Schema comes from these classes alone.

``RunData`` is the strict writer (unknown keys refused, ``schema_version`` exactly 1).
``read_run_data`` is the lenient reader: a parallel model tree that ignores unknown keys and
refuses a later version.
"""

import json
import math
import types
from collections.abc import Iterable
from typing import Annotated, Any, Literal, Self, Union, get_args, get_origin

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    FiniteFloat,
    SerializerFunctionWrapHandler,
    StrictInt,
    create_model,
    field_serializer,
    field_validator,
    model_serializer,
    model_validator,
)

from eta_rxncat.core import (
    BondChangeKind,
    BondMotionCheck,
    CrestMethod,
    CrestRuntimeRecord,
    EngineIdentity,
    FallbackRecord,
    FrozenAtoms,
    GraftRecord,
    LastFrameIdentity,
    MolecularState,
    OptimizerIdentity,
    SelectivityResult,
    ThermoAnalysisOptions,
    TSEnsemble,
    TSValidationOptions,
)

SCHEMA_VERSION = 1
"""The ``RunData`` version this module writes."""

CHANGES: tuple[tuple[int, str], ...] = (
    (1, "First version (eta-rxncat v0.7.0)."),
    (
        1,
        "v0.8.0: optional network, cycles and run_summary sections, and a missing "
        "trajectory's missing_reason.",
    ),
    (1, "v0.9.0: optional topology and conformers sections."),
    (
        1,
        "v0.10.0: optional sampler_used and sampler_fallback_reason on conformer sets, and "
        "those plus frozen_atoms on candidates.",
    ),
    (1, "v0.10.0: optional accepted_h_relabel on sample dispositions."),
    (1, "v0.10.0: sampler_used may be crest on candidates, with an optional crest block."),
    (1, "v0.10.1: optional case section."),
    (1, "v0.10.1: sampler_used may be seeds_only on conformer sets and candidates."),
    (
        1,
        "v0.10.4: optional chemistry (identity reason, moved H, metal contacts) on topology "
        "entries and sample dispositions, optional last_frame_identity on candidates, and "
        "optional crest_excluded_identity_changed on the crest block.",
    ),
    (
        1,
        "v0.10.4: optional coverage, window and ensemble_flags on candidates, "
        "crest_excluded_frozen_drift, crest_start_drifts_angstrom and "
        "crest_start_energies_rel_kcal_mol on the crest block, sampling_energy_rel_kcal_mol on "
        "members, and flags, shipped_eta_value_kcal_mol and margin_kcal_mol on case rows.",
    ),
    (1, "v0.10.5: optional charge and spin_multiplicity on network nodes."),
    (
        1,
        "v0.10.5: optional bond_motion (G-E) on TS identities and members, and optional "
        "bond_motion_by_template on runs.",
    ),
)
"""``(schema_version, what changed)``, oldest first."""

Code = Annotated[str, Field(pattern=r"^[A-Za-z0-9_.:+=,@-]+$")]
"""A reason or label code: no spaces and no slashes, so no message and no path fits."""

StageKeyHex = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
"""A stage key: the store's primary key (sha256 hex)."""

Name = Annotated[str, Field(min_length=1)]
UnitInterval = Annotated[float, Field(ge=0.0, le=1.0)]
NonNegative = Annotated[float, Field(ge=0.0)]
Count = Annotated[StrictInt, Field(ge=0)]
Index = Annotated[StrictInt, Field(ge=0)]
Positive = Annotated[StrictInt, Field(ge=1)]
Xyz = list[list[FiniteFloat]]

TrajectoryKind = Literal["pre_relax", "ts_search", "endpoint_opt"]
GateUnit = Literal["angstrom", "kcal_mol", "hartree", "cm1", "count", "fraction"]
SampleKind = Literal["member", "merged", "excluded", "fell_through"]
EndpointKind = Literal["kept", "superseded_by_push", "dropped", "not_recorded"]
NetworkNodeKind = Literal[
    "reactant", "intermediate", "transition_state", "product", "off_cycle_sink"
]
NetworkNodeStatus = Literal["computed", "pruned", "failed", "stopped", "unbound"]
RunTaskStatus = Literal["computed", "cached", "pruned", "failed", "stopped", "skipped_upstream"]
StallStageKind = Literal["constrained_preopt", "geometry_opt"]
StallBudgetKind = Literal["startup", "inactivity"]


class UnsupportedRunDataVersion(ValueError):
    """The document's ``schema_version`` is newer than this reader understands."""


def _without(data: dict[str, Any], absent: Iterable[str]) -> dict[str, Any]:
    """Return ``data`` without the keys of ``absent`` that hold ``None`` or an empty list."""
    for key in absent:
        if data.get(key) in (None, []):
            data.pop(key, None)
    return data


# --- RunRecord: the exporter's input ---------------------------------------------------------


class _Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class RecordSpecies(_Record):
    """A species the run refers to by id.

    Attributes:
        species_id: Unique id.
        label: Display label.
        state: The structure: symbols and atom order of every row that refers to it.
    """

    species_id: Name
    label: Name
    state: MolecularState


class RecordCandidate(_Record):
    """One enumerated candidate (an ``EnumeratedCandidate`` by id) and its graft records.

    Attributes:
        candidate_id: The candidate id.
        entry_ids_by_site: The library entry chosen at each site.
        records: Every graft record behind the candidate, refusals included.
    """

    candidate_id: Name
    entry_ids_by_site: dict[str, str]
    records: list[GraftRecord] = Field(default_factory=list)


class RecordSample(_Record):
    """The cached rows of one TS sample of one template.

    Attributes:
        template_id: The (grafted) template whose ensemble the sample belongs to.
        sample_index: The sample's index in that ensemble; 0 is the seed.
        source: ``seed``, ``fragment_embed:<k>`` or ``perturb:<k>``.
        species_id: The species giving the rows' symbols and atom order.
        pre_relax_key: The ``constrained_preopt`` row, if the sample was pre-relaxed.
        ts_opt_key: The ``ts_opt`` row, if the sample was searched.
        frequency_key: The ``frequency`` row at the found TS, if computed.
    """

    template_id: Name
    sample_index: Index
    source: Code
    species_id: Name
    pre_relax_key: StageKeyHex | None = None
    ts_opt_key: StageKeyHex | None = None
    frequency_key: StageKeyHex | None = None


class RecordFrequencyDisposition(_Record):
    """What the species run did with one ``frequency`` row (``FrequencyDisposition``).

    Attributes:
        frequency_key: The row.
        kind: ``kept``, ``superseded_by_push`` or ``dropped``.
        reason: The run's drop reason, for a dropped row.
        superseded_by_key: The pushed row, for a superseded one.
    """

    frequency_key: StageKeyHex
    kind: Literal["kept", "superseded_by_push", "dropped"]
    reason: Code | None = None
    superseded_by_key: StageKeyHex | None = None


class RecordEndpoint(_Record):
    """The cached rows of one endpoint (reactant) species run.

    Attributes:
        species_id: The species.
        opt_keys: Its ``geometry_opt`` rows.
        frequency_keys: Its ``frequency`` rows.
        frequency_dispositions: What the run did with them; ``None`` in an older record, and
            then left out of the serialised form.
    """

    species_id: Name
    opt_keys: list[StageKeyHex] = Field(default_factory=list)
    frequency_keys: list[StageKeyHex] = Field(default_factory=list)
    frequency_dispositions: list[RecordFrequencyDisposition] | None = None

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.frequency_dispositions is None:
            data.pop("frequency_dispositions", None)
        return data


class BondMotionOptions(_Record):
    """G-E's inputs of one template (v0.10.5, ADR-0103), so the export judges as the run did.

    Attributes:
        breaking_bonds: The template's breaking pairs, each ``(i, j)`` with ``i < j``, sorted.
        min_bond_motion_score: Its least per-bond score.
    """

    breaking_bonds: list[tuple[Index, Index]] = Field(min_length=1)
    min_bond_motion_score: Annotated[float, Field(gt=0.0, le=1.0)]


class RecordRun(_Record):
    """One candidate x pathway x engine unit.

    Attributes:
        candidate_id: The candidate.
        pathway: The pathway label.
        engine: The engine that ran it.
        optimizers: The optimizers it used.
        species_id: The unit's transition-state species (its charge and multiplicity).
        analysis: The normal-mode options the run gated its frequencies with.
        fallback: The fallback record of the pathway's node.
        ensemble: The TS ensemble, when a template yielded one.
        stall_cap_reached_bool: Whether sampling stopped at the stall cap.
        dG_dagger_kcal_mol: Activation free energy, if computed.
        samples: The rows of every TS sample.
        endpoints: The rows of every endpoint species.
        validation: The thresholds the run validated its transition states with; ``None``
            means the defaults, and is left out of the serialised form.
        frozen_atoms: The atoms held while sampling and pre-relaxing, with their reasons
            (v0.10.0); ``None`` in an older record, and then left out.
        validation_by_template: The thresholds of each template whose thresholds
            ``validation`` does not give (v0.10.1: each template has its own forming window);
            an empty map is left out of the serialised form.
        failed_last_frame_identity: When no template was chosen, the first-ranked attempt's
            failed search's last frame against its SI graph (v0.10.4, R20b); left out when
            absent, and always absent when a template was chosen.
        bond_motion_by_template: G-E's inputs of each template that opts in (v0.10.5); an
            empty map is left out of the serialised form.
    """

    candidate_id: Name
    pathway: Name
    engine: EngineIdentity
    optimizers: list[OptimizerIdentity] = Field(default_factory=list)
    species_id: Name
    analysis: ThermoAnalysisOptions
    fallback: FallbackRecord
    ensemble: TSEnsemble | None = None
    stall_cap_reached_bool: bool = False
    dG_dagger_kcal_mol: FiniteFloat | None = None
    samples: list[RecordSample] = Field(default_factory=list)
    endpoints: list[RecordEndpoint] = Field(default_factory=list)
    validation: TSValidationOptions | None = None
    frozen_atoms: FrozenAtoms | None = None
    validation_by_template: dict[str, TSValidationOptions] = Field(default_factory=dict)
    failed_last_frame_identity: LastFrameIdentity | None = None
    bond_motion_by_template: dict[str, BondMotionOptions] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if not self.bond_motion_by_template:
            data.pop("bond_motion_by_template", None)
        if self.failed_last_frame_identity is None:
            data.pop("failed_last_frame_identity", None)
        if self.validation is None:
            data.pop("validation", None)
        if self.frozen_atoms is None:
            data.pop("frozen_atoms", None)
        if not self.validation_by_template:
            data.pop("validation_by_template", None)
        return data


class RecordSelectivity(_Record):
    """The selectivity result of one candidate on one engine.

    Attributes:
        candidate_id: The candidate.
        engine: The engine that scored it.
        result: The selectivity result.
    """

    candidate_id: Name
    engine: EngineIdentity
    result: SelectivityResult

    @field_serializer("result", mode="wrap", when_used="json")
    def _infinite_ratio(
        self, result: SelectivityResult, handler: SerializerFunctionWrapHandler
    ) -> Any:
        """Write an infinite ``ratio`` as ``"Infinity"``, which reads back as ``inf``.

        JSON has no infinity and the default writes ``null``, which does not read back. The
        record's ``ser_json_inf_nan`` does not reach a nested core model, hence this serializer.
        """
        data = handler(result)
        if math.isinf(result.ratio):
            data["ratio"] = "Infinity"
        return data


class RecordUnitRef(_Record):
    """A reference to one ``RecordRun``."""

    candidate_id: Name
    pathway: Name
    engine: EngineIdentity


class RecordGate(_Record):
    """One mechanics gate, as the run judged it.

    Attributes:
        gate_id: The gate's code.
        unit_ref: The run it judged; ``None`` for a gate over the whole record.
        pass_bool: Whether it passed.
        value: The measured value, if it has one.
        unit: The unit of ``value`` and ``threshold``.
        threshold: The threshold, if it has one.
        detail_code: A code explaining the verdict.
    """

    gate_id: Code
    unit_ref: RecordUnitRef | None = None
    pass_bool: bool
    value: FiniteFloat | None = None
    unit: GateUnit | None = None
    threshold: FiniteFloat | None = None
    detail_code: Code | None = None


class RunRecord(_Record):
    """What ran: the input of ``export_run_data``, which resolves its rows from a store.

    Attributes:
        record_version: Version of this input model (not of ``RunData``).
        species: Every species referred to by id.
        candidates: The enumerated candidates.
        runs: One entry per candidate x pathway x engine.
        selectivity: Selectivity results per candidate and engine.
        gates: Mechanics gates.
    """

    record_version: Literal[1] = 1
    species: list[RecordSpecies] = Field(default_factory=list)
    candidates: list[RecordCandidate] = Field(default_factory=list)
    runs: list[RecordRun] = Field(default_factory=list)
    selectivity: list[RecordSelectivity] = Field(default_factory=list)
    gates: list[RecordGate] = Field(default_factory=list)


# --- RunData: the public contract ------------------------------------------------------------


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class EngineEntry(_Strict):
    """An engine identity: tag, version and, for a model engine, its content-hashed model id."""

    engine_id: Name
    name: Code
    version: Name
    model: Name | None

    @field_validator("version", "model")
    @classmethod
    def _no_path(cls, value: str | None) -> str | None:
        if value is not None and (value.startswith(("/", "~")) or "\\" in value):
            raise ValueError("an engine identity must not be a file path")
        return value


class OptimizerEntry(_Strict):
    """An optimizer identity."""

    name: Code
    version: Code


class ThermoOptionsEntry(_Strict):
    """The normal-mode and symmetry tolerances of a run."""

    thermo_options_id: Name
    imag_tol_cm1: NonNegative
    sym_tol_angstrom: NonNegative
    linear_tol_angstrom: NonNegative
    max_automorphisms: Positive


class StageKeyEntry(_Strict):
    """One stage row the document was exported from."""

    stage_kind: Literal["constrained_preopt", "ts_opt", "frequency", "geometry_opt"]
    stage_key: StageKeyHex


class Provenance(_Strict):
    """Where the document came from; the store is named by its file name only."""

    eta_version: Name
    store_file_name: Annotated[str, Field(min_length=1, pattern=r"^[^/\\]+$")]
    engines: list[EngineEntry]
    optimizers: list[OptimizerEntry]
    thermo_options: list[ThermoOptionsEntry]
    stage_keys: list[StageKeyEntry]


class Species(_Strict):
    """One species: atom identity and its input geometry."""

    species_id: Name
    label: Name
    symbols: list[Code]
    coordinates_angstrom: Xyz
    charge: StrictInt
    spin_multiplicity: Positive
    active_atom_indices: list[Index]


class ImaginaryMode(_Strict):
    """An imaginary mode: the Cartesian displacement per atom, unit length over all components.

    The displacement is a direction; a viewer scales it. Its sign is fixed so that the component
    of largest magnitude is positive.
    """

    frequency_cm1: FiniteFloat
    displacements_angstrom: Xyz


class FrequencyCompleted(_Strict):
    """Frequencies recomputed from the stored Hessian with the run's own options."""

    status: Literal["completed"]
    frequency_id: Name
    species_id: Name
    stage_key: StageKeyHex
    coordinates_angstrom: Xyz
    frequencies_cm1: list[FiniteFloat]
    n_imaginary: Count
    imag_tol_cm1: NonNegative
    imaginary_modes: list[ImaginaryMode]


class FrequencyFailed(_Strict):
    """A frequency row that records a failure."""

    status: Literal["failed"]
    frequency_id: Name
    species_id: Name
    stage_key: StageKeyHex
    failed_code: Code


class FrequencyMissing(_Strict):
    """A frequency row the store does not hold; it is never recomputed."""

    status: Literal["missing"]
    frequency_id: Name
    species_id: Name
    stage_key: StageKeyHex


FrequencyEntry = Annotated[
    FrequencyCompleted | FrequencyFailed | FrequencyMissing, Field(discriminator="status")
]


class Frame(_Strict):
    """One geometry an optimizer evaluated."""

    coordinates_angstrom: Xyz
    energy_hartree: FiniteFloat
    max_gradient_hartree_per_bohr: NonNegative
    accepted_bool: bool | None
    ladder_step: Code | None


class Convergence(_Strict):
    """How an optimization ended; ``None`` where the stored row holds no such number."""

    converged_bool: bool
    failed_code: Code | None
    n_steps: Count | None
    n_engine_calls: Count | None
    final_energy_hartree: FiniteFloat | None
    final_max_gradient_hartree_per_bohr: NonNegative | None
    recovery_steps: list[Code]


class TrajectoryStored(_Strict):
    """The stored frames of one optimization, possibly decimated.

    ``frames`` keeps every ``decimation_stride``-th frame and the last one; ``n_frames_total`` is
    the full count in the store. A row without frames has none (no trajectory stored).
    """

    status: Literal["stored"]
    trajectory_id: Name
    kind: TrajectoryKind
    species_id: Name
    label: Name
    stage_key: StageKeyHex
    frames: list[Frame]
    n_frames_total: Count
    decimation_stride: Positive
    convergence: Convergence


class TrajectoryMissing(_Strict):
    """An optimization row the store does not hold."""

    status: Literal["missing"]
    trajectory_id: Name
    kind: TrajectoryKind
    species_id: Name
    label: Name
    stage_key: StageKeyHex
    missing_reason: Code | None = Field(
        default=None,
        description=(
            "Set when the run stopped this optimization for a stall, which writes no row "
            "(pre_relax_failed:OptimizerStallError, graft_pre_relax_stall or "
            "optimizer_worker_died); without it the row is simply absent. Left out when null."
        ),
    )

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.missing_reason is None:
            data.pop("missing_reason", None)
        return data


TrajectoryEntry = Annotated[TrajectoryStored | TrajectoryMissing, Field(discriminator="status")]


class FallbackAttemptCode(_Strict):
    """One template tried as the TS seed, with the reason as a code."""

    template_id: Name
    rank: Positive
    outcome: Literal["chosen", "fell_through", "stopped"]
    reason_code: Code | None


class GraftRefusal(_Strict):
    """A graft onto the pathway's node that was refused."""

    template_id: Name
    site_id: Name
    entry_id: Name
    reason_code: Code


class Member(_Strict):
    """One summed TS conformer and its rows."""

    member_index: Index
    source: Code
    weight_fraction: UnitInterval
    gibbs_free_energy_hartree: FiniteFloat
    degeneracy: Positive
    rmsd_to_seed_angstrom: NonNegative
    frequency_id: Name | None
    trajectory_ids: list[Name]
    sigma_provisional_reason: Code | None = None
    sampling_energy_rel_kcal_mol: NonNegative | None = None

    @model_serializer(mode="wrap")
    def _omit_firm_sigma(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(handler(self), ("sigma_provisional_reason", "sampling_energy_rel_kcal_mol"))


class Clash(_Strict):
    """The clashing atom pair of a seed check."""

    i: Index
    j: Index
    distance_angstrom: NonNegative
    ratio: NonNegative


class FormingDistance(_Strict):
    """One forming bond's length at the transition state."""

    i: Index
    j: Index
    distance_angstrom: NonNegative


class TSIdentity(_Strict):
    """The validator's verdict on one stored Hessian, recomputed with the run's own options.

    ``imaginary_frequency_cm1``, ``forming_overlap``, ``active_core_ke_fraction`` and
    ``in_phase_bool`` are ``None`` without an imaginary mode.
    ``min_forming_stretch_overlap`` (the per-TS threshold) and ``max_non_reaction_overlap`` are
    set only under a threshold other than the default, and omitted when ``None`` (v0.10.3).
    ``bond_motion`` holds G-E's measures for a template that opts in (v0.10.5, ADR-0103); then
    ``forming_overlap`` stays the forming-only overlap and the gate reads the signed one. It is
    omitted when ``None``.
    """

    n_imaginary: Count
    imaginary_frequency_cm1: FiniteFloat | None
    forming_overlap: NonNegative | None
    active_core_ke_fraction: NonNegative | None
    forming_distances: list[FormingDistance]
    in_phase_bool: bool | None
    passed_bool: bool
    reason_codes: list[Code]
    min_forming_stretch_overlap: NonNegative | None = None
    max_non_reaction_overlap: NonNegative | None = None
    bond_motion: BondMotionCheck | None = None

    @model_serializer(mode="wrap")
    def _omit_default_overlap(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("min_forming_stretch_overlap", "max_non_reaction_overlap", "bond_motion"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data


class MetalContact(_Strict):
    """A metal-heavy pair a structure gained or lost against its SI graph (v0.10.4).

    Recorded, never gated. The atoms are named ``<symbol><0-based index>``.
    """

    atoms: list[Name]
    distance_reference_angstrom: FiniteFloat
    distance_found_angstrom: FiniteFloat


class StructureIdentity(_Strict):
    """What the identity rule found in one structure (v0.10.4); every list is omitted while empty.

    ``reason_code`` is the closed reason a structure is not its SI graph's chemistry. ``h_moved``
    holds ``[H, reference parent, found parent]`` per hydrogen whose neighbour changed, and
    ``h_move`` ``[H, from, to]`` per declared move it made.
    """

    reason_code: Code | None = None
    h_moved: list[list[Name]] = Field(default_factory=list)
    h_move: list[list[Name]] = Field(default_factory=list)
    metal_contacts_formed: list[MetalContact] = Field(default_factory=list)
    metal_contacts_lost: list[MetalContact] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_empty(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(
            handler(self),
            ("reason_code", "h_moved", "h_move", "metal_contacts_formed", "metal_contacts_lost"),
        )


class SampleDisposition(_Strict):
    """Whether one transition-state sample fed the result, and why not.

    ``merged_into_index`` is set for ``merged`` and ``weight_fraction`` for ``member``;
    ``clash``, ``bonds_formed`` and ``bonds_broken`` hold a seed check's finding.
    ``accepted_h_relabel`` (v0.10.0) holds the ``(label, found index)`` pairs of a sample accepted
    as its reference's chemistry with hydrogens relabelled; omitted when ``None``.
    """

    template_id: Name
    sample_index: Index
    source: Code
    frequency_id: Name | None = None
    kind: SampleKind
    reason_code: Code | None = None
    merged_into_index: Index | None = None
    weight_fraction: UnitInterval | None = None
    clash: Clash | None = None
    bonds_formed: list[tuple[Index, Index]] | None = None
    bonds_broken: list[tuple[Index, Index]] | None = None
    identity: TSIdentity | None = None
    accepted_h_relabel: list[tuple[Index, Index]] | None = None
    chemistry: StructureIdentity | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_relabel(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.accepted_h_relabel is None:
            data.pop("accepted_h_relabel", None)
        if self.chemistry is None:
            data.pop("chemistry", None)
        return data


class EndpointDisposition(_Strict):
    """Whether one minimum's frequency row fed the result; ``not_recorded`` in older records."""

    frequency_id: Name
    kind: EndpointKind
    reason_code: Code | None = None
    superseded_by_frequency_id: Name | None = None


class CrestSampling(_Strict):
    """What CREST ran and what eta dropped for one ensemble (v0.10.0, R29).

    The fields are ``TSEnsemble``'s of the same names; the two optional ones are omitted when
    ``None``.
    """

    crest_version: Code
    crest_binary_sha256: StageKeyHex
    crest_method: CrestMethod
    n_crest_conformers: Count
    crest_wall_s: NonNegative
    crest_cache_hit: bool
    crest_frozen_drift_max_angstrom: NonNegative
    crest_excluded_bond_changed: Count
    crest_excluded_clash: Count
    crest_runtime: CrestRuntimeRecord
    crest_translation_only_fit: bool | None = None
    crest_excluded_identity_changed: Count | None = None
    crest_excluded_frozen_drift: Count | None = None
    crest_start_drifts_angstrom: list[NonNegative] | None = None
    crest_start_energies_rel_kcal_mol: list[NonNegative] | None = None

    @model_serializer(mode="wrap")
    def _omit_rotating_fit(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(
            handler(self),
            (
                "crest_translation_only_fit",
                "crest_excluded_identity_changed",
                "crest_excluded_frozen_drift",
                "crest_start_drifts_angstrom",
                "crest_start_energies_rel_kcal_mol",
            ),
        )


class EnsembleCoverage(_Strict):
    """What one TS ensemble searched and kept (v0.10.4, R17); ``TSCoverage``'s fields."""

    crest_conformers: Count | None = None
    distinct_starts: Count
    starts_searched: Count
    max_research_reached_bool: bool
    refused_starts_by_reason: dict[Code, Count] = Field(default_factory=dict)
    excluded_by_reason: dict[Code, Count] = Field(default_factory=dict)
    members_kept: Count
    members_in_window: Count
    lowest_is_seed_bool: bool
    automorphism_count: Positive | None = None
    dedup_basis: Literal["all_atoms", "heavy_only_metal", "heavy_only_fallback"] | None = None

    @model_serializer(mode="wrap")
    def _omit_empty(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in (
            "crest_conformers",
            "refused_starts_by_reason",
            "excluded_by_reason",
            "automorphism_count",
            "dedup_basis",
        ):
            if getattr(self, name) in (None, {}):
                data.pop(name, None)
        return data


class PreOptWindow(_Strict):
    """The pre-optimisation window of one ensemble and its basis (v0.10.4, R18)."""

    pre_opt_window_kcal_mol: NonNegative
    pre_opt_window_basis_kcal_mol: NonNegative | None = None
    pre_opt_window_margin_kcal_mol: NonNegative | None = None
    sampling_level: Code
    gated_level: Code

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(
            handler(self),
            tuple(
                name
                for name in ("pre_opt_window_basis_kcal_mol", "pre_opt_window_margin_kcal_mol")
                if getattr(self, name) is None
            ),
        )


ENSEMBLE_FLAGS = (
    "kept_members_le_1",
    "identity_loss_over_half",
    "max_research_reached",
)
"""The ensemble flags a candidate can carry (v0.10.4, RT-10); ``value_moved_over_margin`` is a
case row's (``CaseRow.flags``), because it compares with the shipped row's value."""


class Candidate(_Strict):
    """One candidate x pathway x engine unit.

    ``dG_dagger_kcal_mol`` is the run's activation free energy. ``ddG_dagger_kcal_mol`` is the
    gap of the candidate's selectivity result on this engine (minor minus major pathway), the same
    on every pathway it compares. ``graft_rmsd_angstrom`` is the largest alignment RMSD of the
    grafts behind the chosen template. ``frequency_ids`` and ``trajectory_ids`` are the
    transition-state samples; the ``endpoint_*`` ids are the minima. The two disposition
    lists say, per sample and per minimum row, whether it fed the result; each is left out of the
    serialised form when empty.
    """

    candidate_entry_id: Name
    candidate_id: Name
    entry_ids_by_site: dict[str, str]
    pathway: Name
    node_id: Name
    engine_id: Name
    thermo_options_id: Name
    species_id: Name
    charge: StrictInt
    spin_multiplicity: Positive
    template_rank_used: Positive | None
    chosen_template_id: Name | None
    stop_reason_code: Code | None
    fallback_attempts: list[FallbackAttemptCode]
    graft_refusals: list[GraftRefusal]
    dG_dagger_kcal_mol: FiniteFloat | None
    ddG_dagger_kcal_mol: NonNegative | None
    graft_rmsd_angstrom: NonNegative | None
    stall_cap_reached_bool: bool
    members: list[Member]
    frequency_ids: list[Name]
    trajectory_ids: list[Name]
    endpoint_frequency_ids: list[Name]
    endpoint_trajectory_ids: list[Name]
    sample_dispositions: list[SampleDisposition] = Field(default_factory=list)
    endpoint_dispositions: list[EndpointDisposition] = Field(default_factory=list)
    sampler_used: Literal["etkdg", "openconf", "etkdg_fallback", "crest", "seeds_only"] | None = (
        None
    )
    sampler_fallback_reason: Code | None = None
    frozen_atoms: FrozenAtoms | None = None
    sigma_provisional_reason: Code | None = None
    crest: CrestSampling | None = None
    last_frame_identity: StructureIdentity | None = None
    coverage: EnsembleCoverage | None = None
    window: PreOptWindow | None = None
    ensemble_flags: list[
        Literal["kept_members_le_1", "identity_loss_over_half", "max_research_reached"]
    ] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_empty(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(
            handler(self),
            (
                "sample_dispositions",
                "endpoint_dispositions",
                "sampler_used",
                "sampler_fallback_reason",
                "frozen_atoms",
                "sigma_provisional_reason",
                "crest",
                "last_frame_identity",
                "coverage",
                "window",
                "ensemble_flags",
            ),
        )


class Gate(_Strict):
    """A mechanics gate; ``value`` and ``threshold`` are in ``unit``."""

    gate_id: Code
    candidate_entry_id: Name | None
    pass_bool: bool
    value: FiniteFloat | None
    unit: GateUnit | None
    threshold: FiniteFloat | None
    detail_code: Code | None


class NetworkNode(_Strict):
    """One node of the reaction network.

    ``tier`` is the node's priority. ``g_hartree_by_level`` is keyed by level id; there is no
    network-wide relative energy, because the nodes differ in stoichiometry. Relative energies are
    the cycles'. ``charge`` and ``spin_multiplicity`` are the node's (v0.10.5); the exporter sets
    them only for a charged or open-shell node, and both are omitted while ``None``.
    """

    id: Name
    kind: NetworkNodeKind
    tier: Positive
    pathway: Name | None
    status: NetworkNodeStatus
    template_id_used: Name | None
    g_hartree_by_level: dict[str, FiniteFloat]
    sigma_provisional_reason: Code | None = None
    charge: StrictInt | None = None
    spin_multiplicity: Positive | None = None

    @model_serializer(mode="wrap")
    def _omit_firm_sigma(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(handler(self), ("sigma_provisional_reason", "charge", "spin_multiplicity"))


class NetworkEdge(_Strict):
    """A directed edge of the graph, for the view only."""

    source: Name
    target: Name


class NetworkTier(_Strict):
    """The nodes of one priority tier."""

    tier: Positive
    node_ids: list[Name]


class NetworkPruning(_Strict):
    """The decision of one pathway pruning rule, with its reason as a code.

    ``reason_code`` is ``no_valid_member:<pathway>``, ``ddG_dagger_above_threshold`` (the gap
    exceeds the threshold; ``pruned_node_ids`` says whether anything was pruned, which may be
    nothing) or ``ddG_dagger_not_above_threshold``.
    """

    rule_id: Name
    pathways: list[Name]
    ddG_dagger_kcal_mol: NonNegative | None
    signed_ddG_dagger_kcal_mol: dict[str, FiniteFloat]
    threshold_kcal_mol: FiniteFloat
    pruned_node_ids: list[Name]
    reason_code: Code
    sigma_provisional_reason: Code | None = None

    @model_serializer(mode="wrap")
    def _omit_firm_sigma(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(handler(self), ("sigma_provisional_reason",))


class Network(_Strict):
    """The reaction network of a run: the graph and each node's outcome."""

    nodes: list[NetworkNode]
    edges: list[NetworkEdge]
    tiers: list[NetworkTier]
    pruning: list[NetworkPruning]


class CycleResult(_Strict):
    """The energetic-span analysis of one catalytic cycle at one level.

    ``delta_g_rxn_kcal_mol`` is the reaction free energy, a finite number, or ``null`` only when
    the analysis was refused (``refused_reason`` is set) before a finite value existed.
    ``g_rel_kcal_mol_by_state`` is relative to the first state; ``x_tof_by_state`` is the degree
    of turnover-frequency control. ``state_keys`` are the states in the plan's order, keyed as in
    the two dicts (the node id, ``@<position>`` on a repeat); it is left out of older documents,
    whose order is unknown.
    """

    cycle_id: Name
    energy_level_id: Name
    temperature_k: FiniteFloat
    delta_g_rxn_kcal_mol: FiniteFloat | None
    g_rel_kcal_mol_by_state: dict[str, FiniteFloat]
    energetic_span_kcal_mol: FiniteFloat | None
    tdi_node_id: Name | None
    tdts_node_id: Name | None
    tdts_before_tdi_bool: bool | None
    tof_span_per_s: FiniteFloat | None
    tof_sos_per_s: FiniteFloat | None
    x_tof_by_state: dict[str, FiniteFloat]
    refused_reason: Code | None
    notes_codes: list[Code]
    state_keys: list[Name] | None = None

    @model_serializer(mode="wrap")
    def _omit_absent(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.state_keys is None:
            data.pop("state_keys", None)
        return data

    @model_validator(mode="after")
    def _check_delta_g(self) -> Self:
        if self.delta_g_rxn_kcal_mol is None and self.refused_reason is None:
            raise ValueError("delta_g_rxn_kcal_mol is null without a refused_reason")
        return self

    @model_validator(mode="after")
    def _check_state_keys(self) -> Self:
        if self.state_keys is None:
            return self
        known = _require_unique("state key", self.state_keys)
        _require_known(
            "cycle state",
            [*self.g_rel_kcal_mol_by_state, *self.x_tof_by_state],
            known,
        )
        return self


class StallEntry(_Strict):
    """One optimization stopped for a stall.

    ``sample_index`` is the transition-state sample index or the conformer id. The budget fields
    are ``null`` for a graft stall (``graft_pre_relax_stall``), which only its fallback attempt
    records.
    """

    node_id: Name
    template_id: Name | None
    level_id: Name
    stage_kind: StallStageKind
    sample_index: Index | None
    code: Code
    budget_kind: StallBudgetKind | None
    budget_s: FiniteFloat | None
    last_gap_s: FiniteFloat | None


class RunSummary(_Strict):
    """What the run did, in counts.

    ``task_counts`` holds the tasks of each status that occurs. ``cache_hits`` is the number of
    stage keys of ``cached`` tasks, a **lower bound**: a hit inside a task that also computed is
    not counted.
    """

    task_counts: dict[RunTaskStatus, Count]
    rows_created: Count
    cache_hits: Count
    engine_calls: Count
    inert_pruning_rule_ids: list[Name]
    stalls: list[StallEntry]


class TopologyChange(_Strict):
    """One bond that differs from the reference graph, its atoms named by symbol and index.

    ``allowed_bool`` is true for a change the audit expects (a transition state's forming bond).
    """

    atoms: list[Name]
    kind: BondChangeKind
    distance_start_angstrom: FiniteFloat | None
    distance_end_angstrom: FiniteFloat
    allowed_bool: bool


class TopologyEntry(_Strict):
    """One covalent-topology audit of one structure (v0.9.0, R11).

    The fields are the audit record's; atoms are named ``<symbol><0-based index>`` (``C3``). Bond
    lists are not stored: the counts and the changes are.
    """

    node_id: Name
    template_id: Name | None
    component_index: Index | None
    level_id: Name
    stage_kind: Code
    member_index: Index
    check: Code
    role: Code
    start_matches_declared_bool: bool | None
    intact_bool: bool
    n_bonds_reference: Count
    n_bonds_end: Count
    fragments_reference: Positive
    fragments_end: Positive
    changes: list[TopologyChange]
    allowed_changes: list[list[Name]]
    disposition: Code
    reason_code: Code | None
    chemistry: StructureIdentity | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_chemistry(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        return _without(handler(self), ("chemistry",))


class ConformerMember(_Strict):
    """One conformer of a species ensemble, or one row of a record that did not keep weights.

    ``member_index`` is ``None`` for a dropped conformer. ``g_rel_kcal_mol`` (quasi-RRHO, Grimme
    2012, DOI 10.1002/chem.201200497) and ``boltzmann_weight`` are ``None`` when the record did not
    store them or the conformer was dropped. ``disposition`` is ``kept`` or the drop's reason code.
    ``frequency_id`` names the entry of ``frequencies`` whose stage key is the member's recorded
    ``frequency_key`` (T15). The export sets it on the set's lowest member only, the one the mode
    table shows; it is ``None`` for every other member, for a dropped one and for a record that did
    not store the key.
    """

    member_index: Index | None
    g_rel_kcal_mol: FiniteFloat | None
    boltzmann_weight: UnitInterval | None
    disposition: Code
    frequency_id: Name | None = None


class ConformerSet(_Strict):
    """The conformers of one species at one level, with their weights when the run recorded them.

    ``weights_recorded_bool`` is false for a record written before v0.9.0 (no stored ensemble):
    its members then come from the frequency dispositions, with no energy and no weight, and
    ``temperature_k`` is ``None``.

    ``sampler_used`` (v0.10.0) is which sampler made the set's pool; ``etkdg`` for a run written
    before v0.10.0, ``seeds_only`` when no sampler ran (v0.10.1). ``sampler_fallback_reason`` is
    openconf's code behind an ``etkdg_fallback``. Both are omitted when ``None``, so a document
    written before v0.10.0 keeps its bytes.
    """

    species_id: Name
    level_id: Name
    temperature_k: FiniteFloat | None
    weights_recorded_bool: bool
    members: list[ConformerMember]
    sampler_used: Literal["etkdg", "openconf", "etkdg_fallback", "seeds_only"] | None = None
    sampler_fallback_reason: Code | None = None
    sigma_provisional_reason: Code | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_sampler(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in (
            "sampler_used",
            "sampler_fallback_reason",
            "sigma_provisional_reason",
        ):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data


class CaseCitation(_Strict):
    """One paper behind a case study's comparison."""

    citation: Name
    doi: Name


class CaseRow(_Strict):
    """One row of ``case_comparison.json`` and the network nodes it reads (v0.10.1, R16).

    ``value_class`` is written as ``class``. ``literature_value`` is the printed string, in
    ``literature_unit``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
    )

    id: Name
    quantity: Code
    engine_scope: Code
    eta_value_kcal_mol: FiniteFloat | None
    literature_value: Name
    literature_unit: Code
    delta_kcal_mol: FiniteFloat | None
    value_class: Literal["reported", "derived", "experimental"] = Field(alias="class")
    locator: Name
    gate_kind: Literal["sign", "window"] | None
    window_kcal_mol: tuple[FiniteFloat, FiniteFloat] | None
    verdict: Literal["pass", "fail", "reported", "missing"]
    code: Code | None
    node_ids: list[Name]
    flags: list[Literal["value_moved_over_margin"]] = Field(default_factory=list)
    shipped_eta_value_kcal_mol: FiniteFloat | None = None
    margin_kcal_mol: NonNegative | None = None

    @model_serializer(mode="wrap")
    def _omit_flags(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("flags", "shipped_eta_value_kcal_mol", "margin_kcal_mol"):
            if data.get(name) in (None, []):
                data.pop(name, None)
        return data


class CaseView(_Strict):
    """A case study's comparison of this run with the literature (v0.10.1, R16)."""

    case_id: Name
    title: Name
    citations: list[CaseCitation]
    licence_note: Name
    rows: list[CaseRow]


def _require_unique(name: str, ids: Iterable[str]) -> set[str]:
    seen: set[str] = set()
    for item in ids:
        if item in seen:
            raise ValueError(f"duplicate {name} {item!r}")
        seen.add(item)
    return seen


def _require_known(name: str, ids: Iterable[str], known: set[str]) -> None:
    unknown = sorted(set(ids) - known)
    if unknown:
        raise ValueError(f"unknown {name} reference(s): {unknown}")


class RunData(_Strict):
    """The eta-rxncat run-data document, version 1.

    Version rule: additive optional keys keep the version; removing, renaming or retyping a key,
    changing a unit or a meaning, or adding an enum value bumps it. The writer always emits the
    current version. Every key with a physical unit carries it in its name (a gate's value and
    threshold carry it in ``unit``). Every reference is an id of another entry of the document.
    """

    schema_version: Literal[1]
    provenance: Provenance
    species: list[Species]
    frequencies: list[FrequencyEntry]
    trajectories: list[TrajectoryEntry]
    candidates: list[Candidate]
    gates: list[Gate]
    network: Network | None = None
    cycles: list[CycleResult] | None = None
    run_summary: RunSummary | None = None
    topology: list[TopologyEntry] | None = None
    conformers: list[ConformerSet] | None = None
    case: CaseView | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_sections(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("network", "cycles", "run_summary", "topology", "conformers", "case"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data

    @field_validator("schema_version", mode="before")
    @classmethod
    def _strict_version(cls, value: object) -> object:
        # Literal[1] alone would accept True and 1.0.
        if type(value) is not int:
            raise ValueError(f"schema_version must be the integer 1, not {value!r}")
        return value

    @model_validator(mode="after")
    def _check_references(self) -> Self:
        species = _require_unique("species_id", (s.species_id for s in self.species))
        frequencies = _require_unique("frequency_id", (f.frequency_id for f in self.frequencies))
        trajectories = _require_unique(
            "trajectory_id", (t.trajectory_id for t in self.trajectories)
        )
        candidates = _require_unique(
            "candidate_entry_id", (c.candidate_entry_id for c in self.candidates)
        )
        engines = {e.engine_id for e in self.provenance.engines}
        thermo = {t.thermo_options_id for t in self.provenance.thermo_options}
        _require_known("species", (f.species_id for f in self.frequencies), species)
        _require_known("species", (t.species_id for t in self.trajectories), species)
        for c in self.candidates:
            _require_known("species", [c.species_id], species)
            _require_known("engine", [c.engine_id], engines)
            _require_known("thermo options", [c.thermo_options_id], thermo)
            member_frequencies = [m.frequency_id for m in c.members if m.frequency_id]
            _require_known(
                "frequency",
                [
                    *c.frequency_ids,
                    *c.endpoint_frequency_ids,
                    *member_frequencies,
                    *(d.frequency_id for d in c.sample_dispositions if d.frequency_id),
                    *(d.frequency_id for d in c.endpoint_dispositions),
                    *(
                        d.superseded_by_frequency_id
                        for d in c.endpoint_dispositions
                        if d.superseded_by_frequency_id
                    ),
                ],
                frequencies,
            )
            _require_known(
                "trajectory",
                [
                    *c.trajectory_ids,
                    *c.endpoint_trajectory_ids,
                    *(t for m in c.members for t in m.trajectory_ids),
                ],
                trajectories,
            )
        _require_known(
            "candidate",
            (g.candidate_entry_id for g in self.gates if g.candidate_entry_id),
            candidates,
        )
        if self.network is not None:
            nodes = _require_unique("network node id", (n.id for n in self.network.nodes))
            _require_known(
                "network node",
                [
                    *(e.source for e in self.network.edges),
                    *(e.target for e in self.network.edges),
                    *(i for t in self.network.tiers for i in t.node_ids),
                    *(i for p in self.network.pruning for i in p.pruned_node_ids),
                ],
                nodes,
            )
        _require_unique("cycle_id", (c.cycle_id for c in self.cycles or []))
        _require_unique("case row id", (r.id for r in (self.case.rows if self.case else [])))
        sets = self.conformers or []
        _require_unique("conformer set", (f"{c.species_id}|{c.level_id}" for c in sets))
        _require_known("species", (c.species_id for c in sets), species)
        _require_known(
            "frequency",
            (m.frequency_id for c in sets for m in c.members if m.frequency_id),
            frequencies,
        )
        return self


# --- The lenient reader ----------------------------------------------------------------------

_LENIENT: dict[type[BaseModel], type[BaseModel]] = {}


def _relax(annotation: Any) -> Any:
    """Return ``annotation`` with every model in it replaced by its lenient twin."""
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return _lenient_model(annotation)
    origin = get_origin(annotation)
    if origin is Annotated:
        return Annotated[(_relax(annotation.__origin__), *annotation.__metadata__)]
    if origin in (list, dict):
        return origin[tuple(_relax(a) for a in get_args(annotation))]
    if origin in (Union, types.UnionType):
        return Union[tuple(_relax(a) for a in get_args(annotation))]  # noqa: UP007
    return annotation


def _lenient_model(model: type[BaseModel]) -> type[BaseModel]:
    """Return the twin of a strict model that ignores unknown keys (built once).

    A field is required exactly when the strict model requires it (an optional key added to
    version 1 keeps its default, so older documents load), and each keeps its type but not its
    constraints: the strict model checks those afterwards.
    """
    if model not in _LENIENT:
        fields: dict[str, Any] = {}
        for name, info in model.model_fields.items():
            # an aliased key (CaseRow's "class") keeps its alias in the twin
            required: Any = ... if info.alias is None else Field(..., alias=info.alias)
            fields[name] = (_relax(info.annotation), required if info.is_required() else info)
        if model is RunData:
            fields["schema_version"] = (int, ...)
        _LENIENT[model] = create_model(
            f"Lenient{model.__name__}", __config__=ConfigDict(extra="ignore"), **fields
        )
    return _LENIENT[model]


def read_run_data(data: bytes) -> RunData:
    """Read a run-data document, ignoring keys this version does not know.

    Raises:
        UnsupportedRunDataVersion: ``schema_version`` is above ``SCHEMA_VERSION``.
        ValueError: Not JSON, or not a valid document (``pydantic.ValidationError``).
    """
    document = json.loads(data)
    if isinstance(document, dict):
        version = document.get("schema_version")
        if isinstance(version, int) and version > SCHEMA_VERSION:
            raise UnsupportedRunDataVersion(
                f"run-data schema_version {version} is newer than {SCHEMA_VERSION}"
            )
    relaxed = _lenient_model(RunData).model_validate(document)
    return RunData.model_validate(relaxed.model_dump())
