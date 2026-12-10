"""Refinement in the scheduler (v0.8.0, slice 09; mission R15, R35, R47, R61).

The toy graph of ``test_scheduler`` with a fake engine whose ``high`` level (``accuracy`` 0.5)
shifts every energy, so a refined free energy cannot be mistaken for an opt-level one.
"""

import sqlite3
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, ClassVar

import pytest
from test_scheduler import (  # noqa: F401 - ``stubs`` is the autouse fixture
    HybridMinimizer,
    SurfaceEngine,
    species_tasks,
    store_rows,
    stubs,
    toy_plan,
)
from test_ts_ensemble import TagTS

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.core import MolecularState, RunPlan, SchedulerRun, StageConfig, TSSearchResult
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import (
    Engine,
    EngineUnavailableError,
    OptionSpec,
    RawResult,
    ScfConvergenceError,
)
from eta_rxncat.optimize import TSSearchFailedError
from eta_rxncat.orchestrator.scheduler import (
    canonical_json,
    member_gates_for,
    result_projection,
    run_plan,
)

SHIFT = 0.25
"""The energy (Eh) the ``high`` level adds to every evaluation."""


class RefEngine(SurfaceEngine):
    """``SurfaceEngine`` whose ``high`` level shifts the energy; ``scf`` fails it there."""

    scf_high: ClassVar[bool] = False
    unavailable_high: ClassVar[bool] = False

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raw = super()._evaluate(state, forces=forces, hessian=hessian)
        if self.stage.options.get("accuracy") != 0.5:
            return raw
        if type(self).scf_high:
            raise ScfConvergenceError("stub SCF failure", steps=("diis",))
        if type(self).unavailable_high:
            raise EngineUnavailableError("stub: no engine on this host")
        return RawResult(
            energy_hartree=raw.energy_hartree + SHIFT,
            device=raw.device,
            forces_hartree_per_bohr=raw.forces_hartree_per_bohr,
            hessian_hartree_per_bohr2=raw.hessian_hartree_per_bohr2,
            hessian_method=raw.hessian_method,
            hessian_max_asymmetry=raw.hessian_max_asymmetry,
        )


class RefTS(TagTS):
    """``TagTS`` that also takes P-RFO's wall-time option and can fail on demand."""

    OPTIONS: ClassVar[Mapping[str, OptionSpec]] = {
        **TagTS.OPTIONS,
        "max_wall_time_s": OptionSpec(float, 1800.0),
    }
    fails: bool = False

    def find_saddle(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        forming_bonds: Sequence[tuple[int, int]] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> TSSearchResult:
        """Fail the scripted way, else behave as ``TagTS``."""
        if self.fails:
            engine.evaluate(state, forces=True)
            raise TSSearchFailedError(
                "stub", reason="max_steps", steps=("0",), last_energy_hartree=-1.0
            )
        return super().find_saddle(state, engine, forming_bonds=forming_bonds, options=options)


@pytest.fixture(autouse=True)
def reference_stubs(stubs: None, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """Scripted TS searches that accept ``max_wall_time_s``; no scripted failure."""
    monkeypatch.setattr(module, "_ts_optimizer", lambda level: RefTS())
    monkeypatch.setattr(module, "_minimizer", lambda level: HybridMinimizer())
    monkeypatch.setattr(RefEngine, "built", 0)
    monkeypatch.setattr(RefEngine, "evaluations", 0)
    monkeypatch.setattr(RefEngine, "scf_high", False)
    monkeypatch.setattr(RefEngine, "unavailable_high", False)


def factory(stage: StageConfig) -> type[RefEngine]:
    """Every stage runs on ``RefEngine``."""
    return RefEngine


def run(plan: RunPlan, path: Path) -> SchedulerRun:
    """Run ``plan`` on the fake engine."""
    return run_plan(plan, path, _engine_factory=factory)


def refine_plan(*kinds: str, **overrides: Any) -> RunPlan:
    """The toy plan with ``high`` refinements of the given kinds and no pruning."""
    entries = [
        {"level_id": "high", "kind": kind, "only_lowest_bool": kind == "ts_refine"}
        for kind in kinds
    ]
    base = toy_plan(exo=("seed",))
    graph = base.graph.model_copy(update={"pathway_pruning_rules": []})
    return toy_plan(exo=("seed",), refine_levels=entries, graph=graph, **overrides)


def payload(path: Path, key: str) -> dict[str, Any]:
    """One stored row's payload by key."""
    import json

    with sqlite3.connect(path) as conn:
        (text,) = conn.execute(
            "SELECT payload_json FROM stage_artifacts WHERE key = ?", (key,)
        ).fetchone()
    data: dict[str, Any] = json.loads(text)
    return data


NODES = ("R", "TSn", "TSx", "Dn", "Dx")


# --- single_point ---------------------------------------------------------------------------


def test_single_point_species_g_is_e_ref_plus_the_opt_correction(tmp_path: Path) -> None:
    """US-007: ``G = E_ref + G_corr(opt)`` term by term; the swapped sources give another G."""
    path = tmp_path / "s.sqlite"
    record = run(refine_plan("single_point"), path)
    node = record.nodes["R"]
    opt, ref = (u for u in record.species_units if u.node_id == "R")
    if opt.level_id != "low":
        opt, ref = ref, opt
    assert (opt.level_id, ref.level_id) == ("low", "high")
    (sp_key,) = ref.stage_keys["single_point"]
    (freq_key,) = opt.stage_keys["frequency"]
    e_ref = payload(path, sp_key)["energy_hartree"]
    e_opt = payload(path, freq_key)["energy_hartree"]
    assert e_ref == pytest.approx(e_opt + SHIFT, abs=1e-12)
    g_corr = node.g_hartree_by_level["low"] - e_opt
    assert abs(g_corr) > 1e-3
    assert node.g_hartree_by_level["high"] == pytest.approx(e_ref + g_corr, abs=1e-12)
    # swapped: E from the opt level with a correction taken from the refined energy
    swapped = e_opt + (node.g_hartree_by_level["low"] - e_ref)
    assert abs(node.g_hartree_by_level["high"] - swapped) > 0.1


def test_single_point_ts_members_are_resummed_without_dedup(tmp_path: Path) -> None:
    """Each member's G is ``E_ref + G_corr(opt)``; weights are the Boltzmann sum; no merge."""
    path = tmp_path / "s.sqlite"
    record = run(refine_plan("single_point"), path)
    low, high = (
        next(u for u in record.ts_units if u.node_id == "TSn" and u.level_id == level_id)
        for level_id in ("low", "high")
    )
    assert low.ensemble is not None and high.ensemble is not None
    assert [m.index for m in high.ensemble.members] == [m.index for m in low.ensemble.members]
    for before, after in zip(low.ensemble.members, high.ensemble.members, strict=True):
        assert after.G_hartree == pytest.approx(before.G_hartree + SHIFT, abs=1e-12)
        assert after.degeneracy == before.degeneracy
        assert after.face == before.face
    assert sum(m.weight for m in high.ensemble.members) == pytest.approx(1.0, abs=1e-12)
    assert high.ensemble.merges == []
    assert high.optimizers == []
    assert high.ensemble.recipe_identity == high.engine
    g = record.nodes["TSn"].g_hartree_by_level
    assert g["high"] == high.ensemble.G_pathway_hartree
    assert g["high"] == pytest.approx(g["low"] + SHIFT, abs=1e-12)


def test_single_point_order_rows_and_units(tmp_path: Path) -> None:
    """Phase B follows Phase A in (tier, id) order; one unit per refined node and level."""
    path = tmp_path / "s.sqlite"
    record = run(refine_plan("single_point"), path)
    phase_b = [t for t in record.tasks if t.phase == "B"]
    assert [t.node_id for t in phase_b] == sorted(
        [t.node_id for t in phase_b], key=lambda n: ((1 if n[0] in "RT" else 2), n)
    )
    species = [
        (t.node_id, t.stage_kind, t.status) for t in phase_b if t.node_id in ("R", "Dn", "Dx")
    ]
    # Dn and Dx are R's water, so their single points hit the row R's refinement wrote
    assert species == [
        (node_id, kind, "computed" if (node_id, kind) == ("R", "single_point") else "cached")
        for node_id in ("R", "Dn", "Dx")
        for kind in ("conformer_search", "geometry_opt", "frequency", "single_point")
    ]
    assert [(t.node_id, t.stage_kind) for t in phase_b if t.node_id.startswith("TS")] == [
        ("TSn", "single_point"),
        ("TSx", "single_point"),
    ]
    refined = [(u.node_id, u.level_id) for u in record.species_units if u.level_id == "high"]
    assert refined == [("Dn", "high"), ("Dx", "high"), ("R", "high")]
    assert [(u.node_id, u.level_id) for u in record.ts_units if u.level_id == "high"] == [
        ("TSn", "high"),
        ("TSx", "high"),
    ]


# --- reoptimize and ts_refine ----------------------------------------------------------------


def test_reoptimize_and_ts_refine_cover_their_own_nodes(tmp_path: Path) -> None:
    """At one level, ``reoptimize`` runs the species and ``ts_refine`` the TS nodes only."""
    record = run(refine_plan("reoptimize", "ts_refine"), tmp_path / "s.sqlite")
    high = [t for t in record.tasks if t.level_id == "high"]
    kinds = {t.node_id: set() for t in high}
    for task in high:
        kinds[task.node_id].add(task.stage_kind)
    assert kinds == {
        **{n: {"conformer_search", "geometry_opt", "frequency"} for n in ("R", "Dn", "Dx")},
        **{n: {"ts_opt", "frequency"} for n in ("TSn", "TSx")},
    }
    assert [t.task_id for t in high if t.node_id == "R"] == [
        task_id for task_id, _ in species_tasks("B:1:1:high:R", "computed")
    ]
    for node_id in NODES:
        node = record.nodes[node_id]
        assert node.status == "computed"
        assert set(node.g_hartree_by_level) == {"low", "high"}
        assert node.g_hartree_by_level["high"] != node.g_hartree_by_level["low"]
    ts = next(u for u in record.ts_units if (u.node_id, u.level_id) == ("TSn", "high"))
    assert ts.ensemble is not None and len(ts.ensemble.members) == 1
    assert ts.fallback.chosen_template_id == "TSn1" and len(ts.fallback.attempts) == 1
    assert [o.name for o in ts.optimizers] == ["prfo"]
    assert (
        ts.samples[0].ts_opt_key
        != next(u for u in record.ts_units if (u.node_id, u.level_id) == ("TSn", "low"))
        .samples[0]
        .ts_opt_key
    )
    species = next(u for u in record.species_units if (u.node_id, u.level_id) == ("R", "high"))
    assert species.frequency_dispositions and species.stage_keys["geometry_opt"]


def test_ts_refine_records_max_wall_time_in_the_row(tmp_path: Path) -> None:
    """The row's options hold 5000 s unless the level names another."""
    for options, expected in (({}, 5000.0), ({"max_wall_time_s": 4000.0}, 4000.0)):
        path = tmp_path / f"{expected}.sqlite"
        levels = [
            toy_plan().levels[0],
            toy_plan()
            .levels[2]
            .model_copy(update={"optimizer": "prfo", "optimizer_options": options}),
        ]
        record = run(refine_plan("ts_refine", levels=levels), path)
        unit = next(u for u in record.ts_units if (u.node_id, u.level_id) == ("TSn", "high"))
        key = unit.samples[0].ts_opt_key
        assert key is not None
        assert payload(path, key)["options"]["max_wall_time_s"] == expected


def test_an_all_hit_rerun_of_a_refined_plan_builds_nothing(tmp_path: Path) -> None:
    """R47: no new row, no engine call, no engine, and the same projection and units."""
    path = tmp_path / "s.sqlite"
    plan = refine_plan("single_point")
    reopt = refine_plan("reoptimize", "ts_refine")
    first = run(plan, path)
    other = run(reopt, path)
    built, calls, rows = RefEngine.built, RefEngine.evaluations, store_rows(path)
    assert built > 0 and calls > 0
    RefEngine.built = 0
    for original, again in ((first, run(plan, path)), (other, run(reopt, path))):
        assert {t.status for t in again.tasks} == {"cached"}
        assert all(t.engine_calls == t.rows_created == 0 for t in again.tasks)
        assert canonical_json(result_projection(again)) == canonical_json(
            result_projection(original)
        )
        assert again.ts_units == original.ts_units
        assert again.species_units == original.species_units
    assert RefEngine.built == 0
    assert RefEngine.evaluations == calls and store_rows(path) == rows


def test_a_gate_at_a_refinement_level_refines_both_entries_in_phase_a(tmp_path: Path) -> None:
    """R8: both entries of the gate level run in Phase A and are not repeated in Phase B."""
    record = run(
        refine_plan("reoptimize", "ts_refine", gate_level_id="high"), tmp_path / "s.sqlite"
    )
    assert {t.phase for t in record.tasks if t.level_id == "high"} == {"A"}
    assert all("high" in record.nodes[n].g_hartree_by_level for n in NODES)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("single_point", "ts_refine"),
        ("single_point", "reoptimize"),
        ("ts_refine", "single_point"),
        ("ts_refine", "ts_refine"),
    ],
)
def test_a_gate_refinement_preceded_for_its_node_kind_is_refused_before_the_lock(
    tmp_path: Path, first: str, second: str
) -> None:
    """R8/R15: Phase A would start the gate level from the opt geometry, so the plan is refused."""
    levels = [{"level_id": "high", "kind": first}, {"level_id": "dft", "kind": second}]
    base = toy_plan()
    dft = base.levels[-1].model_copy(update={"id": "dft"})
    plan = toy_plan(refine_levels=levels, levels=[*base.levels, dft], gate_level_id="dft")
    with pytest.raises(ValueError, match="gate level 'dft'.*refine level 'high' precedes"):
        run(plan, tmp_path / "s.sqlite")
    assert not (tmp_path / "s.sqlite.lock").exists()


def test_a_gate_refinement_preceded_only_for_another_node_kind_is_accepted(
    tmp_path: Path,
) -> None:
    """An earlier ``reoptimize`` takes no TS, so a TS gate level may follow it."""
    base = toy_plan()
    dft = base.levels[-1].model_copy(update={"id": "dft"})
    levels = [
        {"level_id": "high", "kind": "reoptimize"},
        {"level_id": "dft", "kind": "ts_refine"},
    ]
    plan = toy_plan(refine_levels=levels, levels=[*base.levels, dft], gate_level_id="dft")
    module._check_plan(module.bind_plan(plan))


# --- Failures ----------------------------------------------------------------------------------


def _failed_node(record: SchedulerRun, node_id: str, reason: str) -> None:
    node = record.nodes[node_id]
    assert (node.status, node.reason_code) == ("failed", reason)
    assert list(node.g_hartree_by_level) == ["low"]
    (task,) = [t for t in record.tasks if t.node_id == node_id and t.status == "failed"]
    assert (task.level_id, task.reason_code) == ("high", reason)


def test_a_failed_ts_search_fails_the_node_with_no_lower_level_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A P-RFO failure: status ``failed``, no ``high`` energy, a stopped one-attempt unit."""

    def optimizer(level: Any) -> RefTS:
        ts = RefTS()
        ts.fails = level.level_id == "high"
        return ts

    monkeypatch.setattr(module, "_ts_optimizer", optimizer)
    record = run(refine_plan("ts_refine"), tmp_path / "s.sqlite")
    for node_id in ("TSn", "TSx"):
        _failed_node(record, node_id, "ts_search_failed:max_steps")
        unit = next(u for u in record.ts_units if (u.node_id, u.level_id) == (node_id, "high"))
        assert unit.fallback.stop_reason == "stopped:ts_search_failed:max_steps"
        assert unit.ensemble is not None
        assert unit.ensemble.failed_reason == "ts_search_failed:max_steps"
        assert unit.ensemble.G_pathway_hartree is None


def test_a_failed_node_is_not_refined_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a failed ``single_point`` the node gets no later refinement."""
    monkeypatch.setattr(RefEngine, "scf_high", True)
    record = run(refine_plan("single_point"), tmp_path / "s.sqlite")
    for node_id in NODES:
        _failed_node(record, node_id, "scf_convergence")
    assert record.selectivity is not None  # the opt level's, which the gate used


@pytest.mark.parametrize("kinds", [("reoptimize",), ("ts_refine",)])
def test_an_scf_failure_fails_the_refined_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kinds: tuple[str, ...]
) -> None:
    """SCF failures of both runners are node failures with the code, not errors."""
    monkeypatch.setattr(RefEngine, "scf_high", True)
    record = run(refine_plan(*kinds), tmp_path / "s.sqlite")
    refined = ("TSn", "TSx") if kinds == ("ts_refine",) else ("R", "Dn", "Dx")
    for node_id in refined:
        node = record.nodes[node_id]
        assert node.status == "failed" and list(node.g_hartree_by_level) == ["low"]
        assert node.reason_code in ("scf_convergence", "optimizer_stall", "optimization_failed")


def test_an_engine_error_in_refinement_propagates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An ``EngineError`` is not data: it leaves ``run_plan``."""
    monkeypatch.setattr(RefEngine, "unavailable_high", True)
    with pytest.raises(EngineUnavailableError):
        run(refine_plan("single_point"), tmp_path / "s.sqlite")


@pytest.mark.parametrize(
    ("levels", "match"),
    [
        ([{"level_id": "low", "kind": "single_point"}], "also an opt level"),
        (
            [
                {"level_id": "high", "kind": "single_point"},
                {"level_id": "high", "kind": "ts_refine"},
            ],
            "same nodes twice",
        ),
    ],
)
def test_overlapping_refinements_are_refused_before_the_lock(
    tmp_path: Path, levels: list[dict[str, str]], match: str
) -> None:
    """Two records of one node at one level would overwrite each other."""
    with pytest.raises(ValueError, match=match):
        run(toy_plan(refine_levels=levels), tmp_path / "s.sqlite")
    assert not (tmp_path / "s.sqlite.lock").exists()


@pytest.mark.parametrize(
    ("engine", "core_only_bool", "names"),
    [
        (
            "pyscf_gpu_cpu",
            True,
            ["mode_count", "active_core", "forming_overlap", "forming_in_phase"],
        ),
        ("pyscf_gpu_cpu", False, ["mode_count", "active_core", "identity"]),
    ],
)
def test_the_dft_refinement_gates_are_the_identity_core(
    engine: str, core_only_bool: bool, names: list[str]
) -> None:
    """R35: DFT refinement gates the GFN2 set; the distance window is reported only."""
    from types import SimpleNamespace

    level = SimpleNamespace(engine_stage=SimpleNamespace(engine=engine))
    gates = member_gates_for(level, core_only_bool=core_only_bool)  # type: ignore[arg-type]
    validation = SimpleNamespace(
        mode_count_passed_bool=True,
        active_core_passed_bool=True,
        identity_passed_bool=False,
        forming_stretch_overlap=0.9,
        forming_bonds_in_phase_bool=True,
        options=SimpleNamespace(min_forming_stretch_overlap=0.5),
        bond_motion=None,  # no G-E opt-in (v0.10.5); a real TSValidation always has the field
    )
    result = gates(SimpleNamespace(validation=validation))  # type: ignore[arg-type]
    assert list(result) == names
    assert all(result.values()) is core_only_bool


@pytest.mark.parametrize(("engine", "expected"), [("pyscf_gpu_cpu", True), ("uma_direct", False)])
def test_ts_job_gates_the_identity_core_only_on_the_dft_engine(
    monkeypatch: pytest.MonkeyPatch, engine: str, expected: bool
) -> None:
    """R35: the scheduler's TS refinement job asks for the core gate set on ``pyscf_gpu_cpu``."""
    from types import SimpleNamespace

    seen: list[bool] = []

    def spy(level: Any, *, core_only_bool: bool = False) -> None:
        seen.append(core_only_bool)

    monkeypatch.setattr(module, "member_gates_for", spy)
    monkeypatch.setattr(module.refine, "TSJob", lambda **fields: fields)
    template = SimpleNamespace(template_id="t1", spec=None, forming_window_angstrom=None)
    scheduler = SimpleNamespace(
        bound=SimpleNamespace(ts={"TSn": SimpleNamespace(templates=[template])}),
        ts_recipe=lambda level: None,
        groups=SimpleNamespace(identity=lambda level: None),
        min_overlap=lambda node_id, template_id: None,
        template_recipe=lambda level, node_id, bound: None,  # v0.10.5: one recipe builder
    )
    module._Scheduler.ts_job(
        scheduler,  # type: ignore[arg-type]
        SimpleNamespace(node=SimpleNamespace(id="TSn")),  # type: ignore[arg-type]
        SimpleNamespace(id="t1"),  # type: ignore[arg-type]
        SimpleNamespace(engine_stage=SimpleNamespace(engine=engine)),  # type: ignore[arg-type]
    )
    assert seen == [expected]
