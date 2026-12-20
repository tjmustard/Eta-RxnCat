"""The CPA 2-aza-Cope case data (v0.10.1 slice 04, R10-R13), checked offline with no engine.

Literature: Falcone, Grayson, Org. Biomol. Chem. 2021, 19, 3656 (DOI 10.1039/d0ob02458a); free
energies are the quasi-RRHO values of Grimme, Chem. Eur. J. 2012, 18, 9955 (DOI
10.1002/chem.201200497). Atom indices here are SI order, 0-based, unless a name says otherwise.

The four structures and the graph are supporting information, not in the repository (v0.10.7).
A test that reads one skips without ``ETA_RXNCAT_SI_DIR``; the rest read ``case.yaml`` alone or
the graph skeleton's elements and run everywhere.
"""

import hashlib
import json
import math
import sys
import unicodedata
from pathlib import Path
from typing import Any

import pytest
import yaml
from rdkit import Chem
from si_data import requires_cpa

from eta_rxncat.casestudy.check import check_case
from eta_rxncat.casestudy.models import CaseSpec, read_xyz
from eta_rxncat.casestudy.si import resolve_case_file
from eta_rxncat.conformers.generate import generate
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan, smiles_ordered

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "tests" / "e2e" / "data" / "cases" / "cpa-aza-cope-falcone2021"
PM_JSON = ROOT / "docs" / "prd" / "v0.10.1" / "measurements" / "PM.json"

sys.path.insert(0, str(ROOT / "tests" / "e2e"))

import derive_case_pm  # noqa: E402

PINNED_XYZ = {
    "A-1": "2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507",
    "TS-1-major": "6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c",
    "TS-1-minor": "23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21",
    "B-1": "2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2",
}
ACTIVE = [0, 1, 2, 5, 7, 10, 13, 31]
"""SI order, 0-based: C0, C1, C2, C5 (the chair), N7, C10, H13, O31."""
ACTIVE_SYMBOLS = ["C", "C", "C", "C", "N", "C", "H", "O"]
FORMING = [(5, 10)]
WINDOW = (1.55, 2.55)
"""The person's Q-V1 answer: the per-TS forming window (angstrom) of C5-C10."""


def _xyz(name: str) -> Path:
    """The structure file: supporting information, read from ``ETA_RXNCAT_SI_DIR``."""
    return resolve_case_file(CASE / "xyz" / f"{name}.xyz")


def _manifest() -> CaseSpec:
    """``case.yaml`` validated alone: no structure file is read."""
    text = (CASE / "case.yaml").read_text(encoding="utf-8")
    return CaseSpec.model_validate(yaml.safe_load(text))


def _skeleton_symbols(name: str) -> list[str]:
    """The elements of ``name`` in SI order, from the coordinate-free graph skeleton."""
    path = CASE / "graph" / "cpa.graph.skeleton.yaml"
    nodes = yaml.safe_load(path.read_text(encoding="utf-8"))["nodes"]
    node = next(n for n in nodes if n["id"] == name)
    state = node["templates"][0]["components"][0]["state"]
    order = state["si_source"]["order"]
    by_row = dict(zip(order, state["symbols"], strict=True))
    return [by_row[i] for i in range(len(order))]


def _state(name: str) -> tuple[tuple[str, ...], list[list[float]]]:
    lines = _xyz(name).read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2:]]
    return tuple(r[0] for r in rows), [[float(v) for v in r[1:]] for r in rows]


def _distance(coords: list[list[float]], i: int, j: int) -> float:
    return math.dist(coords[i], coords[j])


@requires_cpa
def test_case_check_passes() -> None:
    """Every sha256, formula, transcription, derivation, gate and DOI of the case holds."""
    assert check_case(CASE / "case.yaml") == []


@requires_cpa
@pytest.mark.parametrize("name", sorted(PINNED_XYZ))
def test_structures_match_the_pins(name: str) -> None:
    """Each XYZ file is byte-equal to its pinned sha256."""
    data = _xyz(name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == PINNED_XYZ[name]
    xyz = read_xyz(_xyz(name))
    assert len(xyz.symbols) == 123


@requires_cpa
def test_the_structures_share_one_element_order() -> None:
    """All four SI records list atoms alike."""
    assert len({_state(name)[0] for name in PINNED_XYZ}) == 1


def test_the_manifest_names_si_order_for_every_index_list() -> None:
    """TS indices are SI 0-based."""
    spec = _manifest()
    for structure in spec.structures:
        assert structure.index_order == "si"
        if structure.role != "ts":
            continue
        assert structure.active_atoms == ACTIVE
        assert structure.forming_bonds == FORMING
        assert structure.breaking_bonds == [(0, 1)]
        symbols = _skeleton_symbols(structure.id)
        assert [symbols[i] for i in ACTIVE] == ACTIVE_SYMBOLS


def test_transcription_hashes_are_of_the_quote_bytes() -> None:
    """Mission R6: both sha256 are of the quote's NFC UTF-8 bytes, recomputed here."""
    spec = _manifest()
    rows = [(r.source.quote, r.transcription) for r in spec.literature if r.transcription]
    rows += [(e.quote, e.transcription) for s in spec.structures for e in s.si_energies]
    assert len(rows) == 19
    for quote, transcription in rows:
        assert quote is not None
        digest = hashlib.sha256(unicodedata.normalize("NFC", quote).encode()).hexdigest()
        assert (transcription.sha256_a, transcription.sha256_b) == (digest, digest)


def test_every_value_is_confirmed_and_the_known_mismatch_keeps_its_own_item() -> None:
    """The person's E1 answer confirms every row; L3 stays the Q-S1 known mismatch."""
    spec = _manifest()
    assert len(spec.literature) == 16
    for row in spec.literature:
        confirmation = row.confirmation
        assert confirmation.status == "confirmed", row.id
        assert str(confirmation.confirmed_on) == "2026-12-03", row.id
        assert confirmation.confirmation_ref == ("Q-S1" if row.id == "L3" else "E1"), row.id
    assert spec.literature_row("L3").check_status == "known_mismatch"


@requires_cpa
@pytest.mark.parametrize("name", ["uma", "gfn2"])
def test_plan_binds_offline_with_seeds_only_and_the_window(name: str) -> None:
    """Both plans load and bind."""
    plan = load_run_plan(CASE / "plans" / f"{name}.plan.yaml")
    bound = bind_plan(plan)
    assert plan.ensemble_options.seeds_only_bool
    assert plan.topology_policy == "gate"
    assert plan.selectivity_kind == "ee"
    assert sorted(bound.species) == ["A-1", "B-1"]
    for items in bound.species.values():
        assert items[0].spec.conformer_options.seeds_only_bool
        assert len(items[0].spec.seed_geometries) == 1
    assert sorted(bound.ts) == ["TS-1-major", "TS-1-minor"]
    for node_id, ts in bound.ts.items():
        (template,) = ts.templates
        assert template.forming_window_angstrom == WINDOW
        assert list(template.spec.forming_bonds) == FORMING
        assert list(template.core_indices) == ACTIVE
        assert ts.reactant_node_ids == ("A-1",)
        symbols, coords = _state(node_id)
        assert list(template.spec.start.symbols) == list(symbols)
        assert template.spec.start.coordinates == coords
        assert WINDOW[0] < _distance(coords, 5, 10) < WINDOW[1]
    levels = [level.id for level in plan.levels]
    if name == "uma":
        assert levels == ["uma", "gfn2_alpb_toluene"]
        assert [(r.level_id, r.kind) for r in plan.refine_levels] == [
            ("gfn2_alpb_toluene", "single_point")
        ]
    else:
        assert levels == ["gfn2"]


@requires_cpa
@pytest.mark.parametrize("name", ["uma", "gfn2"])
@pytest.mark.parametrize("node_id", ["A-1", "B-1"])
def test_a_seeds_only_pool_is_exactly_the_seed(name: str, node_id: str) -> None:
    """No embedding runs for either minimum."""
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


@requires_cpa
@pytest.mark.parametrize(
    ("node_id", "proton_on", "formal_o", "formal_n"),
    [("A-1", 31, 0, 0), ("B-1", 7, -1, 1)],
)
def test_m1_proton_position_and_minimum_templates(
    node_id: str, proton_on: int, formal_o: int, formal_n: int
) -> None:
    """H13 is on O31 in A-1 and on N7 in B-1; the templates are the SI geometry reordered."""
    plan = load_run_plan(CASE / "plans" / "uma.plan.yaml")
    binding = next(b for b in plan.species if b.node_id == node_id)
    (seed,) = binding.seed_geometries
    symbols, coords = _state(node_id)
    assert seed.coordinates == coords
    other = 7 if proton_on == 31 else 31
    bonds = perceive_bonds(seed)
    assert tuple(sorted((13, proton_on))) in bonds
    assert tuple(sorted((13, other))) not in bonds

    node = next(n for n in plan.graph.nodes if n.id == node_id)
    template = node.templates[0].components[0].state
    reordered = smiles_ordered(seed, binding.smiles)
    assert template.symbols == reordered.symbols
    assert template.coordinates == reordered.coordinates
    molecule = Chem.AddHs(Chem.MolFromSmiles(binding.smiles))
    assert len(Chem.GetMolFrags(molecule)) == 2
    charges = {
        (a.GetSymbol(), a.GetFormalCharge()) for a in molecule.GetAtoms() if a.GetFormalCharge()
    }
    expected = {(s, c) for s, c in (("O", formal_o), ("N", formal_n)) if c}
    assert charges == expected
    smiles_bonds = sorted(
        tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in molecule.GetBonds()
    )
    assert perceive_bonds(template) == smiles_bonds


def test_gates_are_the_windows_of_the_pm_record() -> None:
    """K1 and K2 follow mission T11."""
    spec = _manifest()
    record = json.loads(PM_JSON.read_bytes())
    gated = {c.id: c.gate for c in spec.comparisons if c.gate is not None}
    assert sorted(gated) == ["K1", "K1e", "K2", "K2e"]  # v0.10.4 slice 05: K..e mirror K..
    for key, gate in gated.items():
        assert gate is not None and gate.window_kcal_mol is not None
        pm_key = key.removesuffix("e")
        assert list(gate.window_kcal_mol) == record["windows_kcal_mol"][pm_key]
        assert list(gate.window_kcal_mol) == derive_case_pm.window(
            record["values_kcal_mol"][pm_key]
        )
        assert gate.margin_kcal_mol == 1.5
    assert record["windows_kcal_mol"] == {"K1": [21.9, 28.4], "K2": [-10.7, -5.2]}
    assert [c.id for c in spec.comparisons if c.plan != "uma-ens"] == [
        "K1",
        "K2",
        "K3",
        "K4",
        "K5",
        "K6",
        "K1g",
        "K2g",
        "K3g",
        "K4g",
        "K5g",
    ]
    assert [c.id for c in spec.comparisons if c.plan == "uma-ens"] == ["K1e", "K2e"]


@requires_cpa
def test_pm_record_indices_are_si_zero_based() -> None:
    """The record's B-1 input distances are the SI geometry's at 0-based indices."""
    record = json.loads(PM_JSON.read_bytes())
    (part,) = record["pm2_and_pm2b"]["v0101-uma-pm2b-min-B-1"]
    _, coords = _state("B-1")
    distances = part["distances_si0_input"]
    assert sorted(distances) == ["C0-C1", "C5-C10", "H13-O31", "N7-H13"]
    for label, value in distances.items():
        i, j = (int("".join(ch for ch in end if ch.isdigit())) for end in label.split("-"))
        assert _distance(coords, i, j) == pytest.approx(value, abs=1e-4)


def test_the_runner_labels_are_shifted_by_one() -> None:
    """1-based runner labels become SI 0-based."""
    assert derive_case_pm.si_label("N8-H14") == "N7-H13"
    assert derive_case_pm.si_label("C6-C11") == "C5-C10"
    with pytest.raises(ValueError, match="atom-pair label"):
        derive_case_pm.si_label("N8")


def test_the_script_constant_is_etas() -> None:
    """The stdlib script uses eta's Hartree factor."""
    assert derive_case_pm.HARTREE_KCAL_MOL == HARTREE_KCAL_MOL


def test_the_window_rule_rounds_outward() -> None:
    """T11 rounds the low end down and the high end up."""
    assert derive_case_pm.window([23.42, 26.86]) == [21.9, 28.4]
    assert derive_case_pm.window([-9.1027, -6.796]) == [-10.7, -5.2]


def _write_job(root: Path, job: str, task: str, block: dict[str, Any], **manifest: str) -> Path:
    part = root / job / "part1"
    part.mkdir(parents=True)
    result = {
        "job_id": job,
        "part": 1,
        "task": task,
        "structures": block,
        "wall_s": 1.0,
        "peak_vram_bytes": 1,
    }
    (part / "result.json").write_text(json.dumps(result), encoding="utf-8")
    data = {"case": "toy", "eta_git_sha": "e946532" + "0" * 33, **manifest}
    (root / job / "MANIFEST.json").write_text(json.dumps(data), encoding="utf-8")
    return part / "result.json"


def _frequencies(g: float) -> dict[str, Any]:
    return {
        "E_hartree": g,
        "G_qrrho_1M_hartree": g,
        "G_rrho_1M_hartree": g,
        "n_below_minus50_cm1": 0,
        "lowest_cm1": [1.0],
        "max_force": 0.0,
    }


def _toy_results(root: Path, **manifest: str) -> list[Path]:
    energies = {"A-1": -1.0, "TS-1-major": -0.96, "TS-1-minor": -0.955, "B-1": -1.01}
    paths = [
        _write_job(
            root,
            f"toy-uma-pm1-{name}",
            "sp+fd_hessian",
            {name: {"mult1": _frequencies(g)}},
            **manifest,
        )
        for name, g in energies.items()
    ]
    for name, g in (("A-1", -1.002), ("TS-1-major", -0.961), ("B-1", -1.011)):
        block = {"outcome": "converged", "search_wall_s": 1.0, "final_hessian": _frequencies(g)}
        paths.append(_write_job(root, f"toy-uma-pm2-{name}", "opt_min", {name: block}, **manifest))
    return paths


def test_derive_computes_the_basis_and_records_every_source(tmp_path: Path) -> None:
    """The basis and the sha256s."""
    paths = _toy_results(tmp_path)
    out = tmp_path / "PM.json"
    derive_case_pm.main(["toy", *map(str, paths), "--out", str(out)])
    record = json.loads(out.read_bytes())
    assert record["values_kcal_mol"]["K1"] == pytest.approx(
        [0.04 * HARTREE_KCAL_MOL, 0.041 * HARTREE_KCAL_MOL], abs=1e-3
    )
    assert record["values_kcal_mol"]["K2"] == pytest.approx(
        [-0.01 * HARTREE_KCAL_MOL, -0.009 * HARTREE_KCAL_MOL], abs=1e-3
    )
    assert len(record["sources"]) == len(paths)
    for source, path in zip(record["sources"], sorted(paths), strict=True):
        assert source["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.parametrize(
    ("manifest", "message"),
    [({"case": "other"}, "case"), ({"eta_git_sha": "f" * 40}, "eta e946532")],
)
def test_derive_refuses_another_case_or_commit(
    tmp_path: Path, manifest: dict[str, str], message: str
) -> None:
    """A foreign result file is refused."""
    paths = _toy_results(tmp_path, **manifest)
    with pytest.raises(ValueError, match=message):
        derive_case_pm.derive("toy", paths)


def test_the_committed_record_has_no_home_path() -> None:
    """Paths are written as <home>."""
    record = json.loads(PM_JSON.read_bytes())
    assert record["eta_git_sha"].startswith("e946532")
    assert all(s["path"].startswith("<home>/") for s in record["sources"])


def test_the_manifest_is_a_yaml_mapping_with_string_values() -> None:
    """Printed numbers stay strings."""
    manifest = yaml.safe_load((CASE / "case.yaml").read_text(encoding="utf-8"))
    values = [row["value"] for row in manifest["literature"]]
    values += [e["value_hartree"] for s in manifest["structures"] for e in s["si_energies"]]
    assert all(isinstance(value, str) for value in values)
