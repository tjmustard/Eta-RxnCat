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
from typing import Any

import pytest
import v080
import v080_dft as dft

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
