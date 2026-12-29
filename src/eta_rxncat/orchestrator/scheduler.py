"""The serial, deterministic scheduler of a ``RunPlan`` (v0.8.0, mission R7-R10, R22-R37, R60).

:func:`run_plan` binds the plan, takes the store's sidecar run lock, opens the store and runs three
phases, one task at a time:

* **A**: for each tier (node priority) ascending, for each opt level, for each node by id, for each
  template by rank (only while falling through), the node's stages at that level. A level k > 0
  starts from the bound seeds and template starts again; a node with no result at level k-1 is
  ``skipped_upstream``. After tier p, at the gate level (default: the last opt level; a refinement
  level is refined for tiers <= p inside Phase A), every typed pruning rule whose pathways lie in
  tiers <= p is evaluated once. A pruned node gets no task.
* **B**: for each refinement level, every computed, unpruned node the kind applies to, in
  (tier, id) order, through :mod:`eta_rxncat.orchestrator.refine`; a failed refinement fails the
  node, and no lower level's energy stands in. The refine level gets its own G, review units and
  tasks. A gate at a refinement level refines every entry naming it inside Phase A; it must be the
  first refinement of its node kinds (a plan with an earlier one is refused).
* **C**: each cycle through the energetic span analyzer. A cycle has no task of its own.

The task list is sorted by ``(phase, tier, level index, node id, template rank, component index,
stage index)``. One task is one stage kind of one runner call; its keys, engine calls and new rows
come from a pass-through store that records every lookup and write.

Engines are shared by a *level group* (a maximal run of consecutive work at one level), built at the
group's first cache miss and released before the next group (R9, R59).

A pathway is scored from its TS node of lowest priority. An off-allow-list failure of a node is
data (``stopped``); an ``EngineError`` propagates.
"""

import hashlib
import json
import math
import os
import re
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from functools import partial
from pathlib import Path
from types import TracebackType
from typing import Any, Final, Literal, Self

import eta_rxncat
from eta_rxncat.conformers import EmbeddingFailedError, EnsembleEmptyError
from eta_rxncat.conformers.crest_sampler import check_crest
from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.core import (
    BOND_MOTION_REASONS,
    EnergeticSpanResult,
    EngineIdentity,
    FallbackAttempt,
    FallbackRecord,
    FrequencyDispositionRecord,
    GraphNodeResult,
    OptimizerIdentity,
    PathwayPruningRule,
    PathwaySpec,
    PruningDecision,
    ReactionNode,
    RefineLevel,
    RunPlan,
    SampleKeyRecord,
    SchedulerRun,
    SelectivityResult,
    SpeciesUnitRecord,
    StageConfig,
    StallRecord,
    TaskOutcome,
    TemplateGeometry,
    TopologyAuditRecord,
    TSEnsemble,
    TSUnitRecord,
    topology_audit_order,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.core.run_plan_models import (
    ConformerMemberRecord,
    DroppedConformerRecord,
    SpeciesConformerRecord,
    species_conformer_order,
    species_unit_order,
    stall_order,
    ts_unit_order,
)
from eta_rxncat.engines import HARTREE_KCAL_MOL, Engine
from eta_rxncat.optimize import (
    GeometricOptimizer,
    NoiseAwarePRFOOptimizer,
    OptimizerWorkerDiedError,
    PRFOOptimizer,
    TransitionStateOptimizer,
)
from eta_rxncat.orchestrator import refine
from eta_rxncat.orchestrator._runlock import acquire
from eta_rxncat.orchestrator.energetic_span import NodeComposition, analyze_cycle
from eta_rxncat.orchestrator.run_plan import BoundLevel, BoundPlan, BoundTSTemplate, bind_plan
from eta_rxncat.orchestrator.selectivity import evaluate_pathway_pruning, score_selectivity
from eta_rxncat.orchestrator.species import (
    LazyEngineGroup,
    Recipe,
    SinglePoint,
    SpeciesAudit,
    SpeciesResult,
    SpeciesStall,
    run_species,
)
from eta_rxncat.orchestrator.topology_audit import IdentityVerdict
from eta_rxncat.orchestrator.ts import (
    TSRecipe,
    TSRunResult,
    with_bond_motion,
    with_forming_window,
    with_min_overlap,
)
from eta_rxncat.orchestrator.ts_ensemble import (
    STALL_REASON,
    MemberGates,
    TSEnsembleRun,
    run_ts_ensemble_detailed,
)
from eta_rxncat.orchestrator.ts_fallback import (
    enumerated_pathway_inputs,
    falls_through,
    run_ts_with_fallback,
)
from eta_rxncat.store import ArtifactStatus, ArtifactStore, StageKey, geometry_payload, h

EngineFactory = Callable[[StageConfig], type[Engine]]
"""The test-only engine seam: a stage -> the ``Engine`` subclass that keys and builds it (R44)."""

SpeciesReasonClass = Literal["template", "benign", "host"]

SPECIES_REASONS: Final[Mapping[str, SpeciesReasonClass]] = {
    "not_a_minimum": "template",
    "optimization_failed": "template",
    "energy_window": "benign",
    "duplicate_after_push": "benign",
    "mirror_partner": "benign",
    "scf_convergence": "host",
    "optimizer_stall": "host",
    "no_embedding": "template",
    "dedup_capped": "host",
}
"""Every drop reason of the species runner (R10); an unlisted reason counts as ``host``."""

_WORKER_DIED: Final = "optimizer_worker_died"
_ALL_FAILED: Final = "all_templates_failed"
_NOT_CODE: Final = re.compile(r"[^A-Za-z0-9_.:+=,@-]")
_CLASH_REASON: Final = "seed:seed_clash"
_PRE_RELAX_KIND: Final = "constrained_preopt"

_PROJECTED_TASK_FIELDS: Final = (
    "task_id",
    "phase",
    "node_id",
    "template_id",
    "level_id",
    "stage_kind",
    "status",
    "reason_code",
    "stage_keys",
)


def _code(text: str) -> str:
    """``text`` as a reason code (characters a code may not carry become ``_``)."""
    return _NOT_CODE.sub("_", text)


def canonical_json(value: Any) -> bytes:
    """Sorted-key, compact ASCII JSON of ``value``; a non-finite float is refused."""
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def result_projection(run: SchedulerRun) -> dict[str, Any]:
    """The part of a run that equal runs share (mission R28).

    Nodes, selectivity, pruning, cycles and, per task, its identity, status, reason and stage keys.
    ``computed`` and ``cached`` both become ``done``; calls, rows, timings and the review lists
    (``ts_units``, ``species_units``, ``stalls``, ``topology_audits``, ``species_conformers``)
    are left out. A node's
    fallback attempts keep every field but the measured ``wall_time_s`` (R62). An infinite
    selectivity ratio is the string ``"Infinity"``.

    Args:
        run: The record.

    Returns:
        A JSON-ready mapping; compare it through :func:`canonical_json`.
    """
    data = run.model_dump(mode="json")
    tasks = []
    for task in data["tasks"]:
        projected = {name: task[name] for name in _PROJECTED_TASK_FIELDS}
        if projected["status"] in ("computed", "cached"):
            projected["status"] = "done"
        tasks.append(projected)
    for node in data["nodes"].values():
        for attempt in (node.get("fallback") or {}).get("attempts", ()):
            attempt.pop("wall_time_s", None)
    return {
        "nodes": data["nodes"],
        "selectivity": data["selectivity"],
        "pruning": data["pruning"],
        "cycles": data["cycles"],
        "tasks": tasks,
    }


def member_gates_for(level: BoundLevel, *, core_only_bool: bool = False) -> MemberGates:
    """The TS member gates of a level's engine (the v0.6.0 Q-TJ4 "A" rule).

    ``xtb_subprocess`` (GFN2) gates the mode count, the active core and the identity core (the
    forming-stretch overlap at the validator's threshold and the forming bonds in phase). For a
    G-E template (v0.10.5, ADR-0103) the core reads the same options: the signed overlap at that
    threshold, and every declared bond determined, in its direction and at its least score.
    ``uma_direct``, and **every other engine**, gate the mode count, the active core and the full
    identity: the stricter branch.

    Args:
        level: The level.
        core_only_bool: Gate the GFN2 set whatever the engine (DFT refinement, R35).

    Returns:
        ``{check name: passed}`` per TS run; ``{"validation": False}`` without a validation.
    """
    core_only_bool = core_only_bool or level.engine_stage.engine == "xtb_subprocess"

    def gates(result: TSRunResult) -> dict[str, bool]:
        validation = result.validation
        if validation is None:
            return {"validation": False}
        checks = {
            "mode_count": validation.mode_count_passed_bool,
            "active_core": validation.active_core_passed_bool,
        }
        if not core_only_bool:
            checks["identity"] = validation.identity_passed_bool
        else:
            motion = validation.bond_motion
            # G-E (v0.10.5, ADR-0103): an opted-in template's core reads the signed overlap
            overlap = (
                validation.forming_stretch_overlap if motion is None else motion.signed_overlap
            )
            threshold = validation.options.min_forming_stretch_overlap
            checks["forming_overlap"] = overlap is not None and overlap >= threshold
            checks["forming_in_phase"] = validation.forming_bonds_in_phase_bool is True
            if motion is not None:
                checks["bond_motion"] = not set(validation.reasons) & BOND_MOTION_REASONS
        return checks

    return gates


# --- Optimizers --------------------------------------------------------------------------------


class _ConfiguredGeometric(GeometricOptimizer):
    """geomeTRIC with a level's options laid over every call's, so they reach and key each run."""

    def __init__(self, level_options: Mapping[str, ScalarValue]) -> None:
        super().__init__()
        self._level_options = dict(level_options)

    def resolved_options(self, options: Mapping[str, ScalarValue] | None) -> dict[str, ScalarValue]:
        return super().resolved_options({**(options or {}), **self._level_options})


def _minimizer(level: BoundLevel) -> GeometricOptimizer:
    """The level's minimizer: geomeTRIC, with the level's options if it names ``geometric``."""
    if level.optimizer == "geometric" and level.optimizer_options:
        return _ConfiguredGeometric(level.optimizer_options)
    return GeometricOptimizer()


def _ts_optimizer(level: BoundLevel) -> TransitionStateOptimizer:
    """The level's TS search (its options reach it through the recipe).

    A ``pyscf_gpu_cpu`` (DFT) level gets ``NoiseAwarePRFOOptimizer`` (v0.10.7, ADR-0114): the
    GPU's last-bit energy noise is the size of a late P-RFO step's predicted change, so its accept
    test judges such a step by the gradient. Every other level keeps ``PRFOOptimizer`` and its key.
    """
    if level.engine_stage.engine == "pyscf_gpu_cpu":
        return NoiseAwarePRFOOptimizer()
    return PRFOOptimizer()


# --- The recording store -----------------------------------------------------------------------


@dataclass(frozen=True)
class _Event:
    """One store lookup, store write or engine call, in order."""

    what: Literal["get", "put", "call"]
    kind: str | None = None
    key: str | None = None
    geometry_hash: str | None = None


class _Log:
    """The events of the runner call in progress."""

    def __init__(self) -> None:
        self.events: list[_Event] = []

    def call(self) -> None:
        self.events.append(_Event("call"))

    def take(self) -> list[_Event]:
        events, self.events = self.events, []
        return events


class _RecordingStore(ArtifactStore):
    """An ``ArtifactStore`` that records each lookup and write; it changes nothing else."""

    def __init__(self, path: Path, log: _Log) -> None:
        super().__init__(path)
        self._log = log

    def get(self, key: StageKey) -> dict[str, Any] | None:
        payload = super().get(key)
        self._log.events.append(_Event("get", key.stage_kind, key.key, key.geometry_hash))
        return payload

    def put(self, key: StageKey, status: ArtifactStatus, payload: Mapping[str, object]) -> None:
        super().put(key, status, payload)
        self._log.events.append(_Event("put", key.stage_kind, key.key))


# --- Level groups ------------------------------------------------------------------------------


class _LevelGroups:
    """The engines and minimizer of the current level group, released on a level change."""

    def __init__(self, factory: EngineFactory | None, log: _Log) -> None:
        self._factory = factory
        self._log = log
        self._level_id: str | None = None
        self._group: LazyEngineGroup | None = None
        self._scope: Any = None
        self._minimizer: GeometricOptimizer | None = None

    def identity(self, level: BoundLevel) -> EngineIdentity:
        """The current group's engine identity for ``level``, from ``keying`` alone (R59)."""
        assert self._group is not None and level.level_id == self._level_id
        return self._group(level.engine_stage, level.engine_runtime).identity

    def use(self, level: BoundLevel) -> GeometricOptimizer:
        """Enter ``level``'s group (releasing another's) and return its minimizer."""
        if level.level_id != self._level_id or self._minimizer is None:
            self.close()
            group = LazyEngineGroup(self._factory, self._log.call)
            self._scope = group.scope()
            self._scope.__enter__()
            self._group = group
            self._level_id = level.level_id
            self._minimizer = _minimizer(level)
        return self._minimizer

    def close(self) -> None:
        """Stop the minimizer's worker and release the group's engines."""
        minimizer, self._minimizer = self._minimizer, None
        scope, self._scope = self._scope, None
        self._group = None
        self._level_id = None
        try:
            if minimizer is not None:
                minimizer.close()
        finally:
            if scope is not None:
                scope.__exit__(None, None, None)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()


# --- Run state ---------------------------------------------------------------------------------


def _species_geometry(runs: Mapping[int, SpeciesResult]) -> refine.LevelGeometry:
    """The kept geometries of a species node's component runs."""
    return refine.LevelGeometry(
        species={i: tuple(r.state for r in run.ensemble.records) for i, run in runs.items()}
    )


def _ts_geometry(run: TSEnsembleRun) -> refine.LevelGeometry:
    """A TS node's ensemble and the rows holding its members' geometries."""
    return refine.LevelGeometry(ensemble=run.ensemble, samples=run.samples)


@dataclass
class _Node:
    """What one graph node has done so far."""

    node: ReactionNode
    status: Literal["computed", "pruned", "failed", "stopped", "unbound"] | None = None
    reason: str | None = None
    template: TemplateGeometry | None = None
    fallback: FallbackRecord | None = None
    g: dict[str, float] = field(default_factory=dict)
    e: dict[str, float] = field(default_factory=dict)
    """E per level id, of the lowest-G member (ADR-0093)."""
    ensembles: dict[str, TSEnsemble] = field(default_factory=dict)
    opt: Callable[[], refine.LevelGeometry] | None = None
    """Gives the last opt level's geometry; read only when a refinement needs it."""
    refined: dict[int, refine.LevelGeometry] = field(default_factory=dict)
    """Per refinement level index that changed the geometry, what it left."""
    sigma_provisional: str | None = None
    """Why a free energy of the node rests on a provisional sigma (v0.10.0, R12)."""

    def previous(self, index: int, kind: str) -> refine.LevelGeometry:
        """What refinement ``index`` starts from, for every ``kind`` (R64).

        The latest earlier refinement that changed the geometry (``reoptimize`` or
        ``ts_refine``), else the last opt level. A ``single_point`` leaves no geometry.
        """
        earlier = [i for i in self.refined if i < index]
        if earlier:
            return self.refined[max(earlier)]
        assert self.opt is not None  # a computed node ran an opt level
        return self.opt()

    def result(self) -> GraphNodeResult:
        return GraphNodeResult(
            node_id=self.node.id,
            status=self.status or "unbound",
            template_id_used=None if self.template is None else self.template.id,
            fallback=self.fallback,
            g_hartree_by_level=dict(sorted(self.g.items())),
            e_hartree_by_level=dict(sorted(self.e.items())),
            reason_code=None if self.reason is None else _code(self.reason),
            sigma_provisional_reason=self.sigma_provisional,
        )


@dataclass(frozen=True)
class _Work:
    """The position of one runner call in the task order."""

    phase: Literal["A", "B"]
    tier: int
    level_index: int
    level_id: str
    node_id: str


@dataclass(frozen=True)
class _Failure:
    """How a runner call failed: the task status and its reason."""

    status: Literal["failed", "stopped"]
    reason: str


def _identity_fields(verdict: IdentityVerdict | None) -> dict[str, Any]:
    """The identity fields of a ``TopologyAuditRecord`` (v0.10.4); empty ones leave the dump."""
    if verdict is None:
        return {}
    return {
        "identity_reason": verdict.reason,
        "h_moved": [list(item) for item in verdict.h_moved],
        "metal_contacts_formed": [list(item) for item in verdict.metal_contacts_formed],
        "metal_contacts_lost": [list(item) for item in verdict.metal_contacts_lost],
        "h_move": [list(item) for item in verdict.h_move],
    }


def _record(
    node_id: str, attempts: Sequence[FallbackAttempt], chosen: str | None, stop: str | None
) -> FallbackRecord | None:
    """The fallback record of a walk, or ``None`` when every attempt was the chosen one."""
    if all(a.outcome == "chosen" for a in attempts):
        return None
    return FallbackRecord(
        node_id=node_id, attempts=list(attempts), chosen_template_id=chosen, stop_reason=stop
    )


def _attempt(
    template_id: str, rank: int, outcome: str, reason: str | None, wall: float = 0.0
) -> FallbackAttempt:
    return FallbackAttempt.model_validate(
        {
            "template_id": template_id,
            "rank": rank,
            "outcome": outcome,
            "reason": reason,
            "wall_time_s": wall,
        }
    )


def _conformer_record(
    work: _Work,
    template_id: str,
    component: int,
    result: SpeciesResult,
    *,
    coverage_bool: bool = False,
) -> SpeciesConformerRecord:
    """The ensemble of one species run, as the runner built it (T12).

    Nothing is re-derived: the weights, the lowest index, the temperature and the ensemble free
    energy are the runner's; ``g_rel_kcal_mol`` is each member's G minus the lowest member's, in
    kcal/mol, and the drop codes are the runner's verbatim.

    ``rmsd_heavy_atom_only`` is written ``True`` for a metal species as it was in v0.10.0 (a
    released record keeps its bytes). It no longer says how a multi-conformer species was
    deduplicated: since v0.10.4 (ADR-0098) that is the graph-consistent pairing over every atom,
    recorded in ``dedup_run``.

    ``coverage_bool`` (v0.10.4, R17) adds the pool size, the pre-dedup survivors and
    ``lowest_is_seed_bool``. The caller sets it from ``plan.ensemble_options.ensemble_records_bool``
    (``frozen_drift_max_angstrom`` or ``crest_energy_window_kcal_mol`` set), so a plan that asks
    for neither keeps its record's bytes.
    """
    ensemble = result.ensemble
    lowest_g = ensemble.records[ensemble.lowest_index].thermo.gibbs_free_energy_hartree
    members = [
        ConformerMemberRecord(
            member_index=index,
            source_ids=sorted(record.source_ids),
            g_hartree=record.thermo.gibbs_free_energy_hartree,
            g_rel_kcal_mol=(record.thermo.gibbs_free_energy_hartree - lowest_g) * HARTREE_KCAL_MOL,
            degeneracy=record.degeneracy,
            boltzmann_weight=weight,
            frequency_key=result.frequency_keys.get(tuple(record.source_ids), ""),
        )
        for index, (record, weight) in enumerate(
            zip(ensemble.records, ensemble.boltzmann_weights, strict=True)
        )
    ]
    return SpeciesConformerRecord(
        node_id=work.node_id,
        template_id=template_id,
        component_index=component,
        level_id=work.level_id,
        temperature_k=ensemble.temperature_k,
        ensemble_gibbs_hartree=ensemble.ensemble_gibbs_hartree,
        lowest_index=ensemble.lowest_index,
        members=members,
        dropped=[
            DroppedConformerRecord(source_id=source_id, reason_code=reason)
            for source_id, reason in sorted(result.dropped)
        ],
        sampler_used=result.sampler_used,
        sampler_fallback_reason=result.sampler_fallback_reason,
        torsion_supplement=result.torsion_supplement,
        torsion_supplement_sha256=result.torsion_supplement_sha256,
        rmsd_heavy_atom_only=True if contains_metal(ensemble.records[0].state.symbols) else None,
        pool_size=result.pool_size if coverage_bool else None,
        pre_dedup_survivors=result.pre_dedup_survivors if coverage_bool else None,
        lowest_is_seed_bool=result.lowest_is_seed_bool if coverage_bool else None,
        pool_dedup=result.pool_dedup,
        dedup_run=result.dedup_run,
        dedup_after_push_run=result.dedup_after_push_run,
        mirror_method=result.mirror_method,
        mirror_outcome=result.mirror_outcome,
        sigma_provisional_reason=next(
            (
                r.thermo.sigma_provisional_reason
                for r in ensemble.records
                if r.thermo.sigma_provisional_reason
            ),
            None,
        ),
    )


def _classify(reasons: Sequence[tuple[int, str]]) -> tuple[str, bool]:
    """Return the reason that decides an empty ensemble and whether the template is at fault.

    It is the template's fault when at least one reason is a template fault and every reason that
    is not benign is a template fault (R10).
    """
    by_class: dict[str, list[str]] = {"template": [], "benign": [], "host": []}
    for _, reason in reasons:
        by_class[SPECIES_REASONS.get(reason, "host")].append(reason)
    if by_class["host"]:
        return by_class["host"][0], False
    if by_class["template"]:
        return by_class["template"][0], True
    return (reasons[0][1] if reasons else "no_conformer"), False


def _pathway_nodes(plan: RunPlan) -> dict[str, list[ReactionNode]]:
    """Per pathway label, its TS nodes of lowest priority."""
    found: dict[str, list[ReactionNode]] = {}
    for node in plan.graph.nodes:
        if node.kind == "transition_state" and node.pathway is not None:
            found.setdefault(node.pathway, []).append(node)
    return {
        label: [n for n in nodes if n.priority == min(m.priority for m in nodes)]
        for label, nodes in found.items()
    }


def _candidate_nodes(plan: RunPlan) -> list[str]:
    """The TS nodes whose templates are the candidate's grafts (R60)."""
    if plan.candidate is None:
        return []
    suffix = f"__{plan.candidate.candidate_id}"
    return [
        n.id
        for n in plan.graph.nodes
        if n.kind == "transition_state" and all(t.id.endswith(suffix) for t in n.templates)
    ]


def _check_plan(bound: BoundPlan) -> None:
    """Refuse, before the lock and any engine call, what the run could not carry out."""
    plan = bound.plan
    for level in plan.levels:
        if level.optimizer is None and level.optimizer_options:
            raise ValueError(f"level '{level.id}': optimizer_options need an optimizer")
    gate = plan.gate_level_id
    if gate is not None and gate not in [
        *plan.opt_level_ids,
        *(r.level_id for r in plan.refine_levels),
    ]:
        raise ValueError(f"gate_level_id '{gate}' is neither an opt level nor a refine level")
    refined: dict[str, set[str]] = {}
    first: dict[str, str] = {}  # node kind -> level id of its first refine entry
    for entry in plan.refine_levels:
        if entry.level_id in plan.opt_level_ids:
            raise ValueError(f"refine level '{entry.level_id}' is also an opt level")
        covered = {k for k in ("intermediate", "transition_state") if refine.applies(entry.kind, k)}
        if covered & refined.setdefault(entry.level_id, set()):
            raise ValueError(f"refine level '{entry.level_id}' refines the same nodes twice")
        refined[entry.level_id] |= covered
        # Phase A runs only the gate level's entries, so nothing may come before them
        earlier = sorted({first[k] for k in covered if k in first})
        if entry.level_id == gate and earlier:
            raise ValueError(
                f"gate level '{gate}' must be the first refinement of its nodes: refine level "
                f"'{earlier[0]}' precedes it in refine_levels for the same node kind"
            )
        for node_kind in covered:
            first.setdefault(node_kind, entry.level_id)
    if plan.selectivity_kind is not None:
        for label, nodes in _pathway_nodes(plan).items():
            if len(nodes) > 1:
                raise ValueError(
                    f"pathway '{label}' has several TS nodes of one priority: "
                    f"{sorted(n.id for n in nodes)}"
                )
    for node_id in _candidate_nodes(plan):
        templates = bound.ts[node_id].templates
        if templates[0].expected_face is None:
            raise ValueError(f"candidate TS node '{node_id}' has no expected face")
        if any(t.orientation_centers != templates[0].orientation_centers for t in templates):
            raise ValueError(
                f"candidate TS node '{node_id}': its templates' orientation centers differ"
            )


def _check_crest_binding(bound: BoundPlan) -> None:
    """Refuse, before the lock, a CREST plan this host cannot run (v0.10.0, R29, T27).

    A plan with a TS binding and ``sampler: crest`` needs the binary at the pinned version and a
    temporary root on disk; ``bind_plan`` stays pure, so the check is here.

    Raises:
        eta_rxncat.engines.errors.CrestUnavailableError: with its ``code``.
    """
    options = bound.plan.ensemble_options
    if bound.ts and options.sampler == "crest" and not options.seeds_only_bool:
        check_crest()


def _with_topology(bound: BoundPlan) -> BoundPlan:
    """The bound plan with each species spec carrying the plan's topology policy and rings (R3, R6).

    The binder builds the specs from the species bindings alone; the policy is the plan's.
    """
    plan = bound.plan
    rings = {
        (b.node_id, b.template_id, b.component_index): tuple(tuple(r) for r in b.spectator_rings)
        for b in plan.species
    }
    species = {
        node_id: tuple(
            replace(
                item,
                spec=replace(
                    item.spec,
                    topology_policy=plan.topology_policy,
                    spectator_rings=rings.get(
                        (item.node_id, item.template_id, item.component_index), ()
                    ),
                ),
            )
            for item in items
        )
        for node_id, items in bound.species.items()
    }
    return replace(bound, species=species)


class _Scheduler:
    """One run: the bound plan, the open store, the node states and the task list."""

    def __init__(
        self, bound: BoundPlan, store: _RecordingStore, log: _Log, groups: _LevelGroups
    ) -> None:
        self.bound = _with_topology(bound)
        self.plan = bound.plan
        self.ts_rings = {
            (b.node_id, t.template_id): tuple(tuple(r) for r in t.spectator_rings)
            for b in self.plan.ts
            for t in b.templates
        }
        self.topology_audits: list[TopologyAuditRecord] = []
        self.store = store
        self.log = log
        self.groups = groups
        self.nodes = {n.id: _Node(n) for n in self.plan.graph.nodes}
        self.tasks: list[tuple[tuple[Any, ...], TaskOutcome]] = []
        self.ts_units: list[TSUnitRecord] = []
        self.species_units: list[SpeciesUnitRecord] = []
        self.species_conformers: list[SpeciesConformerRecord] = []
        self.stalls: list[StallRecord] = []
        self.candidates = set(_candidate_nodes(self.plan))
        self.pathways = {label: nodes[0] for label, nodes in _pathway_nodes(self.plan).items()}
        self.decisions: list[PruningDecision] = []
        self.refined: set[tuple[int, str]] = set()
        self.gate_level_id = self.plan.gate_level_id or self.plan.opt_level_ids[-1]
        self.gate_refine_indices = [
            i for i, r in enumerate(self.plan.refine_levels) if r.level_id == self.gate_level_id
        ]

    # tasks ----------------------------------------------------------------------------------

    def emit(
        self,
        work: _Work,
        events: Sequence[_Event],
        *,
        template: tuple[str, int] | None,
        component: int = 0,
        failure: _Failure | None = None,
    ) -> None:
        """Add one task per stage kind of a runner call (engine calls go to the last lookup)."""
        stages: dict[str | None, dict[str, Any]] = {}
        current: str | None = None
        for event in events:
            if event.what == "get":
                current = event.kind
            kind = current if event.what == "call" else event.kind
            stage = stages.setdefault(kind, {"keys": {}, "calls": 0, "rows": 0})
            if event.what == "call":
                stage["calls"] += 1
            else:
                assert event.key is not None
                stage["keys"][event.key] = None
                stage["rows"] += event.what == "put"
        if not stages:
            if failure is None:
                return
            stages[None] = {"keys": {}, "calls": 0, "rows": 0}
        for index, (kind, stage) in enumerate(stages.items()):
            last = index == len(stages) - 1
            status: str = "computed" if stage["calls"] or stage["rows"] else "cached"
            reason = None
            if last and failure is not None:
                status, reason = failure.status, _code(failure.reason)
            self.add(
                work,
                template=template,
                component=component,
                stage_index=index,
                stage_kind=kind,
                status=status,
                reason=reason,
                keys=list(stage["keys"]),
                calls=stage["calls"],
                rows=stage["rows"],
            )

    def add(
        self,
        work: _Work,
        *,
        template: tuple[str, int] | None,
        status: str,
        component: int = 0,
        stage_index: int = 0,
        stage_kind: str | None = None,
        reason: str | None = None,
        keys: Sequence[str] = (),
        calls: int = 0,
        rows: int = 0,
    ) -> None:
        """Append one task with its sort key."""
        template_id, rank = (None, 0) if template is None else template
        task_id = ":".join(
            [
                work.phase,
                str(work.tier),
                str(work.level_index),
                work.level_id,
                work.node_id,
                template_id or "-",
                str(component),
                stage_kind or "-",
            ]
        )
        order = (
            work.phase,
            work.tier,
            work.level_index,
            work.node_id,
            rank,
            component,
            stage_index,
        )
        outcome = TaskOutcome.model_validate(
            {
                "task_id": task_id,
                "phase": work.phase,
                "node_id": work.node_id,
                "template_id": template_id,
                "level_id": work.level_id,
                "stage_kind": stage_kind,
                "status": status,
                "reason_code": reason,
                "stage_keys": list(keys),
                "engine_calls": calls,
                "rows_created": rows,
            }
        )
        self.tasks.append((order, outcome))

    # review units (R61) ---------------------------------------------------------------------

    def mark_sigma(self, node_id: str, reason: str | None) -> None:
        """Remember that a free energy of the node rests on a provisional sigma (R12)."""
        if reason is not None:
            self.nodes[node_id].sigma_provisional = reason

    def add_species_unit(
        self,
        work: _Work,
        level: BoundLevel,
        optimizer: OptimizerIdentity,
        template_id: str,
        component: int,
        result: object,
        stalls: Sequence[SpeciesStall],
        audits: Sequence[SpeciesAudit] = (),
    ) -> None:
        """Record one component run; ``result`` has no keys when the run raised.

        ``audits`` are the topology audits of a run that raised; a result carries its own.
        """
        keys: dict[str, list[str]] = {}
        dispositions: list[FrequencyDispositionRecord] = []
        if isinstance(result, SpeciesResult):
            keys = {kind: list(found) for kind, found in result.keys.items()}
            dispositions = [
                FrequencyDispositionRecord.model_validate(asdict(item))
                for item in result.frequency_dispositions
            ]
            stalls = result.stalls
            audits = result.topology_audits
        self.topology_audits.extend(
            TopologyAuditRecord(
                node_id=work.node_id,
                template_id=template_id,
                component_index=component,
                level_id=work.level_id,
                stage_kind="geometry_opt",
                member_index=audit.member_index,
                check=audit.check,
                role="species_member",
                start_matches_declared_bool=audit.start_matches_declared_bool,
                audit=audit.audit,
                disposition=audit.disposition,
                reason_code=audit.reason_code,
                **_identity_fields(audit.identity),
            )
            for audit in audits
        )
        self.species_units.append(
            SpeciesUnitRecord(
                node_id=work.node_id,
                template_id=template_id,
                component_index=component,
                level_id=work.level_id,
                engine=self.groups.identity(level),
                optimizers=[optimizer],
                stage_keys=keys,
                frequency_dispositions=dispositions,
            )
        )
        if isinstance(result, SpeciesResult):
            conformers = _conformer_record(
                work,
                template_id,
                component,
                result,
                coverage_bool=self.plan.ensemble_options.ensemble_records_bool,
            )
            self.species_conformers.append(conformers)
            self.mark_sigma(work.node_id, conformers.sigma_provisional_reason)
        self.stalls.extend(
            StallRecord(
                node_id=work.node_id,
                template_id=template_id,
                level_id=work.level_id,
                stage_kind="geometry_opt",
                sample_index=stall.conformer_id,
                code="optimizer_stall",
                budget_kind=stall.budget_kind,
                budget_s=stall.budget_s,
                last_gap_s=stall.last_gap_s,
                wall_time_s=None,
            )
            for stall in stalls
        )

    def add_ts_units(
        self,
        work: _Work,
        level: BoundLevel,
        optimizers: Sequence[OptimizerIdentity],
        fallback: FallbackRecord,
        runs: Mapping[str, object],
    ) -> None:
        """Record one unit per attempted template; ``runs`` maps a template to its run."""
        frozen = {t.template_id: t.frozen for t in self.bound.ts[work.node_id].templates}
        for attempt in fallback.attempts:
            run = runs.get(attempt.template_id)
            ensemble: TSEnsemble | None = None
            samples: list[SampleKeyRecord] = []
            capped = False
            if isinstance(run, TSEnsembleRun):
                ensemble, capped = run.ensemble, run.stall_cap_reached_bool
                samples = [SampleKeyRecord.model_validate(asdict(s)) for s in run.samples]
                self.topology_audits.extend(
                    TopologyAuditRecord(
                        node_id=work.node_id,
                        template_id=attempt.template_id,
                        component_index=None,
                        level_id=work.level_id,
                        stage_kind="ts_opt",
                        member_index=sample_audit.index,
                        check="ts_sample",
                        role="ts_sample",
                        start_matches_declared_bool=None,
                        audit=sample_audit.audit,
                        disposition="recorded",
                        **_identity_fields(sample_audit.identity),
                    )
                    for sample_audit in run.topology_audits
                )
                self.stalls.extend(
                    StallRecord(
                        node_id=work.node_id,
                        template_id=attempt.template_id,
                        level_id=work.level_id,
                        stage_kind="constrained_preopt",
                        sample_index=stall.index,
                        code=STALL_REASON,
                        budget_kind=stall.budget_kind,
                        budget_s=stall.budget_s,
                        last_gap_s=stall.last_gap_s,
                        wall_time_s=stall.wall_time_s,
                    )
                    for stall in run.stalls
                )
            if ensemble is not None:
                self.mark_sigma(work.node_id, ensemble.sigma_provisional_reason)
            self.ts_units.append(
                TSUnitRecord(
                    node_id=work.node_id,
                    template_id=attempt.template_id,
                    level_id=work.level_id,
                    engine=self.groups.identity(level),
                    optimizers=list(optimizers),
                    fallback=fallback,
                    ensemble=ensemble,
                    samples=samples,
                    stall_cap_reached_bool=capped,
                    frozen_atoms=frozen.get(attempt.template_id),
                    min_forming_stretch_overlap=self.min_overlap(work.node_id, attempt.template_id),
                    min_bond_motion_score=self.bond_motion_score(work.node_id, attempt.template_id),
                )
            )

    # recipes --------------------------------------------------------------------------------

    def species_recipe(self, level: BoundLevel, minimizer: GeometricOptimizer) -> Recipe:
        options = level.optimizer_options if level.optimizer == "geometric" else {}
        return Recipe(
            level.level_id,
            level.engine_stage,
            minimizer,
            optimizer_options=options,
            thermo_config=self.plan.graph.thermo,
            engine_runtime=dict(level.engine_runtime),
        )

    def min_overlap(self, node_id: str, template_id: str) -> float | None:
        """The plan's per-TS overlap threshold of one template, or ``None`` (ADR-0094)."""
        return next(
            (
                t.min_forming_stretch_overlap
                for binding in self.plan.ts
                if binding.node_id == node_id
                for t in binding.templates
                if t.template_id == template_id
            ),
            None,
        )

    def bond_motion_score(self, node_id: str, template_id: str) -> float | None:
        """The plan's G-E least per-bond score of one template, or ``None`` (ADR-0103)."""
        return next(
            (
                t.min_bond_motion_score
                for binding in self.plan.ts
                if binding.node_id == node_id
                for t in binding.templates
                if t.template_id == template_id
            ),
            None,
        )

    def template_recipe(
        self, level: BoundLevel, node_id: str, template: BoundTSTemplate
    ) -> TSRecipe:
        """The level's TS recipe with one template's window, threshold and G-E (v0.10.5)."""
        return with_bond_motion(
            with_min_overlap(
                with_forming_window(self.ts_recipe(level), template.forming_window_angstrom),
                self.min_overlap(node_id, template.template_id),
            ),
            template.spec.breaking_bonds,
            self.bond_motion_score(node_id, template.template_id),
        )

    def ts_recipe(self, level: BoundLevel) -> TSRecipe:
        options = level.optimizer_options if level.optimizer == "prfo" else {}
        return TSRecipe(
            name=level.level_id,
            engine_stage=level.engine_stage,
            ts_optimizer=_ts_optimizer(level),
            ts_options=options,
            thermo_config=self.plan.graph.thermo,
            engine_runtime=dict(level.engine_runtime),
        )

    # Phase A --------------------------------------------------------------------------------

    def phase_a(self) -> None:
        tiers = self.bound.tiers
        for position, node_ids in enumerate(tiers):
            priority = self.nodes[node_ids[0]].node.priority
            for level_index, level_id in enumerate(self.plan.opt_level_ids):
                for node_id in node_ids:
                    self.run_opt(_Work("A", priority, level_index, level_id, node_id))
            for index in self.gate_refine_indices:
                for state in self.refinable(max_priority=priority):
                    self.run_refine("A", index, state)
            self.gate(priority, last=position == len(tiers) - 1)

    def run_opt(self, work: _Work) -> None:
        state = self.nodes[work.node_id]
        if state.status == "pruned":
            return
        if work.level_index and self.plan.opt_level_ids[work.level_index - 1] not in state.g:
            self.add(work, template=None, status="skipped_upstream")
            return
        level = self.bound.levels[work.level_id]
        minimizer = self.groups.use(level)
        if state.node.kind != "transition_state":
            self.run_species_node(work, state, level, self.species_recipe(level, minimizer))
        elif work.node_id in self.candidates:
            self.run_candidate_node(work, state, level, minimizer)
        else:
            self.run_ts_node(work, state, level, minimizer)

    def fail(self, state: _Node, status: Literal["failed", "stopped"], reason: str) -> None:
        state.status, state.reason = status, reason

    def succeed(
        self, state: _Node, level_id: str, template: TemplateGeometry, g: float, e: float
    ) -> None:
        state.status, state.reason, state.template = "computed", None, template
        state.g[level_id] = g
        state.e[level_id] = e

    def run_species_node(
        self, work: _Work, state: _Node, level: BoundLevel, recipe: Recipe
    ) -> None:
        """Walk the node's bound templates by rank, falling through only on the R10 rule."""
        node = state.node
        attempts: list[FallbackAttempt] = []
        for template in sorted(node.templates, key=lambda t: t.rank):
            items = [b for b in self.bound.species.get(node.id, ()) if b.template_id == template.id]
            if len(items) != len(template.components):
                continue
            total = 0.0
            total_e = 0.0
            runs_by_component: dict[int, SpeciesResult] = {}
            failure: _Failure | None = None
            for item in items:
                reason: str | None = None
                falls = False
                result: object = None
                stalls: Sequence[SpeciesStall] = ()
                audits: Sequence[SpeciesAudit] = ()
                try:
                    result = ran = run_species(item.spec, recipe, self.store)
                except EnsembleEmptyError as exc:
                    reason, falls = _classify(exc.reasons)
                    stalls = getattr(exc, "species_stalls", ())
                    audits = getattr(exc, "topology_audits", ())
                except OptimizerWorkerDiedError:
                    reason = _WORKER_DIED
                except EmbeddingFailedError:
                    # no ETKDG pass embedded this template's SMILES: the template's fault
                    reason, falls = "no_embedding", True
                else:
                    total += item.count * ran.ensemble.ensemble_gibbs_hartree
                    total_e += item.count * refine.lowest_conformer_energy(ran.ensemble)
                    runs_by_component[item.component_index] = ran
                self.add_species_unit(
                    work,
                    level,
                    recipe.optimizer.identity,
                    template.id,
                    item.component_index,
                    result,
                    stalls,
                    audits,
                )
                if reason is not None:
                    failure = _Failure("failed" if falls else "stopped", reason)
                self.emit(
                    work,
                    self.log.take(),
                    template=(template.id, template.rank),
                    component=item.component_index,
                    failure=failure,
                )
                if failure is not None:
                    break
            if failure is None:
                attempts.append(_attempt(template.id, template.rank, "chosen", None))
                state.fallback = _record(node.id, attempts, template.id, None)
                state.opt = partial(_species_geometry, runs_by_component)
                self.succeed(state, work.level_id, template, total, total_e)
                return
            if failure.status == "stopped":
                attempts.append(_attempt(template.id, template.rank, "stopped", failure.reason))
                stop = f"stopped:{failure.reason}"
                state.fallback = _record(node.id, attempts, None, stop)
                self.fail(state, "stopped", stop)
                return
            attempts.append(_attempt(template.id, template.rank, "fell_through", failure.reason))
        if not attempts:  # the RunPlan validator binds rank 1, so this is unreachable today
            state.status, state.reason = "unbound", None
            return
        state.fallback = _record(node.id, attempts, None, _ALL_FAILED)
        self.fail(state, "failed", _ALL_FAILED)

    def run_ts_node(
        self, work: _Work, state: _Node, level: BoundLevel, minimizer: GeometricOptimizer
    ) -> None:
        """Walk the node's bound TS templates by rank under ``falls_through``."""
        node = state.node
        bound = self.bound.ts[node.id]
        templates: Sequence[BoundTSTemplate] = bound.templates
        if not self.plan.ts_fallback_bool:
            templates = templates[:1]
        recipe = self.ts_recipe(level)
        optimizers = [minimizer.identity, recipe.ts_optimizer.identity]
        attempts: list[FallbackAttempt] = []
        runs: dict[str, object] = {}

        def finish(chosen: str | None, stop: str | None) -> None:
            state.fallback = _record(node.id, attempts, chosen, stop)
            full = FallbackRecord(
                node_id=node.id,
                attempts=list(attempts),
                chosen_template_id=chosen,
                stop_reason=stop,
            )
            self.add_ts_units(work, level, optimizers, full, runs)

        for template in templates:
            reason: str | None = None
            wall = 0.0
            try:
                run = run_ts_ensemble_detailed(
                    template.spec,
                    self.template_recipe(level, node.id, template),
                    self.store,
                    optimizer=minimizer,
                    core_indices=template.frozen_indices,
                    pathway=node.pathway or node.id,
                    reactant_key=bound.reactant_key,
                    options=self.plan.ensemble_options,
                    member_gates=member_gates_for(level),
                    expected_face=template.expected_face,
                    orientation_centers=template.orientation_centers,
                    spectator_rings=self.ts_rings.get((node.id, template.template_id), ()),
                )
            except OptimizerWorkerDiedError:
                reason = _WORKER_DIED
            else:
                runs[template.template_id] = run
                wall = run.total_pre_relax_wall_time_s
                reason = run.ensemble.failed_reason or (
                    None if run.ensemble.members else "no_member"
                )
            falls = reason is not None and falls_through(reason)
            failure = None if reason is None else _Failure("failed" if falls else "stopped", reason)
            self.emit(
                work,
                self.log.take(),
                template=(template.template_id, template.rank),
                failure=failure,
            )
            if failure is None:
                attempts.append(_attempt(template.template_id, template.rank, "chosen", None, wall))
                finish(template.template_id, None)
                chosen = next(t for t in node.templates if t.id == template.template_id)
                g = run.ensemble.G_pathway_hartree
                assert g is not None  # an ensemble with members has a pathway free energy
                state.ensembles[work.level_id] = run.ensemble
                state.opt = partial(_ts_geometry, run)
                e = refine.lowest_member_energy(run.ensemble, run.samples, self.store)
                self.succeed(state, work.level_id, chosen, g, e)
                return
            outcome = "fell_through" if falls else "stopped"
            attempts.append(
                _attempt(template.template_id, template.rank, outcome, failure.reason, wall)
            )
            if not falls:
                stop = f"stopped:{failure.reason}"
                finish(None, stop)
                self.fail(state, "stopped", stop)
                return
        finish(None, _ALL_FAILED)
        self.fail(state, "failed", _ALL_FAILED)

    def run_candidate_node(
        self, work: _Work, state: _Node, level: BoundLevel, minimizer: GeometricOptimizer
    ) -> None:
        """Run a candidate's TS node through ``run_ts_with_fallback`` (R60)."""
        node = state.node
        candidate = self.plan.candidate
        assert candidate is not None and candidate.graph is not None
        if not self.plan.ts_fallback_bool:
            first = min(node.templates, key=lambda t: t.rank)
            nodes = [
                n.model_copy(update={"templates": [first]}) if n.id == node.id else n
                for n in candidate.graph.nodes
            ]
            graph = candidate.graph.model_copy(update={"nodes": nodes})
            candidate = candidate.model_copy(update={"graph": graph})
        templates = self.bound.ts[node.id].templates
        face = templates[0].expected_face
        assert face is not None  # _check_plan
        pathway = PathwaySpec(pathway=node.pathway or node.id, node_id=node.id, expected_face=face)
        recipe = self.ts_recipe(level)
        gates = member_gates_for(level)
        record, run = run_ts_with_fallback(
            candidate,
            node.id,
            pathway,
            recipe,
            self.store,
            optimizer=minimizer,
            options=self.plan.ensemble_options,
            member_gates=gates,
            orientation_centers=templates[0].orientation_centers,
            frozen={t.template_id: t.frozen_indices for t in templates},
            forming_windows={
                t.template_id: t.forming_window_angstrom
                for t in templates
                if t.forming_window_angstrom is not None
            },
            min_overlaps={
                t.template_id: threshold
                for t in templates
                if (threshold := self.min_overlap(node.id, t.template_id)) is not None
            },
        )
        events = self.log.take()
        starts = {
            a.template_id: h(
                geometry_payload(
                    enumerated_pathway_inputs(
                        candidate, node.id, a.template_id, recipe, gates
                    ).seed.start
                )
            )
            for a in record.attempts
        }
        segments = _split_by_template(
            events, [starts[a.template_id] for a in record.attempts if a.reason != _CLASH_REASON]
        )
        for attempt in record.attempts:
            part = [] if attempt.reason == _CLASH_REASON else segments.pop(0)
            failure = None
            if attempt.outcome != "chosen":
                status: Literal["failed", "stopped"] = (
                    "failed" if attempt.outcome == "fell_through" else "stopped"
                )
                failure = _Failure(status, attempt.reason or attempt.outcome)
            self.emit(work, part, template=(attempt.template_id, attempt.rank), failure=failure)
        state.fallback = record if any(a.outcome != "chosen" for a in record.attempts) else None
        chosen_id = record.chosen_template_id
        self.add_ts_units(
            work,
            level,
            [minimizer.identity, recipe.ts_optimizer.identity],
            record,
            {} if chosen_id is None else {chosen_id: run},
        )
        if record.chosen_template_id is None or run is None:
            stop = record.stop_reason or _ALL_FAILED
            self.fail(state, "failed" if stop == _ALL_FAILED else "stopped", stop)
            return
        chosen = next(t for t in node.templates if t.id == record.chosen_template_id)
        g = run.ensemble.G_pathway_hartree
        assert g is not None  # a chosen template has members
        state.ensembles[work.level_id] = run.ensemble
        state.opt = partial(_ts_geometry, run)
        e = refine.lowest_member_energy(run.ensemble, run.samples, self.store)
        self.succeed(state, work.level_id, chosen, g, e)

    # gates ------------------------------------------------------------------------------------

    def valid_pathways(self, priority: int | None) -> dict[str, TSEnsemble]:
        """The gate level's ensembles with a summed member, of pathways in tiers <= ``priority``."""
        found: dict[str, TSEnsemble] = {}
        for label, node in sorted(self.pathways.items()):
            if priority is not None and node.priority > priority:
                continue
            state = self.nodes[node.id]
            ensemble = state.ensembles.get(self.gate_level_id)
            if ensemble is not None and ensemble.failed_reason is None and ensemble.members:
                found[label] = ensemble
        return found

    def score(self, ensembles: Mapping[str, TSEnsemble]) -> SelectivityResult | None:
        kind = self.plan.selectivity_kind
        if kind is None or len(ensembles) < 2:
            return None
        return score_selectivity(
            ensembles,
            kind=kind,
            temperature_k=self.plan.graph.thermo.temperature_k,
            orientation_checked=self.orientation_checked(ensembles),
        )

    def orientation_checked(self, ensembles: Mapping[str, TSEnsemble]) -> bool:
        """``True`` when every scored pathway's chosen gate-level template declares centres.

        The absolute orientation check then ran on every member of every scored pathway
        (``ts_ensemble``: a member whose signed volumes differ from the seed's is excluded), which
        is what lets ``ee`` score a pathway of several members (v0.10.4 slice 14, F8).
        """
        for label in ensembles:
            node = self.pathways[label]
            chosen = self.nodes[node.id].template
            if chosen is None:
                return False
            declared = [
                t.orientation_centers
                for t in self.bound.ts[node.id].templates
                if t.template_id == chosen.id
            ]
            if not declared or not declared[0]:
                return False
        return True

    def eligible(self, rule: PathwayPruningRule, priority: int, last: bool) -> bool:
        if any(d.rule_id == rule.id for d in self.decisions):
            return False
        nodes = [self.pathways.get(label) for label in rule.pathways]
        return all(last if n is None else n.priority <= priority for n in nodes)

    def gate(self, priority: int, *, last: bool) -> None:
        """Evaluate, once, every rule whose pathways all lie in tiers <= ``priority``."""
        for rule in self.plan.graph.pathway_pruning_rules:
            if not self.eligible(rule, priority, last):
                continue
            valid = self.valid_pathways(priority)
            without = sorted(
                label
                for label, node in self.pathways.items()
                if node.priority <= priority and label not in valid
            )
            decision = evaluate_pathway_pruning(
                rule, self.score(valid), self.plan.graph.nodes, without_member=without
            )
            self.decisions.append(decision)
            for node_id in decision.pruned_node_ids:
                state = self.nodes[node_id]
                if state.status in (None, "pruned"):  # a node already run keeps its result
                    reasons = [d.rule_id for d in self.decisions if node_id in d.pruned_node_ids]
                    state.status, state.reason = "pruned", f"pruned_by:{','.join(reasons)}"

    def selectivity(self) -> SelectivityResult | None:
        """The score of every pathway at the gate level, with the single rule's decision."""
        score = self.score(self.valid_pathways(None))
        if score is not None and len(self.decisions) == 1:
            score = score.model_copy(update={"pruning": self.decisions[0]})
        return score

    # Phase B ----------------------------------------------------------------------------------

    def refinable(self, max_priority: int | None = None) -> list[_Node]:
        """The computed, unpruned nodes in (tier, id) order."""
        found = [
            s
            for s in self.nodes.values()
            if s.status == "computed" and (max_priority is None or s.node.priority <= max_priority)
        ]
        return sorted(found, key=lambda s: (s.node.priority, s.node.id))

    def run_refine(self, phase: Literal["A", "B"], index: int, state: _Node) -> None:
        if (index, state.node.id) in self.refined:
            return
        self.refined.add((index, state.node.id))
        refine_level: RefineLevel = self.plan.refine_levels[index]
        if not refine.applies(refine_level.kind, state.node.kind):
            return
        level = self.bound.levels[refine_level.level_id]
        work = _Work(
            phase,
            state.node.priority,
            len(self.plan.opt_level_ids) + index,
            refine_level.level_id,
            state.node.id,
        )
        minimizer = self.groups.use(level)
        template = state.template
        assert template is not None  # a computed node used a template
        reported: list[str] = []
        previous = state.previous(index, refine_level.kind)
        if state.node.kind == "transition_state":
            ts = replace(
                self.ts_job(state, template, level),
                spectator_rings=self.ts_rings.get((state.node.id, template.id), ()),
            )
            job = refine.RefineJob(previous, ts=ts)
            outcome = refine.run_refinement(state.node.id, refine_level, self.store, job)
            optimizers = (
                [ts.recipe.ts_optimizer.identity] if refine_level.kind == "ts_refine" else []
            )
            self.add_refined_ts_unit(work, template, optimizers, outcome)
        else:
            # a single point reads the runs that made its start geometry (the last opt level's,
            # or a reoptimize's), so it runs that level's recipe and minimizer
            single = refine_level.kind == "single_point"
            source_id = previous.level_id or self.plan.opt_level_ids[-1]
            base = self.bound.levels[source_id] if single else level
            own = _minimizer(base) if single else minimizer
            try:
                species = self.species_job(
                    work, template, level, base, own, single_bool=single, reported=reported
                )
                job = refine.RefineJob(previous, species=species)
                outcome = refine.run_refinement(state.node.id, refine_level, self.store, job)
            finally:
                if single:
                    own.close()
        failure = None
        if outcome.failed_reason is not None or outcome.g_hartree is None:
            failure = _Failure("failed", outcome.failed_reason or "refinement_failed")
        self.emit(
            work,
            self.log.take(),
            template=(template.id, template.rank),
            failure=None if reported else failure,
        )
        if failure is not None:
            self.fail(state, "failed", failure.reason)
            return
        assert outcome.g_hartree is not None
        state.g[refine_level.level_id] = outcome.g_hartree
        if outcome.e_hartree is not None:
            state.e[refine_level.level_id] = outcome.e_hartree
        if outcome.ensemble is not None:
            state.ensembles[refine_level.level_id] = outcome.ensemble
        if outcome.geometry is not None:
            state.refined[index] = outcome.geometry

    def ts_job(self, state: _Node, template: TemplateGeometry, level: BoundLevel) -> refine.TSJob:
        """The TS refinement inputs of the node's chosen template at ``level``."""
        bound = next(
            t for t in self.bound.ts[state.node.id].templates if t.template_id == template.id
        )
        return refine.TSJob(
            template=bound.spec,
            recipe=self.template_recipe(level, state.node.id, bound),
            gates=member_gates_for(
                level, core_only_bool=level.engine_stage.engine == "pyscf_gpu_cpu"
            ),
            identity=self.groups.identity(level),
        )

    def species_job(
        self,
        work: _Work,
        template: TemplateGeometry,
        level: BoundLevel,
        base: BoundLevel,
        minimizer: GeometricOptimizer,
        *,
        single_bool: bool,
        reported: list[str],
    ) -> refine.SpeciesJob:
        """The species refinement inputs; each component's call emits its tasks and units.

        ``base`` is the level whose recipe ``run_species`` runs; ``reported`` gets the reason of
        a failed call, whose failure its tasks then already carry.
        """
        recipe = self.species_recipe(base, minimizer)

        def after(call: refine.SpeciesCall) -> None:
            stalls: Sequence[SpeciesStall] = getattr(call.error, "species_stalls", ())
            # a single point re-reads the optimizations of its start geometry: they were audited
            # at the level that ran them, so a second record here would repeat them
            audits: Sequence[SpeciesAudit] = ()
            result = call.result
            if single_bool:
                if result is not None:
                    result = replace(result, topology_audits=())
            else:
                audits = getattr(call.error, "topology_audits", ())
            self.add_species_unit(
                work,
                level,
                minimizer.identity,
                template.id,
                call.component_index,
                result,
                stalls,
                audits,
            )
            failure = None
            if call.failed_reason is not None:
                reported.append(call.failed_reason)
                failure = _Failure("failed", call.failed_reason)
            self.emit(
                work,
                self.log.take(),
                template=(template.id, template.rank),
                component=call.component_index,
                failure=failure,
            )

        single_point = None
        if single_bool:
            single_point = SinglePoint(
                level.engine_stage, engine_runtime=dict(level.engine_runtime)
            )
        return refine.SpeciesJob(
            items=[b for b in self.bound.species[work.node_id] if b.template_id == template.id],
            recipe=recipe,
            single_point=single_point,
            empty_reason=lambda reasons: _classify(reasons)[0],
            after=after,
        )

    def add_refined_ts_unit(
        self,
        work: _Work,
        template: TemplateGeometry,
        optimizers: Sequence[OptimizerIdentity],
        outcome: refine.RefinementOutcome,
    ) -> None:
        """Record a refined TS unit with its one-attempt fallback record (R61)."""
        self.topology_audits.extend(
            TopologyAuditRecord(
                node_id=work.node_id,
                template_id=template.id,
                component_index=None,
                level_id=work.level_id,
                stage_kind="ts_opt",
                member_index=member_audit.index,
                check="refined_ts",
                role="refined_member",
                start_matches_declared_bool=None,
                audit=member_audit.audit,
                disposition="recorded",
                **_identity_fields(member_audit.identity),
            )
            for member_audit in outcome.topology_audits
        )
        reason = outcome.failed_reason
        chosen = reason is None
        record = FallbackRecord(
            node_id=work.node_id,
            attempts=[
                _attempt(
                    template.id,
                    template.rank,
                    "chosen" if chosen else "stopped",
                    None if reason is None else _code(reason),
                )
            ],
            chosen_template_id=template.id if chosen else None,
            stop_reason=None if reason is None else f"stopped:{_code(reason)}",
        )
        if outcome.ensemble is not None:
            self.mark_sigma(work.node_id, outcome.ensemble.sigma_provisional_reason)
        self.ts_units.append(
            TSUnitRecord(
                node_id=work.node_id,
                template_id=template.id,
                level_id=work.level_id,
                engine=self.groups.identity(self.bound.levels[work.level_id]),
                optimizers=list(optimizers),
                fallback=record,
                ensemble=outcome.ensemble,
                samples=[SampleKeyRecord.model_validate(asdict(s)) for s in outcome.samples],
                min_forming_stretch_overlap=self.min_overlap(work.node_id, template.id),
                min_bond_motion_score=self.bond_motion_score(work.node_id, template.id),
            )
        )

    def phase_b(self) -> None:
        for index in range(len(self.plan.refine_levels)):
            for state in self.refinable():
                self.run_refine("B", index, state)

    # Phase C ----------------------------------------------------------------------------------

    def phase_c(self) -> dict[str, EnergeticSpanResult]:
        plan = self.plan
        energy = plan.energy_level_id or (
            plan.refine_levels[-1].level_id if plan.refine_levels else plan.opt_level_ids[-1]
        )
        g_by_node: dict[str, float] = {}
        composition: dict[str, NodeComposition] = {}
        for node_id, state in self.nodes.items():
            if energy in state.g and state.template is not None:
                g_by_node[node_id] = state.g[energy]
                composition[node_id] = NodeComposition(
                    tuple(state.template.element_counts.elements()), state.template.total_charge
                )
        thermo = plan.graph.thermo
        sinks = [n.id for n in plan.graph.nodes if n.kind == "off_cycle_sink"]
        return {
            cycle.id: analyze_cycle(
                cycle,
                g_by_node,
                composition_by_node=composition,
                energy_level_id=energy,
                temperature_k=thermo.temperature_k,
                thermo_config=thermo,
                sink_node_ids=sinks,
                sigma_provisional_nodes=[
                    node_id for node_id, state in self.nodes.items() if state.sigma_provisional
                ],
            )
            for cycle in self.bound.cycles
        }


def _split_by_template(events: Sequence[_Event], starts: Sequence[str]) -> list[list[_Event]]:
    """Cut a fallback's events into one list per attempted template.

    Each template that is not refused for a clash begins with the pre-relaxation lookup of its own
    start geometry; the next such lookup of the following start begins the next list.
    """
    segments: list[list[_Event]] = [[] for _ in starts]
    index = 0
    for event in events:
        if (
            index + 1 < len(starts)
            and segments[index]
            and event.what == "get"
            and event.kind == _PRE_RELAX_KIND
            and event.geometry_hash == starts[index + 1]
        ):
            index += 1
        if segments:
            segments[index].append(event)
    return segments


def run_plan(
    plan: RunPlan,
    store_path: str | Path,
    *,
    _engine_factory: EngineFactory | None = None,
) -> SchedulerRun:
    """Run a plan serially and return its record.

    The function owns the store's lifetime: it takes the sidecar run lock of ``store_path``
    *before* it opens the ``ArtifactStore`` there, and releases it after the store closes. The
    store is the checkpoint: a rerun reads every completed row.

    Args:
        plan: The plan.
        store_path: The store file (it need not exist; its directory must).
        _engine_factory: **Test only** (R44): maps a stage to the ``Engine`` subclass whose
            ``keying`` keys it and whose ``from_stage`` builds it on a cache miss.

    Returns:
        The record, with the tasks in scheduler order.

    Raises:
        PlanBindingError: The plan does not bind.
        ValueError: A level with ``optimizer_options`` and no optimizer, a gate level that is
            never run, a refine level that is also an opt level or refines a node kind twice, a
            gate refine level preceded in ``refine_levels`` by a refinement of the same node kind,
            a pathway with two TS nodes of one priority, or a candidate TS node with
            no expected face or with templates that disagree on orientation centers; all before the
            lock and any engine call. Also as the analyzer's and scorer's own refusals.
        eta_rxncat.engines.errors.CrestUnavailableError: A ``sampler: crest`` plan with TS nodes
            and no usable CREST binary or on-disk temporary root; before the lock too.
        StoreInUseError: Another run holds the store.
        UnsupportedStoreFilesystemError: The store is on a network filesystem.
        eta_rxncat.engines.EngineError: A live engine error propagates unchanged.
    """
    bound = bind_plan(plan)
    _check_plan(bound)
    _check_crest_binding(bound)
    start = time.perf_counter()
    load_start = os.getloadavg()[0]
    path = Path(store_path)
    log = _Log()
    with (
        acquire(path),
        _RecordingStore(path, log) as store,
        _LevelGroups(_engine_factory, log) as groups,
    ):
        scheduler = _Scheduler(bound, store, log, groups)
        scheduler.phase_a()
        phase_a_wall = time.perf_counter() - start
        selectivity = scheduler.selectivity()
        scheduler.phase_b()
        cycles = scheduler.phase_c()
    timings = {
        "wall_time_s": time.perf_counter() - start,
        "phase_a_wall_time_s": phase_a_wall,
        "load_average_1m_start": load_start,
        "load_average_1m_end": os.getloadavg()[0],
    }
    assert all(math.isfinite(v) for v in timings.values())
    return SchedulerRun(
        schema_version=1,
        plan_sha256=hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest(),
        eta_version=eta_rxncat.__version__,
        nodes={node_id: s.result() for node_id, s in sorted(scheduler.nodes.items())},
        tasks=[task for _, task in sorted(scheduler.tasks, key=lambda p: p[0])],
        selectivity=selectivity,
        pruning=scheduler.decisions,
        cycles=cycles,
        inert_pruning_rule_ids=[r.id for r in plan.graph.pruning_rules],
        timings=timings,
        ts_units=sorted(scheduler.ts_units, key=ts_unit_order),
        species_units=sorted(scheduler.species_units, key=species_unit_order),
        species_conformers=sorted(scheduler.species_conformers, key=species_conformer_order),
        stalls=sorted(scheduler.stalls, key=stall_order),
        topology_audits=sorted(scheduler.topology_audits, key=topology_audit_order),
    )


__all__ = [
    "SPECIES_REASONS",
    "canonical_json",
    "member_gates_for",
    "result_projection",
    "run_plan",
]
