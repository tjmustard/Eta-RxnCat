"""Selectors and ``case compare`` on real-writer summaries (v0.10.1 slice 02, requirements 4, 5)."""

import csv
import hashlib
import json
from pathlib import Path

import pytest
from casestudy_helpers import (
    DATA,
    Manifest,
    comparison,
    copy_data,
    mutated,
    row,
    write_summaries,
)

from eta_rxncat.casestudy import CompareError, compare_case, write_comparison
from eta_rxncat.casestudy.compare import COMPARISON_COLUMNS

FORMULAS = DATA / "formulas" / "case.yaml"
HARTREE = 627.5094740631
GRIMME = "10.1002/chem.201200497"


def rows_of(case: Path, summaries: list[Path]) -> dict[str, dict[str, object]]:
    """The compared rows by id, under their contract names."""
    return {r.id: r.record() for r in compare_case(case, summaries).rows}


def digests(directory: Path) -> dict[str, str]:
    """The sha256 of every file in a directory."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}


@pytest.fixture
def summaries(tmp_path: Path) -> list[Path]:
    """The two fake-run summaries of the formulas case."""
    return write_summaries(tmp_path / "runs", DATA / "formulas")


def test_the_selectors_read_the_summary(summaries: list[Path]) -> None:
    """node_difference with lists, selectivity, cycle; a refinement level; kJ literature."""
    rows = rows_of(FORMULAS, summaries)
    assert rows["K1"]["eta_value_kcal_mol"] == pytest.approx(0.045 * HARTREE, abs=1e-8)
    assert rows["K1"]["delta_kcal_mol"] == pytest.approx(0.045 * HARTREE - 28.238, abs=1e-8)
    assert rows["K1"]["verdict"] == "pass" and rows["K1"]["window_kcal_mol"] == [25.0, 31.0]
    assert rows["K2"]["eta_value_kcal_mol"] == 1.1 and rows["K2"]["verdict"] == "pass"
    assert rows["K3"]["eta_value_kcal_mol"] == pytest.approx(0.002 * HARTREE, abs=1e-8)
    assert rows["K3"]["verdict"] == "reported" and rows["K3"]["code"] is None
    assert rows["K4"]["eta_value_kcal_mol"] == -9.5
    # 41.84 kJ/mol is 10 kcal/mol; the printed value and unit are kept
    assert rows["K5"]["engine_scope"] == "gfn2"
    assert rows["K5"]["literature_value"] == "41.84"
    assert rows["K5"]["literature_unit"] == "kj_mol"
    eta = rows["K5"]["eta_value_kcal_mol"]
    assert eta == pytest.approx((-13.60 - -11.50) * HARTREE, abs=1e-8)
    assert rows["K5"]["delta_kcal_mol"] == pytest.approx(eta - 10.0, abs=1e-8)
    assert rows["K1"]["class"] == "derived" and rows["K1"]["quantity"] == "dG_dagger"


def test_two_writes_and_both_argument_orders_are_byte_identical(
    tmp_path: Path, summaries: list[Path]
) -> None:
    """Requirement 5: same bytes whatever the order or the number of writes."""
    for name, order in (("a", summaries), ("b", summaries), ("c", summaries[::-1])):
        write_comparison(compare_case(FORMULAS, order), tmp_path / name)
    reference = digests(tmp_path / "a")
    assert sorted(reference) == ["case_comparison.json", "comparison.csv"]
    assert digests(tmp_path / "b") == reference and digests(tmp_path / "c") == reference
    body = json.loads((tmp_path / "a" / "case_comparison.json").read_text(encoding="utf-8"))
    assert sorted(body) == [
        "case_id",
        "case_sha256",
        "eta_version",
        "references",
        "rows",
        "schema_version",
        "summary_sha256s",
    ]
    assert body["summary_sha256s"] == sorted(
        hashlib.sha256(p.read_bytes()).hexdigest() for p in summaries
    )
    assert [r["id"] for r in body["rows"]] == ["K1", "K2", "K3", "K4", "K5"]
    assert sorted(body["rows"][0]) == sorted([*COMPARISON_COLUMNS, "window_kcal_mol"])
    text = (tmp_path / "a" / "comparison.csv").read_text(encoding="utf-8")
    assert "\r" not in text
    table = list(csv.reader(text.splitlines()))
    assert table[0] == list(COMPARISON_COLUMNS) and len(table) == 6
    assert body["references"] == [
        {"citation": "Grimme, S. Chem. Eur. J. 2012, 18, 9955-9964.", "doi": GRIMME}
    ]


def test_grimme_is_added_with_a_free_energy_row_only(tmp_path: Path) -> None:
    """A ΔG row adds Grimme 2012 beside the case citations; a ΔE-only case does not."""

    def other_citation(m: Manifest) -> None:
        m["citations"][0]["doi"] = "10.1000/other"

    case = mutated(tmp_path, other_citation)
    runs = write_summaries(tmp_path / "runs", case.parent)
    assert [r.doi for r in compare_case(case, runs).references] == ["10.1000/other", GRIMME]
    energy_only = mutated(tmp_path / "e", other_citation, "minimal")
    report = compare_case(energy_only, runs)
    assert [r.doi for r in report.references] == ["10.1000/other"]


def test_a_missing_gated_row_fails_and_a_missing_reported_row_does_not(tmp_path: Path) -> None:
    """Requirement 4: ``plan_run_missing`` and ``quantity_missing``; a gated missing is a fail."""
    runs = write_summaries(tmp_path / "runs", DATA / "formulas", selectivity=None)
    rows = rows_of(FORMULAS, [runs[0]])  # the uma run only
    assert (rows["K2"]["verdict"], rows["K2"]["code"]) == ("fail", "quantity_missing")
    assert (rows["K5"]["verdict"], rows["K5"]["code"]) == ("missing", "plan_run_missing")
    assert rows["K5"]["eta_value_kcal_mol"] is None and rows["K5"]["delta_kcal_mol"] is None
    rows = rows_of(FORMULAS, [runs[1]])  # the gfn2 run only
    assert (rows["K1"]["verdict"], rows["K1"]["code"]) == ("fail", "plan_run_missing")
    assert compare_case(FORMULAS, [runs[1]]).failed


@pytest.mark.parametrize(
    "comparison_id, selector",
    [
        ("K1", {"level_id": "uma", "from_node_ids": ["cyclobutene"], "to_node_ids": ["absent"]}),
        ("K3", {"level_id": "gfn2_x", "from_node_ids": ["cyclobutene"], "to_node_ids": ["TS1b_n"]}),
        ("K4", {"cycle_id": "c2"}),
        ("K2", {"key": "ss_vs_rr"}),
    ],
)
def test_an_absent_row_gives_missing(
    tmp_path: Path, comparison_id: str, selector: dict[str, object]
) -> None:
    """An absent node, level, cycle or selectivity key is ``quantity_missing``."""

    def mutate(m: Manifest) -> None:
        comparison(m, comparison_id)["selector"].update(selector)

    case = mutated(tmp_path, mutate)
    runs = write_summaries(tmp_path / "runs", case.parent)
    assert rows_of(case, runs)[comparison_id]["code"] == "quantity_missing"


def test_verdicts_of_gates(tmp_path: Path) -> None:
    """Outside the window and the wrong sign fail; an unconfirmed gate is only reported."""

    def narrow(m: Manifest) -> None:
        comparison(m, "K1")["gate"]["window_kcal_mol"] = [30.0, 32.0]

    case = mutated(tmp_path, narrow)
    runs = write_summaries(tmp_path / "runs", case.parent, selectivity=-0.2)
    rows = rows_of(case, runs)
    assert (rows["K1"]["verdict"], rows["K2"]["verdict"]) == ("fail", "fail")

    def unconfirm(m: Manifest) -> None:
        row(m, "V1")["confirmation"] = {"status": "unconfirmed"}

    case = mutated(tmp_path / "u", unconfirm)
    rows = rows_of(case, runs)
    assert (rows["K1"]["verdict"], rows["K1"]["code"]) == ("reported", "unconfirmed_not_gated")
    rows = rows_of(case, [runs[1]])
    assert (rows["K1"]["verdict"], rows["K1"]["code"]) == ("missing", "plan_run_missing")


def test_two_records_of_one_plan_are_refused_and_a_repeat_is_not(
    tmp_path: Path, summaries: list[Path]
) -> None:
    """Neither of two different runs of a plan is picked by argument order."""
    again = tmp_path / "again.json"
    again.write_bytes(summaries[0].read_bytes())
    assert compare_case(FORMULAS, [*summaries, again]) == compare_case(FORMULAS, summaries)
    other = write_summaries(tmp_path / "other", DATA / "formulas", selectivity=0.9)
    with pytest.raises(CompareError, match="duplicate_run:"):
        compare_case(FORMULAS, [summaries[0], other[0]])
    bad = tmp_path / "bad.json"
    bad.write_text("{}")
    with pytest.raises(CompareError, match="invalid_summary"):
        compare_case(FORMULAS, [bad])


def test_a_case_is_read_from_its_own_directory(tmp_path: Path) -> None:
    """Relative paths resolve beside the manifest, wherever the copy lives."""
    case = copy_data(tmp_path) / "minimal" / "case.yaml"
    runs = write_summaries(tmp_path / "runs", DATA / "formulas")
    assert rows_of(case, runs)["K1"]["verdict"] == "reported"


def ensemble_uma(m: Manifest) -> None:
    """The case's ``uma`` plan takes the role ``ensemble`` (its K1 row is gated)."""
    next(p for p in m["plans"] if p["id"] == "uma")["role"] = "ensemble"


def test_a_gated_row_of_an_unrun_ensemble_plan_is_missing_not_fail(tmp_path: Path) -> None:
    """v0.10.4 R20 (outside touch): no run of an ``ensemble`` plan makes its gated row ``missing``.

    Mutation: removing the role check makes this a ``fail``; the next test keeps a non-ensemble
    gated row without a run failing.
    """
    case = mutated(tmp_path, ensemble_uma)
    runs = write_summaries(tmp_path / "runs", case.parent)
    report = compare_case(case, [runs[1]])  # the gfn2 run only
    row_k1 = {r.id: r.record() for r in report.rows}["K1"]
    assert (row_k1["verdict"], row_k1["code"]) == ("missing", "plan_run_missing")
    assert not report.failed


def test_a_non_ensemble_gated_row_without_a_run_still_fails(tmp_path: Path) -> None:
    """The rule is narrow: the same row on a ``tutorial``-role plan fails, as before."""
    case = mutated(tmp_path, lambda m: None)
    runs = write_summaries(tmp_path / "runs", case.parent)
    row_k1 = rows_of(case, [runs[1]])["K1"]
    assert (row_k1["verdict"], row_k1["code"]) == ("fail", "plan_run_missing")


def test_an_ensemble_plan_that_ran_is_judged_as_before(tmp_path: Path) -> None:
    """Mutation: dropping the run check turns this ``fail`` into ``missing``.

    The ensemble plan has a run but its quantity is absent: a gated row still fails.
    """

    def mutate(m: Manifest) -> None:
        ensemble_uma(m)
        comparison(m, "K1")["selector"].update(
            {"level_id": "uma", "from_node_ids": ["cyclobutene"], "to_node_ids": ["absent"]}
        )

    case = mutated(tmp_path, mutate)
    runs = write_summaries(tmp_path / "runs", case.parent)
    row_k1 = rows_of(case, runs)["K1"]
    assert (row_k1["verdict"], row_k1["code"]) == ("fail", "quantity_missing")
