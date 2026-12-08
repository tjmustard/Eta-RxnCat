"""RMSD over graph automorphisms with proper rotations only (shared by dedup and degeneracy).

Reuses ``eta_rxncat.thermo._geometry``: the batched Kabsch fit there never reflects, so a
conformer and its mirror image do not superimpose.
"""

from collections.abc import Iterator, Sequence
from functools import lru_cache
from typing import Literal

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
DedupBasis = Literal["all_atoms", "heavy_only_metal"]


def _checked_automorphisms(mol: Chem.Mol, max_automorphisms: int) -> list[tuple[int, ...]]:
    try:
        return automorphisms(mol, max_automorphisms)
    except AutomorphismCapError as exc:
        raise DedupCappedError(str(exc)) from exc
    except ThermoInputError as exc:
        raise ConformerInputError(str(exc)) from exc


def _table(
    symbols: Sequence[str],
    bonds: Sequence[tuple[int, int]],
    max_automorphisms: int,
    heavy_only: bool,
) -> tuple[NDArray[np.intp], NDArray[np.intp]]:
    """Return the automorphism table of a bond graph, with or without its hydrogens."""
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


def permutations_atoms_basis(
    symbols: Sequence[str],
    bonds: Sequence[tuple[int, int]],
    max_automorphisms: int,
) -> tuple[NDArray[np.intp], NDArray[np.intp], DedupBasis]:
    """Return ``(permutations, atoms, basis)`` of a bond graph.

    ``basis`` says which table it is: ``all_atoms`` (the graph with its hydrogens) or
    ``heavy_only_metal`` (a metal-containing graph, T10). The conformer dedup no longer reads this
    table (ADR-0098); the mirror/degeneracy check and thermo do, and keep the cap.

    Raises:
        DedupCappedError: More than ``max_automorphisms`` automorphisms.
    """
    if contains_metal(symbols):
        return (*_table(symbols, bonds, max_automorphisms, True), "heavy_only_metal")
    return (*_table(symbols, bonds, max_automorphisms, False), "all_atoms")


def permutations_and_atoms(
    symbols: Sequence[str],
    bonds: Sequence[tuple[int, int]],
    max_automorphisms: int,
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
    perms, atoms, _ = permutations_atoms_basis(symbols, bonds, max_automorphisms)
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


@lru_cache(maxsize=64)
def smiles_graph(smiles: str) -> tuple[tuple[str, ...], tuple[tuple[int, int], ...]]:
    """Return the ``AddHs`` element order and bond list of ``smiles`` (no automorphism search).

    The reference graph of a SMILES species' dedup (ADR-0098, decision 1): the molecule's own graph,
    in the atom order its states are written in.
    """
    parsed = Chem.MolFromSmiles(smiles)
    if parsed is None:
        raise ConformerInputError(f"SMILES does not parse: {smiles!r}")
    mol = Chem.AddHs(parsed)
    symbols = tuple(atom.GetSymbol() for atom in mol.GetAtoms())
    bonds = tuple(
        (min(b.GetBeginAtomIdx(), b.GetEndAtomIdx()), max(b.GetBeginAtomIdx(), b.GetEndAtomIdx()))
        for b in mol.GetBonds()
    )
    return symbols, bonds


def check_symbols_order(state: MolecularState, smiles: str) -> None:
    """Raise ``ConformerInputError`` unless the state's atoms are in ``AddHs(smiles)`` order."""
    symbols = smiles_graph(smiles)[0]
    if tuple(state.symbols) != symbols:
        raise ConformerInputError(
            f"state atoms {list(state.symbols)} are not in the AddHs order of {smiles!r}"
        )


def check_order(state: MolecularState, smiles: str, max_automorphisms: int) -> None:
    """Raise ``ConformerInputError`` unless the state's atoms are in ``AddHs(smiles)`` order."""
    symbols = _graph(smiles, max_automorphisms)[0]
    if tuple(state.symbols) != symbols:
        raise ConformerInputError(
            f"state atoms {list(state.symbols)} are not in the AddHs order of {smiles!r}"
        )


MIN_RMSDS_BUDGET_BYTES = 256 * 2**20
"""The working set of one ``min_rmsds`` chunk (v0.10.4, R13): 256 MiB of coordinate copies."""


def _pair_bytes(n_all: int, n_used: int) -> int:
    """Bytes one (other, automorphism) pair holds at the chunk's peak.

    The permuted copy of all atoms and its subset of the fitted atoms are alive together; the
    centred copy and the squared temporary come after the first is freed and need no more. The
    permutation index row is added; the SVD's 3 x 3 factors are a small fraction of one copy.
    """
    return (n_all + n_used) * 3 * 8 + n_all * 8


def _batch_is_contiguous(k: int, m: int, n_all: int, n_used: int) -> bool:
    """Whether the unchunked ``min_rmsds`` centres a C-contiguous batch for this ``k`` and ``m``.

    NumPy lays a fancy-indexed batch out by whether ``k`` or ``m`` is 1, and
    ``_proper_rotation_rmsd`` sums a non-contiguous batch in another order (a last-bit
    difference). A chunk must fit the
    layout of the whole call, not of its own shape, so the whole call's layout is read off a probe
    of the same pipeline on tiny arrays.
    """
    probe = np.zeros((min(k, 2), n_all, 3))
    index = np.zeros((min(m, 2), n_all), dtype=np.intp)
    used = np.arange(n_used, dtype=np.intp)
    moved = probe[:, index][:, :, used].reshape(-1, n_used, 3)
    return bool((moved - moved.mean(axis=1, keepdims=True)).flags.c_contiguous)


def min_rmsds(
    reference: FloatArray,
    others: Sequence[FloatArray],
    perms: NDArray[np.intp],
    atoms: NDArray[np.intp],
    *,
    budget_bytes: int = MIN_RMSDS_BUDGET_BYTES,
) -> FloatArray:
    """Return, for each of ``others``, its least RMSD to ``reference`` over every automorphism.

    Each automorphism permutes ``other``; the subset ``atoms`` is then fitted onto the same subset
    of ``reference`` by the best proper rotation (both centred on their centroids).

    The (other, automorphism) pairs are processed in chunks whose coordinate copies fit in
    ``budget_bytes`` (v0.10.4, R13), keeping the running least RMSD of each ``other``. A chunk
    only splits the batch: every pair is fitted by ``_proper_rotation_rmsd`` on its own, so the
    result is byte-identical to the unchunked computation, whatever the budget: each chunk runs
    the unchunked pipeline on its slice and in the whole call's memory layout.
    """
    if not others:
        return np.zeros(0, dtype=np.float64)
    n = len(atoms)
    ref = reference[atoms]
    ref = ref - ref.mean(axis=0)
    stacked = np.stack(others)  # K x N x 3
    k, m, n_all = len(others), len(perms), stacked.shape[1]
    contiguous = _batch_is_contiguous(k, m, n_all, n)
    pairs = max(2, budget_bytes // _pair_bytes(n_all, n))  # (other, automorphism) pairs a chunk
    k_step = min(k, pairs)  # one automorphism for several others, only when the budget is tiny
    m_step = max(1, pairs // k_step)
    best = np.full(k, np.inf, dtype=np.float64)
    for k0, k1 in _spans(k, k_step):
        group = stacked[k0:k1]
        for m0, m1 in _spans(m, m_step):
            moved = group[:, perms[m0:m1]][:, :, atoms]  # kk x P x n x 3
            kk, p = moved.shape[:2]
            moved = moved.reshape(kk * p, n, 3)
            if contiguous:
                moved = np.ascontiguousarray(moved)
            moved = moved - moved.mean(axis=1, keepdims=True)
            rmsd = _proper_rotation_rmsd(ref, moved).reshape(kk, p)
            del moved  # the next chunk's gather must not overlap this one's copy
            best[k0:k1] = np.minimum(best[k0:k1], rmsd.min(axis=1))
    return best


def _spans(total: int, step: int) -> Iterator[tuple[int, int]]:
    """Yield ``(start, stop)`` spans of at most ``step`` over ``range(total)``; never a span of one.

    A leftover of one joins the span before it (so a span can reach ``step + 1``): numpy lays a
    one-pair batch out differently from a larger one, and the unchunked call's layout is the one
    to keep (see ``_batch_is_contiguous``). A ``total`` of one is the only span of one.
    """
    start = 0
    while start < total:
        stop = min(start + step, total)
        if total - stop == 1:
            stop = total
        yield start, stop
        start = stop


def coords(state: MolecularState) -> FloatArray:
    """Return the state's coordinates as an N x 3 float array."""
    return np.asarray(state.coordinates, dtype=np.float64)
