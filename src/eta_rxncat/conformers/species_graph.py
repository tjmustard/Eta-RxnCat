"""Species identity from a bond graph, for species that have no SMILES (v0.10.0, R11, GW-1).

A ``perceived_graph`` species is its element-labelled bond graph: the symbols and the bonded pairs,
with no bond orders. The caller perceives the bonds (``mapping.report.perceive_bonds``, unchanged);
nothing here reads a geometry.
"""

import hashlib
import json
from collections.abc import Sequence

from rdkit import Chem


def _graph_mol(symbols: Sequence[str], bonds: Sequence[tuple[int, int]]) -> Chem.Mol:
    mol = Chem.RWMol()
    for symbol in symbols:
        atom = Chem.Atom(symbol)
        atom.SetNoImplicit(True)
        mol.AddAtom(atom)
    for i, j in bonds:
        mol.AddBond(int(i), int(j), Chem.BondType.SINGLE)
    built = mol.GetMol()
    built.UpdatePropertyCache(strict=False)
    Chem.FastFindRings(built)
    return built


def graph_key(symbols: Sequence[str], bonds: Sequence[tuple[int, int]]) -> str:
    """Return ``graph:<sha256-12>`` of the graph's canonical form; atom order does not matter."""
    ranks = list(Chem.CanonicalRankAtoms(_graph_mol(symbols, bonds), breakTies=True))
    ordered = [symbol for _, symbol in sorted(zip(ranks, symbols, strict=True))]
    pairs = sorted(sorted((ranks[i], ranks[j])) for i, j in bonds)
    canonical = json.dumps([ordered, pairs], separators=(",", ":"))
    return f"graph:{hashlib.sha256(canonical.encode('ascii')).hexdigest()[:12]}"


def match_graph(
    symbols: Sequence[str],
    bonds: Sequence[tuple[int, int]],
    other_symbols: Sequence[str],
    other_bonds: Sequence[tuple[int, int]],
) -> tuple[int, ...] | None:
    """Return the order that puts ``other``'s atoms in the first graph's order, or ``None``.

    ``order[i]`` is the atom of ``other`` that takes index ``i``. It is the identity when ``other``
    is already in that order; otherwise RDKit's first element-labelled isomorphism.
    """
    wanted = {frozenset(b) for b in bonds}
    found = {frozenset(b) for b in other_bonds}
    if sorted(symbols) != sorted(other_symbols) or len(wanted) != len(found):
        return None
    if list(symbols) == list(other_symbols) and wanted == found:
        return tuple(range(len(symbols)))
    # equal atom and bond counts, so a substructure match is an isomorphism
    match = _graph_mol(other_symbols, other_bonds).GetSubstructMatch(_graph_mol(symbols, bonds))
    return tuple(match) if len(match) == len(symbols) else None
