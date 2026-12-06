"""Covalent topology audit: perceived bonds of a structure against a reference graph (v0.9.0).

``mapping.report.perceive_bonds`` is the only perceiver (ADR-0036): RDKit's
``DetermineConnectivity`` with its defaults, which bonds two atoms closer than the sum of their
covalent radii + 0.45 A, a hydrogen to its nearest neighbour only (the ``covFactor`` default of 1.3
is inert on that path; ``docs/prd/v0.9.0/DISCREPANCIES.md`` DV-14). This module adds no radii table
and no second perceiver; it diffs one perceived graph against one reference graph and classifies
each differing bond.

``same_chemistry`` is the one identity rule (v0.10.0, slice 08): the same heavy-atom bonds by index
and the same number of H on every heavy atom, with H labels free to permute.

``BondChange`` and ``TopologyAudit`` live in ``eta_rxncat.core.run_plan_models``, beside the record
that embeds them (``core`` never imports ``orchestrator``); they are re-exported here.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

import numpy as np

from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.core import (
    BondChange,
    BondChangeKind,
    IdentityReason,
    IdentityRule,
    MolecularState,
    TopologyAudit,
    TSValidationOptions,
)
from eta_rxncat.core.ts_models import forming_window_for
from eta_rxncat.mapping.report import covalent_radius_angstrom, perceive_bonds


class TopologyReferenceError(ValueError):
    """A structure cannot be tied to its reference graph (atom order, element or index range)."""


def _pairs(bonds: Iterable[Sequence[int]]) -> list[tuple[int, int]]:
    """Sorted, de-duplicated ``(i, j)`` pairs with ``i < j``."""
    return sorted({(min(int(a), int(b)), max(int(a), int(b))) for a, b in bonds})


@dataclass(frozen=True)
class ChemistryIdentity:
    """What ``same_chemistry`` found.

    Attributes:
        rule: ``exact``, ``h_relabel``, or ``None`` when the chemistry differs.
        perm: ``perm[label]`` is the found index that takes ``label``; the identity unless
            ``rule`` is ``h_relabel``.
        reason: Why ``rule`` is ``None``.
    """

    rule: IdentityRule | None
    perm: tuple[int, ...] = ()
    reason: IdentityReason | None = None

    @property
    def moved(self) -> list[tuple[int, int]]:
        """The ``(label, found index)`` pairs that differ, ascending."""
        return [(label, found) for label, found in enumerate(self.perm) if label != found]


def same_chemistry(
    symbols: Sequence[str],
    found_bonds: Iterable[Sequence[int]],
    reference_bonds: Iterable[Sequence[int]],
    *,
    ignored_pairs: Iterable[Sequence[int]] = (),
    protected_atoms: Iterable[int] = (),
) -> ChemistryIdentity:
    """Whether a found bond graph is the reference's chemistry (v0.10.0, slice 08; TJ Q-C10 B).

    ``exact`` when the pairs are equal. Otherwise the heavy-heavy pairs must be equal by index,
    every H must have one heavy neighbour in both graphs, every heavy atom the same number of H,
    and no H that changed its heavy atom may be protected. Then each heavy atom's H that already
    carry one of its reference labels keep them, and its incoming H (ascending index) take its
    missing labels (ascending). No isomorphism search.

    Args:
        symbols: The element symbols, in the atom order both graphs use.
        found_bonds: The bonds of the structure.
        reference_bonds: The bonds it should have.
        ignored_pairs: Pairs left out of both graphs (a TS's forming bonds).
        protected_atoms: Atoms whose H is never relabelled (forming-bond and active atoms).
    """
    ignored = set(_pairs(ignored_pairs))
    found = set(_pairs(found_bonds)) - ignored
    wanted = set(_pairs(reference_bonds)) - ignored
    identity = tuple(range(len(symbols)))
    if found == wanted:
        return ChemistryIdentity("exact", identity)

    def between(bonds: set[tuple[int, int]], n_hydrogens: int) -> set[tuple[int, int]]:
        return {b for b in bonds if sum(symbols[a] == "H" for a in b) == n_hydrogens}

    if between(found, 0) != between(wanted, 0):
        return ChemistryIdentity(None, reason="heavy_bonds_differ")

    hydrogens = [a for a, symbol in enumerate(symbols) if symbol == "H"]

    def parents(bonds: set[tuple[int, int]]) -> dict[int, int] | None:
        heavy: dict[int, list[int]] = {h: [] for h in hydrogens}
        for i, j in between(bonds, 1):
            h, x = (i, j) if symbols[i] == "H" else (j, i)
            heavy[h].append(x)
        if any(len(partners) != 1 for partners in heavy.values()):
            return None
        return {h: partners[0] for h, partners in heavy.items()}

    now, then = parents(found), parents(wanted)
    if now is None or then is None or between(found, 2) != between(wanted, 2):
        return ChemistryIdentity(None, reason="h_not_single_parent")
    if sorted(now.values()) != sorted(then.values()):
        return ChemistryIdentity(None, reason="h_count_differs")
    protected = {int(a) for a in protected_atoms}
    moved = [h for h in hydrogens if now[h] != then[h]]
    if protected.intersection(moved):
        return ChemistryIdentity(None, reason="protected_h_moved")
    perm = list(identity)
    for x in sorted({then[h] for h in moved}):
        missing = [h for h in moved if then[h] == x]
        incoming = [h for h in moved if now[h] == x]
        for label, h in zip(missing, incoming, strict=True):
            perm[label] = h
    return ChemistryIdentity("h_relabel", tuple(perm))


@dataclass(frozen=True)
class IdentityVerdict:
    """What ``identity_check`` found (v0.10.4, mission R1).

    Attributes:
        passed: Whether the structure is its reference's chemistry (``exact`` or ``h_relabel``,
            the declared pairs and moves and every metal-heavy contact set aside).
        reason: The closed reason when ``passed`` is false, else ``None``.
        h_moved: ``(H, reference parent, found parent)`` for every H whose single heavy or metal
            neighbour changed, ascending by H. Recorded on a pass too (a relabel).
        metal_contacts_formed: ``(i, j, d_ref, d_found)`` for each metal-heavy pair the found graph
            has and the reference lacks. Recorded, never gated.
        metal_contacts_lost: The same for a pair the reference has and the found graph lacks.
        h_move: ``(H, from, to)`` for each declared ``allowed_h_moves`` H that ended on the other
            declared atom.
    """

    passed: bool
    reason: IdentityReason | None
    h_moved: tuple[tuple[int, int, int], ...] = ()
    metal_contacts_formed: tuple[tuple[int, int, float, float], ...] = ()
    metal_contacts_lost: tuple[tuple[int, int, float, float], ...] = ()
    h_move: tuple[tuple[int, int, int], ...] = ()


_PERCEIVER_MARGIN_ANGSTROM = 0.45
"""RDKit's ``DetermineConnectivity`` cutoff beyond the covalent-radius sum (ADR-0036)."""


def _distance_xyz(xyz: Sequence[Sequence[float]] | None, i: int, j: int) -> float:
    if xyz is None:
        raise ValueError("identity_check needs coordinates to measure a contact or a declared H")
    a, b = np.asarray(xyz[i], dtype=np.float64), np.asarray(xyz[j], dtype=np.float64)
    return float(np.linalg.norm(a - b))


def identity_check(
    symbols: Sequence[str],
    reference: Iterable[Sequence[int]],
    found: Iterable[Sequence[int]],
    *,
    reference_xyz: Sequence[Sequence[float]] | None = None,
    found_xyz: Sequence[Sequence[float]] | None = None,
    forming: Iterable[Sequence[int]] = (),
    breaking: Iterable[Sequence[int]] = (),
    allowed_h_moves: Iterable[Sequence[int]] = (),
    protected: Iterable[int] = (),
    gate_heavy: bool = True,
    forming_max: Mapping[tuple[int, int], float] | None = None,
) -> IdentityVerdict:
    """Whether a found graph is its reference's chemistry (v0.10.4, mission R1). Pure, no I/O.

    ``reference`` is always the SI graph and never a seed's end point. In order:

    1. The forming and breaking pairs leave both graphs.
    2. Every metal-heavy pair (an atom of the ``contains_metal`` set, the other atom not H) leaves
       both graphs and is listed with its distance in the reference and the found geometry.
       Metal-H pairs are never exempt.
    3. A heavy-heavy difference fails ``heavy_bonds_differ``, unless ``gate_heavy`` is false (a
       minimum under ``topology_policy: report``), where it is left to the topology record.
    4. An H in a declared X-H forming or breaking pair leaves the single-parent check and the H
       counts, but must lie within the bound of a declared partner in ``found_xyz``, else
       ``h_not_single_parent``. The bound is the forming maximum for a forming partner (lead
       ruling 1, ``forming_max``) and the perceiver cutoff for any other.
    5. Each declared ``[H, X, Y]`` counts the H on X or on Y as one state, and the verdict names
       where it ended (``h_move``). An H on neither fails ``h_count_differs``.
    6. ``same_chemistry`` judges what remains: ``exact`` and ``h_relabel`` pass, and
       ``h_count_differs``, ``h_not_single_parent`` and ``protected_h_moved`` fail.

    Args:
        symbols: The element symbols, in the atom order both graphs use.
        reference: The SI graph.
        found: The bonds perceived in the structure.
        reference_xyz: The geometry the reference describes (the start), for contact distances.
        found_xyz: The structure's coordinates, for contact distances and the declared-H cutoff.
        forming: A TS's forming pairs.
        breaking: A TS's breaking pairs.
        allowed_h_moves: Declared ``[H, X, Y]`` triples.
        protected: Atoms whose H is never relabelled.
        gate_heavy: Whether a non-metal heavy-bond difference fails the check.
        forming_max: The longest distance (Angstrom) a forming pair's H may keep from its partner,
            by sorted pair (lead ruling 1: the TS validator's forming maximum for that pair, from
            ``forming_distance_bounds``). A forming pair absent from it, and every breaking or
            other declared pair, is held to the perceiver cutoff.

    Raises:
        ValueError: A contact or a declared H needs a geometry that was not given.
    """
    n_atoms = len(symbols)
    metal = [contains_metal([s]) for s in symbols]
    declared = set(_pairs(forming)) | set(_pairs(breaking))
    wanted = set(_pairs(reference)) - declared
    seen = set(_pairs(found)) - declared

    def metal_heavy(pair: tuple[int, int]) -> bool:
        a, b = pair
        return (metal[a] or metal[b]) and symbols[a] != "H" and symbols[b] != "H"

    ref_contacts = {p for p in wanted if metal_heavy(p)}
    found_contacts = {p for p in seen if metal_heavy(p)}
    wanted -= ref_contacts
    seen -= found_contacts

    def contact(pair: tuple[int, int]) -> tuple[int, int, float, float]:
        i, j = pair
        return (i, j, _distance_xyz(reference_xyz, i, j), _distance_xyz(found_xyz, i, j))

    formed = tuple(contact(p) for p in sorted(found_contacts - ref_contacts))
    lost = tuple(contact(p) for p in sorted(ref_contacts - found_contacts))

    def parent(bonds: set[tuple[int, int]], h: int) -> int | None:
        partners = [b[0] if b[1] == h else b[1] for b in bonds if h in b]
        return partners[0] if len(partners) == 1 else None

    h_moved = tuple(
        (h, then, now)
        for h in range(n_atoms)
        if symbols[h] == "H"
        and (then := parent(wanted, h)) is not None
        and (now := parent(seen, h)) is not None
        and then != now
    )

    _forming_bound = {
        _pair(*p): float(bound)
        for p in _pairs(forming)
        if (bound := (forming_max or {}).get(_pair(*p))) is not None
    }
    leaving: set[int] = set()  # H that leave the single-parent check and the H counts
    reason: IdentityReason | None = None
    for a, b in sorted(declared):
        for h, other in ((a, b), (b, a)):
            if symbols[h] == "H" and symbols[other] != "H":
                leaving.add(h)
    for h in sorted(leaving):
        partners = [b if a == h else a for a, b in sorted(declared) if h in (a, b)]
        cutoff = [
            _forming_bound[_pair(h, p)]
            if _pair(h, p) in _forming_bound
            else covalent_radius_angstrom("H")
            + covalent_radius_angstrom(symbols[p])
            + _PERCEIVER_MARGIN_ANGSTROM
            for p in partners
        ]
        if not any(
            _distance_xyz(found_xyz, h, p) <= c for p, c in zip(partners, cutoff, strict=True)
        ):
            reason = reason or "h_not_single_parent"
    moves: list[tuple[int, int, int]] = []
    for triple in allowed_h_moves:
        h, x, y = (int(a) for a in triple)
        leaving.add(h)
        now, then = parent(seen, h), parent(wanted, h)
        if now is None:
            reason = reason or "h_not_single_parent"
        elif now not in (x, y):
            reason = reason or "h_count_differs"
        elif then is not None and then != now:
            moves.append((h, then, now))

    if not gate_heavy:
        heavy = {p for p in wanted | seen if symbols[p[0]] != "H" and symbols[p[1]] != "H"}
        wanted -= heavy
        seen -= heavy
    wanted = {p for p in wanted if not leaving.intersection(p)}
    seen = {p for p in seen if not leaving.intersection(p)}
    judged = ["Xx" if a in leaving else s for a, s in enumerate(symbols)]
    chemistry = same_chemistry(judged, seen, wanted, protected_atoms=protected)
    if reason is None and chemistry.rule is None:
        reason = chemistry.reason
    return IdentityVerdict(
        passed=reason is None,
        reason=reason,
        h_moved=h_moved,
        metal_contacts_formed=formed,
        metal_contacts_lost=lost,
        h_move=tuple(sorted(moves)),
    )


def _pair(i: int, j: int) -> tuple[int, int]:
    return (i, j) if i < j else (j, i)


def forming_distance_bounds(
    symbols: Sequence[str], forming: Iterable[Sequence[int]], options: TSValidationOptions
) -> dict[tuple[int, int], float]:
    """The TS validator's forming-distance maximum for each forming pair (lead ruling 1).

    The same number ``forming_window_for`` gives the validator: the element-pair table entry, else
    the options' window (the template's ``forming_window_angstrom`` once ``with_forming_window``
    applied it). Passed to ``identity_check`` as ``forming_max``; a minimum has no forming pairs.
    """
    return {
        p: forming_window_for(symbols[p[0]], symbols[p[1]], options)[1] for p in _pairs(forming)
    }


def relabel_permutation(n_atoms: int, moved: Iterable[Sequence[int]]) -> tuple[int, ...]:
    """Return ``perm`` from the recorded ``(label, found index)`` pairs that moved."""
    perm = list(range(n_atoms))
    for label, found in moved:
        perm[label] = found
    return tuple(perm)


def relabelled(state: MolecularState, perm: Sequence[int]) -> MolecularState:
    """Return ``state`` with the coordinates of atom ``perm[label]`` at ``label``.

    Only hydrogens trade places, so the symbols are unchanged. Never an engine input.
    """
    coordinates = [list(state.coordinates[found]) for found in perm]
    return MolecularState.model_validate({**state.model_dump(), "coordinates": coordinates})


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

    A structure that differs only by relabelled hydrogens (``same_chemistry``; the allowed pairs
    ignored, their atoms and the active ones protected) is audited with its hydrogens relabelled:
    it is intact, with ``identity_rule: h_relabel`` and the moved pairs (v0.10.0, ADR-0074 as
    amended).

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
    identity = same_chemistry(
        end.symbols,
        perceived,
        reference,
        ignored_pairs=allowed,
        protected_atoms=active.union(*allowed),
    )
    if identity.rule == "h_relabel":
        end = relabelled(end, identity.perm)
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
        identity_rule="h_relabel" if identity.moved else "exact",
        h_relabel=identity.moved,
    )


__all__ = [
    "BondChange",
    "BondChangeKind",
    "ChemistryIdentity",
    "IdentityVerdict",
    "TopologyAudit",
    "TopologyReferenceError",
    "audit_structure",
    "declared_bonds_from_smiles",
    "fragment_count",
    "identity_check",
    "relabel_permutation",
    "relabelled",
    "same_chemistry",
    "start_matches_declared",
]
