"""eta's own structures, by role (v0.10.7, slice 07).

Every unit and integration test that needs "a molecule" or "a transition state" reads it through
``our_xyz``. A role is the name the test reasons in (``TS1a_n``, ``cyclopentadiene``, ``N_14``), and
each role has one file of ours under ``tests/fixtures/v0.10.7/structures/``: a TS role has its
searched result (``<role>.result.xyz``), a molecule or product role has its relaxed structure
(``<role>.relaxed.xyz``). The files hold eta's own results (slice 04); none is a paper's structure.

The old file names are still accepted for a role (``TS1a_n.xyz``, ``xyz/TS1a_n.xyz``,
``1_cyclopentadiene.xyz``): the extension and the leading ``<n>_`` of a molecule are dropped, so a
module that named a file by its old name keeps its call and changes only where the call lands.
``O_13`` has no file of ours (TJ dropped it, 2026-12-21), so asking for it raises. The three
``r_*_cyclopropene`` files of ``tests/e2e/data/e2e5/xyz/`` were never a paper's: eta embedded them
from SMILES (see that folder's SOURCES.md), so they stay where they are and
``our_xyz`` returns them for their roles.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OURS = REPO / "tests" / "fixtures" / "v0.10.7" / "structures"
"""The folder of our structures."""

_SUFFIXES = (".result.xyz", ".relaxed.xyz")
_EMBEDDED = REPO / "tests" / "e2e" / "data" / "e2e5" / "xyz"
"""Where eta's own RDKit-embedded ``r_*`` files stay."""


def role_of(name: str) -> str:
    """Return the role named by ``name``, a role or an old file name.

    ``xyz/1_cyclopentadiene.xyz`` and ``cyclopentadiene`` both give ``cyclopentadiene``.
    """
    stem = Path(name).name.removesuffix(".xyz")
    return re.sub(r"^\d+_", "", stem)


def our_xyz(name: str) -> Path:
    """Return the path of our structure for the role ``name`` (a role or an old file name).

    Raises:
        FileNotFoundError: When the role has no structure of ours (``O_13``, which was dropped).
    """
    role = role_of(name)
    if role.startswith("r_") and (_EMBEDDED / f"{role}.xyz").is_file():
        return _EMBEDDED / f"{role}.xyz"
    for suffix in _SUFFIXES:
        path = OURS / f"{role}{suffix}"
        if path.is_file():
            return path
    raise FileNotFoundError(f"no structure of ours for the role {role!r} under {OURS}")


def our_roles() -> tuple[str, ...]:
    """Return the roles that have a structure of ours, sorted."""
    roles = {
        path.name.removesuffix(suffix)
        for suffix in _SUFFIXES
        for path in OURS.glob(f"*{suffix}")
        if "." not in path.name.removesuffix(suffix)
    }
    return tuple(sorted(roles))
