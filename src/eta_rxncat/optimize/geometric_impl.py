"""geomeTRIC 1.1.1 behind the ``Optimizer`` interface (TJ Q3 "A"; R2, R44, R45; DV-13, DV-14).

geomeTRIC is the optional ``opt-geometric`` extra and is imported only inside functions, here
and in ``eta_rxncat._geometric_worker``, which holds the only code that calls it (v0.8.0, R29).
``process="inline"`` runs that code in this process; ``process="worker"`` runs it in a child
that is watched for inactivity and answered over a pipe (``optimize.worker_client``). In both
modes the engine runs here, and the frames and the tally are made here.

Every engine evaluation is captured as an ``OptimizationFrame`` (v0.7.0): the result carries them,
and ``capture_frames`` gives them to a caller whose run raises.
"""

import importlib.metadata
import logging
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Any, ClassVar, Literal, Self, get_args

from eta_rxncat import _geometric_worker as worker
from eta_rxncat.core import (
    MolecularState,
    OptimizationFrame,
    OptimizationResult,
    OptimizerIdentity,
)
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.engines import BOHR_ANGSTROM, Engine, OptionSpec
from eta_rxncat.optimize.base import (
    DihedralConstraint,
    Optimizer,
    check_constraints,
    constraints_text,
    frame_sink,
)
from eta_rxncat.optimize.errors import (
    OptimizationFailedError,
    OptimizerInputError,
    OptimizerUnavailableError,
)
from eta_rxncat.optimize.worker_client import WorkerClient

CONVERGENCE_SETS = (
    "GAU",
    "NWCHEM_LOOSE",
    "GAU_LOOSE",
    "TURBOMOLE",
    "INTERFRAG_TIGHT",
    "GAU_TIGHT",
    "GAU_VERYTIGHT",
)
"""geomeTRIC 1.1.1's named convergence sets (``params.py``)."""

COORDSYS = ("tric", "cart", "dlc", "hdlc")
"""Coordinate systems offered (the subset of ``run_optimizer``'s table this package uses)."""

DIHEDRAL_TOL_DEG = 0.1
"""A converged constrained dihedral must be within this of its target (degrees)."""

ProcessMode = Literal["worker", "inline"]
"""Where geomeTRIC runs: a watched child process, or this one."""

ACCEPTED_MATCH_TOL_ANGSTROM = 1e-6
"""Largest coordinate difference at which a trajectory-file frame is an evaluated one (R33).

Measured (M11): matching frames differ by at most 5.0e-11 Angstrom, the nearest other evaluation
by at least 5.3e-4 Angstrom.
"""

UNAVAILABLE = (
    "geomeTRIC is not installed: the geometric optimizer needs the opt-geometric extra "
    "(uv sync --extra opt-geometric)"
)


def _geometric() -> Any:
    """Import and return the ``geometric`` package, or raise ``OptimizerUnavailableError``."""
    try:
        import geometric
    except ImportError as exc:
        raise OptimizerUnavailableError(UNAVAILABLE) from exc
    return geometric


def _wrap_deg(angle: float) -> float:
    """Return ``angle`` wrapped to (-180, 180]."""
    wrapped = math.fmod(angle, 360.0)
    if wrapped <= -180.0:
        wrapped += 360.0
    elif wrapped > 180.0:
        wrapped -= 360.0
    return wrapped


def dihedral_deg(coords: Sequence[Sequence[float]], atoms: tuple[int, int, int, int]) -> float:
    """Return the dihedral angle of four atoms in degrees, in (-180, 180]."""
    p0, p1, p2, p3 = (coords[i] for i in atoms)
    b0 = [p0[k] - p1[k] for k in range(3)]
    b1 = [p2[k] - p1[k] for k in range(3)]
    b2 = [p3[k] - p2[k] for k in range(3)]

    def dot(a: list[float], b: list[float]) -> float:
        return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

    def cross(a: list[float], b: list[float]) -> list[float]:
        return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]

    norm = math.sqrt(dot(b1, b1))
    unit = [x / norm for x in b1]
    v = [b0[k] - dot(b0, unit) * unit[k] for k in range(3)]
    w = [b2[k] - dot(b2, unit) * unit[k] for k in range(3)]
    x = dot(v, w)
    y = dot(cross(unit, v), w)
    return _wrap_deg(math.degrees(math.atan2(y, x)))


def _read_xyz_frames(path: Path, n_atoms: int) -> list[Any]:
    """Return each frame of a multi-frame XYZ file as an N x 3 array.

    Raises:
        OSError: The file cannot be read.
        ValueError: It is not a multi-frame XYZ file of ``n_atoms`` atoms.
    """
    import numpy as np

    lines = path.read_text(encoding="utf-8").rstrip().splitlines()
    frames: list[Any] = []
    start = 0
    while start < len(lines):
        rows = lines[start + 2 : start + 2 + n_atoms]
        if int(lines[start]) != n_atoms or len(rows) != n_atoms:
            raise ValueError(f"frame at line {start + 1} does not hold {n_atoms} atoms")
        xyz = np.asarray([[float(v) for v in row.split()[1:4]] for row in rows], dtype=np.float64)
        if xyz.shape != (n_atoms, 3):
            raise ValueError(f"frame at line {start + 1} is not {n_atoms} x 3")
        frames.append(xyz)
        start += n_atoms + 2
    return frames


def _mark_accepted(frames: list[OptimizationFrame], first: int, path: Path) -> None:
    """Set ``accepted_bool`` on ``frames[first:]`` from one ladder step's trajectory file.

    Each frame of the file matches the first later unmatched evaluated frame within
    ``ACCEPTED_MATCH_TOL_ANGSTROM``; matched frames become ``True``, the step's others ``False``.
    A missing or unreadable file, or a file frame without a match, leaves every frame ``None``.
    Never raises: the marking is a label and must not change a run's outcome.
    """
    try:
        import numpy as np

        evaluated = [np.asarray(f.coordinates_angstrom, dtype=np.float64) for f in frames[first:]]
        if not evaluated:
            return
        written = _read_xyz_frames(path, len(evaluated[0]))
        if not written:
            return
        matched: set[int] = set()
        k = 0
        for xyz in written:
            while k < len(evaluated) and not (
                np.max(np.abs(evaluated[k] - xyz)) <= ACCEPTED_MATCH_TOL_ANGSTROM
            ):
                k += 1
            if k == len(evaluated):
                return
            matched.add(k)
            k += 1
        for i in range(len(evaluated)):
            frames[first + i] = frames[first + i].model_copy(update={"accepted_bool": i in matched})
    except Exception:
        logging.getLogger(__name__).debug("accepted frames not marked", exc_info=True)


@dataclass
class _Tally:
    """Engine calls, last energy and frames, across every ladder step of one run."""

    calls: int = 0
    last_energy: float | None = None
    frames: list[OptimizationFrame] = field(default_factory=list)


def _evaluator(
    state: MolecularState, engine: Engine, tally: _Tally, ladder_step: str
) -> worker.Evaluate:
    """Return ``evaluate`` over an eta ``Engine`` (Bohr in; Eh and the gradient in Eh/Bohr out)."""

    def evaluate(coords: Any) -> tuple[float, Any]:
        import numpy as np

        xyz = np.asarray(coords, dtype=np.float64).reshape(-1, 3) * BOHR_ANGSTROM
        current = MolecularState.model_validate({**state.model_dump(), "coordinates": xyz.tolist()})
        tally.calls += 1
        # eta_rxncat's EngineError is deliberately not caught: it ends the optimization.
        result = engine.evaluate(current, forces=True)
        forces = np.asarray(result.forces_hartree_per_bohr, dtype=np.float64)
        tally.last_energy = result.energy_hartree
        # Built whole, then appended once: a failure cannot leave half a frame.
        frame = OptimizationFrame(
            coordinates_angstrom=current.coordinates,
            energy_hartree=result.energy_hartree,
            max_gradient_hartree_per_bohr=float(np.max(np.abs(forces))),
            ladder_step=ladder_step,
        )
        tally.frames.append(frame)
        return result.energy_hartree, -forces.ravel()

    return evaluate


class GeometricOptimizer(Optimizer):
    """geomeTRIC 1.1.1 with a recorded three-step recovery ladder (US-008).

    Keyed options: ``coordsys`` (tric), ``convergence_set`` (GAU), ``maxiter`` (300), ``trust``
    (0.1 Bohr) and ``hessian`` (never). Ladder: ``tric`` (the given options), then
    ``tric_tight_trust`` (``trust=0.03``, ``hessian="first"``), then ``cartesian``
    (``coordsys="cart"``, ``trust=0.05``) for an unconstrained run or ``hdlc``
    (``coordsys="hdlc"``, ``trust=0.05``) for a constrained one (R45). A step is tried only after
    the previous one raised ``GeomOptNotConvergedError`` (also what reaching ``maxiter`` raises)
    or ``GeomOptStructureError``.

    With ``process="worker"`` (the default since v0.8.0) geomeTRIC runs in one persistent child
    per instance, with ``WORKER_BLAS_THREADS`` BLAS threads, and this process keeps its directory
    and logging. The child is killed on a stall, an engine error or ``close()``, and restarted
    when next needed. A worker result records ``worker_blas_threads`` among its options (a runtime
    setting, never keyed); on a soft constrained case a different thread count can converge to a
    different minimum.

    With ``process="inline"``, while a step runs the working directory of the whole process is a
    temporary one. Relative paths used by a host program's own threads resolve there in the
    meantime, so a threaded host should use absolute paths. Nothing bounds an inline stall.

    In both modes the lock that serialises runs is not reentrant: an engine that calls
    ``minimize`` again from inside ``evaluate`` deadlocks.
    """

    OPTIONS: ClassVar[Mapping[str, OptionSpec]] = {
        "coordsys": OptionSpec(str, "tric", frozenset(COORDSYS)),
        "convergence_set": OptionSpec(str, "GAU", frozenset(CONVERGENCE_SETS)),
        "maxiter": OptionSpec(int, 300),
        "trust": OptionSpec(float, 0.1),
        "hessian": OptionSpec(str, "never", frozenset({"never", "first"})),
    }

    _worker: WorkerClient | None = None
    _test_mode: str | None = None
    """Test-only: makes the worker stand in for geomeTRIC with a stall or a failure."""

    def __init__(self, process: ProcessMode = "worker") -> None:
        """Check that geomeTRIC is importable; no process is started yet.

        Args:
            process: Where geomeTRIC runs.

        Raises:
            OptimizerInputError: ``process`` is neither ``worker`` nor ``inline``.
            OptimizerUnavailableError: geomeTRIC is not installed
                (``uv sync --extra opt-geometric``).
        """
        if process not in get_args(ProcessMode):
            raise OptimizerInputError(
                f"GeometricOptimizer: process must be one of {list(get_args(ProcessMode))}, "
                f"not {process!r}"
            )
        _geometric()
        if process == "worker":
            self._worker = WorkerClient()

    @property
    def process(self) -> ProcessMode:
        """Where geomeTRIC runs."""
        return "inline" if self._worker is None else "worker"

    def close(self) -> None:
        """Stop the worker process, if one is running; a later run starts a new one."""
        if self._worker is not None:
            self._worker.close()

    def __enter__(self) -> Self:
        """Return the optimizer."""
        return self

    def __exit__(self, *exc: object) -> None:
        """Stop the worker process."""
        self.close()

    def __del__(self) -> None:
        """Kill a worker that was never closed."""
        if self._worker is not None:
            self._worker.kill()

    @property
    def identity(self) -> OptimizerIdentity:
        """``geometric`` at the installed version."""
        return OptimizerIdentity(name="geometric", version=importlib.metadata.version("geometric"))

    def resolved_options(self, options: Mapping[str, ScalarValue] | None) -> dict[str, ScalarValue]:
        """Resolve the options; ``maxiter`` must be >= 1 and ``trust`` > 0 and finite."""
        resolved = super().resolved_options(options)
        maxiter = resolved["maxiter"]
        if not isinstance(maxiter, int) or maxiter < 1:
            raise OptimizerInputError(f"GeometricOptimizer: maxiter must be >= 1, not {maxiter!r}")
        trust = resolved["trust"]
        if not isinstance(trust, float) or not (math.isfinite(trust) and trust > 0.0):
            raise OptimizerInputError(f"GeometricOptimizer: trust must be > 0, not {trust!r}")
        return resolved

    @staticmethod
    def ladder(
        options: Mapping[str, ScalarValue], constrained: bool
    ) -> list[tuple[str, dict[str, ScalarValue]]]:
        """Return the recovery steps as ``(name, options)`` pairs."""
        last: tuple[str, dict[str, ScalarValue]] = (
            ("hdlc", {**options, "coordsys": "hdlc", "trust": 0.05})
            if constrained
            else ("cartesian", {**options, "coordsys": "cart", "trust": 0.05})
        )
        return [
            ("tric", dict(options)),
            ("tric_tight_trust", {**options, "trust": 0.03, "hessian": "first"}),
            last,
        ]

    def minimize(
        self,
        state: MolecularState,
        engine: Engine,
        *,
        frozen_atom_indices: Sequence[int] = (),
        dihedral_constraints: Sequence[DihedralConstraint] = (),
        options: Mapping[str, ScalarValue] | None = None,
    ) -> OptimizationResult:
        """Minimise ``state`` on ``engine`` through the recovery ladder.

        Raises:
            OptimizerInputError: Bad options or constraints, or ``coordsys="cart"`` with a
                constraint (geomeTRIC refuses constraints in Cartesian coordinates, R45); raised
                before any engine call.
            OptimizationFailedError: Every step failed, or a constrained dihedral of the converged
                geometry is more than 0.1 deg from its target.
            OptimizerStallError: Worker mode: geomeTRIC missed a watchdog budget.
            OptimizerWorkerDiedError: Worker mode: the child ended without an answer.
            OptimizerWorkerError: Worker mode: geomeTRIC raised anything but a ladder error.
            eta_rxncat.engines.EngineError: Raised by the engine; no further step is tried.
        """
        frozen = list(frozen_atom_indices)
        dihedrals = list(dihedral_constraints)
        check_constraints(state, frozen, dihedrals)
        resolved = self.resolved_options(options)
        constrained = bool(frozen or dihedrals)
        if constrained and resolved["coordsys"] == "cart":
            raise OptimizerInputError(
                "coordsys 'cart' cannot hold constraints (geomeTRIC refuses them in Cartesian "
                "coordinates); use tric, dlc or hdlc"
            )
        text = constraints_text(frozen, dihedrals)
        geometric_text = self._geometric_constraints(frozen, dihedrals)
        errors = _geometric().errors
        retry: tuple[type[BaseException], ...] = tuple(
            getattr(errors, n) for n in worker.RETRY_ERRORS
        )

        tried: list[str] = []
        sink = frame_sink()
        tally = _Tally() if sink is None else _Tally(frames=sink)
        first_frame = len(tally.frames)
        for name, step_options in self.ladder(resolved, constrained):
            tried.append(name)
            try:
                coords, energy, n_steps = self._run(
                    state, engine, step_options, geometric_text, tally, name
                )
            except retry:
                continue
            final = state.model_copy(update={"coordinates": coords})
            for constraint in dihedrals:
                phi = dihedral_deg(coords, constraint.atoms)
                if abs(_wrap_deg(phi - constraint.value_deg)) > DIHEDRAL_TOL_DEG:
                    raise OptimizationFailedError(
                        f"dihedral {list(constraint.atoms)} converged at {phi:.4f} deg, target "
                        f"{constraint.value_deg:.4f} deg (tolerance {DIHEDRAL_TOL_DEG})",
                        steps=tuple(tried),
                        last_energy_hartree=energy,
                    )
            recorded = dict(resolved)
            if text:
                recorded["constraints"] = text
            if self._worker is not None:
                recorded["worker_blas_threads"] = worker.WORKER_BLAS_THREADS
            return OptimizationResult(
                final_state=final,
                final_energy_hartree=energy,
                converged=True,
                n_steps=n_steps,
                n_engine_calls=tally.calls,
                recovery_steps=tried,
                optimizer=self.identity,
                options=recorded,
                frames=tally.frames[first_frame:],
            )
        raise OptimizationFailedError(
            "geomeTRIC did not converge on any recovery step",
            steps=tuple(tried),
            last_energy_hartree=tally.last_energy,
        )

    @staticmethod
    def _geometric_constraints(
        frozen: Sequence[int], dihedrals: Sequence[DihedralConstraint]
    ) -> str:
        """Return the geomeTRIC constraint text (1-based indices), or ``""``."""
        blocks: list[str] = []
        if frozen:
            blocks.append("$freeze\nxyz " + ",".join(str(i + 1) for i in sorted(frozen)) + "\n")
        if dihedrals:
            lines = [
                "dihedral " + " ".join(str(a + 1) for a in c.atoms) + f" {c.value_deg:.6f}"
                for c in dihedrals
            ]
            blocks.append("$set\n" + "\n".join(lines) + "\n")
        return "".join(blocks)

    def _run(
        self,
        state: MolecularState,
        engine: Engine,
        options: Mapping[str, ScalarValue],
        constraint_text: str,
        tally: _Tally,
        ladder_step: str,
    ) -> tuple[list[list[float]], float, int]:
        """Run one ladder step; return (coords in Angstrom, energy, steps)."""
        job: dict[str, Any] = {
            "symbols": list(state.symbols),
            "coordinates": state.coordinates,
            "options": dict(options),
            "constraint_text": constraint_text,
            "bohr_angstrom": BOHR_ANGSTROM,
        }
        evaluate = _evaluator(state, engine, tally, ladder_step)
        mark = partial(_mark_accepted, tally.frames, len(tally.frames))
        if self._worker is None:
            result = worker.run_job(job, evaluate, mark)
        else:
            if self._test_mode is not None:
                job["test_mode"] = self._test_mode
            answer, failed = self._worker.run(job, evaluate, mark)
            if answer is None:  # a ladder error in the child: raise it here for the ladder
                raise getattr(_geometric().errors, failed)("raised in the geomeTRIC worker")
            result = answer
        return result["coordinates"].tolist(), result["energy"], result["n_steps"]
