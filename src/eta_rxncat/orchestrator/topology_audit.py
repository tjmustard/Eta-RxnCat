"""Covalent topology audit: perceived bonds of a structure against a reference graph (v0.9.0).

``mapping.report.perceive_bonds`` is the only perceiver (ADR-0036): RDKit's
``DetermineConnectivity`` with its defaults, which bonds two atoms closer than the sum of their
covalent radii + 0.45 A, a hydrogen to its nearest neighbour only (the ``covFactor`` default of 1.3
is inert on that path; ``docs/prd/v0.9.0/DISCREPANCIES.md`` DV-14). This module adds no radii table
and no second rule; it diffs one perceived graph against one reference graph and classifies each
differing bond.

``BondChange`` and ``TopologyAudit`` live in ``eta_rxncat.core.run_plan_models``, beside the record
that embeds them (``core`` never imports ``orchestrator``); they are re-exported here.
"""

from collections.abc import Iterable, Sequence

import numpy as np

from eta_rxncat.core import BondChange, BondChangeKind, MolecularState, TopologyAudit
from eta_rxncat.mapping.report import perceive_bonds


class TopologyReferenceError(ValueError):
    """A structure cannot be tied to its reference graph (atom order, element or index range)."""


def _pairs(bonds: Iterable[Sequence[int]]) -> list[tuple[int, int]]:
    """Sorted, de-duplicated ``(i, j)`` pairs with ``i < j``."""
    return sorted({(min(int(a), int(b)), max(int(a), int(b))) for a, b in bonds})


def declared_bonds_from_smiles(smiles: str, symbols: Sequence[str]) -> list[tuple[int, int]]:
    """Return the bonds of ``AddHs(smiles)`` in the pool's atom order.

    Args:
        smiles: The declared SMILES.
        symbols: The element symbols of the structure to be audited, in its atom order.

    Returns:
        The bonds as sorted ``(i, j)`` pairs with ``i < j``.

    Raises:
        TopologyReferenceError: The SMILES does not parse, or its atoms in ``AddHs`` order are not
            ``symbols`` (a seed in another order is reordered upstream; there is no silent remap).
    """
    from rdkit import Chem

    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise TopologyReferenceError(f"SMILES {smiles!r} does not parse")
    with_h = Chem.AddHs(molecule)
    declared = [atom.GetSymbol() for atom in with_h.GetAtoms()]
    if declared != list(symbols):
        raise TopologyReferenceError(
            f"the atoms of {smiles!r} in AddHs order ({len(declared)}) are not the structure's "
            f"({len(symbols)})"
        )
    return _pairs((b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in with_h.GetBonds())


def fragment_count(n_atoms: int, bonds: Iterable[Sequence[int]]) -> int:
    """Return the number of connected components of the graph on ``n_atoms`` atoms (``>= 1``)."""
    parent = list(range(n_atoms))

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in bonds:
        parent[find(int(a))] = find(int(b))
    return max(1, len({find(i) for i in range(n_atoms)}))


def start_matches_declared(reference_bonds: Iterable[Sequence[int]], start: MolecularState) -> bool:
    """Whether the bonds perceived in ``start`` equal the reference graph (recorded, not gating)."""
    return perceive_bonds(start) == _pairs(reference_bonds)


def _distance(state: MolecularState, i: int, j: int) -> float:
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    return float(np.linalg.norm(xyz[i] - xyz[j]))


def audit_structure(
    reference_bonds: Iterable[Sequence[int]],
    end: MolecularState,
    *,
    active_atom_indices: Iterable[int] = (),
    allowed_changes: Iterable[Sequence[int]] = (),
    spectator_rings: Iterable[Iterable[int]] = (),
    start: MolecularState | None = None,
) -> TopologyAudit:
    """Compare the bonds perceived in ``end`` with a reference graph (R1, R2).

    The bonds are compared as sorted ``(i, j)`` pairs, so atom order within a pair and the order of
    the list do not matter. Every differing bond is a ``BondChange``: ``active_broken`` or
    ``active_formed`` when at least one of its atoms is in the active set, else ``spectator_broken``
    or ``spectator_formed`` (M-2). A missing bond of a declared spectator ring is
    ``spectator_broken`` even when its atoms are active (R6): a ring is an atom set, and its
    declared bonds are the reference bonds among those atoms. ``allowed_changes`` (a TS's forming
    bonds) stay in ``changes`` and are listed in ``allowed_changes``; ``intact_bool`` is true when
    no change is left once they are set aside.

    Args:
        reference_bonds: The declared graph (a SMILES graph, or a TS sample's seed graph).
        end: The structure to audit.
        active_atom_indices: The active atoms; empty for a minimum.
        allowed_changes: Atom pairs whose change is expected.
        spectator_rings: Atom sets of rings that must stay intact.
        start: The start geometry, for ``distance_start_angstrom``; without it that is ``None``.

    Raises:
        TopologyReferenceError: An index is outside the structure, or ``start`` has another atom
            count.
    """
    n_atoms = len(end.symbols)
    reference = _pairs(reference_bonds)
    allowed = _pairs(allowed_changes)
    active = {int(a) for a in active_atom_indices}
    rings = [{int(a) for a in ring} for ring in spectator_rings]
    named = {a for pair in (*reference, *allowed) for a in pair} | active
    named |= {a for ring in rings for a in ring}
    if named and max(named) >= n_atoms:
        raise TopologyReferenceError(f"an atom index {max(named)} is outside the {n_atoms} atoms")
    if start is not None and len(start.symbols) != n_atoms:
        raise TopologyReferenceError("start and end have different atom counts")

    perceived = perceive_bonds(end)
    reference_set, perceived_set = set(reference), set(perceived)
    ring_bonds = {b for b in reference if any(b[0] in ring and b[1] in ring for ring in rings)}
    changes: list[BondChange] = []
    for pair in sorted(reference_set ^ perceived_set):
        broken = pair in reference_set
        touches_active = pair[0] in active or pair[1] in active
        kind: BondChangeKind
        if broken and pair in ring_bonds:
            kind = "spectator_broken"
        elif touches_active:
            kind = "active_broken" if broken else "active_formed"
        else:
            kind = "spectator_broken" if broken else "spectator_formed"
        changes.append(
            BondChange(
                atoms=pair,
                kind=kind,
                distance_start_angstrom=None if start is None else _distance(start, *pair),
                distance_end_angstrom=_distance(end, *pair),
            )
        )
    allowed_set = set(allowed)
    return TopologyAudit(
        n_bonds_reference=len(reference),
        n_bonds_end=len(perceived),
        changes=changes,
        allowed_changes=allowed,
        fragments_reference=fragment_count(n_atoms, reference),
        fragments_end=fragment_count(n_atoms, perceived),
        intact_bool=all(change.atoms in allowed_set for change in changes),
    )


__all__ = [
    "BondChange",
    "BondChangeKind",
    "TopologyAudit",
    "TopologyReferenceError",
    "audit_structure",
    "declared_bonds_from_smiles",
    "fragment_count",
    "start_matches_declared",
]
