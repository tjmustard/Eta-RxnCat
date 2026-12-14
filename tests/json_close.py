"""A JSON-tree comparison for output pins that must hold across numpy forks (v0.9.0 slice 11).

``uv.lock`` resolves two numpy forks (extras 2.4.6; no extras 2.5.5). The two differ in the last
bits of LAPACK and ufunc results, so a float in a pinned output can move by about 1e-14 relative
while every key, status and decision stays equal. ``assert_json_close`` compares a live output
to a committed snapshot: structure and every non-float value exactly, floats at a tight tolerance.
Each snapshot is tied to its pin by ``snapshot_bytes``, so the snapshot provably is the pinned
output and a comparison never moves the baseline.
"""

import hashlib
import math
import re
from pathlib import Path
from typing import Any

REL_TOL = 1e-12
ABS_TOL = 1e-15


def snapshot_bytes(path: Path, pin_sha256: str) -> bytes:
    """Return the snapshot's bytes after checking their sha256 equals ``pin_sha256``.

    Raises:
        AssertionError: the snapshot is not the pinned output (it was taken in the wrong fork, or
            it was edited); the pin is never re-taken to match.
    """
    body = path.read_bytes()
    digest = hashlib.sha256(body).hexdigest()
    assert digest == pin_sha256, f"{path.name}: sha256 {digest} is not the pin {pin_sha256}"
    return body


def assert_json_close(
    actual: Any,
    expected: Any,
    *,
    rel_tol: float = REL_TOL,
    abs_tol: float = ABS_TOL,
) -> None:
    """Assert two JSON trees are equal, floats within a tolerance and everything else exactly.

    Keys, list lengths, strings, ints, bools and ``None`` must be equal. A float equals a float by
    ``math.isclose``; an int never equals a float (``1`` against ``1.0`` fails).

    Raises:
        AssertionError: the trees differ; the message names the first differing JSON path.
    """
    _compare(actual, expected, "$", rel_tol, abs_tol)


COORD_ABS_TOL = 1e-9
"""Å, absolute: the tolerance on a coordinate float (v0.10.4 slice 16, TJ option A, 12-09).

The TS1b_x pure-graft start places atoms 15 and 16 through ``np.linalg.eigh`` and matmuls, and the
last bit of the result depends on the CPU's vector width (CI differs from the dev host by 1-2 ULP).
No other float, and no relative slack, rides on this tolerance.
"""

RMSD_ABS_TOL = 1e-9
"""Å, absolute: the tolerance on the graft's alignment RMSD (v0.10.6 slice 09, TJ, 12-14).

It reaches one float: ``alignment_rmsd_angstrom`` directly under a ``metadata`` key (JSON), or the
whole line ``<indent>metadata: {alignment_rmsd_angstrom: <number>}`` (text). The same eigh and
matmul rounding moves it by 3 ULP between machines. Every other float stays exact, and no relative
slack rides on this tolerance. With ``COORD_ABS_TOL`` it is all the tolerance these helpers give.
"""

_RMSD_KEY = "alignment_rmsd_angstrom"

_NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
_COORD_ROW = re.compile(rf"^(\s*)- \[({_NUMBER}), ({_NUMBER}), ({_NUMBER})\]$")
_COORD_KEY = re.compile(r"^\s*coordinates:\s*$")
_RMSD_LINE = re.compile(rf"^(\s*)metadata: \{{{_RMSD_KEY}: ({_NUMBER})\}}$")


def assert_json_close_coords(actual: Any, expected: Any) -> None:
    """Assert two JSON trees are equal, except for two kinds of float.

    A coordinate float is a float inside an array under a key named ``coordinates``; it matches
    within ``COORD_ABS_TOL`` absolute (relative tolerance 0). The graft's alignment RMSD is a float
    whose key is ``alignment_rmsd_angstrom`` and whose direct parent key is ``metadata``; it matches
    within ``RMSD_ABS_TOL`` absolute, and a NaN never matches. Structure, keys, list lengths and
    every other value, floats included (``conv_tol: 1e-10`` never equals ``0.0``), are exact.

    Raises:
        AssertionError: the trees differ; the message names the first differing JSON path.
    """
    _compare_coords(actual, expected, "$", False, None, None)


def assert_plan_text_close(actual: str, expected: str) -> None:
    """Assert two regenerated plan texts are equal, except the numbers of two kinds of line.

    The line count is equal and each line is byte-equal, unless both lines are coordinate rows
    (a YAML flow row of exactly three numbers, ``<indent>- [x, y, z]``, in the block under a
    ``coordinates:`` key) or both are the RMSD line (exactly
    ``<indent>metadata: {alignment_rmsd_angstrom: <number>}``). Such lines need the same indent;
    the coordinate numbers match within ``COORD_ABS_TOL`` and the RMSD within ``RMSD_ABS_TOL``.

    Raises:
        AssertionError: the texts differ; the message names the first differing line number.
    """
    a_lines, e_lines = actual.splitlines(), expected.splitlines()
    if len(a_lines) != len(e_lines):
        raise AssertionError(f"line count {len(a_lines)} differs from {len(e_lines)}")
    a_in = e_in = False
    for number, (a, e) in enumerate(zip(a_lines, e_lines, strict=True), start=1):
        a_row, e_row = _COORD_ROW.match(a), _COORD_ROW.match(e)
        a_rmsd, e_rmsd = _RMSD_LINE.match(a), _RMSD_LINE.match(e)
        if a_rmsd and e_rmsd:
            if a_rmsd.group(1) != e_rmsd.group(1):
                raise AssertionError(f"line {number}: indent differs: {a!r} against {e!r}")
            if not abs(float(a_rmsd.group(2)) - float(e_rmsd.group(2))) <= RMSD_ABS_TOL:
                raise AssertionError(f"line {number}: {a!r} differs from {e!r} beyond 1e-9")
        elif a_in and e_in and a_row and e_row:
            if a_row.group(1) != e_row.group(1):
                raise AssertionError(f"line {number}: indent differs: {a!r} against {e!r}")
            for got, want in zip(a_row.groups()[1:], e_row.groups()[1:], strict=True):
                if abs(float(got) - float(want)) > COORD_ABS_TOL:
                    raise AssertionError(f"line {number}: {a!r} differs from {e!r} beyond 1e-9")
        elif a != e:
            raise AssertionError(f"line {number}: {a!r} differs from {e!r}")
        a_in = bool(_COORD_KEY.match(a)) or (a_in and a_row is not None)
        e_in = bool(_COORD_KEY.match(e)) or (e_in and e_row is not None)


def scale_first_float(tree: Any, factor: float) -> Any:
    """Return a copy of ``tree`` whose first non-zero float is multiplied by ``factor``.

    Used by the mutation tests: the pins must still catch a real change.

    Raises:
        AssertionError: the tree holds no non-zero float.
    """
    done = False

    def walk(value: Any) -> Any:
        nonlocal done
        if isinstance(value, dict):
            return {k: walk(v) for k, v in value.items()}
        if isinstance(value, list):
            return [walk(v) for v in value]
        if isinstance(value, float) and value != 0.0 and not done:
            done = True
            return value * factor
        return value

    out = walk(tree)
    assert done, "no non-zero float to scale"
    return out


def first_string_key(tree: Any) -> tuple[Any, str]:
    """Return a copy of ``tree`` whose first string value is changed, and its JSON path."""
    done = ""

    def walk(value: Any, path: str) -> Any:
        nonlocal done
        if isinstance(value, dict):
            return {k: walk(v, f"{path}.{k}") for k, v in value.items()}
        if isinstance(value, list):
            return [walk(v, f"{path}[{i}]") for i, v in enumerate(value)]
        if isinstance(value, str) and not done:
            done = path
            return value + "_changed"
        return value

    out = walk(tree, "$")
    assert done, "no string value to change"
    return out, done


def _compare_coords(
    actual: Any, expected: Any, path: str, in_coords: bool, name: str | None, parent: str | None
) -> None:
    # ``name`` is this value's own key, ``parent`` the key of the object that holds it
    kinds = (_kind(actual), _kind(expected))
    if kinds[0] != kinds[1]:
        raise AssertionError(
            f"{path}: kind {kinds[0]} ({actual!r}) differs from {kinds[1]} ({expected!r})"
        )
    if isinstance(actual, dict):
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        if missing or extra:
            raise AssertionError(f"{path}: keys differ (missing {missing}, extra {extra})")
        for key in expected:
            _compare_coords(
                actual[key], expected[key], f"{path}.{key}", key == "coordinates", key, name
            )
    elif isinstance(actual, list):
        if len(actual) != len(expected):
            raise AssertionError(f"{path}: length {len(actual)} differs from {len(expected)}")
        for index, (a, e) in enumerate(zip(actual, expected, strict=True)):
            _compare_coords(a, e, f"{path}[{index}]", in_coords, None, None)
    elif isinstance(actual, float) and in_coords:
        if abs(actual - expected) > COORD_ABS_TOL:
            raise AssertionError(f"{path}: {actual!r} differs from {expected!r} beyond 1e-9 Å")
    elif isinstance(actual, float) and name == _RMSD_KEY and parent == "metadata":
        if not abs(actual - expected) <= RMSD_ABS_TOL:
            raise AssertionError(f"{path}: {actual!r} differs from {expected!r} beyond 1e-9 Å")
    elif actual != expected:
        raise AssertionError(f"{path}: {actual!r} differs from {expected!r}")


def _kind(value: Any) -> str:
    # bool is checked before int: True is an int in Python but a different JSON kind
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    if isinstance(value, str):
        return "str"
    if value is None:
        return "null"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    return type(value).__name__


def _compare(actual: Any, expected: Any, path: str, rel_tol: float, abs_tol: float) -> None:
    kinds = (_kind(actual), _kind(expected))
    if kinds[0] != kinds[1]:
        raise AssertionError(
            f"{path}: kind {kinds[0]} ({actual!r}) differs from {kinds[1]} ({expected!r})"
        )
    if isinstance(actual, dict):
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        if missing or extra:
            raise AssertionError(f"{path}: keys differ (missing {missing}, extra {extra})")
        for key in expected:
            _compare(actual[key], expected[key], f"{path}.{key}", rel_tol, abs_tol)
    elif isinstance(actual, list):
        if len(actual) != len(expected):
            raise AssertionError(f"{path}: length {len(actual)} differs from {len(expected)}")
        for index, (a, e) in enumerate(zip(actual, expected, strict=True)):
            _compare(a, e, f"{path}[{index}]", rel_tol, abs_tol)
    elif isinstance(actual, float):
        if not math.isclose(actual, expected, rel_tol=rel_tol, abs_tol=abs_tol):
            raise AssertionError(f"{path}: {actual!r} differs from {expected!r} beyond tolerance")
    elif actual != expected:
        raise AssertionError(f"{path}: {actual!r} differs from {expected!r}")
