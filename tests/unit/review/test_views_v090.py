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


def v080_shaped(tmp_path: Path) -> tuple[SchedulerRun, RunPlan, bytes]:
    """A synthetic v0.8.0-shaped run: the toy run (invented coordinates) without the new parts.

    v0.10.7 slice 06 removed the 19 committed v0.8.0 ``run_data.json`` files (they held geometry
    from the papers). A v0.8.0 document has neither new section and its record has no
    ``species_conformers``; this is the same, made here from the toy plan.
    """
    record, plan, data = exported(tmp_path)
    bare = data.model_copy(update={"topology": None, "conformers": None})
    return (
        record.model_copy(update={"species_conformers": []}),
        plan,
        canonical_run_data_json(bare),
    )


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


def test_a_v080_shaped_document_reads_unchanged(tmp_path: Path) -> None:
    """Requirement 1: the lenient reader loads it, without the new sections, to the same bytes."""
    _, _, raw = v080_shaped(tmp_path)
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
    sets, rows = _conformers(old, ids)
    assert rows == []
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
    legacy = data.model_copy(update={"conformers": _conformers(old, ids)[0]})
    text = page(legacy, tmp_path)
    assert "weights not recorded" in text
    assert "lowest member" not in text


def test_a_v080_shaped_run_renders_weights_not_recorded(tmp_path: Path) -> None:
    """Requirement 5: a v0.8.0-shaped run and plan give "weights not recorded"."""
    record, plan, raw = v080_shaped(tmp_path)
    assert record.species_conformers == []
    ids, _ = _plan_species(plan)
    sets, _ = _conformers(record, ids)
    assert sets and all(not s.weights_recorded_bool for s in sets)
    data = read_run_data(raw).model_copy(update={"conformers": sets})
    text = page(data, tmp_path)
    assert "weights not recorded" in text
    assert GRIMME_DOI in text


def test_a_document_without_the_sections_renders_no_new_table(tmp_path: Path) -> None:
    """Older documents keep their page: no new heading appears."""
    _, _, raw = v080_shaped(tmp_path)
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


# v0.10.4 slice 01 (lead ruling A): the RunData panel shows metal contacts and moved H, so
# ``eta-view.js`` changed once, and this literal sha256 replaces the v0.9.0 comparison with
# 1c83ba5 ("no new JS"). A further change to the file needs a lead ruling and a new pin.
ETA_VIEW_JS_SHA256 = "a8764796444934998efe21be5a477170fa4e955cffb0e8cb0588c55a212626c3"
"""Moved once in v0.10.4 slice 05 (pre-ruled): the coverage, window, flag and last-frame panels.
The old value was ``977013b2f6b8d5546b784ada20819882bb44c970b24c78ddbc27f2cc01946365``."""


def test_eta_view_js_is_unchanged() -> None:
    """Requirement 3: no new JS since the v0.10.4 slice 01 pin (RunData: contacts, moved H)."""
    assert hashlib.sha256((ASSETS / "eta-view.js").read_bytes()).hexdigest() == ETA_VIEW_JS_SHA256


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
    (tmp_path / "v080").mkdir()
    _, _, raw = v080_shaped(tmp_path / "v080")
    assert len(raw) + 2 * added < BUNDLE_BYTE_LIMIT


# --- Fix round (T15, requirement 6): mode rows are chosen by key ---------------------------------


def _mode_rows(data: RunData) -> dict[str, str]:
    """The mode table's rows as ``{structure label: stage key}`` for the species minima."""
    from eta_rxncat.review.bundle import _mode_sources

    return {
        label: entry.stage_key for label, _, entry, _ in _mode_sources(data) if "minimum" in label
    }


def _lowest_keys(record: SchedulerRun, plan: RunPlan) -> dict[tuple[str, str], str]:
    ids, _ = _plan_species(plan)
    return {
        (ids[(c.node_id, c.template_id, c.component_index)], c.level_id): c.members[
            c.lowest_index
        ].frequency_key
        for c in record.species_conformers
    }


def test_the_mode_row_is_chosen_by_the_lowest_members_key_not_by_order(tmp_path: Path) -> None:
    """Requirement 6: with ``lowest_index`` 1, the row is the lowest member's, not the first's."""
    plan = toy_plan(exo=("seed",))
    path = tmp_path / "s.sqlite"
    record = run(plan, path)
    other = record.species_conformers[-1].members[0].frequency_key
    swapped = []
    for c in record.species_conformers:
        lowest = c.members[0]
        decoy = lowest.model_copy(
            update={
                "member_index": 0,
                "g_hartree": lowest.g_hartree + 0.01,
                "g_rel_kcal_mol": 6.275,
                "boltzmann_weight": 0.0,
                "frequency_key": other if other != lowest.frequency_key else "0" * 64,
            }
        )
        member = lowest.model_copy(update={"member_index": 1, "g_rel_kcal_mol": 0.0})
        swapped.append(c.model_copy(update={"lowest_index": 1, "members": [decoy, member]}))
    changed = record.model_copy(update={"species_conformers": swapped})
    with ArtifactStore(path) as store:
        data = export_scheduler_run(changed, plan, store)
    expected = _lowest_keys(changed, plan)
    rows = _mode_rows(data)
    assert rows
    assert set(rows.values()) <= set(expected.values())
    for c in changed.species_conformers:
        assert c.lowest_index == 1 and c.members[0].frequency_key != c.members[1].frequency_key
    assert data.conformers
    for s in data.conformers:
        named = [m.member_index for m in s.members if m.frequency_id]
        assert named == [1]
    assert "weights not recorded" not in page(data, tmp_path)


def test_a_two_level_run_has_one_row_per_species_and_level(tmp_path: Path) -> None:
    """Requirement 6: each (species, level) shows the row of its own level's lowest member."""
    record, plan, data = exported(tmp_path, opt_level_ids=["low", "mid"])
    expected = _lowest_keys(record, plan)
    levels = {level for _, level in expected}
    assert levels == {"low", "mid"}
    assert len(expected) == len({s for s, _ in expected}) * 2
    assert data.conformers is not None
    assert {(s.species_id, s.level_id) for s in data.conformers} == set(expected)
    from eta_rxncat.review.bundle import _mode_sources

    shown = {
        (e.species_id, e.stage_key) for label, _, e, _ in _mode_sources(data) if "minimum" in label
    }
    assert shown == {(species, key) for (species, _), key in expected.items()}
    for (species, level), key in expected.items():
        assert any(
            label.endswith(f"{level}, minimum") and e.stage_key == key
            for label, _, e, _ in _mode_sources(data)
            if e.species_id == species
        )
    # one species' two levels are two different rows
    by_species: dict[str, set[str]] = {}
    for (species, _), key in expected.items():
        by_species.setdefault(species, set()).add(key)
    assert all(len(keys) == 2 for keys in by_species.values())


def test_a_product_species_gets_its_lowest_members_row(tmp_path: Path) -> None:
    """Requirement 6: a product no transition state lists as an endpoint still has a mode row."""
    record, plan, data = exported(tmp_path)
    ids, _ = _plan_species(plan)
    products = {ids[(n, "t1", 0)] for n in ("Dn", "Dx")}
    endpoint = {f for c in data.candidates for f in c.endpoint_frequency_ids}
    held = {f.species_id: f for f in data.frequencies}
    expected = _lowest_keys(record, plan)
    for species in products:
        key = expected[(species, "low")]
        entries = [f for f in data.frequencies if f.species_id == species and f.stage_key == key]
        assert entries and all(e.frequency_id not in endpoint for e in entries)
        assert held[species].status == "completed"
    text = page(data, tmp_path)
    labels = {label for label in _mode_rows(data)}
    assert any(p in label for p in products for label in labels)
    assert "Dn, low, minimum" in text and "Dx, low, minimum" in text


def test_the_export_bytes_of_a_record_without_the_key_are_unchanged(tmp_path: Path) -> None:
    """C-1: with no ``frequency_key`` recorded, the export adds no row and names no frequency."""
    record, plan, data = exported(tmp_path)
    bare = record.model_copy(
        update={
            "species_conformers": [
                c.model_copy(
                    update={
                        "members": [m.model_copy(update={"frequency_key": ""}) for m in c.members]
                    }
                )
                for c in record.species_conformers
            ]
        }
    )
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store:
        old = export_scheduler_run(bare, plan, store)
    assert old.conformers is not None
    assert all(m.frequency_id is None for s in old.conformers for m in s.members)
    assert len(old.frequencies) <= len(data.frequencies)
