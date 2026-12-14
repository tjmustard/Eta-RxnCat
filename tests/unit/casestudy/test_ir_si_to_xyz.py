"""The Ir SI converter on a made-up file of a few atoms (v0.10.6 slice 07).

No paper data is used. The real file is converted by the user (``SOURCES.md`` of the case).
"""

import hashlib
import sys
import zipfile
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESTS / "e2e"))

import ir_si_to_xyz  # noqa: E402

RECORDS = {"A": "TSX/re+", "B": "TSX/si-"}
TEXT = (
    "made-up file\r\n\r\n"
    "2\r\n TSX/re+  E= -1.25000000 \r\nH 0.0 0.0 0.0\r\nH 0.0 0.0 0.75\r\n"
    "\r\n2\r\nTSX/si- E=-2.5\r\nCl 1 2 3\r\nH -1.5 0 0\r\n"
)
DATA = TEXT.encode()
MD5 = hashlib.md5(DATA).hexdigest()  # noqa: S324
EXPECTED = {
    "A": "2\nA | TSX/re+, E= -1.25000000 hartree\n"
    "H       0.00000000      0.00000000      0.00000000\n"
    "H       0.00000000      0.00000000      0.75000000\n",
    "B": "2\nB | TSX/si-, E= -2.5 hartree\n"
    "Cl      1.00000000      2.00000000      3.00000000\n"
    "H      -1.50000000      0.00000000      0.00000000\n",
}
PINS = {name: hashlib.sha256(text.encode()).hexdigest() for name, text in EXPECTED.items()}


def convert(source: Path, out: Path, pins: dict[str, str] = PINS) -> list[Path]:
    """Convert the made-up file with its own md5 and record names."""
    return ir_si_to_xyz.convert(source, out, md5=MD5, pins=pins, records=RECORDS)


@pytest.fixture
def source(tmp_path: Path) -> Path:
    """The made-up file on disk."""
    path = tmp_path / "geometries.txt"
    path.write_bytes(DATA)
    return path


def test_the_records_are_written_as_the_case_holds_them(source: Path, tmp_path: Path) -> None:
    """LF line ends, the header line of the case, symbol padded to 2 and 16.8f numbers."""
    paths = convert(source, tmp_path / "out")
    assert [p.name for p in paths] == ["A.xyz", "B.xyz"]
    assert {p.stem: p.read_bytes().decode() for p in paths} == EXPECTED


def test_the_file_is_found_inside_a_zip_by_its_md5(tmp_path: Path) -> None:
    """The member's name does not matter."""
    archive = tmp_path / "si.zip"
    with zipfile.ZipFile(archive, "w") as handle:
        handle.writestr("folder/", b"")
        handle.writestr("folder/other.txt", b"something else")
        handle.writestr("folder/whatever", DATA)
    paths = convert(archive, tmp_path / "out")
    assert {p.stem: p.read_bytes().decode() for p in paths} == EXPECTED


@pytest.mark.parametrize("zipped", [False, True], ids=["file", "zip"])
def test_another_file_is_refused_and_nothing_is_written(tmp_path: Path, zipped: bool) -> None:
    """A wrong md5, bare or zipped."""
    path = tmp_path / ("wrong.zip" if zipped else "wrong.txt")
    if zipped:
        with zipfile.ZipFile(path, "w") as handle:
            handle.writestr("member", DATA + b"x")
    else:
        path.write_bytes(DATA + b"x")
    with pytest.raises(ir_si_to_xyz.Refused, match="md5"):
        convert(path, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_one_wrong_structure_writes_nothing(source: Path, tmp_path: Path) -> None:
    """The first matches its pin, the second does not: not even the first is written."""
    with pytest.raises(ir_si_to_xyz.Refused, match="B: .*sha256"):
        convert(source, tmp_path / "out", {**PINS, "B": "0" * 64})
    assert not (tmp_path / "out").exists()


def test_a_missing_or_repeated_record_is_refused(source: Path, tmp_path: Path) -> None:
    """Exactly one record per name."""
    for records in ({"A": "TSY"}, {"A": "TSX"}):
        with pytest.raises(ir_si_to_xyz.Refused, match="expected 1"):
            ir_si_to_xyz.convert(source, tmp_path / "out", md5=MD5, pins=PINS, records=records)
    assert not (tmp_path / "out").exists()


def test_the_command_exits_2_and_names_the_doi(
    source: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The real md5 does not match a made-up file; nothing of it is printed."""
    assert ir_si_to_xyz.main([str(source), str(tmp_path / "out")]) == 2
    out = capsys.readouterr()
    assert "10.1021/acs.organomet.1c00450" in out.err
    assert "0.75" not in out.err + out.out and "TSX" not in out.err + out.out
    assert not (tmp_path / "out").exists()


def test_the_pins_are_the_cases_four_xyz_lines() -> None:
    """The command reads them from ``si.sha256``, never from the SI."""
    assert sorted(ir_si_to_xyz.pinned()) == sorted(ir_si_to_xyz.RECORDS)
