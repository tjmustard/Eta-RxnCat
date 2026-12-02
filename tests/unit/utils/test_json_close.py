"""The JSON-tree comparison behind the fork-proof pins (v0.9.0 slice 11, requirement 1)."""

import hashlib
from pathlib import Path
from typing import Any

import pytest
from json_close import assert_json_close, snapshot_bytes

TREE: dict[str, Any] = {
    "name": "x",
    "n": 3,
    "ok": True,
    "none": None,
    "g": 1.5,
    "rows": [{"v": 0.25}, {"v": -2.0e-3}],
}


def copy_tree() -> dict[str, Any]:
    """A deep copy of ``TREE`` that a test may change."""
    return {**TREE, "rows": [dict(r) for r in TREE["rows"]]}


def test_equal_trees_pass() -> None:
    """Identical trees, and floats differing by 1e-14 relative, pass."""
    assert_json_close(copy_tree(), TREE)
    moved = copy_tree()
    moved["g"] = 1.5 * (1 + 1e-14)
    assert_json_close(moved, TREE)


def test_a_float_off_by_1e9_relative_fails_and_names_the_path() -> None:
    """A float 1e-9 relative off fails; the message names the JSON path."""
    moved = copy_tree()
    moved["rows"][1]["v"] = -2.0e-3 * (1 + 1e-9)
    with pytest.raises(AssertionError, match=r"\$\.rows\[1\]\.v"):
        assert_json_close(moved, TREE)


@pytest.mark.parametrize(
    ("key", "value"), [("name", "y"), ("n", 4), ("ok", False), ("none", 0), ("n", True)]
)
def test_a_changed_string_int_bool_or_null_fails(key: str, value: Any) -> None:
    """Non-float values compare exactly (and a bool is not an int)."""
    changed = copy_tree()
    changed[key] = value
    with pytest.raises(AssertionError, match=rf"\$\.{key}"):
        assert_json_close(changed, TREE)


def test_a_missing_key_an_extra_key_or_a_different_length_fails() -> None:
    """Structure must match: keys both ways and list lengths."""
    missing = copy_tree()
    del missing["n"]
    with pytest.raises(AssertionError, match="missing"):
        assert_json_close(missing, TREE)
    extra = copy_tree()
    extra["more"] = 1
    with pytest.raises(AssertionError, match="extra"):
        assert_json_close(extra, TREE)
    shorter = copy_tree()
    shorter["rows"] = shorter["rows"][:1]
    with pytest.raises(AssertionError, match="length"):
        assert_json_close(shorter, TREE)


def test_an_int_never_equals_a_float() -> None:
    """``1`` against ``1.0`` fails, in either direction."""
    with pytest.raises(AssertionError, match="kind"):
        assert_json_close({"a": 1}, {"a": 1.0})
    with pytest.raises(AssertionError, match="kind"):
        assert_json_close({"a": 1.0}, {"a": 1})


def test_a_snapshot_must_equal_its_pin(tmp_path: Path) -> None:
    """``snapshot_bytes`` returns the bytes when their sha256 is the pin and refuses otherwise."""
    path = tmp_path / "s.json"
    path.write_bytes(b'{"a":1}')
    pin = hashlib.sha256(b'{"a":1}').hexdigest()
    assert snapshot_bytes(path, pin) == b'{"a":1}'
    with pytest.raises(AssertionError, match="is not the pin"):
        snapshot_bytes(path, "0" * 64)
