"""The Ir hydrogenation case, offline (v0.10.6 slice 03).

Faiges, Borràs, Pastor, Pàmies, Besora and Diéguez, Organometallics 2021, 40, 3424, DOI
10.1021/acs.organomet.1c00450. Its structures are not in the repository: the tests that read one
need ``ETA_RXNCAT_SI_DIR`` and skip without it (ADR-0099). The plan holds all four transition
states; L1_R starts from the paper's geometry with one hydrogen moved by a fixed rule (ADR-0110). V1
(L2_R minus L2_S) is the only gate; V2 and V3 are rows without one. No ΔG is compared; every
free energy eta reports is quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18, 9955,
DOI 10.1002/chem.201200497).
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from eta_rxncat.casestudy import CaseSpec, check_case, load_case
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.casestudy.si import resolve_case_file
from eta_rxncat.conformers import forming_bond_configuration
from eta_rxncat.core import MolecularState
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from si_data import local_fixture, local_fixture_mark, requires_ir  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "core"))

from test_ts_windows import IR_C_H_ANGSTROM  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "tests" / "e2e" / "data" / "cases" / "ir-ps-hydrogenation-faiges2021"
TUTORIAL = ROOT / "docs" / "tutorials" / "ir-ps-hydrogenation-faiges2021.md"
LABEL = "measured on 12-13, before this plan existed. the shipped plan runs it again"
TS_IDS = ["L2_S", "L2_R", "L1_S", "L1_R"]
LOCAL_FIXTURES = {
    "L1_R/start.xyz": "98963167b0536e71b00e653653acaa077d4aa8e1fd0c8bdd63d8f3ed40c4a54d",
    "L1_R/saddle.xyz": "fa84c612f650913c964357640065b3bf8f5359d7a654996cb2912345dd7cab2a",
}
"""Eta's two L1_R geometries: adapted from the paper's, so outside the repository."""

PINNED_XYZ = {
    "L2_S": "5a54dcab4f4075eae8341942b71da858c9139cb462ac1e023354f3e884182b06",
    "L2_R": "d0a424a5b564efc04b18381f098aeae45d31f63f463f05785b0c633a0ade9a51",
    "L1_S": "ff13bba2869fa0219e28afd68dc7c92803b7352bf1b0a388f363b9a01ce52f2d",
    "L1_R": "a6120933ddf0627fc2a11be33c21e74aef9e3296d83e5770be27d6d9c7999ef3",
}
SI_ENERGIES = {
    "L2_S": -3318.44791578,
    "L2_R": -3318.44114612,
    "L1_S": -3318.43427745,
    "L1_R": -3318.43623051,
}
CORES = {
    "L2_S": [48, 49, 50, 51, 90, 95, 96],
    "L2_R": [48, 49, 50, 51, 90, 95, 96],
    "L1_S": [92, 93, 94, 95, 96, 97, 98],
    "L1_R": [92, 93, 94, 95, 96, 97, 126],
}


def _xyz(path: Path) -> tuple[list[str], np.ndarray]:
    rows = [line.split() for line in path.read_text(encoding="utf-8").splitlines()[2:] if line]
    return [r[0] for r in rows], np.array([[float(v) for v in r[1:4]] for r in rows])


def _manifest() -> CaseSpec:
    """``case.yaml`` alone, validated without opening a structure."""
    return CaseSpec.model_validate(yaml.safe_load((CASE / "case.yaml").read_text(encoding="utf-8")))


def _json(name: str) -> dict:  # type: ignore[type-arg]
    return json.loads((CASE / "measurements" / name).read_bytes())


def _kcal(energies: dict[str, float], first: str, second: str) -> float:
    return (energies[second] - energies[first]) * HARTREE_KCAL_MOL


@requires_ir
def test_case_check_passes() -> None:
    """``case check`` finds nothing on the case."""
    assert check_case(CASE / "case.yaml") == []


@requires_ir
@pytest.mark.parametrize("name", sorted(PINNED_XYZ))
def test_structures_match_the_pins_and_the_printed_energies(name: str) -> None:
    """Each file's bytes, its +1 singlet formula, and the header's energy."""
    data = resolve_case_file(CASE / "xyz" / f"{name}.xyz").read_bytes()
    assert hashlib.sha256(data).hexdigest() == PINNED_XYZ[name]
    assert b"\r" not in data
    assert f"E= {SI_ENERGIES[name]:.8f} hartree" in data.decode("utf-8").splitlines()[1]
    (structure,) = [s for s in load_case(CASE / "case.yaml").structures if s.id == name]
    assert (structure.formula, structure.charge, structure.multiplicity) == ("C56H65IrO4PS", 1, 1)
    (energy,) = structure.si_energies
    assert float(energy.value_hartree or "nan") == SI_ENERGIES[name]


def _bonds(state: MolecularState) -> list[tuple[int, int]]:
    return [(i, j) for i, j, *_ in perceive_bonds(state)]


def _core_by_rule(
    state: MolecularState, forming: tuple[int, int], breaking: tuple[int, int]
) -> list[int]:
    """Ir, the moving H, every H bonded to Ir, the receiving C and the olefin's other Ir carbon."""
    symbols = state.symbols
    bonded: dict[int, set[int]] = {i: set() for i in range(len(symbols))}
    for i, j in _bonds(state):
        bonded[i].add(j)
        bonded[j].add(i)
    (moving,) = set(forming) & set(breaking)
    (ir,) = set(breaking) - {moving}
    (carbon,) = set(forming) - {moving}
    assert (symbols[ir], symbols[moving], symbols[carbon]) == ("Ir", "H", "C")
    hydrides = {i for i in bonded[ir] if symbols[i] == "H"}
    (other,) = {i for i in bonded[ir] & bonded[carbon] if symbols[i] == "C"}
    return sorted({ir, moving, carbon, other} | hydrides)


def _si_state(name: str) -> MolecularState:
    symbols, x = _xyz(resolve_case_file(CASE / "xyz" / f"{name}.xyz"))
    return MolecularState(symbols=symbols, coordinates=x.tolist(), charge=1, spin_multiplicity=1)


@requires_ir
@pytest.mark.parametrize("name", sorted(CORES))
def test_the_core_follows_the_written_rule(name: str) -> None:
    """The written core rule, on each of the paper's structures."""
    (structure,) = [s for s in load_case(CASE / "case.yaml").structures if s.id == name]
    assert structure.forming_bonds is not None and structure.breaking_bonds is not None
    ((forming,), (breaking,)) = (structure.forming_bonds, structure.breaking_bonds)
    core = _core_by_rule(_si_state(name), tuple(forming), tuple(breaking))
    assert core == CORES[name] == structure.active_atoms


def _graph_l1_r() -> MolecularState:
    """The plan graph's L1_R: the rule-made start."""
    plan = load_plan(CASE, load_case(CASE / "case.yaml").plan("uma"))
    (node,) = [n for n in plan.graph.nodes if n.id == "L1_R"]
    return node.templates[0].components[0].state


@requires_ir
def test_the_start_of_l1_r_moves_one_hydrogen_to_1p40() -> None:
    """Every atom but 97 is the paper's to 6 decimals; the new C-H is 1.40 A."""
    start, paper = _graph_l1_r(), _si_state("L1_R")
    assert list(start.symbols) == list(paper.symbols)
    x, y = np.array(start.coordinates), np.array(paper.coordinates)
    differs = [i for i in range(len(x)) if np.any(np.round(x[i], 6) != np.round(y[i], 6))]
    assert differs == [97]
    assert abs(float(np.linalg.norm(x[97] - x[96])) - 1.40) <= 1e-5


@requires_ir
def test_the_start_of_l1_r_keeps_the_bonds_and_the_face() -> None:
    """The same perceived bonds and the same face as the paper's geometry."""
    start, paper = _graph_l1_r(), _si_state("L1_R")
    bonds, paper_bonds = set(_bonds(start)), set(_bonds(paper))
    assert len(bonds ^ paper_bonds) == 0
    faces = [
        forming_bond_configuration(state, [(96, 97)], sorted(paper_bonds), [(92, 97)])
        for state in (start, paper)
    ]
    assert faces[0] == faces[1]


@requires_ir
def test_the_core_rule_on_the_start_of_l1_r_gives_the_plans_core() -> None:
    """The seven atoms of the plan."""
    plan = load_plan(CASE, load_case(CASE / "case.yaml").plan("uma"))
    (binding,) = [b for b in plan.ts if b.node_id == "L1_R"]
    core = _core_by_rule(_graph_l1_r(), (96, 97), (92, 97))
    assert core == CORES["L1_R"] == sorted(binding.templates[0].constrained_core)


@requires_ir
def test_the_committed_c_h_distances_are_the_structures() -> None:
    """The four numbers the forming-window containment test reads (ADR-0111), to 0.0001 A."""
    structures = {s.id: s for s in load_case(CASE / "case.yaml").structures}
    assert sorted(IR_C_H_ANGSTROM) == sorted(CORES)
    for name, committed in IR_C_H_ANGSTROM.items():
        symbols, x = _xyz(resolve_case_file(CASE / "xyz" / f"{name}.xyz"))
        forming = structures[name].forming_bonds
        assert forming is not None
        ((i, j),) = forming
        assert sorted((symbols[i], symbols[j])) == ["C", "H"], name
        assert float(np.linalg.norm(x[i] - x[j])) == pytest.approx(committed, abs=1e-4), name


def test_the_derived_values_are_the_si_energies_differences() -> None:
    """V1, V2 and V3, derived by us from the printed energies; only V1 is confirmed."""
    v1 = _kcal(SI_ENERGIES, "L2_S", "L2_R")
    v2 = _kcal(SI_ENERGIES, "L1_S", "L1_R")
    rows = {row.id: row for row in _manifest().literature}
    assert sorted(rows) == ["V1", "V2", "V3"]
    for row_id, computed in (("V1", v1), ("V2", v2), ("V3", v1 - v2)):
        assert float(rows[row_id].value) == pytest.approx(computed, abs=5e-4)
    assert (rows["V1"].value, rows["V2"].value, rows["V3"].value) == ("4.248", "-1.226", "5.474")
    confirmation = rows["V1"].confirmation
    assert (confirmation.status, confirmation.confirmation_ref) == ("confirmed", "Q-L3")
    assert [rows[i].confirmation.status for i in ("V2", "V3")] == ["unconfirmed", "unconfirmed"]


def test_the_six_uma_values_recompute_from_the_stored_energies() -> None:
    """V1, V2 and V3 at the paper's geometries and relaxed, to 0.001 kcal/mol."""
    table = _json("L1_R.json")["8_v2_and_v3"]
    energies = table["electronic_energies_hartree"]
    expected = {
        "uma_at_paper_geometry": ("at_paper_geometry", 3.567, -1.399, 4.966),
        "uma_relaxed": ("relaxed", 3.492, -0.788, 4.280),
    }
    for key, (where, v1, v2, v3) in expected.items():
        computed_v1 = _kcal(energies[where], "L2_S", "L2_R")
        computed_v2 = _kcal(energies[where], "L1_S", "L1_R")
        assert computed_v1 == pytest.approx(v1, abs=1e-3)
        assert computed_v2 == pytest.approx(v2, abs=1e-3)
        assert computed_v1 - computed_v2 == pytest.approx(v3, abs=1e-3)
        assert (table["v1_used_for_v3"][key], table[key]["V2"], table[key]["V3"]) == (v1, v2, v3)


def test_the_record_calls_v2_and_v3_derived() -> None:
    """The first column is ours, from the SI's electronic energies; no key says "paper"."""
    table = _json("L1_R.json")["8_v2_and_v3"]
    rows = {row.id: row for row in _manifest().literature}
    assert "paper" not in table
    assert table["derived_from_si_electronic_energies"] == {
        key: float(rows[key].value) for key in ("V2", "V3")
    }


@pytest.mark.parametrize("path", [TUTORIAL, CASE / "SOURCES.md"], ids=lambda p: p.name)
def test_the_public_text_gives_the_papers_final_figures(path: Path) -> None:
    """Article Table 1's ΔΔG‡ for L1 and L2, the olefin's substitution, and no reversal."""
    text = path.read_text(encoding="utf-8")
    cells = [
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith("|")
    ]
    assert ["ΔΔE‡ or ΔΔG‡, R − S, kcal/mol", "L1", "L2", "Whose number"] in cells
    (row,) = [c for c in cells if "Table 1" in c[0]]
    assert row[1:] == ["0.1", "0.9", "Reported"]
    flat = " ".join(text.split()).lower()
    assert "trisubstituted" in flat
    assert "tetrasubstituted" not in flat and "opposite hands" not in flat


def test_v1_is_the_only_comparison_and_the_gate() -> None:
    """Three rows; the window [2.4, 4.6], margin 1.0, on V1 alone."""
    spec = _manifest()
    rows = {c.id: c for c in spec.comparisons}
    assert [c.id for c in spec.comparisons] == ["V1", "V2", "V3"]
    expected = {
        "V1": (["L2_S"], ["L2_R"]),
        "V2": (["L1_S"], ["L1_R"]),
        "V3": (["L2_S", "L1_R"], ["L2_R", "L1_S"]),
    }
    for row_id, row in rows.items():
        selector = row.selector
        assert selector.kind == "node_difference"
        assert (row.literature_id, row.plan) == (row_id, "uma")
        assert (selector.from_node_ids, selector.to_node_ids) == expected[row_id]
        assert (selector.level_id, selector.energy) == ("uma", "e")
    assert rows["V2"].gate is None and rows["V3"].gate is None
    gate = rows["V1"].gate
    assert gate is not None and gate.kind == "window"
    assert (gate.window_kcal_mol, gate.margin_kcal_mol) == ((2.4, 4.6), 1.0)
    basis = _json("V1.json")
    energies = basis["electronic_energies_hartree"]
    values = [_kcal(energies[where], "L2_S", "L2_R") for where in ("at_paper_geometry", "relaxed")]
    assert basis["values_kcal_mol"]["V1"] == [round(v, 3) for v in values] == [3.567, 3.492]


@requires_ir
def test_the_plan_holds_l1_r_and_v2_and_v3_name_it() -> None:
    """One plan of four transition states, L1_R last."""
    spec = load_case(CASE / "case.yaml")
    assert [plan.id for plan in spec.plans] == ["uma"]
    plan = load_plan(CASE, spec.plan("uma"))
    assert [node.id for node in plan.graph.nodes] == TS_IDS
    assert [binding.node_id for binding in plan.ts] == TS_IDS
    naming = [c.id for c in spec.comparisons if "L1_R" in json.dumps(c.model_dump(mode="json"))]
    assert naming == ["V2", "V3"]


@requires_ir
def test_the_plan_binds_charged_seeds_only_with_the_check_values() -> None:
    """Charge +1, no reactants, the check values on each TS, the GFN2 level a single point."""
    plan = load_plan(CASE, load_case(CASE / "case.yaml").plan("uma"))
    bound = bind_plan(plan)
    assert sorted(bound.ts) == sorted(TS_IDS)
    for binding in plan.ts:
        (template,) = binding.templates
        assert binding.reactant_node_ids == [] and template.expected_face is None
        assert (template.min_forming_stretch_overlap, template.min_bond_motion_score) == (
            0.40 if binding.node_id == "L1_R" else 0.45,
            0.15,
        )
    assert {t.spec.start.charge for ts in bound.ts.values() for t in ts.templates} == {1}
    assert plan.ensemble_options.seeds_only_bool and plan.opt_level_ids == ["uma"]
    assert [(r.level_id, r.kind) for r in plan.refine_levels] == [
        ("gfn2_alpb_ch2cl2", "single_point")
    ]


@requires_ir
@pytest.mark.parametrize(
    ("change", "code"),
    [
        ("sampled", "charged_ts_sampling_not_supported_v0105"),
        ("triplet", "open_shell_run_not_supported_v0105"),
    ],
)
def test_a_sampled_or_triplet_plan_is_refused(change: str, code: str) -> None:
    """The two refusals the tutorial names."""
    plan = load_plan(CASE, load_case(CASE / "case.yaml").plan("uma"))
    data = plan.model_dump(mode="json")
    if change == "sampled":
        data["ensemble_options"] = {"seeds_only_bool": False}
    else:
        for node in data["graph"]["nodes"]:
            for template in node["templates"]:
                for component in template["components"]:
                    component["state"]["spin_multiplicity"] = 3
    with pytest.raises(PlanBindingError, match=code):
        bind_plan(type(plan).model_validate(data))


def _measured(name: str) -> list[dict[str, float]]:
    """Every counted measurement of ``name``: one imaginary mode, below -50 cm-1."""
    found = [
        {
            "overlap": row["signed_overlap"],
            "forming": row["bond_score_c_h_forming"],
            "breaking": row["bond_score_ir_h_breaking"],
        }
        for row in _json("check_values.json")[name]
        if row["n_imaginary"] == 1 and row["imaginary_frequencies_cm1"][0] < -50
    ]
    if name == "L1_R":
        rows = {(r["group"], r["item"]): r["value"] for r in _json("L1_R/start_check.json")["rows"]}
        assert rows["counts", "imaginary modes"] == 1 and rows["counts", "frequency, cm-1"] < -50
        found.append(
            {
                "overlap": rows["value", "signed overlap"],
                "forming": rows["value", "score forming"],
                "breaking": rows["value", "score breaking"],
            }
        )
    return found


@pytest.mark.parametrize("name", TS_IDS)
def test_each_check_value_is_0p05_under_the_lowest_counted_measurement(name: str) -> None:
    """Both limits, read from the plan file, against the measured modes (ADR-0110)."""
    plan = yaml.safe_load((CASE / "plans" / "uma.plan.yaml").read_text(encoding="utf-8"))
    (binding,) = [b for b in plan["ts"] if b["node_id"] == name]
    (template,) = binding["templates"]
    measured = _measured(name)
    assert measured
    assert template["min_forming_stretch_overlap"] <= min(m["overlap"] for m in measured) - 0.05
    lowest_score = min(min(m["forming"], m["breaking"]) for m in measured)
    assert template["min_bond_motion_score"] <= lowest_score - 0.05


def test_l1_rs_12_13_measurement_is_the_verdicts() -> None:
    """``check_values.json`` and ``verdict.json`` agree to 1e-4."""
    motion = _json("L1_R/verdict.json")["member"]["bond_motion"]
    scores = {bond["kind"]: bond["score"] for bond in motion["bonds"]}
    (row,) = [r for r in _json("check_values.json")["L1_R"] if r["counted"]]
    assert row["signed_overlap"] == pytest.approx(motion["signed_overlap"], abs=1e-4)
    assert row["bond_score_c_h_forming"] == pytest.approx(scores["forming"], abs=1e-4)
    assert row["bond_score_ir_h_breaking"] == pytest.approx(scores["breaking"], abs=1e-4)


def test_the_l1_r_saddle_also_meets_attempt_1s_limits() -> None:
    """History: C-H, Ir-H and H-H within 0.15 A of the paper's; every other mode at most 0.42.

    "0.42 at most" was attempt 1's limit and is no rule now (ADR-0110).
    """
    verdict = _json("L1_R/verdict.json")
    for bond in ("CH", "IrH", "HH"):
        assert abs(verdict["distances"][bond] - verdict["distances_SI"][bond]) <= 0.15
    assert verdict["member"]["bond_motion"]["max_non_reaction_signed_overlap"] <= 0.42


def test_the_record_holds_the_eight_points_and_traces_to_its_files() -> None:
    """Eight points; the two committed raw files are the ones its sha256 list names."""
    record = _json("L1_R.json")
    assert [key.split("_")[0] for key in record] == [str(n) for n in range(1, 9)]
    sources = record["1_what_it_is"]["source_sha256"]
    for name in ("scan.json", "verdict.json"):
        data = (CASE / "measurements" / "L1_R" / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == sources[f"L1_R/{name}"]
    for name, pin in LOCAL_FIXTURES.items():
        assert sources[name] == pin
    assert sources["xyz/L1_R.xyz"] == PINNED_XYZ["L1_R"]
    assert _json("L1_R/verdict.json")["result"] == "PASS"


@pytest.mark.parametrize(
    "name",
    [
        pytest.param(name, marks=local_fixture_mark(CASE, name, pin))
        for name, pin in LOCAL_FIXTURES.items()
    ],
)
def test_the_records_geometry_files_are_the_ones_it_names(name: str) -> None:
    """``start.xyz`` and ``saddle.xyz``, outside the repository: only we have them."""
    assert local_fixture(CASE, name, LOCAL_FIXTURES[name]) is not None


def test_point_5_lists_the_scan_points_that_are_not_counted() -> None:
    """Ten points with one imaginary mode and two with none, each with two sha256s."""
    modes = _json("L1_R.json")["5_modes_recorded_not_counted"]["modes"]
    scan = [m for m in modes if "sweep" in m]
    one = [m for m in scan if m["n_imaginary"] == 1]
    assert (len(scan), len(one)) == (12, 10)
    for point in scan:
        for key in ("hessian_npy_sha256", "geometry_npy_sha256"):
            assert len(point[key]) == 64
        assert point["reason_not_counted"]


def test_the_compare_step_warns_about_all_three_derived_values() -> None:
    """The paper's own figure, or its absence, beside each row id."""
    text = TUTORIAL.read_text(encoding="utf-8")
    step = text[text.index("## 4. Compare") : text.index("## 5. Build")]
    rows = {
        cells[0]: cells[-1]
        for line in step.splitlines()
        if line.startswith("| `V")
        for cells in [[c.strip() for c in line.strip("|").split("|")]]
    }
    assert rows == {
        "`V1`": "0.9",
        "`V2`": "0.1, the **opposite sign**",
        "`V3`": "no counterpart",
    }


def test_the_record_and_the_tutorial_carry_the_label_and_the_cites() -> None:
    """L1_R, V2 and V3 are labelled; the paper is cited; V1 is not called selectivity."""
    record = (CASE / "measurements" / "L1_R.json").read_text(encoding="utf-8")
    tutorial = TUTORIAL.read_text(encoding="utf-8")
    sources = (CASE / "SOURCES.md").read_text(encoding="utf-8")
    assert LABEL in record.lower()
    assert LABEL in " ".join(tutorial.split()).lower()
    for start, end in (("### The ligand effect", "## Before you start"), ("## L1_R:", "## What")):
        section = tutorial[tutorial.index(start) :]
        assert LABEL in " ".join(section[: section.index(end)].split()).lower()
    verdict = _json("L1_R/verdict.json")
    result = json.loads(record)["3_attempt_2"]["result"]
    assert result["imaginary_frequency_cm1"] == round(verdict["freq_cm1"], 1)
    for text in (tutorial, sources):
        assert "10.1021/acs.organomet.1c00450" in text
        assert "enantioselectivity" not in text
    quoted = "only negative or imaginary frequencies are of importance here positive ones are not"
    assert quoted in record
    assert quoted in " ".join(tutorial.split())
    manifest = yaml.safe_load((CASE / "case.yaml").read_text(encoding="utf-8"))
    assert manifest["family"] == "rh_ir"
