"""RunData's topology and conformers sections and the three bundle tables (v0.9.0, slice 04).

Runs come from the scheduler on the toy graph and fake engine of ``test_scheduler``; the
v0.8.0 documents are the committed fixtures under ``tests/fixtures/v0.8.0``. No browser runs here:
the render check is the bundle's own render path, and the real-bundle browser check is slice 06's.
"""

import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest

ORCHESTRATOR = Path(__file__).parents[1] / "orchestrator"
sys.path.insert(0, str(ORCHESTRATOR))

from test_scheduler import (  # noqa: E402
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)

from eta_rxncat.core import RunPlan, SchedulerRun  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    RunData,
    canonical_run_data_json,
    export_scheduler_run,
    read_run_data,
    write_review_bundle,
)
from eta_rxncat.review.bundle import (  # noqa: E402
    BUNDLE_BYTE_LIMIT,
    CONTENT_SECURITY_POLICY,
    GRIMME_2012,
)
from eta_rxncat.review.export import _conformers, _plan_species  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402

FIXTURES = Path(__file__).parents[2] / "fixtures"
V080 = sorted((FIXTURES / "v0.8.0").glob("*/run_data.json"))
ASSETS = Path(__file__).parents[3] / "src" / "eta_rxncat" / "review" / "assets"
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'none'"
)
GRIMME_DOI = "10.1002/chem.201200497"


def exported(tmp_path: Path, **plan_args: Any) -> tuple[SchedulerRun, RunPlan, RunData]:
    """Run the toy plan with every node computed and export it."""
    plan = toy_plan(exo=("seed",), **plan_args)
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    with ArtifactStore(path) as store:
        return record, plan, export_scheduler_run(record, plan, store)


class _Tables(HTMLParser):
    """Collect the headings and the tags of a page."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.headings: list[str] = []
        self._in: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        self._in = tag if tag in ("h2", "h3") else None

    def handle_endtag(self, tag: str) -> None:
        self._in = None

    def handle_data(self, data: str) -> None:
        if self._in:
            self.headings.append(data)


def page(data: RunData, tmp_path: Path) -> str:
    """The bundle's ``index.html`` text for ``data``."""
    out = write_review_bundle(data, tmp_path / "bundle")
    return (out / "index.html").read_text(encoding="utf-8")


# --- Requirement 1: the sections are optional and the version stays 1 -------------------------


@pytest.mark.parametrize("path", V080, ids=lambda p: p.parent.name)
def test_a_committed_v080_document_reads_unchanged(path: Path) -> None:
    """Requirement 1: the lenient reader loads it, without the new sections, to the same bytes."""
    raw = path.read_bytes()
    data = read_run_data(raw)
    assert data.schema_version == 1
    assert data.topology is None and data.conformers is None
    assert canonical_run_data_json(data) == raw


def test_the_committed_v070_stub_reads_unchanged() -> None:
    """Requirement 1: the v0.7.0 stub document has neither section and keeps its bytes."""
    raw = (Path(__file__).with_name("data") / "m12_stub_run_data.json").read_bytes()
    data = read_run_data(raw)
    assert data.topology is None and data.conformers is None
    assert canonical_run_data_json(data) == raw


def test_the_sections_round_trip_and_the_version_stays_one(tmp_path: Path) -> None:
    """A document with both sections writes them, reads them back equal and is still version 1."""
    _, _, data = exported(tmp_path)
    assert data.schema_version == 1
    assert data.topology and data.conformers
    raw = canonical_run_data_json(data)
    # the canonical form rounds floats, so compare the bytes of a second write
    assert canonical_run_data_json(read_run_data(raw)) == raw
    assert read_run_data(raw).topology is not None and read_run_data(raw).conformers is not None
    document = json.loads(raw)
    assert "topology" in document and "conformers" in document


# --- Requirement 5 (export side): conformers come only from species_conformers ----------------


def test_conformers_equal_the_scheduler_records(tmp_path: Path) -> None:
    """Each set's weights, temperature and relative energies are the scheduler record's."""
    record, _, data = exported(tmp_path)
    assert data.conformers is not None
    assert len(data.conformers) <= len(record.species_conformers)
    recorded = {
        (
            c.temperature_k,
            tuple((m.member_index, m.g_rel_kcal_mol, m.boltzmann_weight) for m in c.members),
            tuple(d.reason_code for d in c.dropped),
        )
        for c in record.species_conformers
    }
    for entry in data.conformers:
        assert entry.weights_recorded_bool
        kept = [m for m in entry.members if m.disposition == "kept"]
        dropped = tuple(m.disposition for m in entry.members if m.disposition != "kept")
        key = (
            entry.temperature_k,
            tuple((m.member_index, m.g_rel_kcal_mol, m.boltzmann_weight) for m in kept),
            dropped,
        )
        assert key in recorded
        assert sum(m.boltzmann_weight or 0.0 for m in kept) == pytest.approx(1.0, abs=1e-12)
        assert min(m.g_rel_kcal_mol or 0.0 for m in kept) == 0.0


def test_a_run_without_species_conformers_is_not_recorded(tmp_path: Path) -> None:
    """A v0.8.0-shaped run gives sets with ``weights_recorded_bool`` false and no numbers."""
    record, plan, _ = exported(tmp_path)
    old = record.model_copy(update={"species_conformers": [], "topology_audits": []})
    ids, _ = _plan_species(plan)
    sets = _conformers(old, ids)
    assert sets and all(not s.weights_recorded_bool for s in sets)
    assert all(s.temperature_k is None for s in sets)
    assert all(
        m.g_rel_kcal_mol is None and m.boltzmann_weight is None for s in sets for m in s.members
    )
    assert all(m.disposition in {"kept", "superseded_by_push"} for s in sets for m in s.members)


def test_the_topology_names_atoms_by_symbol_and_index(tmp_path: Path) -> None:
    """Allowed forming bonds of a TS sample are named and marked; intact species have none."""
    _, _, data = exported(tmp_path)
    assert data.topology
    species = [t for t in data.topology if t.role == "species_member"]
    assert species and all(t.intact_bool and t.changes == [] for t in species)
    samples = [t for t in data.topology if t.role == "ts_sample"]
    assert samples
    assert all(t.allowed_changes for t in samples)
    for t in samples:
        for pair in t.allowed_changes:
            assert len(pair) == 2
            assert all(name[0].isalpha() and name[1:].isdigit() for name in pair)
        assert all(c.allowed_bool for c in t.changes)


# --- Requirements 2 and 3: the tables, the CSP and the JS --------------------------------------


def test_the_three_tables_render_from_a_fake_engine_run(tmp_path: Path) -> None:
    """Requirement 2: topology, conformers and mode tables; Grimme 2012 where g_rel shows."""
    _, _, data = exported(tmp_path)
    text = page(data, tmp_path)
    parser = _Tables()
    parser.feed(text)
    assert {"Topology", "Conformers", "Frequency modes"} <= set(parser.headings)
    assert "Intact structures" in parser.headings
    assert GRIMME_2012 in text and GRIMME_DOI in text
    assert "G_rel / kcal mol-1" in text and "Boltzmann weight" in text
    assert "Imaginary" in text and "Animation" in text
    assert "weights not recorded" not in text


def test_the_mode_table_lists_only_the_chosen_rows_and_has_no_plot(tmp_path: Path) -> None:
    """Requirement 2: no spectrum, no stick plot, no intensities; the headings say which rows."""
    _, _, data = exported(tmp_path)
    text = page(data, tmp_path)
    for word in ("<canvas", "<svg", "<img", "intensit", "spectrum", "stick"):
        assert word not in text.lower()
    parser = _Tables()
    parser.feed(text)
    modes = [h for h in parser.headings if "transition state" in h or h.endswith(")")]
    assert any("minimum" in h and "lowest member" in h for h in parser.headings)
    assert any("lowest-G member" in h for h in parser.headings)
    assert modes


def test_a_v080_style_record_shows_weights_not_recorded(tmp_path: Path) -> None:
    """Requirement 5: a run without ``species_conformers`` renders "weights not recorded"."""
    record, plan, data = exported(tmp_path)
    old = record.model_copy(update={"species_conformers": []})
    ids, _ = _plan_species(plan)
    legacy = data.model_copy(update={"conformers": _conformers(old, ids)})
    text = page(legacy, tmp_path)
    assert "weights not recorded" in text
    assert "lowest member not identified" in text


def test_a_committed_v080_fixture_renders_weights_not_recorded(tmp_path: Path) -> None:
    """Requirement 5: the v0.8.0 fixture's own run and plan give "weights not recorded"."""
    folder = FIXTURES / "v0.8.0" / "t4_unmapped.uma"
    record = SchedulerRun.model_validate_json((folder / "scheduler_run.json").read_bytes())
    assert record.species_conformers == []
    plan = RunPlan.model_validate_json((folder / "plan.json").read_bytes())
    ids, _ = _plan_species(plan)
    sets = _conformers(record, ids)
    assert sets and all(not s.weights_recorded_bool for s in sets)
    data = read_run_data((folder / "run_data.json").read_bytes()).model_copy(
        update={"conformers": sets}
    )
    text = page(data, tmp_path)
    assert "weights not recorded" in text
    assert GRIMME_DOI in text


def test_a_document_without_the_sections_renders_no_new_table(tmp_path: Path) -> None:
    """Older documents keep their page: no new heading appears."""
    raw = (FIXTURES / "v0.8.0" / "t4_unmapped.uma" / "run_data.json").read_bytes()
    text = page(read_run_data(raw), tmp_path)
    for heading in ("Topology", "Conformers", "Frequency modes"):
        assert f"<h2>{heading}</h2>" not in text


def test_the_csp_and_the_scripts_are_unchanged(tmp_path: Path) -> None:
    """Requirement 3: the policy string is the v0.8.0 one; the page loads no new script."""
    assert CONTENT_SECURITY_POLICY == CSP
    _, _, data = exported(tmp_path)
    text = page(data, tmp_path)
    assert f'content="{CSP}"' in text
    scripts = [line for line in text.splitlines() if line.startswith("<script src=")]
    assert scripts == [
        '<script src="assets/3Dmol-min.js"></script>',
        '<script src="assets/cytoscape.min.js"></script>',  # the network (v0.8.0)
        '<script src="assets/eta-view.js"></script>',
    ]
    # the only inline script is the data block
    assert text.count("<script") == len(scripts) + 1


def test_eta_view_js_is_unchanged() -> None:
    """Requirement 3: no new JS. The file is the one at the slice's start commit."""
    import subprocess

    root = Path(__file__).parents[3]
    shown = subprocess.run(
        ["git", "show", "1c83ba5:src/eta_rxncat/review/assets/eta-view.js"],
        cwd=root,
        capture_output=True,
        check=True,
    ).stdout
    assert hashlib.sha256((ASSETS / "eta-view.js").read_bytes()).hexdigest() == (
        hashlib.sha256(shown).hexdigest()
    )


# --- Requirement 4: the budget -------------------------------------------------------------------


def test_the_new_sections_stay_inside_the_bundle_budget(tmp_path: Path) -> None:
    """Requirement 4: the sections add little to the document and the bundle fits its limit."""
    _, _, data = exported(tmp_path)
    bare = data.model_copy(update={"topology": None, "conformers": None})
    added = len(canonical_run_data_json(data)) - len(canonical_run_data_json(bare))
    assert 0 < added < 200_000
    out = write_review_bundle(data, tmp_path / "budget")
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    assert total < BUNDLE_BYTE_LIMIT
    for path in V080:
        fixture = read_run_data(path.read_bytes())
        size = len(canonical_run_data_json(fixture))
        assert size + 2 * added < BUNDLE_BYTE_LIMIT
