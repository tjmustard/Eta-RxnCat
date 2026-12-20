"""Tests of external-SI cases skip cleanly without the SI and run with it (v0.10.4, slice 13).

A case with ``si.sha256`` keeps its coordinates outside the repository (``ETA_RXNCAT_SI_DIR``).
Every test that reads such a case imports its mark from here, so the skip reason is one sentence:

* ``"<case>: SI not supplied (set ETA_RXNCAT_SI_DIR; see SOURCES.md)"``;
* ``"<case>: graph not built (run tests/e2e/build_case_graph.py)"`` when only the graph is absent.

The marks decide from the directory listing alone: no file is read or hashed at collection, so a
case that cannot be loaded never takes collection down. Files derived from the SI by earlier runs
(the v0.10.2 review fixtures, which are not in the repo) live under
``$ETA_RXNCAT_SI_DIR/<case>/local-fixtures/<path under tests/fixtures/>`` and are read through
``local_fixture``, which checks each file's sha256.

The NHC, Ir and CPA (v0.10.7) cases are external-SI. CPA's pre-v0.10.7 review bundles and TS
review structures are kept under the same ``local-fixtures`` layout; no test reads them.
"""

import hashlib
from collections.abc import Iterable
from pathlib import Path

import pytest

from eta_rxncat.casestudy.si import SI_ENV, si_root, si_state

CASES = Path(__file__).resolve().parent / "e2e" / "data" / "cases"
CPA_CASE = CASES / "cpa-aza-cope-falcone2021"
NHC_CASE = CASES / "nhc-michael-wang2020"
IR_CASE = CASES / "ir-ps-hydrogenation-faiges2021"


def skip_reason(case_dir: Path) -> str | None:
    """Why ``case_dir``'s tests cannot run here, or ``None`` when they can."""
    state = si_state(case_dir)
    return state.reason if state.status in ("absent", "incomplete") else None


def si_mark(case_dir: Path) -> pytest.MarkDecorator:
    """A ``skipif`` mark for a test that reads ``case_dir`` (no effect for an in-tree case)."""
    reason = skip_reason(case_dir)
    return pytest.mark.skipif(reason is not None, reason=reason or "")


requires_cpa = si_mark(CPA_CASE)
"""Skips a test that reads the CPA case's structures (``load_case``, its plans, graph or xyz)."""

requires_nhc = si_mark(NHC_CASE)
"""Skips a test that reads the NHC case (``load_case``, its plans, its graph or its xyz)."""

requires_ir = si_mark(IR_CASE)
"""Skips a test that reads the Ir case's structures (``load_case``, its plan, graph or xyz)."""


def named(names: Iterable[str]) -> list[pytest.ParameterSet]:
    """``pytest.param(name)`` per case name, skipped for a case whose SI is not supplied.

    The test ids stay the bare case names, so a case without an external SI is unchanged.
    """
    return [pytest.param(name, marks=si_mark(CASES / name)) for name in names]


def case_param(path: Path, **kwargs: object) -> pytest.ParameterSet:
    """``pytest.param(path, id=<case dir name>)`` with the SI skip when ``path``'s case needs it."""
    reason = skip_reason(path.parent)
    marks = [pytest.mark.skip(reason=reason)] if reason else []
    return pytest.param(path, id=path.parent.name, marks=marks, **kwargs)


def local_fixture(case_dir: Path, relative: str, sha256: str) -> Path | None:
    """``$ETA_RXNCAT_SI_DIR/<case>/local-fixtures/<relative>`` when it is there and pinned.

    Args:
        case_dir: The case directory.
        relative: The path the file had under ``tests/fixtures/``.
        sha256: The file's pinned sha256 (the pre-purge file's).

    Returns:
        The file, or ``None`` when the variable is unset or the file is absent.

    Raises:
        AssertionError: The file is there and its bytes are not the pinned ones.
    """
    root = si_root()
    if root is None:
        return None
    path = root / case_dir.name / "local-fixtures" / relative
    if not path.is_file():
        return None
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    assert found == sha256, f"{path}: sha256 {found}, expected {sha256}"
    return path


def local_fixture_mark(case_dir: Path, relative: str, sha256: str) -> pytest.MarkDecorator:
    """A ``skipif`` mark for a test that needs one local fixture (absent means skipped)."""
    root = si_root()
    absent = root is None or not (root / case_dir.name / "local-fixtures" / relative).is_file()
    reason = (
        f"{case_dir.name}: local fixture {relative} not supplied (set {SI_ENV}; see SOURCES.md)"
    )
    return pytest.mark.skipif(absent, reason=reason)


__all__ = [
    "CASES",
    "CPA_CASE",
    "IR_CASE",
    "NHC_CASE",
    "case_param",
    "local_fixture",
    "local_fixture_mark",
    "named",
    "requires_cpa",
    "requires_ir",
    "requires_nhc",
    "si_mark",
    "skip_reason",
]
