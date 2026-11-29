"""``eta-rxncat run`` on a fake-engine plan, through the engine seam of ``main`` (v0.8.0)."""

import json
import sys
from pathlib import Path
from typing import Any

import pytest

from eta_rxncat import cli, review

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
from eta_rxncat.optimize import (  # noqa: E402
    OptimizerInputError,
    OptimizerUnavailableError,
    OptimizerWorkerDiedError,
    OptimizerWorkerError,
)
from eta_rxncat.orchestrator._runlock import (  # noqa: E402
    UnsupportedStoreFilesystemError,
    acquire,
)
from eta_rxncat.orchestrator.run_plan import load_run_plan  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    canonical_run_data_json,
    export_scheduler_run,
    read_run_data,
)
from eta_rxncat.review.export import _size  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402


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


@pytest.mark.parametrize(
    "error",
    [
        OptimizerWorkerError("PRIVATE-VALUE"),
        OptimizerInputError("PRIVATE-VALUE"),
        OptimizerWorkerDiedError(-9),
        OptimizerUnavailableError("PRIVATE-VALUE"),
    ],
    ids=lambda error: type(error).__name__,
)
def test_an_optimizer_error_prints_its_type_only(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
) -> None:
    """A propagated ``OptimizerError`` (R65): one code line, exit 1, no traceback, no record."""

    def raising(*args: Any, **kwargs: Any) -> Any:
        raise error

    monkeypatch.setattr(module, "run_plan", raising)
    assert call(write_plan(tmp_path), tmp_path / "s.sqlite") == 1
    captured = capsys.readouterr()
    assert captured == ("", f"error: optimizer_error:{type(error).__name__}\n")
    assert "Traceback" not in captured.err
    assert not (tmp_path / "scheduler_run.json").exists()


def export_unbudgeted(out: Path, plan: Path, store: Path) -> bytes:
    """The ``run_data.json`` bytes of the written record with no trajectory budget."""
    record = SchedulerRun.model_validate_json((out / "scheduler_run.json").read_bytes())
    with ArtifactStore(store) as opened:
        data = export_scheduler_run(record, load_run_plan(plan), opened)
    return canonical_run_data_json(data)


def strides(data: Any) -> list[int]:
    """The decimation stride of every present trajectory."""
    return [t.decimation_stride for t in data.trajectories if hasattr(t, "decimation_stride")]


def test_run_out_under_the_budget_is_the_unbudgeted_export(tmp_path: Path) -> None:
    """A small run: byte-equal to the export without a budget (R65)."""
    plan, store, out = write_plan(tmp_path), tmp_path / "s.sqlite", tmp_path / "out"
    assert call(plan, store, out) == 0
    written = (out / "run_data.json").read_bytes()
    assert written == export_unbudgeted(out, plan, store)
    assert set(strides(read_run_data(written))) == {1}


def test_run_out_passes_the_bundle_budget_and_decimates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Over the budget, ``run_data.json`` keeps every n-th frame (R65).

    The run is a stub too small for 10 MB, so the budget the CLI reads is lowered to one byte
    under the full trajectories' size.
    """
    assert review.TRAJECTORY_BYTE_BUDGET == 10_000_000
    plan, store, full = write_plan(tmp_path), tmp_path / "s.sqlite", tmp_path / "full"
    assert call(plan, store, full) == 0
    whole = read_run_data((full / "run_data.json").read_bytes())
    size = _size(whole.trajectories)
    monkeypatch.setattr(review, "TRAJECTORY_BYTE_BUDGET", size - 1)
    out = tmp_path / "out"
    assert call(plan, store, out) == 0  # a rerun of the cached rows
    data = read_run_data((out / "run_data.json").read_bytes())
    assert max(strides(data)) > 1
    assert _size(data.trajectories) <= size - 1


def test_a_missing_plan_file_prints_its_type_only(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An unreadable plan: the error type, no path."""
    assert call(tmp_path / "gone.json", tmp_path / "s.sqlite") == 1
    assert capsys.readouterr().err == "error: FileNotFoundError\n"


def test_run_needs_a_store(tmp_path: Path) -> None:
    """A missing required flag is a usage error."""
    assert cli.main(["run", str(write_plan(tmp_path))]) == 2
