"""The scheduler's refinement kinds: single point, re-optimisation and TS refinement (v0.8.0).

:func:`~eta_rxncat.orchestrator.scheduler.run_plan` calls :func:`run_refinement` once per
(refinement level, node), inside that level's engine scope and recording store, for the kinds
that apply to the node (:func:`applies`). The lower level's energy is never used in place of a
refined one: a failure is a ``failed_reason``.

Every kind starts from the node's latest earlier refinement that changed its geometry (a
``reoptimize`` or a ``ts_refine``), else the last opt level (R64).

- ``single_point``: E at the level on that geometry, plus the free energy correction of the level
  that made it (``G = E_ref + G_corr``). It changes no geometry and leaves none for a later
  refinement. Species go through ``run_species`` with ``energy_source="single_point"``, at that
  level's recipe and with its spec, so every earlier row is a cache hit; a TS ensemble is
  re-summed with the Boltzmann rule and its members are not re-deduplicated.
- ``reoptimize`` (species only): ``run_species`` at the level seeded with the previous level's
  kept geometries and nothing else, so the results are deduplicated again after the geometry
  change.
- ``ts_refine`` (TS only): P-RFO at the level from the previous level's TS (the lowest member
  when ``only_lowest_bool``, else every member), seeded with the level's exact Hessian, then a
  frequency, the gates and thermochemistry. Members that now share a shape are merged
  (ADR-0044). Each ``ts_opt`` row also carries ``hessian_methods``, one entry per exact Hessian.

A species ignores ``only_lowest_bool``: its ensemble energy needs every kept conformer.
"""

import dataclasses
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Final, cast

import numpy as np

from eta_rxncat.conformers import EmbeddingFailedError, EnsembleEmptyError
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.conformers.ts_sampler import (
    FaceDescriptorError,
    _digest,
    forming_bond_configuration,
    reference_graph,
)
from eta_rxncat.core import (
    ConformerEnsemble,
    EngineIdentity,
    MolecularState,
    PotentialResult,
    RefineLevel,
    StageConfig,
    TSEnsemble,
    TSEnsembleExclusion,
    TSEnsembleMember,
    TSEnsembleMerge,
    TSSearchResult,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.core.selectivity_models import DedupPairingRecord
from eta_rxncat.engines import HARTREE_KCAL_MOL, Engine, RawResult, ScfConvergenceError
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import OptimizerWorkerDiedError, TransitionStateOptimizer
from eta_rxncat.orchestrator.run_plan import BoundSpecies
from eta_rxncat.orchestrator.species import (
    Recipe,
    SinglePoint,
    SpeciesResult,
    SpeciesSpec,
    build_engine,
    run_species,
)
from eta_rxncat.orchestrator.topology_audit import (
    IdentityVerdict,
    audit_structure,
    forming_distance_bounds,
    relabel_permutation,
    relabelled,
    same_chemistry,
)
from eta_rxncat.orchestrator.ts import (
    TSRecipe,
    TSRunResult,
    TSSpec,
    _sorted_pairs,
    overlap_record,
    run_transition_state,
)
from eta_rxncat.orchestrator.ts_ensemble import (
    MemberGates,
    SampleKeys,
    TSSampleAudit,
    identity_verdict,
)
from eta_rxncat.store import (
    KEY_SCHEMA,
    ArtifactStatus,
    ArtifactStore,
    StageKey,
    build_stage_key,
    geometry_payload,
)
from eta_rxncat.thermo.boltzmann import boltzmann
from eta_rxncat.thermo.near_tie import pick, visit_order

TS_REFINE_MAX_WALL_TIME_S: Final = 5000.0
"""P-RFO's wall-time limit in ``ts_refine`` unless the level names another (R35).

The optimizer's 1800 s default is below a refinement command's 5400 s. It is a resolved TS
option, so it is keyed and recorded in the ``ts_opt`` row.
"""

HESSIAN_METHODS_FIELD: Final = "hessian_methods"
"""The ``ts_opt`` payload field a refinement adds: each exact Hessian's method, in call order."""

_SEEDS_ONLY_RMSD_ANGSTROM: Final = 1.0e6
"""A pre-dedup radius that swallows every embedding, so only the seeds survive."""


def applies(kind: str, node_kind: str) -> bool:
    """Whether refinement ``kind`` does anything to a node of ``node_kind``."""
    if kind == "reoptimize":
        return node_kind != "transition_state"
    if kind == "ts_refine":
        return node_kind == "transition_state"
    return True


@dataclass(frozen=True)
class LevelGeometry:
    """A node's geometry after a level that changed it, for a later refinement to start from.

    Attributes:
        ensemble: A TS node's ensemble at the level, else ``None``.
        samples: The rows that hold the geometry of each ensemble member.
        species: A species node's kept geometries per component index, else empty.
        bonds: A TS node's seed graph, which every face is judged on (ADR-0042), as a
            ``ts_refine`` passes it on. ``None`` while the members' geometries are still the opt
            level's, whose graph is the seed's.
        level_id: The ``reoptimize`` level that made ``species``, else ``None`` (the last opt
            level's, or a TS node).
        specs: The spec ``run_species`` ran per component index at ``level_id``, so a
            ``single_point`` replays it and reads its rows; empty when ``level_id`` is ``None``.
    """

    ensemble: TSEnsemble | None = None
    samples: tuple[SampleKeys, ...] = ()
    species: Mapping[int, tuple[MolecularState, ...]] = field(default_factory=dict)
    bonds: tuple[tuple[int, int], ...] | None = None
    level_id: str | None = None
    specs: Mapping[int, SpeciesSpec] = field(default_factory=dict)


@dataclass(frozen=True)
class SpeciesCall:
    """One component's runner call, reported to the scheduler.

    Attributes:
        component_index: The component.
        result: The runner's result, or ``None`` if it failed.
        error: The ``EnsembleEmptyError`` it raised, if any.
        failed_reason: Why it failed, or ``None``.
    """

    component_index: int
    result: SpeciesResult | None
    error: EnsembleEmptyError | None = None
    failed_reason: str | None = None


@dataclass(frozen=True)
class SpeciesJob:
    """The species inputs of one node's refinement.

    Attributes:
        items: The chosen template's bound components.
        recipe: The recipe ``run_species`` runs: the refinement level's for ``reoptimize``; for
            ``single_point``, that of the level that made the start geometry.
        single_point: The refinement level's single point (``single_point`` only).
        empty_reason: Maps an empty ensemble's drop reasons to one reason.
        after: Called after each component's runner call.
    """

    items: Sequence[BoundSpecies]
    recipe: Recipe
    single_point: SinglePoint | None
    empty_reason: Callable[[Sequence[tuple[int, str]]], str]
    after: Callable[[SpeciesCall], None]


@dataclass(frozen=True)
class TSJob:
    """The TS inputs of one node's refinement.

    Attributes:
        template: The chosen template's TS request (its id and forming bonds).
        recipe: The refinement level's TS recipe.
        gates: The level's member gates (``ts_refine``).
        identity: The refinement level's engine identity.
        spectator_rings: Atom sets of rings the topology record checks (v0.9.0, R6).
    """

    template: TSSpec
    recipe: TSRecipe
    gates: MemberGates
    identity: EngineIdentity
    spectator_rings: Sequence[Sequence[int]] = ()


@dataclass(frozen=True)
class RefineJob:
    """Everything one refinement needs: the node's earlier result and its runner inputs.

    Attributes:
        previous: The node's geometry from the latest earlier level that changed it, else from
            the last opt level.
        species: Set for a species node.
        ts: Set for a TS node.
    """

    previous: LevelGeometry
    species: SpeciesJob | None = None
    ts: TSJob | None = None


@dataclass(frozen=True)
class RefinementOutcome:
    """What refining one node at one level gave.

    Attributes:
        g_hartree: The node's free energy at the level, or ``None`` if it failed.
        ensemble: A TS node's refined ensemble (used by a gate at this level), else ``None``.
        failed_reason: Why the node failed at the level, or ``None``.
        geometry: What a later refinement starts from, if the level succeeded and changed the
            geometry; ``None`` after a ``single_point``.
        samples: The TS rows of the level's members, failed ones included.
        e_hartree: The node's electronic energy at the level (the picked member's, ADR-0093 and
            ADR-0113: the lowest G, ties inside ``G_TIE_WINDOW_HARTREE`` to the lowest index),
            or ``None`` if it failed.
        topology_audits: The audit of each refined member's final geometry against the earlier
            level's graph, the forming bonds allowed (v0.9.0, R4). Record only.
    """

    g_hartree: float | None
    ensemble: TSEnsemble | None = None
    failed_reason: str | None = None
    geometry: LevelGeometry | None = None
    samples: tuple[SampleKeys, ...] = ()
    topology_audits: tuple[TSSampleAudit, ...] = ()
    e_hartree: float | None = None


def run_refinement(
    node_id: str,
    refine_level: RefineLevel,
    store: ArtifactStore,
    job: RefineJob,
) -> RefinementOutcome:
    """Refine one computed node at one refinement level.

    Args:
        node_id: The node.
        refine_level: The level and kind.
        store: The artifact store (the scheduler's recording store).
        job: The node's earlier geometry and the runner inputs.

    Returns:
        The refined free energy, or the reason the refinement failed.

    Raises:
        ValueError: The kind does not apply to the node.
        eta_rxncat.engines.EngineError: A live engine error propagates unchanged.
    """
    kind = refine_level.kind
    if job.species is not None and applies(kind, "intermediate"):
        return _refine_species(refine_level, job.previous, job.species, store)
    if job.ts is not None and applies(kind, "transition_state"):
        refine = _single_point_ts if kind == "single_point" else refine_ts_ensemble
        return refine(job.previous, job.ts, store, only_lowest_bool=refine_level.only_lowest_bool)
    raise ValueError(f"refinement '{kind}' does not apply to node '{node_id}'")


# --- Electronic energies (ADR-0093) -------------------------------------------------------------


def lowest_conformer_energy(ensemble: ConformerEnsemble) -> float:
    """E (Eh) of the conformer with the lowest G (ties to the lowest index), not an average."""
    return ensemble.records[ensemble.lowest_index].thermo.electronic_energy_hartree


def lowest_member_energy(
    ensemble: TSEnsemble, samples: Sequence[SampleKeys], store: ArtifactStore
) -> float:
    """E (Eh) of the TS member with the lowest G, read from that member's ``frequency`` row.

    A member holds no E; the row's energy is the one its thermochemistry was built on.
    """
    index = _lowest(ensemble.members).index
    key = next(s.frequency_key for s in samples if s.index == index)
    assert key is not None  # a summed member has a Hessian
    return float(_row(store, "frequency", key)["energy_hartree"])


# --- Species ------------------------------------------------------------------------------------


def _refine_species(
    refine_level: RefineLevel, previous: LevelGeometry, job: SpeciesJob, store: ArtifactStore
) -> RefinementOutcome:
    """Run each component at the level and sum the ensemble free energies."""
    reoptimize_bool = refine_level.kind == "reoptimize"
    total = 0.0
    total_e = 0.0
    kept: dict[int, tuple[MolecularState, ...]] = {}
    specs: dict[int, SpeciesSpec] = {}
    for item in job.items:
        index = item.component_index
        spec = item.spec
        single_points: list[SinglePoint] = []
        if reoptimize_bool:
            options = spec.conformer_options.model_copy(
                update={
                    "n_embed": 1,
                    "torsion_free_pass": False,
                    "pre_dedup_rmsd_angstrom": _SEEDS_ONLY_RMSD_ANGSTROM,
                }
            )
            spec = dataclasses.replace(
                spec, conformer_options=options, seed_geometries=previous.species[index]
            )
        else:
            assert job.single_point is not None
            single_points = [job.single_point]
            # after a reoptimize, run its spec again: all hits, then the single points
            spec = previous.specs.get(index, spec)
        result: SpeciesResult | None = None
        error: EnsembleEmptyError | None = None
        reason: str | None = None
        try:
            result = run_species(
                spec,
                job.recipe,
                store,
                single_points=single_points,
                energy_source="single_point" if single_points else "optimization",
            )
        except EnsembleEmptyError as exc:
            error, reason = exc, job.empty_reason(exc.reasons)
        except ScfConvergenceError:
            reason = "scf_convergence"
        except OptimizerWorkerDiedError:
            reason = "optimizer_worker_died"
        except EmbeddingFailedError:
            reason = "no_embedding"
        job.after(SpeciesCall(index, result, error, reason))
        if result is None:
            return RefinementOutcome(g_hartree=None, failed_reason=reason)
        total += item.count * result.ensemble.ensemble_gibbs_hartree
        total_e += item.count * lowest_conformer_energy(result.ensemble)
        kept[index] = tuple(r.state for r in result.ensemble.records)
        specs[index] = spec
    geometry = None
    if reoptimize_bool:
        geometry = LevelGeometry(species=kept, level_id=refine_level.level_id, specs=specs)
    return RefinementOutcome(g_hartree=total, geometry=geometry, e_hartree=total_e)


# --- Transition states --------------------------------------------------------------------------


def _row(store: ArtifactStore, kind: str, key: str) -> dict[str, Any]:
    """Read an earlier level's row by its key.

    The lookup bypasses the scheduler's recording subclass, so the row is not counted among this
    level's tasks. The store finds a row by ``StageKey.key`` alone.
    """
    payload = ArtifactStore.get(
        store,
        StageKey(
            key_schema=KEY_SCHEMA,
            geometry_hash="",
            stage_hash="",
            key=key,
            stage_kind=kind,
            engine="",
            engine_version="",
        ),
    )
    if payload is None:
        raise ValueError(f"the store has no {kind} row {key}")
    return payload


def _member_rows(
    previous: LevelGeometry, member: TSEnsembleMember, store: ArtifactStore
) -> tuple[SampleKeys, MolecularState]:
    """The sample keys and converged geometry of one member of the earlier level."""
    sample = next(s for s in previous.samples if s.index == member.index)
    assert sample.ts_opt_key is not None  # a summed member was searched
    row = _row(store, "ts_opt", sample.ts_opt_key)
    row.pop(HESSIAN_METHODS_FIELD, None)
    return sample, TSSearchResult.model_validate(row).final_state


def _lowest(members: Sequence[TSEnsembleMember]) -> TSEnsembleMember:
    return pick(members, g=lambda m: m.G_hartree, index=lambda m: m.index)


def _summed(
    source: TSEnsemble,
    job: TSJob,
    members: Sequence[TSEnsembleMember],
    *,
    merges: Sequence[TSEnsembleMerge] = (),
    flagged: Sequence[TSEnsembleMerge] = (),
    dedup_pairing: DedupPairingRecord | None = None,
) -> TSEnsemble:
    """The v0.6.0 sum (ADR-0044): the energy window, then log-sum-exp with degeneracy.

    ``dedup_pairing`` is what the pairing did in this level's merge (ADR-0098); it also sets
    ``dedup_atoms`` to ``pairing``.
    """
    options = source.options
    lowest = min(m.G_hartree for m in members)
    inside: list[TSEnsembleMember] = []
    excluded: list[TSEnsembleExclusion] = []
    for member in sorted(members, key=lambda m: m.index):
        if (member.G_hartree - lowest) * HARTREE_KCAL_MOL > options.energy_window_kcal_mol:
            excluded.append(
                TSEnsembleExclusion(
                    index=member.index,
                    source=member.source,
                    reason="outside_window",
                    pre_relax_wall_time_s=None,
                )
            )
        else:
            inside.append(member)
    weights, g = boltzmann(
        [m.G_hartree for m in inside], [m.degeneracy for m in inside], source.temperature_k
    )
    return TSEnsemble(
        pathway=source.pathway,
        temperature_k=source.temperature_k,
        reactant_key=source.reactant_key,
        recipe_identity=job.identity,
        members=[m.model_copy(update={"weight": w}) for m, w in zip(inside, weights, strict=True)],
        excluded=excluded,
        merges=list(merges),
        flagged_merges=list(flagged),
        options=options,
        G_pathway_hartree=g,
        sigma_provisional_reason=next(
            (m.sigma_provisional_reason for m in inside if m.sigma_provisional_reason), None
        ),
        dedup_pairing=dedup_pairing,
        **{
            **_sampler_record(source),
            **({} if dedup_pairing is None else {"dedup_atoms": "pairing"}),
        },
    )


def _sampler_record(source: TSEnsemble) -> dict[str, Any]:
    """How the samples were made: a refinement re-searches them, so it keeps the record."""
    return {
        name: getattr(source, name)
        for name in (
            "sampler_used",
            "sampler_fallback_reason",
            "torsion_supplement",
            "torsion_supplement_sha256",
            "generated_before_truncation",
            "truncated_by_ff_energy",
            "rmsd_heavy_atom_only",
            "seed_identity_rule",
            "seed_h_relabel",
            "dedup_atoms",
            "sampler_dedup",
        )
    }


def _failed_ensemble(source: TSEnsemble, job: TSJob, reason: str) -> TSEnsemble:
    return TSEnsemble(
        pathway=source.pathway,
        temperature_k=source.temperature_k,
        reactant_key=source.reactant_key,
        recipe_identity=job.identity,
        options=source.options,
        failed_reason=reason,
        **_sampler_record(source),
    )


def _chosen(source: TSEnsemble, only_lowest_bool: bool) -> list[TSEnsembleMember]:
    """The members to refine, in index order."""
    if only_lowest_bool:
        return [_lowest(source.members)]
    return sorted(source.members, key=lambda m: m.index)


def _single_point_ts(
    previous: LevelGeometry, job: TSJob, store: ArtifactStore, *, only_lowest_bool: bool
) -> RefinementOutcome:
    """E at the level on each chosen member of ``previous``, plus that member's correction there."""
    source = previous.ensemble
    assert source is not None
    engine = build_engine(job.recipe.engine_stage, job.recipe.engine_runtime)
    stage = StageConfig.model_validate({**engine.stage.model_dump(), "kind": "single_point"})
    members: list[TSEnsembleMember] = []
    samples: list[SampleKeys] = []
    energies: dict[int, float] = {}
    for member in _chosen(source, only_lowest_bool):
        sample, state = _member_rows(previous, member, store)
        samples.append(sample)
        assert sample.frequency_key is not None  # a summed member has a Hessian
        e_freq = float(_row(store, "frequency", sample.frequency_key)["energy_hartree"])
        key = build_stage_key(state, stage, engine.identity)
        payload = store.get(key)
        if payload is None:
            try:
                result = engine.evaluate(state, forces=False, hessian=False)
            except ScfConvergenceError:
                return RefinementOutcome(
                    g_hartree=None,
                    ensemble=_failed_ensemble(source, job, "scf_convergence"),
                    failed_reason="scf_convergence",
                    samples=tuple(samples),
                )
            payload = {
                "energy_hartree": result.energy_hartree,
                "geometry": geometry_payload(state),
            }
            store.put(key, ArtifactStatus.COMPLETED, payload)
        correction = member.G_hartree - e_freq
        energies[member.index] = float(payload["energy_hartree"])
        members.append(
            member.model_copy(
                update={
                    "G_hartree": float(payload["energy_hartree"]) + correction,
                    "pre_relax_wall_time_s": None,
                }
            )
        )
    ensemble = _summed(source, job, members)
    return RefinementOutcome(
        g_hartree=ensemble.G_pathway_hartree,
        ensemble=ensemble,
        samples=tuple(samples),
        e_hartree=energies[_lowest(ensemble.members).index],
    )


class _MethodEngine(Engine):
    """Delegate to ``engine`` and note the method of every exact Hessian."""

    def __init__(self, engine: Engine, methods: list[str]) -> None:
        self._engine = engine
        self._methods = methods

    @property
    def stage(self) -> StageConfig:
        return self._engine.stage

    @property
    def identity(self) -> EngineIdentity:
        return self._engine.identity

    def evaluate(
        self, state: MolecularState, *, forces: bool = True, hessian: bool = False
    ) -> PotentialResult:
        result = self._engine.evaluate(state, forces=forces, hessian=hessian)
        if hessian:
            self._methods.append(str(result.hessian_method))
        return result

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raise NotImplementedError("_MethodEngine delegates evaluate; _evaluate is never used")

    def __getattr__(self, name: str) -> Any:
        return getattr(self._engine, name)


class _MethodOptimizer(TransitionStateOptimizer):
    """The recipe's TS search, with the exact Hessians' methods collected."""

    def __init__(self, optimizer: TransitionStateOptimizer, methods: list[str]) -> None:
        self._optimizer = optimizer
        self._methods = methods

    @property
    def identity(self) -> Any:
        return self._optimizer.identity

    @property
    def stage_key_options(self) -> Mapping[str, ScalarValue]:
        # the wrapped search's own key entries (G-E, v0.10.5); empty for the base P-RFO
        return self._optimizer.stage_key_options

    def resolved_options(self, options: Mapping[str, ScalarValue] | None) -> dict[str, ScalarValue]:
        return self._optimizer.resolved_options(options)

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        self._methods.clear()
        return self._optimizer.find_saddle(
            state,
            _MethodEngine(engine, self._methods),
            forming_bonds=forming_bonds,
            options=options,
        )


class _MethodStore:
    """The store a refined TS search sees: it adds and hides ``hessian_methods``."""

    def __init__(self, store: ArtifactStore, methods: list[str]) -> None:
        self._store = store
        self._methods = methods

    def get(self, key: StageKey) -> dict[str, Any] | None:
        payload = self._store.get(key)
        if payload is not None:
            payload.pop(HESSIAN_METHODS_FIELD, None)
        return payload

    def put(self, key: StageKey, status: ArtifactStatus, payload: Mapping[str, object]) -> None:
        if key.stage_kind == "ts_opt":
            payload = {**payload, HESSIAN_METHODS_FIELD: list(self._methods)}
        self._store.put(key, status, payload)


def refine_ts_ensemble(
    previous: LevelGeometry,
    job: TSJob,
    store: ArtifactStore,
    *,
    only_lowest_bool: bool,
) -> RefinementOutcome:
    """Search each chosen TS again at the level, from the earlier level's geometry.

    Each member runs ``run_transition_state`` (P-RFO from an exact Hessian, a frequency, the
    validator, thermochemistry), with ``max_wall_time_s`` set (``TS_REFINE_MAX_WALL_TIME_S``
    unless the level names it). The first member that fails, in index order, fails the node: a
    search or SCF failure, a failed gate, or an undetermined or changed face (ADR-0042). Members
    that converge to one shape and face merge into the lower G (ADR-0044) before the sum.

    Args:
        previous: The earlier level's TS ensemble and its rows.
        job: The level's recipe, gates, identity and the template's request.
        store: The artifact store.
        only_lowest_bool: Refine only the picked member: the lowest G, with a tie inside
            ``G_TIE_WINDOW_HARTREE`` going to the lower index (ADR-0113).

    Returns:
        The refined ensemble, or the first member's failure.
    """
    source = previous.ensemble
    assert source is not None
    methods: list[str] = []
    recipe = dataclasses.replace(
        job.recipe,
        ts_optimizer=_MethodOptimizer(job.recipe.ts_optimizer, methods),
        ts_options={"max_wall_time_s": TS_REFINE_MAX_WALL_TIME_S, **job.recipe.ts_options},
    )
    wrapped = cast(ArtifactStore, _MethodStore(store, methods))
    samples: list[SampleKeys] = []
    results: list[tuple[TSEnsembleMember, TSRunResult, str]] = []
    audits: list[TSSampleAudit] = []
    bonds = previous.bonds
    for member in _chosen(source, only_lowest_bool):
        sample, start = _member_rows(previous, member, store)
        if bonds is None:  # an opt-level member: its connectivity gate gave it the seed's graph
            labels = relabel_permutation(len(start.symbols), member.h_relabel)
            bonds = tuple(perceive_bonds(relabelled(start, labels)))
        methods.clear()
        spec = TSSpec(
            ts_id=f"{job.template.ts_id}:refine:{member.index}",
            start=start,
            forming_bonds=job.template.forming_bonds,
            breaking_bonds=job.template.breaking_bonds,
            allowed_h_moves=job.template.allowed_h_moves,
        )
        run = run_transition_state(spec, recipe, wrapped)
        samples.append(
            SampleKeys(
                member.index,
                sample.source,
                None,
                run.keys.get("ts_opt"),
                run.keys.get("frequency"),
                sample.ff_energy_kcal_mol,
            )
        )
        verdict: IdentityVerdict | None = None
        if run.record is not None:  # R4: a record of the refined TS, and the identity verdict
            forming = [a for pair in spec.forming_bonds for a in pair]
            verdict = identity_verdict(
                job.template.start,
                run.record.state,
                _sorted_pairs(spec.forming_bonds),
                {*forming, *start.active_atom_indices},
                forming_max=forming_distance_bounds(
                    start.symbols, _sorted_pairs(spec.forming_bonds), recipe.validation_options
                ),
                breaking=_sorted_pairs(spec.breaking_bonds),
                allowed_h_moves=spec.allowed_h_moves,
            )
            audits.append(
                TSSampleAudit(
                    member.index,
                    sample.source,
                    audit_structure(
                        bonds,
                        run.record.state,
                        active_atom_indices=start.active_atom_indices,
                        allowed_changes=spec.forming_bonds,
                        spectator_rings=job.spectator_rings,
                        start=start,
                    ),
                    verdict,
                )
            )
        reason = run.failed_reason
        if reason is None:
            reason = next(
                (f"gate_failed:{name}" for name, ok in job.gates(run).items() if not ok), None
            )
        if reason is None and verdict is not None and not verdict.passed:
            # v0.10.4: the refine level stays report-only (ADR-0047), but a row whose structure is
            # not the SI's chemistry is withheld
            reason = f"identity_changed:{verdict.reason}"
        face: tuple[int, ...] = ()
        moved: list[tuple[int, int]] = []
        if reason is None:
            assert run.record is not None
            final = run.record.state
            # relabelled hydrogens (slice 08) are put back before the face and the merge; the
            # search above started from the stored geometry as it is
            forming = [a for pair in spec.forming_bonds for a in pair]
            found = same_chemistry(
                final.symbols,
                perceive_bonds(final),
                bonds,
                ignored_pairs=spec.forming_bonds,
                protected_atoms={*forming, *start.active_atom_indices},
            )
            if found.rule == "h_relabel":
                final, moved = relabelled(final, found.perm), found.moved
            try:
                face = forming_bond_configuration(
                    final, spec.forming_bonds, bonds, spec.breaking_bonds
                )
            except FaceDescriptorError:
                reason = "face_undetermined"
            else:
                if face != tuple(member.face):
                    reason = "face_mismatch"
        if reason is not None:
            return RefinementOutcome(
                g_hartree=None,
                ensemble=_failed_ensemble(source, job, reason),
                failed_reason=reason,
                samples=tuple(samples),
                topology_audits=tuple(audits),
            )
        assert run.record is not None
        refined = TSEnsembleMember(
            index=member.index,
            source=member.source,
            start_sha256=_digest(start),
            G_hartree=run.record.thermo.gibbs_free_energy_hartree,
            degeneracy=run.record.degeneracy,
            rmsd_to_seed_angstrom=member.rmsd_to_seed_angstrom,
            face=list(face),
            validation_passed_bool=run.record.validation.passed_bool,
            weight=1.0,
            pre_relax_wall_time_s=None,
            identity_rule="h_relabel" if moved else "exact",
            h_relabel=moved,
            sigma_provisional_reason=run.record.thermo.sigma_provisional_reason,
            **overlap_record(run.record.validation),
        )
        results.append((refined, run, sample.source))
    assert bonds is not None  # an ensemble that was not failed has a member to refine
    members, merges, flagged, pairing = _merge_shapes(
        source, results, bonds, job.template.forming_bonds
    )
    ensemble = _summed(
        source,
        job,
        members,
        merges=merges,
        flagged=flagged,
        dedup_pairing=None if pairing is None else pairing.record(),
    )
    return RefinementOutcome(
        g_hartree=ensemble.G_pathway_hartree,
        ensemble=ensemble,
        geometry=LevelGeometry(ensemble=ensemble, samples=tuple(samples), bonds=bonds),
        samples=tuple(samples),
        topology_audits=tuple(audits),
        e_hartree=next(
            run.record.thermo.electronic_energy_hartree
            for member, run, _ in results
            if run.record is not None and member.index == _lowest(ensemble.members).index
        ),
    )


def _merge_shapes(
    source: TSEnsemble,
    results: Sequence[tuple[TSEnsembleMember, TSRunResult, str]],
    bonds: Sequence[tuple[int, int]],
    forming_bonds: Sequence[tuple[int, int]] = (),
) -> tuple[
    list[TSEnsembleMember],
    list[TSEnsembleMerge],
    list[TSEnsembleMerge],
    EnsemblePairing | None,
]:
    """ADR-0044: never sum two members that share a shape; keep the lower G and record it.

    ADR-0098: two members are one shape under the graph-consistent pairing (``<`` the RMSD
    threshold, a displacement below D, equal face) on the reference graph, the seed's perceived
    bonds united with the forming pairs, after each member's relabelled hydrogens are put back
    (``h_relabel``). The pairing is built once; below two members nothing is built (count first)
    and the fourth value is ``None``.
    """
    if len(results) < 2:
        return [m for m, _, _ in results], [], [], None
    options = source.options
    assert results[0][1].record is not None
    first = results[0][1].record.state
    placed: dict[int, np.ndarray] = {}
    for member, run, _ in results:
        assert run.record is not None
        labels = relabel_permutation(len(first.symbols), member.h_relabel)
        placed[member.index] = np.asarray(
            relabelled(run.record.state, labels).coordinates, dtype=np.float64
        )
    pairing = EnsemblePairing.build(
        first.symbols, reference_graph(bonds, forming_bonds), list(placed.values())
    )
    assert pairing is not None
    kept: list[tuple[TSEnsembleMember, np.ndarray]] = []
    merges: list[TSEnsembleMerge] = []
    flagged: list[TSEnsembleMerge] = []
    for member, _, _ in visit_order(
        results, g=lambda r: r[0].G_hartree, index=lambda r: r[0].index
    ):
        xyz = placed[member.index]
        for other, other_xyz in kept:
            found = pairing.compare(other_xyz, xyz, options.rmsd_dedup_angstrom, "lt")
            if found.same and other.face == member.face:
                merge = TSEnsembleMerge(
                    kept_index=other.index,
                    merged_index=member.index,
                    dG_kcal_mol=(member.G_hartree - other.G_hartree) * HARTREE_KCAL_MOL,
                    rmsd_angstrom=found.pair.rmsd,
                    identity_rule=member.identity_rule,
                    h_relabel=member.h_relabel,
                    **found.merge_fields(),
                )
                merges.append(merge)
                if math.fabs(merge.dG_kcal_mol) > options.flag_dG_kcal_mol:
                    flagged.append(merge)
                break
        else:
            kept.append((member, xyz))
    return [m for m, _ in kept], merges, flagged, pairing


__all__ = [
    "HESSIAN_METHODS_FIELD",
    "TS_REFINE_MAX_WALL_TIME_S",
    "LevelGeometry",
    "RefineJob",
    "RefinementOutcome",
    "SpeciesCall",
    "SpeciesJob",
    "TSJob",
    "applies",
    "lowest_conformer_energy",
    "lowest_member_energy",
    "refine_ts_ensemble",
    "run_refinement",
]
