"""The geomeTRIC worker: launch isolation, worker == inline, the failure table, the watchdog.

v0.8.0 slice 05 (mission R3, R4, R29-R31). Offline: the engine is RDKit UFF. Every test uses the
real launch path; the stall and death shapes come from the optimizer's test-only job flag.
"""

import gc
import json
import logging
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_optimize_geometric import (
    FixedTopologyUFF,
    FlakyUFF,
    distorted_water,
    not_converged,
    t1_embedded,
)

import eta_rxncat
from eta_rxncat import _geometric_worker
from eta_rxncat.core import MolecularState
from eta_rxncat.engines import BOHR_ANGSTROM, RawResult, ScfConvergenceError
from eta_rxncat.optimize import (
    DihedralConstraint,
    GeometricOptimizer,
    OptimizationFailedError,
    OptimizerError,
    OptimizerInputError,
    OptimizerStallError,
    OptimizerWorkerDiedError,
    OptimizerWorkerError,
    capture_frames,
)

FORBIDDEN_IN_CHILD = ("eta_rxncat.engines", "torch", "rdkit", "fairchem", "pyscf", "cupy")
BUDGET_S = 2.0
"""The patched inactivity budget of the stall tests."""
SLACK_S = 5.0
"""A stall must be over within the budget plus this (mission G6)."""


class SpyUFF(FlakyUFF):
    """``FlakyUFF`` that keeps the bytes of every geometry and can act on a chosen call."""

    def __init__(self, fail_with: dict[int, BaseException] | None = None) -> None:
        """Start with an empty record and no hook."""
        super().__init__(fail_with or {})
        self.geometries: list[bytes] = []
        self.hooks: dict[int, Any] = {}

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        self.geometries.append(np.asarray(state.coordinates, dtype=np.float64).tobytes())
        hook = self.hooks.get(len(self.geometries))
        if hook is not None:
            hook()
        return super()._evaluate(state, forces=forces, hessian=hessian)


def alive(pid: int) -> bool:
    """Whether any thread of ``pid`` is still running (a fully exited zombie is not)."""
    try:
        stats = [
            task.joinpath("stat").read_text(encoding="utf-8")
            for task in Path(f"/proc/{pid}/task").iterdir()
        ]
    except (FileNotFoundError, ProcessLookupError):
        return False
    return any(stat.rsplit(")", 1)[1].split()[0] not in ("Z", "X") for stat in stats)


def gone_within(pid: int, seconds: float) -> bool:
    """Whether ``pid`` stops running within ``seconds``."""
    end = time.monotonic() + seconds
    while alive(pid):
        if time.monotonic() > end:
            return False
        time.sleep(0.02)
    return True


def worker_pid(optimizer: GeometricOptimizer) -> int:
    """The live child's pid."""
    assert optimizer._worker is not None
    pid = optimizer._worker.pid
    assert pid is not None
    return pid


@pytest.fixture
def optimizer() -> Iterator[GeometricOptimizer]:
    """A worker-mode optimizer, closed afterwards."""
    with GeometricOptimizer(process="worker") as made:
        yield made


# --- construction -------------------------------------------------------------------------------


def test_default_process_is_the_worker_and_starts_nothing_until_used() -> None:
    """v0.8.0 slice 06: ``GeometricOptimizer()`` means the worker; no child before a job."""
    default = GeometricOptimizer()
    assert default.process == "worker"
    assert default._worker is not None and default._worker.pid is None
    default.close()


@pytest.mark.parametrize(
    ("process", "recorded"), [("worker", True), ("inline", False)], ids=["worker", "inline"]
)
def test_r56_worker_rows_are_marked_with_their_threads(process: str, recorded: bool) -> None:
    """R56: a worker result records ``worker_blas_threads == 4``; an inline one has no such key."""
    with GeometricOptimizer(process=process) as optimizer:  # type: ignore[arg-type]
        result = optimizer.minimize(distorted_water(), FlakyUFF({}))
    if recorded:
        assert result.options["worker_blas_threads"] == 4
    else:
        assert "worker_blas_threads" not in result.options
    assert "worker_blas_threads" not in optimizer.resolved_options(None)


@pytest.mark.parametrize("mode", ["busy_loop", "sigkill"])
def test_r41_a_killed_worker_leaves_no_temp_dir_and_complete_frames(
    mode: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """R41: no leaked directory in the parent's ``TMPDIR``; every answered evaluation's frame."""
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    with GeometricOptimizer() as optimizer:
        optimizer.minimize(distorted_water(), FlakyUFF({}))
        monkeypatch.setattr(_geometric_worker, "INACTIVITY_BUDGET_S", BUDGET_S)
        engine = SpyUFF()
        if mode == "busy_loop":
            optimizer._test_mode = mode
        else:

            def kill() -> None:
                pid = worker_pid(optimizer)
                os.kill(pid, signal.SIGKILL)
                assert gone_within(pid, 5.0)

            engine.hooks[2] = kill
        error = OptimizerStallError if mode == "busy_loop" else OptimizerWorkerDiedError
        with capture_frames() as frames, pytest.raises(error):
            optimizer.minimize(distorted_water(), engine)
    assert list(tmp_path.iterdir()) == []
    assert len(engine.geometries) == (1 if mode == "busy_loop" else 2)
    assert len(frames) == len(engine.geometries)
    for frame, geometry in zip(frames, engine.geometries, strict=True):
        assert frame.energy_hartree is not None
        assert frame.max_gradient_hartree_per_bohr is not None
        coords = np.asarray(frame.coordinates_angstrom)
        assert np.allclose(coords, np.frombuffer(geometry).reshape(-1, 3), atol=1e-12)


def test_unknown_process_is_refused() -> None:
    """Any other mode raises before anything runs."""
    with pytest.raises(OptimizerInputError, match="process"):
        GeometricOptimizer(process="thread")  # type: ignore[arg-type]


def test_budgets_and_thread_cap() -> None:
    """The module constants of R6 and R31."""
    assert _geometric_worker.STARTUP_BUDGET_S == 60.0
    assert _geometric_worker.INACTIVITY_BUDGET_S == 90.0
    assert _geometric_worker.WORKER_BLAS_THREADS == 4


def test_error_types_are_optimizer_errors() -> None:
    """None is a ladder failure, so no existing ``except OptimizationFailedError`` swallows one."""
    for kind in (OptimizerWorkerError, OptimizerWorkerDiedError, OptimizerStallError):
        assert issubclass(kind, OptimizerError)
        assert not issubclass(kind, OptimizationFailedError)


# --- isolation on the real launch path ----------------------------------------------------------


def test_child_loads_nothing_forbidden_and_the_parents_eta(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The child's modules at exit hold no engine library; it imported the parent's eta."""
    for name in _geometric_worker.THREAD_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    optimizer = GeometricOptimizer(process="worker")
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    pid = worker_pid(optimizer)
    optimizer.close()
    assert optimizer._worker is not None
    report = optimizer._worker.exit_report
    assert report is not None
    modules = report["modules"]
    assert "eta_rxncat._geometric_worker" in modules or "eta_rxncat" in modules
    assert "geometric.optimize" in modules and "numpy" in modules
    bad = [
        m for m in modules for root in FORBIDDEN_IN_CHILD if m == root or m.startswith(f"{root}.")
    ]
    assert bad == []
    assert [m for m in modules if m.startswith("eta_rxncat")] == [
        "eta_rxncat",
        "eta_rxncat._geometric_worker",
    ]
    assert report["eta_file"] == eta_rxncat.__file__
    assert report["blas_threads"] == dict.fromkeys(_geometric_worker.THREAD_VARIABLES, "4")
    assert not any(name in os.environ for name in _geometric_worker.THREAD_VARIABLES)
    assert gone_within(pid, 2.0)


WORKTREE_SCRIPT = """
import json
import eta_rxncat
from eta_rxncat.core import MolecularState, StageConfig
from eta_rxncat.engines import RDKitFFEngine
from eta_rxncat.optimize import GeometricOptimizer

state = MolecularState(
    symbols=["O", "H", "H"],
    coordinates=[[0.0, 0.0, 0.0], [1.1, 0.0, 0.0], [-0.55, 0.953, 0.0]],
    charge=0,
    spin_multiplicity=1,
)
optimizer = GeometricOptimizer(process="worker")
optimizer.minimize(state, RDKitFFEngine(StageConfig(kind="geometry_opt", engine="rdkit_ff",
                                                    method="uff")))
optimizer.close()
print(json.dumps([eta_rxncat.__file__, optimizer._worker.exit_report["eta_file"]]))
"""


def test_child_imports_the_eta_a_pythonpath_parent_imported(tmp_path: Path) -> None:
    """A parent running another checkout through ``PYTHONPATH`` gets a child of it (ADR-0055)."""
    package = Path(eta_rxncat.__file__).parent
    copy = tmp_path / "tree" / "src" / "eta_rxncat"
    shutil.copytree(package, copy, ignore=shutil.ignore_patterns("__pycache__"))
    script = tmp_path / "run.py"
    script.write_text(WORKTREE_SCRIPT, encoding="utf-8")
    done = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
        env={**os.environ, "PYTHONPATH": str(copy.parent)},
        cwd=tmp_path,
    )
    parent, child = json.loads(done.stdout.splitlines()[-1])
    assert parent == child == str(copy / "__init__.py")


# --- worker == inline ---------------------------------------------------------------------------


def run_mode(
    optimizer: GeometricOptimizer, case: str
) -> tuple[dict[str, Any], list[bytes], list[dict[str, Any]]]:
    """Run ``case``; return what it produced, every geometry evaluated and the sink's frames."""
    state = distorted_water()
    engine: Any = SpyUFF()
    kwargs: dict[str, Any] = {}
    if case == "frozen":
        kwargs["frozen_atom_indices"] = [0, 1]
    elif case == "exhausted":
        kwargs["options"] = {"maxiter": 2}
    elif case == "ladder":
        engine = SpyUFF({3: not_converged()})
    elif case == "engine_error":
        engine = SpyUFF({4: ScfConvergenceError("fake", steps=("diis",))})
    elif case == "dihedral":
        mol, state = t1_embedded()

        class SpyTopology(FixedTopologyUFF):
            geometries: list[bytes] = []

            def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
                self.geometries.append(np.asarray(state.coordinates, dtype=np.float64).tobytes())
                return super()._evaluate(state, forces=forces, hessian=hessian)

        engine = SpyTopology(mol)
        engine.geometries = []
        kwargs["dihedral_constraints"] = [DihedralConstraint(atoms=(0, 1, 2, 3), value_deg=0.0)]
    outcome: dict[str, Any]
    with capture_frames() as frames:
        try:
            result = optimizer.minimize(state, engine, **kwargs)
        except (OptimizationFailedError, ScfConvergenceError) as exc:
            outcome = {"raised": type(exc).__name__, "message": str(exc)}
        else:
            options = dict(result.options)
            expected = 4 if optimizer.process == "worker" else None
            assert options.pop("worker_blas_threads", None) == expected
            outcome = {
                "coordinates": np.asarray(result.final_state.coordinates).tobytes(),
                "energy": repr(result.final_energy_hartree),
                "n_steps": result.n_steps,
                "n_engine_calls": result.n_engine_calls,
                "recovery_steps": result.recovery_steps,
                "options": options,
                "identity": result.optimizer,
            }
    return outcome, engine.geometries, [frame.model_dump(mode="json") for frame in frames]


REUSING = ("plain", "frozen", "dihedral", "exhausted")
"""Cases that end with the child still alive, so the next one reuses it."""
CASES = (*REUSING, "ladder", "engine_error", "plain_again")


def equality_report() -> dict[str, dict[str, Any]]:
    """Run every case in both modes on one persistent worker and say what matched."""
    report: dict[str, dict[str, Any]] = {}
    with GeometricOptimizer(process="worker") as optimizer:
        pids: list[int] = []
        for case in CASES:
            name = "plain" if case == "plain_again" else case
            inline = run_mode(GeometricOptimizer(process="inline"), name)
            worker = run_mode(optimizer, name)
            if case in REUSING:
                pids.append(worker_pid(optimizer))
            report[case] = {
                "calls": len(inline[1]),
                "raised": inline[0].get("raised"),
                "geometries": worker[1] == inline[1],
                "frames": worker[2] == inline[2],
                "outcome": worker[0] == inline[0],
            }
        report["persistent"] = {"one_child": len(set(pids)) == 1}
    return report


@pytest.fixture(scope="module")
def equality() -> dict[str, dict[str, Any]]:
    """``equality_report`` from a process whose BLAS has the worker's thread count.

    The comparison holds at one thread count only: the count changes numpy's last bits (mission R6,
    PM1), and the constrained T1 run then takes another path altogether.
    """
    threads = str(_geometric_worker.WORKER_BLAS_THREADS)
    code = (
        "import json, sys; sys.path.insert(0, sys.argv[1]); "
        "import test_geometric_worker as t; print(json.dumps(t.equality_report()))"
    )
    done = subprocess.run(
        [sys.executable, "-c", code, str(Path(__file__).parent)],
        capture_output=True,
        text=True,
        check=False,
        timeout=600,
        env={**os.environ, **dict.fromkeys(_geometric_worker.THREAD_VARIABLES, threads)},
    )
    assert done.returncode == 0, done.stderr
    report: dict[str, dict[str, Any]] = json.loads(done.stdout.splitlines()[-1])
    return report


@pytest.mark.parametrize("case", CASES)
def test_worker_equals_inline_byte_for_byte(equality: dict[str, dict[str, Any]], case: str) -> None:
    """Same geometries, energies, steps, frames and accepted marks, in both modes."""
    got = equality[case]
    assert got["calls"] > 0
    assert got["geometries"] and got["frames"] and got["outcome"], got
    expected = {"exhausted": "OptimizationFailedError", "engine_error": "ScfConvergenceError"}
    assert got["raised"] == expected.get(case)


def test_one_persistent_worker_serves_every_run(equality: dict[str, dict[str, Any]]) -> None:
    """One child served the successive runs that left it alive."""
    assert equality["persistent"] == {"one_child": True}


# --- the R30 failure table ----------------------------------------------------------------------


def test_r30_1_a_retryable_error_in_the_child_takes_the_next_step(
    optimizer: GeometricOptimizer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A real not-converged error from geomeTRIC (maxiter 1) moves the parent's ladder on."""
    real = GeometricOptimizer.ladder

    def first_step_fails(
        options: dict[str, Any], constrained: bool
    ) -> list[tuple[str, dict[str, Any]]]:
        steps = real(options, constrained)
        return [(steps[0][0], {**steps[0][1], "maxiter": 1}), *steps[1:]]

    monkeypatch.setattr(GeometricOptimizer, "ladder", staticmethod(first_step_fails))
    optimizer.minimize(distorted_water(), FlakyUFF({}), options={"coordsys": "tric"})
    pid = worker_pid(optimizer)
    result = optimizer.minimize(distorted_water(), FlakyUFF({}))
    assert result.recovery_steps == ["tric", "tric_tight_trust"]
    assert worker_pid(optimizer) == pid, "a ladder error does not cost the worker"


def test_r30_2_an_exhausted_ladder_raises_as_before(optimizer: GeometricOptimizer) -> None:
    """Every step failing in the child is ``OptimizationFailedError``."""
    with pytest.raises(OptimizationFailedError) as info:
        optimizer.minimize(distorted_water(), FlakyUFF({}), options={"maxiter": 1})
    assert info.value.steps == ("tric", "tric_tight_trust", "cartesian")
    assert info.value.last_energy_hartree is not None


def test_r30_3_any_other_error_is_a_worker_error(optimizer: GeometricOptimizer) -> None:
    """Another exception in the child raises ``OptimizerWorkerError`` and no further step."""
    optimizer._test_mode = "raise_other"
    engine = FlakyUFF({})
    with pytest.raises(OptimizerWorkerError) as info:
        optimizer.minimize(distorted_water(), engine)
    assert info.value.kind == "geometric_other:ZeroDivisionError"
    assert engine.calls == 0


@pytest.mark.parametrize(("mode", "code"), [("exit", 3), ("sigkill", -signal.SIGKILL)])
def test_r30_4_a_dead_worker(optimizer: GeometricOptimizer, mode: str, code: int) -> None:
    """A child that ends without an answer raises with its exit code; a rerun gets a new one."""
    optimizer._test_mode = mode
    with pytest.raises(OptimizerWorkerDiedError) as info:
        optimizer.minimize(distorted_water(), FlakyUFF({}))
    assert info.value.exit_code == code
    optimizer._test_mode = None
    assert optimizer.minimize(distorted_water(), FlakyUFF({})).converged


def test_r30_4_a_worker_killed_during_an_engine_call(optimizer: GeometricOptimizer) -> None:
    """A child killed from outside (as by the OOM killer) while the engine runs is reported."""
    engine = SpyUFF()

    def kill() -> None:
        pid = worker_pid(optimizer)
        os.kill(pid, signal.SIGKILL)
        assert gone_within(pid, 5.0)

    engine.hooks[2] = kill
    with pytest.raises(OptimizerWorkerDiedError) as info:
        optimizer.minimize(distorted_water(), engine)
    assert info.value.exit_code == -signal.SIGKILL
    assert len(engine.geometries) == 2


def test_a_worker_that_died_while_idle_is_replaced(optimizer: GeometricOptimizer) -> None:
    """A child found dead before a job is restarted, not reported."""
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    old = worker_pid(optimizer)
    assert optimizer._worker is not None and optimizer._worker._process is not None
    os.kill(old, signal.SIGKILL)
    optimizer._worker._process.wait(5)  # all its threads are gone, not only the main one
    assert optimizer.minimize(distorted_water(), FlakyUFF({})).converged
    assert worker_pid(optimizer) != old


@pytest.mark.parametrize("mode", ["busy_loop", "pause", "spin"])
def test_r30_5_every_stall_shape_is_killed_in_time(
    optimizer: GeometricOptimizer, monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    """A Python loop, a blocking native call and a spinning native call: budget + 5 s at most."""
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    pid = worker_pid(optimizer)
    monkeypatch.setattr(_geometric_worker, "INACTIVITY_BUDGET_S", BUDGET_S)
    optimizer._test_mode = mode
    engine = SpyUFF()
    started = time.monotonic()
    with pytest.raises(OptimizerStallError) as info:
        optimizer.minimize(distorted_water(), engine)
    elapsed = time.monotonic() - started
    error = info.value
    print(f"stall {mode}: elapsed {elapsed:.3f} s, gap {error.last_gap_s:.3f} s")
    assert error.budget_kind == "inactivity" and error.budget_s == BUDGET_S
    assert BUDGET_S <= error.last_gap_s <= BUDGET_S + SLACK_S
    assert elapsed <= BUDGET_S + SLACK_S
    assert not alive(pid), "the child is killed and reaped before the error is raised"
    assert len(engine.geometries) == 1
    request = error.request
    start = distorted_water()
    assert request["symbols"] == start.symbols
    assert request["start_coordinates_angstrom"] == start.coordinates
    assert np.allclose(request["coordinates_angstrom"], start.coordinates, atol=1e-12)
    assert np.asarray(request["coordinates_angstrom"]).tobytes() == engine.geometries[0]
    assert request["constraint_text"] == ""
    assert request["options"]["coordsys"] == "tric"
    assert request["eta_version"] == eta_rxncat.__version__
    optimizer._test_mode = None
    assert optimizer.minimize(distorted_water(), FlakyUFF({})).converged
    assert worker_pid(optimizer) != pid


def test_the_startup_budget_fires_on_its_own(
    optimizer: GeometricOptimizer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A child with no first message in time is a ``startup`` stall; nothing was evaluated."""
    monkeypatch.setattr(_geometric_worker, "STARTUP_BUDGET_S", 0.001)
    engine = FlakyUFF({})
    with pytest.raises(OptimizerStallError) as info:
        optimizer.minimize(distorted_water(), engine)
    assert info.value.budget_kind == "startup" and info.value.budget_s == 0.001
    assert info.value.request == {}
    assert engine.calls == 0
    assert optimizer._worker is not None and optimizer._worker.pid is None


def test_a_slow_engine_is_not_a_stall(
    optimizer: GeometricOptimizer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The parent's engine time is outside the timer: 2 x the budget inside one call is fine."""
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    pid = worker_pid(optimizer)
    monkeypatch.setattr(_geometric_worker, "INACTIVITY_BUDGET_S", BUDGET_S)
    engine = SpyUFF()
    engine.hooks[2] = lambda: time.sleep(2 * BUDGET_S)
    started = time.monotonic()
    result = optimizer.minimize(distorted_water(), engine)
    elapsed = time.monotonic() - started
    print(f"slow engine: elapsed {elapsed:.3f} s with budget {BUDGET_S} s")
    assert result.converged and elapsed >= 2 * BUDGET_S
    assert worker_pid(optimizer) == pid


@pytest.mark.parametrize(
    "error",
    [ScfConvergenceError("fake", steps=("diis",)), ValueError("host bug"), KeyboardInterrupt()],
    ids=["engine", "other", "interrupt"],
)
def test_r30_6_the_original_exception_and_a_dead_child(
    optimizer: GeometricOptimizer, error: BaseException
) -> None:
    """What the engine raised comes out as the same object, and the child is already gone."""
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    pid = worker_pid(optimizer)
    engine = FlakyUFF({3: error})
    with pytest.raises(type(error)) as info:
        optimizer.minimize(distorted_water(), engine)
    assert info.value is error
    assert engine.calls == 3
    assert not alive(pid)


# --- ownership, disposal, orphans ---------------------------------------------------------------


def test_the_calling_thread_owns_the_worker(optimizer: GeometricOptimizer) -> None:
    """A worker started by a thread that has exited is replaced by the next caller's own."""
    pids: list[int] = []

    def run() -> None:
        optimizer.minimize(distorted_water(), FlakyUFF({}))
        pids.append(worker_pid(optimizer))

    thread = threading.Thread(target=run)
    thread.start()
    thread.join(60)
    assert gone_within(pids[0], 5.0), "PR_SET_PDEATHSIG fires when the creating thread exits"
    run()
    assert pids[1] != pids[0]


def test_close_context_manager_and_disposal_leave_no_child() -> None:
    """``close`` (repeatable), leaving the block and dropping the instance each end the child."""
    optimizer = GeometricOptimizer(process="worker")
    with optimizer:
        optimizer.minimize(distorted_water(), FlakyUFF({}))
        first = worker_pid(optimizer)
    assert not alive(first)
    optimizer.close()
    optimizer.minimize(distorted_water(), FlakyUFF({}))
    second = worker_pid(optimizer)
    del optimizer
    gc.collect()
    assert gone_within(second, 2.0)


ORPHAN_SCRIPT = """
import sys, time
from eta_rxncat.core import MolecularState, StageConfig
from eta_rxncat.engines import RDKitFFEngine
from eta_rxncat.optimize import GeometricOptimizer

optimizer = GeometricOptimizer(process="worker")
shape = sys.argv[1]

class Reporting(RDKitFFEngine):
    def _evaluate(self, state, *, forces, hessian):
        print(optimizer._worker.pid, flush=True)
        if shape == "engine":
            time.sleep(600)
        return super()._evaluate(state, forces=forces, hessian=hessian)

if shape == "stalled_child":
    optimizer._test_mode = "busy_loop"
state = MolecularState(
    symbols=["O", "H", "H"],
    coordinates=[[0.0, 0.0, 0.0], [1.1, 0.0, 0.0], [-0.55, 0.953, 0.0]],
    charge=0,
    spin_multiplicity=1,
)
stage = StageConfig(kind="geometry_opt", engine="rdkit_ff", method="uff")
optimizer.minimize(state, Reporting(stage))
"""


@pytest.mark.parametrize("shape", ["engine", "stalled_child"])
def test_a_killed_parent_leaves_no_child(tmp_path: Path, shape: str) -> None:
    """SIGKILL of the parent ends the child, waiting on it or spinning on its own."""
    script = tmp_path / "parent.py"
    script.write_text(ORPHAN_SCRIPT, encoding="utf-8")
    parent = subprocess.Popen(
        [sys.executable, str(script), shape],
        stdout=subprocess.PIPE,
        text=True,
        cwd=tmp_path,
        env={**os.environ, "TMPDIR": str(tmp_path)},
    )
    pid = 0
    try:
        assert parent.stdout is not None
        pid = int(parent.stdout.readline())
        time.sleep(0.5)  # the stalled shape is spinning by now
        assert alive(pid)
        parent.kill()
        parent.wait(30)
        assert gone_within(pid, 2.0)
    finally:
        parent.kill()
        parent.wait(30)
        if parent.stdout is not None:
            parent.stdout.close()
        if pid and alive(pid):
            os.kill(pid, signal.SIGKILL)


# --- the host stays clean -----------------------------------------------------------------------


def test_cwd_scratch_and_logging_are_untouched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a success, an engine error and a stall: same cwd, nothing written, nothing left."""
    for name in ("caller", "scratch"):
        (tmp_path / name).mkdir()
    monkeypatch.setenv("TMPDIR", str(tmp_path / "scratch"))
    monkeypatch.chdir(tmp_path / "caller")
    monkeypatch.setattr(_geometric_worker, "INACTIVITY_BUDGET_S", BUDGET_S)
    geo, root = logging.getLogger("geometric"), logging.getLogger()

    def logging_state() -> tuple[Any, ...]:
        return (list(geo.handlers), geo.level, geo.propagate, list(root.handlers), root.level)

    before = logging_state()
    seen: list[str] = []
    with GeometricOptimizer(process="worker") as optimizer:
        engine = SpyUFF()
        engine.hooks[1] = lambda: seen.append(os.getcwd())
        optimizer.minimize(distorted_water(), engine)
        with pytest.raises(ScfConvergenceError):
            optimizer.minimize(
                distorted_water(), FlakyUFF({2: ScfConvergenceError("fake", steps=("diis",))})
            )
        optimizer._test_mode = "busy_loop"
        with pytest.raises(OptimizerStallError):
            optimizer.minimize(distorted_water(), FlakyUFF({}))
    assert seen == [str(tmp_path / "caller")], "the engine runs in the caller's directory"
    assert Path.cwd() == tmp_path / "caller"
    assert list((tmp_path / "caller").iterdir()) == []
    assert list((tmp_path / "scratch").iterdir()) == []
    assert logging_state() == before


def test_coordinates_travel_as_bohr_floats(optimizer: GeometricOptimizer) -> None:
    """The first request is the start geometry, converted exactly as inline converts it."""
    engine = SpyUFF()
    optimizer.minimize(distorted_water(), engine)
    start = np.asarray(distorted_water().coordinates)
    expected = (start / BOHR_ANGSTROM) * BOHR_ANGSTROM
    assert engine.geometries[0] == np.ascontiguousarray(expected).tobytes()
