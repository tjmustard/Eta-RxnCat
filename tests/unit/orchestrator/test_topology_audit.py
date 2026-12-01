"""The covalent topology audit (v0.9.0 R1, R2, R6): classification, rings, fragments, references."""

import pytest

from eta_rxncat.core import MolecularState
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.orchestrator.topology_audit import (
    TopologyReferenceError,
    audit_structure,
    declared_bonds_from_smiles,
    fragment_count,
    start_matches_declared,
)


def state(symbols: list[str], coordinates: list[list[float]]) -> MolecularState:
    """A neutral singlet."""
    return MolecularState(symbols=symbols, coordinates=coordinates, charge=0, spin_multiplicity=1)


# Pd-PH3: Pd-P is bonded below 2.91 A (Rcov 1.39 + 1.07 + 0.45), P-H below 1.83 A.
PDPH3_SYMBOLS = ["Pd", "P", "H", "H", "H"]
PDPH3_BONDED = [[0, 0, 0], [2.3, 0, 0], [3.0, 1.2, 0], [3.0, -0.6, 1.04], [3.0, -0.6, -1.04]]
PDPH3_DISSOCIATED = [
    [-1.3, 0, 0],
    [2.3, 0, 0],
    [3.0, 1.2, 0],
    [3.0, -0.6, 1.04],
    [3.0, -0.6, -1.04],
]
PDPH3_REFERENCE = [(0, 1), (1, 2), (1, 3), (1, 4)]

# C3 whose (0, 2) bond is open; the ring 0-1-2 declares (0, 1), (0, 2), (1, 2).
RING_REFERENCE = [(0, 1), (0, 2), (1, 2)]
RING_CLOSED = [[0, 0, 0], [1.5, 0, 0], [0.75, 1.3, 0]]
RING_OPEN = [[0, 0, 0], [1.5, 0, 0], [3.0, 0.5, 0]]

# O-H...N: the proton sits on O at the start and on N at the end.
PROTON_SYMBOLS = ["O", "H", "N"]
PROTON_ON_O = [[0, 0, 0], [0.97, 0, 0], [2.6, 0, 0]]
PROTON_ON_N = [[0, 0, 0], [1.6, 0, 0], [2.6, 0, 0]]


def test_reference_geometries_perceive_as_their_reference_graphs() -> None:
    """The fixtures below are what the tests say they are."""
    assert perceive_bonds(state(PDPH3_SYMBOLS, PDPH3_BONDED)) == PDPH3_REFERENCE
    assert perceive_bonds(state(["C"] * 3, RING_CLOSED)) == RING_REFERENCE
    assert perceive_bonds(state(PROTON_SYMBOLS, PROTON_ON_O)) == [(0, 1)]
    assert perceive_bonds(state(PROTON_SYMBOLS, PROTON_ON_N)) == [(1, 2)]


def test_intact_structure_has_no_change() -> None:
    """An unchanged structure is intact, with equal counts and one fragment."""
    audit = audit_structure(PDPH3_REFERENCE, state(PDPH3_SYMBOLS, PDPH3_BONDED))
    assert audit.intact_bool
    assert audit.changes == []
    assert (audit.n_bonds_reference, audit.n_bonds_end) == (4, 4)
    assert (audit.fragments_reference, audit.fragments_end) == (1, 1)


def test_reference_order_and_pair_order_do_not_matter() -> None:
    """Bonds compare as sorted pairs, order-free."""
    shuffled = [(3, 1), (4, 1), (1, 0), (2, 1)]
    assert audit_structure(shuffled, state(PDPH3_SYMBOLS, PDPH3_BONDED)).intact_bool


def test_pd_p_dissociation_is_a_spectator_break_and_splits_the_fragment() -> None:
    """Pd-P dissociation: one spectator_broken bond, with both distances, and two fragments."""
    audit = audit_structure(
        PDPH3_REFERENCE,
        state(PDPH3_SYMBOLS, PDPH3_DISSOCIATED),
        start=state(PDPH3_SYMBOLS, PDPH3_BONDED),
    )
    assert not audit.intact_bool
    assert [(c.atoms, c.kind) for c in audit.changes] == [((0, 1), "spectator_broken")]
    change = audit.changes[0]
    assert change.distance_start_angstrom == pytest.approx(2.3)
    assert change.distance_end_angstrom == pytest.approx(3.6)
    assert (audit.fragments_reference, audit.fragments_end) == (1, 2)
    assert (audit.n_bonds_reference, audit.n_bonds_end) == (4, 3)


def test_distance_start_is_none_without_a_start_geometry() -> None:
    """No start geometry, no start distance."""
    audit = audit_structure(PDPH3_REFERENCE, state(PDPH3_SYMBOLS, PDPH3_DISSOCIATED))
    assert audit.changes[0].distance_start_angstrom is None


def test_ring_opening_is_a_spectator_break_even_when_its_atoms_are_active() -> None:
    """A missing declared-ring bond is spectator_broken even when it touches the active set."""
    open_ring = state(["C"] * 3, RING_OPEN)
    plain = audit_structure(RING_REFERENCE, open_ring, active_atom_indices=[0, 2])
    assert [(c.atoms, c.kind) for c in plain.changes] == [((0, 2), "active_broken")]
    ringed = audit_structure(
        RING_REFERENCE, open_ring, active_atom_indices=[0, 2], spectator_rings=[[0, 1, 2]]
    )
    assert [(c.atoms, c.kind) for c in ringed.changes] == [((0, 2), "spectator_broken")]
    assert not ringed.intact_bool


def test_a_broken_bond_outside_every_declared_ring_keeps_its_active_kind() -> None:
    """Only ring bonds are forced to spectator: a chain bond to an active atom stays active."""
    reference = [*RING_REFERENCE, (2, 3)]
    attached = state(["C"] * 4, [*RING_OPEN, [4.5, 0.5, 0]])
    audit = audit_structure(
        reference, attached, active_atom_indices=[2, 3], spectator_rings=[[0, 1, 2]]
    )
    assert [(c.atoms, c.kind) for c in audit.changes] == [((0, 2), "spectator_broken")]
    detached = state(["C"] * 4, [*RING_OPEN, [5.2, 0.5, 0]])
    outside = audit_structure(
        reference, detached, active_atom_indices=[2, 3], spectator_rings=[[0, 1, 2]]
    )
    assert [(c.atoms, c.kind) for c in outside.changes] == [
        ((0, 2), "spectator_broken"),
        ((2, 3), "active_broken"),
    ]


def test_proton_shift_classification_follows_the_active_set() -> None:
    """A proton moving O to N is spectator_* without an active set and active_* with one."""
    end = state(PROTON_SYMBOLS, PROTON_ON_N)
    spectator = audit_structure([(0, 1)], end)
    assert [(c.atoms, c.kind) for c in spectator.changes] == [
        ((0, 1), "spectator_broken"),
        ((1, 2), "spectator_formed"),
    ]
    active = audit_structure([(0, 1)], end, active_atom_indices=[1])
    assert [(c.atoms, c.kind) for c in active.changes] == [
        ((0, 1), "active_broken"),
        ((1, 2), "active_formed"),
    ]
    assert (active.fragments_reference, active.fragments_end) == (2, 2)


def test_one_active_atom_makes_a_change_active() -> None:
    """Only the bond that touches the active atom is active."""
    audit = audit_structure([(0, 1)], state(PROTON_SYMBOLS, PROTON_ON_N), active_atom_indices=[2])
    assert [(c.atoms, c.kind) for c in audit.changes] == [
        ((0, 1), "spectator_broken"),
        ((1, 2), "active_formed"),
    ]


def test_allowed_changes_are_kept_in_changes_and_make_the_audit_intact() -> None:
    """A forming bond is listed, allowed, and does not break intactness; an unlisted one does."""
    bonded = state(["C", "C"], [[0, 0, 0], [1.5, 0, 0]])
    audit = audit_structure([], bonded, active_atom_indices=[0, 1], allowed_changes=[(1, 0)])
    assert [(c.atoms, c.kind) for c in audit.changes] == [((0, 1), "active_formed")]
    assert audit.allowed_changes == [(0, 1)]
    assert audit.intact_bool
    assert (audit.fragments_reference, audit.fragments_end) == (2, 1)
    not_allowed = audit_structure([], bonded, active_atom_indices=[0, 1])
    assert not not_allowed.intact_bool


def test_an_index_outside_the_structure_is_refused() -> None:
    """Indices past the structure and a start of another size are refused."""
    end = state(PROTON_SYMBOLS, PROTON_ON_O)
    with pytest.raises(TopologyReferenceError):
        audit_structure([(0, 7)], end)
    with pytest.raises(TopologyReferenceError):
        audit_structure([(0, 1)], end, active_atom_indices=[3])
    with pytest.raises(TopologyReferenceError):
        audit_structure([(0, 1)], end, start=state(["H", "H"], [[0, 0, 0], [0.74, 0, 0]]))


def test_fragment_count() -> None:
    """Connected components, isolated atoms included."""
    assert fragment_count(5, []) == 5
    assert fragment_count(5, [(0, 1), (3, 4)]) == 3
    assert fragment_count(3, [(0, 1), (1, 2), (0, 2)]) == 1


def test_start_matches_declared_is_recorded_not_gated() -> None:
    """The start check is a boolean; it never raises."""
    assert start_matches_declared(PDPH3_REFERENCE, state(PDPH3_SYMBOLS, PDPH3_BONDED))
    assert not start_matches_declared(PDPH3_REFERENCE, state(PDPH3_SYMBOLS, PDPH3_DISSOCIATED))


def test_declared_bonds_from_smiles_follow_addhs_order() -> None:
    """Heavy atoms first, then the hydrogens RDKit adds."""
    assert declared_bonds_from_smiles("O", ["O", "H", "H"]) == [(0, 1), (0, 2)]
    assert declared_bonds_from_smiles("C=C", ["C", "C", "H", "H", "H", "H"]) == [
        (0, 1),
        (0, 2),
        (0, 3),
        (1, 4),
        (1, 5),
    ]


def test_declared_bonds_refuse_another_atom_order_and_a_bad_smiles() -> None:
    """No silent remap: another order, another count or an unparsable SMILES raises."""
    with pytest.raises(TopologyReferenceError):
        declared_bonds_from_smiles("O", ["H", "O", "H"])
    with pytest.raises(TopologyReferenceError):
        declared_bonds_from_smiles("C=C", ["C", "C"])
    with pytest.raises(TopologyReferenceError):
        declared_bonds_from_smiles("not a smiles(", ["C"])
