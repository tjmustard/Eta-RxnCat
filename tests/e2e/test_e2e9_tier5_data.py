"""Tier 5 data of v0.9.0 (slice 02, mission R13-R16, R30, R31, R15): the checker and the plans.

Nine structures of Cheong & Houk, *J. Am. Chem. Soc.* 2004, 126, 13912-13913 (DOI
10.1021/ja0464746), Supporting Information, are committed in ``data/e2e9/xyz/``. This module checks
them offline and without an engine: every file equals the sha256 pinned by the mission, its header
energies equal the SI's printed values (hard-coded here, not read back from the file), and the
structure has the formula, connectivity, fragments and rings the pins state. It also holds the two
Tier 5 ``RunPlan`` builders (``python tests/e2e/test_e2e9_tier5_data.py`` rewrites
``data/e2e9/t5.<engine>.plan.yaml``) and proves, with fake energies, that the plan binds and that
the minimal one-pair cycle passes ``analyze_cycle``'s mass balance.

ΔG values named in comments follow Grimme, *Chem. Eur. J.* 2012, 18, 9955 (DOI
10.1002/chem.201200497). Provenance of every file is in ``data/e2e9/SOURCES.md``.
"""

import hashlib
import math
import os
import re
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from rdkit import Chem
from rdkit.Chem import AllChem

DATA = Path(__file__).parent / "data" / "e2e9"
XYZ = DATA / "xyz"
ENGINES = ("gfn2", "uma")
ENGINE_NAMES = {"gfn2": "xtb", "uma": "uma"}
"""Plan engine name -> the ``e2e_env`` level definition."""

CYCLE_ID = "minimal_one_pair_cycle"
"""The name of the one-pair cycle everywhere (mission R15)."""


@dataclass(frozen=True)
class Pin:
    """What the mission pins for one SI structure."""

    stem: str
    label: str
    pages: str
    n_atoms: int
    formula: Mapping[str, int]
    scf: str
    zpe: str
    h_corr: str
    g_corr: str
    fragments: int
    rings: tuple[tuple[int, ...], ...]
    sha256: str


C14H18N2O3 = {"C": 14, "H": 18, "N": 2, "O": 3}
C11H16N2O = {"C": 11, "H": 16, "N": 2, "O": 1}

PINS: tuple[Pin, ...] = (
    Pin(
        "proline_enamine",
        "Proline enamine of propanal (anti, E)",
        "10-11",
        24,
        {"C": 8, "H": 13, "N": 1, "O": 2},
        "-517.868176899",
        "0.206776",
        "0.218746",
        "0.169482",
        1,
        ((0, 1, 3, 5, 11),),
        "03d92e7812a5cf79aa34cd51fc2c6bfd8a7e53c9e51e5f59fba15cf6a6efb386",
    ),
    Pin(
        "nitrosobenzene",
        "Nitrosobenzene monomer",
        "11",
        13,
        {"C": 6, "H": 5, "N": 1, "O": 1},
        "-361.539779377",
        "0.097589",
        "0.104709",
        "0.067192",
        1,
        ((2, 3, 4, 5, 6, 7),),
        "a67a13c8ce5b6d23c82b360a3b131219ffd482a5a20444a7a2860669456bce7d",
    ),
    Pin(
        "O_Anti_10",
        "TS (R)-O-Anti-10",
        "1",
        37,
        C14H18N2O3,
        "-879.400303424",
        "0.305039",
        "0.323387",
        "0.258334",
        2,
        ((3, 4, 5, 6, 7), (24, 25, 26, 27, 28, 29)),
        "2cd7d2049e5f22a449131957639376e5c79ec29ab8020002b5ee27bcc23c363d",
    ),
    Pin(
        "N_Anti_12",
        "TS (R)-N-Anti-12",
        "5",
        37,
        C14H18N2O3,
        "-879.397947055",
        "0.307137",
        "0.324801",
        "0.262614",
        1,
        ((0, 6, 23, 26, 29), (12, 13, 15, 17, 19, 21)),
        "8409539283a881a74e85c7045e707a79d4286a53aa29f5089cc6419b2041508e",
    ),
    Pin(
        "O_Syn_11",
        "TS (R)-O-Syn-11",
        "2-3",
        37,
        C14H18N2O3,
        "-879.394276680",
        "0.304734",
        "0.323064",
        "0.257437",
        2,
        ((3, 4, 5, 6, 7), (21, 22, 23, 24, 25, 26)),
        "37b8745e9a9478cefff0799588adef9aebdc791fc3e923d0a17815b6033b9d4a",
    ),
    Pin(
        "dimethylamine_enamine",
        "Dimethylamine enamine of propanal (E)",
        "11",
        17,
        {"C": 5, "H": 11, "N": 1},
        "-251.879305004",
        "0.154548",
        "0.163283",
        "0.123352",
        1,
        (),
        "c5a0d7307043e7b567e9a24d0965fff8d4ba233379478feb3052634a4fede2ab",
    ),
    Pin(
        "O_13",
        "TS O-13",
        "10",
        30,
        C11H16N2O,
        "-613.392845232",
        "0.254069",
        "0.269234",
        "0.213138",
        1,
        ((15, 16, 17, 18, 19, 20),),
        "e1c85604ba71b1a89752a0b24a0a6fd9599f0e1489e1f1ec42282cc958830319",
    ),
    Pin(
        "N_14",
        "TS N-14",
        "10",
        30,
        C11H16N2O,
        "-613.369373235",
        "0.253959",
        "0.269223",
        "0.212086",
        1,
        ((8, 9, 10, 11, 12, 13),),
        "d8654c8696079b53314bf3f5dc1288cd891869b12c75c0f61781f54992a9a21d",
    ),
    Pin(
        "N_14_prime",
        "TS N-14'",
        "10",
        30,
        C11H16N2O,
        "-613.399741147",
        "0.254954",
        "0.269840",
        "0.214511",
        1,
        ((8, 9, 10, 11, 12, 13),),
        "0988c3cd15dc9c913823544e752881ebb837d08c947de30866111bcd311174cf",
    ),
)
BY_STEM = {p.stem: p for p in PINS}

ATOM = re.compile(r"^([A-Z][a-z]?) (-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+)$")
HEADER = re.compile(
    r"^(?P<label>.+) - Cheong & Houk JACS 2004 SI p\.(?P<pages>[0-9-]+) - "
    r"SCF E = (?P<scf>-?\d+\.\d+) ZPE = (?P<zpe>-?\d+\.\d+) H\(corr\) = (?P<h>-?\d+\.\d+) "
    r"G\(corr\) = (?P<g>-?\d+\.\d+) Hartree$"
)

# Indices are 0-based in SI file order. TJ's active sets (mission R14); the transferring H is the
# acid proton: H18 (on N20) in O-Anti-10 and H4 (on O3) in N-Anti-12 (M-2).
ACTIVE = {
    "O_Anti_10": [1, 2, 3, 17, 18, 19, 20],
    "N_Anti_12": [6, 7, 8, 3, 4, 10, 11],
    # Builder's choice (same pattern: the enamine C=C-N, the forming-bond atoms, the acid H and O):
    "O_Syn_11": [1, 2, 3, 17, 18, 19, 20],
    # No acid in the dimethylamine TSs: enamine N and C=C, the nitroso N and O.
    "O_13": [0, 9, 11, 13, 14],
    "N_14": [0, 1, 2, 4, 5],
    "N_14_prime": [0, 1, 2, 4, 5],
}
TRANSFERRING_H = {"O_Anti_10": 18, "N_Anti_12": 4}
FORMING = {
    "O_Anti_10": (1, 19),
    "N_Anti_12": (8, 10),
    "O_Syn_11": (1, 18),
    "O_13": (11, 13),
    "N_14": (2, 4),
    "N_14_prime": (2, 4),
}
PYRROLIDINE_ENAMINE = (0, 1, 3, 5, 11)


# --- Reading and perceiving the committed files ---------------------------------------------------


def read_text(stem: str) -> str:
    """The file's text, decoded as UTF-8 (strict)."""
    return (XYZ / f"{stem}.xyz").read_bytes().decode("utf-8")


def read_state(stem: str) -> Any:
    """The structure of ``<stem>.xyz`` as a neutral singlet ``MolecularState``."""
    from eta_rxncat.core import MolecularState

    lines = read_text(stem).splitlines()
    rows = [ATOM.match(line) for line in lines[2 : 2 + int(lines[0])]]
    assert all(rows), stem
    return MolecularState(
        symbols=[m.group(1) for m in rows if m],
        coordinates=[[float(m.group(k)) for k in (2, 3, 4)] for m in rows if m],
        charge=0,
        spin_multiplicity=1,
    )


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


def test_the_directory_holds_the_nine_files() -> None:
    """Nine XYZ files, the plans, the sources file; nothing else."""
    assert sorted(p.name for p in XYZ.iterdir()) == sorted(f"{p.stem}.xyz" for p in PINS)
    top = sorted(p.name for p in DATA.iterdir())
    # slice 05 adds the Tier 1-3 plans beside the Tier 5 ones (five_tier.py renders them)
    plans = [f"t{n}.{e}.plan.yaml" for n in (1, 2, 3, 5) for e in ("gfn2", "uma")]
    plans += [f"t2.{e}.gas.plan.yaml" for e in ("gfn2", "uma")]
    # v0.10.0 slice 12 adds the CREST twin of the Tier 5 UMA plan
    plans += ["t5.crest.uma.plan.yaml"]
    assert top == sorted(["SOURCES.md", "xyz", *plans])


@pytest.mark.parametrize("pin", PINS, ids=lambda p: p.stem)
def test_sha256_equals_the_pin(pin: Pin) -> None:
    """Byte-equal to the sha256 the mission pinned from the first transcription (H-2)."""
    digest = hashlib.sha256((XYZ / f"{pin.stem}.xyz").read_bytes()).hexdigest()
    print(f"| {pin.stem}.xyz | {digest} | {pin.sha256} |")
    assert digest == pin.sha256


@pytest.mark.parametrize("pin", PINS, ids=lambda p: p.stem)
def test_file_format_and_header_energies(pin: Pin) -> None:
    """UTF-8, LF line ends, trailing newline, single spaces; header energies equal the SI's."""
    raw = (XYZ / f"{pin.stem}.xyz").read_bytes()
    assert b"\r" not in raw and b"\t" not in raw and raw.endswith(b"\n")
    lines = raw.decode("utf-8").split("\n")
    assert lines.pop() == ""
    assert lines[0] == str(pin.n_atoms)
    assert len(lines) == 2 + pin.n_atoms
    assert all(ATOM.match(line) for line in lines[2:])
    match = HEADER.match(lines[1])
    assert match, lines[1]
    got = match.groupdict()
    assert got["label"] == pin.label
    assert got["pages"] == pin.pages
    assert (got["scf"], got["zpe"], got["h"], got["g"]) == (
        pin.scf,
        pin.zpe,
        pin.h_corr,
        pin.g_corr,
    )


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
    """The forming bond is a partial bond: 1.6-2.2 A at the SI geometry (measured, not gated)."""
    state, _, _ = perceived(stem)
    i, j = FORMING[stem]
    distance = math.dist(state.coordinates[i], state.coordinates[j])
    assert 1.6 < distance < 2.2, (stem, distance)
    print(f"| {stem} | forming {state.symbols[i]}{i}-{state.symbols[j]}{j} | {distance:.3f} A |")


def test_n14_prime_is_the_lower_dimethylamine_n_ts() -> None:
    """Gas-phase header G: N-14' lies 3.47 kcal/mol below O-13; N-14 lies 14.07 above (R31)."""
    hartree = 627.5094740631
    g = {
        s: float(BY_STEM[s].g_corr) + float(BY_STEM[s].scf) for s in ("O_13", "N_14", "N_14_prime")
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
"""Derived from the SI geometries (RDKit ``DetermineBonds``, 3D stereo) for the three with seeds;
the product is the (R) 2-(phenylaminooxy)propanal (RDKit CIP), consistent with the (R) TS labels."""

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
    "TS_dma_O": (None, [("O_13", "O_13")], DMA_REACTANTS),
    "TS_dma_N": (None, [("N_14_prime", "N_14_prime")], DMA_REACTANTS),
    "TS_dma_N14": (None, [("N_14", "N_14")], DMA_REACTANTS),
}
"""``TS_dma_N14`` is the fifth TS node, reported only (TJ's early row C; slice 05, T16)."""

ENSEMBLE_SIZES = {"gfn2": (5, 5), "uma": (10, 10)}
"""``(n_embed, n_perturb)`` of the TS ensembles per engine (slice 05, T16): UMA's are the defaults;
GFN2 takes small sizes (TJ Q-C7 A) because its Tier 5 searches run up to ~136 s each (PM2)."""


def _ring_lists(smiles: str) -> list[list[int]]:
    """SSSR rings of ``AddHs(smiles)``, the atom order a species template is in."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    return sorted(sorted(ring) for ring in (list(r) for r in Chem.GetSymmSSSR(mol)))


def _embedded(smiles: str) -> Any:
    """A deterministic RDKit conformer of ``AddHs(smiles)`` (seed 42, MMFF) as a state."""
    from eta_rxncat.core import MolecularState

    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(mol, randomSeed=42) == 0
    AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
    xyz = mol.GetConformer().GetPositions()
    return MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=[[round(float(v), 6) for v in row] for row in xyz],
        charge=0,
        spin_multiplicity=1,
    )


def _species(node_id: str, kind: str, priority: int) -> tuple[Any, Any]:
    """The node (template in ``AddHs`` order) and binding of a SMILES-bound species."""
    from eta_rxncat.core import Component, ReactionNode, SpeciesBinding, TemplateGeometry
    from eta_rxncat.orchestrator.run_plan import smiles_ordered

    smiles = SMILES[node_id]
    stem = SEED_STEMS.get(node_id)
    seeds = [read_state(stem)] if stem else []
    state = smiles_ordered(seeds[0], smiles) if seeds else _embedded(smiles)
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
    """The SSSR rings of an SI structure in file order (a TS template's atom indices)."""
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


def plan_text(engine: str) -> str:
    """The bytes of ``t5.<engine>.plan.yaml``: seeds as ``seed_xyz`` paths, the graph embedded."""
    data = tier5_plan(engine).model_dump(mode="json")
    species = []
    for binding in data["species"]:
        entry = {k: v for k, v in binding.items() if k != "seed_geometries"}
        stem = SEED_STEMS.get(binding["node_id"])
        if stem:
            entry["seed_xyz"] = [f"xyz/{stem}.xyz"]
        species.append(entry)
    data["species"] = species
    header = (
        f"# t5.{engine}: generated by tests/e2e/test_e2e9_tier5_data.py; do not edit.\n"
        "# Provenance and citations: SOURCES.md.\n"
    )
    return header + yaml.safe_dump(data, sort_keys=False, width=100, default_flow_style=None)


def _plan_path(engine: str) -> Path:
    return DATA / f"t5.{engine}.plan.yaml"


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


@pytest.mark.parametrize("engine", ENGINES)
def test_regeneration_gives_the_committed_plan(engine: str) -> None:
    """The builder renders the committed file (the embedded coordinates aside, see above)."""
    rendered = plan_text(engine)
    committed = _plan_path(engine).read_text(encoding="utf-8")
    assert rendered.splitlines()[:2] == committed.splitlines()[:2]
    assert _without_embedded_coordinates(rendered) == _without_embedded_coordinates(committed)


@pytest.mark.parametrize("engine", ENGINES)
def test_plan_loads_binds_and_round_trips(engine: str) -> None:
    """The file loads to the builder's plan, binds offline, passes pre-run checks, round-trips."""
    from eta_rxncat.core import RunPlan
    from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
    from eta_rxncat.orchestrator.scheduler import _check_plan

    plan = load_run_plan(_plan_path(engine))
    assert plan == tier5_plan(engine)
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
        "TS_dma_O": None,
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
    assert ts["TS_dma_N14"].templates[0].template_id == "N_14"
    assert [t.template_id for t in ts["TS_dma_N"].templates] == ["N_14_prime"]
    options = plan.ensemble_options
    assert (options.n_embed, options.n_perturb) == ENSEMBLE_SIZES[engine]
    rings = {b.node_id: b.spectator_rings for b in plan.species}
    assert len(rings["proline_enamine"]) == 1 and len(rings["nitrosobenzene"]) == 1
    assert len(rings["product"]) == 1
    assert rings["propanal"] == [] and rings["dimethylamine_enamine"] == []


@pytest.mark.parametrize("engine", ENGINES)
def test_plan_holds_no_absolute_path(engine: str) -> None:
    """No string is absolute or names the checkout; seeds are existing files in ``xyz/``."""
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
    seeds = [rel for binding in data["species"] for rel in binding.get("seed_xyz", [])]
    assert sorted(seeds) == sorted(f"xyz/{s}.xyz" for s in SEED_STEMS.values())
    for rel in seeds:
        assert (DATA / rel).is_file(), rel


@pytest.mark.parametrize("engine", ENGINES)
def test_species_templates_match_their_smiles_and_the_seeds(engine: str) -> None:
    """Each species template is the SMILES graph in ``AddHs`` order; seeds are the SI structures."""
    from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan

    bound = bind_plan(load_run_plan(_plan_path(engine)))
    for stem in SEED_STEMS.values():
        (item,) = bound.species[stem]
        (seed,) = item.spec.seed_geometries
        assert seed == read_state(stem)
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
    """Rewrite both committed plans."""
    DATA.mkdir(parents=True, exist_ok=True)
    for engine in ENGINES:
        path = _plan_path(engine)
        path.write_text(plan_text(engine), encoding="utf-8", newline="\n")
        print(path)


if __name__ == "__main__":
    main()
