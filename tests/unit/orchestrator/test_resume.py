"""Kill-and-resume and incremental stages: the store is the checkpoint (slice 10; R24, R28, R44).

A subprocess runs the toy plan of ``test_resume_toy`` and is SIGKILLed on entering engine call
``k``. No worker child and no held lock may remain, and a resume on the same store must give the
uninterrupted run's projection byte for byte, repeating no more calls than the interrupted task
holds. The default suite takes every ``k``: the sweep is inside the slice's 120 s budget.
"""

import hashlib
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys
import time
import uuid
from collections import Counter
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import pytest
from test_resume_toy import (
    ResumeEngine,
    install,
    process_ids,
    resume_plan,
    run,
    stat_fields,
)
from test_scheduler import store_rows

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.core import SchedulerRun
from eta_rxncat.optimize.worker_client import source_root
from eta_rxncat.orchestrator._runlock import StoreInUseError, acquire
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection
from eta_rxncat.store import ArtifactStore

CHILD: Final = (
    "import sys; sys.path[:0] = sys.argv[1:3]; from test_resume_toy import child_main; child_main()"
)
"""The killed run's program: eta from the parent's source root, the harness from this folder."""

WORKER: Final = "eta_rxncat._geometric_worker"
MARKER: Final = "ETA_RESUME_MARKER"
ORPHAN_WAIT_S: Final = 2.0
CHILD_TIMEOUT_S: Final = 120.0


@pytest.fixture(autouse=True)
def stubs(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same scripted optimizers as the killed process, and fresh engine counters."""

    def patch(target: Any, name: str, value: Any) -> None:
        if isinstance(target, dict):
            monkeypatch.setitem(target, name, value)
        else:
            monkeypatch.setattr(target, name, value)

    install(patch)
    monkeypatch.setattr(ResumeEngine, "calls_made", 0)
    monkeypatch.setattr(ResumeEngine, "kill_at", None)
    monkeypatch.setattr(ResumeEngine, "hold_at", None)
    monkeypatch.setattr(ResumeEngine, "built", 0)
    monkeypatch.setattr(ResumeEngine, "alive", [])


# --- The uninterrupted run -------------------------------------------------------------------


@dataclass(frozen=True)
class Baseline:
    """The uninterrupted run: its record, projection bytes and the task of every engine call."""

    record: SchedulerRun
    projection: bytes
    task_of_call: tuple[tuple[Any, ...], ...]

    @property
    def calls(self) -> int:
        """The total engine-call count ``C``."""
        return len(self.task_of_call)


def baseline(path: Path, monkeypatch: pytest.MonkeyPatch) -> Baseline:
    """Run the plan once, noting in execution order which task each engine call belongs to."""
    task_of_call: list[tuple[Any, ...]] = []
    emit = module._Scheduler.emit

    def spy(self: Any, work: Any, events: Sequence[Any], **kwargs: Any) -> None:
        stage = None
        for event in events:
            if event.what == "get":
                stage = event.kind
            elif event.what == "call":
                task_of_call.append((work, kwargs["template"], kwargs.get("component", 0), stage))
        emit(self, work, events, **kwargs)

    with monkeypatch.context() as patched:
        patched.setattr(module._Scheduler, "emit", spy)
        ResumeEngine.calls_made = 0
        record = run(resume_plan(), path)
    assert len(task_of_call) == ResumeEngine.calls_made > 0
    assert sum(t.engine_calls for t in record.tasks) == len(task_of_call)
    return Baseline(record, canonical_json(result_projection(record)), tuple(task_of_call))


# --- The killed process ----------------------------------------------------------------------


@contextmanager
def child(
    store: Path, mode: str, index: int, scratch: Path
) -> Iterator[tuple[subprocess.Popen[str], str, Path]]:
    """Start the plan in ``python -I``; yield ``(process, marker, pids file)``, then reap it.

    The marker is an environment variable the child's own children inherit. ``TMPDIR`` is
    ``scratch``, because a killed run cannot remove its worker's job directory.
    """
    marker = uuid.uuid4().hex
    pids = scratch / f"pids-{marker}.json"
    process = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-c",
            CHILD,
            source_root(),
            str(Path(__file__).resolve().parent),
            str(store),
            mode,
            str(index),
            str(pids),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ, MARKER: marker, "TMPDIR": str(scratch)},
    )
    try:
        yield process, marker, pids
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=30)


def _read(path: str) -> bytes:
    try:
        return Path(path).read_bytes()
    except OSError:  # the process ended, or it is not ours
        return b""


def orphans(parent: int, marker: str, known: Sequence[int]) -> list[int]:
    """Live processes left by a dead run: its children by ppid, and its workers by command line.

    A worker is one of the run's if it was its child at the kill or carries its marker, since an
    orphan is given a new parent.
    """
    found = []
    for pid in process_ids():
        fields = stat_fields(pid)
        if fields is None or fields[0] == "Z":
            continue
        if fields[1] == parent:
            found.append(pid)
        elif WORKER.encode() in _read(f"/proc/{pid}/cmdline") and (
            pid in known or f"{MARKER}={marker}".encode() in _read(f"/proc/{pid}/environ")
        ):
            found.append(pid)
    return found


def wait_for_no_orphan(parent: int, marker: str, known: Sequence[int]) -> list[int]:
    """The orphans still alive after up to ``ORPHAN_WAIT_S``."""
    deadline = time.monotonic() + ORPHAN_WAIT_S
    while True:
        found = orphans(parent, marker, known)
        if not found or time.monotonic() >= deadline:
            return found
        time.sleep(0.05)


# --- The sweep -------------------------------------------------------------------------------


def empty_store(path: Path) -> Path:
    """A store file with its schema and no row."""
    with ArtifactStore(path):
        pass
    return path


def sweep(base: Baseline, ks: Sequence[int], root: Path) -> list[dict[str, Any]]:
    """Kill at each ``k``, check the host, resume, and compare with the uninterrupted run."""
    template = empty_store(root / "empty.sqlite")
    sizes = Counter(base.task_of_call)
    table = []
    for k in ks:
        folder = root / f"k{k}"
        folder.mkdir()
        store = folder / "s.sqlite"
        shutil.copyfile(template, store)
        started = time.monotonic()
        with child(store, "kill", k, folder) as (process, marker, pids):
            _, errors = process.communicate(timeout=CHILD_TIMEOUT_S)
            assert process.returncode == -signal.SIGKILL, f"k={k}: {errors[-2000:]}"
            children = json.loads(pids.read_text())
            left = wait_for_no_orphan(process.pid, marker, children)
            assert left == [], f"k={k}: orphans {left}"
        acquire(store).release()
        ResumeEngine.calls_made = 0
        resumed = run(resume_plan(), store)
        extra = (k - 1) + ResumeEngine.calls_made - base.calls
        projection = canonical_json(result_projection(resumed))
        interrupted = sizes[base.task_of_call[k - 1]]
        assert projection == base.projection, f"k={k}: the projection differs"
        assert 0 <= extra <= interrupted, f"k={k}: {extra} extra calls, task holds {interrupted}"
        table.append(
            {
                "k": k,
                "extra": extra,
                "task_calls": interrupted,
                "children_at_kill": len(children),
                "orphans": len(left),
                "sha256": hashlib.sha256(projection).hexdigest(),
                "wall_s": round(time.monotonic() - started, 2),
            }
        )
    return table


def report(base: Baseline, table: Sequence[dict[str, Any]]) -> None:
    """Print ``C``, the projection digest and one line per ``k`` (shown with ``pytest -s``)."""
    print(
        f"\nC={base.calls} tasks_with_calls={len(set(base.task_of_call))} "
        f"P={hashlib.sha256(base.projection).hexdigest()}"
    )
    print("k extra task_calls children_at_kill orphans wall_s sha256")
    for row in table:
        print(
            row["k"],
            row["extra"],
            row["task_calls"],
            row["children_at_kill"],
            row["orphans"],
            row["wall_s"],
            row["sha256"],
        )
    print(f"runs={len(table)} sweep_wall_s={sum(r['wall_s'] for r in table):.1f}")


def test_the_toy_plan_exercises_what_the_sweep_claims(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two tiers, a rule that prunes, a species fall-through, a refinement and a cycle."""
    record = baseline(tmp_path / "s.sqlite", monkeypatch).record
    assert [d.pruned_node_ids for d in record.pruning] == [["Dx"]]
    fallback = record.nodes["S"].fallback
    assert fallback is not None
    assert [(a.outcome, a.reason) for a in fallback.attempts] == [
        ("fell_through", "optimization_failed"),
        ("chosen", None),
    ]
    assert {t.phase for t in record.tasks if t.level_id == "high"} == {"B"}
    assert record.cycles["c"].refused_reason is None
    assert record.cycles["c"].energetic_span_kcal_mol is not None
    # no TS node fell back, so no cached wall time is in the projection (mission section 8)
    assert [n for n, r in record.nodes.items() if r.fallback is not None] == ["S"]
    assert {a.wall_time_s for a in fallback.attempts} == {0.0}


def test_resume_after_a_kill_at_every_call(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every ``k`` in ``1..C``."""
    base = baseline(tmp_path / "base.sqlite", monkeypatch)
    table = sweep(base, range(1, base.calls + 1), tmp_path)
    report(base, table)
    # a real worker child existed when a kill landed
    assert any(row["children_at_kill"] for row in table)
    # and some kills landed inside a row, whose calls the resume had to repeat
    assert any(row["extra"] for row in table)


def test_the_orphan_check_sees_a_survivor() -> None:
    """Negative control: a live worker look-alike is found by ppid, by marker and by pid."""
    marker = uuid.uuid4().hex
    process = subprocess.Popen(
        [sys.executable, "-c", "print('up', flush=True); input()", WORKER],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, MARKER: marker},
    )
    try:
        assert process.stdout is not None
        assert process.stdout.readline().strip() == "up"
        dead = -1  # no process has it, so only the command line can match
        assert process.pid in orphans(os.getpid(), "another", [])
        assert orphans(dead, marker, []) == [process.pid]
        assert orphans(dead, "another", [process.pid]) == [process.pid]
        assert orphans(dead, "another", []) == []
    finally:
        process.communicate("\n", timeout=10)


def test_a_second_run_is_refused_while_the_first_holds_the_store(tmp_path: Path) -> None:
    """``StoreInUseError`` in under a second, with no engine call; the kill frees the lock."""
    store = tmp_path / "s.sqlite"
    plan = resume_plan()
    with child(store, "hold", 2, tmp_path) as (process, marker, pids):
        assert process.stdout is not None
        line = process.stdout.readline().strip()
        assert line == "held", process.communicate(timeout=10)[1][-2000:]
        children = json.loads(pids.read_text())
        started = time.monotonic()
        with pytest.raises(StoreInUseError):
            run(plan, store)
        refused_s = time.monotonic() - started
        print(f"\nrefused_in_s={refused_s:.4f}")
        assert refused_s < 1.0
        assert ResumeEngine.calls_made == 0
        process.kill()
        process.wait(timeout=10)
        assert wait_for_no_orphan(process.pid, marker, children) == []
    acquire(store).release()


# --- Incremental stages (G5) -----------------------------------------------------------------

OPT_FREQ: Final = ("geometry_opt", "frequency")


def kinds_in(path: Path) -> Counter[str]:
    """Rows of a store by stage kind."""
    with sqlite3.connect(path) as conn:
        return Counter(kind for (kind,) in conn.execute("SELECT stage_kind FROM stage_artifacts"))


def test_an_added_level_computes_only_its_own_rows(tmp_path: Path) -> None:
    """One more refinement: every opt and frequency lookup hits; only the new tasks add rows."""
    path = tmp_path / "s.sqlite"
    run(resume_plan("high"), path)
    before, rows_before = kinds_in(path), store_rows(path)
    ResumeEngine.calls_made = 0
    added = run(resume_plan("high", "extra"), path)
    after, rows_after = kinds_in(path), store_rows(path)

    opt_freq = [t for t in added.tasks if t.stage_kind in OPT_FREQ]
    hits = {key for t in opt_freq for key in t.stage_keys}
    misses = sum(t.rows_created + t.engine_calls for t in opt_freq)
    assert hits == {key for key, kind, _, _ in rows_before if kind in OPT_FREQ}
    assert len(hits) == before["geometry_opt"] + before["frequency"] > 0
    assert misses == 0
    # the one task that is not "cached" replays the stored failure of S's rank-1 template
    assert [(t.node_id, t.template_id, t.status) for t in added.tasks if t.status == "failed"] == [
        ("S", "S1", "failed")
    ]
    old = [t for t in added.tasks if t.level_id != "extra"]
    assert {t.status for t in old} == {"cached", "failed"}
    assert all(t.rows_created == t.engine_calls == 0 for t in old)

    new = [t for t in added.tasks if t.level_id == "extra"]
    assert new and {t.level_id for t in added.tasks if t.rows_created} == {"extra"}
    assert ResumeEngine.calls_made == sum(t.engine_calls for t in new) > 0
    assert set(rows_before) < set(rows_after)
    assert after - before == Counter(single_point=sum(t.rows_created for t in new))
    assert before - after == Counter()

    print(f"\nopt_freq_hits={len(hits)} misses={misses} new_calls={ResumeEngine.calls_made}")
    print("stage_kind before after")
    for kind in sorted(after):
        print(kind, before[kind], after[kind])
