"""The scheduler on a toy graph with a fake engine (v0.8.0, slice 08): order, gates, fallbacks.

TS nodes run on the TS1a_n stub surface of ``test_ts_ensemble`` (a scripted P-RFO and pre-relax);
species nodes are water on RDKit UFF through the same fake engine, minimised by geomeTRIC. The
engine goes in through the private factory seam; the two optimizer builders are patched.
"""

import dataclasses
import gc
import sqlite3
import weakref
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, ClassVar

import pytest
from orchestrator_helpers import UFF, water_state
from test_ts_ensemble import CORE, DE_KCAL, FORMING, SEED_STATE, TagEngine, TagRelax, TagTS, tag_of

import eta_rxncat.orchestrator.run_plan as run_plan_module
import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.core import (
    EnergeticSpanResult,
    EngineIdentity,
    FrozenAtoms,
    MolecularState,
    OptimizationResult,
    RunPlan,
    SchedulerRun,
    StageConfig,
)
from eta_rxncat.engines import EngineUnavailableError, RawResult, RDKitFFEngine
from eta_rxncat.engines.base import EngineKeying
from eta_rxncat.optimize import GeometricOptimizer, OptimizerWorkerDiedError
from eta_rxncat.orchestrator._runlock import acquire
from eta_rxncat.orchestrator.energetic_span import analyze_cycle as module_analyze
from eta_rxncat.orchestrator.refine import RefinementOutcome
from eta_rxncat.orchestrator.run_plan import bind_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection, run_plan
from eta_rxncat.store import ArtifactStore


class SurfaceEngine(TagEngine):
    """The TS1a_n stub surface for 18 atoms, RDKit UFF otherwise; counts its constructions."""

    built: ClassVar[int] = 0
    evaluations: ClassVar[int] = 0
    alive: ClassVar[list[Any]] = []

    def __init__(self, stage: StageConfig, **runtime: Any) -> None:
        """Count the construction and keep a weak reference."""
        super().__init__(stage, **runtime)
        type(self).built += 1
        type(self).alive.append(weakref.ref(self))

    @classmethod
    def keying(cls, stage: StageConfig, **runtime: Any) -> EngineKeying:
        """The resolved stage and the fixed fake identity."""
        identity = EngineIdentity(name="xtb_subprocess", version="fake-1")
        return EngineKeying(cls._base_stage(stage, runtime), identity)

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        type(self).evaluations += 1
        if len(state.symbols) == len(SEED_STATE.symbols):
            return super()._evaluate(state, forces=forces, hessian=hessian)
        return RDKitFFEngine(UFF)._evaluate(state, forces=forces, hessian=hessian)


class HybridMinimizer(GeometricOptimizer):
    """geomeTRIC for small species; on the stub surface a pre-relax that keeps the tag."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> OptimizationResult:
        """Dispatch on the atom count."""
        if len(state.symbols) != len(SEED_STATE.symbols):
            return super().minimize(state, engine, **kwargs)
        tag = tag_of(state)
        return TagRelax([tag]).minimize(state, engine, **kwargs)


def factory(stage: StageConfig) -> type[SurfaceEngine]:
    """The private seam: every stage runs on ``SurfaceEngine``."""
    return SurfaceEngine


@pytest.fixture(autouse=True)
def stubs(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scripted optimizers, an idle host and fresh engine counters."""
    monkeypatch.setattr(module, "_ts_optimizer", lambda level: TagTS())
    monkeypatch.setattr(module, "_minimizer", lambda level: HybridMinimizer())
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    # a pathway 4 kcal/mol above the seed's, past the toy rule's 1.5, on the seed's own shape
    monkeypatch.setitem(DE_KCAL, "costly", 4.0)
    monkeypatch.setattr(SurfaceEngine, "built", 0)
    monkeypatch.setattr(SurfaceEngine, "evaluations", 0)
    monkeypatch.setattr(SurfaceEngine, "alive", [])


# --- The toy plan ----------------------------------------------------------------------------


def ts_start(shift: int, tag: str) -> MolecularState:
    """TS1a_n moved ``shift`` mA (a distinct cache key) carrying a script ``tag``."""
    coords = [[x + 1.0e-3 * shift, y, z] for x, y, z in SEED_STATE.coordinates]
    return SEED_STATE.model_copy(update={"coordinates": coords, "metadata": {"tag": tag}})


def template(template_id: str, state: MolecularState, rank: int = 1) -> dict[str, Any]:
    """A one-species template."""
    return {"id": template_id, "rank": rank, "components": [{"state": state, "count": 1}]}


def level(level_id: str, **extra: Any) -> dict[str, Any]:
    """A geomeTRIC level on the fake engine; ``accuracy`` tells two levels apart."""
    stage = {"kind": "geometry_opt", "engine": "xtb_subprocess", "method": "gfn2"}
    if level_id != "low":
        stage["options"] = {"accuracy": 0.5}
    return {"id": level_id, "engine_stage": stage, "optimizer": "geometric", **extra}


def toy_plan(
    *,
    endo: Sequence[str] = ("seed",),
    exo: Sequence[str] = ("costly",),
    **overrides: Any,
) -> RunPlan:
    """One reactant, competing TS pathways in tier 1, one product per pathway in tier 2.

    ``endo`` and ``exo`` are the script tags of each TS node's ranked templates.
    """

    def species_node(
        node_id: str, kind: str, priority: int, pathway: str | None = None
    ) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": node_id,
            "label": node_id,
            "kind": kind,
            "priority": priority,
            "templates": [template("t1", water_state())],
        }
        if pathway:
            data["pathway"] = pathway
        return data

    nodes = [species_node("R", "reactant", 1)]
    bindings = []
    for node_id, pathway, tags, offset in (("TSn", "endo", endo, 0), ("TSx", "exo", exo, 10)):
        templates = [
            template(f"{node_id}{k}", ts_start(offset + k, tag), k) for k, tag in enumerate(tags, 1)
        ]
        nodes.append(
            {
                "id": node_id,
                "label": node_id,
                "kind": "transition_state",
                "priority": 1,
                "pathway": pathway,
                "templates": templates,
            }
        )
        bindings.append(
            {
                "node_id": node_id,
                "templates": [
                    {
                        "template_id": t["id"],
                        "forming_bonds": [list(p) for p in FORMING],
                        "constrained_core": CORE,
                    }
                    for t in templates
                ],
                "reactant_node_ids": ["R"],
            }
        )
    nodes.append(species_node("Dn", "product", 2, "endo"))
    nodes.append(species_node("Dx", "product", 2, "exo"))
    data: dict[str, Any] = {
        "schema_version": 1,
        "graph": {
            "schema_version": 1,
            "name": "toy",
            "nodes": nodes,
            "pruning_rules": [{"id": "inert", "description": "untyped"}],
            "pathway_pruning_rules": [
                {
                    "id": "gap",
                    "metric": "ddG_dagger_kcal_mol",
                    "pathways": ["endo", "exo"],
                    "threshold_kcal_mol": 1.5,
                    "prune": "minor_pathway_priority_ge_2",
                }
            ],
        },
        "levels": [level("low"), level("mid"), level("high")],
        "opt_level_ids": ["low"],
        "species": [
            {
                "node_id": node_id,
                "template_id": "t1",
                "component_index": 0,
                "smiles": "O",
                "conformer_options": {"n_embed": 1},
            }
            for node_id in ("R", "Dn", "Dx")
        ],
        "ts": bindings,
        "ensemble_options": {"n_perturb": 2, "max_research": 2},
        "selectivity_kind": "de",
    }
    data.update(overrides)
    return RunPlan.model_validate(data)


def etkdg_plan(plan: RunPlan) -> RunPlan:
    """``plan`` with every sampler on ``etkdg``, for pins taken before v0.10.0."""
    data = plan.model_dump(mode="json")
    for binding in data["species"]:
        binding["conformer_options"]["sampler"] = "etkdg"
    data["ensemble_options"]["sampler"] = "etkdg"
    return RunPlan.model_validate(data)


def freeze_core_only(monkeypatch: pytest.MonkeyPatch) -> None:
    """Freeze only the constrained core, as before v0.10.0, for pins taken then.

    v0.10.0 also freezes the face closure (R2), which moves the ``constrained_preopt`` keys of the
    toy TS templates; no plan option restores the old set (mission US-6).
    """

    def core_only(
        n_atoms: int, forming: Any, core: Any, selectivity: Any, bonds: Any, breaking: Any
    ) -> Any:
        indices = sorted(set(core))
        return FrozenAtoms(indices=indices, reasons={i: ["active"] for i in indices})

    monkeypatch.setattr(run_plan_module, "frozen_atoms", core_only)


def run(plan: RunPlan, path: Path) -> SchedulerRun:
    """Run ``plan`` on the fake engine."""
    return run_plan(plan, path, _engine_factory=factory)


def brief(record: SchedulerRun) -> list[tuple[str, str]]:
    """The task list as ``(task id, status)``; stage keys are left out."""
    return [(t.task_id, t.status) for t in record.tasks]


def store_rows(path: Path) -> list[tuple[str, str, str, bytes]]:
    """Every row as ``(key, kind, status, payload)``, with wall times removed from the payload."""
    with sqlite3.connect(path) as conn:
        rows = conn.execute(
            "SELECT key, stage_kind, status, payload_json FROM stage_artifacts ORDER BY key"
        ).fetchall()
    out = []
    for key, kind, status, payload in rows:
        data = __import__("json").loads(payload)
        data.pop("wall_time_s", None)
        out.append((key, kind, status, canonical_json(data)))
    return out


# --- Order, gate and record ------------------------------------------------------------------


def species_tasks(prefix: str, status: str) -> list[tuple[str, str]]:
    """The three species stages of one task prefix."""
    return [
        (f"{prefix}:t1:0:{kind}", status)
        for kind in ("conformer_search", "geometry_opt", "frequency")
    ]


def ts_tasks(prefix: str, template_id: str, status: str = "computed") -> list[tuple[str, str]]:
    """The TS stages of one chosen template."""
    return [
        (f"{prefix}:{template_id}:0:{kind}", status)
        for kind in ("ts_opt", "frequency", "constrained_preopt")
    ]


GOLDEN = [
    *species_tasks("A:1:0:low:R", "computed"),
    *ts_tasks("A:1:0:low:TSn", "TSn1"),
    *ts_tasks("A:1:0:low:TSx", "TSx1"),
    *species_tasks("A:2:0:low:Dn", "cached"),
]


def test_golden_tasks(tmp_path: Path) -> None:
    """Tier 1 runs R, TSn, TSx by id; the gate prunes Dx; only Dn runs in tier 2."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert brief(record) == GOLDEN
    (decision,) = record.pruning
    assert decision.pruned_node_ids == ["Dx"]
    assert record.selectivity is not None
    assert record.selectivity.major_pathway == "endo"
    assert record.selectivity.pruning == decision
    pruned = record.nodes["Dx"]
    assert (pruned.status, pruned.reason_code) == ("pruned", "pruned_by:gap")
    assert not [t for t in record.tasks if t.node_id == "Dx"]
    assert {n: r.status for n, r in record.nodes.items() if n != "Dx"} == {
        n: "computed" for n in ("R", "TSn", "TSx", "Dn")
    }
    assert record.inert_pruning_rule_ids == ["inert"]
    assert record.cycles == {}


def test_each_tasks_engine_calls_sum_to_the_engine_total(tmp_path: Path) -> None:
    """Calls are attributed to stages and none is lost; rows equal the store's."""
    path = tmp_path / "s.sqlite"
    record = run(toy_plan(), path)
    assert sum(t.engine_calls for t in record.tasks) == SurfaceEngine.evaluations > 0
    assert sum(t.rows_created for t in record.tasks) == len(store_rows(path))


def test_an_all_hit_rerun_makes_nothing_and_builds_nothing(tmp_path: Path) -> None:
    """The rerun: 0 rows, 0 calls, 0 engines; the projection is byte-equal."""
    path = tmp_path / "s.sqlite"
    first = run(toy_plan(), path)
    built, calls, rows = SurfaceEngine.built, SurfaceEngine.evaluations, store_rows(path)
    second = run(toy_plan(), path)
    assert (SurfaceEngine.built, SurfaceEngine.evaluations) == (built, calls)
    assert store_rows(path) == rows
    assert {t.status for t in second.tasks} == {"cached"}
    assert all(t.engine_calls == t.rows_created == 0 for t in second.tasks)
    assert canonical_json(result_projection(second)) == canonical_json(result_projection(first))
    assert second.plan_sha256 == first.plan_sha256


def test_projection(tmp_path: Path) -> None:
    """The projection keeps R28's parts, maps computed/cached to done and drops the counters."""
    record = run(toy_plan(), tmp_path / "s.sqlite")
    projection = result_projection(record)
    assert sorted(projection) == ["cycles", "nodes", "pruning", "selectivity", "tasks"]
    assert {t["status"] for t in projection["tasks"]} == {"done"}
    assert sorted(projection["tasks"][0]) == sorted(
        [
            "task_id",
            "phase",
            "node_id",
            "template_id",
            "level_id",
            "stage_kind",
            "status",
            "reason_code",
            "stage_keys",
        ]
    )
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record


def test_one_engine_per_level_group_and_it_is_released(tmp_path: Path) -> None:
    """One level is one group: one engine, dead after the run (weakref)."""
    run(toy_plan(), tmp_path / "s.sqlite")
    gc.collect()
    assert SurfaceEngine.built == 1
    assert [ref() for ref in SurfaceEngine.alive] == [None]


def test_the_recording_store_changes_no_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With and without the wrapper: the same keys, kinds, statuses and payload bytes."""
    run(toy_plan(), tmp_path / "wrapped.sqlite")

    class Plain(ArtifactStore):
        def __init__(self, path: Path, log: Any) -> None:
            super().__init__(path)

    monkeypatch.setattr(module, "_RecordingStore", Plain)
    run(toy_plan(), tmp_path / "plain.sqlite")
    assert store_rows(tmp_path / "wrapped.sqlite") == store_rows(tmp_path / "plain.sqlite")


# --- Several levels --------------------------------------------------------------------------


GOLDEN_TWO_LEVELS = [
    *species_tasks("A:1:0:low:R", "computed"),
    *ts_tasks("A:1:0:low:TSn", "TSn1"),
    *ts_tasks("A:1:0:low:TSx", "TSx1"),
    # the conformer search is keyed without engine options, so level 1 finds it
    ("A:1:1:mid:R:t1:0:conformer_search", "cached"),
    *species_tasks("A:1:1:mid:R", "computed")[1:],
    *ts_tasks("A:1:1:mid:TSn", "TSn1"),
    *ts_tasks("A:1:1:mid:TSx", "TSx1"),
    *species_tasks("A:2:0:low:Dn", "cached"),
    *species_tasks("A:2:1:mid:Dn", "cached"),
]


def test_golden_two_opt_levels(tmp_path: Path) -> None:
    """Each tier runs level by level from the bound starts; groups follow level changes."""
    record = run(toy_plan(opt_level_ids=["low", "mid"]), tmp_path / "s.sqlite")
    assert brief(record) == GOLDEN_TWO_LEVELS
    assert sorted(record.nodes["R"].g_hartree_by_level) == ["low", "mid"]
    first = {t.node_id: t.stage_keys for t in record.tasks if ":0:low:TSn" in t.task_id}
    second = {t.node_id: t.stage_keys for t in record.tasks if ":1:mid:TSn" in t.task_id}
    assert first != second
    # low (tier 1), mid (tier 1); tier 2 is all hits, so it builds nothing
    assert SurfaceEngine.built == 2
    gc.collect()
    assert all(ref() is None for ref in SurfaceEngine.alive)


def test_a_node_not_computed_at_one_level_is_skipped_at_the_next(tmp_path: Path) -> None:
    """A failed TS node gets one ``skipped_upstream`` task at level 1 and keeps its status."""
    record = run(toy_plan(exo=("fail",), opt_level_ids=["low", "mid"]), tmp_path / "s.sqlite")
    (task,) = [t for t in record.tasks if t.node_id == "TSx" and t.level_id == "mid"]
    assert (task.status, task.template_id, task.stage_kind) == ("skipped_upstream", None, None)
    assert record.nodes["TSx"].status == "failed"
    assert list(record.nodes["TSx"].g_hartree_by_level) == []


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({"opt_level_ids": ["low", "mid"]}, "mid"),
        ({"refine_levels": [{"level_id": "high", "kind": "single_point"}]}, "high"),
        ({"opt_level_ids": ["low", "mid"], "energy_level_id": "low"}, "low"),
    ],
)
def test_phase_c_passes_every_keyword(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, overrides: dict[str, Any], expected: str
) -> None:
    """R54 and R60: the analyzer gets every keyword; the energy level has its default."""
    seen: list[dict[str, Any]] = []

    def analyze(spec: Any, g: Any, **kwargs: Any) -> EnergeticSpanResult:
        seen.append({**kwargs, "g": dict(g)})
        return module_analyze(spec, {}, **kwargs)

    monkeypatch.setattr(module, "analyze_cycle", analyze)
    monkeypatch.setattr(module.refine, "run_refinement", fake_refinement([]))
    monkeypatch.setattr(module, "bind_plan", bind_without_cycle_checks)
    cycles = [
        {
            "id": "c",
            "states": [
                {"node_id": "R", "kind": "intermediate"},
                {"node_id": "TSn", "kind": "transition_state"},
            ],
            "overall_reactants": [{"node_id": "R", "count": 1}],
            "overall_products": [{"node_id": "Dn", "count": 1}],
        }
    ]
    plan = toy_plan(cycles=cycles, **overrides)
    record = run(plan, tmp_path / "s.sqlite")
    assert record.cycles["c"].energy_level_id == expected
    (kwargs,) = seen
    assert sorted(kwargs) == [
        "composition_by_node",
        "energy_level_id",
        "g",
        "sigma_provisional_nodes",
        "sink_node_ids",
        "temperature_k",
        "thermo_config",
    ]
    assert kwargs["thermo_config"] == plan.graph.thermo
    assert kwargs["temperature_k"] == plan.graph.thermo.temperature_k
    assert list(kwargs["sink_node_ids"]) == []
    assert kwargs["g"]["R"] == record.nodes["R"].g_hartree_by_level[expected]
    water = kwargs["composition_by_node"]["R"]
    assert (sorted(water.symbols), water.charge) == (["H", "H", "O"], 0)


def bind_without_cycle_checks(plan: RunPlan) -> Any:
    """``bind_plan`` with the composition check skipped: the toy cycle does not balance."""
    bound = bind_plan(plan.model_copy(update={"cycles": []}))
    return dataclasses.replace(bound, plan=plan, cycles=tuple(plan.cycles))


# --- Refinement and the gate level (R8) ------------------------------------------------------


def fake_refinement(calls: list[tuple[str, str]], energy: float = -1.0) -> Any:
    """A stand-in for slice 09's hook: records its calls and returns one energy."""

    def refine(node_id: str, refine_level: Any, store: ArtifactStore, job: Any) -> Any:
        calls.append((node_id, refine_level.level_id))
        return RefinementOutcome(g_hartree=energy)

    return refine


def test_phase_b_runs_each_computed_unpruned_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Phase B: every computed, unpruned node in (tier, id) order; energies at the last level."""
    calls: list[tuple[str, str]] = []
    monkeypatch.setattr(module.refine, "run_refinement", fake_refinement(calls))
    plan = toy_plan(refine_levels=[{"level_id": "high", "kind": "single_point"}])
    record = run(plan, tmp_path / "s.sqlite")
    assert calls == [(n, "high") for n in ("R", "TSn", "TSx", "Dn")]
    assert record.nodes["R"].g_hartree_by_level["high"] == -1.0
    assert [t.phase for t in record.tasks if t.level_id == "high"] == []  # the fake touches nothing


def test_gate_at_a_refinement_level(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """R8: the gate level's refinement for tiers <= p runs in Phase A, with no Phase B call."""
    calls: list[tuple[str, str]] = []

    def refine(node_id: str, refine_level: Any, store: ArtifactStore, job: Any) -> Any:
        calls.append((node_id, refine_level.level_id))
        return RefinementOutcome(g_hartree=None, failed_reason="refine_stub")

    monkeypatch.setattr(module.refine, "run_refinement", refine)
    plan = toy_plan(
        refine_levels=[{"level_id": "high", "kind": "single_point"}], gate_level_id="high"
    )
    record = run(plan, tmp_path / "s.sqlite")
    assert calls == [(n, "high") for n in ("R", "TSn", "TSx", "Dn", "Dx")]
    refined = [
        (t.phase, t.node_id, t.status, t.reason_code) for t in record.tasks if t.level_id == "high"
    ]
    assert refined == [("A", n, "failed", "refine_stub") for n in ("R", "TSn", "TSx", "Dn", "Dx")]
    # no pathway has an ensemble at the gate level, so nothing is pruned
    assert record.pruning[0].reason == "no_valid_member:endo"
    assert record.pruning[0].pruned_node_ids == []


# --- Rules and fallbacks ---------------------------------------------------------------------


def test_a_failed_pathway_prunes_nothing(tmp_path: Path) -> None:
    """``no_valid_member:exo``: Dx runs; no selectivity with one valid pathway."""
    record = run(toy_plan(exo=("fail",)), tmp_path / "s.sqlite")
    (decision,) = record.pruning
    assert (decision.reason, decision.pruned_node_ids) == ("no_valid_member:exo", [])
    assert record.selectivity is None
    assert record.nodes["Dx"].status == "computed"
    node = record.nodes["TSx"]
    assert (node.status, node.reason_code) == ("failed", "all_templates_failed")
    assert node.fallback is not None
    assert [(a.outcome, a.reason) for a in node.fallback.attempts] == [
        ("fell_through", "seed:ts_search_failed:max_steps")
    ]
    (last,) = [t for t in record.tasks if t.node_id == "TSx"]
    assert (last.status, last.reason_code) == ("failed", "seed:ts_search_failed:max_steps")


def test_ts_templates_fall_through_by_rank(tmp_path: Path) -> None:
    """An allow-listed seed failure tries rank 2, which is chosen."""
    record = run(toy_plan(endo=("two_imag", "seed")), tmp_path / "s.sqlite")
    node = record.nodes["TSn"]
    assert (node.status, node.template_id_used) == ("computed", "TSn2")
    assert node.fallback is not None
    assert [(a.rank, a.outcome) for a in node.fallback.attempts] == [
        (1, "fell_through"),
        (2, "chosen"),
    ]
    templates = [t.template_id for t in record.tasks if t.node_id == "TSn"]
    assert templates == sorted(templates)
    assert set(templates) == {"TSn1", "TSn2"}


def test_ts_fallback_switched_off_tries_rank_one_only(tmp_path: Path) -> None:
    """``ts_fallback_bool=False``."""
    record = run(toy_plan(endo=("two_imag", "seed"), ts_fallback_bool=False), tmp_path / "s.sqlite")
    assert record.nodes["TSn"].reason_code == "all_templates_failed"
    assert {t.template_id for t in record.tasks if t.node_id == "TSn"} == {"TSn1"}


@pytest.mark.parametrize(
    ("tag", "reason"),
    [("engine", "stopped:seed:engine_error"), ("seed", "stopped:optimizer_worker_died")],
    ids=["engine_error", "worker_died"],
)
def test_an_off_list_failure_stops_the_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tag: str, reason: str
) -> None:
    """Rank 2 is not tried. The worker, when it dies, dies in a sample's pre-relaxation."""
    if tag == "seed":

        def die(self: Any, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
            if len(state.symbols) == len(SEED_STATE.symbols):
                raise OptimizerWorkerDiedError(-9)
            return GeometricOptimizer.minimize(self, state, engine, **kwargs)

        monkeypatch.setattr(HybridMinimizer, "minimize", die)
    record = run(toy_plan(endo=(tag, "seed")), tmp_path / "s.sqlite")
    node = record.nodes["TSn"]
    assert (node.status, node.reason_code) == ("stopped", reason)
    assert {t.template_id for t in record.tasks if t.node_id == "TSn"} == {"TSn1"}
    assert [t for t in record.tasks if t.node_id == "TSn"][-1].status == "stopped"


def test_an_engine_error_propagates_and_frees_the_lock(tmp_path: Path) -> None:
    """``EngineError`` leaves ``run_plan``; the lock and the engine are released."""
    path = tmp_path / "s.sqlite"
    with pytest.raises(EngineUnavailableError):
        run(toy_plan(endo=("unavail",)), path)
    acquire(path).release()
    gc.collect()
    assert all(ref() is None for ref in SurfaceEngine.alive)


def test_a_fully_selective_run_records_infinity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R50: an overflowing ratio is ``"Infinity"`` in the record and projection, and reads back."""
    monkeypatch.setitem(DE_KCAL, "huge", 1000.0)
    record = run(toy_plan(exo=("huge",)), tmp_path / "s.sqlite")
    assert record.selectivity is not None
    assert record.selectivity.ratio == float("inf")
    assert result_projection(record)["selectivity"]["ratio"] == "Infinity"
    assert b'"ratio":"Infinity"' in canonical_json(result_projection(record))
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record


# --- Refusals before the lock, and options ---------------------------------------------------


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        (
            {"levels": [level("low", optimizer=None, optimizer_options={"maxiter": 5})]},
            "level 'low': optimizer_options need an optimizer",
        ),
        ({"gate_level_id": "high"}, "neither an opt level nor a refine level"),
    ],
)
def test_refused_before_the_lock(
    tmp_path: Path, overrides: Mapping[str, Any], message: str
) -> None:
    """No lock file, no store, no engine."""
    path = tmp_path / "s.sqlite"
    with pytest.raises(ValueError, match=message):
        run(toy_plan(**overrides), path)
    assert list(tmp_path.iterdir()) == []
    assert SurfaceEngine.built == 0


def test_default_factory_is_not_public() -> None:
    """The seam is keyword-only, underscored and not exported."""
    import inspect

    parameter = inspect.signature(run_plan).parameters["_engine_factory"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert "_engine_factory" not in module.__all__
    assert list(inspect.signature(run_plan).parameters) == ["plan", "store_path", "_engine_factory"]
