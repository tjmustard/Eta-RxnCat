"""CREST 3.0.2 as an external TS conformer sampler: binary, input, runner, parser (v0.10.0).

Mission §5 R25, T27, T29-T31. CREST (LGPL-3.0-or-later, ``docs/licence-inventory.md``) is
downloaded by the user, never vendored, and only ever run as a separate process with file I/O in a
fresh temporary directory, no shell.

The binary's version and sha256 are read once per process and path. A binary replaced while the
process runs is not detected; its rows stay keyed under the sha256 read first.
"""

import errno
import functools
import math
import os
import re
import resource
import shutil
import signal
import subprocess
import tempfile
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from eta_rxncat.core import MolecularState
from eta_rxncat.engines.errors import CrestUnavailableError, EngineInputError
from eta_rxncat.engines.identity import sha256_file

CREST_ENV = "ETA_RXNCAT_CREST"
"""Environment variable naming the CREST binary (after an explicit ``binary`` argument)."""

THREADS_ENV = "ETA_RXNCAT_CREST_THREADS"
TIMEOUT_ENV = "ETA_RXNCAT_CREST_TIMEOUT_S"
MEMORY_ENV = "ETA_RXNCAT_CREST_MEMORY_MAX_MB"

DEFAULT_THREADS = 8
DEFAULT_TIMEOUT_S = 1800.0

CREST_VERSION = "3.0.2"
CREST_IMPL = 2
"""Keyed as ``crest.impl``: bump it when eta's argv template or CREST's environment changes.

2 (v0.10.4, R15): the argv may carry ``-ewin <kcal/mol>``. A run without a window is unchanged, but
every cached block re-runs once, as the bump promises."""

PROVISION_HINT = (
    "download crest-gnu-12-ubuntu-latest.tar.xz of the CREST v3.0.2 release (sha256 "
    "8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d), extract it into "
    "~/.local/share/eta-rxncat/crest/3.0.2/ and pass binary=... or set ETA_RXNCAT_CREST to its "
    "crest/crest"
)
"""How to provision the binary (named in the ``crest_binary_unavailable`` message)."""

SEED_FILE = "seed.xyz"
CINP_FILE = "constr.inp"
OUTPUT_FILE = "crest_conformers.xyz"

_VERSION = re.compile(r"Version (\d+\.\d+\.\d+)")
_PROBE_STACK_BYTES = 65536 * 1024
_TAIL_LINES = 20


class CrestRunError(RuntimeError):
    """A CREST search that ran and failed (v0.10.0, T27); never cached.

    Attributes:
        code: ``exit_<n>`` (a signal is ``128 + n``), ``timeout``, ``no_output``, ``parse`` or
            ``atom_order_changed``.
    """

    def __init__(self, code: str, message: str = "") -> None:
        """Store the closed code; ``message`` must not name the temporary directory."""
        super().__init__(f"crest failed ({code}){': ' + message if message else ''}")
        self.code = code


@dataclass(frozen=True)
class CrestBinary:
    """A resolved, version-checked and hashed CREST binary."""

    path: Path
    version: str
    sha256: str


@dataclass(frozen=True)
class CrestRuntime:
    """The arguments of a run that are recorded and never keyed (ADR-0016).

    Attributes:
        threads: ``-T`` and ``OMP_NUM_THREADS``.
        timeout_s: The whole process group is killed after this long.
        memory_max_mb: A hard cap on the child (a ``systemd-run`` user scope), or none.

    Raises:
        EngineInputError: A value that is not positive.
    """

    threads: int = DEFAULT_THREADS
    timeout_s: float = DEFAULT_TIMEOUT_S
    memory_max_mb: int | None = None

    def __post_init__(self) -> None:
        """Check the values."""
        if self.threads < 1:
            raise EngineInputError(f"crest: threads must be >= 1, not {self.threads!r}")
        if not self.timeout_s > 0 or not math.isfinite(self.timeout_s):
            raise EngineInputError(f"crest: timeout_s must be > 0, not {self.timeout_s!r}")
        if self.memory_max_mb is not None and self.memory_max_mb < 1:
            raise EngineInputError(f"crest: memory_max_mb must be >= 1, not {self.memory_max_mb!r}")

    @classmethod
    def from_env(cls) -> "CrestRuntime":
        """The defaults, overridden by the three ``ETA_RXNCAT_CREST_*`` variables when set."""
        try:
            threads = int(os.environ.get(THREADS_ENV) or DEFAULT_THREADS)
            timeout_s = float(os.environ.get(TIMEOUT_ENV) or DEFAULT_TIMEOUT_S)
            cap = os.environ.get(MEMORY_ENV) or None
            memory_max_mb = None if cap is None else int(cap)
        except ValueError as exc:
            raise EngineInputError(f"crest: bad runtime environment variable: {exc}") from exc
        return cls(threads=threads, timeout_s=timeout_s, memory_max_mb=memory_max_mb)


@dataclass(frozen=True)
class CrestOutput:
    """CREST's raw conformer block, in the seed's atom order and CREST's order.

    Attributes:
        coordinates: Per conformer, N x 3 Å, in CREST's own (possibly rotated) frame.
        energies_hartree: CREST's energy per conformer; provenance only (v0.10.0, T30).
        argv: The command, the binary written ``crest``, with relative file names.
        wall_time_s: The run's wall time.
    """

    coordinates: list[list[list[float]]]
    energies_hartree: list[float]
    argv: list[str]
    wall_time_s: float


def resolve_binary(binary: str | os.PathLike[str] | None) -> Path:
    """The CREST binary: ``binary``, else ``$ETA_RXNCAT_CREST``, else ``crest`` on ``PATH``.

    Raises:
        CrestUnavailableError: ``crest_binary_unavailable``.
    """
    for candidate in (binary, os.environ.get(CREST_ENV) or None, shutil.which("crest")):
        if candidate is None:
            continue
        path = Path(candidate).expanduser()
        if path.is_file() and os.access(path, os.X_OK):
            return path.resolve()
        if candidate is binary:
            raise CrestUnavailableError(
                "crest_binary_unavailable", f"crest: binary {path} is not an executable file"
            )
    raise CrestUnavailableError(
        "crest_binary_unavailable", f"crest: no CREST binary found; {PROVISION_HINT}"
    )


def parse_crest_version(text: str) -> str:
    """The version ``crest --version`` printed, which must be ``CREST_VERSION``.

    Raises:
        CrestUnavailableError: ``crest_version_mismatch``.
    """
    match = _VERSION.search(text)
    found = None if match is None else match.group(1)
    if found != CREST_VERSION:
        raise CrestUnavailableError(
            "crest_version_mismatch",
            f"crest: need version {CREST_VERSION}, found {found or 'no version line'}",
        )
    return CREST_VERSION


@functools.cache
def _identify(path: Path) -> CrestBinary:
    """Run ``--version`` and hash ``path``, once per process and path."""
    with tempfile.TemporaryDirectory(prefix="eta-crest-") as work:
        try:
            done = subprocess.run(
                [str(path), "--version"],
                cwd=work,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=60,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise CrestUnavailableError(
                "crest_binary_unavailable", f"crest: {path} --version did not run: {exc}"
            ) from exc
    return CrestBinary(path, parse_crest_version(done.stdout + done.stderr), sha256_file(path))


def read_mounts() -> str:
    """The text of ``/proc/self/mounts``."""
    return Path("/proc/self/mounts").read_text(errors="replace")


def filesystem_type(path: Path, mounts: str) -> str | None:
    """The type of the filesystem holding ``path``: the longest mount point that is its prefix.

    A later line at the same mount point wins, as the later mount does.
    """
    resolved = path.resolve()
    best: tuple[int, str] | None = None
    for line in mounts.splitlines():
        fields = line.split()
        if len(fields) < 3:
            continue
        point = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), fields[1]))
        if resolved == point or point in resolved.parents:
            depth = len(point.parts)
            if best is None or depth >= best[0]:
                best = (depth, fields[2])
    return None if best is None else best[1]


def check_temp_root() -> Path:
    """The directory CREST's scratch goes under: ``$TMPDIR``, else the system's; not tmpfs.

    Raises:
        CrestUnavailableError: ``crest_tmpdir_on_tmpfs``.
    """
    root = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
    if filesystem_type(root, read_mounts()) == "tmpfs":
        raise CrestUnavailableError(
            "crest_tmpdir_on_tmpfs",
            f"crest: the temporary root {root} is on tmpfs; set TMPDIR to a directory on disk",
        )
    return root


def check_crest(binary: str | os.PathLike[str] | None = None) -> CrestBinary:
    """Resolve, version-check and hash the binary, and refuse a tmpfs temporary root.

    Raises:
        CrestUnavailableError: with its ``code``.
    """
    found = _identify(resolve_binary(binary))
    check_temp_root()
    return found


def _atoms_line(indices: Sequence[int]) -> str:
    """The 1-based CREST atom list of 0-based ``indices``, with at least two comma items.

    CREST v3.0.2 crashes on an ``atoms:`` line that is a single range
    (``parse_xtbinput.f90:719``), so one item is split: ``8-13`` becomes ``8-12,13``, ``8-9``
    becomes ``8,9`` and the single atom ``8`` is written twice.
    """
    runs: list[list[int]] = []
    for atom in sorted({int(i) + 1 for i in indices}):
        if runs and atom == runs[-1][1] + 1:
            runs[-1][1] = atom
        else:
            runs.append([atom, atom])
    if len(runs) == 1:
        first, last = runs[0]
        runs = [[first, max(first, last - 1)], [last, last]]
    return ",".join(f"{a}-{b}" if b > a else f"{a}" for a, b in runs)


def write_cinp(frozen_indices: Sequence[int], n_atoms: int) -> str:
    """The ``--cinp`` text: ``$fix`` the frozen atoms, ``$metadyn`` all the others.

    Raises:
        EngineInputError: No frozen atom, or an index outside the molecule.
    """
    frozen = sorted({int(i) for i in frozen_indices})
    if not frozen or frozen[0] < 0 or frozen[-1] >= n_atoms:
        raise EngineInputError(f"crest: frozen indices {frozen} for {n_atoms} atoms")
    mobile = [i for i in range(n_atoms) if i not in set(frozen)]
    text = f"$fix\n  atoms: {_atoms_line(frozen)}\n"
    if mobile:
        text += f"$metadyn\n  atoms: {_atoms_line(mobile)}\n"
    return text + "$end\n"


def seed_xyz(seed: MolecularState) -> str:
    """CREST's input geometry, in eta's atom order."""
    rows = [
        f"{symbol} {x:.6f} {y:.6f} {z:.6f}"
        for symbol, (x, y, z) in zip(seed.symbols, seed.coordinates, strict=True)
    ]
    return "\n".join([str(len(rows)), "eta seed", *rows]) + "\n"


def parse_conformers(
    text: str, symbols: Sequence[str]
) -> tuple[list[list[list[float]]], list[float]]:
    """``crest_conformers.xyz`` as ``(coordinates, energies_hartree)``, in the file's order.

    Raises:
        CrestRunError: ``no_output`` (no structure), ``parse`` or ``atom_order_changed``.
    """
    lines = text.rstrip().splitlines()
    if not lines:
        raise CrestRunError("no_output", f"{OUTPUT_FILE} is empty")
    wanted = [s.capitalize() for s in symbols]
    coordinates: list[list[list[float]]] = []
    energies: list[float] = []
    start = 0
    try:
        while start < len(lines):
            count = int(lines[start])
            energy = float(lines[start + 1].split()[0])
            rows = [lines[start + 2 + k].split() for k in range(count)]
            if [row[0].capitalize() for row in rows] != wanted:
                raise CrestRunError(
                    "atom_order_changed", f"structure {len(energies)} is not the seed's elements"
                )
            xyz = [[float(row[1]), float(row[2]), float(row[3])] for row in rows]
            if not math.isfinite(energy) or not all(math.isfinite(v) for r in xyz for v in r):
                raise ValueError("a value is not finite")
            coordinates.append(xyz)
            energies.append(energy)
            start += count + 2
    except (ValueError, IndexError) as exc:
        raise CrestRunError("parse", f"{OUTPUT_FILE}: {exc}") from exc
    return coordinates, energies


def build_argv(
    binary: Path | str,
    method: str,
    charge: int,
    spin_multiplicity: int,
    runtime: CrestRuntime,
    *,
    ewin_kcal_mol: float | None = None,
) -> list[str]:
    """The command, wrapped in a memory-capped ``systemd-run`` user scope when a cap is given.

    ``ewin_kcal_mol`` (v0.10.4, R15) adds ``-ewin <value>``, CREST's energy window; ``None`` adds
    nothing, so the argv is the one of ``CREST_IMPL`` 1.
    """
    argv = [
        str(binary),
        SEED_FILE,
        f"--{method}",
        "--cinp",
        CINP_FILE,
        "--subrmsd",
        "--chrg",
        str(charge),
        "--uhf",
        str(spin_multiplicity - 1),
        "-T",
        str(runtime.threads),
    ]
    if ewin_kcal_mol is not None:
        argv += ["-ewin", f"{ewin_kcal_mol:g}"]
    if runtime.memory_max_mb is None:
        return argv
    return [
        "systemd-run",
        "--user",
        "--scope",
        "--quiet",
        "-p",
        f"MemoryMax={runtime.memory_max_mb}M",
        "-p",
        "MemorySwapMax=0",
        *argv,
    ]


def _stack_limit_fallback_kib() -> int | None:
    """The soft stack limit (KiB) to take when an unlimited one is refused, or ``None``.

    Read from this process without changing anything: the hard limit, else 64 MiB when the hard
    limit is unlimited, and never below the current soft limit. ``None`` when the soft limit is
    already unlimited (nothing to raise).
    """
    soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
    if soft == resource.RLIM_INFINITY:
        return None
    wanted = _PROBE_STACK_BYTES if hard == resource.RLIM_INFINITY else hard
    return max(soft, wanted) // 1024


def stack_limited_argv(argv: list[str]) -> list[str]:
    """``argv`` behind a ``sh`` that sets the child's stack limit, then ``exec``s it.

    The child gets the stack limit it always had: unlimited, else 64 MiB or the hard limit,
    whichever the system allows. It is set by ``ulimit`` in a small shell that replaces itself
    with CREST, not by a ``preexec_fn``: a ``preexec_fn`` forces a full ``fork()`` of this
    process, and until the child's ``exec`` its resident pages count a second time in a
    process-tree total (v0.10.4, slice 13; the NHC line peak read 15,091 MB against a 7,936 MB
    declaration).

    ``argv`` is not recorded in this form: callers record the unwrapped list.
    """
    fallback = _stack_limit_fallback_kib()
    script = "ulimit -s unlimited 2>/dev/null"
    script += f" || ulimit -S -s {fallback} 2>/dev/null" if fallback is not None else " || :"
    return ["/bin/sh", "-c", f'{script}; exec "$@"', "sh", *argv]


def _refuse_unstartable(argv0: str) -> None:
    """Raise the ``OSError`` a direct launch of ``argv0`` would have raised.

    The shell would turn a missing or non-executable binary into exit 126 or 127, which CREST can
    also return; the launch error stays exact by checking first.
    """
    if os.sep in argv0:
        if not os.path.exists(argv0):
            raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), argv0)
        if not os.access(argv0, os.X_OK) or os.path.isdir(argv0):
            raise PermissionError(errno.EACCES, os.strerror(errno.EACCES), argv0)
    elif shutil.which(argv0) is None:
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), argv0)


def _kill_group(process: "subprocess.Popen[bytes]") -> None:
    """Kill every process left in the child's group (it leads its own session)."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def _tail(path: Path, work: Path) -> str:
    lines = path.read_text(errors="replace").splitlines()[-_TAIL_LINES:]
    return "\n".join(lines).replace(str(work), "<tmp>")


def run_crest(
    binary: CrestBinary,
    seed: MolecularState,
    cinp: str,
    method: str,
    runtime: CrestRuntime,
    *,
    ewin_kcal_mol: float | None = None,
) -> CrestOutput:
    """Run one CREST conformer search on ``seed`` in a fresh temporary directory.

    ``ewin_kcal_mol`` is CREST's own energy window (``build_argv``); ``None`` leaves its default.

    The child leads its own process group, which is killed on timeout and swept after any run; the
    directory is removed in every case.

    Raises:
        CrestUnavailableError: ``crest_tmpdir_on_tmpfs``, or ``crest_binary_unavailable`` when the
            command cannot be started.
        CrestRunError: with its closed code.
    """
    root = check_temp_root()
    work = Path(tempfile.mkdtemp(prefix="eta-crest-", dir=root)).resolve()
    try:
        (work / SEED_FILE).write_text(seed_xyz(seed))
        (work / CINP_FILE).write_text(cinp)
        argv = build_argv(
            binary.path,
            method,
            seed.charge,
            seed.spin_multiplicity,
            runtime,
            ewin_kcal_mol=ewin_kcal_mol,
        )
        env = {**os.environ, "OMP_NUM_THREADS": str(runtime.threads), "OMP_STACKSIZE": "500M"}
        start = time.perf_counter()
        with (work / "crest.out").open("wb") as out, (work / "crest.err").open("wb") as err:
            try:
                _refuse_unstartable(argv[0])
                process = subprocess.Popen(
                    stack_limited_argv(argv),
                    cwd=work,
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=out,
                    stderr=err,
                    start_new_session=True,
                )
            except OSError as exc:
                raise CrestUnavailableError(
                    "crest_binary_unavailable", f"crest: cannot start {argv[0]}: {exc.strerror}"
                ) from exc
            try:
                code = process.wait(timeout=runtime.timeout_s)
            except subprocess.TimeoutExpired:
                raise CrestRunError("timeout", f"after {runtime.timeout_s:g} s") from None
            finally:
                _kill_group(process)
        wall = time.perf_counter() - start
        if code != 0:
            number = code if code > 0 else 128 - code
            raise CrestRunError(f"exit_{number}", _tail(work / "crest.err", work))
        output = work / OUTPUT_FILE
        if not output.is_file():
            raise CrestRunError("no_output", f"no {OUTPUT_FILE}")
        coordinates, energies = parse_conformers(output.read_text(errors="replace"), seed.symbols)
        recorded = [("crest" if a == str(binary.path) else a) for a in argv]
        return CrestOutput(coordinates, energies, recorded, wall)
    finally:
        shutil.rmtree(work, ignore_errors=True)
