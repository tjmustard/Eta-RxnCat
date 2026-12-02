"""An all-C-C run is byte-equal with and without the element-pair window table (slice 08).

Outside Tier 5 every committed forming bond is C-C (64 across the e2e8 plans and the v0.8.0
fixtures), and C-C has no table entry. So the toy run's projection, its stored validation rows and
its ``SchedulerRun`` bytes are the same with the table as shipped and with it emptied, and its
validations carry no window field. ``plan_sha256`` has no new input: no plan field exists.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from test_scheduler import SurfaceEngine, run, store_rows, toy_plan
from test_scheduler import stubs as _stubs  # noqa: F401  (the autouse fixture of the toy harness)

import eta_rxncat.core.ts_models as ts_models
import eta_rxncat.orchestrator.ts as ts_module
from eta_rxncat.core import SchedulerRun, TSValidation
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection


def without_wall_times(value: Any) -> Any:
    """``value`` with every ``*wall_time_s`` entry dropped, recursively."""
    if isinstance(value, dict):
        return {k: without_wall_times(v) for k, v in value.items() if not k.endswith("wall_time_s")}
    if isinstance(value, list):
        return [without_wall_times(v) for v in value]
    return value


def diff_paths(left: Any, right: Any, path: str = "") -> list[str]:
    """The JSON paths at which two documents differ."""
    if isinstance(left, dict) and isinstance(right, dict):
        return [
            found
            for key in sorted(set(left) | set(right))
            for found in diff_paths(left.get(key), right.get(key), f"{path}/{key}")
        ]
    if isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        return [
            found
            for index, (a, b) in enumerate(zip(left, right, strict=True))
            for found in diff_paths(a, b, f"{path}[{index}]")
        ]
    return [] if left == right else [path]


def run_bytes(path: Path) -> tuple[bytes, bytes, list[tuple[str, str, str, bytes]], str]:
    """The projection bytes, the ``SchedulerRun`` bytes, the store rows and the plan digest."""
    record = run(toy_plan(), path)
    assert isinstance(record, SchedulerRun)
    dumped = without_wall_times(json.loads(record.model_dump_json()))
    return (
        canonical_json(result_projection(record)),
        canonical_json(dumped),
        store_rows(path),
        record.plan_sha256,
    )


def test_an_all_c_c_run_is_byte_equal_with_and_without_the_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Projection, record, stored rows and digest do not move when the table is emptied."""
    shipped = run_bytes(tmp_path / "shipped.sqlite")
    assert SurfaceEngine.evaluations > 0
    monkeypatch.setattr(ts_models, "FORMING_DISTANCE_WINDOWS_ANGSTROM", {})
    emptied = run_bytes(tmp_path / "emptied.sqlite")
    assert shipped[0] == emptied[0], "result_projection bytes moved"
    assert shipped[1] == emptied[1], diff_paths(json.loads(shipped[1]), json.loads(emptied[1]))
    assert shipped[2] == emptied[2], "stored rows moved"
    assert shipped[3] == emptied[3], "plan_sha256 moved"


def test_the_toy_run_validates_c_c_bonds_and_records_no_window_field(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The run does call the validator on its TS rows, all C-C, and no verdict has a window."""
    verdicts: list[TSValidation] = []
    real = ts_module.validate_transition_state

    def spy(*args: Any, **kwargs: Any) -> TSValidation:
        verdict = real(*args, **kwargs)
        verdicts.append(verdict)
        return verdict

    monkeypatch.setattr(ts_module, "validate_transition_state", spy)
    path = tmp_path / "s.sqlite"
    record = run(toy_plan(), path)
    assert verdicts, "the toy run never reached the validator"
    for verdict in verdicts:
        assert verdict.forming_windows_angstrom == {} and verdict.forming_window_sources == {}
        assert "forming_window" not in verdict.model_dump_json()
    assert b"forming_window" not in record.model_dump_json().encode()
    assert not any(b"forming_window" in payload for _, _, _, payload in store_rows(path))
