"""The TS ensemble runner: sample, pre-relax, re-search, vet, merge, weight (v0.6.0, slice 06).

Mission §5 "Ensemble runner", R1-R3, R5, R8, R11, R17, R19, R24. From a verified seed TS the runner
samples core-frozen conformers (slice 05), pre-relaxes each with the core frozen (cached under the
existing ``constrained_preopt`` stage kind, no new kind), re-searches and validates each with
``run_transition_state``, keeps only members of the seed's reaction and face, merges re-converged
copies, applies the energy window and Boltzmann-weights the rest, so a pathway's free energy counts
each distinct accessible TS once. Every sample that is not summed is recorded with its reason.

The pre-relaxation optimizer is injected: this module never imports geomeTRIC (G8).
"""

import hashlib
import math
import os
import time
import warnings
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np
from numpy.typing import NDArray

from eta_rxncat.conformers.crest_sampler import (
    CREST_IMPL,
    CrestRunError,
    CrestRuntime,
    check_crest,
    run_crest,
    write_cinp,
)
from eta_rxncat.conformers.errors import (
    EmbeddingFailedError,
    OpenconfFailedError,
)
from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.conformers.pairing import EnsemblePairing
from eta_rxncat.conformers.ts_sampler import (
    CrestStartCheck,
    CrestStartRefusal,
    FaceDescriptorError,
    NoAnchorError,
    _digest,
    forming_bond_configuration,
    reference_graph,
    search_ts_samples,
    ts_crest_settings,
)
from eta_rxncat.core import (
    EngineIdentity,
    InitialModePick,
    MolecularState,
    SeedCheckDetail,
    StageConfig,
    TopologyAudit,
    TSEnsemble,
    TSEnsembleExclusion,
    TSEnsembleMember,
    TSEnsembleMerge,
    TSEnsembleOptions,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.core.selectivity_models import (
    CrestMethod,
    CrestRuntimeRecord,
    TSCoverage,
    TSWindowRecord,
)
from eta_rxncat.engines import (
    HARTREE_KCAL_MOL,
    EngineRuntimeError,
    ScfConvergenceError,
)
from eta_rxncat.mapping import covalent_radius_angstrom, perceive_bonds
from eta_rxncat.mapping.errors import CoreDisplacementError
from eta_rxncat.mapping.graft import CONTACT_FACTOR
from eta_rxncat.mapping.relax import relax_constrained_core
from eta_rxncat.optimize import (
    OptimizationFailedError,
    Optimizer,
    OptimizerStallError,
    capture_frames,
)
from eta_rxncat.optimize.errors import StallBudgetKind
from eta_rxncat.optimize.prfo_bond_motion import BondMotionPRFOOptimizer
from eta_rxncat.optimize.prfo_noise_aware import NoiseAwarePRFOOptimizer
from eta_rxncat.optimize.prfo_single_negative import SingleNegativePRFOOptimizer
from eta_rxncat.orchestrator._deadline import PreRelaxTimeout, validate_budget
from eta_rxncat.orchestrator.counting import CountingEngine
from eta_rxncat.orchestrator.species import (
    StageMetrics,
    _frames_entry,
    _opt_payload,
    _state,
    _with_kind,
    build_engine,
)
from eta_rxncat.orchestrator.topology_audit import (
    ChemistryIdentity,
    IdentityVerdict,
    audit_structure,
    forming_distance_bounds,
    identity_check,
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
from eta_rxncat.store import ArtifactStatus, ArtifactStore, build_stage_key
from eta_rxncat.thermo.constants import J_PER_MOL_TO_HARTREE, R_GAS
from eta_rxncat.thermo.near_tie import pick, visit_order

PRE_RELAX_OPTIONS: Mapping[str, ScalarValue] = {"maxiter": 200}
"""The pre-relaxation's optimizer options (mission R24); keyed."""

PRE_RELAX_BUDGET_S: float = 600.0
"""The default of the ignored ``pre_relax_budget_s`` keyword, in seconds.

Since v0.8.0 no wall budget bounds a pre-relaxation: the geomeTRIC worker's watchdog budgets are
module constants (``_geometric_worker.STARTUP_BUDGET_S`` and ``INACTIVITY_BUDGET_S``). The keyword
is accepted for one version and any other value warns. It was never part of a stage key.
"""

STALL_REASON = f"pre_relax_failed:{OptimizerStallError.__name__}"
"""A pre-relaxation the worker's watchdog stopped (v0.8.0, R5); never cached."""

_STALL_CAP_REASONS = frozenset({f"pre_relax_failed:{PreRelaxTimeout.__name__}", STALL_REASON})
"""The exclusion reasons ``max_pre_relax_timeouts`` counts (v0.8.0, R33): old rows and stalls."""

SEED_CLASH_FACTOR = CONTACT_FACTOR
"""A non-bonded pair closer than this times its covalent radii sum clashes (v0.7.0, R35)."""

PRE_RELAX_KIND = "constrained_preopt"
CREST_KIND = "ts_conformer_search"
"""The stage kind of CREST's cached raw block (v0.10.0, R26)."""
STAGE_KINDS = (PRE_RELAX_KIND, "ts_opt", "frequency")

FloatArray = NDArray[np.float64]
MemberGates = Callable[[TSRunResult], Mapping[str, bool]]


@dataclass(frozen=True)
class SampleKeys:
    """The stage keys of one sample's cached rows (v0.7.1, R37).

    Attributes:
        index: The sample's index in the ensemble; 0 is the seed.
        source: ``seed``, ``openconf:<k>``, ``fragment_embed:<k>``, ``perturb:<k>`` or
            ``crest:<k>``.
        pre_relax_key: The ``constrained_preopt`` row's key, if the sample was pre-relaxed. The
            seed's is set only by ``run_ts_with_fallback``, which pre-relaxes it.
        ts_opt_key: The ``ts_opt`` row's key, if the sample was searched.
        frequency_key: The ``frequency`` row's key, if computed.
        ff_energy_kcal_mol: openconf's force-field energy of an ``openconf`` sample, provenance
            only (v0.10.0, R8).
        sampling_energy_rel_kcal_mol: A ``crest`` sample's energy at CREST's level relative to its
            block's lowest, provenance only (v0.10.4, R16).
    """

    index: int
    source: str
    pre_relax_key: str | None
    ts_opt_key: str | None
    frequency_key: str | None
    ff_energy_kcal_mol: float | None = None
    sampling_energy_rel_kcal_mol: float | None = None


@dataclass(frozen=True)
class PreRelaxStall:
    """A sample the worker's watchdog stopped in its pre-relaxation (v0.8.0, R5, R32).

    No store row records it, so it is held in the run only; a rerun retries the sample.

    Attributes:
        index: The sample's index, as in ``TSEnsemble.excluded``.
        budget_kind: The budget missed: ``startup`` or ``inactivity``.
        budget_s: That budget, in seconds.
        last_gap_s: Seconds from the parent's last send (or the spawn) to the kill.
        wall_time_s: The pre-relaxation's wall time.
    """

    index: int
    budget_kind: StallBudgetKind
    budget_s: float
    last_gap_s: float
    wall_time_s: float


@dataclass(frozen=True)
class TSSampleAudit:
    """The covalent-topology audit of one searched TS sample (v0.9.0, R5).

    Attributes:
        index: The sample's index in the ensemble (the seed, 0, is its own reference).
        source: The sample's source, as in ``SampleKeys``.
        audit: The sample's perceived bonds against the seed's, the forming bonds allowed.
        identity: The identity rule's verdict against the SI graph (v0.10.4); ``None`` for an
            audit made outside the ensemble runner.
    """

    index: int
    source: str
    audit: TopologyAudit
    identity: IdentityVerdict | None = None


@dataclass(frozen=True)
class TSEnsembleRun:
    """An ensemble with the per-stage metrics and the seed's own run.

    Attributes:
        ensemble: The ensemble.
        metrics: Per stage kind (``constrained_preopt``, ``ts_opt``, ``frequency``).
        seed_result: The seed's ``run_transition_state`` result.
    """

    ensemble: TSEnsemble
    metrics: dict[str, StageMetrics]
    seed_result: TSRunResult
    max_pre_relax_wall_time_s: float | None = field(default=None)
    stall_cap_reached_bool: bool = False
    """Sampling stopped at ``max_pre_relax_timeouts`` stalled pre-relaxations (v0.7.0, R6)."""
    total_pre_relax_wall_time_s: float = 0.0
    """Sum of the samples' pre-relaxation wall times, as stored in their cached rows.

    A stalled sample has no row, so its wall time is this run's own (v0.8.0, R32).
    """
    stalls: tuple[PreRelaxStall, ...] = ()
    """The samples stopped as ``pre_relax_failed:OptimizerStallError`` in this run (v0.8.0)."""
    samples: tuple[SampleKeys, ...] = ()
    """The seed, then every sample in draw order up to where sampling stopped (v0.7.1, R37).

    A ``seed_clash`` sample ran nothing, so its three keys are ``None``.
    """
    topology_audits: tuple[TSSampleAudit, ...] = ()
    """The audit of each searched sample's final geometry against the seed's graph (v0.9.0, R5).

    Record only: no gate, exclusion or result reads it.
    """


@dataclass
class _Candidate:
    """A re-searched sample that passed every check."""

    index: int
    source: str
    start_sha256: str
    g_hartree: float
    degeneracy: int
    rmsd_to_seed: float
    face: tuple[int, ...]
    validation_passed: bool
    wall_time: float | None
    coords: FloatArray
    h_relabel: list[tuple[int, int]] = field(default_factory=list)
    provisional: str | None = None
    """Why its G rests on a provisional sigma (v0.10.0, R12)."""
    overlaps: dict[str, Any] = field(default_factory=dict)
    """The member record's overlap fields (ADR-0094); empty under the default threshold."""
    sampling_energy_rel_kcal_mol: float | None = None
    """A ``crest`` member's start energy relative to its block's lowest (v0.10.4, R16)."""
    initial_mode: InitialModePick | None = None
    """Which mode its re-search followed first; only under ``research_initial_mode`` (slice 15)."""


def _identity_fields(moved: list[tuple[int, int]], prefix: str = "") -> dict[str, Any]:
    """The record fields of an accepted structure; none for an ``exact`` one."""
    if not moved:
        return {}
    return {f"{prefix}identity_rule": "h_relabel", f"{prefix}h_relabel": moved}


def _unordered(pairs: Sequence[tuple[int, int]]) -> set[tuple[int, int]]:
    return {(min(i, j), max(i, j)) for i, j in pairs}


def _seed_identity_extras(verdict: IdentityVerdict) -> dict[str, Any]:
    """The ``TSEnsemble`` seed fields of an accepted seed's verdict; none while all are empty."""
    return {
        name: list(value)
        for name, value in (
            ("seed_h_moved", verdict.h_moved),
            ("seed_h_move", verdict.h_move),
            ("seed_metal_contacts_formed", verdict.metal_contacts_formed),
            ("seed_metal_contacts_lost", verdict.metal_contacts_lost),
        )
        if value
    }


def identity_detail(
    state: MolecularState,
    reference_bonds: Sequence[tuple[int, int]],
    forming: Sequence[tuple[int, int]],
    verdict: IdentityVerdict,
) -> SeedCheckDetail:
    """The detail of a failed identity check: the bond changes, with the closed reason (v0.10.4).

    The changes are those of ``bond_changes`` (forming pairs ignored); a failure with no bond
    difference (a flown-off forming H) carries the reason alone.
    """
    detail = bond_changes(state, reference_bonds, forming) or SeedCheckDetail(check="bond_changed")
    return detail.model_copy(update={"identity_reason": verdict.reason})


def _metal_heavy_pairs(
    state: MolecularState, bonds: Sequence[tuple[int, int]]
) -> set[tuple[int, int]]:
    """The metal-heavy pairs of ``bonds`` (the identity rule sets these aside)."""
    metal = [contains_metal([s]) for s in state.symbols]
    return {
        (i, j)
        for i, j in _unordered(bonds)
        if (metal[i] or metal[j]) and state.symbols[i] != "H" and state.symbols[j] != "H"
    }


def find_clash(
    state: MolecularState, topology: Sequence[tuple[int, int]]
) -> SeedCheckDetail | None:
    """Return the worst clash of ``state``, or ``None``.

    A pair clashes when it is at least 3 bonds apart in ``topology`` (or unconnected) and closer
    than ``SEED_CLASH_FACTOR`` times the sum of its covalent radii. The detail names the clashing
    pair with the lowest distance over that sum.

    Args:
        state: The geometry.
        topology: The bonds, forming bonds included.
    """
    n_atoms = len(state.symbols)
    neighbours: list[set[int]] = [set() for _ in range(n_atoms)]
    for i, j in topology:
        neighbours[i].add(j)
        neighbours[j].add(i)
    coords = np.asarray(state.coordinates, dtype=np.float64)
    radius = {s: covalent_radius_angstrom(s) for s in set(state.symbols)}
    worst: tuple[float, int, int, float] | None = None
    for i in range(n_atoms):
        # Atoms within two bonds of i (1-2 and 1-3 pairs).
        near = neighbours[i].union(*(neighbours[k] for k in neighbours[i]))
        for j in range(i + 1, n_atoms):
            if j in near:
                continue
            distance = float(np.linalg.norm(coords[i] - coords[j]))
            ratio = distance / (radius[state.symbols[i]] + radius[state.symbols[j]])
            if ratio < SEED_CLASH_FACTOR and (worst is None or ratio < worst[0]):
                worst = (ratio, i, j, distance)
    if worst is None:
        return None
    ratio, i, j, distance = worst
    return SeedCheckDetail(
        check="clash", pair=(i, j), distance_angstrom=distance, ratio_to_covalent_sum=ratio
    )


def bond_changes(
    state: MolecularState,
    intended: Sequence[tuple[int, int]],
    forming: Sequence[tuple[int, int]],
) -> SeedCheckDetail | None:
    """Return the bonds ``state`` made or broke against ``intended``, or ``None`` if neither.

    The ``forming`` pairs are ignored on both sides.

    Args:
        state: The geometry, whose bonds are perceived.
        intended: The bonds it should have.
        forming: The template's forming bonds.
    """
    ignored = _unordered(forming)
    found = _unordered(perceive_bonds(state)) - ignored
    wanted = _unordered(intended) - ignored
    formed, broken = sorted(found - wanted), sorted(wanted - found)
    if not formed and not broken:
        return None
    return SeedCheckDetail(check="bond_changed", bonds_formed=formed, bonds_broken=broken)


def chemistry_check(
    state: MolecularState,
    intended: Sequence[tuple[int, int]],
    forming: Sequence[tuple[int, int]],
    protected: set[int],
) -> tuple[ChemistryIdentity, SeedCheckDetail | None]:
    """Judge ``state`` against ``intended`` by ``same_chemistry`` (v0.10.0, slice 08).

    Returns the identity and, only when the chemistry differs, the bond changes with the closed
    reason; ``None`` accepts the structure (``exact`` or ``h_relabel``).
    """
    identity = same_chemistry(
        state.symbols,
        perceive_bonds(state),
        intended,
        ignored_pairs=forming,
        protected_atoms=protected,
    )
    if identity.rule is not None:
        return identity, None
    changed = bond_changes(state, intended, forming)
    assert changed is not None  # a non-exact result has a differing pair
    return identity, changed.model_copy(update={"identity_reason": identity.reason})


def identity_verdict(
    reference: MolecularState,
    state: MolecularState,
    forming: Sequence[tuple[int, int]],
    protected: set[int],
    *,
    reference_bonds: Sequence[tuple[int, int]] | None = None,
    forming_max: Mapping[tuple[int, int], float] | None = None,
    breaking: Sequence[tuple[int, int]] = (),
    allowed_h_moves: Sequence[tuple[int, int, int]] = (),
) -> IdentityVerdict:
    """Judge ``state`` against the SI structure ``reference`` by ``identity_check`` (v0.10.4).

    The reference graph is the perceived bonds of the SI structure (the template start), never
    the seed's end point. ``reference_bonds`` lets a caller that judges many structures perceive
    it once. ``forming_max`` is the validator's forming maximum per forming pair (lead ruling 1,
    ``forming_distance_bounds``). ``breaking`` and ``allowed_h_moves`` are the plan's declared
    breaking pairs and ``[H, X, Y]`` triples (slice 02); both default to none.
    """
    return identity_check(
        reference.symbols,
        perceive_bonds(reference) if reference_bonds is None else reference_bonds,
        perceive_bonds(state),
        reference_xyz=reference.coordinates,
        found_xyz=state.coordinates,
        forming=forming,
        breaking=breaking,
        allowed_h_moves=allowed_h_moves,
        protected=protected,
        forming_max=forming_max,
    )


def _crest_start_check(
    reference: MolecularState,
    seed_bonds: Sequence[tuple[int, int]],
    forming: Sequence[tuple[int, int]],
    protected: set[int],
    forming_max: Mapping[tuple[int, int], float] | None = None,
    breaking: Sequence[tuple[int, int]] = (),
    allowed_h_moves: Sequence[tuple[int, int, int]] = (),
) -> CrestStartCheck:
    """The post-reset check of a placed CREST start (v0.10.0, R28, T32; v0.10.4, R2).

    The identity rule against the SI structure ``reference``, metal-heavy contacts set aside (M-1:
    a start that had only lost a Ru contact is no longer refused), then no clash (``find_clash``,
    the seed's bonds and the forming bonds counted as bonds). Whatever ``seed_checks`` says.
    """
    reference_bonds = perceive_bonds(reference)

    def check(state: MolecularState) -> CrestStartRefusal | None:
        verdict = identity_verdict(
            reference,
            state,
            forming,
            protected,
            reference_bonds=reference_bonds,
            forming_max=forming_max,
            breaking=breaking,
            allowed_h_moves=allowed_h_moves,
        )
        if not verdict.passed:
            return "identity_changed"
        return None if find_clash(state, [*seed_bonds, *forming]) is None else "clash"

    return check


def _failed(
    *,
    pathway: str,
    temperature_k: float,
    reactant_key: Sequence[tuple[str, int]],
    identity: EngineIdentity,
    options: TSEnsembleOptions,
    reason: str,
    detail: SeedCheckDetail | None = None,
    seed_identity: Mapping[str, Any] | None = None,
) -> TSEnsemble:
    return TSEnsemble(
        pathway=pathway,
        temperature_k=temperature_k,
        reactant_key=tuple((s, c) for s, c in reactant_key),
        recipe_identity=identity,
        options=options,
        failed_reason=reason,
        failed_detail=detail,
        **(seed_identity or {}),
    )


def _first_failed_gate(gates: Mapping[str, bool]) -> str | None:
    for name, passed in gates.items():
        if not passed:
            return name
    return None


ORIENTATION_EPSILON_ANGSTROM3: float = 0.5
"""A signed volume with ``|V|`` below this is ambiguous, not a sign (TJ 12-09, absolute; slice 14).

One absolute value at every declared orientation centre of every plan: not a plan field, not per
case, and in no stage key. It changes only on TJ's word.
"""


def _orientation_volumes(
    coords: FloatArray, centers: Sequence[int], bonds: Sequence[tuple[int, int]]
) -> list[float]:
    """Return, per centre, the signed volume over its three lowest-index neighbours (A^3).

    The neighbours come from ``bonds`` (the seed's). The volume is
    ``det([x_a - x_c, x_b - x_c, x_d - x_c])`` (mission R24).
    """
    volumes: list[float] = []
    for center in centers:
        neighbours = sorted(
            {j for i, j in bonds if i == center} | {i for i, j in bonds if j == center}
        )
        if len(neighbours) < 3:
            raise ValueError(
                f"orientation centre {center} has {len(neighbours)} neighbours in the seed's "
                "bonds, needs 3"
            )
        volumes.append(float(np.linalg.det(coords[neighbours[:3]] - coords[center])))
    return volumes


def _orientation_signs(
    coords: FloatArray, centers: Sequence[int], bonds: Sequence[tuple[int, int]]
) -> list[int]:
    """Return, per centre, the sign of the signed volume over its three lowest-index neighbours."""
    return [int(np.sign(v)) for v in _orientation_volumes(coords, centers, bonds)]


def _ambiguous_centres(centers: Sequence[int], volumes: Sequence[float]) -> list[tuple[int, float]]:
    """Return ``(centre, |V|)`` of every centre inside the near-flat band (strict ``<``)."""
    return [
        (c, abs(v))
        for c, v in zip(centers, volumes, strict=True)
        if abs(v) < ORIENTATION_EPSILON_ANGSTROM3
    ]


def _ambiguous_reason(flat: Sequence[tuple[int, float]]) -> str:
    """The exclusion reason ``orientation_ambiguous:<centre>=<|V|>[,...]`` (A^3, 4 decimals)."""
    return "orientation_ambiguous:" + ",".join(f"{c}={v:.4f}" for c, v in flat)


def _add(total: StageMetrics, part: StageMetrics) -> None:
    total.wall_time_s += part.wall_time_s
    total.engine_calls += part.engine_calls
    total.cache_hits += part.cache_hits
    total.rows_created += part.rows_created


class _PreRelax:
    """The cached core-frozen pre-relaxation of one ensemble (mission R5, R24)."""

    def __init__(
        self,
        recipe: TSRecipe,
        store: ArtifactStore,
        optimizer: Optimizer,
        core: Sequence[int],
    ) -> None:
        self.store = store
        self.optimizer = optimizer
        self.core = sorted(core)
        self.engine = CountingEngine(build_engine(recipe.engine_stage, recipe.engine_runtime))
        self.engine.kind = PRE_RELAX_KIND
        self.metrics = StageMetrics()
        self.last_key: str | None = None
        """The key of the latest ``run``'s row; a stalled run has none stored."""
        self.last_stall: OptimizerStallError | None = None
        """The stall of the latest ``run``, if its worker stalled."""

    def stage(self) -> StageConfig:
        """The keyed stage: engine options, resolved ``opt.`` minimize options, frozen core."""
        resolved = self.optimizer.resolved_options(PRE_RELAX_OPTIONS)
        identity = self.optimizer.identity
        options: dict[str, ScalarValue] = dict(self.engine.stage.options)
        options.update({f"opt.{k}": v for k, v in resolved.items()})
        options["opt.name"] = identity.name
        options["opt.version"] = identity.version
        data = self.engine.stage.model_dump()
        data.update(kind=PRE_RELAX_KIND, options=options, frozen_atom_indices=self.core)
        return StageConfig.model_validate(data)

    def run(self, state: MolecularState) -> tuple[MolecularState | None, str | None, float]:
        """Return (relaxed state or None, failure reason or None, wall time of the relaxation).

        A stalled worker gives ``STALL_REASON``, sets ``last_stall`` and writes no row (R32).

        Raises:
            eta_rxncat.optimize.OptimizerWorkerDiedError: The worker ended without an answer.
            eta_rxncat.optimize.OptimizerWorkerError: geomeTRIC raised anything else.
        """
        key = build_stage_key(state, self.stage(), self.engine.identity)
        self.last_key = key.key
        self.last_stall = None
        stored = self.store.get(key)
        if stored is not None:
            self.metrics.cache_hits += 1
            if "failed_reason" in stored:
                return None, str(stored["failed_reason"]), float(stored["wall_time_s"])
            return _state(state, stored["final_xyz"]), None, float(stored["wall_time_s"])
        calls = self.engine.total
        start = time.perf_counter()
        failure: str | None = None
        message = ""
        result = None
        with capture_frames() as frames:
            try:
                result = relax_constrained_core(
                    state, self.engine, self.optimizer, self.core, options=PRE_RELAX_OPTIONS
                )
            except OptimizerStallError as exc:
                self.last_stall = exc
                failure = STALL_REASON
            except (CoreDisplacementError, OptimizationFailedError) as exc:
                failure, message = f"pre_relax_failed:{type(exc).__name__}", str(exc)
            except ScfConvergenceError as exc:
                failure, message = "scf_convergence", str(exc)
            except EngineRuntimeError as exc:
                failure, message = "engine_error", str(exc)
        wall = time.perf_counter() - start
        self.metrics.wall_time_s += wall
        self.metrics.engine_calls += self.engine.total - calls
        if self.last_stall is not None:
            return None, failure, wall
        if result is None:
            payload: dict[str, Any] = {
                "failed_reason": str(failure),
                "message": message,
                "wall_time_s": wall,
                **_frames_entry(frames),
            }
            self.store.put(key, ArtifactStatus.COMPLETED, payload)
            self.metrics.rows_created += 1
            return None, failure, wall
        self.store.put(key, ArtifactStatus.COMPLETED, {**_opt_payload(result), "wall_time_s": wall})
        self.metrics.rows_created += 1
        return result.final_state, None, wall


@dataclass(frozen=True)
class CrestBlock:
    """CREST's raw conformer block around one TS seed, from the store or from a run (v0.10.0, R26).

    Attributes:
        key: The ``ts_conformer_search`` row's key.
        cache_hit: Whether the row came from the store.
        coordinates: Per conformer, N x 3 Å in eta's atom order, CREST's order and frame.
        energies_hartree: CREST's energies; provenance only (T30).
        cinp: The ``--cinp`` text.
        argv: The command, the binary written ``crest``.
        wall_time_s: The wall time of the run that made the block.
        n_crest_conformers: The number of conformers CREST returned.
        threads: Runtime threads of that run; recorded, never keyed, like the two below.
        timeout_s: Its timeout.
        memory_max_mb: Its memory cap, or none.
    """

    key: str
    cache_hit: bool
    coordinates: list[list[list[float]]]
    energies_hartree: list[float]
    cinp: str
    argv: list[str]
    wall_time_s: float
    n_crest_conformers: int
    threads: int
    timeout_s: float
    memory_max_mb: int | None


class _CrestSearch:
    """The cached CREST search around one TS seed: lookup, else run and save (v0.10.0, R26).

    The row is keyed on the located seed and the frozen set under the TS engine's own stage and
    identity (T24), with CREST's identity in ``options``. A hit runs no search; the binary still
    resolves, because its sha256 is in the key. A failed run writes no row.
    """

    def __init__(
        self,
        recipe: TSRecipe,
        store: ArtifactStore,
        *,
        method: CrestMethod,
        binary: str | os.PathLike[str] | None = None,
        runtime: CrestRuntime | None = None,
        ewin_kcal_mol: float | None = None,
    ) -> None:
        """Check the binary (``CrestUnavailableError``) and build the keying engine.

        ``ewin_kcal_mol`` (v0.10.4, R15) is CREST's energy window, keyed as ``crest.ewin_kcal_mol``
        when set and absent from the key otherwise.
        """
        self.binary = check_crest(binary)
        self.runtime = CrestRuntime.from_env() if runtime is None else runtime
        self.store = store
        self.method: CrestMethod = method
        self.ewin_kcal_mol = ewin_kcal_mol
        self.engine = build_engine(recipe.engine_stage, recipe.engine_runtime)
        self.metrics = StageMetrics()

    def stage(self, frozen_indices: Sequence[int], cinp: str) -> StageConfig:
        """The keyed stage of a search with this frozen set and ``--cinp`` text."""
        options: dict[str, ScalarValue] = {
            "crest.version": self.binary.version,
            "crest.binary_sha256": self.binary.sha256,
            "crest.method": self.method,
            "crest.cinp_sha256": hashlib.sha256(cinp.encode("utf-8")).hexdigest(),
            "crest.impl": CREST_IMPL,
        }
        if self.ewin_kcal_mol is not None:
            options["crest.ewin_kcal_mol"] = self.ewin_kcal_mol
        data = _with_kind(self.engine.stage, CREST_KIND, options).model_dump()
        data["frozen_atom_indices"] = sorted(set(frozen_indices))
        return StageConfig.model_validate(data)

    def run(self, seed_final: MolecularState, frozen_indices: Sequence[int]) -> CrestBlock:
        """Return the block of ``seed_final`` with ``frozen_indices`` held.

        Raises:
            eta_rxncat.engines.errors.CrestUnavailableError: CREST cannot run here.
            eta_rxncat.conformers.CrestRunError: The search ran and failed; nothing is stored.
        """
        cinp = write_cinp(frozen_indices, len(seed_final.symbols))
        key = build_stage_key(seed_final, self.stage(frozen_indices, cinp), self.engine.identity)
        stored = self.store.get(key)
        if stored is not None:
            self.metrics.cache_hits += 1
            return CrestBlock(key=key.key, cache_hit=True, **stored)
        found = run_crest(
            self.binary,
            seed_final,
            cinp,
            self.method,
            self.runtime,
            ewin_kcal_mol=self.ewin_kcal_mol,
        )
        payload: dict[str, Any] = {
            "coordinates": found.coordinates,
            "energies_hartree": found.energies_hartree,
            "cinp": cinp,
            "argv": found.argv,
            "wall_time_s": found.wall_time_s,
            "n_crest_conformers": len(found.coordinates),
            "threads": self.runtime.threads,
            "timeout_s": self.runtime.timeout_s,
            "memory_max_mb": self.runtime.memory_max_mb,
        }
        self.store.put(key, ArtifactStatus.COMPLETED, payload)
        self.metrics.rows_created += 1
        self.metrics.wall_time_s += found.wall_time_s
        return CrestBlock(key=key.key, cache_hit=False, **payload)


def _research_recipe(recipe: TSRecipe, research_initial_mode: str) -> TSRecipe:
    """The recipe an ensemble re-search runs: the seed's, or with ADR-0101's rule first.

    Under ``single_negative`` (P-RFO is the only shipped TS search) the base P-RFO becomes
    ``SingleNegativePRFOOptimizer``; a G-E search (v0.10.5, ADR-0103) keeps G-E and puts ADR-0101's
    rule first, the signed pick its fallback, never the forming-only one. A noise-aware search
    (v0.10.7, ADR-0114, DFT levels) cannot take ADR-0101's rule: replacing it would silently drop
    the accept test, so the combination is refused.

    Raises:
        ValueError: ``single_negative`` on a recipe whose search is ``NoiseAwarePRFOOptimizer``.
    """
    if research_initial_mode != "single_negative":
        return recipe  # the seed searched with ``recipe``; a re-search may follow a rule
    if isinstance(recipe.ts_optimizer, NoiseAwarePRFOOptimizer):
        raise ValueError(
            "research_initial_mode 'single_negative' cannot replace a noise-aware P-RFO search "
            "(a pyscf_gpu_cpu level, ADR-0114): it would drop the noise-aware accept test"
        )
    if isinstance(recipe.ts_optimizer, BondMotionPRFOOptimizer):
        research_optimizer: Any = recipe.ts_optimizer.with_single_negative_first()
    else:
        research_optimizer = SingleNegativePRFOOptimizer()
    return replace(recipe, ts_optimizer=research_optimizer)


def run_ts_ensemble_detailed(
    seed: TSSpec,
    recipe: TSRecipe,
    store: ArtifactStore,
    *,
    optimizer: Optimizer,
    core_indices: Sequence[int],
    pathway: str,
    reactant_key: Sequence[tuple[str, int]],
    options: TSEnsembleOptions,
    member_gates: MemberGates,
    pre_relax_budget_s: float | None = PRE_RELAX_BUDGET_S,
    expected_face: tuple[int, ...] | None = None,
    max_pre_relax_timeouts: int | None = None,
    orientation_centers: Sequence[int] = (),
    seed_checks: bool = False,
    spectator_rings: Sequence[Sequence[int]] = (),
) -> TSEnsembleRun:
    """Run ``run_ts_ensemble`` and also return the per-stage metrics and the seed's run.

    See ``run_ts_ensemble``. ``spectator_rings`` (v0.9.0, R6) only shape the topology records: each
    searched sample's final geometry is audited against the seed's graph (forming bonds allowed,
    the seed's active atoms as the active set), recorded in ``TSEnsembleRun.topology_audits`` and
    never gated on.
    """
    validate_budget(pre_relax_budget_s)
    if pre_relax_budget_s not in (None, PRE_RELAX_BUDGET_S):
        warnings.warn(
            "pre_relax_budget_s is ignored since v0.8.0 and will be removed: the geomeTRIC "
            "worker's watchdog budgets bound a stalled pre-relaxation",
            DeprecationWarning,
            stacklevel=2,
        )
    if max_pre_relax_timeouts is not None and max_pre_relax_timeouts < 1:
        raise ValueError(
            f"max_pre_relax_timeouts must be an int >= 1 or None, got {max_pre_relax_timeouts!r}"
        )
    n_atoms = len(seed.start.symbols)
    if any(not 0 <= c < n_atoms for c in orientation_centers):
        raise ValueError(
            f"orientation_centers {list(orientation_centers)} out of range for {n_atoms} atoms"
        )
    engine_identity = build_engine(recipe.engine_stage, recipe.engine_runtime).identity
    temperature_k = recipe.thermo_config.temperature_k
    rt = R_GAS * temperature_k * J_PER_MOL_TO_HARTREE
    metrics = {kind: StageMetrics() for kind in STAGE_KINDS}
    sample_keys: list[SampleKeys] = []
    seed_identity: dict[str, Any] = {}

    def fail(
        reason: str, seed_result: TSRunResult, detail: SeedCheckDetail | None = None
    ) -> TSEnsembleRun:
        ensemble = _failed(
            pathway=pathway,
            temperature_k=temperature_k,
            reactant_key=reactant_key,
            identity=engine_identity,
            options=options,
            reason=reason,
            detail=detail,
            seed_identity=seed_identity,
        )
        return TSEnsembleRun(ensemble, metrics, seed_result, samples=tuple(sample_keys))

    seed_result = run_transition_state(seed, recipe, store)
    for kind in ("ts_opt", "frequency"):
        _add(metrics[kind], seed_result.metrics[kind])
    sample_keys.append(
        SampleKeys(
            0,
            "seed",
            None,
            seed_result.keys.get("ts_opt"),
            seed_result.keys.get("frequency"),
        )
    )
    if seed_result.record is None:
        if seed_result.last_frame_identity is not None:  # RT-03: recorded, never gated
            seed_identity["last_frame_identity"] = seed_result.last_frame_identity
        return fail(f"seed:{seed_result.failed_reason}", seed_result)
    pairs = _sorted_pairs(seed.forming_bonds)
    breaking = _sorted_pairs(seed.breaking_bonds)
    # an H on the reaction coordinate or in the active core is never relabelled
    protected = {a for p in pairs for a in p} | set(seed.start.active_atom_indices)
    # the identity reference is the SI graph (the start), never the seed's end point (v0.10.4)
    si_bonds = perceive_bonds(seed.start)
    if seed_checks:
        found, changed = chemistry_check(seed_result.record.state, si_bonds, pairs, protected)
        if changed is not None:
            return fail("seed:bond_changed:ts", seed_result, changed)
        seed_identity.update(_identity_fields(found.moved, "seed_"))
    forming_max = forming_distance_bounds(seed.start.symbols, pairs, recipe.validation_options)
    seed_verdict = identity_verdict(
        seed.start,
        seed_result.record.state,
        pairs,
        protected,
        reference_bonds=si_bonds,
        forming_max=forming_max,
        breaking=breaking,
        allowed_h_moves=seed.allowed_h_moves,
    )
    seed_identity.update(_seed_identity_extras(seed_verdict))
    if not seed_verdict.passed:
        return fail(
            f"seed:identity_changed:{seed_verdict.reason}",
            seed_result,
            identity_detail(seed_result.record.state, si_bonds, pairs, seed_verdict),
        )
    failed_gate = _first_failed_gate(member_gates(seed_result))
    if failed_gate is not None:
        return fail(f"seed:gate_failed:{failed_gate}", seed_result)
    seed_final = seed_result.record.state
    seed_bonds = perceive_bonds(seed_final)
    try:
        seed_face = forming_bond_configuration(seed_final, pairs, seed_bonds, breaking)
    except FaceDescriptorError:
        return fail("seed:face_undetermined", seed_result)
    if expected_face is not None and tuple(expected_face) != seed_face:
        return fail("seed:face_mismatch_pathway", seed_result)

    seed_xyz = np.asarray(seed_final.coordinates, dtype=np.float64)
    seed_volumes = _orientation_volumes(seed_xyz, orientation_centers, seed_bonds)
    if _ambiguous_centres(orientation_centers, seed_volumes):
        return fail("seed:orientation_ambiguous", seed_result)
    seed_orientation = [int(np.sign(v)) for v in seed_volumes]
    # ADR-0098, decision 1: the one reference graph of this TS's dedup, built once and handed to
    # the sampler's pre-dedup and to this ensemble's own. Nothing is compared yet, so nothing
    # more is built: the pairing waits for the members (count first).
    reference_bonds = reference_graph(seed_bonds, pairs)

    seed_gibbs = seed_result.record.thermo.gibbs_free_energy_hartree
    candidates = [
        _Candidate(
            index=0,
            source="seed",
            start_sha256=_digest(seed.start),
            g_hartree=seed_gibbs,
            degeneracy=seed_result.record.degeneracy,
            rmsd_to_seed=0.0,
            face=seed_face,
            validation_passed=seed_result.record.validation.passed_bool,
            wall_time=None,
            coords=seed_xyz,
            provisional=seed_result.record.thermo.sigma_provisional_reason,
            overlaps=overlap_record(seed_result.record.validation),
            # only G-E's search records the seed's pick (v0.10.5); the base P-RFO leaves None
            initial_mode=seed_result.record.search.initial_mode,
        )
    ]
    excluded: list[TSEnsembleExclusion] = []
    picks: dict[int, InitialModePick | None] = {}  # a converged re-search's first-mode pick

    def exclude(
        index: int,
        source: str,
        reason: str,
        wall: float | None,
        detail: SeedCheckDetail | None = None,
    ) -> None:
        excluded.append(
            TSEnsembleExclusion(
                index=index,
                source=source,
                reason=reason,
                pre_relax_wall_time_s=wall,
                detail=detail,
                initial_mode=picks.get(index),
            )
        )

    crest_record: dict[str, Any] = {}
    crest_inputs: dict[str, Any] = {}
    if options.sampler == "crest" and not options.seeds_only_bool:
        # no fallback: a missing binary propagates, a failed search stops (T27, ADR-0050)
        searcher = _CrestSearch(
            recipe,
            store,
            method=ts_crest_settings(options, contains_metal(seed_final.symbols)),
            ewin_kcal_mol=options.crest_energy_window_kcal_mol,
        )
        try:
            block = searcher.run(seed_final, core_indices)
        except CrestRunError as exc:
            return fail(f"seed:crest_failed:{exc.code}", seed_result)
        crest_inputs = {
            "crest_block": block.coordinates,
            "crest_energies_hartree": block.energies_hartree,
            "crest_check": _crest_start_check(
                seed.start,
                seed_bonds,
                pairs,
                protected,
                forming_max,
                breaking=breaking,
                allowed_h_moves=seed.allowed_h_moves,
            ),
        }
        crest_record = {
            "crest_block_key": block.key,
            "crest_version": searcher.binary.version,
            "crest_binary_sha256": searcher.binary.sha256,
            "crest_method": searcher.method,
            "n_crest_conformers": block.n_crest_conformers,
            "crest_wall_s": block.wall_time_s,
            "crest_cache_hit": block.cache_hit,
            "crest_runtime": CrestRuntimeRecord(
                threads=block.threads,
                timeout_s=block.timeout_s,
                memory_max_mb=block.memory_max_mb,
            ),
        }

    try:
        sampling = search_ts_samples(
            seed_final,
            core_indices,
            pairs,
            seed_bonds,
            options,
            reference_bonds=reference_bonds,
            breaking_bonds=breaking,
            **crest_inputs,
        )
    except EmbeddingFailedError:
        # a fragment of the seed embedded no conformer: an outcome of this template, never a crash
        return fail("seed:no_embedding", seed_result)
    except NoAnchorError:
        # a fragment of the seed cannot be placed: the same nature as no_embedding (v0.10.5, L-2)
        return fail("seed:no_anchor", seed_result)
    except OpenconfFailedError as exc:
        # a metal seed never falls back (R10): the reason is openconf's, with no "seed:" prefix
        return fail(exc.reasons[0][1], seed_result)
    samples = sampling.samples
    if crest_record:
        crest_record.update(
            crest_frozen_drift_max_angstrom=sampling.crest_frozen_drift_max_angstrom,
            crest_translation_only_fit=sampling.crest_translation_only_fit,
            crest_excluded_bond_changed=sampling.crest_excluded_bond_changed,
            crest_excluded_clash=sampling.crest_excluded_clash,
            crest_excluded_identity_changed=sampling.crest_excluded_identity_changed,
            crest_excluded_frozen_drift=sampling.crest_excluded_frozen_drift,
            crest_start_drifts_angstrom=(
                None
                if sampling.crest_start_drifts_angstrom is None
                else list(sampling.crest_start_drifts_angstrom)
            ),
            crest_start_energies_rel_kcal_mol=(
                None
                if sampling.crest_start_energies_rel_kcal_mol is None
                else list(sampling.crest_start_energies_rel_kcal_mol)
            ),
        )
    pre_relax = _PreRelax(recipe, store, optimizer, core_indices)
    research_recipe = _research_recipe(recipe, options.research_initial_mode)
    wall_times: list[float] = []
    stalls: list[PreRelaxStall] = []
    audits: list[TSSampleAudit] = []
    timeouts = 0
    stall_cap_reached = False
    # a seeds-only search returns the seed as its one sample; it was searched above as member 0
    others = [sample for sample in samples if sample.source != "seed"]
    for index, sample in enumerate(others[: options.max_research], start=1):
        if seed_checks:
            clash = find_clash(sample.state, [*seed_bonds, *pairs])
            if clash is not None:
                exclude(index, sample.source, "seed_clash", None, clash)
                sample_keys.append(
                    SampleKeys(
                        index,
                        sample.source,
                        None,
                        None,
                        None,
                        sample.ff_energy_kcal_mol,
                        sample.sampling_energy_rel_kcal_mol,
                    )
                )
                continue
        relaxed, reason, wall = pre_relax.run(sample.state)
        sample_keys.append(
            SampleKeys(
                index,
                sample.source,
                pre_relax.last_key,
                None,
                None,
                sample.ff_energy_kcal_mol,
                sample.sampling_energy_rel_kcal_mol,
            )
        )
        wall_times.append(wall)
        if relaxed is None:
            exclude(index, sample.source, str(reason), wall)
            stall = pre_relax.last_stall
            if stall is not None:
                stalls.append(
                    PreRelaxStall(
                        index=index,
                        budget_kind=stall.budget_kind,
                        budget_s=stall.budget_s,
                        last_gap_s=stall.last_gap_s,
                        wall_time_s=wall,
                    )
                )
            if reason in _STALL_CAP_REASONS:
                timeouts += 1
                if max_pre_relax_timeouts is not None and timeouts >= max_pre_relax_timeouts:
                    stall_cap_reached = True
                    break
            continue
        if seed_checks:
            _, changed = chemistry_check(relaxed, seed_bonds, pairs, protected)
            if changed is not None:
                exclude(index, sample.source, "bond_changed:pre_relax", wall, changed)
                continue
        # the search starts from the pre-relaxed state as it is: no engine input is permuted
        result = run_transition_state(
            TSSpec(
                ts_id=f"{seed.ts_id}:{sample.source}",
                start=relaxed,
                forming_bonds=seed.forming_bonds,
                breaking_bonds=seed.breaking_bonds,
                allowed_h_moves=seed.allowed_h_moves,
            ),
            research_recipe,
            store,
        )
        picks[index] = None if result.search is None else result.search.initial_mode
        for kind in ("ts_opt", "frequency"):
            _add(metrics[kind], result.metrics[kind])
        sample_keys[-1] = replace(
            sample_keys[-1],
            ts_opt_key=result.keys.get("ts_opt"),
            frequency_key=result.keys.get("frequency"),
        )
        if result.record is None:
            exclude(index, sample.source, str(result.failed_reason), wall)
            continue
        final = result.record.state
        verdict = identity_verdict(
            seed.start,
            final,
            pairs,
            protected,
            reference_bonds=si_bonds,
            forming_max=forming_max,
            breaking=breaking,
            allowed_h_moves=seed.allowed_h_moves,
        )
        audits.append(
            TSSampleAudit(
                index,
                sample.source,
                audit_structure(
                    seed_bonds,
                    final,
                    active_atom_indices=seed.start.active_atom_indices,
                    allowed_changes=pairs,
                    spectator_rings=spectator_rings,
                    start=relaxed,
                ),
                verdict,
            )
        )
        if seed_checks:
            # the seed-checks path keeps its old gate and code (a forming bond may cross the
            # perceiver's cutoff either way, so forming pairs are ignored on both sides)
            _, old_changed = chemistry_check(final, seed_bonds, pairs, protected)
            if old_changed is not None:
                exclude(index, sample.source, "bond_changed:ts", wall, old_changed)
                continue
        failed_gate = _first_failed_gate(member_gates(result))
        if failed_gate is not None:
            exclude(index, sample.source, f"gate_failed:{failed_gate}", wall)
            continue
        if not verdict.passed:
            exclude(
                index,
                sample.source,
                f"identity_changed:{verdict.reason}",
                wall,
                identity_detail(final, si_bonds, pairs, verdict),
            )
            continue
        # once, before face, orientation and dedup: hydrogens that differ only by label take the
        # seed's labels. Metal-heavy contacts are set aside on both sides, as in the verdict.
        both = _unordered(perceive_bonds(final)) | _unordered(seed_bonds)
        relabel = same_chemistry(
            final.symbols,
            perceive_bonds(final),
            seed_bonds,
            ignored_pairs=[*pairs, *_metal_heavy_pairs(final, sorted(both))],
            protected_atoms=protected,
        )
        if relabel.rule == "h_relabel":
            final = relabelled(final, relabel.perm)
        found = relabel if relabel.rule is not None else ChemistryIdentity("exact")
        try:
            face = forming_bond_configuration(final, pairs, seed_bonds, breaking)
        except FaceDescriptorError:
            exclude(index, sample.source, "face_undetermined", wall)
            continue
        if face != seed_face:
            exclude(index, sample.source, "face_mismatch", wall)
            continue
        coords = np.asarray(final.coordinates, dtype=np.float64)
        volumes = _orientation_volumes(coords, orientation_centers, seed_bonds)
        flat = _ambiguous_centres(orientation_centers, volumes)
        if flat:  # before the sign comparison: a flat centre is never an orientation_mismatch
            exclude(index, sample.source, _ambiguous_reason(flat), wall)
            continue
        if [int(np.sign(v)) for v in volumes] != seed_orientation:
            exclude(index, sample.source, "orientation_mismatch", wall)
            continue
        candidates.append(
            _Candidate(
                index=index,
                source=sample.source,
                start_sha256=sample.start_sha256,
                g_hartree=result.record.thermo.gibbs_free_energy_hartree,
                degeneracy=result.record.degeneracy,
                rmsd_to_seed=0.0,  # set below, once the pairing exists
                face=face,
                validation_passed=result.record.validation.passed_bool,
                wall_time=wall,
                coords=coords,
                h_relabel=found.moved,
                provisional=result.record.thermo.sigma_provisional_reason,
                overlaps=overlap_record(result.record.validation),
                sampling_energy_rel_kcal_mol=sample.sampling_energy_rel_kcal_mol,
                initial_mode=picks[index],
            )
        )
    _add(metrics[PRE_RELAX_KIND], pre_relax.metrics)

    # ADR-0098: the pairing, once, over the seed and every member that passed the checks. Below
    # two structures (a seeds-only run, or no sample survived) nothing is built or compared.
    pairing = EnsemblePairing.build(
        seed_final.symbols, reference_bonds, [c.coords for c in candidates]
    )
    if pairing is not None:
        # a recorded value, not a merge verdict: never through the pre-filter (ADR-0108)
        candidates = [
            replace(
                c,
                rmsd_to_seed=(
                    0.0
                    if c.index == 0
                    else pairing.measure(
                        seed_xyz, c.coords, options.rmsd_dedup_angstrom, "lt"
                    ).pair.rmsd
                ),
            )
            for c in candidates
        ]

    # R2: merge on shape and face, lowest G first (ties inside the window by lowest index,
    # ADR-0113); record every merge, flag a large |dG|.
    kept: list[_Candidate] = []
    merges: list[TSEnsembleMerge] = []
    flagged: list[TSEnsembleMerge] = []
    for candidate in visit_order(candidates, g=lambda c: c.g_hartree, index=lambda c: c.index):
        target = None
        if pairing is not None:
            for member in kept:
                compared = pairing.compare(
                    member.coords, candidate.coords, options.rmsd_dedup_angstrom, "lt"
                )
                if compared.same and member.face == candidate.face:
                    target = (member, compared)
                    break
        if target is None:
            kept.append(candidate)
            continue
        member, compared = target
        merge = TSEnsembleMerge(
            kept_index=member.index,
            merged_index=candidate.index,
            dG_kcal_mol=(candidate.g_hartree - member.g_hartree) * HARTREE_KCAL_MOL,
            rmsd_angstrom=compared.pair.rmsd,
            **_identity_fields(candidate.h_relabel),
            **compared.merge_fields(),
        )
        merges.append(merge)
        if abs(merge.dG_kcal_mol) > options.flag_dG_kcal_mol:
            flagged.append(merge)

    # R17: the energy window; members above it are recorded, not summed.
    lowest = min(c.g_hartree for c in kept)
    summed: list[_Candidate] = []
    for candidate in sorted(kept, key=lambda c: c.index):
        if (candidate.g_hartree - lowest) * HARTREE_KCAL_MOL > options.energy_window_kcal_mol:
            exclude(candidate.index, candidate.source, "outside_window", candidate.wall_time)
        else:
            summed.append(candidate)

    v0104: dict[str, Any] = {}
    if options.ensemble_records_bool:  # R17, R18: only a plan that asked for them
        picked = pick(kept, g=lambda c: c.g_hartree, index=lambda c: c.index)  # ADR-0113
        refused = {
            reason: count
            for reason, count in (
                ("frozen_drift", sampling.crest_excluded_frozen_drift),
                ("identity_changed", sampling.crest_excluded_identity_changed),
                ("bond_changed", sampling.crest_excluded_bond_changed),
                ("clash", sampling.crest_excluded_clash),
            )
            if count
        }
        by_reason: dict[str, int] = {}
        for e in excluded:
            by_reason[e.reason] = by_reason.get(e.reason, 0) + 1
        v0104["coverage"] = TSCoverage(
            crest_conformers=crest_record.get("n_crest_conformers"),
            distinct_starts=len(others),
            starts_searched=len(sample_keys) - 1,
            max_research_reached_bool=len(others) > options.max_research,
            refused_starts_by_reason=refused,
            excluded_by_reason=dict(sorted(by_reason.items())),
            members_kept=len(kept),
            members_in_window=len(summed),
            lowest_is_seed_bool=picked.index == 0,
        )
    if options.crest_energy_window_kcal_mol is not None:
        v0104["window"] = TSWindowRecord(
            pre_opt_window_kcal_mol=options.crest_energy_window_kcal_mol,
            pre_opt_window_basis_kcal_mol=options.crest_window_basis_kcal_mol,
            pre_opt_window_margin_kcal_mol=options.crest_window_margin_kcal_mol,
            sampling_level=options.crest_method,
            gated_level=engine_identity.name,
        )

    terms = [c.degeneracy * math.exp(-(c.g_hartree - lowest) / rt) for c in summed]
    total = math.fsum(terms)
    members = [
        TSEnsembleMember(
            index=c.index,
            source=c.source,
            start_sha256=c.start_sha256,
            G_hartree=c.g_hartree,
            degeneracy=c.degeneracy,
            rmsd_to_seed_angstrom=c.rmsd_to_seed,
            face=list(c.face),
            validation_passed_bool=c.validation_passed,
            weight=term / total,
            pre_relax_wall_time_s=c.wall_time,
            sigma_provisional_reason=c.provisional,
            sampling_energy_rel_kcal_mol=c.sampling_energy_rel_kcal_mol,
            initial_mode=c.initial_mode,
            **c.overlaps,
            **_identity_fields(c.h_relabel),
        )
        for c, term in zip(summed, terms, strict=True)
    ]
    ensemble = TSEnsemble(
        pathway=pathway,
        temperature_k=temperature_k,
        reactant_key=tuple((s, c) for s, c in reactant_key),
        recipe_identity=engine_identity,
        members=members,
        excluded=sorted(excluded, key=lambda e: e.index),
        merges=merges,
        flagged_merges=flagged,
        options=options,
        G_pathway_hartree=lowest - rt * math.log(total),
        sampler_used=sampling.sampler_used,
        sampler_fallback_reason=sampling.sampler_fallback_reason,
        torsion_supplement=sampling.torsion_supplement,
        torsion_supplement_sha256=sampling.torsion_supplement_sha256,
        generated_before_truncation=sampling.generated_before_truncation,
        truncated_by_ff_energy=sampling.truncated_by_ff_energy,
        rmsd_heavy_atom_only=sampling.rmsd_heavy_atom_only,
        dedup_atoms="pairing" if pairing is not None or sampling.dedup is not None else None,
        dedup_pairing=None if pairing is None else pairing.record(),
        sampler_dedup=sampling.dedup,
        sigma_provisional_reason=next((c.provisional for c in summed if c.provisional), None),
        **seed_identity,
        **crest_record,
        **v0104,
    )
    return TSEnsembleRun(
        ensemble,
        metrics,
        seed_result,
        max_pre_relax_wall_time_s=max(wall_times) if wall_times else None,
        stall_cap_reached_bool=stall_cap_reached,
        total_pre_relax_wall_time_s=math.fsum(wall_times),
        samples=tuple(sample_keys),
        stalls=tuple(stalls),
        topology_audits=tuple(audits),
    )


def run_ts_ensemble(
    seed: TSSpec,
    recipe: TSRecipe,
    store: ArtifactStore,
    *,
    optimizer: Optimizer,
    core_indices: Sequence[int],
    pathway: str,
    reactant_key: Sequence[tuple[str, int]],
    options: TSEnsembleOptions,
    member_gates: MemberGates,
    pre_relax_budget_s: float | None = PRE_RELAX_BUDGET_S,
    expected_face: tuple[int, ...] | None = None,
    max_pre_relax_timeouts: int | None = None,
    orientation_centers: Sequence[int] = (),
    seed_checks: bool = False,
) -> TSEnsemble:
    """Build one pathway's TS ensemble from a seed TS.

    The seed runs first (``run_transition_state``); if its search fails or a gate fails, nothing is
    sampled and ``failed_reason`` is ``seed:<reason>``. Otherwise the first ``max_research`` samples
    of ``search_ts_samples`` (openconf by default) are each pre-relaxed with ``core_indices`` (the
    caller's frozen set) frozen (cached as
    ``constrained_preopt``; ``optimizer`` is injected), re-searched, gated, and checked against the
    seed's perceived bonds and face. A member that fails is excluded with its reason (R19), never
    raised. Valid members (the seed included) merge into the picked member (lowest G, a tie inside
    ``G_TIE_WINDOW_HARTREE`` to the lowest index, ADR-0113) within
    ``rmsd_dedup_angstrom`` that has the same face (every merge recorded, flagged above
    ``flag_dG_kcal_mol``), members above ``energy_window_kcal_mol`` are ``outside_window``, and the
    rest are Boltzmann-weighted with degeneracy; ``G_pathway_hartree`` is the log-sum-exp.

    Args:
        seed: The verified TS spec (its start geometry carries the active core).
        recipe: The TS recipe, shared by the seed and every member.
        store: The artifact store.
        optimizer: The core-frozen minimizer for the pre-relaxation.
        core_indices: Atoms that never move.
        pathway: The pathway label.
        reactant_key: Sorted ``(SMILES, count)`` pairs of the reactants.
        options: The keyed ensemble options.
        member_gates: The recipe's member gates, ``{check name: passed}`` per result.
        pre_relax_budget_s: Ignored since v0.8.0 and accepted for one version; a value other than
            ``None`` or the default warns ``DeprecationWarning``. A stalled pre-relaxation is
            bounded by the worker's watchdog instead: its sample is excluded as
            ``pre_relax_failed:OptimizerStallError`` with no store row (a rerun retries it) and
            the ensemble continues. Not part of any stage key.
        expected_face: The pathway's face; a seed with another face fails
            ``seed:face_mismatch_pathway``. ``None`` skips the check (v0.7.0, R2).
        max_pre_relax_timeouts: Stop sampling after this many stalled pre-relaxations (old cached
            ``PreRelaxTimeout`` rows and new stalls together), keeping the members
            (``stall_cap_reached_bool``). ``None`` samples them all (v0.7.0, R6).
        orientation_centers: Atoms whose signed volume over their three lowest-index seed
            neighbours must keep the seed's sign, else ``orientation_mismatch`` (v0.7.0, R24). A
            centre with ``|V|`` below ``ORIENTATION_EPSILON_ANGSTROM3`` (0.5 A^3, strict) is
            ambiguous: the member is excluded ``orientation_ambiguous:<centre>=<|V|>`` before
            any sign comparison, and a seed inside the band fails ``seed:orientation_ambiguous``
            (v0.10.4, slice 14).
        seed_checks: Check geometries against the template's bonds (v0.7.0, R35): a sample whose
            start clashes is excluded ``seed_clash`` before any engine call, and a bond made or
            broken outside the forming bonds excludes a sample ``bond_changed:pre_relax`` or
            ``bond_changed:ts`` (the seed fails ``seed:bond_changed:ts``). Each carries its
            detail. ``False`` is v0.6.0 behaviour. Not part of any stage key. Here and in the
            ``connectivity_changed`` check, a structure that differs only by relabelled
            hydrogens is accepted (``same_chemistry``, v0.10.0); an accepted sample's
            coordinates are relabelled before its face, orientation and RMSDs, and the member or
            merge records ``identity_rule`` and ``h_relabel``.

    Returns:
        The ensemble.

    Raises:
        ValueError: ``pre_relax_budget_s`` is not ``None`` and not a finite number above zero,
            ``max_pre_relax_timeouts`` is below 1, or an orientation centre is out of range or has
            fewer than three neighbours.
        eta_rxncat.optimize.OptimizerInputError: Bad optimizer options or forming bonds.
        eta_rxncat.optimize.OptimizerWorkerDiedError: The geomeTRIC worker ended without an
            answer; nothing is cached for that sample.
        eta_rxncat.optimize.OptimizerWorkerError: geomeTRIC raised anything else in the worker.
        eta_rxncat.thermo.TSValidationInputError: A validator input that cannot be judged.
        eta_rxncat.engines.EngineUnavailableError: A host problem; never cached. Under
            ``sampler: crest``, a missing or wrong CREST binary or a tmpfs temporary root
            (``CrestUnavailableError``); a CREST search that runs and fails is the ensemble's
            ``seed:crest_failed:<code>`` and never falls back.
        eta_rxncat.engines.EngineInputError: A bad engine input; never cached.
        eta_rxncat.mapping.MappingError: An empty, duplicated or out-of-range core.
        eta_rxncat.conformers.ConformerInputError: A fragment without an anchor (ETKDG path). The
            dedup has no automorphism cap and no ``dedup_capped`` outcome (ADR-0098): it pairs
            atoms by the graph and compares nothing below two structures.
        eta_rxncat.conformers.OpenconfError: A host or option problem of openconf
            (``openconf_version_mismatch``, ``openconf_torsion_supplement_mismatch``, a bad seed
            or ``max_out``). A metal seed's search failure fails the ensemble
            ``openconf_failed:<code>``.
    """
    return run_ts_ensemble_detailed(
        seed,
        recipe,
        store,
        optimizer=optimizer,
        core_indices=core_indices,
        pathway=pathway,
        reactant_key=reactant_key,
        options=options,
        member_gates=member_gates,
        pre_relax_budget_s=pre_relax_budget_s,
        expected_face=expected_face,
        max_pre_relax_timeouts=max_pre_relax_timeouts,
        orientation_centers=orientation_centers,
        seed_checks=seed_checks,
    ).ensemble


__all__ = [
    "PRE_RELAX_BUDGET_S",
    "PRE_RELAX_OPTIONS",
    "SEED_CLASH_FACTOR",
    "STALL_REASON",
    "PreRelaxStall",
    "SampleKeys",
    "TSEnsembleRun",
    "bond_changes",
    "find_clash",
    "run_ts_ensemble",
    "run_ts_ensemble_detailed",
]
