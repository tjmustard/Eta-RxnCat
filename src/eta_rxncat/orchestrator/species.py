"""Single-species stage runner with per-stage caching (v0.3.0; TJ Q4 "C"; R7, R15, R18, R35, R42).

Stages, each cached in the v0.1.0 ``ArtifactStore`` under ``build_stage_key``:

- ``conformer_search`` (0 engine calls): the openconf pool, keyed on its first openconf member,
  or the two-pass ETKDG pool (``sampler: etkdg`` or the recorded fallback), keyed on pass-1
  embedding 0.
- ``geometry_opt`` per pre-dedup survivor (and per imaginary-mode push, and per constrained point).
- ``frequency`` per kept conformer: energy and Hessian. Thermochemistry is recomputed from the
  stored Hessian every time and never stored.
- ``single_point`` stages added incrementally on the kept conformers.

The optimizer options enter the ``geometry_opt`` key with an ``opt.`` prefix (plus ``opt.name``,
``opt.version`` and, for a constrained run only, ``opt.constraints``); the engine itself is
always built from the stage without them. Keys use the *requested* optimizer options, the same
ones ``OptimizationResult.options`` records.
"""

import gc
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, Final, Literal

import numpy as np
import rdkit

from eta_rxncat.conformers import (
    ConformerOptions,
    ConformerPool,
    DedupCappedError,
    EnsembleEmptyError,
    PoolMember,
    SamplerUsed,
    build_ensemble,
    dedup_with_record,
    energy_window,
    generate,
    generate_graph,
)
from eta_rxncat.conformers.degeneracy import (
    MIRROR_METHOD,
    MIRROR_PAIRING_REFUSED,
    degeneracy_check,
    graph_achiral,
    mirror_partners,
)
from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.conformers.pairing import DEDUP_RULE
from eta_rxncat.core import (
    ConformerEnsemble,
    ConformerRecord,
    EngineIdentity,
    MolecularState,
    OptimizationFrame,
    OptimizationResult,
    OptimizerIdentity,
    PotentialResult,
    StageConfig,
    ThermoAnalysisOptions,
    ThermoConfig,
    TopologyAudit,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.core.selectivity_models import DedupRunRecord
from eta_rxncat.engines import (
    Engine,
    ESENOMol25Engine,
    MACEEngine,
    PySCFEngine,
    RawResult,
    RDKitFFEngine,
    ScfConvergenceError,
    UMADirectEngine,
    XTBSubprocessEngine,
)
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import (
    DihedralConstraint,
    OptimizationFailedError,
    Optimizer,
    OptimizerInputError,
    OptimizerStallError,
    capture_frames,
    constraints_text,
)
from eta_rxncat.optimize.errors import StallBudgetKind
from eta_rxncat.orchestrator.counting import CountingEngine
from eta_rxncat.orchestrator.topology_audit import (
    IdentityVerdict,
    audit_structure,
    declared_bonds_from_smiles,
    identity_check,
    start_matches_declared,
)
from eta_rxncat.store import (
    ArtifactStatus,
    ArtifactStore,
    StageKey,
    build_stage_key,
    geometry_payload,
)
from eta_rxncat.thermo import (
    NotAMinimumError,
    ThermoInputError,
    check_ground_state,
    normal_modes,
    thermochemistry,
)

ENGINE_CLASSES: dict[str, type[Engine]] = {
    "rdkit_ff": RDKitFFEngine,
    "mace": MACEEngine,
    "uma_direct": UMADirectEngine,
    "pyscf_gpu_cpu": PySCFEngine,
    "xtb_subprocess": XTBSubprocessEngine,
    "esen_omol25": ESENOMol25Engine,
}
"""Engine class per tag (tests replace entries with fakes)."""

PUSH_MAX_DISPLACEMENT_ANGSTROM = 0.1
"""Largest atomic displacement of the imaginary-mode push (R15)."""

STAGE_KINDS = ("conformer_search", "geometry_opt", "frequency", "single_point")

_AFTER_OPTIMIZE: Final = "after_optimize"
_AFTER_PUSH: Final = "after_push"
"""The two topology checks of a species run; names, not drop reasons (R3)."""


EngineProvider = Callable[[StageConfig, Mapping[str, Any]], Engine]
"""What ``build_engine`` calls inside a scope: (stage, runtime) -> engine."""


class LazyEngine(Engine):
    """An engine that answers ``stage``/``identity`` from ``keying`` and builds on first use.

    ``evaluate`` (a cache miss) and any other attribute access construct the wrapped engine.
    """

    def __init__(
        self,
        engine_class: type[Engine],
        stage: StageConfig,
        runtime: Mapping[str, Any],
        on_evaluate: Callable[[], None] | None = None,
    ) -> None:
        """Key ``stage`` with ``engine_class.keying``; construct nothing.

        ``on_evaluate`` is called before every evaluation (the scheduler's call counter).
        """
        self._on_evaluate = on_evaluate
        self._class = engine_class
        self._request = stage
        self._runtime = dict(runtime)
        self._keying = engine_class.keying(stage, **self._runtime)
        self._built: Engine | None = None

    @property
    def stage(self) -> StageConfig:
        """The resolved stage, from ``keying``."""
        return self._keying.stage

    @property
    def identity(self) -> EngineIdentity:
        """The identity, from ``keying``."""
        return self._keying.identity

    @property
    def built(self) -> Engine | None:
        """The constructed engine, or ``None`` while nothing has needed it."""
        return self._built

    def _real(self) -> Engine:
        if self._built is None:
            self._built = self._class.from_stage(self._request, **self._runtime)
        return self._built

    def evaluate(
        self, state: MolecularState, *, forces: bool = True, hessian: bool = False
    ) -> PotentialResult:
        """Evaluate with the wrapped engine, constructing it first if needed."""
        if self._on_evaluate is not None:
            self._on_evaluate()
        return self._real().evaluate(state, forces=forces, hessian=hessian)

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raise NotImplementedError("LazyEngine delegates evaluate; _evaluate is never used")

    def release(self) -> None:
        """Close (if it can) and drop the constructed engine."""
        engine, self._built = self._built, None
        close = getattr(engine, "close", None)
        if close is not None:
            close()

    def __getattr__(self, name: str) -> Any:
        """Forward anything else to the constructed engine."""
        own = {"_class", "_request", "_runtime", "_built", "_on_evaluate"}
        if name.startswith("__") or name in own:
            raise AttributeError(name)
        return getattr(self._real(), name)


class LazyEngineGroup:
    """One level group's engines: shared per (stage, runtime), lazy, released together (R9).

    Attributes:
        engines: The group's lazy engines, by request.
    """

    def __init__(
        self,
        engine_class: Callable[[StageConfig], type[Engine]] | None = None,
        on_evaluate: Callable[[], None] | None = None,
    ) -> None:
        """Use ``engine_class(stage)`` for each engine's class (default ``ENGINE_CLASSES``).

        ``on_evaluate`` is passed to every engine of the group.
        """
        self._on_evaluate = on_evaluate
        self._engine_class = engine_class
        self.engines: dict[tuple[str, str], LazyEngine] = {}

    def __call__(self, stage: StageConfig, runtime: Mapping[str, Any]) -> LazyEngine:
        """Return the group's engine for exactly this request, creating it (unbuilt) once."""
        request = (stage.model_dump_json(), repr(sorted(runtime.items())))
        engine = self.engines.get(request)
        if engine is None:
            engine_class = (
                ENGINE_CLASSES[stage.engine]
                if self._engine_class is None
                else self._engine_class(stage)
            )
            engine = self.engines[request] = LazyEngine(
                engine_class, stage, runtime, self._on_evaluate
            )
        return engine

    @contextmanager
    def scope(self) -> Iterator["LazyEngineGroup"]:
        """Route ``build_engine`` to this group, and release its engines on leaving."""
        token = _ENGINE_PROVIDER.set(self)
        try:
            yield self
        finally:
            _ENGINE_PROVIDER.reset(token)
            self.release()

    def release(self) -> None:
        """Close and drop every engine, then free the host and GPU memory pools (R9)."""
        engines, self.engines = list(self.engines.values()), {}
        for engine in engines:
            engine.release()
        engines.clear()
        gc.collect()
        torch = sys.modules.get("torch")
        if torch is not None:
            torch.cuda.empty_cache()
        cupy = sys.modules.get("cupy")
        if cupy is not None:
            cupy.get_default_memory_pool().free_all_blocks()
            cupy.get_default_pinned_memory_pool().free_all_blocks()


@dataclass(frozen=True)
class SpeciesSpec:
    """One species to run.

    Attributes:
        species_id: Identifier used in reports and reactions.
        smiles: SMILES (atom order of every state is ``AddHs(smiles)``).
        charge: Total charge.
        spin_multiplicity: ``2S + 1``.
        conformer_options: Conformer generation settings.
        seed_geometries: Optional seed geometries.
        topology_policy: ``gate`` drops a conformer whose perceived covalent topology differs from
            the SMILES graph, before dedup and the energy window; ``report`` keeps it and records
            the change (v0.9.0, R3).
        spectator_rings: Atom sets of rings that must stay intact (v0.9.0, R6).
        bonds: Set for a species identified by its bond graph (v0.10.0, R11): the graph in the
            seeds' atom order. ``smiles`` is then the graph key ``graph:<sha256-12>``, a seed is
            required, sigma comes from the graph and every degeneracy is 1.
    """

    species_id: str
    smiles: str
    charge: int
    spin_multiplicity: int
    conformer_options: ConformerOptions = field(default_factory=ConformerOptions)
    seed_geometries: tuple[MolecularState, ...] = ()
    topology_policy: Literal["gate", "report"] = "gate"
    spectator_rings: tuple[tuple[int, ...], ...] = ()
    bonds: tuple[tuple[int, int], ...] | None = None


@dataclass(frozen=True)
class Recipe:
    """An engine stage, an optimizer and thermochemistry settings.

    Attributes:
        name: Recipe name.
        engine_stage: The engine stage (its kind is ignored; the runner sets each stage's kind).
        optimizer: The optimizer.
        optimizer_options: Requested optimizer options (resolved by the optimizer).
        thermo_config: Thermochemistry settings.
        analysis: Normal-mode and symmetry tolerances.
        engine_runtime: Runtime keyword arguments for the engine constructor.
    """

    name: str
    engine_stage: StageConfig
    optimizer: Optimizer
    optimizer_options: Mapping[str, ScalarValue] = field(default_factory=dict)
    thermo_config: ThermoConfig = field(default_factory=ThermoConfig)
    analysis: ThermoAnalysisOptions = field(default_factory=ThermoAnalysisOptions)
    engine_runtime: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SinglePoint:
    """An incremental single-point stage.

    Attributes:
        stage: The single-point stage (kind is set to ``single_point``).
        only_lowest: Run it only on the lowest-G kept conformer.
        engine_runtime: Runtime keyword arguments for its engine.
    """

    stage: StageConfig
    only_lowest: bool = False
    engine_runtime: Mapping[str, Any] = field(default_factory=dict)


@dataclass
class StageMetrics:
    """Per-stage-kind metrics.

    Attributes:
        wall_time_s: Wall time spent in the stage (s).
        engine_calls: Engine evaluations counted by ``CountingEngine``.
        cache_hits: Rows served from the store.
        rows_created: Rows written (completed or failed) because of a miss.
    """

    wall_time_s: float = 0.0
    engine_calls: int = 0
    cache_hits: int = 0
    rows_created: int = 0


@dataclass
class RunMetrics:
    """Metrics of one ``run_species`` (or ``run_constrained_point``) call."""

    stages: dict[str, StageMetrics] = field(
        default_factory=lambda: {k: StageMetrics() for k in STAGE_KINDS}
    )
    optimizer_steps_total: int = 0
    recovery_steps: Counter[str] = field(default_factory=Counter)

    @property
    def engine_calls(self) -> int:
        """All engine evaluations."""
        return sum(m.engine_calls for m in self.stages.values())

    def as_payload(self) -> dict[str, Any]:
        """Return the metrics as a JSON-ready mapping (sorted recovery-step counts)."""
        return {
            "stages": {
                k: {
                    "wall_time_s": m.wall_time_s,
                    "engine_calls": m.engine_calls,
                    "cache_hits": m.cache_hits,
                    "rows_created": m.rows_created,
                }
                for k, m in self.stages.items()
            },
            "optimizer_steps_total": self.optimizer_steps_total,
            "recovery_steps": dict(sorted(self.recovery_steps.items())),
        }


@dataclass(frozen=True)
class FrequencyDisposition:
    """What a run did with one ``frequency`` row (v0.7.0, R35).

    Attributes:
        frequency_key: The row's stage key.
        kind: ``kept`` (its record is in the returned ensemble), ``superseded_by_push`` (an
            imaginary mode led to a push that gave a new row) or ``dropped``.
        reason: The run's drop reason; ``None`` unless ``dropped``.
        superseded_by_key: The pushed row's stage key; ``None`` unless ``superseded_by_push``.
    """

    frequency_key: str
    kind: Literal["kept", "superseded_by_push", "dropped"]
    reason: str | None = None
    superseded_by_key: str | None = None


@dataclass(frozen=True)
class SpeciesStall:
    """A conformer's optimization the geomeTRIC watchdog stopped (v0.8.0, R61).

    No store row records it, so it is held in the run only; a rerun retries it.

    Attributes:
        conformer_id: The conformer's source id.
        budget_kind: The budget missed: ``startup`` or ``inactivity``.
        budget_s: That budget, in seconds.
        last_gap_s: Seconds from the parent's last send (or the spawn) to the kill.
    """

    conformer_id: int
    budget_kind: StallBudgetKind
    budget_s: float
    last_gap_s: float


@dataclass(frozen=True)
class SpeciesAudit:
    """The covalent-topology audit of one conformer at one check (v0.9.0, R3).

    Attributes:
        member_index: The conformer's source id.
        check: ``after_optimize`` (the optimizer's result) or ``after_push`` (the imaginary-mode
            push's result).
        start_matches_declared_bool: Whether the perceived start equals the SMILES graph. Recorded,
            never gating.
        audit: The comparison of the end geometry with the SMILES graph.
        disposition: ``kept``, or ``excluded`` (the conformer left the run at this check).
        reason_code: ``topology_changed:<kind of the first change>`` when the audit found a change
            (also under ``report``, which keeps the member); ``identity_changed:<reason>`` when
            the identity rule excluded a member the topology policy kept (v0.10.4); otherwise
            ``None``.
        identity: The identity rule's verdict against the SMILES or perceived graph (v0.10.4).
    """

    member_index: int
    check: Literal["after_optimize", "after_push"]
    start_matches_declared_bool: bool
    audit: TopologyAudit
    disposition: Literal["kept", "excluded"]
    reason_code: str | None
    identity: IdentityVerdict | None = None


class SpeciesEnsembleEmptyError(EnsembleEmptyError):
    """``run_species``'s ``EnsembleEmptyError``, carrying the run's stalls and audits.

    Attributes:
        species_stalls: The stalls of the run (v0.8.0, R61).
        topology_audits: The topology audits of the run (v0.9.0, R3).
    """

    species_stalls: tuple[SpeciesStall, ...] = ()
    topology_audits: tuple[SpeciesAudit, ...] = ()

    def __init__(
        self,
        reasons: Sequence[tuple[int, str]],
        species_stalls: Sequence[SpeciesStall] = (),
        topology_audits: Sequence[SpeciesAudit] = (),
    ) -> None:
        """Record the drop reasons, the stalls and the audits."""
        super().__init__(reasons)
        self.species_stalls = tuple(species_stalls)
        self.topology_audits = tuple(topology_audits)


@dataclass(frozen=True)
class SpeciesResult:
    """The result of ``run_species``.

    Attributes:
        ensemble: The Boltzmann ensemble of the kept conformers.
        dropped: ``(source_id, reason)`` for every conformer not in the ensemble.
        single_point_energies: Per single-point stage (index into ``single_points``), the energy
            (Eh) per ensemble record index.
        metrics: Per-stage metrics.
        keys: Every stage key the run used, by kind, in visit order.
        frequency_dispositions: One entry per ``frequency`` row the run used, in visit order.
        stalls: The conformers dropped as ``optimizer_stall`` in this run (v0.8.0, R61).
        topology_audits: Every topology audit of the run, in visit order (v0.9.0, R3).
        frequency_keys: For each kept conformer record, the ``frequency`` stage key the runner
            used for it, keyed by the record's ``source_ids`` (v0.9.0, T15). In memory only: no
            result, key or record of the runner depends on it.
        sampler_used: Which sampler made the pool (v0.10.0, R4c); ``run_species`` always sets it.
        sampler_fallback_reason: openconf's code behind an ``etkdg_fallback``, else ``None``.
        torsion_supplement: The openconf torsion supplement, when openconf made the pool.
        torsion_supplement_sha256: The sha256 of the supplement's rule; ``None`` for ``none``.
        pool_size: Conformers in the pool: the seeds and every sampled member (v0.10.4, R17).
        pre_dedup_survivors: How many of them the pre-dedup kept (v0.10.4, R17).
        lowest_is_seed_bool: Whether the lowest-G kept member came from a seed (v0.10.4, R17).
        pool_dedup: The pairing's record of the pool pre-dedup and its merges (ADR-0098);
            ``None`` when the pool held fewer than two members (nothing was compared).
        dedup_run: The same for the dedup after the optimizations.
        dedup_after_push_run: The same for the dedup after the imaginary-mode pushes (R53).
        mirror_method: ``pairing`` for a graph-achiral SMILES species, whose g the mirror pairing
            decided (ADR-0104); ``None`` otherwise (g is 1 without a geometric check).
        mirror_outcome: ``mirror_pairing_refused`` when a mirror pairing (g or partners) was
            refused (ADR-0104): that g is 1 and those partners were kept; ``None`` otherwise.
    """

    ensemble: ConformerEnsemble
    dropped: tuple[tuple[int, str], ...]
    single_point_energies: dict[int, dict[int, float]]
    metrics: RunMetrics
    keys: dict[str, tuple[str, ...]]
    frequency_dispositions: tuple[FrequencyDisposition, ...] = ()
    stalls: tuple[SpeciesStall, ...] = ()
    topology_audits: tuple[SpeciesAudit, ...] = ()
    frequency_keys: dict[tuple[int, ...], str] = field(default_factory=dict)
    sampler_used: SamplerUsed | None = None
    sampler_fallback_reason: str | None = None
    torsion_supplement: str | None = None
    torsion_supplement_sha256: str | None = None
    pool_size: int | None = None
    pre_dedup_survivors: int | None = None
    lowest_is_seed_bool: bool | None = None
    pool_dedup: DedupRunRecord | None = None
    dedup_run: DedupRunRecord | None = None
    dedup_after_push_run: DedupRunRecord | None = None
    mirror_method: Literal["pairing"] | None = None
    mirror_outcome: Literal["mirror_pairing_refused"] | None = None


@dataclass(frozen=True)
class ConstrainedPoint:
    """A constrained optimization (R42): stationary only within the constraint.

    Attributes:
        state: The optimized geometry.
        energy_hartree: Its energy (Eh).
        optimization: The optimizer result (``options["constraints"]`` set).
        cache_hit: Whether the row came from the store.
        key: The ``geometry_opt`` stage key.
        metrics: Per-stage metrics.
    """

    state: MolecularState
    energy_hartree: float
    optimization: OptimizationResult
    cache_hit: bool
    key: str
    metrics: RunMetrics


_ENGINE_PROVIDER: ContextVar[EngineProvider | None] = ContextVar(
    "eta_rxncat_engine_provider", default=None
)
"""The scheduler's scoped engine source (mission R59); unset everywhere else."""


def build_engine(stage: StageConfig, runtime: Mapping[str, Any]) -> Engine:
    """Build the engine for ``stage`` from ``ENGINE_CLASSES``.

    Inside a ``LazyEngineGroup.scope`` the group supplies a shared, unbuilt engine instead.
    """
    provider = _ENGINE_PROVIDER.get()
    if provider is not None:
        return provider(stage, runtime)
    return ENGINE_CLASSES[stage.engine].from_stage(stage, **dict(runtime))


def _with_kind(stage: StageConfig, kind: str, options: Mapping[str, ScalarValue]) -> StageConfig:
    """Return ``stage`` with another kind and options (validated)."""
    data = stage.model_dump()
    data["kind"] = kind
    data["options"] = dict(options)
    return StageConfig.model_validate(data)


def _state(template: MolecularState, xyz: Sequence[Sequence[float]]) -> MolecularState:
    """Return ``template`` at new coordinates."""
    return MolecularState.model_validate(
        {**template.model_dump(), "coordinates": [list(r) for r in xyz]}
    )


class _Runner:
    """Shared state of one run: engine, counting, store and metrics."""

    def __init__(self, spec: SpeciesSpec, recipe: Recipe, store: ArtifactStore) -> None:
        self.spec = spec
        self.recipe = recipe
        self.store = store
        self.engine = CountingEngine(build_engine(recipe.engine_stage, recipe.engine_runtime))
        self.metrics = RunMetrics()
        self.keys: dict[str, list[str]] = {k: [] for k in STAGE_KINDS}
        self.fates: dict[str, FrequencyDisposition] = {}
        self.stalls: list[SpeciesStall] = []
        self.last_stall: OptimizerStallError | None = None
        self.audits: list[SpeciesAudit] = []
        self.mirror_refused = False  # a mirror pairing was refused (ADR-0104)
        self._declared: list[tuple[int, int]] | None = None

    # topology -------------------------------------------------------------------------------

    def audit(
        self,
        member_index: int,
        start: MolecularState,
        end: MolecularState,
        check: Literal["after_optimize", "after_push"],
    ) -> str | None:
        """Audit ``end`` against the declared graph (R3, H-4); return the drop code or ``None``.

        The graph is the SMILES's, or the species' own bond graph. The audit is recorded either
        way. Under ``gate`` a changed member is excluded and its code is
        ``topology_changed:<kind of the first change>``; under ``report`` it is kept with that
        code on its record. A metal-heavy contact change is recorded, never gated (v0.10.4; it
        narrows v0.10.0's M-3, which kept any change of a metal graph species).

        The identity rule (``identity_check``) runs on every member whatever the policy: an
        undeclared X-H change, a metal-H pair and a hydrogen that left its heavy atom exclude the
        member as ``identity_changed:<reason>`` unless the topology gate already excluded it.

        Raises:
            TopologyReferenceError: The member's atom order does not tie to the SMILES graph.
        """
        if self._declared is None:
            self._declared = (
                declared_bonds_from_smiles(self.spec.smiles, start.symbols)
                if self.spec.bonds is None
                else sorted((min(b), max(b)) for b in self.spec.bonds)
            )
        result = audit_structure(
            self._declared,
            end,
            active_atom_indices=(),
            spectator_rings=self.spec.spectator_rings,
            start=start,
        )
        verdict = identity_check(
            end.symbols,
            self._declared,
            perceive_bonds(end),
            reference_xyz=start.coordinates,
            found_xyz=end.coordinates,
            gate_heavy=self.spec.topology_policy == "gate",
        )
        code = None if result.intact_bool else f"topology_changed:{result.changes[0].kind}"
        metal = [contains_metal([s]) for s in end.symbols]
        only_metal_contacts = all(
            (metal[a] or metal[b]) and "H" not in (end.symbols[a], end.symbols[b])
            for a, b in (c.atoms for c in result.changes)
        )
        gated = code is not None and self.spec.topology_policy == "gate" and not only_metal_contacts
        excluded = gated or not verdict.passed
        if excluded and not gated:
            code = f"identity_changed:{verdict.reason}"
        self.audits.append(
            SpeciesAudit(
                member_index=member_index,
                check=check,
                start_matches_declared_bool=start_matches_declared(self._declared, start),
                audit=result,
                disposition="excluded" if excluded else "kept",
                reason_code=code,
                identity=verdict,
            )
        )
        return code if excluded else None

    # stage plumbing -------------------------------------------------------------------------

    def note_stall(self, conformer_id: int) -> None:
        """Record the latest optimization's stall against ``conformer_id``."""
        stall = self.last_stall
        assert stall is not None  # the caller saw the stall reason
        self.stalls.append(
            SpeciesStall(conformer_id, stall.budget_kind, stall.budget_s, stall.last_gap_s)
        )

    def drop_frequency(self, key: str, reason: str) -> None:
        """Record the ``frequency`` row ``key`` as dropped for ``reason``."""
        self.fates[key] = FrequencyDisposition(key, "dropped", reason=reason)

    def _lookup(self, kind: str, key: StageKey) -> dict[str, Any] | None:
        """Return the completed payload of ``key`` (a hit) or ``None`` (a miss)."""
        self.keys[kind].append(key.key)
        payload = self.store.get(key)
        if payload is not None:
            self.metrics.stages[kind].cache_hits += 1
        return payload

    def _save(self, kind: str, key: StageKey, payload: Mapping[str, Any]) -> None:
        """Write a completed row; a failure is a completed row carrying ``failed_reason``."""
        self.store.put(key, ArtifactStatus.COMPLETED, payload)
        self.metrics.stages[kind].rows_created += 1

    def _timed(self, kind: str) -> "_Timer":
        self.engine.kind = kind
        return _Timer(self, kind)

    # stage definitions ----------------------------------------------------------------------

    def opt_stage(self, constraints: str = "") -> StageConfig:
        """The ``geometry_opt`` key stage: engine options plus ``opt.`` optimizer options."""
        optimizer = self.recipe.optimizer
        resolved = optimizer.resolved_options(self.recipe.optimizer_options)
        identity = optimizer.identity
        options: dict[str, ScalarValue] = dict(self.engine.stage.options)
        options.update({f"opt.{k}": v for k, v in resolved.items()})
        options["opt.name"] = identity.name
        options["opt.version"] = identity.version
        if constraints:
            options["opt.constraints"] = constraints
        return _with_kind(self.engine.stage, "geometry_opt", options)

    def conformer_search(self) -> ConformerPool:
        """Generate the pool (always; RDKit runs before the lookup) and cache its payload."""
        spec = self.spec
        with self._timed("conformer_search"):
            pool = (
                generate(
                    spec.smiles,
                    charge=spec.charge,
                    spin_multiplicity=spec.spin_multiplicity,
                    options=spec.conformer_options,
                    seed_geometries=spec.seed_geometries,
                )
                if spec.bonds is None
                else generate_graph(
                    spec.smiles,
                    spec.bonds,
                    options=spec.conformer_options,
                    seed_geometries=spec.seed_geometries,
                )
            )
            options: dict[str, ScalarValue] = dict(spec.conformer_options.as_stage_options())
            options.update(
                {
                    "smiles": pool.canonical_smiles,
                    "rdkit_version": rdkit.__version__,
                    "seed_geometries_sha256": pool.seed_geometries_sha256,
                }
            )
            if len(pool.members) >= 2:
                # the stored survivors depend on the dedup rule only when there is something to
                # compare; a one-member pool keeps its key (ADR-0098, slice 09)
                options["dedup.rule"] = DEDUP_RULE
            stage = _with_kind(self.engine.stage, "conformer_search", options)
            origin = "openconf" if pool.sampler_used == "openconf" else "etkdg"
            first = next((m for m in pool.members if m.origin == origin), pool.members[0])
            key = build_stage_key(first.state, stage, self.engine.identity)
            if self._lookup("conformer_search", key) is None:
                self._save("conformer_search", key, _pool_payload(pool))
        return pool

    def optimize(
        self,
        state: MolecularState,
        *,
        frozen: Sequence[int] = (),
        dihedrals: Sequence[DihedralConstraint] = (),
    ) -> tuple[OptimizationResult | None, str | None, bool, str]:
        """Return (result or None, failure reason or None, cache_hit, key) of one optimization.

        A stalled geomeTRIC worker gives ``optimizer_stall`` and writes no row, so a rerun
        retries it (v0.8.0, R32). A dead worker propagates ``OptimizerWorkerDiedError``.
        """
        text = constraints_text(frozen, dihedrals)
        key = build_stage_key(state, self.opt_stage(text), self.engine.identity)
        with self._timed("geometry_opt"):
            payload = self._lookup("geometry_opt", key)
            if payload is not None and "failed_reason" in payload:
                return None, str(payload["failed_reason"]), True, key.key
            if payload is not None:
                return _opt_from_payload(state, payload), None, True, key.key
            with capture_frames() as frames:
                try:
                    result = self.recipe.optimizer.minimize(
                        state,
                        self.engine,
                        frozen_atom_indices=frozen,
                        dihedral_constraints=dihedrals,
                        options=self.recipe.optimizer_options,
                    )
                except OptimizerStallError as exc:
                    self.last_stall = exc
                    return None, "optimizer_stall", False, key.key
                except (OptimizationFailedError, ScfConvergenceError) as exc:
                    reason = (
                        "optimization_failed"
                        if isinstance(exc, OptimizationFailedError)
                        else "scf_convergence"
                    )
                    failure = {"failed_reason": reason, "message": str(exc)}
                    self._save("geometry_opt", key, {**failure, **_frames_entry(frames)})
                    return None, reason, False, key.key
            self._save("geometry_opt", key, _opt_payload(result))
        self.metrics.optimizer_steps_total += result.n_steps
        self.metrics.recovery_steps.update(result.recovery_steps)
        return result, None, False, key.key

    def frequency(
        self, state: MolecularState
    ) -> tuple[float, list[list[float]], dict[str, Any]] | str:
        """Return (energy, Hessian, stored geometry payload) of ``state``, or a failure reason."""
        stage = _with_kind(self.engine.stage, "frequency", self.engine.stage.options)
        key = build_stage_key(state, stage, self.engine.identity)
        with self._timed("frequency"):
            payload = self._lookup("frequency", key)
            if payload is not None and "failed_reason" in payload:
                return str(payload["failed_reason"])
            if payload is not None:
                return (
                    float(payload["energy_hartree"]),
                    payload["hessian_hartree_per_bohr2"],
                    payload["geometry"],
                )
            try:
                result = self.engine.evaluate(state, forces=False, hessian=True)
            except ScfConvergenceError as exc:
                failure = {"failed_reason": "scf_convergence", "message": str(exc)}
                self._save("frequency", key, failure)
                return "scf_convergence"
            hessian = result.hessian_hartree_per_bohr2
            assert hessian is not None  # evaluate(hessian=True) guarantees it
            matrix = [list(row) for row in hessian]
            geometry = geometry_payload(state)
            payload = {
                "energy_hartree": result.energy_hartree,
                "hessian_hartree_per_bohr2": matrix,
                "hessian_method": result.hessian_method,
                "geometry": geometry,
            }
            self._save("frequency", key, payload)
        return result.energy_hartree, matrix, geometry

    def single_point(self, sp: SinglePoint, state: MolecularState) -> tuple[float, dict[str, Any]]:
        """Return (energy, stored geometry payload) of a single point on ``state``."""
        engine = CountingEngine(build_engine(sp.stage, sp.engine_runtime))
        engine.kind = "single_point"
        stage = _with_kind(engine.stage, "single_point", engine.stage.options)
        key = build_stage_key(state, stage, engine.identity)
        start = time.perf_counter()
        try:
            payload = self._lookup("single_point", key)
            if payload is not None:
                return float(payload["energy_hartree"]), payload["geometry"]
            result = engine.evaluate(state, forces=False, hessian=False)
            geometry = geometry_payload(state)
            self._save(
                "single_point", key, {"energy_hartree": result.energy_hartree, "geometry": geometry}
            )
            return result.energy_hartree, geometry
        finally:
            self.metrics.stages["single_point"].wall_time_s += time.perf_counter() - start
            self.metrics.stages["single_point"].engine_calls += engine.total


class _Timer:
    """Context manager adding wall time and counted calls to a stage's metrics."""

    def __init__(self, runner: _Runner, kind: str) -> None:
        self.runner = runner
        self.kind = kind

    def __enter__(self) -> None:
        self.start = time.perf_counter()
        self.calls = self.runner.engine.total

    def __exit__(self, *exc: object) -> None:
        metrics = self.runner.metrics.stages[self.kind]
        metrics.wall_time_s += time.perf_counter() - self.start
        metrics.engine_calls += self.runner.engine.total - self.calls


def _pool_payload(pool: ConformerPool) -> dict[str, Any]:
    """The stored form of a conformer pool."""
    return {
        "members": [
            {"id": m.source_id, "origin": m.origin, "xyz": [list(r) for r in m.state.coordinates]}
            for m in pool.members
        ],
        "failure_counts": {k: list(v) for k, v in sorted(pool.failure_counts.items())},
        "pre_dedup_survivors": list(pool.pre_dedup_survivors),
        "options": pool.options.as_stage_options(),
        "canonical_smiles": pool.canonical_smiles,
        "seed_geometries_sha256": pool.seed_geometries_sha256,
        **_sampler_fields(pool),
        **({} if pool.pre_dedup is None else {"pre_dedup": pool.pre_dedup.model_dump(mode="json")}),
    }


def _sampler_fields(pool: ConformerPool) -> dict[str, str]:
    """The pool's sampler record; a field that is ``None`` is omitted (v0.10.0 R4c)."""
    fields = {
        "sampler_used": pool.sampler_used,
        "sampler_fallback_reason": pool.sampler_fallback_reason,
        "torsion_supplement": pool.torsion_supplement,
        "torsion_supplement_sha256": pool.torsion_supplement_sha256,
    }
    return {key: value for key, value in fields.items() if value is not None}


def _frames_entry(frames: Sequence[OptimizationFrame] | None) -> dict[str, Any]:
    """Return ``{"frames": [...]}`` for a payload, or ``{}`` when there are none."""
    if not frames:
        return {}
    return {"frames": [frame.model_dump(mode="json") for frame in frames]}


def _opt_payload(result: OptimizationResult) -> dict[str, Any]:
    """The stored form of an optimization result."""
    return {
        "final_xyz": [list(r) for r in result.final_state.coordinates],
        "final_energy_hartree": result.final_energy_hartree,
        "n_steps": result.n_steps,
        "n_engine_calls": result.n_engine_calls,
        "recovery_steps": list(result.recovery_steps),
        "optimizer": result.optimizer.model_dump(),
        "options": dict(result.options),
        **_frames_entry(result.frames),
    }


def _opt_from_payload(start: MolecularState, payload: Mapping[str, Any]) -> OptimizationResult:
    """Rebuild an ``OptimizationResult`` from its stored form."""
    return OptimizationResult(
        final_state=_state(start, payload["final_xyz"]),
        final_energy_hartree=payload["final_energy_hartree"],
        converged=True,
        n_steps=payload["n_steps"],
        n_engine_calls=payload["n_engine_calls"],
        recovery_steps=list(payload["recovery_steps"]),
        optimizer=OptimizerIdentity.model_validate(payload["optimizer"]),
        options=dict(payload["options"]),
        frames=payload.get("frames"),
    )


def _push_directions(
    state: MolecularState, hessian: Sequence[Sequence[float]], analysis: ThermoAnalysisOptions
) -> tuple[MolecularState, MolecularState]:
    """Return the state displaced both ways along its lowest mode (largest atom move 0.1 A)."""
    modes = normal_modes(state.symbols, state.coordinates, hessian, analysis=analysis)
    vector = modes.modes_cartesian[:, 0].reshape(-1, 3)
    vector = vector * (PUSH_MAX_DISPLACEMENT_ANGSTROM / float(np.linalg.norm(vector, axis=1).max()))
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    return _state(state, (xyz + vector).tolist()), _state(state, (xyz - vector).tolist())


def run_species(
    spec: SpeciesSpec,
    recipe: Recipe,
    store: ArtifactStore,
    *,
    single_points: Sequence[SinglePoint | StageConfig] = (),
    energy_source: Literal["optimization", "single_point"] = "optimization",
) -> SpeciesResult:
    """Run every stage of one species and return its Boltzmann ensemble.

    A conformer is dropped (with its reason) on ``OptimizationFailedError``
    (``optimization_failed``), ``ScfConvergenceError`` (``scf_convergence``), a stalled geomeTRIC
    worker (``optimizer_stall``, not cached) or a persistent imaginary mode after one push
    (``not_a_minimum``); the other reasons are ``energy_window``, ``duplicate_after_push`` and the
    ``mirror_partner``.``EngineUnavailableError``, ``EngineInputError``, ``EngineRuntimeError``,
    ``OptimizerInputError``, ``OptimizerWorkerDiedError`` and ``OptimizerWorkerError`` propagate.

    Args:
        spec: The species.
        recipe: Engine, optimizer and thermochemistry settings.
        store: The artifact store.
        single_points: Incremental single-point stages on the kept conformers.
        energy_source: ``single_point`` takes E from the first single point (its geometry must be
            the frequency stage's, R35).

    Raises:
        EnsembleEmptyError: Every conformer was dropped; it carries each reason. A species
            whose automorphisms pass the cap has the single reason ``(0, "dedup_capped")``
            (v0.10.0, R10), so a plan records it and goes on.
        ThermoInputError: ``energy_source="single_point"`` without a matching single point.
    """
    try:
        return _run_species(
            spec, recipe, store, single_points=single_points, energy_source=energy_source
        )
    except DedupCappedError as exc:
        raise SpeciesEnsembleEmptyError([(0, "dedup_capped")]) from exc


def _run_species(
    spec: SpeciesSpec,
    recipe: Recipe,
    store: ArtifactStore,
    *,
    single_points: Sequence[SinglePoint | StageConfig],
    energy_source: Literal["optimization", "single_point"],
) -> SpeciesResult:
    runner = _Runner(spec, recipe, store)
    sps = [s if isinstance(s, SinglePoint) else SinglePoint(stage=s) for s in single_points]
    if energy_source == "single_point" and not sps:
        raise ThermoInputError('energy_source="single_point" needs at least one single point')
    try:
        pool = runner.conformer_search()
    except EnsembleEmptyError as exc:
        raise SpeciesEnsembleEmptyError(exc.reasons) from exc

    # geometry_opt per survivor
    survivors: list[PoolMember] = list(pool.survivors())
    optimized: list[tuple[PoolMember, OptimizationResult]] = []
    dropped: list[tuple[int, str]] = []
    for member in survivors:
        result, reason, _, _ = runner.optimize(member.state)
        if result is None:
            if reason == "optimizer_stall":
                runner.note_stall(member.source_id)
            dropped.append((member.source_id, str(reason)))
        else:
            # topology audit (H-4): before dedup and the energy window, so a changed conformer
            # cannot evict a legitimate one through either
            code = runner.audit(member.source_id, member.state, result.final_state, _AFTER_OPTIMIZE)
            if code is not None:
                dropped.append((member.source_id, code))
            else:
                optimized.append((member, result))

    # dedup and window
    states = [r.final_state for _, r in optimized]
    energies = [r.final_energy_hartree for _, r in optimized]
    kept, dedup_run = (
        dedup_with_record(
            states, energies, spec.conformer_options, smiles=spec.smiles, bonds=spec.bonds
        )
        if optimized
        else ([], None)
    )
    inside, outside = energy_window(kept, energies, spec.conformer_options)
    for k in outside:
        dropped.append((optimized[k.index][0].source_id, "energy_window"))

    # frequency, push, thermo, degeneracy
    records: list[ConformerRecord] = []
    freq_geometry: dict[tuple[int, ...], dict[str, Any]] = {}
    freq_key: dict[tuple[int, ...], str] = {}
    for k in inside:
        member, result = optimized[k.index]
        source_ids = sorted(optimized[i][0].source_id for i in k.source_ids)
        done = _frequency_and_thermo(runner, spec, recipe, result, source_ids, dropped)
        if done is not None:
            freq_geometry[tuple(done[0].source_ids)] = done[1]
            freq_key[tuple(done[0].source_ids)] = done[2]
            records.append(done[0])

    records, after_push_run = _dedup_after_push(records, spec, dropped)
    # a graph species has g = 1 and no mirror enumeration, so both mirror images stay (R11)
    kept_records, mirrored = records, []
    if spec.bonds is None:
        partners = mirror_partners(records, spec.smiles, spec.conformer_options)
        kept_records, mirrored = partners.kept, partners.dropped
        runner.mirror_refused = runner.mirror_refused or partners.refused
    for index, reason in mirrored:
        dropped.append((records[index].source_ids[0], reason))
    if not kept_records:
        raise SpeciesEnsembleEmptyError(sorted(dropped), runner.stalls, runner.audits)
    # a record dropped after the frequencies; a kept record on the same row overrides it below
    reasons = dict(dropped)
    final = {tuple(r.source_ids) for r in kept_records}
    for ids, key in freq_key.items():
        if ids not in final:
            runner.drop_frequency(key, reasons[ids[0]])
    for ids in final:
        runner.fates[freq_key[ids]] = FrequencyDisposition(freq_key[ids], "kept")
    records = kept_records

    # incremental single points
    sp_energies: dict[int, dict[int, float]] = {}
    lowest = min(
        range(len(records)), key=lambda i: (records[i].thermo.gibbs_free_energy_hartree, i)
    )
    for s_index, sp in enumerate(sps):
        targets = [lowest] if sp.only_lowest else list(range(len(records)))
        sp_energies[s_index] = {}
        for r_index in targets:
            energy, geometry = runner.single_point(sp, records[r_index].state)
            sp_energies[s_index][r_index] = energy
            if energy_source == "single_point" and s_index == 0:
                if geometry != freq_geometry[tuple(records[r_index].source_ids)]:
                    raise ThermoInputError(
                        "single-point geometry differs from the frequency stage's (R35)"
                    )
                records[r_index] = _with_energy(records[r_index], energy)
    if energy_source == "single_point":
        missing = [i for i in range(len(records)) if i not in sp_energies.get(0, {})]
        if missing:
            raise ThermoInputError(f"records {missing} have no single point for energy_source")

    ensemble = build_ensemble(
        spec.species_id, spec.smiles, records, recipe.thermo_config.temperature_k
    )
    return SpeciesResult(
        ensemble=ensemble,
        dropped=tuple(sorted(dropped)),
        single_point_energies=sp_energies,
        metrics=runner.metrics,
        keys={k: tuple(v) for k, v in runner.keys.items()},
        frequency_dispositions=tuple(
            runner.fates[k] for k in dict.fromkeys(runner.keys["frequency"])
        ),
        stalls=tuple(runner.stalls),
        topology_audits=tuple(runner.audits),
        frequency_keys={ids: freq_key[ids] for ids in sorted(final)},
        sampler_used=pool.sampler_used,
        sampler_fallback_reason=pool.sampler_fallback_reason,
        torsion_supplement=pool.torsion_supplement,
        torsion_supplement_sha256=pool.torsion_supplement_sha256,
        pool_size=len(pool.members),
        pre_dedup_survivors=len(pool.pre_dedup_survivors),
        lowest_is_seed_bool=any(
            pool.member(i).origin == "seed"
            for i in ensemble.records[ensemble.lowest_index].source_ids
        ),
        pool_dedup=pool.pre_dedup,
        dedup_run=dedup_run,
        dedup_after_push_run=after_push_run,
        mirror_method=(
            MIRROR_METHOD if spec.bonds is None and graph_achiral(spec.smiles) else None
        ),
        mirror_outcome=MIRROR_PAIRING_REFUSED if runner.mirror_refused else None,
    )


def _dedup_after_push(
    records: list[ConformerRecord], spec: SpeciesSpec, dropped: list[tuple[int, str]]
) -> tuple[list[ConformerRecord], DedupRunRecord | None]:
    """Drop a record whose final geometry duplicates an earlier kept record (R53).

    The imaginary-mode push re-optimizes a conformer after the first dedup, so it can land on
    another kept conformer. The existing ``dedup`` rule (R3, ADR-0098: the graph-consistent pairing
    at ``rmsd_dedup_angstrom``) runs again over the final geometries, visited by
    record G (ties to the lower index). A match is dropped as ``duplicate_after_push`` under its
    first source id; the survivor is unchanged and keeps its own source ids. Without a push no pair
    can match (the geometries were deduplicated already), so the record set is then unchanged.
    """
    if len(records) < 2:
        return records, None
    kept, run = dedup_with_record(
        [r.state for r in records],
        [r.thermo.gibbs_free_energy_hartree for r in records],
        spec.conformer_options,
        smiles=spec.smiles,
        bonds=spec.bonds,
    )
    survivors = sorted(k.index for k in kept)
    for k in kept:
        for i in k.source_ids:
            if i != k.index:
                dropped.append((records[i].source_ids[0], "duplicate_after_push"))
    return [records[i] for i in survivors], run


def _thermo(
    spec: SpeciesSpec, recipe: Recipe, state: MolecularState, energy: float, hessian: Any
) -> Any:
    return thermochemistry(
        state,
        hessian,
        energy,
        smiles=spec.smiles,
        bonds=spec.bonds,
        energy_source="optimization",
        config=recipe.thermo_config,
        analysis=recipe.analysis,
    )


def _frequency_and_thermo(
    runner: _Runner,
    spec: SpeciesSpec,
    recipe: Recipe,
    result: OptimizationResult,
    source_ids: list[int],
    dropped: list[tuple[int, str]],
) -> tuple[ConformerRecord, dict[str, Any], str] | None:
    """Frequency, one imaginary-mode push at most, thermo and degeneracy of one kept conformer.

    Returns the record, the frequency row's stored geometry payload and its stage key.
    """
    freq = runner.frequency(result.final_state)
    key = runner.keys["frequency"][-1]
    if isinstance(freq, str):
        dropped.append((source_ids[0], freq))
        runner.drop_frequency(key, freq)
        return None
    thermo = _thermo(spec, recipe, result.final_state, result.final_energy_hartree, freq[1])
    try:
        check_ground_state(thermo)
    except NotAMinimumError:
        pushed = _push(runner, spec, recipe, result, freq[1])
        if isinstance(pushed, str):
            if pushed == "optimizer_stall":
                runner.note_stall(source_ids[0])
            dropped.append((source_ids[0], pushed))
            runner.drop_frequency(key, pushed)
            return None
        # topology audit after the push (H-4), before its frequency and _dedup_after_push
        code = runner.audit(source_ids[0], result.final_state, pushed.final_state, _AFTER_PUSH)
        if code is not None:
            dropped.append((source_ids[0], code))
            runner.drop_frequency(key, code)
            return None
        result = pushed
        freq = runner.frequency(result.final_state)
        old, key = key, runner.keys["frequency"][-1]
        runner.fates[old] = FrequencyDisposition(old, "superseded_by_push", superseded_by_key=key)
        if isinstance(freq, str):
            dropped.append((source_ids[0], freq))
            runner.drop_frequency(key, freq)
            return None
        thermo = _thermo(spec, recipe, result.final_state, result.final_energy_hartree, freq[1])
        try:
            check_ground_state(thermo)
        except NotAMinimumError:
            dropped.append((source_ids[0], "not_a_minimum"))
            runner.drop_frequency(key, "not_a_minimum")
            return None
    degeneracy: Literal[1, 2] = 1
    if spec.bonds is None:
        degeneracy, refused = degeneracy_check(
            result.final_state, spec.smiles, spec.conformer_options
        )
        runner.mirror_refused = runner.mirror_refused or refused
    record = ConformerRecord(
        state=result.final_state,
        optimization=result,
        thermo=thermo,
        degeneracy=degeneracy,
        source_ids=source_ids,
    )
    return record, freq[2], key


def _push(
    runner: _Runner,
    spec: SpeciesSpec,
    recipe: Recipe,
    result: OptimizationResult,
    hessian: Any,
) -> OptimizationResult | str:
    """Optimize both displacements along the lowest imaginary mode; keep the lower energy.

    Returns the conformer's drop reason instead if either optimization stalled
    (``optimizer_stall``; which minimum is lower is then unknown) or both failed
    (``optimization_failed``).
    """
    plus, minus = _push_directions(result.final_state, hessian, recipe.analysis)
    candidates = []
    for displaced in (plus, minus):
        pushed, reason, _, _ = runner.optimize(displaced)
        if reason == "optimizer_stall":
            return reason
        if pushed is not None:
            candidates.append(pushed)
    if not candidates:
        return "optimization_failed"
    best = min(candidates, key=lambda r: r.final_energy_hartree)
    runner.metrics.recovery_steps["imag_mode_push"] += 1
    return best.model_copy(
        update={"recovery_steps": [*result.recovery_steps, "imag_mode_push", *best.recovery_steps]}
    )


def _with_energy(record: ConformerRecord, energy: float) -> ConformerRecord:
    """Return ``record`` with its thermochemistry rebased on a single-point energy (R35)."""
    thermo = record.thermo
    data = thermo.model_dump()
    data["electronic_energy_hartree"] = energy
    data["energy_source"] = "single_point"
    data["gibbs_free_energy_hartree"] = energy + thermo.thermal_correction_gibbs_hartree
    return record.model_copy(update={"thermo": type(thermo).model_validate(data)})


def run_constrained_point(
    spec: SpeciesSpec,
    recipe: Recipe,
    store: ArtifactStore,
    start_state: MolecularState,
    *,
    frozen_atom_indices: Sequence[int] = (),
    dihedral_constraints: Sequence[DihedralConstraint] = (),
) -> ConstrainedPoint:
    """Run one cached constrained ``geometry_opt`` (R42): no frequency, thermo or ensemble.

    The key adds ``opt.constraints`` to the usual ``geometry_opt`` options, so it differs from the
    unconstrained key of the same start, and unconstrained keys are unchanged.

    Raises:
        OptimizerInputError: No constraint given, or frozen atoms combined with dihedrals (that
            geomeTRIC path is untested and has hung, slice 04), or the optimizer's own input
            errors.
        OptimizationFailedError: The constrained optimization failed (also when cached as failed).
    """
    if not frozen_atom_indices and not dihedral_constraints:
        raise OptimizerInputError("run_constrained_point needs at least one constraint")
    if frozen_atom_indices and dihedral_constraints:
        raise OptimizerInputError(
            "frozen atoms together with dihedral constraints are refused: untested in geomeTRIC "
            "(enforce applies to frozen atoms only, slice 04) and seen to hang"
        )
    runner = _Runner(spec, recipe, store)
    result, reason, hit, key = runner.optimize(
        start_state, frozen=frozen_atom_indices, dihedrals=dihedral_constraints
    )
    if result is None:
        raise OptimizationFailedError(
            f"constrained optimization failed ({reason})", steps=(), last_energy_hartree=None
        )
    return ConstrainedPoint(
        state=result.final_state,
        energy_hartree=result.final_energy_hartree,
        optimization=result,
        cache_hit=hit,
        key=key,
        metrics=runner.metrics,
    )


__all__ = [
    "ENGINE_CLASSES",
    "ConstrainedPoint",
    "FrequencyDisposition",
    "Recipe",
    "RunMetrics",
    "SinglePoint",
    "SpeciesEnsembleEmptyError",
    "SpeciesResult",
    "SpeciesSpec",
    "SpeciesStall",
    "StageMetrics",
    "build_engine",
    "run_constrained_point",
    "run_species",
]
