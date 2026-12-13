"""The transition-state runner: search, frequency, validation, TS thermochemistry (v0.5.0).

Mission §5 "TS runner". ``run_transition_state`` caches the P-RFO search under the ``ts_opt``
stage kind (ADR-0038) and the final Hessian under ``frequency`` with the species runner's key rule,
failures included as completed rows carrying ``failed_reason`` (v0.3.0 R50). A TS never enters
the species runner's minimum path (R13, N3): this module calls none of ``run_species``,
``check_ground_state``, ``_frequency_and_thermo``, ``_push`` or ``_dedup_after_push``.
Connectivity is reported, never gated (R3, N7).

The search's step geometries (v0.7.0, R33) are recorded by an engine wrapper around the counted
engine, so ``optimize/prfo.py``, whose bytes key the ``ts_opt`` stage, is unchanged.
"""

import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import Any

import numpy as np

from eta_rxncat.core import (
    EngineIdentity,
    LastFrameIdentity,
    MolecularState,
    OptimizationFrame,
    PotentialResult,
    StageConfig,
    ThermoAnalysisOptions,
    ThermoConfig,
    TransitionStateRecord,
    TSSearchResult,
    TSValidation,
    TSValidationOptions,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import Engine, EngineRuntimeError, RawResult, ScfConvergenceError
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import PRFOOptimizer, TransitionStateOptimizer, TSSearchFailedError
from eta_rxncat.optimize.prfo_bond_motion import BondMotionPRFOOptimizer
from eta_rxncat.orchestrator.counting import CountingEngine
from eta_rxncat.orchestrator.species import (
    StageMetrics,
    _frames_entry,
    _with_kind,
    build_engine,
)
from eta_rxncat.orchestrator.topology_audit import forming_distance_bounds, identity_check
from eta_rxncat.store import (
    ArtifactStatus,
    ArtifactStore,
    StageKey,
    build_stage_key,
    geometry_payload,
)
from eta_rxncat.thermo import ts_thermochemistry, validate_transition_state

TS_STAGE_KINDS = ("ts_opt", "frequency")
"""The stage kinds a TS run caches, in visit order."""


@dataclass(frozen=True)
class TSSpec:
    """One transition state to search for.

    Attributes:
        ts_id: Identifier of the TS (a TS record has no SMILES, R1).
        start: The start geometry, with the active core in ``active_atom_indices``.
        forming_bonds: Pairs of atoms whose bond forms or breaks.
        reference: A reference TS for the reported connectivity, if any.
        reference_map: Start index -> reference index; ``None`` means the identity.
        breaking_bonds: Pairs of atoms whose bond breaks (v0.10.4). Read by the structure identity
            rule, by the TS face and the frozen atoms (v0.10.6, ADR-0107) and by G-E (ADR-0103)
            where a template opts in; without that opt-in the search, the overlap and the
            validator never see it. Keyed in the ``ts_opt`` stage while non-empty.
        allowed_h_moves: Declared ``[H, X, Y]`` triples (v0.10.4) the identity rule accepts. Not
            keyed: it changes a verdict, not a computed value.
    """

    ts_id: str
    start: MolecularState
    forming_bonds: tuple[tuple[int, int], ...]
    reference: MolecularState | None = None
    reference_map: tuple[int, ...] | None = None
    breaking_bonds: tuple[tuple[int, int], ...] = ()
    allowed_h_moves: tuple[tuple[int, int, int], ...] = ()

    def __post_init__(self) -> None:
        """Refuse a reference map that does not cover every start atom."""
        if self.reference_map is not None and len(self.reference_map) != len(self.start.symbols):
            raise ValueError(
                f"reference_map has {len(self.reference_map)} entries for "
                f"{len(self.start.symbols)} atoms"
            )


@dataclass(frozen=True)
class TSRecipe:
    """How to run a TS: engine, TS optimizer and the validator and thermochemistry settings.

    Attributes:
        name: Recipe name.
        engine_stage: The engine's stage (its options key every stage).
        ts_optimizer: The TS search.
        ts_options: Requested TS-optimizer options (keyed as given, resolved).
        thermo_config: Thermochemistry settings.
        analysis: Normal-mode and symmetry tolerances.
        validation_options: The validator's thresholds.
        engine_runtime: Engine runtime arguments (never keyed).
        min_bond_motion_score: G-E's least per-bond score (v0.10.5, ADR-0103), set only by
            ``with_bond_motion``; the validator then judges the spec's breaking bonds too. Never
            keyed.
    """

    name: str
    engine_stage: StageConfig
    ts_optimizer: TransitionStateOptimizer
    ts_options: Mapping[str, ScalarValue] = field(default_factory=dict)
    thermo_config: ThermoConfig = field(default_factory=ThermoConfig)
    analysis: ThermoAnalysisOptions = field(default_factory=ThermoAnalysisOptions)
    validation_options: TSValidationOptions = field(default_factory=TSValidationOptions)
    engine_runtime: Mapping[str, Any] = field(default_factory=dict)
    min_bond_motion_score: float | None = None


def with_forming_window(recipe: TSRecipe, window: tuple[float, float] | None) -> TSRecipe:
    """Return ``recipe`` validating with ``window`` as its forming-distance window (R24).

    ``None`` returns ``recipe`` itself. The window replaces the validator's default one, so an
    element-pair table entry still wins for its pair (``forming_window_for``). It keys no stage:
    cached searches and Hessians are judged again with it.
    """
    if window is None:
        return recipe
    options = TSValidationOptions.model_validate(
        {
            **recipe.validation_options.model_dump(),
            "forming_distance_min_angstrom": window[0],
            "forming_distance_max_angstrom": window[1],
        }
    )
    return replace(recipe, validation_options=options)


def with_min_overlap(recipe: TSRecipe, threshold: float | None) -> TSRecipe:
    """Return ``recipe`` validating with ``threshold`` as its least forming-stretch overlap.

    ``None`` returns ``recipe`` itself. The UMA identity check and the GFN2 core gate both read
    it from the validation's options (ADR-0094). Like the window, it keys no stage.
    """
    if threshold is None:
        return recipe
    options = TSValidationOptions.model_validate(
        {**recipe.validation_options.model_dump(), "min_forming_stretch_overlap": threshold}
    )
    return replace(recipe, validation_options=options)


def with_bond_motion(
    recipe: TSRecipe, breaking_bonds: Sequence[tuple[int, int]], min_score: float | None
) -> TSRecipe:
    """Return ``recipe`` with G-E on (v0.10.5, ADR-0103), or ``recipe`` itself at ``None``.

    The binder sets ``min_score`` only for a template that declares ``breaking_bonds`` and both
    per-TS values. G-E swaps the base P-RFO for ``BondMotionPRFOOptimizer`` (same identity; the
    switch keys ``ts_opt`` through its ``stage_key_options``) and has the validator judge the
    declared bonds against ``min_score``, which keys nothing.

    Raises:
        ValueError: ``min_score`` without breaking bonds, or a recipe whose TS search is not the
            base P-RFO (no other search has a G-E pick).
    """
    if min_score is None:
        return recipe
    if not breaking_bonds:
        raise ValueError("G-E needs breaking bonds")
    if type(recipe.ts_optimizer) is not PRFOOptimizer:
        raise ValueError(f"G-E needs the base P-RFO, not {type(recipe.ts_optimizer).__name__}")
    return replace(
        recipe,
        ts_optimizer=BondMotionPRFOOptimizer(breaking_bonds),
        min_bond_motion_score=min_score,
    )


def overlap_record(validation: TSValidation) -> dict[str, Any]:
    """The overlap fields of a TS member's record; none under the default threshold.

    A G-E validation (v0.10.5) adds its ``bond_motion`` measures.
    """
    threshold = validation.options.min_forming_stretch_overlap
    default = TSValidationOptions.model_fields["min_forming_stretch_overlap"].default
    if threshold == default and validation.bond_motion is None:
        return {}
    record: dict[str, Any] = {
        "min_forming_stretch_overlap": threshold,
        "forming_stretch_overlap": validation.forming_stretch_overlap,
        "max_non_reaction_overlap": validation.max_non_reaction_overlap,
    }
    if validation.bond_motion is not None:
        record["bond_motion"] = validation.bond_motion
    return record


@dataclass(frozen=True)
class TSRunResult:
    """The result of ``run_transition_state``; check ``failed_reason`` first (R50).

    Attributes:
        ts_id: The TS identifier.
        record: The TS record (search, validation, thermochemistry), if the mode count passed.
        search: The converged search, if any.
        validation: The validator's verdict, if the frequency stage completed.
        failed_reason: Why no record exists, or ``None``.
        connectivity_equal_bool: Perceived bonds equal the reference's (mapped); ``None``
            without a reference or a final geometry. Reported only.
        metrics: Per stage kind (``ts_opt``, ``frequency``).
        keys: The stage key per kind.
        last_frame_identity: A failed search's last stored frame against the start's chemistry
            (v0.10.4, RT-03); recorded only, never read by a gate. ``None`` when the search
            stored no frame, and not part of ``as_payload``.
    """

    ts_id: str
    record: TransitionStateRecord | None
    search: TSSearchResult | None
    validation: TSValidation | None
    failed_reason: str | None
    connectivity_equal_bool: bool | None
    metrics: dict[str, StageMetrics]
    keys: dict[str, str]
    last_frame_identity: LastFrameIdentity | None = None

    def as_payload(self) -> dict[str, Any]:
        """Return a JSON-ready mapping; ``search.history`` is included but never compared (N11)."""
        return {
            "ts_id": self.ts_id,
            "failed_reason": self.failed_reason,
            "connectivity_equal_bool": self.connectivity_equal_bool,
            "search": None if self.search is None else self.search.model_dump(mode="json"),
            "validation": (
                None if self.validation is None else self.validation.model_dump(mode="json")
            ),
            "thermo": (None if self.record is None else self.record.thermo.model_dump(mode="json")),
            "degeneracy": None if self.record is None else self.record.degeneracy,
            "keys": dict(sorted(self.keys.items())),
            "metrics": {
                kind: {
                    "wall_time_s": m.wall_time_s,
                    "engine_calls": m.engine_calls,
                    "cache_hits": m.cache_hits,
                    "rows_created": m.rows_created,
                }
                for kind, m in self.metrics.items()
            },
        }


def _sorted_pairs(pairs: Sequence[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return the pairs as sorted ``(min, max)`` tuples."""
    return sorted((min(i, j), max(i, j)) for i, j in pairs)


def _runtime_failure(exc: EngineRuntimeError) -> dict[str, str]:
    """Return the cached payload of an engine crash (mission R3): a completed failure row."""
    return {
        "failed_reason": "engine_error",
        "message": str(exc),
        "error_type": type(exc).__name__,
    }


class _StepRecordError(RuntimeError):
    """The recorded evaluations do not map one to one onto the search's steps.

    A code fault (the TS optimizer's call order differs from the one this mapping relies on): it
    is never caught here and never cached.
    """


class _RecordingEngine(Engine):
    """Delegate to ``engine`` and keep each ``hessian=False`` evaluation as a frame, in order.

    P-RFO evaluates ``hessian=False`` exactly once per iteration, at the trial point it then
    appends to its history, so ``frames[k]`` is the geometry of ``history[k]`` (mission R33).
    """

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self.frames: list[OptimizationFrame] = []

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
        if not hessian and result.forces_hartree_per_bohr is not None:
            gradient = np.asarray(result.forces_hartree_per_bohr, dtype=np.float64)
            self.frames.append(
                OptimizationFrame(
                    coordinates_angstrom=state.coordinates,
                    energy_hartree=result.energy_hartree,
                    max_gradient_hartree_per_bohr=float(np.max(np.abs(gradient))),
                    ladder_step=None,
                )
            )
        return result

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raise NotImplementedError("_RecordingEngine delegates evaluate; _evaluate is never used")

    def __getattr__(self, name: str) -> Any:
        return getattr(self._engine, name)


def _with_step_coordinates(
    search: TSSearchResult, frames: Sequence[OptimizationFrame]
) -> TSSearchResult:
    """Return ``search`` with each history step's geometry filled from ``frames``.

    Raises:
        _StepRecordError: The counts differ, or a step's energy or largest gradient component is
            not exactly that of its frame.
    """
    if len(frames) != len(search.history):
        raise _StepRecordError(
            f"{len(frames)} recorded evaluations for {len(search.history)} search steps"
        )
    history = []
    for k, (step, frame) in enumerate(zip(search.history, frames, strict=True)):
        if (
            frame.energy_hartree != step.energy_hartree
            or frame.max_gradient_hartree_per_bohr != step.max_gradient_hartree_per_bohr
        ):
            raise _StepRecordError(f"recorded evaluation {k} is not search step {k}'s")
        history.append(step.model_copy(update={"coordinates_angstrom": frame.coordinates_angstrom}))
    return search.model_copy(update={"history": history})


class _TSRun:
    """One TS run: counted engine, store, metrics and keys."""

    def __init__(self, spec: TSSpec, recipe: TSRecipe, store: ArtifactStore) -> None:
        self.spec = spec
        self.recipe = recipe
        self.store = store
        self.engine = CountingEngine(build_engine(recipe.engine_stage, recipe.engine_runtime))
        self.metrics = {kind: StageMetrics() for kind in TS_STAGE_KINDS}
        self.keys: dict[str, str] = {}
        self.pairs = _sorted_pairs(spec.forming_bonds)
        self.breaking = _sorted_pairs(spec.breaking_bonds)
        self.failed_frame: list[list[float]] | None = None
        """The last stored frame of a failed search, fresh or cached (``last_frame_identity``)."""

    def _note_last_frame(self, frames: Sequence[OptimizationFrame]) -> None:
        if frames:
            self.failed_frame = frames[-1].coordinates_angstrom

    def last_frame_identity(self) -> LastFrameIdentity | None:
        """The identity of the failed search's last frame against the start (RT-03)."""
        if self.failed_frame is None:
            return None
        start = self.spec.start
        verdict = identity_check(
            start.symbols,
            perceive_bonds(start),
            perceive_bonds(start.model_copy(update={"coordinates": self.failed_frame})),
            reference_xyz=start.coordinates,
            found_xyz=self.failed_frame,
            forming=self.pairs,
            breaking=self.breaking,
            allowed_h_moves=self.spec.allowed_h_moves,
            protected={a for p in self.pairs for a in p} | set(start.active_atom_indices),
            forming_max=forming_distance_bounds(
                start.symbols, self.pairs, self.recipe.validation_options
            ),
        )
        return LastFrameIdentity(reason=verdict.reason, h_moved=list(verdict.h_moved))

    def _lookup(self, kind: str, key: StageKey) -> dict[str, Any] | None:
        self.keys[kind] = key.key
        payload = self.store.get(key)
        if payload is not None:
            self.metrics[kind].cache_hits += 1
        return payload

    def _save(self, kind: str, key: StageKey, payload: Mapping[str, Any]) -> None:
        self.store.put(key, ArtifactStatus.COMPLETED, payload)
        self.metrics[kind].rows_created += 1

    def ts_stage(self) -> StageConfig:
        """The ``ts_opt`` key stage: engine options plus resolved ``opt.`` TS options."""
        optimizer = self.recipe.ts_optimizer
        resolved = optimizer.resolved_options(self.recipe.ts_options)
        identity = optimizer.identity
        options: dict[str, ScalarValue] = dict(self.engine.stage.options)
        options.update({f"opt.{k}": v for k, v in resolved.items()})
        options["opt.name"] = identity.name
        options["opt.version"] = identity.version
        options["opt.forming_bonds"] = ";".join(f"{i}-{j}" for i, j in self.pairs)
        if self.breaking:  # keyed only when declared, so every cached shipped key is unchanged
            options["opt.breaking_bonds"] = ";".join(f"{i}-{j}" for i, j in self.breaking)
        options.update(optimizer.stage_key_options)  # empty for every shipped optimizer (slice 15)
        return _with_kind(self.engine.stage, "ts_opt", options)

    def search(self) -> TSSearchResult | str:
        """Return the cached or new search, or a failure reason."""
        key = build_stage_key(self.spec.start, self.ts_stage(), self.engine.identity)
        with _Timed(self, "ts_opt"):
            payload = self._lookup("ts_opt", key)
            if payload is not None and "failed_reason" in payload:
                frames = payload.get("frames")
                if frames:
                    self.failed_frame = frames[-1]["coordinates_angstrom"]
                return str(payload["failed_reason"])
            if payload is not None:
                return TSSearchResult.model_validate(payload)
            recorder = _RecordingEngine(self.engine)
            try:
                result = self.recipe.ts_optimizer.find_saddle(
                    self.spec.start,
                    recorder,
                    forming_bonds=self.pairs,
                    options=self.recipe.ts_options,
                )
            except TSSearchFailedError as exc:
                reason = f"ts_search_failed:{exc.reason}"
                failure = {"failed_reason": reason, "message": str(exc)}
                self._save("ts_opt", key, {**failure, **_frames_entry(recorder.frames)})
                self._note_last_frame(recorder.frames)
                return reason
            except ScfConvergenceError as exc:
                failure = {"failed_reason": "scf_convergence", "message": str(exc)}
                self._save("ts_opt", key, {**failure, **_frames_entry(recorder.frames)})
                self._note_last_frame(recorder.frames)
                return "scf_convergence"
            except EngineRuntimeError as exc:
                self._note_last_frame(recorder.frames)
                payload = {**_runtime_failure(exc), **_frames_entry(recorder.frames)}
                self._save("ts_opt", key, payload)
                return "engine_error"
            result = _with_step_coordinates(result, recorder.frames)
            self._save("ts_opt", key, result.model_dump(mode="json"))
        return result

    def frequency(self, state: MolecularState) -> tuple[float, list[list[float]]] | str:
        """Return (energy, Hessian) at ``state`` with the species runner's key and payload."""
        stage = _with_kind(self.engine.stage, "frequency", self.engine.stage.options)
        key = build_stage_key(state, stage, self.engine.identity)
        with _Timed(self, "frequency"):
            payload = self._lookup("frequency", key)
            if payload is not None and "failed_reason" in payload:
                return str(payload["failed_reason"])
            if payload is not None:
                return float(payload["energy_hartree"]), payload["hessian_hartree_per_bohr2"]
            try:
                result = self.engine.evaluate(state, forces=False, hessian=True)
            except ScfConvergenceError as exc:
                failure = {"failed_reason": "scf_convergence", "message": str(exc)}
                self._save("frequency", key, failure)
                return "scf_convergence"
            except EngineRuntimeError as exc:
                self._save("frequency", key, _runtime_failure(exc))
                return "engine_error"
            hessian = result.hessian_hartree_per_bohr2
            if hessian is None:
                raise TypeError("engine.evaluate(hessian=True) returned no Hessian")
            matrix = [list(row) for row in hessian]
            self._save(
                "frequency",
                key,
                {
                    "energy_hartree": result.energy_hartree,
                    "hessian_hartree_per_bohr2": matrix,
                    "hessian_method": result.hessian_method,
                    "geometry": geometry_payload(state),
                },
            )
        return result.energy_hartree, matrix

    def connectivity(self, bonds: Sequence[tuple[int, int]]) -> bool | None:
        """Return whether ``bonds`` (mapped to the reference) equal the reference's bonds."""
        reference = self.spec.reference
        if reference is None:
            return None
        mapping = self.spec.reference_map or tuple(range(len(self.spec.start.symbols)))
        mapped = _sorted_pairs([(mapping[i], mapping[j]) for i, j in bonds])
        return mapped == _sorted_pairs(perceive_bonds(reference))

    def result(self, **fields: Any) -> TSRunResult:
        values: dict[str, Any] = {
            "record": None,
            "search": None,
            "validation": None,
            "failed_reason": None,
            "connectivity_equal_bool": None,
        }
        values.update(fields)
        return TSRunResult(
            ts_id=self.spec.ts_id, metrics=self.metrics, keys=dict(self.keys), **values
        )


class _Timed:
    """Context manager adding wall time and counted engine calls to a TS stage's metrics."""

    def __init__(self, run: _TSRun, kind: str) -> None:
        self.run = run
        self.kind = kind

    def __enter__(self) -> None:
        self.run.engine.kind = self.kind
        self.start = time.perf_counter()
        self.calls = self.run.engine.total

    def __exit__(self, *exc: object) -> None:
        metrics = self.run.metrics[self.kind]
        metrics.wall_time_s += time.perf_counter() - self.start
        metrics.engine_calls += self.run.engine.total - self.calls


def run_transition_state(spec: TSSpec, recipe: TSRecipe, store: ArtifactStore) -> TSRunResult:
    """Search, compute the final Hessian, validate and run TS thermochemistry, caching each stage.

    Steps (mission §5 "TS runner"): ``ts_opt`` (P-RFO search, keyed by the start geometry, the
    engine stage, every resolved TS option, the optimizer identity and the sorted forming bonds);
    ``frequency`` at the final geometry (the species runner's key and payload); bonds perceived
    from the final geometry; ``validate_transition_state``; and, if the mode count passed,
    ``ts_thermochemistry`` and a ``TransitionStateRecord``. Otherwise ``failed_reason`` is
    ``ts_validation_failed`` and the validation is kept.

    Raises:
        eta_rxncat.optimize.OptimizerInputError: Bad TS options or forming bonds.
        eta_rxncat.thermo.TSValidationInputError: A validator input that cannot be judged.
        eta_rxncat.engines.EngineUnavailableError: The engine cannot run on this host; never
            cached.
        eta_rxncat.engines.EngineInputError: The engine refuses the input; never cached.

    An ``EngineRuntimeError`` (the engine crashed) and an SCF failure do not raise: each is cached
    as a completed row and returned as ``failed_reason`` ``"engine_error"`` or
    ``"scf_convergence"`` (mission R3).
    """
    run = _TSRun(spec, recipe, store)
    search = run.search()
    if isinstance(search, str):
        return run.result(failed_reason=search, last_frame_identity=run.last_frame_identity())
    state = search.final_state
    bonds = perceive_bonds(state)
    connectivity = run.connectivity(bonds)
    frequency = run.frequency(state)
    if isinstance(frequency, str):
        return run.result(
            search=search, failed_reason=frequency, connectivity_equal_bool=connectivity
        )
    energy, hessian = frequency
    validation = validate_transition_state(
        state,
        hessian,
        forming_bonds=run.pairs,
        options=recipe.validation_options,
        analysis=recipe.analysis,
        breaking_bonds=run.breaking,
        min_bond_motion_score=recipe.min_bond_motion_score,
    )
    if not validation.mode_count_passed_bool:
        return run.result(
            search=search,
            validation=validation,
            failed_reason="ts_validation_failed",
            connectivity_equal_bool=connectivity,
        )
    thermo = ts_thermochemistry(
        state,
        hessian,
        energy,
        validation=validation,
        bonds=bonds,
        energy_source="optimization",
        config=recipe.thermo_config,
        analysis=recipe.analysis,
    )
    record = TransitionStateRecord(
        ts_id=spec.ts_id,
        state=state,
        search=search,
        validation=validation,
        thermo=thermo,
        degeneracy=1,
    )
    return run.result(
        record=record, search=search, validation=validation, connectivity_equal_bool=connectivity
    )
