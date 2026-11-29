"""Offline checks of the slice 14 helpers (``v080``): comparison rules, observer, HF-13 verdict.

No engine runs. The comparison is fed TJ's promoted v0.6.0 files (read only) as both sides; the
structures behind them are Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642,
DOI 10.1021/ja408437u, and the free energies are quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18,
9955, DOI 10.1002/chem.201200497).
"""

import copy
import sys
import time
from collections.abc import Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import v080

from eta_rxncat.optimize.errors import OptimizerStallError
from eta_rxncat.optimize.worker_client import WorkerClient

sys.path.append(str(Path(__file__).resolve().parents[1] / "unit" / "orchestrator"))
from test_resume_toy import install, resume_plan
from test_resume_toy import run as toy_run

PAIRS = [(name, recipe) for name in ("t4_unmapped", "t4_mapped") for recipe in ("xtb", "uma")]


def _fragment(fixture: Mapping[str, Any]) -> dict[str, Any]:
    out = {
        "pathways": copy.deepcopy(fixture["pathways"]),
        "score": copy.deepcopy(fixture["score"]),
        "reactants": copy.deepcopy(fixture["reactants"]),
    }
    if "pruning" in fixture:
        out["pruning"] = copy.deepcopy(fixture["pruning"])
        out["checks"] = {
            "tier_gates": {
                "pruning_g6": {"branch": fixture["checks"]["tier_gates"]["pruning_g6"]["branch"]}
            }
        }
    return out


def _compare(name: str, recipe: str, mutate: Any = None, relaxed: tuple[str, ...] = ()) -> Any:
    fixture_name = f"{name}.{recipe}.json"
    fixture = v080.load_fixture(fixture_name)
    fragment = _fragment(fixture)
    if mutate is not None:
        mutate(fragment)
    return v080.compare_g10(fragment, fixture, recipe, fixture_name, relaxed)


@pytest.mark.parametrize(("name", "recipe"), PAIRS)
def test_a_promoted_file_equals_itself(name: str, recipe: str) -> None:
    """Every comparison passes at zero difference, with all gated keys equal."""
    result = _compare(name, recipe)
    assert result["status"] == "pass", result["mismatches"]
    assert result["stage_keys"]["all_gated_equal_bool"]
    assert result["stage_keys"]["later_stage_differences"] == {
        "seed_ts_opt": [],
        "seed_frequency": [],
        "member_start_sha256": [],
    }
    assert (result["pruning"] is not None) == (name == "t4_mapped")


def _shift_ddg(fragment: dict[str, Any], delta: float) -> None:
    fragment["score"]["ddG_dagger_kcal_mol"] += delta


@pytest.mark.parametrize(
    ("recipe", "delta", "status"), [("xtb", 0.02, "fail"), ("uma", 0.5, "pass")]
)
def test_the_ddg_bound_is_the_recipes(recipe: str, delta: float, status: str) -> None:
    """TJ's 0.01 (GFN2) and 0.75 (UMA) kcal/mol."""
    result = _compare("t4_unmapped", recipe, lambda f: _shift_ddg(f, delta))
    assert result["status"] == status, result["mismatches"]


def test_a_member_free_energy_outside_the_energy_bound_fails() -> None:
    """A member G moved by 2e-5 Eh fails; 5e-6 Eh passes."""

    def move(fragment: dict[str, Any], by: float) -> None:
        fragment["pathways"]["endo"]["ensemble"]["members"][0]["G_hartree"] += by

    failed = _compare("t4_unmapped", "xtb", lambda f: move(f, 2e-5))
    assert failed["status"] == "fail"
    assert "member_G.endo" in failed["mismatches"]
    assert _compare("t4_unmapped", "xtb", lambda f: move(f, 5e-6))["status"] == "pass"


@pytest.mark.parametrize(
    ("reason", "status"),
    [("pre_relax_failed:OptimizerStallError", "pass"), ("ts_search_failed:x", "fail")],
)
def test_only_a_timeout_or_stall_explains_a_member_count(reason: str, status: str) -> None:
    """R28/R57: an extra member lost to a stall is reported; any other count change fails."""

    def drop(fragment: dict[str, Any]) -> None:
        ensemble = fragment["pathways"]["exo"]["ensemble"]
        extra = copy.deepcopy(ensemble["members"][0])
        ensemble["members"].append(extra)
        ensemble["excluded"].append(
            {"index": 99, "source": "perturb:99", "reason": reason, "pre_relax_wall_time_s": 1.0}
        )

    result = _compare("t4_unmapped", "xtb", drop)
    assert result["status"] == status, result["mismatches"]


def test_pruning_and_first_stage_keys_are_gated_unless_the_start_was_relaxed() -> None:
    """A changed pruned list or seed key fails; a relaxed pathway's seed key is only reported."""

    def prune(fragment: dict[str, Any]) -> None:
        fragment["pruning"]["decisions"][0]["pruned_node_ids"] = ["downstream_exo_minor"]

    def key(fragment: dict[str, Any]) -> None:
        fragment["pathways"]["exo"]["seed_ts"]["keys"]["ts_opt"] = "0" * 64

    assert "pruning.pruned_node_ids" in _compare("t4_mapped", "uma", prune)["mismatches"]
    assert "first_stage_keys" in _compare("t4_mapped", "uma", key)["mismatches"]
    relaxed = _compare("t4_mapped", "uma", key, relaxed=("exo",))
    assert relaxed["status"] == "pass"
    assert relaxed["stage_keys"]["later_stage_differences"]["seed_ts_opt"] == ["exo"]


# --- The observer (lead ruling A: it only reads) ---------------------------------------------


def test_the_observer_passes_results_and_errors_through_and_notes_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Same arguments in, same object out, same exception raised; the turn and request noted."""
    seen: list[tuple[Any, ...]] = []
    message = (b"d", b"body")
    request = {"symbols": ["H"], "coordinates_angstrom": [[0.0, 0.0, 0.0]]}
    error = OptimizerStallError("inactivity", 90.0, 91.0, dict(request))

    def turn(client: Any, kind: str, budget: float, sent: float, req: Mapping[str, Any]) -> Any:
        seen.append((client, kind, budget, sent, req))
        if kind == "inactivity":
            raise error
        return message

    monkeypatch.setattr(WorkerClient, "_turn", turn)
    client = object()
    sent = time.monotonic()
    passed: dict[str, Any] = {}
    with v080.WorkerObserver() as observer:
        out = WorkerClient._turn(client, "startup", 60.0, sent, passed)  # type: ignore[arg-type]
        with pytest.raises(OptimizerStallError) as raised:
            WorkerClient._turn(client, "inactivity", 90.0, sent, request)  # type: ignore[arg-type]
    assert out is message
    assert raised.value is error
    assert seen[0][:4] == (client, "startup", 60.0, sent)
    assert seen[0][4] is passed
    assert seen[1][4] is request
    assert WorkerClient._turn is turn  # restored
    report = observer.report()
    assert report["turns_by_budget_kind"] == {"startup": 1}
    assert report["stalls"] == [
        {"budget_kind": "inactivity", "budget_s": 90.0, "last_gap_s": 91.0, "request": request}
    ]


# --- The HF-13 verdict -------------------------------------------------------------------------


class _Dumped(SimpleNamespace):
    def model_dump(self, mode: str = "python") -> dict[str, Any]:
        return dict(self.__dict__)


def _hf13(**changes: Any) -> dict[str, Any]:
    stall = _Dumped(
        node_id="TS1b_x",
        level_id="uma",
        sample_index=1,
        code=v080.STALL_REASON,
        budget_kind="inactivity",
        budget_s=90.0,
        last_gap_s=changes.get("gap", 90.5),
        wall_time_s=95.0,
        stage_kind="constrained_preopt",
    )
    excluded = [_Dumped(index=1, reason=v080.STALL_REASON)]
    ensemble = _Dumped(excluded=excluded, members=[_Dumped(index=0)], merges=[], failed_reason=None)
    ensemble.model_dump = lambda mode="python": {"excluded": [{"reason": v080.STALL_REASON}]}  # type: ignore[method-assign]
    samples = [
        SimpleNamespace(index=0, pre_relax_key="a"),
        SimpleNamespace(index=1, pre_relax_key="b"),
        *changes.get("unjudged", []),
    ]
    unit = SimpleNamespace(
        node_id="TS1b_x",
        level_id="uma",
        samples=samples,
        ensemble=ensemble,
        stall_cap_reached_bool=False,
    )
    record = SimpleNamespace(stalls=[stall], ts_units=[unit], nodes={})
    entry = {**stall.model_dump(), "template_id": "TS1b_x"}
    data = {"run_summary": {"stalls": changes.get("entries", [entry])}}
    captured = changes.get(
        "captured", [{"last_gap_s": stall.last_gap_s, "request": {"symbols": ["C"]}}]
    )
    observer = {"stalls": captured, "max_gap_s_by_budget_kind": {"inactivity": 4.0}}
    return v080.judge_hf13(record, data, observer, changes.get("rows", {"a"}))  # type: ignore[arg-type]


def test_a_stall_killed_in_budget_and_left_uncached_holds_the_cure() -> None:
    """Every condition met: one stall, 95 s lost."""
    verdict = _hf13()
    assert verdict["status"] == "pass", verdict["problems"]
    assert verdict["n_stalls"] == 1
    assert verdict["time_lost_to_stalls_s"] == 95.0


@pytest.mark.parametrize(
    ("changes", "word"),
    [
        ({"rows": {"a", "b"}}, "no_store_row"),
        ({"gap": 96.0}, "killed_within_budget"),
        ({"entries": []}, "stall_entry"),
        ({"captured": [{"last_gap_s": 90.5, "request": {}}]}, "request_captured"),
        ({"captured": []}, "observer saw 0 stalls"),
        ({"unjudged": [SimpleNamespace(index=2, pre_relax_key="c")]}, "not every sample"),
    ],
)
def test_each_missing_condition_fails_the_verdict(changes: dict[str, Any], word: str) -> None:
    """One broken condition at a time."""
    verdict = _hf13(**changes)
    assert verdict["status"] == "fail"
    assert any(word in p for p in verdict["problems"]), verdict["problems"]


def test_in_worker_job_is_false_outside_a_worker_run() -> None:
    """The kill condition needs a live geomeTRIC job on the stack."""
    assert v080._in_worker_job() is False


def test_the_interrupted_task_is_the_partly_done_worker_job_task() -> None:
    """Not the first task in record order, nor a partly done ``ts_opt`` of the same unit."""

    def record(*calls: tuple[str, str, int]) -> Any:
        tasks = [SimpleNamespace(task_id=i, stage_kind=k, engine_calls=n) for i, k, n in calls]
        return SimpleNamespace(tasks=tasks)

    before = record(
        ("a", "ts_opt", 28), ("b", "constrained_preopt", 302), ("c", "geometry_opt", 29)
    )
    after = record(("a", "ts_opt", 12), ("b", "constrained_preopt", 240), ("c", "geometry_opt", 29))
    assert v080.interrupted_task(before, after).task_id == "b"
    with pytest.raises(AssertionError):
        v080.interrupted_task(before, before)


# --- The unit runner, dry: the offline toy plan on the fake engine ------------------------------


def test_run_unit_writes_its_candidates_and_judges_a_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``run_unit``, the exporter, the readers and the HF-13 verdict on a real ``SchedulerRun``."""

    def patch(target: Any, name: str, value: Any) -> None:
        if isinstance(target, dict):
            monkeypatch.setitem(target, name, value)
        else:
            monkeypatch.setattr(target, name, value)

    install(patch)
    monkeypatch.setattr(v080, "run_plan", toy_run)
    monkeypatch.setenv("ETA_RXNCAT_ACCEPTANCE", "1")
    monkeypatch.setenv("TMPDIR", "/var/tmp")  # only checked: the toy run starts no worker
    monkeypatch.setenv("ETA_RXNCAT_V080_STATE", str(tmp_path / "state"))
    monkeypatch.setenv("ETA_RXNCAT_CANDIDATE_DIR", str(tmp_path / "candidates"))
    for name in v080.THREAD_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    unit = v080.run_unit("dry", resume_plan())
    written = sorted(p.name for p in (tmp_path / "candidates" / "dry").iterdir())
    assert written == ["plan.json", "run_data.json", "scheduler_run.json", "worker_turns.json"]
    facts = unit["facts"]
    assert facts["engine_calls_hooked"] == facts["engine_calls_in_tasks"] > 0
    assert set(facts["codes"]["stall_codes"].values()) == {0}
    verdict = v080.judge_hf13(
        unit["record"],
        unit["run_data"],
        unit["observer"],
        v080.pre_relax_keys(unit["store_path"]),
    )
    assert verdict["status"] == "pass", verdict["problems"]
    assert sum(v080.row_counts(unit["store_path"]).values()) > 0
    with pytest.raises(AssertionError, match="fresh store"):
        v080.run_unit("dry", resume_plan())
