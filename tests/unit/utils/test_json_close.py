"""The JSON-tree comparison behind the fork-proof pins (v0.9.0 slice 11, requirement 1)."""

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from json_close import (
    assert_json_close,
    assert_json_close_coords,
    assert_plan_text_close,
    snapshot_bytes,
)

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


# --- The coordinate-only tolerance (v0.10.4 slice 16) --------------------------------------------

X = 1.3681904430750516
PLAN: dict[str, Any] = {
    "name": "p",
    "n": 2,
    "conv_tol": 1e-10,
    "state": {"symbols": ["C", "H"], "coordinates": [[X, -0.5, 0.25], [0.0, 1.0, 2.0]]},
}


def plan_copy() -> dict[str, Any]:
    """A deep copy of ``PLAN`` that a test may change."""
    return {
        **PLAN,
        "state": {**PLAN["state"], "coordinates": [list(r) for r in PLAN["state"]["coordinates"]]},
    }


def ulps(value: float, count: int) -> float:
    """``value`` moved ``count`` ULP up."""
    for _ in range(count):
        value = float(np.nextafter(value, np.inf))
    return value


def test_coords_a_2_ulp_change_on_a_coordinate_passes() -> None:
    """The CI-class difference (2 ULP) on one coordinate is within 1e-9 Å."""
    moved = plan_copy()
    moved["state"]["coordinates"][0][0] = ulps(X, 2)
    assert moved["state"]["coordinates"][0][0] != X
    assert_json_close_coords(moved, PLAN)
    assert_json_close_coords(PLAN, moved)


def test_coords_a_2e9_change_on_a_coordinate_fails_and_names_the_path() -> None:
    """2e-9 Å is past the tolerance; the message names the JSON path."""
    moved = plan_copy()
    moved["state"]["coordinates"][1][2] += 2e-9
    with pytest.raises(AssertionError, match=r"\$\.state\.coordinates\[1\]\[2\]"):
        assert_json_close_coords(moved, PLAN)


def test_coords_a_non_coordinate_float_stays_exact() -> None:
    """``conv_tol`` 1e-10 against 0.0 fails, and so does a 1-ULP change of a non-coordinate."""
    zero = plan_copy()
    zero["conv_tol"] = 0.0
    with pytest.raises(AssertionError, match=r"\$\.conv_tol"):
        assert_json_close_coords(zero, PLAN)
    ulp = plan_copy()
    ulp["conv_tol"] = ulps(1e-10, 1)
    with pytest.raises(AssertionError, match=r"\$\.conv_tol"):
        assert_json_close_coords(ulp, PLAN)


@pytest.mark.parametrize("key,value", [("name", "q"), ("n", 3)])
def test_coords_a_changed_string_or_int_fails(key: str, value: Any) -> None:
    """Strings and ints are exact."""
    moved = plan_copy()
    moved[key] = value
    with pytest.raises(AssertionError, match=key):
        assert_json_close_coords(moved, PLAN)


def test_coords_a_changed_key_or_length_fails() -> None:
    """A missing key, an extra key, a shorter row list and a shorter row all fail."""
    missing = plan_copy()
    del missing["n"]
    with pytest.raises(AssertionError, match="missing"):
        assert_json_close_coords(missing, PLAN)
    extra = plan_copy()
    extra["more"] = 1
    with pytest.raises(AssertionError, match="extra"):
        assert_json_close_coords(extra, PLAN)
    fewer = plan_copy()
    fewer["state"]["coordinates"] = fewer["state"]["coordinates"][:1]
    with pytest.raises(AssertionError, match="length"):
        assert_json_close_coords(fewer, PLAN)
    short = plan_copy()
    short["state"]["coordinates"][0] = short["state"]["coordinates"][0][:2]
    with pytest.raises(AssertionError, match="length"):
        assert_json_close_coords(short, PLAN)


def test_coords_a_float_outside_a_coordinates_array_is_not_loosened() -> None:
    """A 2-ULP change under any other key fails, even in a list of three numbers."""
    other = {"state": {"vector": [X, 0.0, 0.0]}}
    moved = {"state": {"vector": [ulps(X, 2), 0.0, 0.0]}}
    with pytest.raises(AssertionError, match=r"vector"):
        assert_json_close_coords(moved, other)


PLAN_TEXT = (
    "levels:\n"
    "  conv_tol: 1.0e-10\n"
    "      - state:\n"
    "          coordinates:\n"
    f"          - [{X!r}, -0.5, 0.25]\n"
    "          - [0.0, 1.0, 2.0]\n"
    "          symbols: [C, H]\n"
)


def test_text_a_2_ulp_change_in_a_coordinate_row_passes() -> None:
    """The same CI-class difference, in the regenerated text."""
    moved = PLAN_TEXT.replace(repr(X), repr(ulps(X, 2)))
    assert moved != PLAN_TEXT
    assert_plan_text_close(moved, PLAN_TEXT)


def test_text_a_2e9_change_fails_and_names_the_line() -> None:
    """2e-9 Å in a coordinate row fails, naming line 5."""
    moved = PLAN_TEXT.replace(repr(X), repr(X + 2e-9))
    with pytest.raises(AssertionError, match="line 5"):
        assert_plan_text_close(moved, PLAN_TEXT)


def test_text_a_non_coordinate_line_is_byte_exact() -> None:
    """A changed ``conv_tol`` line fails, naming line 2; so does a changed symbol line."""
    with pytest.raises(AssertionError, match="line 2"):
        assert_plan_text_close(PLAN_TEXT.replace("1.0e-10", "1.0e-11"), PLAN_TEXT)
    with pytest.raises(AssertionError, match="line 7"):
        assert_plan_text_close(PLAN_TEXT.replace("[C, H]", "[C, N]"), PLAN_TEXT)


def test_text_a_row_outside_a_coordinates_block_is_byte_exact() -> None:
    """A three-number row that is not under ``coordinates:`` gets no tolerance."""
    text = "vector:\n- [1.0, 2.0, 3.0]\n"
    with pytest.raises(AssertionError, match="line 2"):
        assert_plan_text_close(text.replace("1.0,", repr(ulps(1.0, 2)) + ","), text)


def test_text_a_different_indent_row_count_or_line_count_fails() -> None:
    """A coordinate row with another indent or another number count fails; so does a line count."""
    with pytest.raises(AssertionError, match="line 5"):
        assert_plan_text_close(
            PLAN_TEXT.replace("          - [1.36", "            - [1.36"), PLAN_TEXT
        )
    with pytest.raises(AssertionError, match="line 5"):
        assert_plan_text_close(PLAN_TEXT.replace(", 0.25]", "]"), PLAN_TEXT)
    with pytest.raises(AssertionError, match="line count"):
        assert_plan_text_close(PLAN_TEXT + "x: 1\n", PLAN_TEXT)


# --- The RMSD tolerance (v0.10.6 slice 09) -------------------------------------------------------

RMSD = 0.08982400052411212
RMSD_KEY = "alignment_rmsd_angstrom"


def ulps_down(value: float, count: int) -> float:
    """``value`` moved ``count`` ULP down."""
    for _ in range(count):
        value = float(np.nextafter(value, -np.inf))
    return value


def rmsd_plan() -> dict[str, Any]:
    """A plan dump with the graft's RMSD under ``state.metadata``, as the committed plans do."""
    return {
        "name": "p",
        "conv_tol": 1e-10,
        "state": {
            "symbols": ["C", "H"],
            "coordinates": [[X, -0.5, 0.25], [0.0, 1.0, 2.0]],
            "metadata": {RMSD_KEY: RMSD, "other": 0.5},
        },
    }


@pytest.mark.parametrize("count", [1, 2, 3])
@pytest.mark.parametrize("move", [ulps, ulps_down])
def test_rmsd_a_few_ulp_change_passes_in_a_plan_and_a_bare_state(move: Any, count: int) -> None:
    """1 to 3 ULP up or down on the RMSD passes under ``state.metadata`` and under ``metadata``."""
    moved_value = move(RMSD, count)
    assert moved_value != RMSD
    moved = rmsd_plan()
    moved["state"]["metadata"][RMSD_KEY] = moved_value
    assert_json_close_coords(moved, rmsd_plan())
    assert_json_close_coords(rmsd_plan(), moved)
    bare = {"metadata": {RMSD_KEY: moved_value}}
    assert_json_close_coords(bare, {"metadata": {RMSD_KEY: RMSD}})


@pytest.mark.parametrize("delta", [2e-9, -2e-9])
def test_rmsd_a_2e9_change_fails_and_names_the_path(delta: float) -> None:
    """2e-9 Å on the RMSD, up or down, is past the tolerance; the message names the path."""
    moved = rmsd_plan()
    moved["state"]["metadata"][RMSD_KEY] = RMSD + delta
    with pytest.raises(AssertionError, match=r"\$\.state\.metadata\.alignment_rmsd_angstrom"):
        assert_json_close_coords(moved, rmsd_plan())


def test_rmsd_nan_fails() -> None:
    """A NaN RMSD never matches, against a number or against NaN."""
    moved = rmsd_plan()
    moved["state"]["metadata"][RMSD_KEY] = float("nan")
    with pytest.raises(AssertionError, match=RMSD_KEY):
        assert_json_close_coords(moved, rmsd_plan())
    with pytest.raises(AssertionError, match=RMSD_KEY):
        assert_json_close_coords(rmsd_plan(), moved)
    with pytest.raises(AssertionError, match=RMSD_KEY):
        assert_json_close_coords(moved, moved)


def test_rmsd_another_metadata_float_and_conv_tol_stay_exact() -> None:
    """1 ULP on another float in ``metadata`` fails, and so does 1 ULP on ``conv_tol``."""
    other = rmsd_plan()
    other["state"]["metadata"]["other"] = ulps(0.5, 1)
    with pytest.raises(AssertionError, match=r"\$\.state\.metadata\.other"):
        assert_json_close_coords(other, rmsd_plan())
    tol = rmsd_plan()
    tol["conv_tol"] = ulps(1e-10, 1)
    with pytest.raises(AssertionError, match=r"\$\.conv_tol"):
        assert_json_close_coords(tol, rmsd_plan())


def test_rmsd_the_key_outside_metadata_stays_exact() -> None:
    """1 ULP on ``alignment_rmsd_angstrom`` at the top level, or under ``metadata.x``, fails."""
    top = {RMSD_KEY: RMSD}
    with pytest.raises(AssertionError, match=RMSD_KEY):
        assert_json_close_coords({RMSD_KEY: ulps(RMSD, 1)}, top)
    deeper = {"metadata": {"x": {RMSD_KEY: RMSD}}}
    moved = {"metadata": {"x": {RMSD_KEY: ulps(RMSD, 1)}}}
    with pytest.raises(AssertionError, match=r"\$\.metadata\.x\.alignment_rmsd_angstrom"):
        assert_json_close_coords(moved, deeper)
    listed = {"metadata": [{RMSD_KEY: RMSD}]}
    with pytest.raises(AssertionError, match=RMSD_KEY):
        assert_json_close_coords({"metadata": [{RMSD_KEY: ulps(RMSD, 1)}]}, listed)


RMSD_LINE = f"          metadata: {{{RMSD_KEY}: {RMSD!r}}}\n"
RMSD_TEXT = (
    "levels:\n"
    "  conv_tol: 1.0e-10\n"
    "      - state:\n"
    "          coordinates:\n"
    f"          - [{X!r}, -0.5, 0.25]\n"
    f"{RMSD_LINE}"
    "          symbols: [C, H]\n"
)


@pytest.mark.parametrize("count", [1, 2, 3])
@pytest.mark.parametrize("move", [ulps, ulps_down])
def test_text_rmsd_a_few_ulp_change_passes(move: Any, count: int) -> None:
    """1 to 3 ULP up or down on the RMSD line passes, both ways round."""
    moved = RMSD_TEXT.replace(repr(RMSD), repr(move(RMSD, count)))
    assert moved != RMSD_TEXT
    assert_plan_text_close(moved, RMSD_TEXT)
    assert_plan_text_close(RMSD_TEXT, moved)


@pytest.mark.parametrize("delta", [2e-9, -2e-9])
def test_text_rmsd_a_2e9_change_fails_and_names_the_line(delta: float) -> None:
    """2e-9 Å on the RMSD line, up or down, fails, naming line 6."""
    moved = RMSD_TEXT.replace(repr(RMSD), repr(RMSD + delta))
    with pytest.raises(AssertionError, match="line 6"):
        assert_plan_text_close(moved, RMSD_TEXT)


def test_text_rmsd_with_a_second_key_or_another_indent_stays_exact() -> None:
    """1 ULP in a ``metadata`` line with a second key fails; so does the RMSD line, re-indented."""
    two = RMSD_TEXT.replace("}\n", ", other: 0.5}\n")
    with pytest.raises(AssertionError, match="line 6"):
        assert_plan_text_close(two.replace(repr(RMSD), repr(ulps(RMSD, 1))), two)
    moved = RMSD_TEXT.replace(repr(RMSD), repr(ulps(RMSD, 1)))
    with pytest.raises(AssertionError, match="line 6"):
        assert_plan_text_close(
            moved.replace("          metadata", "            metadata"), RMSD_TEXT
        )


def test_text_rmsd_nan_and_other_lines_stay_exact() -> None:
    """A NaN RMSD line fails, and so does 1 ULP on another float line."""
    with pytest.raises(AssertionError, match="line 6"):
        assert_plan_text_close(RMSD_TEXT.replace(repr(RMSD), "nan"), RMSD_TEXT)
    other = "  tol: 0.5\n"
    with pytest.raises(AssertionError, match="line 1"):
        assert_plan_text_close(other.replace("0.5", repr(ulps(0.5, 1))), other)
