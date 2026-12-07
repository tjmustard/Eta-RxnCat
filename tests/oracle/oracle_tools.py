"""Test-only oracles for the pairing (OPR.0.10.4.8, ADR-0098; evidence, never a gate).

spyrmsd (MIT; dev dependency; networkx backend, BSD-3) is the exact symmetry-corrected reference
on molecules whose graph has at most ``SPYRMSD_CAP`` automorphisms (it enumerates them). The iRMSD
and molalign/conformsd tools are outside binaries (LGPL-3.0 and GPL-3.0), named by
``ETA_RXNCAT_IRMSD`` (the ``irmsd`` entry point of an isolated venv outside every repo, TJ Q-O1 B)
and ``ETA_RXNCAT_MOLALIGN`` (no binary exists); nothing of theirs is read, only their program
output. Nothing here is imported by ``src/``.
"""

import os
import shutil
import subprocess
import warnings
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

SPYRMSD_CAP = 5_000
"""spyrmsd's isomorphism search is exponential: it runs only where eta's own count is small."""

Array = NDArray[np.float64]


def spyrmsd_available() -> bool:
    """Spyrmsd available."""
    try:
        import spyrmsd  # noqa: F401
    except ImportError:
        return False
    return True


def spyrmsd_value(
    symbols: Sequence[str], bonds: Sequence[tuple[int, int]], reference: Array, other: Array
) -> float:
    """Return spyrmsd's symmetry-corrected, best-fit RMSD of ``other`` onto ``reference``."""
    import spyrmsd
    from rdkit import Chem
    from spyrmsd import rmsd

    with warnings.catch_warnings():  # "the backend is already networkx" on every later call
        warnings.simplefilter("ignore", UserWarning)
        spyrmsd.set_backend("networkx")
    table = Chem.GetPeriodicTable()
    numbers = np.asarray([table.GetAtomicNumber(s) for s in symbols])
    n = len(symbols)
    adjacency = np.zeros((n, n))
    for i, j in bonds:
        adjacency[i, j] = adjacency[j, i] = 1.0
    return float(
        rmsd.symmrmsd(
            reference, other, numbers, numbers, adjacency, adjacency, center=True, minimize=True
        )
    )


def write_xyz(path: Path, symbols: Sequence[str], xyz: Array) -> None:
    """Write one structure as an xyz file."""
    lines = [str(len(symbols)), "pair"]
    lines += [f"{s} {x:.8f} {y:.8f} {z:.8f}" for s, (x, y, z) in zip(symbols, xyz, strict=True)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def irmsd_value(
    binary: Path, workdir: Path, symbols: Sequence[str], reference: Array, other: Array
) -> tuple[float | None, int]:
    """Return ``(iRMSD in Angstrom or None, exit code)`` from ``irmsd compare --inversion off``.

    Only the program's result line is read. Its stderr is discarded unread, and a non-zero exit
    is reported as the exit code alone ("oracle failed: exit N"), never debugged.
    ``--inversion off`` because eta's pairing never reflects (a mirror image is a different
    structure).
    """
    first, second = workdir / "a.xyz", workdir / "b.xyz"
    write_xyz(first, symbols, reference)
    write_xyz(second, symbols, other)
    try:
        done = subprocess.run(
            [str(binary), "compare", "--inversion", "off", str(first), str(second)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=600,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, 124
    if done.returncode != 0:
        return None, done.returncode
    for line in reversed(done.stdout.splitlines()):
        if line.startswith("iRMSD:"):
            try:
                return float(line.split()[1]), 0
            except (IndexError, ValueError):
                break
    return None, 0


def binary_path(variable: str) -> Path | None:
    """Return the executable named by an environment variable, or ``None`` when it is not set."""
    value = os.environ.get(variable)
    if not value:
        return None
    path = Path(value)
    if path.is_file() and os.access(path, os.X_OK):
        return path
    found = shutil.which(value)
    return Path(found) if found else None
