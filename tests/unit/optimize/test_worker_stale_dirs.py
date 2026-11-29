"""The sweep of stale geomeTRIC worker scratch directories (v0.8.0, slice 20, R62).

Offline. Every sweep here runs on a ``tmp_path`` root, and ``TMPDIR`` is set to one, so no test
points it at the host's temporary directory.
"""

import json
import os
import signal
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from test_optimize_geometric import FlakyUFF, distorted_water

from eta_rxncat.optimize import GeometricOptimizer, worker_client
from eta_rxncat.optimize.worker_client import (
    WorkerClient,
    source_root,
    sweep_stale_worker_dirs,
)

HERE = str(Path(__file__).parent)


@pytest.fixture(autouse=True)
def scratch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty ``TMPDIR`` under ``tmp_path`` and a process that has not swept yet."""
    root = tmp_path / "scratch"
    root.mkdir()
    monkeypatch.setenv("TMPDIR", str(root))
    monkeypatch.setattr(worker_client, "_swept_bool", False)
    return root


def dead_pid() -> int:
    """The id of a child that has exited and been reaped."""
    process = subprocess.Popen([sys.executable, "-I", "-c", "pass"])
    process.wait()
    return process.pid


def marked(
    root: Path, pid: int, *, name_pid: int | None = None, drop: str | None = None, **changes: Any
) -> Path:
    """A worker-named directory under ``root`` holding ``pid``'s marker and one file."""
    named = pid if name_pid is None else name_pid
    path = root / f"eta-geometric-worker-{named}-x{len(os.listdir(root))}"
    path.mkdir()
    try:
        ticks = worker_client._start_ticks(pid)
    except OSError:
        ticks = 12345  # a dead process has none left to read
    owner = {
        "pid": pid,
        "boot_id": worker_client._boot_id(),
        "pid_ns": worker_client._pid_namespace(),
        "start_ticks": ticks,
    } | changes
    if drop is not None:
        del owner[drop]
    (path / "owner.json").write_text(json.dumps(owner))
    (path / "left.xyz").write_text("0\n\n")
    return path


def kept(root: Path, path: Path) -> None:
    """The sweep of ``root`` removes nothing and ``path`` stays whole."""
    assert sweep_stale_worker_dirs(root) == 0
    assert path.is_dir() and (path / "left.xyz").is_file()


# --- Removed ---------------------------------------------------------------------------------


def test_a_dead_owners_directory_is_removed(scratch: Path) -> None:
    """Marked, this user's, and the pid is gone."""
    path = marked(scratch, dead_pid())
    assert sweep_stale_worker_dirs(scratch) == 1
    assert not path.exists()


def test_a_reused_pid_is_removed(scratch: Path) -> None:
    """The pid lives, but it started at another time: the owner is gone."""
    path = marked(scratch, os.getpid(), start_ticks=worker_client._start_ticks(os.getpid()) + 1)
    assert sweep_stale_worker_dirs(scratch) == 1
    assert not path.exists()


# --- Kept ------------------------------------------------------------------------------------


def test_a_live_owners_directory_is_kept(scratch: Path) -> None:
    """This process owns it and is alive."""
    kept(scratch, marked(scratch, os.getpid()))


def test_a_foreign_boot_is_kept(scratch: Path) -> None:
    """Another boot's marker proves nothing about this one's processes."""
    kept(scratch, marked(scratch, dead_pid(), boot_id="another-boot"))


def test_a_foreign_pid_namespace_is_kept(scratch: Path) -> None:
    """The pid is only meaningful in its own namespace."""
    kept(scratch, marked(scratch, dead_pid(), pid_ns="pid:[1]"))


def test_an_unmarked_directory_is_kept(scratch: Path) -> None:
    """The older format: a worker name and no marker."""
    for name in ("eta-geometric-worker-abc123", f"eta-geometric-worker-{dead_pid()}-old"):
        (scratch / name).mkdir()
        (scratch / name / "left.xyz").write_text("0\n\n")
    assert sweep_stale_worker_dirs(scratch) == 0
    assert len(list(scratch.glob("*/left.xyz"))) == 2


def test_a_symlink_is_kept_and_its_target_untouched(scratch: Path, tmp_path: Path) -> None:
    """A link named like a worker directory is never followed."""
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    pid = dead_pid()
    target = marked(elsewhere, pid)
    link = scratch / f"eta-geometric-worker-{pid}-link"
    link.symlink_to(target, target_is_directory=True)
    assert sweep_stale_worker_dirs(scratch) == 0
    assert link.is_symlink()
    assert (target / "left.xyz").is_file() and (target / "owner.json").is_file()


def test_a_non_matching_name_is_kept(scratch: Path) -> None:
    """A valid marker under another name, and a directory below the root, are not looked at."""
    pid = dead_pid()
    other = marked(scratch, pid).rename(scratch / f"eta-geometric-{pid}-x")
    nested_root = scratch / "nested"
    nested_root.mkdir()
    nested = marked(nested_root, pid)
    kept(scratch, other)
    assert nested.is_dir()


def test_another_users_directory_is_kept(scratch: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The directory's owner is not the sweeping user."""
    path = marked(scratch, dead_pid())
    uid = os.getuid()
    monkeypatch.setattr(os, "getuid", lambda: uid + 1)
    kept(scratch, path)


def test_a_marker_for_another_pid_is_kept(scratch: Path) -> None:
    """The marker's pid must be the name's."""
    kept(scratch, marked(scratch, dead_pid(), name_pid=os.getpid()))


@pytest.mark.parametrize("field", ["pid", "boot_id", "pid_ns", "start_ticks"])
def test_a_marker_missing_a_field_is_kept(scratch: Path, field: str) -> None:
    """Every field is required."""
    kept(scratch, marked(scratch, dead_pid(), drop=field))


@pytest.mark.parametrize("content", [b"", b"{", b"[]", b"\xff\xfe", b"null"])
def test_an_unparsable_marker_is_kept(scratch: Path, content: bytes) -> None:
    """A marker that does not parse into a mapping."""
    path = marked(scratch, dead_pid())
    (path / "owner.json").write_bytes(content)
    kept(scratch, path)


def test_an_unreadable_marker_is_kept(scratch: Path) -> None:
    """No permission to read it."""
    if os.getuid() == 0:
        pytest.skip("root reads every file")
    path = marked(scratch, dead_pid())
    (path / "owner.json").chmod(0)
    kept(scratch, path)


def test_a_linked_marker_is_kept(scratch: Path, tmp_path: Path) -> None:
    """A marker that is a symlink is not followed."""
    path = marked(scratch, dead_pid())
    target = (path / "owner.json").rename(tmp_path / "owner.json")
    (path / "owner.json").symlink_to(target)
    kept(scratch, path)


def test_an_unreadable_owner_stat_is_kept(scratch: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Not knowing whether the owner lives is not knowing that it died."""
    path = marked(scratch, dead_pid())

    def refuse(pid: int) -> int:
        raise PermissionError("hidden")

    monkeypatch.setattr(worker_client, "_start_ticks", refuse)
    kept(scratch, path)


def test_a_removal_error_keeps_that_directory_only(
    scratch: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One failing removal is caught; the others go."""
    pid = dead_pid()
    stuck, gone = marked(scratch, pid), marked(scratch, pid)
    real = worker_client.shutil.rmtree

    def rmtree(path: str, *args: Any, **kwargs: Any) -> None:
        if Path(path) == stuck:
            raise PermissionError("busy")
        real(path, *args, **kwargs)

    monkeypatch.setattr(worker_client.shutil, "rmtree", rmtree)
    assert sweep_stale_worker_dirs(scratch) == 1
    assert stuck.is_dir() and not gone.exists()


def test_a_missing_root_is_no_error(tmp_path: Path) -> None:
    """The sweep never fails a run."""
    assert sweep_stale_worker_dirs(tmp_path / "absent") == 0


def test_without_proc_nothing_is_marked_or_removed(
    scratch: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No ``/proc``: no marker is written and the sweep removes nothing."""
    path = marked(scratch, dead_pid())

    def absent() -> str:
        raise FileNotFoundError("/proc")

    monkeypatch.setattr(worker_client, "_boot_id", absent)
    kept(scratch, path)
    fresh = scratch / "fresh"
    fresh.mkdir()
    worker_client._write_owner_marker(str(fresh))
    assert not list(fresh.iterdir())


# --- Through the client ----------------------------------------------------------------------


def minimize() -> None:
    """One geomeTRIC job in the worker, on a distorted water."""
    optimizer = GeometricOptimizer()
    try:
        optimizer.minimize(distorted_water(), FlakyUFF({}))  # raises if it fails
    finally:
        assert optimizer._worker is not None
        optimizer._worker.close()


def test_a_run_marks_its_directory_and_a_clean_run_leaves_none(
    scratch: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The scratch root's name and marker while the job runs; nothing after it."""
    seen: list[tuple[str, dict[str, Any]]] = []
    write: Callable[[str], None] = worker_client._write_owner_marker

    def spy(root: str) -> None:
        write(root)
        seen.append((root, json.loads(Path(root, "owner.json").read_text())))

    monkeypatch.setattr(worker_client, "_write_owner_marker", spy)
    minimize()
    ((root, owner),) = seen
    pid = os.getpid()
    assert Path(root).parent == scratch
    assert Path(root).name.startswith(f"eta-geometric-worker-{pid}-")
    assert owner == {
        "pid": pid,
        "boot_id": worker_client._boot_id(),
        "pid_ns": os.readlink("/proc/self/ns/pid"),
        "start_ticks": worker_client._start_ticks(pid),
    }
    assert list(scratch.iterdir()) == []


def test_the_sweep_runs_once_per_process(scratch: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two clients and three runs sweep once, the client's own ``TMPDIR``."""
    swept: list[str] = []

    def count(root: str) -> int:
        swept.append(root)
        return 0

    monkeypatch.setattr(worker_client, "sweep_stale_worker_dirs", count)
    monkeypatch.setattr(WorkerClient, "_ensure", lambda self: None)
    monkeypatch.setattr(WorkerClient, "_exchange", lambda self, job, evaluate: ({}, ""))
    first, second = WorkerClient(), WorkerClient()
    for client in (first, first, second):
        client.run({}, lambda coords: (0.0, coords), lambda path: None)
    assert swept == [str(scratch)]


CHILD = """
import os, signal, sys
sys.path[:0] = sys.argv[1:3]
from test_optimize_geometric import FlakyUFF, distorted_water
from eta_rxncat.optimize import GeometricOptimizer

class Killing(FlakyUFF):
    def _evaluate(self, state, *, forces, hessian):
        if sys.argv[3] == "kill":
            os.kill(os.getpid(), signal.SIGKILL)
        return super()._evaluate(state, forces=forces, hessian=hessian)

optimizer = GeometricOptimizer()
optimizer.minimize(distorted_water(), Killing({}))
optimizer._worker.close()
"""


def child(mode: str) -> "subprocess.CompletedProcess[str]":
    """One job in a fresh process: ``kill`` SIGKILLs the parent at its first evaluation."""
    return subprocess.run(
        [sys.executable, "-I", "-c", CHILD, source_root(), HERE, mode],
        capture_output=True,
        text=True,
        timeout=300,
    )


def test_sigkill_then_a_fresh_start_removes_the_directory(scratch: Path) -> None:
    """The killed parent's directory stays until the next process's first run."""
    control = scratch / "eta-geometric-worker-control"
    control.mkdir()
    killed = child("kill")
    assert killed.returncode == -signal.SIGKILL, killed.stderr
    before = sorted(p.name for p in scratch.iterdir() if p.name.startswith("eta-geometric-worker-"))
    (left,) = [name for name in before if name != control.name]
    assert (scratch / left / "owner.json").is_file()

    clean = child("clean")
    assert clean.returncode == 0, clean.stderr
    after = sorted(p.name for p in scratch.iterdir() if p.name.startswith("eta-geometric-worker-"))
    print(f"before: {before}\nafter: {after}")
    assert after == [control.name]
