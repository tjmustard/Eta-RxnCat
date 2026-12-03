"""RMSD over graph automorphisms with proper rotations only (shared by dedup and degeneracy).

Reuses ``eta_rxncat.thermo._geometry``: the batched Kabsch fit there never reflects, so a
conformer and its mirror image do not superimpose.
"""

from collections.abc import Sequence
from functools import lru_cache

import numpy as np
from numpy.typing import NDArray
from rdkit import Chem

from eta_rxncat.conformers.errors import ConformerInputError, DedupCappedError
from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.core import MolecularState
from eta_rxncat.thermo import ThermoInputError
from eta_rxncat.thermo._geometry import (
    AutomorphismCapError,
    _proper_rotation_rmsd,
    automorphisms,
)

FloatArray = NDArray[np.float64]


def _checked_automorphisms(mol: Chem.Mol, max_automorphisms: int) -> list[tuple[int, ...]]:
    try:
        return automorphisms(mol, max_automorphisms)
    except AutomorphismCapError as exc:
        raise DedupCappedError(str(exc)) from exc
    except ThermoInputError as exc:
        raise ConformerInputError(str(exc)) from exc


def permutations_and_atoms(
    symbols: Sequence[str], bonds: Sequence[tuple[int, int]], max_automorphisms: int
) -> tuple[NDArray[np.intp], NDArray[np.intp]]:
    """Return the automorphisms of a bond graph and the atoms its RMSD uses (v0.10.0, T10).

    Without a metal: every automorphism of the graph with hydrogens, over all atoms. With a metal:
    the automorphisms of the H-suppressed graph, over heavy atoms only (each permutation leaves
    the hydrogens in place; no RMSD reads them), so methyl rotors make no duplicate and the count
    stays under the cap for large ligands. Bond orders are not used.

    Returns:
        ``(permutations, atoms)``: M x N and the atom indices.

    Raises:
        DedupCappedError: More than ``max_automorphisms`` automorphisms.
    """
    heavy_only = contains_metal(symbols)
    kept = [i for i, s in enumerate(symbols) if not (heavy_only and s == "H")]
    local = {atom: k for k, atom in enumerate(kept)}
    mol = Chem.RWMol()
    for atom in kept:
        mol.AddAtom(Chem.Atom(symbols[atom]))
    for i, j in bonds:
        if i in local and j in local:
            mol.AddBond(local[i], local[j], Chem.BondType.SINGLE)
    found = np.asarray(_checked_automorphisms(mol.GetMol(), max_automorphisms), dtype=np.intp)
    atoms = np.asarray(kept, dtype=np.intp)
    perms = np.tile(np.arange(len(symbols), dtype=np.intp), (len(found), 1))
    perms[:, atoms] = atoms[found]
    return perms, atoms


@lru_cache(maxsize=64)
def _graph(smiles: str, max_automorphisms: int) -> tuple[tuple[str, ...], NDArray[np.intp]]:
    """Return the AddHs element order and the automorphism permutations of ``smiles``.

    For a metal-containing molecule they are those of ``permutations_and_atoms`` (H suppressed).
    """
    parsed = Chem.MolFromSmiles(smiles)
    if parsed is None:
        raise ConformerInputError(f"SMILES does not parse: {smiles!r}")
    mol = Chem.AddHs(parsed)
    symbols = tuple(atom.GetSymbol() for atom in mol.GetAtoms())
    if contains_metal(symbols):
        bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol.GetBonds()]
        return symbols, permutations_and_atoms(symbols, bonds, max_automorphisms)[0]
    return symbols, np.asarray(_checked_automorphisms(mol, max_automorphisms), dtype=np.intp)


def molecule_permutations(
    state: MolecularState,
    smiles: str,
    bonds: Sequence[tuple[int, int]] | None,
    include_h: bool,
    max_automorphisms: int,
) -> tuple[NDArray[np.intp], NDArray[np.intp]]:
    """Return ``(permutations, atoms)`` of a molecule given by its SMILES or its bond graph.

    With ``bonds`` (a ``perceived_graph`` species, v0.10.0 R11) the SMILES is not read: the graph is
    ``state``'s symbols and ``bonds``, with T10's H suppression for a metal.
    """
    if bonds is None:
        return (
            graph_permutations(smiles, max_automorphisms),
            atom_subset(smiles, include_h, max_automorphisms),
        )
    perms, atoms = permutations_and_atoms(state.symbols, bonds, max_automorphisms)
    if not include_h:
        atoms = np.asarray([i for i in atoms if state.symbols[i] != "H"], dtype=np.intp)
    return perms, atoms


def graph_permutations(smiles: str, max_automorphisms: int) -> NDArray[np.intp]:
    """Return the automorphisms of ``AddHs(smiles)`` as an M x N index array."""
    return _graph(smiles, max_automorphisms)[1]


def atom_subset(smiles: str, include_h: bool, max_automorphisms: int) -> NDArray[np.intp]:
    """Return the atom indices an RMSD uses: all atoms, or the heavy atoms only.

    A metal-containing molecule's RMSD is heavy-atom only whatever ``include_h`` says (T10).
    """
    symbols = _graph(smiles, max_automorphisms)[0]
    heavy_only = not include_h or contains_metal(symbols)
    return np.asarray(
        [i for i, s in enumerate(symbols) if not (heavy_only and s == "H")], dtype=np.intp
    )


def check_order(state: MolecularState, smiles: str, max_automorphisms: int) -> None:
    """Raise ``ConformerInputError`` unless the state's atoms are in ``AddHs(smiles)`` order."""
    symbols = _graph(smiles, max_automorphisms)[0]
    if tuple(state.symbols) != symbols:
        raise ConformerInputError(
            f"state atoms {list(state.symbols)} are not in the AddHs order of {smiles!r}"
        )


def min_rmsds(
    reference: FloatArray,
    others: Sequence[FloatArray],
    perms: NDArray[np.intp],
    atoms: NDArray[np.intp],
) -> FloatArray:
    """Return, for each of ``others``, its least RMSD to ``reference`` over every automorphism.

    Each automorphism permutes ``other``; the subset ``atoms`` is then fitted onto the same subset
    of ``reference`` by the best proper rotation (both centred on their centroids).
    """
    if not others:
        return np.zeros(0, dtype=np.float64)
    ref = reference[atoms]
    ref = ref - ref.mean(axis=0)
    stacked = np.stack(others)  # K x N x 3
    permuted = stacked[:, perms][:, :, atoms]  # K x M x n x 3
    k, m = permuted.shape[:2]
    moved = permuted.reshape(k * m, len(atoms), 3)
    moved = moved - moved.mean(axis=1, keepdims=True)
    rmsd = _proper_rotation_rmsd(ref, moved).reshape(k, m)
    return np.asarray(rmsd.min(axis=1), dtype=np.float64)


def coords(state: MolecularState) -> FloatArray:
    """Return the state's coordinates as an N x 3 float array."""
    return np.asarray(state.coordinates, dtype=np.float64)
