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
