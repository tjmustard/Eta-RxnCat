"""v0.8.0 slice 15: the DFT TS refinement E2E on TS1a_n (mission G9, R15, R35, R36, R48).

Three engine commands on one store, each after its own host check, in this order:
``test_dft_command_uma`` (the plan's opt levels only), ``test_dft_command_dft`` (the full plan;
writes the gate and report JSON) and ``test_dft_command_rerun`` (all hits). Environment:
``ETA_RXNCAT_ACCEPTANCE=1``, ``TMPDIR``, ``ETA_RXNCAT_XTB``, ``PYTHONFAULTHANDLER=1``,
``ETA_RXNCAT_V080_STATE`` and ``ETA_RXNCAT_V080_HOSTCHECK``; the BLAS thread variables unset.
The tests without the ``e2e`` marker are offline: they run no engine.

Structures, forming bonds, core, window and reference energies and barriers: Liu, Paton, Kim,
Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u. Free energies are
quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import copy
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, ClassVar

import pytest
import v080
import v080_dft as dft

from eta_rxncat.core import EngineIdentity, MolecularState, StageConfig
from eta_rxncat.engines import Engine, OptionSpec
from eta_rxncat.engines.base import RawResult
from eta_rxncat.optimize import NoiseAwarePRFOOptimizer, PRFOOptimizer
from eta_rxncat.orchestrator import ENGINE_CLASSES, refine
from eta_rxncat.orchestrator.run_plan import bind_plan
from eta_rxncat.orchestrator.scheduler import _check_plan
from eta_rxncat.store import ArtifactStore

# --- Offline: the plans --------------------------------------------------------------------------


def test_the_uma_command_plan_is_the_full_plan_without_its_refinement() -> None:
    """Only the refinement levels, their level and the energy level differ; both bind."""
    full = dft.full_plan()
    opt = dft.opt_levels_plan(full)
    assert [r.level_id for r in full.refine_levels] == [dft.DFT_LEVEL] * 2
    assert opt.refine_levels == [] and opt.energy_level_id is None
    assert [lv.id for lv in opt.levels] == full.opt_level_ids == [dft.UMA_LEVEL]
    changed = {"levels", "refine_levels", "energy_level_id"}
    assert opt.model_dump(exclude=changed) == full.model_dump(exclude=changed)
    assert opt.levels == [lv for lv in full.levels if lv.id == dft.UMA_LEVEL]
    for plan in (opt, full):
        _check_plan(bind_plan(plan))
    assert [n.id for n in full.graph.nodes] == [*dft.REACTANTS, dft.TS_NODE]
    assert [(r.kind, r.only_lowest_bool) for r in full.refine_levels] == [
        ("reoptimize", False),
        ("ts_refine", True),
    ]


# --- Offline: the host check and sample parsers, the gates ---------------------------------------

HOST_CHECK = """2026-12-01T00:00:00Z
== free -g
               total        used        free
Mem:              30          10          15
Swap:              7           0           7
== MemAvailable kB
MemAvailable:   20000000 kB
== nvidia-smi
0 %, 1946 MiB
== heavy processes (any user/rig; nice<10 and >=100% CPU or >=2 GiB RSS)
123 someone 0 150 5000000 python /somewhere/private/script.py
verdict: avail=19G gpu=0% gpu_apps=0 heavy=0 eta=0 floor=8G
HOST FREE
"""


def test_host_check_summary_keeps_no_process_line() -> None:
    """Time, memory, GPU, counts and verdict only."""
    summary = dft.host_check_summary(HOST_CHECK)
    assert summary["host_free_bool"] is True
    assert summary["n_gpu_compute_apps_listed"] == summary["n_engine_gpu_apps"] == 0
    assert summary["gpu_util_and_memory"] == "0 %, 1946 MiB"
    assert "private" not in json.dumps(summary)
    busy = HOST_CHECK.replace("HOST FREE", "HOST NOT FREE")
    assert dft.host_check_summary(busy)["host_free_bool"] is False
    with_app = HOST_CHECK.replace("1946 MiB\n", "1946 MiB\n77, python, 500 MiB\n")
    assert dft.host_check_summary(with_app)["n_gpu_compute_apps_listed"] == 1
    counted = HOST_CHECK.replace("gpu_apps=0", "gpu_apps=2")
    assert dft.host_check_summary(counted)["n_engine_gpu_apps"] == 2


def test_parse_apps_separates_own_and_other_processes() -> None:
    """Peaks per owner; non-sample lines are ignored."""
    lines = [
        "10, /v/bin/python, 100",
        "11, /opt/chrome/chrome --type=gpu, --a=uma, 7",
        "10, /v/bin/python, 1700",
        "noise",
        "12, /other/venv/bin/python3, 5",
    ]
    found = dft.parse_apps("\n".join(lines), 10)
    assert found == {
        "n_app_samples": 4,
        "own_peak_bytes": 1700 * 2**20,
        "other_compute_pids_peak_mib": {"11": 7, "12": 5},
        "other_engine_compute_pids": {"12": {"name": "python3", "peak_mib": 5}},
    }


def test_scrub_replaces_the_home_directory() -> None:
    """No home path survives."""
    assert dft.scrub({"a": [f"{Path.home()}/x"]}) == {"a": ["<home>/x"]}


def _good() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    ts = {
        "converged_bool": True,
        "failed_reason": None,
        "search": {"n_steps": 4, "n_hessian_calls": 1},
        "hessian_methods": ["analytic"],
        "frequency": {"energy_hartree": -1.0, "hessian_method": "analytic"},
        "validation": {
            "n_imaginary": 1,
            "imaginary_frequency_cm1": -380.0,
            "mode_count_passed_bool": True,
            "active_core_passed_bool": True,
            "active_core_ke_fraction": 0.9,
            "forming_stretch_overlap": 0.7,
            "options": {"min_forming_stretch_overlap": 0.3},
            "forming_bonds_in_phase_bool": True,
            "identity_passed_bool": True,
        },
    }
    reactants = {n: {"frequency_rows": [{"hessian_method": "analytic"}]} for n in dft.REACTANTS}
    facts = {
        "evaluations": [
            {
                "engine": dft.DFT_ENGINE,
                "device": "cuda",
                "device_reason": "gpu4pyscf 1.9.2",
                "hessian_bool": True,
                "hessian_method": "analytic",
            }
        ],
        "resources": {
            "own_peak_bytes": 2**30,
            "other_compute_pids_peak_mib": {"7": 700},
            "other_engine_compute_pids": {},
        },
        "engine_vram_budgets_bytes": [dft.VRAM_BUDGET_BYTES],
        "host_check": {"host_free_bool": True, "n_engine_gpu_apps": 0, "verdict": "v"},
    }
    return ts, reactants, facts


def test_g9_passes_a_complete_result() -> None:
    """Every gated item passes."""
    found = dft.judge_g9(*_good())
    assert found["status"] == "pass", found["items"]
    assert len(found["items"]) == 6


@pytest.mark.parametrize(
    ("item", "where", "path", "value"),
    [
        ("ts_converged", 0, ("converged_bool",), False),
        ("exactly_one_imaginary_mode", 0, ("validation", "n_imaginary"), 2),
        ("ts_identity_core", 0, ("validation", "forming_stretch_overlap"), 0.1),
        ("ts_identity_core", 0, ("validation", "forming_bonds_in_phase_bool"), False),
        (
            "vram_within_budget_or_recorded_cpu_fallback",
            2,
            ("resources", "own_peak_bytes"),
            dft.VRAM_BUDGET_BYTES + 1,
        ),
        ("hessian_method_recorded_per_call", 0, ("hessian_methods",), []),
        (
            "one_dft_hessian_job_on_host",
            2,
            ("resources", "other_engine_compute_pids"),
            {"5": {"name": "python", "peak_mib": 100}},
        ),
    ],
)
def test_g9_fails_each_broken_item(
    item: str, where: int, path: tuple[str, ...], value: object
) -> None:
    """One broken fact fails its gate and the status."""
    parts = copy.deepcopy(_good())
    target: Any = parts[where]
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    found = dft.judge_g9(*parts)
    assert found["status"] == "fail"
    assert found["items"][item]["passed_bool"] is False


def test_g9_accepts_a_recorded_cpu_fallback() -> None:
    """Over the budget with a recorded fallback reason passes the VRAM item."""
    ts, reactants, facts = _good()
    facts["evaluations"][0].update(device="cpu", device_reason="vram_estimate_over_budget")
    facts["resources"]["own_peak_bytes"] = 0
    found = dft.judge_g9(ts, reactants, facts)
    assert found["items"]["vram_within_budget_or_recorded_cpu_fallback"]["passed_bool"]


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("rows_created", 1),
        ("engine_calls_hooked", 1),
        ("engines_constructed", {"PySCFEngine": 1}),
        ("task_statuses", {"cached": 3, "computed": 1}),
        ("row_counts_after", {"frequency": 2}),
    ],
)
def test_all_hit_fails_on_any_new_work(key: str, value: object) -> None:
    """A row, a call, a constructor or an uncached task fails the rerun."""
    facts: dict[str, Any] = {
        "rows_created": 0,
        "row_counts_before": {"frequency": 1},
        "row_counts_after": {"frequency": 1},
        "engine_calls_hooked": 0,
        "engine_calls_in_tasks": 0,
        "engines_constructed": {},
        "task_statuses": {"cached": 4},
    }
    assert dft.judge_all_hit(facts, True)["passed_bool"]
    assert not dft.judge_all_hit(facts, False)["passed_bool"]
    assert not dft.judge_all_hit({**facts, key: value}, True)["passed_bool"]


def test_step_walls_flag_three_times_pm4() -> None:
    """A step above 3 x PM4's wall is flagged; the final Hessian is the frequency step."""
    evaluation = {"node": dft.TS_NODE, "hessian_bool": True, "wall_time_s": 265.0}
    facts = {
        "refinements": [
            {"node": "cyclopentadiene", "wall_time_s": 72.0},
            {"node": "cyclopropene", "wall_time_s": 25.0},
        ],
        "saddle_searches": [{"node": dft.TS_NODE, "wall_time_s": 600.0}],
        "evaluations": [
            {**evaluation, "in_saddle_search_bool": True},
            {**evaluation, "in_saddle_search_bool": False},
        ],
    }
    over = {k: v["over_limit_bool"] for k, v in dft.step_walls(facts).items()}
    assert over == {
        "prfo": False,
        "ts_frequency": True,
        "cyclopentadiene_opt_freq": False,
        "cyclopropene_opt_freq": True,
    }


def test_step_walls_fail_a_refined_ts_node_with_no_recorded_search() -> None:
    """``TS_NODE`` refined and no search for it: the ``prfo`` gate fails, it does not pass (F1)."""
    refined = {"refinements": [{"node": dft.TS_NODE, "wall_time_s": 300.0}], "evaluations": []}
    walls = dft.step_walls({**refined, "saddle_searches": []})
    assert walls["prfo"]["missing_bool"] and walls["prfo"]["over_limit_bool"]
    assert walls["prfo"]["wall_time_s"] is None
    other = dft.step_walls({**refined, "saddle_searches": [{"node": "cyclopropene"}]})
    assert other["prfo"]["over_limit_bool"]  # a search of another node is no measurement
    seen = dft.step_walls(
        {**refined, "saddle_searches": [{"node": dft.TS_NODE, "wall_time_s": 600.0}]}
    )
    assert not seen["prfo"]["missing_bool"] and not seen["prfo"]["over_limit_bool"]
    unrefined = dft.step_walls({"refinements": [], "saddle_searches": [], "evaluations": []})
    assert not unrefined["prfo"]["over_limit_bool"]  # nothing refined: nothing missing
    assert dft.WALL_FACTOR * dft.PM4["step_wall_s"]["prfo"] == 654.0  # the gate is unchanged


STUB_STAGE = StageConfig(kind="ts_opt", engine="pyscf_gpu_cpu", method="stub", basis="def2-SVP")


class StubDftEngine(Engine):
    """A three-atom engine with zero forces and a zero Hessian; it only counts as a real class."""

    tag = "pyscf_gpu_cpu"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}

    def __init__(self) -> None:
        """Build the engine on the stub stage."""
        super().__init__(STUB_STAGE)

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="pyscf_gpu_cpu", version="stub")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        n = len(state.symbols)
        return RawResult(
            energy_hartree=0.0,
            device="cpu",
            forces_hartree_per_bohr=[[0.0] * 3 for _ in range(n)] if forces else None,
            hessian_hartree_per_bohr2=[[0.0] * (3 * n) for _ in range(3 * n)] if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def _observed_search(
    monkeypatch: pytest.MonkeyPatch, optimizer_class: type[PRFOOptimizer], *, via_base: bool
) -> dict[str, Any]:
    """Run one fake TS refinement of ``TS_NODE`` that searches with ``optimizer_class``."""
    state = MolecularState(
        symbols=["C", "C", "H"],
        coordinates=[[0.0, 0.0, 0.0], [1.4, 0.0, 0.0], [0.0, 1.0, 0.0]],
        charge=0,
        spin_multiplicity=2,
    )
    engine = StubDftEngine()

    def fake_find_saddle(self: PRFOOptimizer, *args: Any, **kwargs: Any) -> str:
        engine.evaluate(state, forces=True, hessian=True)
        engine.evaluate(state, forces=True, hessian=False)
        if via_base:  # a subclass that reaches the wrapped base method inside its own search
            PRFOOptimizer.find_saddle(self, *args, **kwargs)
        return "searched"

    def fake_base_find_saddle(self: PRFOOptimizer, *args: Any, **kwargs: Any) -> str:
        engine.evaluate(state, forces=True, hessian=False)
        return "base"

    def fake_refinement(node_id: str, level: Any, store: Any, job: Any) -> str:
        optimizer_class().find_saddle(state, engine)
        engine.evaluate(state, forces=True, hessian=True)  # the TS frequency Hessian, after it
        return "refined"

    monkeypatch.setitem(ENGINE_CLASSES, "stub", StubDftEngine)
    monkeypatch.setattr(PRFOOptimizer, "find_saddle", fake_base_find_saddle)
    if optimizer_class is not PRFOOptimizer:
        monkeypatch.setattr(optimizer_class, "find_saddle", fake_find_saddle)
    monkeypatch.setattr(refine, "run_refinement", fake_refinement)
    level = SimpleNamespace(level_id="m062x", kind="ts_refine")
    with dft.engine_observer() as seen:
        refinement: Any = refine.run_refinement  # the observer's wrap of the fake above
        refinement(dft.TS_NODE, level, None, None)
    return dict(seen)


def test_the_observer_records_a_noise_aware_search_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """The DFT level's search is timed, flags its evaluations, and is not counted twice (F1)."""
    seen = _observed_search(monkeypatch, NoiseAwarePRFOOptimizer, via_base=True)
    assert [s["node"] for s in seen["saddle_searches"]] == [dft.TS_NODE]
    in_search = [e["in_saddle_search_bool"] for e in seen["evaluations"]]
    assert in_search == [True, True, True, False]  # 2 + 1 inside (via the base), the final Hessian
    walls = dft.step_walls(seen)
    assert walls["prfo"]["wall_time_s"] is not None
    assert not walls["prfo"]["missing_bool"]
    assert walls["ts_frequency"]["wall_time_s"] is not None  # only the evaluation after the search


def test_the_observer_still_records_the_base_search(monkeypatch: pytest.MonkeyPatch) -> None:
    """The base wrap stays, so command 1's and every UMA search's facts are unchanged."""
    seen = _observed_search(monkeypatch, PRFOOptimizer, via_base=False)
    assert [s["node"] for s in seen["saddle_searches"]] == [dft.TS_NODE]
    assert [e["in_saddle_search_bool"] for e in seen["evaluations"]] == [True, False]


def test_the_observer_restores_both_search_methods(monkeypatch: pytest.MonkeyPatch) -> None:
    """Leaving the observer puts both ``find_saddle`` methods back."""
    before = (PRFOOptimizer.find_saddle, NoiseAwarePRFOOptimizer.find_saddle)
    with dft.engine_observer():
        assert PRFOOptimizer.find_saddle is not before[0]
        assert NoiseAwarePRFOOptimizer.find_saddle is not before[1]
    assert (PRFOOptimizer.find_saddle, NoiseAwarePRFOOptimizer.find_saddle) == before


# --- The three engine commands -------------------------------------------------------------------


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.mlip_uma
def test_dft_command_uma() -> None:
    """Command 1: the UMA levels only, on a fresh store; the lowest member is recorded."""
    plan = dft.opt_levels_plan(dft.full_plan())
    run = dft.run_command("uma", plan)
    record, facts = run["record"], run["facts"]
    member = dft.lowest_member(record)
    dft.dump(run["out"] / "lowest_uma_member.json", member)
    print(f"\numa: {json.dumps({'member': member, 'resources': facts['resources']})}")
    assert facts["node_statuses"] == {n: "computed" for n in sorted(record.nodes)}
    assert facts["engines_constructed"].get(dft.DFT_ENGINE, 0) == 0


@pytest.mark.e2e
@pytest.mark.slow
@pytest.mark.gpu
@pytest.mark.mlip_uma
def test_dft_command_dft() -> None:
    """Command 2: the full plan on the same store; G9 gated, the rest reported."""
    plan = dft.full_plan()
    run = dft.run_command("dft", plan)
    record, facts, out = run["record"], run["facts"], run["out"]
    dft.write_run(out, plan, record)
    with ArtifactStore(dft.store_path()) as store:
        ts = dft.ts_result(record, plan, store)
        reactants = dft.reactant_rows(record, store)
    gates = dft.judge_g9(ts, reactants, facts)
    gates["items"]["uma_all_cache_hits"] = dft.uma_all_cached(facts)
    if not gates["items"]["uma_all_cache_hits"]["passed_bool"]:
        gates["status"] = "fail"
    walls = dft.step_walls(facts)
    gates["step_walls_vs_pm4"] = walls
    report = dft.report_values(record, plan, ts, reactants, facts)
    dft.dump(out / "gates.json", gates)
    dft.dump(out / "report.json", {**report, "ts": ts, "reactants": reactants})
    if "final_state" in ts:
        comment = "TS1a_n M06-2X/6-31G(d) cartesian d, eta P-RFO from the lowest UMA member"
        (out / "ts1a_n.m062x.xyz").write_text(
            dft.xyz_text(ts["final_state"], comment), encoding="utf-8"
        )
    (out / "README.md").write_text(dft.readme_text(["uma", "dft", "rerun"]), encoding="utf-8")
    dft.dump(v080.state_dir() / "dft_gates.json", gates)
    print(f"\ndft: gates {json.dumps(dft.scrub(gates))}")
    print(f"dft: report {json.dumps(dft.scrub(report))}")
    assert gates["status"] == "pass", {
        k: v for k, v in gates["items"].items() if not v["passed_bool"]
    }
    over = {k: v for k, v in walls.items() if v["over_limit_bool"]}
    assert not over, f"steps over 3 x PM4's wall (stop and report): {over}"


@pytest.mark.e2e
@pytest.mark.slow
def test_dft_command_rerun() -> None:
    """Command 3: the same plan on the same store is all hits and builds no engine."""
    plan = dft.full_plan()
    earlier = dft.saved_run("dft")
    gates = json.loads((v080.state_dir() / "dft_gates.json").read_text(encoding="utf-8"))
    run = dft.run_command("rerun", plan)
    verdict = dft.judge_all_hit(run["facts"], dft.projection_equal(earlier, run["record"]))
    gates["items"]["all_hit_rerun"] = verdict
    if not verdict["passed_bool"]:
        gates["status"] = "fail"
    dft.dump(run["out"] / "gates.json", gates)
    print(f"\nrerun: {json.dumps(dft.scrub(verdict))}")
    assert verdict["passed_bool"], verdict["evidence"]
    assert gates["status"] == "pass", gates["items"]
