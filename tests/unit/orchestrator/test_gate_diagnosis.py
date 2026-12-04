"""``tests/e2e/gate_diagnosis.py`` on the toy harness (v0.10.0 slice 09, R23b; CPU only)."""

import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from test_scheduler import run, toy_plan
from test_scheduler import stubs as _stubs  # noqa: F401  (the autouse fixture of the toy harness)
from test_ts_ensemble import FORMING

from eta_rxncat.core import RunPlan, SchedulerRun, TSValidationOptions
from eta_rxncat.orchestrator.scheduler import canonical_json

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import gate_diagnosis  # noqa: E402

PLAN_BONDS = {f"{i}-{j}" for i, j in FORMING}


def toy_run(
    tmp_path: Path, endo: Sequence[str] = ("seed",), exo: Sequence[str] = ("costly",)
) -> Any:
    """A toy run with its plan, record and store written under ``tmp_path``."""
    plan = toy_plan(endo=endo, exo=exo)
    record = run(plan, tmp_path / "s.sqlite")
    (tmp_path / "plan.json").write_bytes(canonical_json(plan.model_dump(mode="json")))
    return plan, record


def diagnose(tmp_path: Path, record: SchedulerRun, node: str) -> tuple[int, dict[str, Any] | None]:
    """Run the command on ``record``; return its exit code and the file it wrote."""
    (tmp_path / "scheduler_run.json").write_text(record.model_dump_json())
    out = tmp_path / "gate_diagnosis.json"
    out.unlink(missing_ok=True)
    code = gate_diagnosis.main(
        [
            "--record",
            str(tmp_path / "scheduler_run.json"),
            "--store",
            str(tmp_path / "s.sqlite"),
            "--plan",
            str(tmp_path / "plan.json"),
            "--node",
            node,
            "--out",
            str(out),
        ]
    )
    return code, json.loads(out.read_text()) if out.exists() else None


def with_samples(record: SchedulerRun, node: str, samples: list[dict[str, Any]]) -> SchedulerRun:
    """``record`` with the sample list of ``node``'s TS unit replaced."""
    data = record.model_dump(mode="json")
    for unit in data["ts_units"]:
        if unit["node_id"] == node:
            unit["samples"] = samples
    return SchedulerRun.model_validate(data)


def seed_sample(record: SchedulerRun, node: str) -> dict[str, Any]:
    """The dumped seed sample of ``node``'s TS unit."""
    (unit,) = [u for u in record.ts_units if u.node_id == node]
    return unit.samples[0].model_dump(mode="json")


def test_a_failed_seed_gives_its_reasons(tmp_path: Path) -> None:
    """Two imaginary modes: the diagnosis says so and both gate sets fail."""
    plan, record = toy_run(tmp_path, endo=("two_imag",))
    assert record.nodes["TSn"].status == "failed"
    code, found = diagnose(tmp_path, record, "TSn")
    assert code == 0 and found is not None
    assert found["validation"]["passed_bool"] is False
    assert "multiple_imaginary_modes" in found["validation"]["reasons"]
    assert set(found["validation"]["forming_distances_angstrom"]) == PLAN_BONDS
    assert {e: g["passed_bool"] for e, g in found["member_gates"].items()} == {
        "xtb_subprocess": False,
        "uma_direct": False,
    }
    assert found["derived_offline"]
    assert found["source"]["frequency_key"] == seed_sample(record, "TSn")["frequency_key"]
    assert found["source"]["plan_sha256"] == record.plan_sha256
    assert len(found["source"]["scheduler_run_sha256"]) == 64


def test_the_two_gate_sets_differ_on_a_distance_only_failure(tmp_path: Path) -> None:
    """The toy bonds sit outside a narrowed window: the full set fails, the core set passes."""
    plan, record = toy_run(tmp_path)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            gate_diagnosis,
            "validate_transition_state",
            _narrowed(gate_diagnosis.validate_transition_state),
        )
        code, found = diagnose(tmp_path, record, "TSn")
    assert code == 0 and found is not None
    assert found["validation"]["reasons"] == ["forming_distance_out_of_window"]
    assert found["member_gates"]["xtb_subprocess"]["passed_bool"] is True
    assert found["member_gates"]["uma_direct"]["passed_bool"] is False


def _narrowed(real: Any) -> Any:
    """The validator with a global distance window that no toy bond (all default) is inside."""

    def validate(*args: Any, **kwargs: Any) -> Any:
        narrow = TSValidationOptions(
            forming_distance_min_angstrom=5.0, forming_distance_max_angstrom=6.0
        )
        return real(*args, **kwargs, options=narrow)

    return validate


def test_a_passing_seed_passes(tmp_path: Path) -> None:
    """The chosen toy TS: passed, over the plan's forming bonds."""
    plan, record = toy_run(tmp_path)
    assert record.nodes["TSn"].status == "computed"
    code, found = diagnose(tmp_path, record, "TSn")
    assert code == 0 and found is not None
    assert found["validation"]["passed_bool"] is True
    assert set(found["validation"]["forming_distances_angstrom"]) == PLAN_BONDS
    assert all(g["passed_bool"] for g in found["member_gates"].values())


def test_two_candidate_rows_judge_the_gates_own_row(tmp_path: Path) -> None:
    """Other samples' passing rows, before and after the seed, do not replace the seed's row."""
    plan, record = toy_run(tmp_path, endo=("two_imag",), exo=("seed",))
    seed = seed_sample(record, "TSn")
    other = seed_sample(record, "TSx")["frequency_key"]
    assert other and other != seed["frequency_key"]
    extra = [{**seed, "index": k, "source": f"perturb:{k}", "frequency_key": other} for k in (1, 2)]
    code, found = diagnose(tmp_path, with_samples(record, "TSn", [extra[0], seed, extra[1]]), "TSn")
    assert code == 0 and found is not None
    assert found["source"]["frequency_key"] == seed["frequency_key"]
    assert found["validation"]["passed_bool"] is False


@pytest.mark.parametrize("broken", ["no_key", "not_in_store", "no_seed", "two_seeds"])
def test_a_row_that_cannot_be_named_exits_1(tmp_path: Path, broken: str) -> None:
    """No key, a key the store lacks, no seed or two seeds: refused, nothing written."""
    plan, record = toy_run(tmp_path)
    seed = seed_sample(record, "TSn")
    samples = {
        "no_key": [{**seed, "frequency_key": None}],
        "not_in_store": [{**seed, "frequency_key": "0" * 64}],
        "no_seed": [{**seed, "index": 1, "source": "perturb:1"}],
        "two_seeds": [seed, seed],
    }[broken]
    code, found = diagnose(tmp_path, with_samples(record, "TSn", samples), "TSn")
    assert (code, found) == (1, None)


def test_a_record_of_another_plan_exits_1(tmp_path: Path) -> None:
    """The record's plan_sha256 must be the plan's."""
    plan, record = toy_run(tmp_path)
    other = RunPlan.model_validate({**plan.model_dump(mode="json"), "selectivity_kind": "ee"})
    (tmp_path / "plan.json").write_bytes(canonical_json(other.model_dump(mode="json")))
    code, found = diagnose(tmp_path, record, "TSn")
    assert (code, found) == (1, None)


def test_a_node_without_a_ts_unit_exits_1(tmp_path: Path) -> None:
    """A species node has no gate to diagnose."""
    plan, record = toy_run(tmp_path)
    assert diagnose(tmp_path, record, "R") == (1, None)
