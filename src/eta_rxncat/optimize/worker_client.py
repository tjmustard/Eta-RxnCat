"""The parent side of the geomeTRIC worker: launch, protocol, watchdog (v0.8.0, R4, R29-R31).

The worker's turn is timed from the parent's send (the spawn, a job or a result) to the child's
next whole message; the parent's engine time is never counted. A child that misses its budget is
SIGKILLed and reaped before ``OptimizerStallError`` is raised.
"""

import json
import os
import select
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import eta_rxncat
from eta_rxncat import _geometric_worker as worker
from eta_rxncat.optimize.errors import (
    OptimizerStallError,
    OptimizerWorkerDiedError,
    OptimizerWorkerError,
    StallBudgetKind,
)

BOOTSTRAP = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from eta_rxncat._geometric_worker import main; main()"
)
"""The child's program; its argument is the directory holding the parent's ``eta_rxncat``."""

_CLOSE_BUDGET_S = 10.0
"""Longest wait for a stopping worker's report before it is killed."""


class _ExpiredError(Exception):
    """The child's turn outlived its budget."""


class _EndOfFileError(Exception):
    """The child's end of a pipe closed."""


def source_root() -> str:
    """Return the directory that holds the imported ``eta_rxncat`` package (ADR-0055)."""
    return str(Path(eta_rxncat.__file__).resolve().parents[1])


class WorkerClient:
    """One persistent geomeTRIC child, started from the calling thread and restarted when needed.

    A job from a thread other than the one that started the child replaces it: Linux sends the
    parent-death signal when the *creating thread* exits. The lock is not reentrant: an engine
    that calls the same optimizer from inside ``evaluate`` deadlocks.

    Attributes:
        exit_report: The last cleanly stopped child's report (its modules, ``eta_rxncat`` file
            and BLAS thread variables), or ``None``.
    """

    def __init__(self) -> None:
        """Start no process yet."""
        self.exit_report: dict[str, Any] | None = None
        self._process: subprocess.Popen[bytes] | None = None
        self._owner: threading.Thread | None = None
        self._lock = threading.Lock()

    @property
    def pid(self) -> int | None:
        """The live child's process id, or ``None``."""
        return None if self._process is None else self._process.pid

    def run(
        self,
        job: Mapping[str, Any],
        evaluate: worker.Evaluate,
        on_trajectory: Callable[[Path], None],
    ) -> tuple[dict[str, Any] | None, str]:
        """Run one job in the child, answering its evaluations with ``evaluate``.

        Args:
            job: As for ``_geometric_worker.run_job``.
            evaluate: Called in this process for each of the child's requests.
            on_trajectory: Called with the trajectory file's path (which may not exist) before
                the job's directory is removed, however the job ended.

        Returns:
            ``(result, "")`` on success, or ``(None, name)`` where ``name`` is the retryable
            geomeTRIC error the child raised.

        Raises:
            OptimizerStallError: The child's turn outlived its budget.
            OptimizerWorkerDiedError: The child ended without answering.
            OptimizerWorkerError: geomeTRIC or numpy raised anything else in the child.
            BaseException: Whatever ``evaluate`` raised, unchanged, after the child was killed.
        """
        with (
            self._lock,
            tempfile.TemporaryDirectory(
                prefix="eta-geometric-worker-", dir=os.environ.get("TMPDIR")
            ) as root,
        ):
            try:
                self._ensure()
                outcome = self._exchange(
                    {**job, "scratch_root": root, "parent_pid": os.getpid()}, evaluate
                )
            except BaseException:
                self._kill()
                raise
            finally:
                copy = Path(root) / worker.TRAJECTORY_NAME
                if not copy.exists():
                    # The child was stopped mid-run: its own file is still in its directory.
                    copy = next(Path(root).glob(f"*/{worker.TRAJECTORY_NAME}"), copy)
                on_trajectory(copy)
            return outcome

    def close(self) -> None:
        """Stop the child, keeping its exit report; kill it if it does not answer."""
        with self._lock:
            if self._process is None:
                return
            try:
                sent = time.monotonic()
                self._send(worker.STOP)
                kind, body = self._receive(sent + _CLOSE_BUDGET_S)
                if kind == worker.DONE:
                    self.exit_report = json.loads(body)
                    assert self._process is not None
                    self._process.wait(_CLOSE_BUDGET_S)
            except (_ExpiredError, _EndOfFileError, OSError, subprocess.TimeoutExpired):
                pass
            finally:
                self._kill()

    def kill(self) -> None:
        """Kill the child at once, without waiting for a job to finish (used on disposal)."""
        self._kill()

    # --- internals ------------------------------------------------------------------------------

    def _ensure(self) -> None:
        """Have a live child that the calling thread started."""
        current = threading.current_thread()
        if self._process is not None:
            if self._owner is current and self._process.poll() is None:
                return
            self._kill()
        environment = dict(os.environ)
        environment.update(dict.fromkeys(worker.THREAD_VARIABLES, str(worker.WORKER_BLAS_THREADS)))
        started = time.monotonic()
        self._process = subprocess.Popen(
            [sys.executable, "-I", "-c", BOOTSTRAP, source_root()],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            close_fds=True,
            env=environment,
        )
        self._owner = current
        kind, _ = self._turn("startup", worker.STARTUP_BUDGET_S, started, {})
        if kind != worker.READY:
            raise OptimizerWorkerError(f"protocol:{kind!r}_before_ready")

    def _exchange(
        self, job: dict[str, Any], evaluate: worker.Evaluate
    ) -> tuple[dict[str, Any] | None, str]:
        import numpy as np

        start = np.ascontiguousarray(job.pop("coordinates"), dtype=np.float64)
        # Enough to replay a stall: kept up to date with the child's latest request.
        request: dict[str, Any] = {
            "symbols": list(job["symbols"]),
            "coordinates_angstrom": start.tolist(),
            "start_coordinates_angstrom": start.tolist(),
            "constraint_text": job["constraint_text"],
            "options": dict(job["options"]),
            "eta_version": eta_rxncat.__version__,
        }
        sent = time.monotonic()
        self._deliver(worker.JOB, worker.pack_arrays(job, start.tobytes()))
        while True:
            kind, body = self._turn("inactivity", worker.INACTIVITY_BUDGET_S, sent, request)
            if kind == worker.EVAL:
                coords = np.frombuffer(body, dtype=np.float64)
                request["coordinates_angstrom"] = (
                    coords.reshape(-1, 3) * job["bohr_angstrom"]
                ).tolist()
                energy, gradient = evaluate(coords)
                reply = worker.ENERGY.pack(energy)
                reply += np.ascontiguousarray(gradient, dtype=np.float64).tobytes()
                sent = time.monotonic()
                self._deliver(worker.RESULT, reply)
            elif kind == worker.DONE:
                meta, raw = worker.unpack_arrays(body)
                meta["coordinates"] = np.frombuffer(raw, dtype=np.float64).reshape(-1, 3).copy()
                return meta, ""
            elif kind == worker.FAILED:
                failure = json.loads(body)
                if failure["kind"] == "retry":
                    return None, str(failure["detail_code"])
                raise OptimizerWorkerError(f"{failure['kind']}:{failure['detail_code']}")
            else:
                raise OptimizerWorkerError(f"protocol:{kind!r}")

    def _turn(
        self,
        budget_kind: StallBudgetKind,
        budget_s: float,
        sent: float,
        request: Mapping[str, Any],
    ) -> tuple[bytes, bytes]:
        """Receive the child's next message within its budget, counted from ``sent``."""
        try:
            return self._receive(sent + budget_s)
        except _ExpiredError:
            gap = time.monotonic() - sent
            self._kill()
            raise OptimizerStallError(budget_kind, budget_s, gap, dict(request)) from None
        except _EndOfFileError:
            raise self._died() from None

    def _receive(self, deadline: float) -> tuple[bytes, bytes]:
        kind, size = worker.HEADER.unpack(self._read(worker.HEADER.size, deadline))
        return kind, self._read(size, deadline)

    def _read(self, size: int, deadline: float) -> bytes:
        assert self._process is not None and self._process.stdout is not None
        fd = self._process.stdout.fileno()
        poller = select.poll()
        poller.register(fd, select.POLLIN)
        data = bytearray()
        while len(data) < size:
            # Bytes already waiting are read even past the deadline: a slow parent is no stall.
            if not poller.poll(max(0.0, deadline - time.monotonic()) * 1000.0):
                raise _ExpiredError
            chunk = os.read(fd, size - len(data))
            if not chunk:
                raise _EndOfFileError
            data += chunk
        return bytes(data)

    def _send(self, kind: bytes, body: bytes = b"") -> None:
        assert self._process is not None and self._process.stdin is not None
        worker.write_frame(self._process.stdin.fileno(), kind, body)

    def _deliver(self, kind: bytes, body: bytes) -> None:
        try:
            self._send(kind, body)
        except OSError:
            raise self._died() from None

    def _died(self) -> OptimizerWorkerDiedError:
        """Reap the child and return the error carrying its exit code."""
        assert self._process is not None
        try:
            code = self._process.wait(_CLOSE_BUDGET_S)
        except subprocess.TimeoutExpired:  # it closed its pipe but lives on
            self._process.kill()
            code = self._process.wait()
        self._kill()
        return OptimizerWorkerDiedError(code)

    def _kill(self) -> None:
        process, self._process, self._owner = self._process, None, None
        if process is None:
            return
        process.kill()
        process.wait()
        for pipe in (process.stdin, process.stdout):
            if pipe is not None:
                pipe.close()
