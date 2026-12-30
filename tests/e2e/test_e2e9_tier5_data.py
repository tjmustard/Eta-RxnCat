"""Tier 5 data (v0.9.0 slice 02; v0.10.7 slice 09): our structures, the checker and the plans.

Tier 5 is the proline- and dimethylamine-catalysed alpha-aminoxylation of propanal with
nitrosobenzene (Cheong & Houk, *J. Am. Chem. Soc.* 2004, 126, 13912-13913, DOI
10.1021/ja0464746). Since v0.10.7 every structure in it is eta's own (``tests/our_structures.py``,
``tests/fixtures/v0.10.7/structures/``): the three seeds are relaxed structures and the five TS
templates are the searched results of slice 04. None is a paper's. This module checks them offline
and without an engine: each file equals the sha256 pinned here, and has the formula, connectivity,
fragments and rings the pins state. The paper's printed energies are kept only as the table of cited
numbers ``LITERATURE`` (with the DOI), never read from a structure file. The module also holds the
two Tier 5 ``RunPlan`` builders (``python tests/e2e/test_e2e9_tier5_data.py`` rewrites
``data/e2e9/t5.<engine>.plan.yaml`` and the CREST twin) and proves, with fake energies, that the
plan binds and that the minimal one-pair cycle passes ``analyze_cycle``'s mass balance.

``O_13`` has no structure of ours (TJ dropped it, 2026-12-21), so the plans hold no ``TS_dma_O``.

ΔG values named in comments follow Grimme, *Chem. Eur. J.* 2012, 18, 9955 (DOI
10.1002/chem.201200497). Provenance of every file is in ``data/e2e9/SOURCES.md``.
"""

import math
import os
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from rdkit import Chem

HERE = Path(__file__).resolve().parent
for _path in (str(HERE.parent), str(HERE)):  # tests/ (our_structures) and tests/e2e (own_plans)
    if _path not in sys.path:
        sys.path.insert(0, _path)

from our_seeds import read_state as read_ours  # noqa: E402
from our_structures import OURS, our_xyz  # noqa: E402
from own_plans import own_embed  # noqa: E402
from own_structures import PROLINE_PROTON  # noqa: E402

DATA = Path(__file__).parent / "data" / "e2e9"
ENGINES = ("gfn2", "uma")
ENGINE_NAMES = {"gfn2": "xtb", "uma": "uma"}
"""Plan engine name -> the ``e2e_env`` level definition."""

CYCLE_ID = "minimal_one_pair_cycle"
"""The name of the one-pair cycle everywhere (mission R15)."""


@dataclass(frozen=True)
class Literature:
    """What the paper printed for one structure: its label, SI page and energies (R29).

    Hartree, as printed; ``G(corr)`` and ``H(corr)`` are thermal corrections, not totals. These are
    numbers of the paper (DOI 10.1021/ja0464746) and no coordinate; ``SOURCES.md`` repeats them.
    """

    stem: str
    label: str
    pages: str
    scf: str
    zpe: str
    h_corr: str
    g_corr: str


LITERATURE: tuple[Literature, ...] = (
    Literature(
        "proline_enamine",
        "Proline enamine of propanal (anti, E)",
        "10-11",
        "-517.868176899",
        "0.206776",
        "0.218746",
        "0.169482",
    ),
    Literature(
        "nitrosobenzene",
        "Nitrosobenzene monomer",
        "11",
        "-361.539779377",
        "0.097589",
        "0.104709",
        "0.067192",
    ),
    Literature(
        "O_Anti_10",
        "TS (R)-O-Anti-10",
        "1",
        "-879.400303424",
        "0.305039",
        "0.323387",
        "0.258334",
    ),
    Literature(
        "N_Anti_12",
        "TS (R)-N-Anti-12",
        "5",
        "-879.397947055",
        "0.307137",
        "0.324801",
        "0.262614",
    ),
    Literature(
        "O_Syn_11",
        "TS (R)-O-Syn-11",
        "2-3",
        "-879.394276680",
        "0.304734",
        "0.323064",
        "0.257437",
    ),
    Literature(
        "dimethylamine_enamine",
        "Dimethylamine enamine of propanal (E)",
        "11",
        "-251.879305004",
        "0.154548",
        "0.163283",
        "0.123352",
    ),
    Literature(
        "O_13",
        "TS O-13",
        "10",
        "-613.392845232",
        "0.254069",
        "0.269234",
        "0.213138",
    ),
    Literature(
        "N_14",
        "TS N-14",
        "10",
        "-613.369373235",
        "0.253959",
        "0.269223",
        "0.212086",
    ),
    Literature(
        "N_14_prime",
        "TS N-14'",
        "10",
        "-613.399741147",
        "0.254954",
        "0.269840",
        "0.214511",
    ),
)
LIT_BY_STEM = {lit.stem: lit for lit in LITERATURE}


@dataclass(frozen=True)
class Pin:
    """What this module pins for one structure of ours (``O_13`` has none: dropped, 2026-12-21)."""

    stem: str
    n_atoms: int
    formula: Mapping[str, int]
    fragments: int
    rings: tuple[tuple[int, ...], ...]
    sha256: str


C14H18N2O3 = {"C": 14, "H": 18, "N": 2, "O": 3}
C11H16N2O = {"C": 11, "H": 16, "N": 2, "O": 1}

# R30 (slice 09): the sha256 moved from the paper's file (still named in SOURCES.md) to ours; the
# atom count, formula, fragment count and rings are unchanged on every structure.
PINS: tuple[Pin, ...] = (
    Pin(
        "proline_enamine",
        24,
        {"C": 8, "H": 13, "N": 1, "O": 2},
        1,
        ((0, 1, 3, 5, 11),),
        "397a222cc02f7e02d57f5170180ca6bac536eeb0c75e9514e3bd495f01c6a15b",
    ),
    Pin(
        "nitrosobenzene",
        13,
        {"C": 6, "H": 5, "N": 1, "O": 1},
        1,
        ((2, 3, 4, 5, 6, 7),),
        "77cbc5bab2e2331900c91b0b73b10f0d4962d7ff52c0b6758cf8507b246b13a7",
    ),
    Pin(
        "O_Anti_10",
        37,
        C14H18N2O3,
        2,
        ((3, 4, 5, 6, 7), (24, 25, 26, 27, 28, 29)),
        "1d94f5fe7567e2d2e33ca6d7acffb320e5b92e04c204ac4b9f1d98b9325407af",
    ),
    Pin(
        "N_Anti_12",
        37,
        C14H18N2O3,
        1,
        ((0, 6, 23, 26, 29), (12, 13, 15, 17, 19, 21)),
        "851ca83676db99e8718047b6cd4479050afa4df42cda164a4b7c1a1e189963cf",
    ),
    Pin(
        "O_Syn_11",
        37,
        C14H18N2O3,
        2,
        ((3, 4, 5, 6, 7), (21, 22, 23, 24, 25, 26)),
        "d14d0748161fce641e46db0688157dd914b9216a42c55387344e295cc6274a0a",
    ),
    Pin(
        "dimethylamine_enamine",
        17,
        {"C": 5, "H": 11, "N": 1},
        1,
        (),
        "8455e2492665e75d3aa64f4d3c0748ad336c4155441e16aec31b7876ed77fbc6",
    ),
    Pin(
        "N_14",
        30,
        C11H16N2O,
        1,
        ((8, 9, 10, 11, 12, 13),),
        "30eaf66d83b14f63bfc283d4fbe395a2e6f22eba155d501a996cfe3149dcec63",
    ),
    Pin(
        "N_14_prime",
        30,
        C11H16N2O,
        1,
        ((8, 9, 10, 11, 12, 13),),
        "c944c72dd75202dd31f10b09a3e646e7e08489cfb39ee05102c9bbd4742acdc8",
    ),
)
BY_STEM = {p.stem: p for p in PINS}

ATOM = re.compile(r"^([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)$")

# Indices are 0-based, in the atom order of the recipe (the order the plans freeze). TJ's active
# sets (mission R14); the transferring H is the acid proton: H18 (on N20) in O-Anti-10 and H4 (on
# O3) in N-Anti-12 (M-2).
ACTIVE = {
    "O_Anti_10": [1, 2, 3, 17, 18, 19, 20],
    "N_Anti_12": [6, 7, 8, 3, 4, 10, 11],
    # Builder's choice (same pattern: the enamine C=C-N, the forming-bond atoms, the acid H and O):
    "O_Syn_11": [1, 2, 3, 17, 18, 19, 20],
    # No acid in the dimethylamine TSs: enamine N and C=C, the nitroso N and O.
    "N_14": [0, 1, 2, 4, 5],
    "N_14_prime": [0, 1, 2, 4, 5],
}
TRANSFERRING_H = {"O_Anti_10": 18, "N_Anti_12": 4}
FORMING = {
    "O_Anti_10": (1, 19),
    "N_Anti_12": (8, 10),
    "O_Syn_11": (1, 18),
    "N_14": (2, 4),
    "N_14_prime": (2, 4),
}
PYRROLIDINE_ENAMINE = (0, 1, 3, 5, 11)


# --- Reading and perceiving our structures --------------------------------------------------------


def path_of(stem: str) -> Path:
    """The file of ours for the role ``stem`` (``tests/fixtures/v0.10.7/structures/``)."""
    return our_xyz(stem)


def read_text(stem: str) -> str:
    """The file's text, decoded as UTF-8 (strict)."""
    return path_of(stem).read_bytes().decode("utf-8")


def read_state(stem: str) -> Any:
    """Our structure for ``stem`` as a neutral singlet, atoms in the stored (recipe) order."""
    return read_ours(path_of(stem), 0, 1)


def plan_state(stem: str) -> Any:
    """Our structure for ``stem`` as the plan holds it.

    A TS is read as stored. A molecule (a seed) is put in the ``AddHs(smiles)`` order the plan's
    species binding names (``our_seeds.read_state``), keeping its stereochemistry.
    """
    return read_ours(path_of(stem), 0, 1, smiles=SMILES.get(stem))


def perceived(stem: str) -> tuple[Any, list[tuple[int, int]], dict[int, set[int]]]:
    """The structure, its perceived bonds (``perceive_bonds``) and the adjacency sets."""
    from eta_rxncat.mapping.report import perceive_bonds

    state = read_state(stem)
    bonds = perceive_bonds(state)
    adjacency: dict[int, set[int]] = defaultdict(set)
    for i, j in bonds:
        adjacency[i].add(j)
        adjacency[j].add(i)
    return state, bonds, adjacency


def fragments(n_atoms: int, adjacency: Mapping[int, set[int]]) -> int:
    """The number of connected components."""
    seen: set[int] = set()
    count = 0
    for start in range(n_atoms):
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            atom = stack.pop()
            if atom not in seen:
                seen.add(atom)
                stack.extend(adjacency[atom])
    return count


def sssr(symbols: list[str], bonds: list[tuple[int, int]]) -> list[tuple[int, ...]]:
    """The smallest set of smallest rings of a bond list, as sorted atom-index tuples."""
    mol = Chem.RWMol()
    for symbol in symbols:
        mol.AddAtom(Chem.Atom(symbol))
    for i, j in bonds:
        mol.AddBond(i, j, Chem.BondType.SINGLE)
    return sorted(tuple(sorted(ring)) for ring in Chem.GetSymmSSSR(mol))


# --- The checker (R14) ----------------------------------------------------------------------------


def test_the_directory_holds_the_plans_and_the_sources() -> None:
    """The plans and the sources file; this module reads no file of the old ``xyz/`` folder.

    The folder itself is slice 10's to remove, so a copy of it that is still here is not listed.
    """
    top = sorted(p.name for p in DATA.iterdir() if p.name != "xyz")
    # slice 05 adds the Tier 1-3 plans beside the Tier 5 ones (five_tier.py renders them)
    plans = [f"t{n}.{e}.plan.yaml" for n in (1, 2, 3, 5) for e in ("gfn2", "uma")]
    plans += [f"t2.{e}.gas.plan.yaml" for e in ("gfn2", "uma")]
    # v0.10.0 slice 12 adds the CREST twin of the Tier 5 UMA plan
    plans += ["t5.crest.uma.plan.yaml"]
    assert top == sorted(["SOURCES.md", *plans])


def test_every_structure_here_is_ours() -> None:
    """Each role reads a file of ours under ``tests/fixtures/v0.10.7/structures/``, not ``xyz/``."""
    for pin in PINS:
        path = path_of(pin.stem)
        assert path.parent == OURS, pin.stem
        assert path.name.removesuffix(".xyz").rsplit(".", 1)[-1] in ("result", "relaxed")
    with pytest.raises(FileNotFoundError):
        our_xyz("O_13")


@pytest.mark.parametrize("pin", PINS, ids=lambda p: p.stem)
def test_sha256_equals_the_pin(pin: Pin) -> None:
    """Byte-equal to the sha256 pinned for our file (slice 04's record; R30: was the paper's)."""
    import hashlib

    digest = hashlib.sha256(path_of(pin.stem).read_bytes()).hexdigest()
    print(f"| {pin.stem} | {digest} | {pin.sha256} |")
    assert digest == pin.sha256


@pytest.mark.parametrize("pin", PINS, ids=lambda p: p.stem)
def test_file_format(pin: Pin) -> None:
    """UTF-8, LF line ends, trailing newline, an atom count, a label line and one row per atom.

    Our files carry no paper energy on their label line; the printed numbers are ``LITERATURE``.
    """
    raw = path_of(pin.stem).read_bytes()
    assert b"\r" not in raw and b"\t" not in raw and raw.endswith(b"\n")
    lines = raw.decode("utf-8").split("\n")
    assert lines.pop() == ""
    assert lines[0] == str(pin.n_atoms)
    assert len(lines) == 2 + pin.n_atoms
    assert all(ATOM.match(line) for line in lines[2:])
    assert "SCF" not in lines[1] and "Cheong" not in lines[1]


@pytest.mark.parametrize("pin", PINS, ids=lambda p: p.stem)
def test_formula_connectivity_fragments_rings(pin: Pin) -> None:
    """Formula, H degree 1, C degree >= 3, fragment count and SSSR rings, as pinned."""
    state, bonds, adjacency = perceived(pin.stem)
    assert dict(Counter(state.symbols)) == dict(pin.formula)
    for index, symbol in enumerate(state.symbols):
        if symbol == "H":
            assert len(adjacency[index]) == 1, f"H{index}"
        if symbol == "C":
            assert len(adjacency[index]) >= 3, f"C{index}"
    assert fragments(len(state.symbols), adjacency) == pin.fragments
    assert tuple(sssr(state.symbols, bonds)) == pin.rings


def test_the_enamine_pyrrolidine_is_the_pinned_ring() -> None:
    """The proline enamine's pyrrolidine is ``[0, 1, 3, 5, 11]`` (and the only ring)."""
    state, bonds, _ = perceived("proline_enamine")
    assert sssr(state.symbols, bonds) == [PYRROLIDINE_ENAMINE]


@pytest.mark.parametrize("stem", sorted(TRANSFERRING_H))
def test_active_set_holds_the_transferring_h(stem: str) -> None:
    """TJ's active sets, each containing the proton that moves (M-2); the H is a hydrogen."""
    state, _, adjacency = perceived(stem)
    active = ACTIVE[stem]
    assert len(set(active)) == len(active)
    h = TRANSFERRING_H[stem]
    assert h in active
    assert state.symbols[h] == "H"
    assert len(adjacency[h]) == 1  # bonded to one donor in the TS (the acid's, or the acceptor's)
    assert set(FORMING[stem]) <= set(active)


EXPECTED_ACTIVE = {
    "O_Anti_10": [1, 2, 3, 17, 18, 19, 20],
    "N_Anti_12": [6, 7, 8, 3, 4, 10, 11],
}


@pytest.mark.parametrize("stem", sorted(EXPECTED_ACTIVE))
def test_tjs_active_sets_are_verbatim(stem: str) -> None:
    """The two sets TJ gave are the ones the plans use, in his order."""
    assert ACTIVE[stem] == EXPECTED_ACTIVE[stem]


@pytest.mark.parametrize("stem", sorted(FORMING))
def test_forming_bond_distance_and_perception(stem: str) -> None:
    """The forming bond is a partial bond: 1.6-2.2 A at our TS (measured, not gated).

    R30: the distances moved from the paper's TSs (O-Anti-10 2.163, N-Anti-12 1.831, N-14 1.750,
    N-14' 1.775 A; the window did not) to ours (printed below).
    """
    state, _, _ = perceived(stem)
    i, j = FORMING[stem]
    distance = math.dist(state.coordinates[i], state.coordinates[j])
    assert 1.6 < distance < 2.2, (stem, distance)
    print(f"| {stem} | forming {state.symbols[i]}{i}-{state.symbols[j]}{j} | {distance:.3f} A |")


def test_the_table_of_cited_numbers_matches_sources() -> None:
    """Every printed number of ``LITERATURE`` is in ``SOURCES.md``'s table, and nothing else is."""
    lines = (DATA / "SOURCES.md").read_text(encoding="utf-8").replace("\u2212", "-").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| Role | Paper page |"))
    table = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        table.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    assert [row[0] for row in table] == [f"`{lit.stem}`" for lit in LITERATURE]
    for lit, cells in zip(LITERATURE, table, strict=True):
        assert cells[1].replace("\u2013", "-") == lit.pages, lit.stem
        assert cells[2:6] == [lit.scf, lit.zpe, lit.h_corr, lit.g_corr], lit.stem


def test_literature_g_gives_n14_prime_the_lower_dimethylamine_n_ts() -> None:
    """The paper's printed gas-phase G: N-14' lies 3.47 kcal/mol below O-13; N-14 lies 14.07 above.

    These are the printed numbers of Cheong and Houk (R31), with ΔG as in Grimme 2012. They are
    kept as literature: O-13 has no structure of ours (dropped 2026-12-21) and no plan node.
    """
    hartree = 627.5094740631
    g = {
        s: float(LIT_BY_STEM[s].g_corr) + float(LIT_BY_STEM[s].scf)
        for s in ("O_13", "N_14", "N_14_prime")
    }
    assert round((g["N_14_prime"] - g["O_13"]) * hartree, 2) == -3.47
    assert round((g["N_14"] - g["O_13"]) * hartree, 2) == 14.07


def test_enamine_is_proline_plus_propanal_minus_water() -> None:
    """Element bookkeeping of R15: enamine = proline + propanal - H2O; TS = enamine + PhNO."""
    proline = Counter({"C": 5, "H": 9, "N": 1, "O": 2})
    propanal = Counter({"C": 3, "H": 6, "O": 1})
    water = Counter({"H": 2, "O": 1})
    assert proline + propanal - water == Counter(BY_STEM["proline_enamine"].formula)
    ts = Counter(BY_STEM["proline_enamine"].formula) + Counter(BY_STEM["nitrosobenzene"].formula)
    assert ts == Counter(C14H18N2O3)


# --- The plans (R30) and the minimal one-pair cycle (R15) -----------------------------------------

SMILES = {
    "proline_enamine": "C/C=C/N1CCC[C@H]1C(=O)O",
    "nitrosobenzene": "O=Nc1ccccc1",
    "dimethylamine_enamine": "C/C=C/N(C)C",
    "propanal": "CCC=O",
    "product": "C[C@H](C=O)ONc1ccccc1",
}
"""The recipe SMILES of the three species with seeds (ours, RDKit CIP and E/Z as written); the
product is the (R) 2-(phenylaminooxy)propanal, consistent with the (R) TS labels of the paper."""

SEED_STEMS = {
    "proline_enamine": "proline_enamine",
    "nitrosobenzene": "nitrosobenzene",
    "dimethylamine_enamine": "dimethylamine_enamine",
}
CONFORMER_OPTIONS = {"n_embed": 10, "seed": 42}
"""Species conformer settings, as the v0.8.0 plans carry for their small species."""

# TS nodes: id -> (pathway label or None, [(template id, stem)], reactants)
PROLINE_REACTANTS = ["proline_enamine", "nitrosobenzene"]
DMA_REACTANTS = ["dimethylamine_enamine", "nitrosobenzene"]
TS_NODES: dict[str, tuple[str | None, list[tuple[str, str]], list[str]]] = {
    "TS_proline_O": (
        "O",
        [("O_Anti_10", "O_Anti_10"), ("O_Syn_11", "O_Syn_11")],
        PROLINE_REACTANTS,
    ),
    "TS_proline_N": ("N", [("N_Anti_12", "N_Anti_12")], PROLINE_REACTANTS),
    "TS_dma_N": (None, [("N_14_prime", "N_14_prime")], DMA_REACTANTS),
    "TS_dma_N14": (None, [("N_14", "N_14")], DMA_REACTANTS),
}
"""``TS_dma_N14`` is the fourth TS node, reported only (TJ's early row C; slice 05, T16).

``TS_dma_O`` is gone: O-13 was its only template and TJ dropped it (2026-12-21), so the plan holds
four TS nodes, not five (v0.10.7, slice 05; R30 of slice 09).
"""

ENSEMBLE_SIZES = {"gfn2": (5, 5), "uma": (10, 10)}
"""``(n_embed, n_perturb)`` of the TS ensembles per engine (slice 05, T16): UMA's are the defaults;
GFN2 takes small sizes (TJ Q-C7 A) because its Tier 5 searches run up to ~136 s each (PM2)."""


def _ring_lists(smiles: str) -> list[list[int]]:
    """SSSR rings of ``AddHs(smiles)``, the atom order a species template is in."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    return sorted(sorted(ring) for ring in (list(r) for r in Chem.GetSymmSSSR(mol)))


def _embedded(smiles: str) -> Any:
    """Our own state of a SMILES-bound species: RDKit ETKDGv3, seed 42, ``AddHs(smiles)`` order.

    No file of any paper is read (``own_plans.own_embed``, slice 05). The graph state of such a
    species only gives eta its symbols, its charge and the bonds the atom-order check perceives.
    """
    from eta_rxncat.core import MolecularState

    symbols, coords = own_embed(smiles)
    return MolecularState(
        symbols=list(symbols),
        coordinates=[[float(v) for v in row] for row in coords],
        charge=0,
        spin_multiplicity=1,
    )


def _species(node_id: str, kind: str, priority: int) -> tuple[Any, Any]:
    """The node (template in ``AddHs`` order) and binding of a SMILES-bound species."""
    from eta_rxncat.core import Component, ReactionNode, SpeciesBinding, TemplateGeometry

    smiles = SMILES[node_id]
    stem = SEED_STEMS.get(node_id)
    seeds = [plan_state(stem)] if stem else []
    state = seeds[0] if seeds else _embedded(smiles)
    node = ReactionNode(
        id=node_id,
        label=node_id,
        kind=kind,  # type: ignore[arg-type]
        priority=priority,
        templates=[
            TemplateGeometry(
                id="t1", rank=1, components=[Component(state=state, count=1, label=node_id)]
            )
        ],
    )
    binding = SpeciesBinding(
        node_id=node_id,
        template_id="t1",
        component_index=0,
        smiles=smiles,
        seed_geometries=seeds,
        conformer_options=dict(CONFORMER_OPTIONS),
        spectator_rings=_ring_lists(smiles),
    )
    return node, binding


def _rings_si(stem: str) -> list[list[int]]:
    """The SSSR rings of one of our structures in file order (a TS template's atom indices)."""
    return [list(r) for r in BY_STEM[stem].rings]


def tier5_plan(engine: str) -> Any:
    """The Tier 5 plan of one engine: proline O vs N, the dimethylamine pair and the cycle.

    The proline TSs carry the ``O`` and ``N`` pathway labels, so the plan's one selectivity
    (``regio``) scores proline O against N; the dimethylamine TSs are unlabelled because a plan
    scores one selectivity over one reactant set. ``O-Syn-11`` is the rank-2 template of the proline
    O node: it is tried only when O-Anti-10 cannot be built, and the TS record names the template.
    ``N-14`` (unprimed) is the unlabelled fifth TS node ``TS_dma_N14``, reported only (slice 05,
    T16); ``N-14'`` stays the dimethylamine N pathway. The TS ensembles use ``ENSEMBLE_SIZES``.
    """
    from e2e_env import engine_for

    from eta_rxncat.core import (
        Component,
        CycleSpec,
        CycleState,
        FreeSpecies,
        ReactionGraph,
        ReactionNode,
        RunPlan,
        TemplateGeometry,
        TSBinding,
        TSEnsembleOptions,
        TSTemplateBinding,
    )

    if engine not in ENGINE_NAMES:
        raise ValueError(f"engine must be one of {sorted(ENGINE_NAMES)}, got {engine!r}")
    nodes: list[Any] = []
    bindings: list[Any] = []
    for node_id, kind, priority in (
        ("proline_enamine", "reactant", 1),
        ("nitrosobenzene", "reactant", 1),
        ("dimethylamine_enamine", "reactant", 1),
        ("propanal", "reactant", 1),
        ("product", "product", 2),
    ):
        node, binding = _species(node_id, kind, priority)
        nodes.append(node)
        bindings.append(binding)
    ts_bindings: list[Any] = []
    for node_id, (pathway, templates, reactants) in TS_NODES.items():
        nodes.append(
            ReactionNode(
                id=node_id,
                label=node_id,
                kind="transition_state",
                priority=1,
                pathway=pathway,
                templates=[
                    TemplateGeometry(
                        id=template_id,
                        rank=rank,
                        components=[Component(state=read_state(stem), count=1, label=None)],
                    )
                    for rank, (template_id, stem) in enumerate(templates, start=1)
                ],
            )
        )
        ts_bindings.append(
            TSBinding(
                node_id=node_id,
                templates=[
                    TSTemplateBinding(
                        template_id=template_id,
                        forming_bonds=[FORMING[stem]],
                        constrained_core=list(ACTIVE[stem]),
                        spectator_rings=_rings_si(stem),
                        allowed_h_moves=([PROLINE_PROTON[stem]] if stem in PROLINE_PROTON else []),
                    )
                    for template_id, stem in templates
                ],
                reactant_node_ids=list(reactants),
            )
        )
    stage, runtime = engine_for(ENGINE_NAMES[engine])
    cycle = CycleSpec(
        id=CYCLE_ID,
        states=[
            CycleState(
                node_id="proline_enamine",
                kind="intermediate",
                free_species=[FreeSpecies(node_id="nitrosobenzene", count=1)],
            ),
            CycleState(node_id="TS_proline_O", kind="transition_state"),
        ],
        overall_reactants=[
            FreeSpecies(node_id="propanal", count=1),
            FreeSpecies(node_id="nitrosobenzene", count=1),
        ],
        overall_products=[FreeSpecies(node_id="product", count=1)],
    )
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": ReactionGraph(schema_version=1, name="e2e9_tier5", nodes=nodes),
            "levels": [
                {
                    "id": engine,
                    "engine_stage": stage,
                    "engine_runtime": runtime,
                    "optimizer": "geometric",
                }
            ],
            "opt_level_ids": [engine],
            "species": bindings,
            "ts": ts_bindings,
            "ensemble_options": TSEnsembleOptions(
                n_embed=ENSEMBLE_SIZES[engine][0], n_perturb=ENSEMBLE_SIZES[engine][1]
            ),
            "cycles": [cycle],
            "selectivity_kind": "regio",
        }
    )


def crest_plan() -> Any:
    """``t5.uma`` with CREST as the TS sampler and nothing else changed (v0.10.0, slice 12)."""
    plan = tier5_plan("uma")
    options = plan.ensemble_options.model_copy(update={"sampler": "crest"})
    return plan.model_copy(update={"ensemble_options": options})


CREST_STEM = "crest.uma"
"""The stem of the CREST twin: ``t5.crest.uma.plan.yaml``."""


def plan_text(engine: str) -> str:
    """The bytes of ``t5.<engine>.plan.yaml``: the whole plan, seeds embedded.

    A seed of ours is stored in the order of its recipe SMILES and the plan binds the
    ``AddHs(smiles)`` order (``our_seeds.read_state``), so no seed is a path (v0.10.7, slice 09).
    ``engine`` may be ``crest.uma`` for the CREST twin.
    """
    crest = engine == CREST_STEM
    plan = crest_plan() if crest else tier5_plan(engine)
    data = plan.model_dump(mode="json")
    if crest:
        header = (
            "# t5.crest.uma: t5.uma.plan.yaml with CREST as the TS sampler (v0.10.0 R30): the\n"
            "# same graph, level, bindings and cycle; only ensemble_options.sampler differs.\n"
            "# Generated by tests/e2e/test_e2e9_tier5_data.py with eta's own structures\n"
            "# (v0.10.7); do not edit.\n"
            "# Provenance and citations: SOURCES.md.\n"
        )
    else:
        header = (
            f"# t5.{engine}: generated by tests/e2e/test_e2e9_tier5_data.py with eta's own\n"
            "# structures (v0.10.7); do not edit. Provenance and citations: SOURCES.md.\n"
        )
    return header + yaml.safe_dump(data, sort_keys=False, width=100, default_flow_style=None)


def _plan_path(engine: str) -> Path:
    return DATA / f"t5.{engine}.plan.yaml"


PLAN_STEMS = (*ENGINES, CREST_STEM)
"""The three committed Tier 5 plans: GFN2, UMA and the CREST twin of UMA."""


def _without_embedded_coordinates(text: str) -> Any:
    """The plan document with the two RDKit-embedded templates' coordinates blanked.

    Propanal and the product have no Supporting Information geometry; their template coordinates
    come from an RDKit embedding that is not guaranteed to be identical across RDKit versions. Their
    atoms, bonds and order are checked by binding; everything else must match byte for byte.
    """
    data = yaml.safe_load(text)
    for node in data["graph"]["nodes"]:
        if node["id"] in {"propanal", "product"}:
            for template in node["templates"]:
                for component in template["components"]:
                    component["state"]["coordinates"] = []
    return data


def _built(stem: str) -> Any:
    """The builder's plan for a committed stem (``gfn2``, ``uma`` or ``crest.uma``)."""
    return crest_plan() if stem == CREST_STEM else tier5_plan(stem)


@pytest.mark.parametrize("engine", PLAN_STEMS)
def test_regeneration_gives_the_committed_plan(engine: str) -> None:
    """The builder renders the committed file (the embedded coordinates aside, see above)."""
    rendered = plan_text(engine)
    committed = _plan_path(engine).read_text(encoding="utf-8")
    header = [line for line in rendered.splitlines() if line.startswith("#")]
    assert header == [line for line in committed.splitlines() if line.startswith("#")]
    assert _without_embedded_coordinates(rendered) == _without_embedded_coordinates(committed)


def test_the_crest_twin_differs_from_t5_uma_in_the_sampler_only() -> None:
    """``t5.crest.uma`` is ``t5.uma`` with ``ensemble_options.sampler`` set to ``crest``."""
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    uma = load_run_plan(_plan_path("uma")).model_dump(mode="json")
    crest = load_run_plan(_plan_path(CREST_STEM)).model_dump(mode="json")
    assert crest["ensemble_options"].pop("sampler") == "crest"
    assert uma["ensemble_options"].pop("sampler", None) != "crest"
    assert crest == uma


@pytest.mark.parametrize("engine", PLAN_STEMS)
def test_plan_loads_binds_and_round_trips(engine: str) -> None:
    """The file loads to the builder's plan, binds offline, passes pre-run checks, round-trips."""
    from eta_rxncat.core import RunPlan
    from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
    from eta_rxncat.orchestrator.scheduler import _check_plan

    plan = load_run_plan(_plan_path(engine))
    assert plan == _built(engine)
    bound = bind_plan(plan)
    _check_plan(bound)
    assert sorted([*bound.species, *bound.ts]) == sorted(n.id for n in plan.graph.nodes)
    again = RunPlan.model_validate_json(plan.model_dump_json())
    assert again == plan
    print(
        f"| t5.{engine} | species {sorted(bound.species)} | ts {sorted(bound.ts)} "
        f"| cycles {[c.id for c in bound.cycles]} |"
    )


@pytest.mark.parametrize("engine", ENGINES)
def test_plan_shape(engine: str) -> None:
    """Pathways, selectivity kind, rank-2 O-Syn-11, forming bonds, cores and spectator rings."""
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    plan = load_run_plan(_plan_path(engine))
    assert plan.selectivity_kind == "regio"
    assert [lv.id for lv in plan.levels] == [engine]
    assert plan.topology_policy == "gate"
    labels = {n.id: n.pathway for n in plan.graph.nodes if n.kind == "transition_state"}
    assert labels == {
        "TS_proline_O": "O",
        "TS_proline_N": "N",
        "TS_dma_N": None,
        "TS_dma_N14": None,
    }
    ts = {b.node_id: b for b in plan.ts}
    assert [t.template_id for t in ts["TS_proline_O"].templates] == ["O_Anti_10", "O_Syn_11"]
    for node_id, (_, templates, reactants) in TS_NODES.items():
        assert ts[node_id].reactant_node_ids == reactants
        for template, (_, stem) in zip(ts[node_id].templates, templates, strict=True):
            assert template.forming_bonds == [FORMING[stem]]
            assert template.constrained_core == ACTIVE[stem]
            assert template.spectator_rings == _rings_si(stem)
            node = next(n for n in plan.graph.nodes if n.id == node_id)
            geometry = {t.id: t for t in node.templates}[template.template_id]
            assert geometry.components[0].state == read_state(stem)
            assert template.allowed_h_moves == (
                [PROLINE_PROTON[stem]] if stem in PROLINE_PROTON else []
            )
    assert "TS_dma_O" not in ts and "TS_dma_O" not in labels
    assert ts["TS_dma_N14"].templates[0].template_id == "N_14"
    assert [t.template_id for t in ts["TS_dma_N"].templates] == ["N_14_prime"]
    options = plan.ensemble_options
    assert (options.n_embed, options.n_perturb) == ENSEMBLE_SIZES[engine]
    rings = {b.node_id: b.spectator_rings for b in plan.species}
    assert len(rings["proline_enamine"]) == 1 and len(rings["nitrosobenzene"]) == 1
    assert len(rings["product"]) == 1
    assert rings["propanal"] == [] and rings["dimethylamine_enamine"] == []


@pytest.mark.parametrize("engine", PLAN_STEMS)
def test_plan_holds_no_absolute_path(engine: str) -> None:
    """No string is absolute or names the checkout; every seed is embedded, none is a path."""
    text = _plan_path(engine).read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    assert str(DATA.parents[2]) not in text

    def strings(value: Any) -> list[str]:
        if isinstance(value, str):
            return [value]
        if isinstance(value, dict):
            return [s for k, v in value.items() for s in (*strings(k), *strings(v))]
        if isinstance(value, list):
            return [s for item in value for s in strings(item)]
        return []

    assert not [s for s in strings(data) if os.path.isabs(s)]
    assert not [b for b in data["species"] if "seed_xyz" in b]
    seeded = sorted(b["node_id"] for b in data["species"] if b.get("seed_geometries"))
    assert seeded == sorted(SEED_STEMS)
    assert "xyz/" not in text


@pytest.mark.parametrize("engine", PLAN_STEMS)
def test_species_templates_match_their_smiles_and_the_seeds(engine: str) -> None:
    """Each species template is the SMILES graph in ``AddHs`` order; seeds are our structures."""
    from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan

    bound = bind_plan(load_run_plan(_plan_path(engine)))
    for stem in SEED_STEMS.values():
        (item,) = bound.species[stem]
        (seed,) = item.spec.seed_geometries
        assert seed == plan_state(stem)
    assert not bound.species["propanal"][0].spec.seed_geometries
    assert not bound.species["product"][0].spec.seed_geometries


def _fake_free_energies(plan: Any) -> dict[str, float]:
    """Fake G (Eh): a per-element sum, plus a node offset that makes the cycle exergonic."""
    per_element = {"C": -38.0, "H": -0.5, "N": -54.0, "O": -75.0}
    offsets = {"TS_proline_O": 0.030, "product": -0.010}
    out: dict[str, float] = {}
    for node in plan.graph.nodes:
        counts = node.templates[0].element_counts
        out[node.id] = sum(per_element[e] * n for e, n in counts.items()) + offsets.get(node.id, 0)
    return out


def _compositions(plan: Any) -> dict[str, Any]:
    from eta_rxncat.orchestrator.energetic_span import NodeComposition

    return {
        n.id: NodeComposition(tuple(n.templates[0].element_counts.elements()), 0)
        for n in plan.graph.nodes
    }


@pytest.mark.parametrize("engine", ENGINES)
def test_minimal_one_pair_cycle_passes_the_mass_balance(engine: str) -> None:
    """Fake energies: the plan binds, ``analyze_cycle`` does not refuse and reports dG_r."""
    from eta_rxncat.orchestrator.energetic_span import analyze_cycle
    from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan

    plan = load_run_plan(_plan_path(engine))
    bound = bind_plan(plan)  # R13: every state has the first state's composition; overall balances
    (cycle,) = bound.cycles
    assert cycle.id == CYCLE_ID
    assert [(s.node_id, s.kind) for s in cycle.states] == [
        ("proline_enamine", "intermediate"),
        ("TS_proline_O", "transition_state"),
    ]
    thermo = plan.graph.thermo
    result = analyze_cycle(
        cycle,
        _fake_free_energies(plan),
        composition_by_node=_compositions(plan),
        energy_level_id=engine,
        temperature_k=thermo.temperature_k,
        thermo_config=thermo,
    )
    assert result.refused_reason is None
    assert result.delta_g_rxn_kcal_mol is not None and result.delta_g_rxn_kcal_mol < 0
    assert result.tdi_node_id == "proline_enamine" and result.tdts_node_id == "TS_proline_O"
    assert result.g_rel_kcal_mol_by_state["proline_enamine"] == 0.0
    assert result.energetic_span_kcal_mol == pytest.approx(0.030 * 627.5094740631, rel=1e-9)
    print(
        f"| t5.{engine} | {CYCLE_ID} | dG_r {result.delta_g_rxn_kcal_mol:.4f} | "
        f"span {result.energetic_span_kcal_mol:.4f} | refused {result.refused_reason} |"
    )


def test_the_cycle_without_its_free_nitrosobenzene_is_refused() -> None:
    """The mass balance is real: drop PhNO from I0 and binding names the mismatch."""
    from eta_rxncat.core import CycleSpec, CycleState
    from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan

    plan = tier5_plan("gfn2")
    (cycle,) = plan.cycles
    broken = CycleSpec(
        id=cycle.id,
        states=[
            CycleState(node_id=cycle.states[0].node_id, kind="intermediate"),
            cycle.states[1],
        ],
        overall_reactants=cycle.overall_reactants,
        overall_products=cycle.overall_products,
    )
    with pytest.raises(PlanBindingError) as caught:
        bind_plan(plan.model_copy(update={"cycles": [broken]}))
    assert "composition_mismatch" in str(caught.value)


def main() -> None:
    """Rewrite the three committed plans (GFN2, UMA and the CREST twin)."""
    DATA.mkdir(parents=True, exist_ok=True)
    for engine in PLAN_STEMS:
        path = _plan_path(engine)
        path.write_text(plan_text(engine), encoding="utf-8", newline="\n")
        print(path)


if __name__ == "__main__":
    main()
