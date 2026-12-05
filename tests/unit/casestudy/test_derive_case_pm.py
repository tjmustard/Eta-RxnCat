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


# --- v0.10.3 slice 03: a PM1-only sign basis, --basis-e and --alias ----------------------------


def unconverged(tmp_path: Path, name: str) -> Path:
    """A copy of the records in which the PM2 search of ``name`` ran out of steps."""
    root = tmp_path / "unconverged"
    shutil.copytree(FIXTURES, root)
    path = root / f"syn-uma-pm2-{name}" / "part1" / "result.json"
    record = json.loads(path.read_bytes())
    record["structures"][name]["outcome"] = "ts_search_failed:max_steps"
    path.write_text(json.dumps(record), encoding="utf-8")
    return root


def no_relaxation() -> list[str]:
    """``OPTIONS`` without ``--relaxation``, which needs every named PM2 converged."""
    at = OPTIONS.index("--relaxation")
    return [*OPTIONS[:at], *OPTIONS[at + 2 :]]


def test_a_sign_basis_may_rest_on_pm1_alone(tmp_path: Path) -> None:
    """No converged PM2 for TB: K1 is [PM1], its optimised value null with the reason."""
    record = derived(tmp_path, unconverged(tmp_path, "TB"), no_relaxation())
    assert record["values_kcal_mol"]["K1"] == pytest.approx([0.001 * KCAL], abs=1e-3)
    assert record["pm2_kcal_mol"]["K1"] is None
    assert record["pm2_missing"] == {"K1": {"TB": "ts_search_failed:max_steps"}}
    assert list(record["windows_kcal_mol"]) == ["K2"]
    assert len(record["values_kcal_mol"]["K2"]) == 2


def test_a_window_basis_still_needs_pm2(tmp_path: Path) -> None:
    """K2 (window) reads TA, whose PM2 did not converge."""
    with pytest.raises(ValueError, match="exactly one converged UMA optimisation of TA"):
        derived(tmp_path, unconverged(tmp_path, "TA"), no_relaxation())


def test_a_complete_record_names_none_of_the_new_keys(tmp_path: Path) -> None:
    """Default off: without the options and with every PM2 converged, no new key appears."""
    record = derived(tmp_path)
    assert not {"pm2_missing", "electronic_energy_basis", "structure_aliases"} & set(record)


def test_an_electronic_energy_basis_is_pm1_alone_and_has_no_window(tmp_path: Path) -> None:
    """``--basis-e``: PM1's electronic energies, listed as such."""
    record = derived(tmp_path, options=[*OPTIONS, "--basis-e", "K5=TB:TA"])
    assert record["values_kcal_mol"]["K5"] == [
        record["pm1_at_si_geometries"]["projection"]["ddE_b_vs_a_kcal_mol"]
    ]
    assert record["values_kcal_mol"]["K5"] != record["values_kcal_mol"]["K1"][:1]
    assert record["electronic_energy_basis"] == ["K5"]
    assert "K5" not in record["windows_kcal_mol"]
    assert "K5" not in record["pm2_kcal_mol"]


@pytest.mark.parametrize(
    ("options", "message"),
    [
        (["--basis-e", "K1=TB:TA"], "share an id"),
        (["--basis-e", "K5=TB:TA", "--gate", "K5=sign"], "names no basis entry"),
    ],
)
def test_an_electronic_energy_basis_is_closed(
    tmp_path: Path, options: list[str], message: str
) -> None:
    """One id, one basis; ``--gate`` does not name an electronic entry."""
    with pytest.raises(ValueError, match=message):
        derived(tmp_path, options=[*OPTIONS, *options])


def renamed(text: str) -> str:
    """The case's name of the synthetic structure ``TA``."""
    return text.replace("TA", "caseTA")


def test_an_alias_renames_the_record_structure_everywhere(tmp_path: Path) -> None:
    """Every number is the unaliased run's, under the case id; the map is recorded."""
    plain = derived(tmp_path)
    options = [renamed(option) for option in OPTIONS]
    record = derived(tmp_path, options=[*options, "--alias", "TA=caseTA"])
    assert record.pop("structure_aliases") == {"TA": "caseTA"}
    for key in (
        "pm1_at_si_geometries",
        "distances_si0_angstrom",
        "relaxation_dE_kcal_mol",
        "values_kcal_mol",
        "windows_kcal_mol",
        "pm2_kcal_mol",
    ):
        expected = json.dumps(plain[key], sort_keys=True).replace('"TA"', '"caseTA"')
        assert json.loads(expected) == record[key], key
    # the same files, under the record's own names; listed in the order of the case ids

    def by_path(entry: dict[str, str]) -> str:
        return entry["path"]

    assert sorted(record["geometry_sources"], key=by_path) == sorted(
        plain["geometry_sources"], key=by_path
    )
    assert "caseTA" in record["distances_si0_angstrom"]["at_pm2_final"]
    (part,) = record["pm2_and_pm2b"]["syn-uma-pm2-TA"]
    assert part["structure"] == "caseTA"
    # only a source the alias touched says what the record itself calls the structure
    names = [source.pop("record_names", None) for source in record["sources"]]
    assert record["sources"] == plain["sources"]
    assert [n for n in names if n] == [{"caseTA": "TA"}] * len([n for n in names if n])
    assert 0 < len([n for n in names if n]) < len(names)


@pytest.mark.parametrize(
    ("aliases", "message"),
    [
        (["XX=caseXX"], "names no record structure"),
        (["TA=TB"], "colliding alias"),
        (["TA=same", "TB=same"], "colliding alias"),
        (["TA=one", "TA=two"], "colliding alias"),
        (["TA"], "NAME=VALUE"),
    ],
)
def test_a_wrong_alias_is_refused(tmp_path: Path, aliases: list[str], message: str) -> None:
    """An unknown record id or a collision is never ignored."""
    options = [*OPTIONS, *(item for alias in aliases for item in ("--alias", alias))]
    with pytest.raises(ValueError, match=message):
        derived(tmp_path, options=options)
