"""The generalized ``tests/e2e/derive_case_pm.py`` (v0.10.2 slice 01, R6), on synthetic records.

``data/pm_synthetic`` holds invented ``result.json`` / ``MANIFEST.json`` pairs and geometries: two
reactants (R1, R2) and two transition states (TA, TB). Offline, standard library script only.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parent / "data" / "pm_synthetic"

sys.path.insert(0, str(ROOT / "tests" / "e2e"))

import derive_case_pm  # noqa: E402

KCAL = derive_case_pm.HARTREE_KCAL_MOL
LABEL = "a standalone runner"
OPTIONS = [
    "--structures", "R1,R2,TA,TB",
    "--basis", "K1=TB:TA",
    "--basis", "K2=TA:R1,R2",
    "--gate", "K1=sign",
    "--projection", "d{X}_dagger=TA:R1,R2",
    "--projection", "dd{X}_b_vs_a=TB:TA",
    "--distances", "O0-H1,N2-H1",
    "--relaxation", "TA,TB",
    "--pm2-label", LABEL,
]  # fmt: skip


def results(root: Path) -> list[str]:
    """Every record under ``root``."""
    return [str(p) for p in sorted(root.glob("*/part1/result.json"))]


def derived(tmp_path: Path, root: Path = FIXTURES, options: list[str] = OPTIONS) -> dict[str, Any]:
    """The ``PM.json`` the script writes."""
    out = tmp_path / "PM.json"
    derive_case_pm.main(["synthetic", *results(root), "--out", str(out), *options])
    return json.loads(out.read_bytes())


def test_structures_and_basis_with_summed_sides(tmp_path: Path) -> None:
    """Each basis entry is [PM1, PM2] of the sum over ``to`` minus the sum over ``from``."""
    record = derived(tmp_path)
    assert record["values_kcal_mol"]["K1"] == pytest.approx([0.001 * KCAL, 0.01 * KCAL], abs=1e-3)
    assert record["values_kcal_mol"]["K2"] == pytest.approx(
        [(-2.76 + 2.8) * KCAL, (-2.78 + 2.803) * KCAL], abs=1e-3
    )
    projection = record["pm1_at_si_geometries"]["projection"]
    assert projection["ddE_b_vs_a_kcal_mol"] == pytest.approx(-0.001 * KCAL, abs=1e-3)
    assert projection["dG_dagger_qrrho_kcal_mol"] == record["values_kcal_mol"]["K2"][0]
    assert record["pm2_kcal_mol"]["K1"] == record["values_kcal_mol"]["K1"][1]
    assert record["pm2_label"] == LABEL
    assert "full_pipeline_kcal_mol" not in record
    assert record["relaxation_dE_kcal_mol"]["TA"] == pytest.approx(-0.02 * KCAL, abs=1e-3)


def test_only_a_window_gate_gets_a_window(tmp_path: Path) -> None:
    """K1 is a sign gate: it has no window."""
    record = derived(tmp_path)
    assert list(record["windows_kcal_mol"]) == ["K2"]
    assert record["windows_kcal_mol"]["K2"] == derive_case_pm.window(
        record["values_kcal_mol"]["K2"]
    )


def test_distances_come_from_the_geometry_files(tmp_path: Path) -> None:
    """SI 0-based, from the inputs (PM1) and ``*.final.xyz`` (PM2); small structures are left out.

    The records' own distance maps hold error strings and are not read.
    """
    record = derived(tmp_path)
    measured = record["distances_si0_angstrom"]
    assert measured["at_si_geometries"] == {
        "TA": {"O0-H1": 1.0, "N2-H1": 1.5},
        "TB": {"O0-H1": 2.0, "N2-H1": 1.0},
    }
    assert measured["at_pm2_final"]["TA"] == {"O0-H1": 1.5, "N2-H1": 1.0}
    digests = {entry["sha256"] for entry in record["geometry_sources"]}
    final = FIXTURES / "syn-uma-pm2-TA" / "part1" / "TA.final.xyz"
    assert hashlib.sha256(final.read_bytes()).hexdigest() in digests


def test_a_non_numeric_distance_in_a_record_is_an_error(tmp_path: Path) -> None:
    """Without ``--distances`` the records' maps are read, and a string there is refused."""
    options = [
        o for i, o in enumerate(OPTIONS) if "--distances" not in OPTIONS[max(i - 1, 0) : i + 1]
    ]
    assert "--distances" not in options
    with pytest.raises(ValueError, match="non-numeric distance"):
        derived(tmp_path, options=options)
    record = derived(tmp_path, options=[*options, "--drop-non-numeric-distances"])
    (part,) = record["pm2_and_pm2b"]["syn-uma-pm2-TA"]
    assert "distances_si0_final" not in part


def test_a_label_whose_element_is_not_the_atoms_is_refused(tmp_path: Path) -> None:
    """A wrong pair label never measures some other pair."""
    options = list(OPTIONS)
    options[options.index("--distances") + 1] = "N0-H1"
    with pytest.raises(ValueError, match="atom 0 is O"):
        derived(tmp_path, options=options)


def test_a_changed_input_geometry_is_refused(tmp_path: Path) -> None:
    """PM1's geometry must be the one the manifest names by sha256."""
    root = tmp_path / "records"
    shutil.copytree(FIXTURES, root)
    path = root / "syn-uma-pm1-TA" / "TA.xyz"
    path.write_text(path.read_text(encoding="utf-8").replace("H 1 0 0", "H 1.1 0 0"), "utf-8")
    with pytest.raises(ValueError, match="not the one the job ran"):
        derived(tmp_path, root)


@pytest.mark.parametrize(
    ("options", "message"),
    [
        (["--basis", "K1=TB"], "NAME=TO:FROM"),
        (["--gate", "K1=maybe"], "unknown gate kind"),
        (["--gate", "K9=sign"], "names no basis entry"),
    ],
)
def test_a_malformed_option_is_refused(tmp_path: Path, options: list[str], message: str) -> None:
    """Closed options."""
    with pytest.raises(ValueError, match=message):
        derived(tmp_path, options=[*OPTIONS, *options])
