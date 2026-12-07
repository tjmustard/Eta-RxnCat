"""The Ru metathesis case data (v0.10.3 slice 03, R9-R13), checked offline with no engine.

Literature: Martinez and Trzaskowski, J. Phys. Chem. A 2022, 126, 720 (DOI
10.1021/acs.jpca.1c09336). Eta's free energies are the quasi-RRHO values of Grimme, Chem. Eur. J.
2012, 18, 9955 (DOI 10.1002/chem.201200497). Atom indices here are SI order, 0-based.
"""

import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path

import pytest

from eta_rxncat.casestudy.check import check_case, perceived_graph_key
from eta_rxncat.casestudy.models import load_case, read_xyz
from eta_rxncat.conformers.generate import generate_graph
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "tests" / "e2e" / "data" / "cases" / "ru-metathesis-martinez2022"
PM_JSON = ROOT / "docs" / "prd" / "v0.10.3" / "measurements" / "PM.json"
TUTORIAL = ROOT / "docs" / "tutorials" / "ru-metathesis-martinez2022.md"

PINNED_XYZ = {
    "int4atrans": "0001cc22b6ba2acc0dd558a0f0ee6d4cac983293452d0da6b269273beca6429c",
    "TS_trans": "f325eca08e8434d6805347dfeed09a6e879934513b953dc14d2863070f095469",
    "TS_cis": "b4cea60998ba1b84615f33f4c2f7ca172cf3445ce6674c6b39fe5b1ac1dd4f54",
}
ORDER = ("int4atrans", "TS_trans", "TS_cis")
ACTIVE = [0, 1, 94, 95]
"""SI order, 0-based: Ru0, C1, C94, C95."""
ACTIVE_SYMBOLS = ["Ru", "C", "C", "C"]
FORMING = {"TS_trans": (1, 94), "TS_cis": (1, 95)}
GRAPH_KEY = "graph:04eb66afc835"


def _distance(name: str, i: int, j: int) -> float:
    rows = read_xyz(CASE / "xyz" / f"{name}.xyz").coordinates()
    return math.dist(rows[i], rows[j])


def test_case_check_passes_with_every_row_confirmed() -> None:
    """R15: the committed state. Every row is confirmed (E1) and no mismatch is recorded."""
    assert check_case(CASE / "case.yaml") == []
    spec = load_case(CASE / "case.yaml")
    assert len(spec.literature) == 8
    assert {(r.confirmation.status, r.confirmation.confirmation_ref) for r in spec.literature} == {
        ("confirmed", "E1")
    }
    assert {r.check_status for r in spec.literature} != {"known_mismatch"}


@pytest.mark.parametrize("name", ORDER)
def test_structures_match_the_pins(name: str) -> None:
    """Each XYZ file is byte-equal to its pinned sha256, line 2 the structure id."""
    path = CASE / "xyz" / f"{name}.xyz"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == PINNED_XYZ[name]
    assert data.decode("ascii").splitlines()[1] == name
    assert data.endswith(b"\n")
    assert len(read_xyz(path).symbols) == 100


def test_the_three_files_share_one_element_order_and_one_graph() -> None:
    """One atom order and the pinned perceived graph, at all three geometries."""
    files = [read_xyz(CASE / "xyz" / f"{name}.xyz") for name in ORDER]
    assert all(list(f.symbols) == list(files[0].symbols) for f in files[1:])
    assert [perceived_graph_key(f) for f in files] == [GRAPH_KEY] * 3


def test_the_manifest_names_si_order_for_every_index_list() -> None:
    """TS indices are SI 0-based; the two TSs form to different ethene carbons."""
    spec = load_case(CASE / "case.yaml")
    assert spec.family == "ru"
    assert [s.id for s in spec.structures] == list(ORDER)
    assert {s.index_order for s in spec.structures} == {"si"}
    assert {(s.formula, s.charge, s.multiplicity) for s in spec.structures} == {
        ("C40H50N6ORuS2", 0, 1)
    }
    minimum, *transition_states = spec.structures
    assert (minimum.role, minimum.identity, minimum.graph_key) == (
        "minimum",
        "perceived_graph",
        GRAPH_KEY,
    )
    for structure in transition_states:
        assert structure.active_atoms == ACTIVE
        assert structure.forming_bonds == [FORMING[structure.id]]
        assert structure.breaking_bonds == []
        symbols = read_xyz(CASE / "xyz" / f"{structure.id}.xyz").symbols
        assert [symbols[i] for i in ACTIVE] == ACTIVE_SYMBOLS


def test_transcription_hashes_are_of_the_quote_bytes() -> None:
    """Both sha256 are of the quote's NFC UTF-8 bytes, recomputed here."""
    spec = load_case(CASE / "case.yaml")
    rows = [(r.source.quote, r.transcription) for r in spec.literature if r.transcription]
    rows += [(e.quote, e.transcription) for s in spec.structures for e in s.si_energies]
    assert len(rows) == 8
    for quote, transcription in rows:
        assert quote is not None
        digest = hashlib.sha256(unicodedata.normalize("NFC", quote).encode()).hexdigest()
        assert (transcription.sha256_a, transcription.sha256_b) == (digest, digest)


def test_the_literature_rows_and_levels() -> None:
    """Values, classes and level strings; a G row is never called gas-phase."""
    spec = load_case(CASE / "case.yaml")
    assert {r.id: r.value for r in spec.literature} == {
        "L1": "12.594",
        "L2": "10.777",
        "L3": "18.9",
        "C3": "18.9",
        "L3d": "18.936",
        "L4": "31.2",
        "L6": "19.942",
        "L7": "31.530",
    }
    check_row = spec.literature_row("C3")
    assert check_row.check_only_bool and check_row.checks_id == "L3"
    electronic = "M06-D3/LACV3P++**//B3LYP-D3/LACVP**"
    composite = f"{electronic} + PBF(toluene), RRHO, 298 K"
    for row in spec.literature:
        assert row.level == (electronic if row.id in ("L2", "L6") else composite)
        assert "gas" not in row.level.lower()
    for structure in spec.structures:
        assert [(e.quantity, e.level, e.solvent) for e in structure.si_energies] == [
            ("e_sp", electronic, None),
            ("g_opt", composite, "toluene"),
        ]


def test_the_derived_values_are_the_printed_numbers() -> None:
    """L1, L2, L3d, L6 and L7 recomputed here, independently of ``case check``."""
    spec = load_case(CASE / "case.yaml")
    energies = [e for s in spec.structures for e in s.si_energies]
    g = {e.id: float(e.value_kcal_mol) for e in energies if e.value_kcal_mol is not None}
    e = {x.id: float(x.value_hartree) for x in energies if x.value_hartree is not None}
    expected = {
        "L1": g["TS_cis.g_opt"] - g["TS_trans.g_opt"],
        "L2": (e["TS_cis.e_sp"] - e["TS_trans.e_sp"]) * HARTREE_KCAL_MOL,
        "L3d": g["TS_trans.g_opt"] - g["int4atrans.g_opt"],
        "L6": (e["TS_trans.e_sp"] - e["int4atrans.e_sp"]) * HARTREE_KCAL_MOL,
        "L7": g["TS_cis.g_opt"] - g["int4atrans.g_opt"],
    }
    for row_id, value in expected.items():
        assert f"{value:.3f}" == spec.literature_row(row_id).value, row_id


def test_the_gates_are_the_pm_record_s() -> None:
    """K1 and K5 sign gates with no window; K2 the record's window; no K2g or K3g."""
    spec = load_case(CASE / "case.yaml")
    record = json.loads(PM_JSON.read_bytes())
    digest = hashlib.sha256(PM_JSON.read_bytes()).hexdigest()
    base = [c for c in spec.comparisons if c.plan != "uma-ens"]
    gates = {c.id: c.gate for c in base if c.gate is not None}
    assert sorted(gates) == ["K1", "K2", "K5"]
    # v0.10.4 slice 05 (R20): K1e, K2e, K5e mirror the gated rows, the rest mirror the reported
    mirror = {c.id: c for c in spec.comparisons if c.plan == "uma-ens"}
    assert sorted(mirror) == ["K1e", "K2e", "K3e", "K4e", "K5e", "K6e"]
    assert {i for i, c in mirror.items() if c.gate is not None} == {"K1e", "K2e", "K5e"}
    for gate in gates.values():
        assert gate.basis is not None
        assert (CASE / gate.basis.path).resolve() == PM_JSON
        assert gate.basis.sha256 == digest
    for name in ("K1", "K5"):
        gate = gates[name]
        assert (gate.kind, gate.window_kcal_mol, gate.margin_kcal_mol) == ("sign", None, None)
        assert all(value > 0 for value in record["values_kcal_mol"][name])
    window = gates["K2"]
    assert (window.kind, window.margin_kcal_mol) == ("window", 1.5)
    assert list(window.window_kcal_mol or ()) == [14.4, 20.0]
    assert list(record["windows_kcal_mol"]["K2"]) == [14.4, 20.0]
    assert record["values_kcal_mol"]["K1"] == pytest.approx([8.583], abs=1e-3)
    assert record["values_kcal_mol"]["K2"] == pytest.approx([18.489, 15.908], abs=1e-3)
    assert record["values_kcal_mol"]["K5"] == pytest.approx([6.902], abs=1e-3)
    assert [
        (c.id, c.plan, c.literature_id, c.selector.level_id, c.selector.energy) for c in base
    ] == [
        ("K1", "uma", "L1", "uma", "g"),
        ("K2", "uma", "L3d", "uma", "g"),
        ("K5", "uma", "L2", "uma", "e"),
        ("K3", "uma", "L7", "uma", "g"),
        ("K4", "uma", "L1", "gfn2_alpb_toluene", "g"),
        ("K6", "uma", "L6", "uma", "e"),
        ("K1g", "gfn2", "L1", "gfn2", "g"),
    ]
    ends = {c.id: (c.selector.from_node_ids, c.selector.to_node_ids) for c in spec.comparisons}
    for name in ("K1", "K4", "K5", "K1g"):
        assert ends[name] == (["TS_trans"], ["TS_cis"])
    for name in ("K2", "K6"):
        assert ends[name] == (["int4atrans"], ["TS_trans"])
    assert ends["K3"] == (["int4atrans"], ["TS_cis"])


def test_the_pm_record_names_its_runner_alias_and_geometries() -> None:
    """PM2's name, the recorded alias, TS_cis without PM2, the pins' distances, no home path."""
    record = json.loads(PM_JSON.read_bytes())
    assert record["pm2_label"] == "standalone P-RFO (precompute runner, eta e946532)"
    assert record["eta_git_sha"].startswith("e946532")
    assert record["structure_aliases"] == {"4atrans": "int4atrans"}
    assert record["pm2_missing"] == {"K1": {"TS_cis": "ts_search_failed:max_steps"}}
    assert "/home/" not in PM_JSON.read_text(encoding="utf-8")
    measured = record["distances_si0_angstrom"]["at_si_geometries"]
    assert sorted(measured) == sorted(ORDER)
    for name, values in measured.items():
        assert {"N75-H79", "Ru0-H79"} <= set(values)
        for label, value in values.items():
            i, j = (int(part) for part in re.findall(r"\d+", label))
            assert _distance(name, i, j) == pytest.approx(value, abs=1e-4)


@pytest.mark.parametrize("name", ["uma", "gfn2"])
def test_plan_binds_offline_seeds_only_with_the_per_ts_threshold(name: str) -> None:
    """Both plans bind; one perceived-graph minimum; 0.35 on both TS bindings, no window."""
    plan = load_run_plan(CASE / "plans" / f"{name}.plan.yaml")
    bound = bind_plan(plan)
    assert plan.ensemble_options.seeds_only_bool
    assert plan.topology_policy == "report"
    assert plan.selectivity_kind is None
    assert plan.cycles == []
    (species,) = plan.species
    assert (species.node_id, species.identity, species.smiles) == (
        "int4atrans",
        "perceived_graph",
        "",
    )
    assert species.conformer_options == {"seeds_only_bool": True}
    assert len(species.seed_geometries) == 1
    assert [b.node_id for b in plan.ts] == ["TS_trans", "TS_cis"]
    for binding in plan.ts:
        (template,) = binding.templates
        assert template.min_forming_stretch_overlap == 0.35
        assert [tuple(p) for p in template.forming_bonds] == [FORMING[binding.node_id]]
        assert template.constrained_core == ACTIVE
        assert template.forming_window_angstrom is None
        assert binding.reactant_node_ids == ["int4atrans"]
        node = next(n for n in plan.graph.nodes if n.id == binding.node_id)
        state = node.templates[0].components[0].state
        printed = read_xyz(CASE / "xyz" / f"{binding.node_id}.xyz")
        assert list(state.symbols) == list(printed.symbols)
        assert [list(row) for row in state.coordinates] == [
            list(row) for row in printed.coordinates()
        ]
        assert state.active_atom_indices == ACTIVE
    assert sorted(bound.ts) == ["TS_cis", "TS_trans"]
    levels = {level.id: level for level in plan.levels}
    if name == "uma":
        assert list(levels) == ["uma", "gfn2_alpb_toluene"]
        assert levels["uma"].optimizer == "prfo"
        assert levels["uma"].optimizer_options == {"max_steps": 300}
        assert [(r.level_id, r.kind) for r in plan.refine_levels] == [
            ("gfn2_alpb_toluene", "single_point")
        ]
    else:
        assert list(levels) == ["gfn2"]
        assert levels["gfn2"].optimizer == "prfo"
        assert levels["gfn2"].optimizer_options == {}


@pytest.mark.parametrize("name", ["uma", "gfn2"])
def test_the_seeds_only_pool_is_exactly_the_seed(name: str) -> None:
    """No embedding and no search for the metal minimum."""
    bound = bind_plan(load_run_plan(CASE / "plans" / f"{name}.plan.yaml"))
    spec = bound.species["int4atrans"][0].spec
    assert spec.smiles == GRAPH_KEY
    pool = generate_graph(
        spec.smiles,
        spec.bonds,
        options=spec.conformer_options,
        seed_geometries=spec.seed_geometries,
    )
    assert [member.origin for member in pool.members] == ["seed"]
    assert pool.failure_counts == {}


@pytest.mark.parametrize("path", [TUTORIAL, CASE / "SOURCES.md", CASE / "case.yaml"])
def test_no_document_claims_agreement_or_names_a_pdf(path: Path) -> None:
    """H-4 and SR-1: the forbidden wordings."""
    text = " ".join(path.read_text(encoding="utf-8").lower().split())
    for phrase in ("close to", "uma reproduces the paper", "as the paper does", ".pdf"):
        assert phrase not in text, phrase


def test_the_tutorial_and_sources_cite_and_state_the_records() -> None:
    """SR-4 and SR-6: every DOI, the M-1 sentence and the record's numbers."""
    spec = load_case(CASE / "case.yaml")
    record = json.loads(PM_JSON.read_bytes())
    tutorial = " ".join(TUTORIAL.read_text(encoding="utf-8").split())
    sources = " ".join((CASE / "SOURCES.md").read_text(encoding="utf-8").split())
    for doi in [
        *(c.doi for c in spec.citations),
        "10.1021/acscatal.8b03445",  # Peschek, background
        "10.1063/1.448975",
        "10.1039/c0cp02984j",
        "10.1021/ja00105a030",
        "10.1021/jp953087x",
        "10.1002/qua.24481",
        "10.52202/085713-4310",  # UMA
        "10.1021/acs.jctc.8b01176",  # GFN2-xTB
        "10.1021/acs.jctc.1c00471",  # ALPB
        "10.1002/chem.201200497",  # Grimme 2012
    ]:
        assert doi in tutorial, doi
        assert doi in sources, doi
    assert "arxiv.org/abs/2505.08762" in tutorial.lower()  # OMol25
    assert (
        "With one forming C–C pair, the light ethene H carry about 44 % of the Cartesian mode's "
        "norm, so a one-pair overlap is capped near √0.25–0.30 ≈ 0.50–0.55 even at a real saddle."
    ) in tutorial
    k1, k5 = record["values_kcal_mol"]["K1"][0], record["values_kcal_mol"]["K5"][0]
    forces = record["pm1_at_si_geometries"]["structures"]
    for text in (tutorial, sources):
        for number in (
            f"{k1:+.2f}",
            f"{k5:+.2f}",
            f"{forces['TS_trans']['max_force_hartree_per_bohr']:.3f}",
            f"{forces['TS_cis']['max_force_hartree_per_bohr']:.3f}",
            "standalone P-RFO (precompute runner, eta `e946532`)",
        ):
            assert number in text, number
    for value in record["values_kcal_mol"]["K2"]:
        assert f"{value:.2f}" in tutorial and f"{value:.2f}" in sources
    assert (CASE / spec.tutorial).resolve() == TUTORIAL
