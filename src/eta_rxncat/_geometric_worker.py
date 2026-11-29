"""The only geomeTRIC-call code, run in-process or in a child process (v0.8.0, R3, R4, R29).

``run_job(job, evaluate)`` is one geomeTRIC optimization (one recovery-ladder step) whose only way
out to an energy is ``evaluate``. ``GeometricOptimizer(process="inline")`` calls it in the host
process; ``process="worker"`` runs ``main()`` in a child that answers the same calls over a pipe.

This module imports only the standard library at module level, and numpy and geomeTRIC inside its
functions: the child must never load ``eta_rxncat.engines``, torch, RDKit or PySCF (that is why it
is a top-level module and not under ``optimize/``, whose package imports the engines).

geomeTRIC is driven through its lower-level API only: ``geometric.optimize.run_optimizer`` runs
``logging.config.fileConfig``, which closes the host's handlers (ADR-0024). Its minimal path is
replicated instead: ``OptParams``, a ``Molecule``, the coordinate system built from
``geometric.internal``, and ``Optimizer(...).optimizeGeometry()``. Every run happens in a fresh
temporary working directory with the ``geometric`` logger redirected into a second one and numpy's
global RNG seeded (all restored after); the root logger is never touched.

Protocol (child side reads fd 0, writes fd 1, both moved aside at start): frames of one type byte,
a native uint32 body length and the body. Parent to child: ``JOB`` (uint32 JSON length, JSON, raw
float64 start coordinates in Angstrom), ``RESULT`` (float64 energy, then the float64 gradient),
``STOP``. Child to parent: ``READY``, ``EVAL`` (raw float64 coordinates in Bohr), ``DONE`` (JSON
length, JSON, raw float64 final coordinates; after ``STOP`` a JSON report), ``FAILED`` (JSON
``kind`` and ``detail_code``). Coordinates and gradients never travel as text.
"""

import json
import logging
import os
import signal
import struct
import sys
import tempfile
import threading
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ENFORCE_THRESHOLD = 0.1
"""geomeTRIC ``enforce`` threshold (a.u./rad), set only for runs with frozen atoms.

With geomeTRIC's default (0.0) a constraint is only satisfied to ``convergence_cmax`` (1e-2): a
frozen water O moved 3e-4 to 5e-4 Angstrom (slice 04, H15). With 0.1, frozen atoms move
<= 4e-9 Angstrom, deterministically across hash seeds. It is not used for dihedrals: there it
made the T1 planar run hang in 2 of 4 hash seeds, while the default reaches |phi| <= 0.01 deg
(slice 04 measurements). ``conmethod=1`` failed to converge the dihedral.
"""

GEOMETRIC_RNG_SEED = 0
"""Seed of numpy's global RNG for the duration of each geomeTRIC run (state restored after)."""

RETRY_ERRORS = ("GeomOptNotConvergedError", "GeomOptStructureError")
"""The geomeTRIC errors after which the recovery ladder tries its next step."""

WORKER_BLAS_THREADS = 4
"""BLAS threads of the child, set in its environment only (TJ Q-PM1 A, R6)."""

THREAD_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
"""The environment variables ``WORKER_BLAS_THREADS`` is written to."""

STARTUP_BUDGET_S = 60.0
"""Longest wait from spawning a worker to its first message (R31; PM2)."""

INACTIVITY_BUDGET_S = 90.0
"""Longest wait for each later child message, counted from the parent's last send (R31; PM2).

The parent's engine time is not counted: the timer runs only on the child's turn.
"""

HEADER = struct.Struct("=cI")
ENERGY = struct.Struct("=d")
LENGTH = struct.Struct("=I")

JOB = b"J"
RESULT = b"R"
STOP = b"S"
READY = b"Y"
EVAL = b"E"
DONE = b"D"
FAILED = b"F"

TRAJECTORY_NAME = "optim.xyz"
"""geomeTRIC's trajectory file name inside the run's temporary directory."""

Evaluate = Callable[[Any], tuple[float, Any]]
"""``evaluate(coords_bohr) -> (energy_hartree, gradient_hartree_per_bohr)``."""

_CWD_LOCK = threading.Lock()
"""The working directory is process-wide, so only one run may change it at a time."""

_PR_SET_PDEATHSIG = 1


@contextmanager
def _sandbox(root: str | None) -> Iterator[Path]:
    """Yield a fresh temp dir; route the ``geometric`` logger into it for the duration.

    The logger's handlers, level and ``propagate`` are restored afterwards; the root logger and
    the working directory are never touched.
    """
    logger = logging.getLogger("geometric")
    saved = (list(logger.handlers), logger.level, logger.propagate)
    with tempfile.TemporaryDirectory(prefix="eta-geometric-", dir=root) as tmp:
        handler = logging.FileHandler(Path(tmp) / "geometric.log", encoding="utf-8")
        try:
            logger.handlers = [handler]
            logger.setLevel(logging.INFO)
            logger.propagate = False
            yield Path(tmp)
        finally:
            logger.handlers, level, logger.propagate = saved[0], saved[1], saved[2]
            logger.setLevel(level)
            handler.close()


@contextmanager
def _scratch_cwd(root: str | None) -> Iterator[None]:
    """Run the block in a temporary working directory under ``root`` (else ``$TMPDIR``).

    The old working directory is restored.
    """
    with _CWD_LOCK:
        previous = os.getcwd()
        with tempfile.TemporaryDirectory(dir=root or os.environ.get("TMPDIR")) as tmp:
            try:
                os.chdir(tmp)
                yield
            finally:
                # Twice, so an asynchronous deadline signal landing in the first call cannot
                # leave the process in the directory that is about to be removed.
                try:
                    os.chdir(previous)
                finally:
                    os.chdir(previous)


def run_job(
    job: Mapping[str, Any],
    evaluate: Evaluate,
    on_trajectory: Callable[[Path], None] | None = None,
) -> dict[str, Any]:
    """Run one geomeTRIC optimization.

    Args:
        job: ``symbols``, ``coordinates`` (N x 3, Angstrom), ``options`` (``coordsys``,
            ``convergence_set``, ``maxiter``, ``trust``, ``hessian``), ``constraint_text``
            (geomeTRIC's constraint format, or ``""``), ``bohr_angstrom`` and optionally
            ``scratch_root``, the directory the run's temporary directories are made in.
        evaluate: The only way out to an energy and gradient; its exceptions propagate.
        on_trajectory: Called with the trajectory file's path before its directory is removed,
            whether or not the optimization succeeded. It must not raise.

    Returns:
        ``coordinates`` (N x 3 float64 array, Angstrom), ``energy`` (Eh) and ``n_steps``.
    """
    import numpy as np
    from geometric.engine import Engine as GeometricEngine
    from geometric.internal import CartesianCoordinates, DelocalizedInternalCoordinates
    from geometric.molecule import Molecule
    from geometric.optimize import Optimizer as GeometricLoop
    from geometric.params import OptParams
    from geometric.prepare import parse_constraints

    class Bridge(GeometricEngine):  # type: ignore[misc]
        """geomeTRIC engine over ``evaluate``."""

        def calc_new(self, coords: Any, dirname: str) -> dict[str, Any]:
            energy, gradient = evaluate(coords)
            return {"energy": energy, "gradient": gradient}

    table: dict[str, tuple[Callable[..., Any], bool, bool]] = {
        "tric": (DelocalizedInternalCoordinates, False, False),
        "cart": (CartesianCoordinates, False, False),
        "dlc": (DelocalizedInternalCoordinates, True, False),
        "hdlc": (DelocalizedInternalCoordinates, False, True),
    }
    options = job["options"]
    constraint_text = job["constraint_text"]
    root = job.get("scratch_root")
    coord_class, connect, addcart = table[str(options["coordsys"])]
    with _scratch_cwd(root), _sandbox(root) as tmp:
        molecule = Molecule()
        molecule.elem = list(job["symbols"])
        molecule.xyzs = [np.array(job["coordinates"], dtype=np.float64)]
        molecule.build_topology()
        cons = cvals = None
        if constraint_text:
            cons, cvals = parse_constraints(molecule, constraint_text)
        kwargs: dict[str, Any] = {
            "convergence_set": options["convergence_set"],
            "maxiter": options["maxiter"],
            "trust": options["trust"],
            "hessian": options["hessian"],
        }
        if "$freeze" in constraint_text:
            kwargs["enforce"] = ENFORCE_THRESHOLD
        params = OptParams(**kwargs)
        params.xyzout = str(tmp / TRAJECTORY_NAME)
        ic = coord_class(
            molecule,
            build=True,
            connect=connect,
            addcart=addcart,
            constraints=cons,
            cvals=cvals[0] if cvals is not None else None,
        )
        bridge = Bridge(molecule)
        start = np.array(job["coordinates"], dtype=np.float64).ravel() / job["bohr_angstrom"]
        loop = GeometricLoop(start, molecule, ic, bridge, str(tmp / "work"), params)
        # geomeTRIC draws from numpy's global RNG (step.py trust_step oscillation breaker;
        # internal.py GInverse_SVD perturbation), which made identical inputs converge to
        # different structures (slice 04). Seed it for the run; restore the host's state.
        rng_state = np.random.get_state()
        np.random.seed(GEOMETRIC_RNG_SEED)
        try:
            progress = loop.optimizeGeometry()
        finally:
            np.random.set_state(rng_state)
            # Here, so a failed step's frames are marked before its directory is removed.
            if on_trajectory is not None:
                on_trajectory(tmp / TRAJECTORY_NAME)
    return {
        "coordinates": np.asarray(progress.xyzs[-1], dtype=np.float64),
        "energy": float(progress.qm_energies[-1]),
        "n_steps": len(progress.xyzs) - 1,
    }


# --- protocol -----------------------------------------------------------------------------------


def write_frame(fd: int, kind: bytes, body: bytes = b"") -> None:
    """Write one frame to ``fd``."""
    view = memoryview(HEADER.pack(kind, len(body)) + body)
    while view:
        view = view[os.write(fd, view) :]


def pack_arrays(meta: Mapping[str, Any], raw: bytes) -> bytes:
    """Return a body of a JSON header followed by raw float64 bytes."""
    text = json.dumps(meta).encode("utf-8")
    return LENGTH.pack(len(text)) + text + raw


def unpack_arrays(body: bytes) -> tuple[dict[str, Any], bytes]:
    """Split a ``pack_arrays`` body into its JSON header and raw bytes."""
    end = LENGTH.size + LENGTH.unpack_from(body)[0]
    meta: dict[str, Any] = json.loads(body[LENGTH.size : end])
    return meta, body[end:]


# --- child --------------------------------------------------------------------------------------


def _read_exact(fd: int, size: int) -> bytes | None:
    """Read ``size`` bytes from ``fd``; ``None`` at end of file."""
    data = bytearray()
    while len(data) < size:
        chunk = os.read(fd, size - len(data))
        if not chunk:
            return None
        data += chunk
    return bytes(data)


def _read_frame(fd: int) -> tuple[bytes, bytes] | None:
    """Read one frame from ``fd``; ``None`` at end of file."""
    header = _read_exact(fd, HEADER.size)
    if header is None:
        return None
    kind, size = HEADER.unpack(header)
    body = _read_exact(fd, size)
    return None if body is None else (kind, body)


def _die_with_parent() -> None:
    """Ask Linux to SIGKILL this process when the thread that started it exits."""
    if not sys.platform.startswith("linux"):
        return
    import ctypes

    ctypes.CDLL(None).prctl(_PR_SET_PDEATHSIG, signal.SIGKILL)


def _fake_job(mode: str, job: Mapping[str, Any], evaluate: Evaluate) -> None:
    """Test-only: stand in for geomeTRIC with a stall, a death or an unexpected error.

    The stall shapes make one evaluation first, so they stall on an ordinary child turn.
    """
    import ctypes

    import numpy as np

    if mode == "raise_other":
        raise ZeroDivisionError("test-only job flag")
    if mode == "exit":
        os._exit(3)
    if mode == "sigkill":
        os.kill(os.getpid(), signal.SIGKILL)
    evaluate(np.array(job["coordinates"], dtype=np.float64).ravel() / job["bohr_angstrom"])
    if mode == "busy_loop":
        while True:
            pass
    libc = ctypes.CDLL(None)
    if mode == "pause":
        while True:
            libc.pause()
    if mode == "spin":
        lock = ctypes.c_int()
        libc.pthread_spin_init(ctypes.byref(lock), 0)
        libc.pthread_spin_lock(ctypes.byref(lock))
        libc.pthread_spin_lock(ctypes.byref(lock))  # never returns: spins inside native code
    raise ValueError(f"unknown test mode {mode!r}")


def _serve(job: dict[str, Any], read_fd: int, write_fd: int) -> None:
    """Run one job, asking the parent for every energy, and send ``DONE`` or ``FAILED``."""
    import shutil

    import numpy as np
    from geometric import errors

    def evaluate(coords: Any) -> tuple[float, Any]:
        write_frame(write_fd, EVAL, np.ascontiguousarray(coords, dtype=np.float64).tobytes())
        frame = _read_frame(read_fd)
        if frame is None or frame[0] != RESULT:
            raise SystemExit(0)  # the parent is gone or has given up
        body = frame[1]
        gradient = np.frombuffer(body, dtype=np.float64, offset=ENERGY.size).copy()
        return ENERGY.unpack_from(body)[0], gradient

    def keep_trajectory(path: Path) -> None:
        # The parent owns scratch_root and reads the copy; a missing file only leaves the
        # frames unjudged.
        try:
            shutil.copyfile(path, Path(job["scratch_root"]) / TRAJECTORY_NAME)
        except OSError:
            pass

    try:
        if job.get("test_mode"):
            _fake_job(job["test_mode"], job, evaluate)
        result = run_job(job, evaluate, keep_trajectory)
    except Exception as exc:
        name = type(exc).__name__
        retryable = isinstance(exc, tuple(getattr(errors, n) for n in RETRY_ERRORS))
        failure = {"kind": "retry" if retryable else "geometric_other", "detail_code": name}
        write_frame(write_fd, FAILED, json.dumps(failure).encode("utf-8"))
        return
    meta = {"energy": result["energy"], "n_steps": result["n_steps"]}
    raw = np.ascontiguousarray(result["coordinates"], dtype=np.float64).tobytes()
    write_frame(write_fd, DONE, pack_arrays(meta, raw))


def main() -> None:
    """Serve jobs from the parent until ``STOP`` or end of file."""
    _die_with_parent()
    # An interrupt from the terminal reaches the whole process group; the parent decides.
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    # Move the pipes aside so nothing printed by a library can corrupt the protocol.
    read_fd, write_fd = os.dup(0), os.dup(1)
    null = os.open(os.devnull, os.O_RDONLY)
    os.dup2(null, 0)
    os.close(null)
    os.dup2(2, 1)

    import numpy as np
    from geometric import engine, errors, internal, molecule, optimize, params, prepare

    del engine, errors, internal, molecule, optimize, params, prepare  # imported before READY
    write_frame(write_fd, READY)
    while True:
        frame = _read_frame(read_fd)
        if frame is None:
            return
        kind, body = frame
        if kind == STOP:
            report = {
                "modules": sorted(sys.modules),
                "eta_file": sys.modules["eta_rxncat"].__file__,
                "blas_threads": {name: os.environ.get(name) for name in THREAD_VARIABLES},
            }
            write_frame(write_fd, DONE, json.dumps(report).encode("utf-8"))
            return
        if kind != JOB:
            raise SystemExit(2)
        job, raw = unpack_arrays(body)
        if os.getppid() != job["parent_pid"]:
            return
        job["coordinates"] = np.frombuffer(raw, dtype=np.float64).reshape(-1, 3).copy()
        _serve(job, read_fd, write_fd)
