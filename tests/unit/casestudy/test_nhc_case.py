"""The NHC Michael-addition case data (v0.10.2 slice 01, R1-R8), checked offline with no engine.

Literature: Wang, Qu, Wei, Lan, J. Org. Chem. 2020, 85, 8437 (DOI 10.1021/acs.joc.0c00769); the
experiment: Fu et al., Angew. Chem. Int. Ed. 2014, 53, 6506 (DOI 10.1002/anie.201402620). Eta's
free energies are the quasi-RRHO values of Grimme, Chem. Eur. J. 2012, 18, 9955 (DOI
10.1002/chem.201200497). Atom indices here are SI order, 0-based, unless a name says otherwise.
"""

import hashlib
import json
import math
import re
import shutil
import unicodedata
from pathlib import Path

import pytest
import yaml
from rdkit import Chem
from si_data import local_fixture, local_fixture_mark, requires_nhc

from eta_rxncat.casestudy.check import Finding, check_case
from eta_rxncat.casestudy.models import load_case, read_xyz
from eta_rxncat.casestudy.si import resolve_case_file
from eta_rxncat.conformers.generate import generate
from eta_rxncat.core import MolecularState
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan, smiles_ordered
from eta_rxncat.orchestrator.topology_audit import forming_distance_bounds
from eta_rxncat.orchestrator.ts_ensemble import identity_verdict

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "tests" / "e2e" / "data" / "cases" / "nhc-michael-wang2020"
PM_JSON = ROOT / "docs" / "prd" / "v0.10.2" / "measurements" / "PM.json"
TUTORIAL = ROOT / "docs" / "tutorials" / "nhc-michael-wang2020.md"

PINNED_XYZ = {
    "M4": "22024f202ab58752116375f78123cb5176f3857fb1539a791cb911ab98ccfeef",
    "R2": "ba4f37a479525238a9432e00a4af392cdb18f51a4c843cbb679df2911fc3cb45",
    "TS5RR": "6d7e96a39d8362ee7b2053a429d7d9fd7a492fbd17876052d320cb48a1929577",
    "TS5SS": "e4add27b0feae32164eca41ebd1688f1dd561524f6405d5e71712c501b72a720",
}
ATOMS = {"M4": 58, "R2": 46, "TS5RR": 104, "TS5SS": 104}
ACTIVE = [3, 69, 71, 85, 86]
"""SI order, 0-based: C3, O69, C71, N85, H86."""
ACTIVE_SYMBOLS = ["C", "O", "C", "N", "H"]
FORMING = [(3, 71)]
SMILES = {
    "M4": r"CC(C)(C)C[C@H]1CCC2=NN(c3ccccc3)/C(=C(O)\C=C\c3ccccc3)N21",
    "R2": "Cc1ccc(S(=O)(=O)Nc2ccccc2C(=O)/C=C/c2ccccc2)cc1",
}
UNCONFIRMED_FINDINGS = [Finding("known_mismatch_unconfirmed", "L2")]
"""Resolve R-1: the one finding of a case whose L2 is not confirmed."""


def _state(name: str) -> MolecularState:
    lines = resolve_case_file(CASE / "xyz" / f"{name}.xyz").read_text(encoding="utf-8")
    rows = [line.split() for line in lines.splitlines()[2:]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def _distance(state: MolecularState, i: int, j: int) -> float:
    return math.dist(state.coordinates[i], state.coordinates[j])


def _unconfirmed_copy(tmp_path: Path) -> Path:
    """A copy of the case with L2 unconfirmed, beside the files its relative paths name."""
    case = tmp_path / "tests" / "e2e" / "data" / "cases" / CASE.name
    shutil.copytree(CASE, case)
    pm = tmp_path / "docs" / "prd" / "v0.10.2" / "measurements" / "PM.json"
    pm.parent.mkdir(parents=True)
    shutil.copy(PM_JSON, pm)
    manifest = yaml.safe_load((case / "case.yaml").read_text(encoding="utf-8"))
    row = next(r for r in manifest["literature"] if r["id"] == "L2")
    row["confirmation"] = {"status": "unconfirmed"}
    (case / "case.yaml").write_text(
        yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    return case / "case.yaml"


@requires_nhc
def test_case_check_matches_the_committed_confirmation_state(tmp_path: Path) -> None:
    """R-1, R12: no finding with L2 confirmed; exactly L2 if its confirmation were absent."""
    assert check_case(CASE / "case.yaml") == []
    assert check_case(_unconfirmed_copy(tmp_path), readme=ROOT / "README.md") == (
        UNCONFIRMED_FINDINGS
    )


@pytest.mark.parametrize("name", sorted(PINNED_XYZ))
@requires_nhc
def test_structures_match_the_pins(name: str) -> None:
    """Each XYZ file is byte-equal to its pinned sha256, line 2 the structure id (L-5)."""
    path = resolve_case_file(CASE / "xyz" / f"{name}.xyz")
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == PINNED_XYZ[name]
    assert data.decode("ascii").splitlines()[1] == name
    assert data.endswith(b"\n")
    assert len(read_xyz(path).symbols) == ATOMS[name]


@requires_nhc
def test_the_transition_states_are_m4_then_r2() -> None:
    """One element order: M4's 58 atoms, then R2's 46."""
    expected = [*_state("M4").symbols, *_state("R2").symbols]
    assert list(_state("TS5RR").symbols) == expected
    assert list(_state("TS5SS").symbols) == expected


@requires_nhc
def test_the_manifest_names_si_order_for_every_index_list() -> None:
    """TS indices are SI 0-based."""
    spec = load_case(CASE / "case.yaml")
    assert [s.id for s in spec.structures] == ["M4", "R2", "TS5RR", "TS5SS"]
    for structure in spec.structures:
        assert structure.index_order == "si"
        if structure.role != "ts":
            continue
        assert structure.active_atoms == ACTIVE
        assert structure.forming_bonds == FORMING
        assert structure.breaking_bonds == []
        assert [_state(structure.id).symbols[i] for i in ACTIVE] == ACTIVE_SYMBOLS


@requires_nhc
def test_transcription_hashes_are_of_the_quote_bytes() -> None:
    """Both sha256 are of the quote's NFC UTF-8 bytes, recomputed here."""
    spec = load_case(CASE / "case.yaml")
    rows = [(r.source.quote, r.transcription) for r in spec.literature if r.transcription]
    rows += [(e.quote, e.transcription) for s in spec.structures for e in s.si_energies]
    assert len(rows) == 13
    for quote, transcription in rows:
        assert quote is not None
        digest = hashlib.sha256(unicodedata.normalize("NFC", quote).encode()).hexdigest()
        assert (transcription.sha256_a, transcription.sha256_b) == (digest, digest)


@requires_nhc
def test_the_literature_rows_follow_the_mission() -> None:
    """Values, classes, levels, standard states and the known mismatch."""
    spec = load_case(CASE / "case.yaml")
    assert {r.id: r.value for r in spec.literature} == {
        "L1": "4.6",
        "L2": "4.4",
        "L3rr": "6.9",
        "L3ss": "11.5",
        "C1": "4.6",
        "C2": "4.6",
        "L4": "5.3395",
        "L5": "4.3524",
        "L6": "7.1831",
        "L6p": "5.2888",
        "L7": "-11.8882",
        "L8": "94",
    }
    l2 = spec.literature_row("L2")
    assert (l2.check_status, l2.recomputed_value) == ("known_mismatch", "4.6")
    for row_id, checks in (("C1", "L1"), ("C2", "L2")):
        row = spec.literature_row(row_id)
        assert row.check_only_bool and row.checks_id == checks
    for row_id, state in (("L6", "1 atm"), ("L6p", "1 M")):
        row = spec.literature_row(row_id)
        assert (row.temperature_k, row.standard_state) == (298.15, state)
    derivation = spec.literature_row("L6p").derivation
    assert derivation is not None and derivation.delta_n == -1
    paper = "M06-2X-D3/6-311++G(2df,2pd)//M06-2X/6-31G(d,p), IEF-PCM(toluene)"
    si = "M06-2X/6-31G(d,p)/IEF-PCM(toluene)"
    for row in spec.literature:
        if row.id in ("L1", "L2", "L3rr", "L3ss", "C1", "C2"):
            assert row.level == paper
        elif row.id != "L8":
            assert row.level == si
            assert row.conformers == f"{si}, at the SI's TS5RR/TS5SS conformers"
        assert "gas" not in f"{row.level} {row.conformers}".lower()


@requires_nhc
def test_every_literature_row_is_confirmed_by_the_review_item() -> None:
    """R12: the person's early answer, item E1, on every row and nothing else."""
    spec = load_case(CASE / "case.yaml")
    assert len(spec.literature) == 12
    for row in spec.literature:
        confirmation = row.confirmation
        assert (
            confirmation.status,
            str(confirmation.confirmed_on),
            confirmation.confirmation_ref,
        ) == ("confirmed", "2026-12-05", "E1"), row.id


@pytest.mark.parametrize("name", ["uma", "uma.gate", "gfn2"])
@requires_nhc
def test_plan_binds_offline_with_seeds_only_and_two_reactants(name: str) -> None:
    """The three plans load and bind; each TS is measured against M4 and R2 once each."""
    plan = load_run_plan(CASE / "plans" / f"{name}.plan.yaml")
    bound = bind_plan(plan)
    assert plan.ensemble_options.seeds_only_bool
    assert plan.topology_policy == "gate"
    assert plan.selectivity_kind == "ee"
    assert [n.pathway for n in plan.graph.nodes if n.pathway] == ["rr", "ss"]
    assert sorted(bound.species) == ["M4", "R2"]
    for items in bound.species.values():
        assert items[0].spec.conformer_options.seeds_only_bool
        assert len(items[0].spec.seed_geometries) == 1
    assert sorted(bound.ts) == ["TS5RR", "TS5SS"]
    for node_id, ts in bound.ts.items():
        (template,) = ts.templates
        assert template.forming_window_angstrom is None
        assert list(template.spec.forming_bonds) == FORMING
        assert list(template.core_indices) == ACTIVE
        assert ts.reactant_node_ids == ("M4", "R2")
        assert dict(ts.reactant_key) == {SMILES["M4"]: 1, SMILES["R2"]: 1}
        # only the gate plan declares the proton move (RT-01: never in case.yaml)
        assert list(template.spec.allowed_h_moves) == ([(86, 69, 85)] if name == "uma.gate" else [])
        assert template.spec.breaking_bonds == ()
        state = _state(node_id)
        assert list(template.spec.start.symbols) == list(state.symbols)
        assert template.spec.start.coordinates == state.coordinates
    levels = [level.id for level in plan.levels]
    if name in ("uma", "uma.gate"):
        assert levels == ["uma", "gfn2_alpb_toluene"]
        assert [(r.level_id, r.kind) for r in plan.refine_levels] == [
            ("gfn2_alpb_toluene", "single_point")
        ]
    else:
        assert levels == ["gfn2"]


@pytest.mark.parametrize("name", ["uma", "gfn2"])
@pytest.mark.parametrize("node_id", ["M4", "R2"])
@requires_nhc
def test_a_seeds_only_pool_is_exactly_the_seed(name: str, node_id: str) -> None:
    """No embedding runs for either reactant."""
    bound = bind_plan(load_run_plan(CASE / "plans" / f"{name}.plan.yaml"))
    spec = bound.species[node_id][0].spec
    pool = generate(
        spec.smiles,
        charge=spec.charge,
        spin_multiplicity=spec.spin_multiplicity,
        options=spec.conformer_options,
        seed_geometries=spec.seed_geometries,
    )
    assert [member.origin for member in pool.members] == ["seed"]
    assert pool.failure_counts == {}


@pytest.mark.parametrize("node_id", ["M4", "R2"])
@requires_nhc
def test_m1_smiles_and_minimum_templates(node_id: str) -> None:
    """M1: a neutral one-component SMILES; the template is the SI geometry in AddHs order."""
    plan = load_run_plan(CASE / "plans" / "uma.plan.yaml")
    binding = next(b for b in plan.species if b.node_id == node_id)
    assert binding.smiles == SMILES[node_id]
    assert (
        load_case(CASE / "case.yaml").structures[("M4", "R2").index(node_id)].smiles
        == (SMILES[node_id])
    )
    (seed,) = binding.seed_geometries
    state = _state(node_id)
    assert seed.coordinates == state.coordinates
    node = next(n for n in plan.graph.nodes if n.id == node_id)
    template = node.templates[0].components[0].state
    reordered = smiles_ordered(seed, binding.smiles)
    assert template.symbols == reordered.symbols
    assert template.coordinates == reordered.coordinates
    molecule = Chem.AddHs(Chem.MolFromSmiles(binding.smiles))
    assert len(Chem.GetMolFrags(molecule)) == 1
    assert not [a for a in molecule.GetAtoms() if a.GetFormalCharge()]
    bonds = sorted(
        tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in molecule.GetBonds()
    )
    assert perceive_bonds(template) == bonds


@pytest.mark.parametrize(("name", "on", "off"), [("TS5RR", 69, 85), ("TS5SS", 85, 69)])
@requires_nhc
def test_m1_the_proton_of_each_printed_transition_state(name: str, on: int, off: int) -> None:
    """H86 is on O69 in TS5RR and on N85 in TS5SS."""
    bonds = perceive_bonds(_state(name))
    assert tuple(sorted((86, on))) in bonds
    assert tuple(sorted((86, off))) not in bonds


UMA_TS5RR = "v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5RR.t1.uma.m0.xyz"
UMA_TS5RR_SHA256 = "69cb487037a2c7e21719b3f33846b08be59b065da1d78d98721054c1e0b30d7c"
"""The UMA TS5RR geometry of v0.10.2 is derived from the SI, so it is not in the repository: it is
read from ``$ETA_RXNCAT_SI_DIR/<case>/local-fixtures/<path under tests/fixtures/>``."""
needs_uma_ts5rr = local_fixture_mark(CASE, UMA_TS5RR, UMA_TS5RR_SHA256)


def _fixture_state(name: str) -> MolecularState:
    assert name == "TS5RR.t1.uma.m0.xyz"
    path = local_fixture(CASE, UMA_TS5RR, UMA_TS5RR_SHA256)
    assert path is not None
    rows = [line.split() for line in path.read_text().splitlines()[2:]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def _gate_verdict(plan_name: str, node: str, found: MolecularState):  # type: ignore[no-untyped-def]
    """The identity verdict of ``found`` against the SI ``node``, with the plan's own request."""
    bound = bind_plan(load_run_plan(CASE / "plans" / plan_name)).ts[node].templates[0]
    request = bound.spec
    pairs = sorted(request.forming_bonds)
    return identity_verdict(
        request.start,
        found,
        pairs,
        {a for p in pairs for a in p} | set(request.start.active_atom_indices),
        forming_max=forming_distance_bounds(request.start.symbols, pairs, TSRecipe_options()),
        breaking=request.breaking_bonds,
        allowed_h_moves=request.allowed_h_moves,
    )


def TSRecipe_options():  # type: ignore[no-untyped-def]  # noqa: N802
    """The validator's default options, as a plan without a window uses them."""
    from eta_rxncat.core import TSValidationOptions

    return TSValidationOptions()


@requires_nhc
@needs_uma_ts5rr
def test_the_gate_plan_passes_the_ts5rr_uma_geometry_with_the_allowed_h_move() -> None:
    """T1: UMA's TS5RR holds H86 on N85 where the SI has it on O69, and the declared move passes."""
    found = _fixture_state("TS5RR.t1.uma.m0.xyz")
    si = _state("TS5RR")
    assert tuple(sorted((86, 69))) in perceive_bonds(si)  # the SI: H86 on O69
    assert tuple(sorted((86, 85))) in perceive_bonds(found)  # the UMA geometry: on N85
    verdict = _gate_verdict("uma.gate.plan.yaml", "TS5RR", found)
    assert verdict.passed, verdict.reason
    assert verdict.h_move == ((86, 69, 85),)


@requires_nhc
@needs_uma_ts5rr
def test_the_shipped_plan_without_the_declaration_fails_the_same_geometry() -> None:
    """The shipped plan declares no move, so it refuses the same structure."""
    found = _fixture_state("TS5RR.t1.uma.m0.xyz")
    verdict = _gate_verdict("uma.plan.yaml", "TS5RR", found)
    assert not verdict.passed


@requires_nhc
def test_k1_is_the_sign_gate_of_the_pm_record_and_has_no_window() -> None:
    """The one gate: sign, on the PM record's two values, both with L4's sign."""
    spec = load_case(CASE / "case.yaml")
    record = json.loads(PM_JSON.read_bytes())
    gated = {c.id: c for c in spec.comparisons if c.gate is not None}
    assert list(gated) == ["K1", "K1e"]  # v0.10.4 slice 05: K1e mirrors K1 on uma-ens
    assert gated["K1e"].gate == gated["K1"].gate
    k1 = gated["K1"]
    gate = k1.gate
    assert gate is not None and gate.basis is not None
    assert (gate.kind, gate.window_kcal_mol, gate.margin_kcal_mol) == ("sign", None, None)
    assert (CASE / gate.basis.path).resolve() == PM_JSON
    assert gate.basis.sha256 == hashlib.sha256(PM_JSON.read_bytes()).hexdigest()
    assert k1.literature_id == "L4"
    assert record["values_kcal_mol"]["K1"] == pytest.approx([0.487, 3.548], abs=1e-3)
    assert record["windows_kcal_mol"] == {}
    assert [(c.id, c.plan, c.literature_id) for c in spec.comparisons] == [
        ("K1", "uma-gate", "L4"),
        ("K3", "uma-gate", "L6p"),
        ("K4", "uma-gate", "L4"),
        ("K1g", "gfn2", "L4"),
        ("K3g", "gfn2", "L6p"),
        ("K1e", "uma-ens", "L4"),
    ]


@requires_nhc
def test_the_pm_record_names_its_runner_and_measures_the_committed_geometries() -> None:
    """PM2 is the standalone P-RFO; PM1 distances are the pins'; the record has no home path."""
    record = json.loads(PM_JSON.read_bytes())
    assert record["pm2_label"] == "standalone P-RFO (precompute runner, eta `e946532`)"
    assert "full_pipeline_kcal_mol" not in record
    assert record["eta_git_sha"].startswith("e946532")
    assert "/home/" not in PM_JSON.read_text(encoding="utf-8")
    measured = record["distances_si0_angstrom"]["at_si_geometries"]
    assert sorted(measured) == ["TS5RR", "TS5SS"]
    for name, values in measured.items():
        state = _state(name)
        for label, value in values.items():
            i, j = (int(part) for part in re.findall(r"\d+", label))
            assert _distance(state, i, j) == pytest.approx(value, abs=1e-4)
    assert record["relaxation_dE_kcal_mol"] == pytest.approx(
        {"TS5RR": -8.906, "TS5SS": -4.441}, abs=1e-3
    )
    projection = record["pm1_at_si_geometries"]["projection"]
    assert projection["ddE_ss_vs_rr_kcal_mol"] == pytest.approx(-1.061, abs=1e-3)


@requires_nhc
def test_the_derived_values_are_the_printed_energies() -> None:
    """L4 and L6 recomputed here, independently of ``case check``."""
    spec = load_case(CASE / "case.yaml")
    g = {e.id: float(e.value_hartree) for s in spec.structures for e in s.si_energies}
    l4 = (g["TS5SS.g_opt"] - g["TS5RR.g_opt"]) * HARTREE_KCAL_MOL
    l6 = (g["TS5RR.g_opt"] - g["M4.g_opt"] - g["R2.g_opt"]) * HARTREE_KCAL_MOL
    assert f"{l4:.4f}" == spec.literature_row("L4").value
    assert f"{l6:.4f}" == spec.literature_row("L6").value


@requires_nhc
def test_the_tutorial_and_sources_numbers_come_from_the_records() -> None:
    """SR-4: every measured number the two documents state is the record's."""
    record = json.loads(PM_JSON.read_bytes())
    spec = load_case(CASE / "case.yaml")
    projection = record["pm1_at_si_geometries"]["projection"]
    pm1 = record["pm1_at_si_geometries"]["structures"]
    distances = record["distances_si0_angstrom"]
    relaxation = record["relaxation_dE_kcal_mol"]
    shared = [
        f"{-relaxation['TS5RR']:.2f}",
        f"{-relaxation['TS5SS']:.2f}",
        f"{projection['ddE_ss_vs_rr_kcal_mol']:.2f}",
        f"{pm1['TS5RR']['max_force_hartree_per_bohr']:.3f}",
        f"{pm1['TS5SS']['max_force_hartree_per_bohr']:.3f}",
        f"{record['values_kcal_mol']['K1'][0]:+.2f}",
        f"{record['values_kcal_mol']['K1'][1]:+.2f}",
        f"{distances['at_pm2_final']['TS5RR']['O69-H86']:.3f}",
        f"{distances['at_pm2_final']['TS5RR']['N85-H86']:.3f}",
        f"{distances['at_si_geometries']['TS5RR']['O69-H86']:.3f}",
        f"{distances['at_si_geometries']['TS5SS']['N85-H86']:.3f}",
    ]
    tutorial = [
        *shared,
        *(f"{float(spec.literature_row(i).value):.2f}" for i in ("L4", "L5", "L6", "L6p", "L7")),
        f"{projection['dE_dagger_kcal_mol']:.2f}",
    ]
    for path, numbers in ((TUTORIAL, tutorial), (CASE / "SOURCES.md", shared)):
        text = path.read_text(encoding="utf-8")
        missing = [n for n in numbers if n not in text]
        assert not missing, f"{path.name}: {missing}"


@pytest.mark.parametrize("path", [TUTORIAL, CASE / "SOURCES.md", CASE / "case.yaml"])
def test_no_document_claims_agreement_in_sign_or_with_experiment(path: Path) -> None:
    """Red team H-1 and R9: the forbidden wordings."""
    text = " ".join(path.read_text(encoding="utf-8").lower().split())
    for phrase in (
        "uma reproduces the paper",
        "as the paper does",
        "close to",
        "the full pipeline",
        ".pdf",
    ):
        assert phrase not in text, phrase


@requires_nhc
def test_the_tutorial_cites_every_paper() -> None:
    """SR-6: the case's DOIs, the method papers and Grimme 2012."""
    text = TUTORIAL.read_text(encoding="utf-8")
    spec = load_case(CASE / "case.yaml")
    for doi in [
        *(c.doi for c in spec.citations),
        "10.52202/085713-4310",  # UMA
        "10.1021/acs.jctc.8b01176",  # GFN2-xTB
        "10.1021/acs.jctc.1c00471",  # ALPB
        "10.1002/chem.201200497",  # Grimme 2012
    ]:
        assert doi in text, doi
    assert "arxiv.org/abs/2505.08762" in text.lower()  # OMol25
    assert (CASE / spec.tutorial).resolve() == TUTORIAL
