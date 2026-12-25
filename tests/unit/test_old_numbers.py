"""Tests for the numbers files and the synthetic old-format files (v0.10.7, slice 06).

* ``old_numbers.strip`` replaces a coordinate array and an XYZ text by a marker, and keeps numbers;
* every ``<name>.numbers.json`` under ``tests/fixtures`` holds no geometry and names the sha256 of
  the file it was made from (a kept original must still match it);
* ``make_synthetic.py`` writes the committed synthetic files again, byte for byte.
"""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

TESTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TESTS / "e2e"))
import old_numbers  # noqa: E402
import removed_originals  # noqa: E402

FIXTURES = TESTS / "fixtures"
SYNTHETIC = TESTS / "data" / "old_format"
NUMBERS = sorted(FIXTURES.rglob("*.numbers.json"))


def _synthetic() -> ModuleType:
    spec = importlib.util.spec_from_file_location("make_synthetic", SYNTHETIC / "make_synthetic.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_strip_replaces_a_coordinate_array_and_keeps_the_numbers() -> None:
    """Three rows of three floats become a marker; a scalar and a short list stay."""
    removed: dict[str, int] = {}
    doc = {
        "xyz": [[0.0, 0.1, 0.2], [1.0, 1.1, 1.2], [2.0, 2.1, 2.2]],
        "g": -1.5,
        "pair": [1.0, 2.0],
    }
    out = old_numbers.strip(doc, "", removed)
    assert out["xyz"] == old_numbers.MARKER.format(rows=3)
    assert out["g"] == -1.5 and out["pair"] == [1.0, 2.0]
    assert removed == {"/xyz": 1}
    assert not old_numbers.holds_geometry(out)


def test_strip_replaces_an_xyz_text() -> None:
    """Three atom rows of text become a marker."""
    text = "3\nc\nC 0.00 0.10 0.20\nH 1.00 1.10 1.20\nH 2.00 2.10 2.20\n"
    out = old_numbers.strip({"xyz": text}, "", {})
    assert not old_numbers.holds_geometry(out)
    assert old_numbers.holds_geometry({"xyz": text})


def test_the_frequency_lists_drop_only_on_request() -> None:
    """With the switch, the two lists go and a note says why; the scalars stay."""
    doc = {"frequencies_cm1": [-420.1, 55.2], "lowest_frequency_cm1": -420.1, "n_imaginary": 1}
    kept = old_numbers.strip(dict(doc), "", {})
    assert kept["frequencies_cm1"] == [-420.1, 55.2]
    dropped = old_numbers.strip(dict(doc), "", {}, drop_lists=True)
    assert "frequencies_cm1" not in dropped
    assert dropped["frequencies_cm1_dropped"] == old_numbers.DROPPED_NOTE
    assert dropped["lowest_frequency_cm1"] == -420.1 and dropped["n_imaginary"] == 1


def test_there_are_numbers_files() -> None:
    """The glob is not empty (a blind test would pass on nothing)."""
    assert len(NUMBERS) >= 96


@pytest.mark.parametrize("path", NUMBERS, ids=lambda p: str(p.relative_to(FIXTURES)))
def test_a_numbers_file_holds_no_geometry_and_names_its_original(path: Path) -> None:
    """No coordinate, a 64-hex sha256, and a kept original still has that sha256."""
    document = json.loads(path.read_text(encoding="utf-8"))
    assert not old_numbers.holds_geometry(document)
    info = document["numbers_of"]
    assert len(info["original_sha256"]) == 64 and int(info["original_sha256"], 16) >= 0
    original = path.with_name(info["original"])
    assert original.name != path.name
    if original.exists():
        assert hashlib.sha256(original.read_bytes()).hexdigest() == info["original_sha256"]


def test_the_97_removed_originals_are_gone_and_their_numbers_name_their_sha256() -> None:
    """Each removed original is absent; its numbers file records the sha256 listed for it.

    94 left in slice 06; slice 07 removed the kept v0.7.0 run record, which makes 95; slice 08
    removed the two kept ``m1_relaxed`` files, which makes 97 (R30).
    """
    assert sum(len(names) for names in removed_originals.REMOVED.values()) == 97
    assert removed_originals.returned(FIXTURES) == []
    for release, names in removed_originals.REMOVED.items():
        for name, sha in names.items():
            assert not (FIXTURES / release / name).exists(), f"{release}/{name} is back"
            if not name.endswith(".json"):
                continue  # the one XYZ left with no numbers file
            numbers = old_numbers.numbers_name(FIXTURES / release / name)
            info = json.loads(numbers.read_text(encoding="utf-8"))["numbers_of"]
            assert info["original"] == Path(name).name and info["original_sha256"] == sha


def test_a_removed_original_with_its_own_bytes_is_found_and_other_bytes_are_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``returned`` and ``refuse_returned`` go by the recorded sha256, not by the name alone."""
    release, name = "v0.5.0", "t3_ts3a.uma.json"
    (tmp_path / release).mkdir()
    (tmp_path / release / name).write_bytes(b"other bytes")
    assert removed_originals.returned(tmp_path) == []
    removed_originals.refuse_returned(tmp_path / release, release)  # not the file: no refusal
    monkeypatch.setitem(
        removed_originals.REMOVED[release], name, hashlib.sha256(b"other bytes").hexdigest()
    )
    assert removed_originals.returned(tmp_path) == [f"{release}/{name}"]
    with pytest.raises(ValueError, match="withdrawn original is back"):
        removed_originals.refuse_returned(tmp_path / release, release)


def test_the_synthetic_files_regenerate_byte_for_byte(tmp_path: Path) -> None:
    """Running the script again writes the committed files."""
    module = _synthetic()
    assert module.main([str(tmp_path)]) == 0
    written = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*.json"))
    assert written == sorted(p.relative_to(SYNTHETIC) for p in SYNTHETIC.rglob("*.json"))
    assert written
    for rel in written:
        assert (tmp_path / rel).read_bytes() == (SYNTHETIC / rel).read_bytes()


def test_the_synthetic_files_are_named_and_labelled_as_invented() -> None:
    """Each file is named ``synthetic_`` and says ``invented`` in its content."""
    for path in SYNTHETIC.rglob("*.json"):
        assert path.name.startswith("synthetic_")
        assert "invented" in path.read_text(encoding="utf-8")
