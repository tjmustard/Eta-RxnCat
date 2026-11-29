"""``eta-rxncat run`` on a fake-engine plan, through the engine seam of ``main`` (v0.8.0)."""

import json
import sys
from pathlib import Path
from typing import Any

import pytest

from eta_rxncat import cli

sys.path.insert(0, str(Path(__file__).parents[1] / "orchestrator"))

from test_scheduler import (  # noqa: E402
    SurfaceEngine,
    factory,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

import eta_rxncat.orchestrator.scheduler as module  # noqa: E402
from eta_rxncat.core import SchedulerRun  # noqa: E402
from eta_rxncat.engines import EngineUnavailableError  # noqa: E402
from eta_rxncat.orchestrator._runlock import (  # noqa: E402
    UnsupportedStoreFilesystemError,
    acquire,
)
from eta_rxncat.review import read_run_data  # noqa: E402


def write_plan(tmp_path: Path, data: dict[str, Any] | None = None) -> Path:
    """The toy plan (or ``data``) as a JSON plan file."""
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data or toy_plan().model_dump(mode="json")))
    return path


def call(plan: Path, store: Path, out: Path | None = None) -> int:
    """``main(["run", ...])`` on the fake engine."""
    argv = ["run", str(plan), "--store", str(store)]
    if out is not None:
        argv += ["--out", str(out)]
    return cli.main(argv, _engine_factory=factory)


def test_a_run_writes_the_record_and_the_run_data(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Exit 0; both files; a pruned node is data, not a failure."""
    out = tmp_path / "out"
    assert call(write_plan(tmp_path), tmp_path / "s.sqlite", out) == 0
    assert capsys.readouterr() == (f"OK {out}\n", "")
    record = SchedulerRun.model_validate_json((out / "scheduler_run.json").read_bytes())
    assert record.nodes["Dx"].status == "pruned"
    data = read_run_data((out / "run_data.json").read_bytes())
    assert data.network is not None and data.run_summary is not None


def test_without_out_only_the_record_is_written_beside_the_store(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """No ``--out``: ``scheduler_run.json`` beside the store and no run data."""
    work = tmp_path / "work"
    work.mkdir()
    assert call(write_plan(tmp_path), work / "s.sqlite") == 0
    assert (work / "scheduler_run.json").is_file()
    assert not (work / "run_data.json").exists()


def test_a_failed_node_still_exits_zero(tmp_path: Path) -> None:
    """A failed node is the run's record."""
    plan = toy_plan(exo=("fail",)).model_dump(mode="json")
    assert call(write_plan(tmp_path, plan), tmp_path / "s.sqlite") == 0


def test_a_binding_refusal_is_its_code(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """``PlanBindingError``: one code line."""
    data = toy_plan().model_dump(mode="json")
    data["opt_level_ids"] = ["nowhere"]
    assert call(write_plan(tmp_path, data), tmp_path / "s.sqlite") == 1
    assert capsys.readouterr() == ("", "error: unknown_level:nowhere\n")


def test_an_invalid_plan_prints_locations_and_types_only(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """R51: a pydantic error shows no input value and no message."""
    data = toy_plan().model_dump(mode="json")
    data["ts_fallback_bool"] = "PRIVATE-VALUE"
    assert call(write_plan(tmp_path, data), tmp_path / "s.sqlite") == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "error: invalid_plan\nts_fallback_bool: bool_parsing\n"


def test_a_store_in_use_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """``StoreInUseError``."""
    store = tmp_path / "s.sqlite"
    with acquire(store):
        assert call(write_plan(tmp_path), store) == 1
    assert capsys.readouterr().err == "error: store_in_use\n"


def test_a_network_filesystem_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """``UnsupportedStoreFilesystemError``."""

    def refuse(path: Path) -> Any:
        raise UnsupportedStoreFilesystemError(f"{path} is on nfs")

    monkeypatch.setattr(module, "acquire", refuse)
    assert call(write_plan(tmp_path), tmp_path / "s.sqlite") == 1
    assert capsys.readouterr().err == "error: unsupported_store_filesystem\n"


def test_an_engine_error_prints_its_type_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A propagated ``EngineError``: no message."""

    def unavailable(self: Any, *args: Any, **kwargs: Any) -> Any:
        raise EngineUnavailableError("PRIVATE-VALUE")

    monkeypatch.setattr(SurfaceEngine, "_evaluate", unavailable)
    assert call(write_plan(tmp_path), tmp_path / "s.sqlite") == 1
    assert capsys.readouterr().err == "error: engine_error:EngineUnavailableError\n"


def test_a_missing_plan_file_prints_its_type_only(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An unreadable plan: the error type, no path."""
    assert call(tmp_path / "gone.json", tmp_path / "s.sqlite") == 1
    assert capsys.readouterr().err == "error: FileNotFoundError\n"


def test_run_needs_a_store(tmp_path: Path) -> None:
    """A missing required flag is a usage error."""
    assert cli.main(["run", str(write_plan(tmp_path))]) == 2
