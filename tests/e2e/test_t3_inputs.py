"""Tier 3 inputs (v0.5.0 slice 07): transcriptions, provenance, provisional YAMLs, graft, energies.

Tier D (default suite, no engine): sha256, formula and connectivity of the four new files; each
YAML's forming bonds, R16 active set, references and window; the TS4a dual graft and its map.
R9 (``gpu`` + ``acceptance``): PySCF M06-2X/6-31G(d) single points against Liu's electronic
energies, |dE| <= 1e-4 Eh on every Liu file (two of TJ's committed files are the controls).
"""

import hashlib
import re
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml
from acceptance_record_v050 import HF1_SHA256, WITHDRAWN
from fixtures import DATA, T3_YAMLS, TSFixture, load_ts_fixture, read_xyz, t3
from m1 import _graph_mol, forming_core_rmsd_angstrom
from our_structures import our_xyz

from eta_rxncat.core import AtomMappingSpec, GraftResult, GraftSpec, MolecularState, ThermoConfig
from eta_rxncat.engines import HARTREE_KCAL_MOL
from eta_rxncat.mapping import graft, perceive_bonds
from eta_rxncat.orchestrator import standard_state_shift_kcal_mol

E2E5 = DATA / "e2e5"
XYZ = E2E5 / "xyz"

# The sha256, formula and fragment count of eta's own file for each role (R30, slice 08: the sha256
# moved from Liu's file, still recorded in HF1_SHA256 (its SOURCES.md row left in v0.10.7), to
# ours; formula and fragment count are unchanged).
NEW_FILES = {
    "TS3a.xyz": ("45cbbf4732ec593f015fc4245927c0e8bcada143acf4177e9900b08cbf74b443", "C7H10N4", 2),
    "TS4a.xyz": ("6e75d8b637e87a7304f94f8dd1e37eaeedf2fd1c89ec974adca55e29841718fc", "C7H4F6N4", 2),
    "3_dimethyltetrazine.xyz": (
        "e40c25f07c97bde9a0afa3288c17032d843f59f4832e02c3288b58132a65c17a",
        "C4H6N4",
        1,
    ),
    "4_bis_cf3_tetrazine.xyz": (
        "0f5b6d927834b1fd00f74afe5f7c6666a04c93f6ba104c5b59b9df61d87deaa1",
        "C4N4F6",
        1,
    ),
}

# Mission HF-2 forming distances (Angstrom) at the reference TSs, per YAML. R30 (slice 08): the
# expected values moved from Liu's TSs (2.336/2.336, 2.241/2.241, 2.274/2.274, 2.378/2.378) to
# eta's own TSs; the 1.9-2.7 window and the 1e-3 tolerance are unchanged.
HF2_DISTANCES = {
    "t3_ts1a_n_unmapped.yaml": [2.294, 2.281],
    "t3_ts1b_n_mapped.yaml": [2.207, 2.207],
    "t3_ts3a_unmapped.yaml": [2.195, 2.215],
    "t3_ts4a_mapped.yaml": [2.302, 2.309],
}


def formula(symbols: list[str]) -> str:
    """Return a formula in the order the slice spec writes them (C, H, then the rest by name)."""
    counts = Counter(symbols)
    order = ["C", "H"] + sorted(s for s in counts if s not in ("C", "H"))
    if "H" not in counts:  # C4N4F6 is written C, N, F in the spec
        order = ["C", "N", "F"] + sorted(s for s in counts if s not in ("C", "N", "F"))
    return "".join(f"{s}{counts[s] if counts[s] > 1 else ''}" for s in order if s in counts)


def components(
    n_atoms: int, bonds: list[tuple[int, int]]
) -> tuple[dict[int, set[int]], list[set[int]]]:
    """Return the adjacency and the connected components of a bond graph."""
    adjacency: dict[int, set[int]] = {i: set() for i in range(n_atoms)}
    for i, j in bonds:
        adjacency[i].add(j)
        adjacency[j].add(i)
    seen: set[int] = set()
    parts = []
    for start in range(n_atoms):
        if start in seen:
            continue
        part: set[int] = set()
        stack = [start]
        while stack:
            atom = stack.pop()
            if atom not in part:
                part.add(atom)
                stack.extend(adjacency[atom] - part)
        seen |= part
        parts.append(part)
    return adjacency, parts


def r16_active_set(state: MolecularState, forming: tuple[tuple[int, int], ...]) -> list[int]:
    """Mission R16: forming atoms plus every heavy atom on a 4-atom path between the diene termini.

    The diene fragment is the one whose two forming atoms are not bonded to each other (the
    dienophile's are); every 4-atom path counts, so a symmetric ring contributes both sides.
    """
    adjacency, parts = components(len(state.symbols), perceive_bonds(state))
    part_of = {a: next(k for k, part in enumerate(parts) if a in part) for b in forming for a in b}
    active = {a for b in forming for a in b}
    for k in set(part_of.values()):
        u, v = (a for a in part_of if part_of[a] == k)
        if v in adjacency[u]:
            continue
        for x in adjacency[u]:
            for y in adjacency[x] - {u, v}:
                if v in adjacency[y] and state.symbols[x] != "H" and state.symbols[y] != "H":
                    active |= {x, y}
    return sorted(active)


# --- Files, provenance, connectivity ---------------------------------------------------------


@pytest.mark.parametrize("name", sorted(NEW_FILES))
def test_file_sha256(name: str) -> None:
    """Eta's own file for each role is byte-equal to its pinned sha256."""
    assert hashlib.sha256(our_xyz(name).read_bytes()).hexdigest() == NEW_FILES[name][0]


def test_sources_says_where_our_structures_come_from() -> None:
    """SOURCES.md points at the recipe, the structure records and the fixtures, and Liu's SI.

    R30 (slice 11, lead ruling 2026-12-31): it held a row with Liu's file and its HF-1 sha256 for
    each Tier 3 structure; those files left git in v0.10.7 and the rows left with them.
    """
    text = (E2E5 / "SOURCES.md").read_text(encoding="utf-8")
    assert "eta's own since v0.10.7" in text
    assert "RECIPE.md" in text and "docs/prd/v0.10.7/structures/" in text
    assert "tests/fixtures/v0.10.7/structures/" in text
    assert "10.1021/ja408437u" in text


@pytest.mark.parametrize("name", sorted(NEW_FILES))
def test_sources_has_no_row_for_a_removed_liu_file(name: str) -> None:
    """SOURCES.md has no row for Liu's file ``xyz/<name>`` and does not print its HF-1 sha256."""
    text = (E2E5 / "SOURCES.md").read_text(encoding="utf-8")
    assert not any(line.startswith(f"| `xyz/{name}`") for line in text.splitlines())
    assert HF1_SHA256[name] not in text


@pytest.mark.parametrize("name", sorted(NEW_FILES))
def test_formula_and_connectivity(name: str) -> None:
    """Formula; 2 fragments for a TS, 1 for a minimum; H/F degree 1; no C below degree 3."""
    state = read_xyz(our_xyz(name), 0, 1)
    _, expected_formula, n_fragments = NEW_FILES[name]
    assert formula(state.symbols) == expected_formula
    bonds = perceive_bonds(state)
    _, parts = components(len(state.symbols), bonds)
    assert len(parts) == n_fragments
    degree = Counter(a for bond in bonds for a in bond)
    assert all(degree[k] == 1 for k, s in enumerate(state.symbols) if s in ("H", "F"))
    assert all(degree[k] >= 3 for k, s in enumerate(state.symbols) if s == "C")


@pytest.mark.parametrize("name", ["cyclobutenone.xyz", "TS_N4.xyz"])
def test_a_withdrawn_structure_keeps_its_row(name: str) -> None:
    """SOURCES.md still names the file with its sha256, and the file is not here."""
    text = (E2E5 / "SOURCES.md").read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if line.startswith(f"| `xyz/{name}`"))
    assert HF1_SHA256[name] in row and "withdrawn" in row
    assert name in WITHDRAWN and not (XYZ / name).exists()


def test_the_n4_reference_follows_from_the_printed_energies() -> None:
    """Paton's printed G values in SOURCES.md still give N4's reference barriers (1e-3)."""
    text = (E2E5 / "SOURCES.md").read_text(encoding="utf-8").split("## References", 1)[1]
    row = next(line for line in text.splitlines() if line.startswith("| N4 |"))
    g_cp, g_enone, g_ts = (float(v) for v in re.findall(r"\u2212(\d+\.\d{6})", row))
    dg_1atm = (g_cp + g_enone - g_ts) * HARTREE_KCAL_MOL
    sources_1atm, sources_1m = references()["N4"]
    assert dg_1atm == pytest.approx(sources_1atm, abs=1e-3)
    shift = standard_state_shift_kcal_mol(ThermoConfig())
    assert dg_1atm - shift == pytest.approx(sources_1m, abs=1e-3)


# --- YAMLs ---------------------------------------------------------------------------------------


@pytest.fixture(scope="module", params=T3_YAMLS)
def fixture(request: pytest.FixtureRequest) -> TSFixture:
    """Each Tier 3 TS fixture, loaded."""
    return t3(request.param)


def test_forming_bonds_inter_fragment_within_window(fixture: TSFixture) -> None:
    """Forming bonds join the two fragments of the reference TS at 1.9-2.7 A (HF-2 +- 1e-3)."""
    ref = fixture.reference
    _, parts = components(len(ref.symbols), perceive_bonds(ref))
    assert len(parts) == 2
    coords = np.asarray(ref.coordinates)
    distances = []
    for i, j in fixture.forming_bonds:
        assert not any(i in part and j in part for part in parts), (i, j)
        distances.append(float(np.linalg.norm(coords[j] - coords[i])))
    assert all(1.9 <= d <= 2.7 for d in distances)
    expected = HF2_DISTANCES[fixture.path.name]
    assert distances == pytest.approx(expected, abs=1e-3)


def test_active_set_follows_r16(fixture: TSFixture) -> None:
    """The YAML's active set equals R16 re-derived from its forming bonds on the reference TS."""
    assert list(fixture.active_atom_indices) == r16_active_set(
        fixture.reference, fixture.forming_bonds
    )


def references() -> dict[str, tuple[float, float]]:
    """Read SOURCES.md's References table: TS -> (dG 1 atm, dG 1 M), kcal/mol."""
    text = (E2E5 / "SOURCES.md").read_text(encoding="utf-8").split("## References", 1)[1]
    rows = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"-?\d+\.\d+", cells[3]):
            rows[cells[0]] = (float(cells[3]), float(cells[4]))
    return rows


def test_reference_barrier_from_literature_g(fixture: TSFixture) -> None:
    """dG(1 atm) from the YAML's literature G values equals SOURCES.md and the YAML (1e-3)."""
    structures = fixture.literature["structures"]
    g_ts = structures[fixture.ts_id]["G_hartree"]
    g_reactants = sum(structures[s]["G_hartree"] * c for s, c in fixture.barrier.reactants)
    dg_1atm = (g_ts - g_reactants) * HARTREE_KCAL_MOL
    shift = standard_state_shift_kcal_mol(ThermoConfig())
    dg_1m = dg_1atm + fixture.barrier.delta_n * shift
    sources_1atm, sources_1m = references()[fixture.ts_id]
    assert dg_1atm == pytest.approx(sources_1atm, abs=1e-3)
    assert dg_1m == pytest.approx(sources_1m, abs=1e-3)
    assert fixture.literature["dG_dagger_1atm_kcal_mol"] == pytest.approx(dg_1atm, abs=1e-3)
    assert fixture.literature["dG_dagger_1M_kcal_mol"] == pytest.approx(dg_1m, abs=1e-3)


def test_window_is_the_1m_reference_plus_minus_7(fixture: TSFixture) -> None:
    """The window is the 1 M reference +- 7 kcal/mol (to 0.1), TS1b_n TJ's [20, 34]."""
    low, high = fixture.window_dG_dagger_1M_kcal_mol
    if fixture.ts_id == "TS1b_n":
        assert (low, high) == (20.0, 34.0)
        return
    centre = fixture.literature["dG_dagger_1M_kcal_mol"]
    assert low == pytest.approx(centre - 7.0, abs=0.05)
    assert high == pytest.approx(centre + 7.0, abs=0.05)


def test_barrier_conserves_atoms_against_the_reference(fixture: TSFixture) -> None:
    """The reactants' SMILES conserve atoms and charge against the reference TS (R1)."""
    atoms, charge = fixture.barrier.reactant_composition()
    assert atoms == Counter(fixture.reference.symbols)
    assert charge == fixture.reference.charge == fixture.charge


def test_unmapped_start_is_the_reference() -> None:
    """For the unmapped fixtures the start geometry is the reference and the map the identity."""
    for name in ("t3_ts1a_n_unmapped.yaml", "t3_ts3a_unmapped.yaml"):
        f = t3(name)
        assert f.start.form == "start_xyz"
        assert f.start_state().coordinates == f.reference.coordinates
        assert list(f.start_to_reference_map) == list(range(len(f.reference.symbols)))


@pytest.mark.parametrize("recipe", ["xtb", "uma"])
def test_ts1b_n_start_from_the_promoted_m1_fixture(recipe: str) -> None:
    """TS1b_n starts from M1's promoted relaxed product; it has TS1b_n's formula."""
    f = t3("t3_ts1b_n_mapped.yaml")
    start = f.start_state(recipe)
    assert Counter(start.symbols) == Counter(f.reference.symbols)
    assert start.active_atom_indices == [0, 1, 2, 3, 4, 5]
    mapped = [f.reference.symbols[f.start_to_reference_map[k]] for k in range(len(start.symbols))]
    assert mapped == start.symbols


@pytest.mark.parametrize(
    ("edit", "fragment"),
    [
        (lambda d: d.update(extra=1), "unknown ['extra']"),
        (lambda d: d["ts"].update(start_xyz="xyz/TS3a.xyz"), "exactly one of"),
        (lambda d: d["ts"].update(colour="red"), "unknown ['colour']"),
        (lambda d: d["barrier"].update(reactants=[["nobody", 1]]), "are not species"),
        (lambda d: d["barrier"].update(window_dG_dagger_1M_kcal_mol=[5.0, 1.0]), "low < high"),
        (lambda d: d["reference"].update(start_to_reference_map=[0, 0]), "not a permutation"),
        (
            lambda d: d["ts"]["start_grafts"]["grafts"][0].update(keep_all=True),
            "unknown ['keep_all']",
        ),
        (lambda d: d.update(schema=2), "schema must be 1"),
    ],
)
def test_loader_refusals(tmp_path: Path, edit: Any, fragment: str) -> None:
    """Unknown keys, two start forms, unknown reactants, bad windows and maps are refused."""
    data = yaml.safe_load((E2E5 / "t3_ts4a_mapped.yaml").read_text(encoding="utf-8"))
    edit(data)
    # The YAML names eta's structures as ../../../fixtures/...: keep that depth for the copy.
    folder = tmp_path / "tests" / "e2e" / "data" / "e2e5"
    folder.mkdir(parents=True)
    (tmp_path / "tests" / "fixtures").symlink_to(E2E5.parents[2] / "fixtures")
    path = folder / "t3.yaml"
    (folder / "xyz").symlink_to(XYZ)
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(ValueError, match=re.escape(fragment)):
        load_ts_fixture(path)


# --- TS4a: two single CF3 grafts on TS3a (mission R22, HF-10; no engine) ------------------------


def ts4a_grafts() -> tuple[GraftResult, GraftResult]:
    """Run the two grafts of t3_ts4a_mapped.yaml; Liu's TS4a is never a donor (N13)."""
    f = t3("t3_ts4a_mapped.yaml")
    block = f.start.grafts
    assert block is not None
    template = read_xyz(E2E5 / block["template"], 0, 1)
    template = MolecularState.model_validate(
        {**template.model_dump(), "active_atom_indices": list(f.active_atom_indices)}
    )
    fragment = read_xyz(E2E5 / block["fragment"], 0, 1)
    results = []
    for g in block["grafts"]:
        spec = GraftSpec(
            template=AtomMappingSpec(
                keep=list(g["keep"]),
                delete=list(g["delete"]),
                alignment=[t for t, _ in g["alignment_pairs"]],
            ),
            fragment_alignment=[fr for _, fr in g["alignment_pairs"]],
            fragment_delete=list(g["fragment_delete"]),
            constrained_core=list(g["constrained_core"]),
            product_charge=0,
            product_multiplicity=1,
        )
        result = graft(template, fragment, spec)
        results.append(result)
        template = result.product
    return results[0], results[1]


def test_ts4a_dual_graft() -> None:
    """C7H4F6N4, no close contacts, alignment RMSDs 0.1525 / 0.1624 A (HF-10).

    R30 (slice 08): ours 0.1525 / 0.1624, Liu 0.1462 / 0.1463; the 1e-3 tolerance is unchanged.
    """
    first, second = ts4a_grafts()
    assert formula(second.product.symbols) == "C7H4F6N4"
    assert first.close_contacts == [] and second.close_contacts == []
    assert first.alignment_rmsd_angstrom == pytest.approx(0.1525, abs=1e-3)
    assert second.alignment_rmsd_angstrom == pytest.approx(0.1624, abs=1e-3)
    assert second.constrained_core_product_indices == [0, 3, 6, 7]
    assert second.active_product_indices == list(range(8))


def test_ts4a_map_and_forming_core_rmsd() -> None:
    """The stated-rule map re-derived equals the YAML's; forming-core RMSD 0.0592 A (HF-10).

    R30 (slice 08): ours 0.0592, Liu 0.0599; the 1e-3 tolerance is unchanged.
    """
    _, second = ts4a_grafts()
    f = t3("t3_ts4a_mapped.yaml")
    reference = f.reference
    source = _graph_mol(second.product.symbols, list(second.source_bonds))
    target = _graph_mol(reference.symbols, perceive_bonds(reference))
    matches = target.GetSubstructMatches(
        source, uniquify=False, useChirality=False, maxMatches=100000
    )
    assert len(matches) == 576
    derived = list(min(matches))
    assert derived == list(f.start_to_reference_map)
    rmsd = forming_core_rmsd_angstrom(second.product.coordinates, reference, [0, 3, 6, 7], derived)
    assert rmsd == pytest.approx(0.0592, abs=1e-3)
