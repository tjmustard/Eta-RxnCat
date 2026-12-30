"""RunData's optional ``case`` section and the bundle's "Case study" page (v0.10.1, R16, R17).

The rows are ``case compare``'s own records, on a run of the toy graph and fake engine of
``test_scheduler``. The case cited is Falcone and Grayson, DOI 10.1039/d0ob02458a; its free
energies are quasi-RRHO (Grimme 2012, DOI 10.1002/chem.201200497).
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

TESTS = Path(__file__).parents[2]
ROOT = TESTS.parent
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

from test_scheduler import run, stubs, toy_plan  # noqa: E402, F401  (stubs: autouse)

from eta_rxncat.casestudy.compare import ComparisonRow  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    CHANGES,
    RunData,
    canonical_run_data_json,
    export_scheduler_run,
    read_run_data,
    write_review_bundle,
)
from eta_rxncat.review.bundle import CONTENT_SECURITY_POLICY, GRIMME_2012  # noqa: E402
from eta_rxncat.review.export import ExportError  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402

DATA = Path(__file__).with_name("data")
ASSETS = ROOT / "src" / "eta_rxncat" / "review" / "assets"
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'none'"
)
# v0.10.4 slice 16 (TJ option A, 12-09): every bundled asset is pinned by its sha256, not by a git
# commit. CI has no history to ``git show`` from, and the old start commit 7b55c8d was rewritten
# away by the 12-08 purge. A new or changed asset needs a lead ruling, as eta-view.js did.
ASSET_SHA256 = {
    "3Dmol-min.js": "f7cc78921ae72e7623e89cdd111434f58c2efddd2ffda1cd212644b406fb8016",
    "LICENSE-3Dmol.txt": "4c6eaaed856f3f28a3b1a98e74f4a8a71618de7d51ea4155c29f6f793bcef861",
    "LICENSE-cytoscape.txt": "b69b668107f802d2aca9aed41676c73d964d72d1cc4c9ed8bc41f6cfeff237ce",
    "SOURCES.md": "6cd9636544e3f994b36156d4e2ed7784fd1946060de42bcbfb288d61e4886b45",
    "cytoscape.min.js": "71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94",
}
# v0.10.4 slice 01 (lead ruling A): eta-view.js changed once, so it is pinned by its sha256 (see
# test_views_v090); a future change to the file needs a lead ruling.
ETA_VIEW_JS_SHA256 = "a8764796444934998efe21be5a477170fa4e955cffb0e8cb0588c55a212626c3"
"""Moved once in v0.10.4 slice 05 (pre-ruled): the coverage, window, flag and last-frame panels.
The old value was ``977013b2f6b8d5546b784ada20819882bb44c970b24c78ddbc27f2cc01946365``."""

COMMITTED = sorted(
    [
        *DATA.glob("*run_data.json"),  # v0.7.0 (the M12 stubs)
        *(TESTS / "data" / "old_format" / "v0.9.0").glob("*run_data.json"),  # v0.9.0, invented
        *(TESTS / "fixtures" / "v0.8.0").glob("*/run_data.json"),
    ]
)


def comparison_row(row_id: str, quantity: str, value: float | None, **overrides: Any) -> Any:
    """One record of ``case_comparison.json``, from the harness's own model."""
    fields: dict[str, Any] = {
        "id": row_id,
        "quantity": quantity,
        "engine_scope": "uma",
        "eta_value_kcal_mol": value,
        "literature_value": "1.21",
        "literature_unit": "kcal_mol",
        "delta_kcal_mol": None if value is None else value - 1.21,
        "value_class": "reported",
        "locator": "article p. 3658",
        "gate_kind": None,
        "window_kcal_mol": None,
        "verdict": "missing" if value is None else "reported",
        "code": None,
        **overrides,
    }
    return ComparisonRow(**fields).record()


def comparison() -> dict[str, Any]:
    """A comparison mapping as the tutorial builds it."""
    rows = [
        comparison_row(
            "K1",
            "dG_dagger",
            24.5,
            gate_kind="window",
            window_kcal_mol=(21.9, 28.4),
            verdict="pass",
            value_class="derived",
        ),
        comparison_row("K3", "ddG_dagger", -2.0),
        comparison_row("K4", "ddG_dagger", 2.0),
        comparison_row("K5", "dG_r", None, code="plan_run_missing"),
    ]
    rows[0]["node_ids"] = ["R", "TSn"]
    rows[1]["node_ids"] = ["TSn", "TSx", "nowhere"]
    return {
        "schema_version": 1,
        "eta_version": "0.10.1",
        "case_id": "toy-case",
        "case_sha256": "0" * 64,
        "summary_sha256s": ["1" * 64],
        "rows": rows,
        "references": [
            {"citation": "Falcone <b>&</b> Grayson", "doi": "10.1039/d0ob02458a"},
            {"citation": "Grimme", "doi": "10.1002/chem.201200497"},
        ],
        "title": "A <script>alert(1)</script> case",
        "licence_note": "Article: Licensed under CC-BY 3.0",
    }


@pytest.fixture
def exported(tmp_path: Path) -> tuple[RunData, RunData]:
    """The toy run exported without and with the comparison."""
    plan = toy_plan(exo=("seed",))
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    with ArtifactStore(path) as store:
        return (
            export_scheduler_run(record, plan, store),
            export_scheduler_run(record, plan, store, case_comparison=comparison()),
        )


def page(data: RunData, out: Path) -> str:
    """The ``index.html`` of the bundle of ``data``."""
    return (write_review_bundle(data, out) / "index.html").read_text(encoding="utf-8")


# --- The section ------------------------------------------------------------------------------


def test_the_section_is_optional_and_adds_nothing_else(exported: tuple[RunData, RunData]) -> None:
    """Requirement 5: schema 1, the contract's keys, and no other change to the document."""
    bare, cased = exported
    assert bare.case is None and "case" not in json.loads(canonical_run_data_json(bare))
    document = json.loads(canonical_run_data_json(cased))
    assert document["schema_version"] == 1
    case = document.pop("case")
    assert document == json.loads(canonical_run_data_json(bare))
    assert sorted(case) == ["case_id", "citations", "licence_note", "rows", "title"]
    assert [row["class"] for row in case["rows"]] == ["derived", *["reported"] * 3]
    assert case["rows"][0]["node_ids"] == ["R", "TSn"] and case["rows"][2]["node_ids"] == []
    assert case["citations"][1]["doi"] == "10.1002/chem.201200497"
    assert (1, "v0.10.1: optional case section.") in CHANGES


def test_a_document_with_the_section_reads_back(exported: tuple[RunData, RunData]) -> None:
    """The lenient reader keeps the aliased ``class`` key."""
    data = canonical_run_data_json(exported[1])
    assert canonical_run_data_json(read_run_data(data)) == data


@pytest.mark.parametrize("key", ["schema_version", "case_id", "title", "licence_note", "rows"])
def test_a_mapping_that_lacks_a_key_is_refused(tmp_path: Path, key: str) -> None:
    """The section is never half filled: a missing fact is an error."""
    mapping = comparison()
    del mapping[key]
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    with ArtifactStore(path) as store, pytest.raises(ExportError, match="case_comparison"):
        export_scheduler_run(record, plan, store, case_comparison=mapping)


@pytest.mark.parametrize(
    "change",
    [{"schema_version": 2}, {"rows": [1]}, {"references": [{"doi": "10.1/x"}]}],
)
def test_a_mapping_of_another_shape_is_refused(tmp_path: Path, change: dict[str, Any]) -> None:
    """A later schema, a row that is no mapping and a reference without a citation."""
    plan = toy_plan()
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    with ArtifactStore(path) as store, pytest.raises(ExportError, match="case_comparison"):
        export_scheduler_run(record, plan, store, case_comparison={**comparison(), **change})


def test_review_never_imports_casestudy() -> None:
    """L-3."""
    code = "import sys, eta_rxncat.review; print('eta_rxncat.casestudy' in sys.modules)"
    shown = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout
    assert shown.strip() == "False"
    for source in (ROOT / "src" / "eta_rxncat" / "review").glob("*.py"):
        assert not re.search(
            r"^\s*(from|import)\s+eta_rxncat\.casestudy", source.read_text(), re.MULTILINE
        )


@pytest.mark.parametrize("path", COMMITTED, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_a_committed_document_reads_unchanged(path: Path) -> None:
    """v0.7.0 to v0.9.0 documents have no case, and reading them adds none."""
    raw = path.read_bytes()
    data = read_run_data(raw)
    assert data.case is None
    document = json.loads(canonical_run_data_json(data))
    assert document == json.loads(canonical_run_data_json(RunData.model_validate_json(raw)))
    assert sorted(document) == sorted(json.loads(raw))


def test_the_committed_examples_cover_the_three_versions() -> None:
    """v0.7.x (the M12 stubs and the v0.8.0 fixtures, written by 0.7.x) and v0.9.0."""
    versions = {
        json.loads(path.read_bytes())["provenance"]["eta_version"][:3] for path in COMMITTED
    }
    assert {"0.7", "0.9"} <= versions


# --- The page ---------------------------------------------------------------------------------


def test_the_case_page_shows_the_table_citations_and_licence(
    exported: tuple[RunData, RunData], tmp_path: Path
) -> None:
    """Requirement 6: the rows in words, the citations and the licence, all escaped."""
    text = page(exported[1], tmp_path / "bundle")
    section = text[text.index('<section id="case">') :]
    section = section[: section.index("</section>")]
    assert "<h2>Case study</h2>" in section
    for header in ("Quantity", "eta value", "Literature value", "Class", "Locator", "Gate"):
        assert f"<th>{header}</th>" in section
    assert "<th>Verdict</th>" in section
    assert "24.50 kcal/mol" in section and "1.21 kcal/mol" in section
    assert "+23.29 kcal/mol" in section  # the literature delta beside the window
    assert "UMA reproducibility at the paper&#x27;s structures" in section
    assert '<span class="pass">pass</span>' in section
    assert "missing [plan_run_missing]" in section
    # one note per free-energy row
    assert section.count(GRIMME_2012) == 4
    assert section.count("eta favours the minor TS") == 1
    assert "10.1039/d0ob02458a" in section and "Licensed under CC-BY 3.0" in section
    # every string is escaped
    assert "<script>alert" not in text and "&lt;script&gt;alert(1)" in section
    assert "Falcone &lt;b&gt;&amp;&lt;/b&gt; Grayson" in section
    # under the run index, above the network
    assert text.index("Gates over the whole record") < text.index('<section id="case">')
    assert text.index('<section id="case">') < text.index("Reaction network")


def test_the_case_page_links_only_to_views_that_exist(
    exported: tuple[RunData, RunData], tmp_path: Path
) -> None:
    """Every link in the section has its target on the page."""
    text = page(exported[1], tmp_path / "bundle")
    section = text[text.index('<section id="case">') :]
    section = section[: section.index("</section>")]
    targets = re.findall(r'href="#([^"]+)"', section)
    assert {"c/plan", "view-topology"} <= set(targets)
    assert any(t.startswith("view-modes-") for t in targets)
    for target in targets:
        assert f'id="{target}"' in text, target
    assert "TSn: " in section and "TSx: " in section
    assert "nowhere" not in section  # a node with no view gets no link


def test_the_csp_scripts_and_assets_are_byte_equal(
    exported: tuple[RunData, RunData], tmp_path: Path
) -> None:
    """Requirement 6: no new script, no asset change, and no trace without a case."""
    bare, cased = exported
    without = page(bare, tmp_path / "without")
    with_case = page(cased, tmp_path / "with")
    assert CONTENT_SECURITY_POLICY == CSP
    assert f'content="{CSP}"' in with_case

    def scripts(text: str) -> list[str]:
        return [line for line in text.splitlines() if line.startswith("<script src=")]

    assert scripts(with_case) == scripts(without)
    assert with_case.count("<script") == without.count("<script")
    for name in sorted(p.name for p in (tmp_path / "without" / "assets").iterdir()):
        assert (tmp_path / "with" / "assets" / name).read_bytes() == (
            tmp_path / "without" / "assets" / name
        ).read_bytes()
        # eta-view.js: v0.10.4 slice 01 (lead ruling A); the rest: slice 16. No pin fails.
        pin = ETA_VIEW_JS_SHA256 if name == "eta-view.js" else ASSET_SHA256.get(name)
        assert pin is not None, f"{name}: asset has no sha256 pin (a new asset needs a lead ruling)"
        assert hashlib.sha256((ASSETS / name).read_bytes()).hexdigest() == pin, name
    for absent in ('id="case"', 'id="view-topology"', 'id="view-modes-', "Case study"):
        assert absent not in without
