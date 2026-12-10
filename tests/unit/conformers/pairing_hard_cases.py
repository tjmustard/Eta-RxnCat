"""Pairing hard cases II and the CX3 rotor models (OPR.0.10.5.5, ADR-0098, ADR-0105).

Every structure is built here from stated geometry, or embedded by RDKit with a fixed seed. Nothing
is read from a third party. Each case returns a reference and an ``other`` structure that has
already been given a proper rigid move (a rotation and a translation), so the fit must absorb it.

The verdicts the tests pin were computed from ADR-0098's numbers before the tests were written
(red team M-5), and are recorded with their RMSD, largest displacement and guard verdict in the
slice proof.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from pairing_cases import embedded, neighbours, random_rigid, rigid_frame, turn_group
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolTransforms

Array = NDArray[np.float64]
Bond = tuple[int, int]

RIGID_SEED = 20261210


@dataclass(frozen=True)
class HardCase:
    """One hard case: the graph, the reference and the rigidly moved other structure."""

    name: str
    symbols: list[str]
    bonds: list[Bond]
    reference: Array
    other: Array


def _moved(xyz: Array, seed: int = RIGID_SEED) -> Array:
    """Return ``xyz`` under a fixed random proper rotation and translation."""
    return random_rigid(xyz, np.random.default_rng(seed))


# --- ML6, near-spherical ---------------------------------------------------------------------

ML6_BOND = 2.0
OCTAHEDRON = np.array(
    [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=np.float64
)
ML6_PERMUTATION = (2, 4, 0, 5, 1, 3)
"""A relabelling of the six ligand positions that is not a rotation of the octahedron."""


def ml6() -> tuple[list[str], list[Bond], Array]:
    """FeF6: Fe at the origin (atom 0), six F at 2.0 A on the axes (atoms 1-6)."""
    xyz = np.vstack([np.zeros((1, 3)), ML6_BOND * OCTAHEDRON])
    return ["Fe"] + ["F"] * 6, [(0, k) for k in range(1, 7)], xyz


def ml6_permuted() -> HardCase:
    """The six F positions relabelled (``ML6_PERMUTATION``): the same point set."""
    symbols, bonds, xyz = ml6()
    other = xyz.copy()
    other[1:] = xyz[1:][list(ML6_PERMUTATION)]
    return HardCase("ML6 ligand permutation", symbols, bonds, xyz, _moved(other))


def ml6_displaced(shift: float) -> HardCase:
    """One F (atom 1, on +x) moved ``shift`` A sideways (along +y), the bond nearly unchanged."""
    symbols, bonds, xyz = ml6()
    other = xyz.copy()
    other[1] = other[1] + np.array([0.0, shift, 0.0])
    return HardCase(f"ML6 one F moved {shift:g} A", symbols, bonds, xyz, _moved(other))


# --- the BINOL atropisomer pair -----------------------------------------------------------------

BINOL_SMILES = "Oc1ccc2ccccc2c1-c1c(O)ccc2ccccc12"
BINOL_DIHEDRAL = 70.0


def binol_pair() -> HardCase:
    """BINOL at a +70 deg C2-C1-C1'-C2' dihedral, and its mirror image (-70 deg).

    Embedded by RDKit (seed 7), the biaryl dihedral set to +70 deg, then reflected through the
    yz plane for the other atropisomer, which is given a rigid move.
    """
    mol = Chem.AddHs(Chem.MolFromSmiles(BINOL_SMILES))
    AllChem.EmbedMolecule(mol, randomSeed=7)
    i, j, k, m = binol_axis(mol)
    conf = mol.GetConformer()
    rdMolTransforms.SetDihedralDeg(conf, i, j, k, m, BINOL_DIHEDRAL)
    xyz = np.asarray(conf.GetPositions(), dtype=np.float64)
    mirror = xyz * np.array([-1.0, 1.0, 1.0])
    symbols = [a.GetSymbol() for a in mol.GetAtoms()]
    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol.GetBonds()]
    return HardCase("BINOL +70 / -70 deg", symbols, bonds, xyz, _moved(mirror))


def binol_axis(mol: Chem.Mol) -> tuple[int, int, int, int]:
    """Return the C2-C1-C1'-C2' atoms: the aryl-aryl bond and the C-OH carbon on each side."""
    bond = next(
        b
        for b in mol.GetBonds()
        if not b.IsInRing() and b.GetBeginAtom().GetSymbol() == b.GetEndAtom().GetSymbol() == "C"
    )
    a, b = bond.GetBeginAtom(), bond.GetEndAtom()

    def c_oh(atom: Chem.Atom, other: Chem.Atom) -> int:
        return next(
            n.GetIdx()
            for n in atom.GetNeighbors()
            if n.GetIdx() != other.GetIdx() and any(x.GetSymbol() == "O" for x in n.GetNeighbors())
        )

    return c_oh(a, b), a.GetIdx(), b.GetIdx(), c_oh(b, a)


# --- eta5 -> eta3 ring slippage ----------------------------------------------------------------

CP_RADIUS = 1.208
CP_HEIGHT = 1.65
CP_H_RADIUS = 2.288
CP_H_HEIGHT = 1.70
FE_CL = 2.20
CP_SLIP = CP_RADIUS * (1.0 + 2.0 * float(np.cos(np.radians(72.0)))) / 3.0
"""The slip putting the metal under the centroid of three adjacent ring carbons (eta3): 0.652 A."""


def cp_fe_cl(slip: float = 0.0) -> tuple[list[str], list[Bond], Array]:
    """CpFeCl: Fe (0), ring C 1-5 at +z, ring H 6-10, Cl (11) at -z; Fe and Cl moved by ``slip``.

    The ring stays put and Fe-Cl shifts ``slip`` A along +x, toward ring carbon 1, so a positive
    slip takes the metal from the ring centre (eta5) toward the allyl C5-C1-C2 (eta3). The graph is
    the eta5 one: every Fe-C(ring) bond.
    """
    symbols = ["Fe"] + ["C"] * 5 + ["H"] * 5 + ["Cl"]
    xyz = np.zeros((12, 3))
    for k in range(5):
        a = np.radians(72.0 * k)
        xyz[1 + k] = [CP_RADIUS * np.cos(a), CP_RADIUS * np.sin(a), CP_HEIGHT]
        xyz[6 + k] = [CP_H_RADIUS * np.cos(a), CP_H_RADIUS * np.sin(a), CP_H_HEIGHT]
    xyz[11] = [0.0, 0.0, -FE_CL]
    xyz[[0, 11]] += np.array([slip, 0.0, 0.0])
    bonds = [(0, 1 + k) for k in range(5)]
    bonds += [(1 + k, 1 + (k + 1) % 5) for k in range(5)]
    bonds += [(1 + k, 6 + k) for k in range(5)]
    bonds += [(0, 11)]
    return symbols, sorted((min(b), max(b)) for b in bonds), xyz


def cp_slipped() -> HardCase:
    """The eta5 CpFeCl and the same with the metal slipped ``CP_SLIP`` A (eta3)."""
    symbols, bonds, xyz = cp_fe_cl()
    _, _, slipped = cp_fe_cl(CP_SLIP)
    return HardCase("Cp eta5 -> eta3 slip", symbols, bonds, xyz, _moved(slipped))


# --- mu-H bridging vs terminal ------------------------------------------------------------------

IR_IR = 2.90
BRIDGE_HEIGHT = 1.00
TERMINAL_IR_H = 1.60


def mu_hydride(bridged: bool) -> tuple[list[str], list[Bond], Array]:
    """(CH3)Ir(mu-H)Ir(CH3): Ir 0 and 1, the hydride 2, methyl C 3 (H 4-6) and C 7 (H 8-10).

    Bridged: the H sits over the Ir-Ir midpoint, 1.761 A from each Ir. Terminal: it is 1.60 A from
    Ir 0 only, pointing away from Ir 1. The graph gives the H one bond (to Ir 0), as the perceiver
    does, plus Ir-Ir and the methyls.
    """
    symbols = ["Ir", "Ir", "H", "C", "H", "H", "H", "C", "H", "H", "H"]
    xyz = np.zeros((11, 3))
    xyz[1] = [IR_IR, 0.0, 0.0]
    if bridged:
        xyz[2] = [IR_IR / 2.0, BRIDGE_HEIGHT, 0.0]
    else:
        xyz[2] = TERMINAL_IR_H * np.array([-np.sqrt(0.5), np.sqrt(0.5), 0.0])
    for centre, metal, sign in ((3, 0, -1.0), (7, 1, 1.0)):
        xyz[centre] = xyz[metal] + [sign * 2.05, -0.6, 0.0]
        axis = xyz[centre] - xyz[metal]
        axis = axis / np.linalg.norm(axis)
        ortho = np.cross(axis, [0.0, 0.0, 1.0])
        ortho = ortho / np.linalg.norm(ortho)
        third = np.cross(axis, ortho)
        for k in range(3):
            a = np.radians(120.0 * k)
            xyz[centre + 1 + k] = (
                xyz[centre] + 0.363 * axis + 1.028 * (np.cos(a) * ortho + np.sin(a) * third)
            )
    bonds = [(0, 1), (0, 2), (0, 3), (3, 4), (3, 5), (3, 6), (1, 7), (7, 8), (7, 9), (7, 10)]
    return symbols, bonds, xyz


def mu_hydride_pair() -> HardCase:
    """The bridged structure (reference) and the terminal one, rigidly moved."""
    symbols, bonds, bridged = mu_hydride(True)
    _, _, terminal = mu_hydride(False)
    return HardCase("mu-H bridge vs terminal", symbols, bonds, bridged, _moved(terminal))


# --- CX3 rotors (ADR-0105, TJ Q-K5 B) ----------------------------------------------------------

CX3_CHAIN_SMILES = {"F": "FC(F)(F)CCCC", "Cl": "ClC(Cl)(Cl)CCCC"}


def cx3_chain(halogen: str, seed: int = 7) -> tuple[list[str], list[Bond], Array, int, list[int]]:
    """A CX3 on an n-butyl chain (1,1,1-trihalopentane), embedded by RDKit with a fixed seed.

    Returns ``(symbols, bonds, xyz, centre, xs)``: the CX3 carbon and its three X.
    """
    mol = embedded(CX3_CHAIN_SMILES[halogen], n=1, seed=seed)
    centre = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C" and sum(mol.symbols[j] == halogen for j in neighbours(mol.bonds, i)) == 3
    )
    xs = [j for j in neighbours(mol.bonds, centre) if mol.symbols[j] == halogen]
    return mol.symbols, mol.bonds, mol.xyz[0], centre, xs


def cx3_turned(xyz: Array, bonds: list[Bond], centre: int, xs: list[int], degrees: float) -> Array:
    """Turn the three X about the bond from the CX3 carbon's other neighbour to the carbon."""
    anchor = next(j for j in neighbours(bonds, centre) if j not in xs)
    return turn_group(xyz, xs, anchor, centre, degrees)


def with_donor(
    symbols: list[str], bonds: list[Bond], xyz: Array, x: int, centre: int, distance: float
) -> tuple[list[str], list[Bond], Array]:
    """Add a water whose H sits ``distance`` A from ``x``, on the extension of the C-X bond.

    The water's O is 0.96 A beyond that H on the same line (a linear X...H-O contact). The new
    atoms come last: O, then the donating H, then the other H.
    """
    direction = xyz[x] - xyz[centre]
    direction = direction / np.linalg.norm(direction)
    ortho = np.cross(direction, [0.0, 0.0, 1.0])
    if np.linalg.norm(ortho) < 1e-6:
        ortho = np.cross(direction, [0.0, 1.0, 0.0])
    ortho = ortho / np.linalg.norm(ortho)
    h = xyz[x] + distance * direction
    o = h + 0.96 * direction
    h2 = o + 0.96 * (np.cos(np.radians(75.5)) * direction + np.sin(np.radians(75.5)) * ortho)
    n = len(symbols)
    return (
        [*symbols, "O", "H", "H"],
        [*bonds, (n, n + 1), (n, n + 2)],
        np.vstack([xyz, o, h, h2]),
    )


def cx3_small(smiles: str, seed: int = 7) -> tuple[list[str], list[Bond], Array, int, list[int]]:
    """A small CX3 molecule (``FC(F)(F)C#N``, ``FC(F)(F)C``, ...), embedded with a fixed seed.

    Returns ``(symbols, bonds, xyz, centre, xs)`` as ``cx3_chain`` does. In CX3-CN and CX3-CH3
    every atom lies within three bonds of each X, so no atom can make a contact the strict test
    counts.
    """
    mol = embedded(smiles, n=1, seed=seed)
    centre, xs = next(
        (i, [j for j in neighbours(mol.bonds, i) if mol.symbols[j] in ("F", "Cl")])
        for i, s in enumerate(mol.symbols)
        if s == "C" and sum(mol.symbols[j] in ("F", "Cl") for j in neighbours(mol.bonds, i)) == 3
    )
    return mol.symbols, mol.bonds, mol.xyz[0], centre, xs


def cx3_in_frame(
    symbols: list[str], bonds: list[Bond], xyz: Array, other: Array
) -> tuple[list[str], list[Bond], Array, Array, frozenset[int]]:
    """Set a model and a changed copy of it in the 94-atom rigid frame (frame atoms singletons).

    The other structure, frame included, is then given a rigid move. Returns
    ``(symbols, bonds, reference, other, frame)``.
    """
    frame = rigid_frame()
    k = len(symbols)
    return (
        [*symbols, *(["Ar"] * len(frame))],
        list(bonds),
        np.vstack([xyz, frame]),
        _moved(np.vstack([other, frame])),
        frozenset(range(k, k + len(frame))),
    )


CX3_STUB = {"F": 1.35, "Cl": 1.77, "H": 1.09}


def cx3_top(terminals: list[str], anchor: str = "C") -> tuple[list[str], list[Bond], Array]:
    """A three-bladed top: ``anchor`` (0) - C (1) with three terminals (2-4), tetrahedral.

    Used for the candidate tests (CF3, CCl3, CF2Cl, CF2H).
    """
    xyz = np.zeros((5, 3))
    xyz[0] = [0.0, 0.0, -1.50]
    for k, terminal in enumerate(terminals):
        a = np.radians(120.0 * k)
        stub = CX3_STUB[terminal]
        xyz[2 + k] = [
            stub * np.sin(np.radians(70.5)) * np.cos(a),
            stub * np.sin(np.radians(70.5)) * np.sin(a),
            stub / 3.0,
        ]
    return [anchor, "C", *terminals], [(0, 1), (1, 2), (1, 3), (1, 4)], xyz
