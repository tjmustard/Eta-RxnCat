"""Molecules and hard cases for the pairing tests (OPR.0.10.4.8).

Every structure is constructed here from stated geometry or embedded by RDKit with a fixed seed
(route A of the slice's Q-D4 rule; ``data/pairing/SOURCES.md`` records the route per case and why
route B, a published benchmark set, was not usable). Nothing here is read from a third party.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from rdkit import Chem
from rdkit.Chem import AllChem

Array = NDArray[np.float64]
Bond = tuple[int, int]

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"
INT4ATRANS = CASES / "ru-metathesis-martinez2022" / "xyz" / "int4atrans.xyz"


@dataclass(frozen=True)
class Mol:
    """A molecule: symbols, bonds and one or more coordinate sets."""

    symbols: list[str]
    bonds: list[Bond]
    xyz: list[Array]


def embedded(smiles: str, n: int = 6, seed: int = 7, random_coords: bool = False) -> Mol:
    """Return ``n`` embedded conformers of ``smiles`` (hydrogens explicit), fixed seed."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    AllChem.EmbedMultipleConfs(mol, n, randomSeed=seed, useRandomCoords=random_coords)
    return Mol(
        [a.GetSymbol() for a in mol.GetAtoms()],
        [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol.GetBonds()],
        [np.asarray(c.GetPositions(), dtype=np.float64) for c in mol.GetConformers()],
    )


def rotation_matrix(axis: Array, degrees: float) -> Array:
    """Rotation matrix."""
    k = np.asarray(axis, dtype=np.float64)
    k = k / np.linalg.norm(k)
    cross = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    t = np.radians(degrees)
    return np.asarray(np.eye(3) + np.sin(t) * cross + (1 - np.cos(t)) * cross @ cross)


def random_rigid(xyz: Array, rng: np.random.Generator) -> Array:
    """Return ``xyz`` under a random proper rotation and a translation."""
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return np.asarray(xyz @ q.T + rng.normal(size=3) * 3.0)


def turn_group(xyz: Array, atoms: list[int], origin: int, tip: int, degrees: float) -> Array:
    """Rotate ``atoms`` by ``degrees`` about the ``origin``-``tip`` axis."""
    out = xyz.copy()
    rot = rotation_matrix(xyz[tip] - xyz[origin], degrees)
    out[atoms] = (xyz[atoms] - xyz[origin]) @ rot.T + xyz[origin]
    return out


def neighbours(bonds: list[Bond], atom: int) -> list[int]:
    """Neighbours."""
    return sorted({j if i == atom else i for i, j in bonds if atom in (i, j)})


def cp_methyl_metal(rng: np.random.Generator, ring_turn: float, methyl_turn: float) -> Mol:
    """An eta5-Cp / CH3 metal model: Fe, a Cp ring on +z, a methyl on -z, rotors turned.

    Atoms: 0 Fe, 1-5 ring C, 6-10 ring H, 11 methyl C, 12-14 methyl H. Every M-C(ring) bond is
    present, so the five ring carbons are one class.
    """
    symbols = ["Fe"] + ["C"] * 5 + ["H"] * 5 + ["C"] + ["H"] * 3
    xyz = np.zeros((15, 3))
    for k in range(5):
        a = np.radians(72 * k + ring_turn)
        xyz[1 + k] = [1.208 * np.cos(a), 1.208 * np.sin(a), 1.65]
        xyz[6 + k] = [2.288 * np.cos(a), 2.288 * np.sin(a), 1.70]
    xyz[11] = [0.0, 0.0, -2.05]
    for k in range(3):
        a = np.radians(120 * k + methyl_turn)
        xyz[12 + k] = [1.03 * np.cos(a), 1.03 * np.sin(a), -2.42]
    xyz += rng.normal(scale=0.01, size=xyz.shape)
    bonds = [(0, 1 + k) for k in range(5)]
    bonds += [(1 + k, 1 + (k + 1) % 5) for k in range(5)]
    bonds += [(1 + k, 6 + k) for k in range(5)]
    bonds += [(0, 11)] + [(11, 12 + k) for k in range(3)]
    return Mol(symbols, sorted((min(b), max(b)) for b in bonds), [xyz])


def oh_rotamer_pair(n_carbons: int = 70) -> tuple[Mol, Array, Array, int]:
    """A long n-alkanol and its OH rotamer: the O-H hydrogen turned 120 degrees about C-O.

    Returns ``(mol, xyz, rotamer_xyz, h_index)``. With 70 carbons the molecule has 213 atoms, so
    one hydrogen moving about 1.6 A gives an all-atom RMSD near 1.6 / sqrt(213) = 0.11 A, under
    0.125 A (56 carbons, 171 atoms, gave 0.128 A: the 163-atom bound is for an ideal d of 1.58 A).
    """
    smiles = "O" + "C" * n_carbons
    mol = embedded(smiles, n=1, seed=11, random_coords=True)
    xyz = mol.xyz[0]
    o = mol.symbols.index("O")
    h = next(j for j in neighbours(mol.bonds, o) if mol.symbols[j] == "H")
    c = next(j for j in neighbours(mol.bonds, o) if mol.symbols[j] == "C")
    return mol, xyz, turn_group(xyz, [h], c, o, 120.0), h


def read_xyz(path: Path) -> tuple[list[str], Array]:
    """Read xyz."""
    lines = path.read_text().splitlines()
    n = int(lines[0])
    rows = [line.split() for line in lines[2 : 2 + n]]
    return [r[0] for r in rows], np.asarray([[float(v) for v in r[1:4]] for r in rows])


def eta2_alkene_metal() -> Mol:
    """Pd(eta2-C2H4) model: the metal over the C=C midpoint, both M-C bonds present."""
    symbols = ["Pd", "C", "C", "H", "H", "H", "H"]
    xyz = np.array(
        [
            [0.0, 0.0, 0.0],
            [-0.68, 0.0, 2.10],
            [0.68, 0.0, 2.10],
            [-1.25, 0.92, 2.15],
            [-1.25, -0.92, 2.15],
            [1.25, 0.92, 2.15],
            [1.25, -0.92, 2.15],
        ]
    )
    bonds = [(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    return Mol(symbols, bonds, [xyz])


def metal_hydride() -> Mol:
    """Ir(H)(CH3) model: the hydride bonds the metal only (its own class)."""
    symbols = ["Ir", "H", "C", "H", "H", "H"]
    xyz = np.array(
        [
            [0.0, 0.0, 0.0],
            [0.0, 0.0, 1.60],
            [2.05, 0.0, 0.0],
            [2.45, 1.02, 0.0],
            [2.45, -0.51, 0.88],
            [2.45, -0.51, -0.88],
        ]
    )
    return Mol(symbols, [(0, 1), (0, 2), (2, 3), (2, 4), (2, 5)], [xyz])


def agostic_methyl() -> Mol:
    """Ti-CH3 with one H agostic: that H is 1.14 A from C and 1.85 A from the metal."""
    symbols = ["Ti", "C", "H", "H", "H"]
    xyz = np.array(
        [
            [0.0, 0.0, 0.0],
            [2.0, 0.0, 0.0],
            [1.45, 1.0, 0.0],
            [2.55, -0.55, 0.88],
            [2.55, -0.55, -0.88],
        ]
    )
    # the agostic H sits between the metal and the carbon, 1.85 A from Ti
    xyz[2] = [1.531, 1.039, 0.0]
    return Mol(symbols, [(0, 1), (1, 2), (1, 3), (1, 4)], [xyz])
