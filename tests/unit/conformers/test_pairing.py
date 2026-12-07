"""The exact graph-consistent pairing (OPR.0.10.4.8, ADR-0098).

Each mutation test is built so that one mechanism catches it: the cross-methyl test and the
automorphism assertion (S3 as a per-part Hungarian), the ring-relabel test (no refinement), the
multi-start test (one start), the mirror test (reflections allowed), the OH test (no displacement
check), the near-cutoff test (no guard) and the one-structure test (count after guard).
"""

import numpy as np
import pytest
from pairing_cases import (
    INT4ATRANS,
    FrameCase,
    Mol,
    agostic_in_frame,
    agostic_methyl,
    cp_methyl_metal,
    embedded,
    eta2_alkene_metal,
    frame_cases,
    hydride_in_frame,
    metal_hydride,
    neighbours,
    oh_rotamer_pair,
    random_rigid,
    read_xyz,
    turn_group,
)

from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers._rmsd import _table, min_rmsds
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds

RNG = np.random.default_rng(20261207)

# The displacement limit D (ADR-0098 decision 3; TJ Q-D6 A, 12-07: "A: 0.781 A (Rec)"): the
# midpoint of the measured gap between 0.536 A (NHC TS5RR, the largest displacement of a pair
# under 0.125 A) and 1.026 A (the agostic H opened, in a ~100-atom frame). Defined once here.
D = 0.781
RMSD_MAX = 0.125


def graph_of(mol: Mol, **kw: object) -> P.PairingGraph:
    """Graph of."""
    return P.PairingGraph.build(mol.symbols, mol.bonds, **kw)  # type: ignore[arg-type]


def relabel(xyz: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Return the structure with atom ``i`` taking the coordinates of atom ``perm[i]``."""
    return np.asarray(xyz[perm])


def random_automorphism(mol: Mol, seed: int) -> np.ndarray:
    """Random automorphism."""
    perms, _ = _table(mol.symbols, mol.bonds, 100_000, False)
    return np.asarray(perms[np.random.default_rng(seed).integers(len(perms))])


def parent(mol: Mol, atom: int) -> int:
    """Parent."""
    return neighbours(mol.bonds, atom)[0]


def exact_min(mol: Mol, ref: np.ndarray, other: np.ndarray) -> float:
    """Return Eta's exact minimum over every automorphism (all atoms, proper rotations)."""
    perms, atoms = _table(mol.symbols, mol.bonds, 100_000, False)
    return float(min_rmsds(ref, [other], perms, atoms)[0])


# --- basics ------------------------------------------------------------------------------------


def test_identical_is_zero() -> None:
    """Identical is zero."""
    mol = embedded("CC(C)(C)O")
    result = P.pair_rmsd(graph_of(mol), mol.xyz[0], mol.xyz[0])
    assert result.rmsd == pytest.approx(0.0, abs=1e-9)
    assert result.max_displacement == pytest.approx(0.0, abs=1e-9)


def test_rigid_motion_is_zero() -> None:
    """Rigid motion is zero."""
    mol = embedded("CC(C)(C)O")
    moved = random_rigid(mol.xyz[0], RNG)
    assert P.pair_rmsd(graph_of(mol), mol.xyz[0], moved).rmsd == pytest.approx(0.0, abs=1e-9)


def test_mirror_image_is_not_matched() -> None:
    """Mirror image is not matched."""
    mol = embedded("C(F)(Cl)Br")  # chiral: no automorphism turns it onto its mirror image
    ref = mol.xyz[0]
    mirror = ref * np.array([1.0, 1.0, -1.0])
    assert P.pair_rmsd(graph_of(mol), ref, mirror).rmsd > 0.2


# --- symmetric groups --------------------------------------------------------------------------


def test_methyl_turned_120_is_zero() -> None:
    """Methyl turned 120 is zero."""
    mol = embedded("Cc1ccccc1")
    c = mol.symbols.index("C")
    hs = [j for j in neighbours(mol.bonds, c) if mol.symbols[j] == "H"]
    ring = next(j for j in neighbours(mol.bonds, c) if mol.symbols[j] == "C")
    turned = turn_group(mol.xyz[0], hs, c, ring, 120.0)
    result = P.pair_rmsd(graph_of(mol), mol.xyz[0], turned)
    # RDKit's methyl is not exactly three-fold, so the minimum is small, not zero: it is eta's
    # exact minimum, and far below what the unpermuted atoms give
    assert result.rmsd == pytest.approx(exact_min(mol, mol.xyz[0], turned), abs=1e-9)
    assert result.rmsd < 0.06
    assert P.pair_rmsd(graph_of(mol), turned, turned).rmsd == pytest.approx(0.0, abs=1e-9)
    assert result.mapping != tuple(range(len(mol.symbols)))


def test_tbutyl_turned_never_crosses_methyls() -> None:
    """Tbutyl turned never crosses methyls."""
    mol = embedded("CC(C)(C)O")
    quaternary = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C"
        and len(neighbours(mol.bonds, i)) == 4
        and sum(mol.symbols[j] == "C" for j in neighbours(mol.bonds, i)) == 3
    )
    methyls = [j for j in neighbours(mol.bonds, quaternary) if mol.symbols[j] == "C"]
    first = methyls[0]
    hs = [j for j in neighbours(mol.bonds, first) if mol.symbols[j] == "H"]
    ref = mol.xyz[0]
    turned = turn_group(ref, hs, first, quaternary, 120.0)
    graph = graph_of(mol)
    relabelled = relabel(random_rigid(ref, RNG), random_automorphism(mol, 3))
    # the hydrogens of two methyls exchange places: a per-part assignment (no graph) would pair
    # them across methyls for a cost of zero, the graph-consistent one cannot
    second = methyls[1]
    h_first, h_second = hs, [j for j in neighbours(mol.bonds, second) if mol.symbols[j] == "H"]
    crossed = ref.copy()
    crossed[h_first], crossed[h_second] = ref[h_second].copy(), ref[h_first].copy()
    for other, zero in ((turned, False), (relabelled, True), (crossed, False)):
        result = P.pair_rmsd(graph, ref, other)
        if zero:
            assert result.rmsd == pytest.approx(0.0, abs=1e-9)
        else:
            assert result.rmsd == pytest.approx(exact_min(mol, ref, other), abs=1e-9)
        if other is crossed:
            assert result.rmsd > 0.3  # a cross-methyl assignment would give 0.0
        assert graph.is_automorphism(result.mapping)
        for h, symbol in enumerate(mol.symbols):
            if symbol == "H":
                # the carbon an H maps to is the image of the H's own carbon
                assert parent(mol, result.mapping[h]) == result.mapping[parent(mol, h)]


def test_cp_ring_turned_72_moves_each_ch_together() -> None:
    """Cp ring turned 72 moves each ch together."""
    a = cp_methyl_metal(RNG, 0.0, 0.0)
    b = cp_methyl_metal(RNG, 72.0, 0.0)
    graph = graph_of(a)
    result = P.pair_rmsd(graph, a.xyz[0], b.xyz[0])
    assert result.rmsd < 0.03  # the two draws differ by 0.01 A of noise only
    for ring_c in range(1, 6):
        h = ring_c + 5
        assert result.mapping[h] == result.mapping[ring_c] + 5


@pytest.mark.parametrize("smiles", ["Cc1ccccc1", "Cc1cc(C)cc(C)c1"])
def test_aryl_relabelling_keeps_ortho_and_meta_consistent(smiles: str) -> None:
    """Aryl relabelling keeps ortho and meta consistent."""
    mol = embedded(smiles)
    ref = mol.xyz[0]
    graph = graph_of(mol)
    # the refined partition is exactly eta's automorphism orbits: ortho, meta and para carbons
    # and their hydrogens are separate classes (a graph that was not refined has one class per
    # element, and the ring flip would then be paired anywhere)
    perms, _ = _table(mol.symbols, mol.bonds, 100_000, False)
    orbits = {tuple(sorted({int(p[i]) for p in perms})) for i in range(len(mol.symbols))}
    assert set(graph.classes) == orbits
    assert graph.class_count > 2 * len(set(mol.symbols))
    for seed in (1, 2, 3):
        other = random_rigid(relabel(ref, random_automorphism(mol, seed)), RNG)
        result = P.pair_rmsd(graph, ref, other)
        assert result.rmsd == pytest.approx(0.0, abs=1e-9)
        assert graph.is_automorphism(result.mapping)


def test_diastereotopic_ch2_swap_is_the_same_structure() -> None:
    """No parity: swapping the two H of a CH2 on a chiral molecule is the same point set."""
    mol = embedded("CC(O)CC")
    ch2 = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C"
        and sorted(mol.symbols[j] for j in neighbours(mol.bonds, i)) == ["C", "C", "H", "H"]
        and any(
            len([k for k in neighbours(mol.bonds, j) if mol.symbols[k] == "C"]) == 2
            for j in neighbours(mol.bonds, i)
            if mol.symbols[j] == "C"
        )
    )
    h1, h2 = [j for j in neighbours(mol.bonds, ch2) if mol.symbols[j] == "H"]
    swapped = mol.xyz[0].copy()
    swapped[[h1, h2]] = swapped[[h2, h1]]
    result = P.pair_rmsd(graph_of(mol), mol.xyz[0], swapped)
    assert result.rmsd == pytest.approx(0.0, abs=1e-9)
    assert result.mapping[h1] == h2 and result.mapping[h2] == h1


# --- exactness against eta's own automorphism table ---------------------------------------------


@pytest.mark.parametrize("smiles", ["CC", "CC(C)(C)O", "Cc1ccccc1"])
def test_equals_the_exact_automorphism_minimum(smiles: str) -> None:
    """Equals the exact automorphism minimum."""
    mol = embedded(smiles, n=6)
    perms, atoms = _table(mol.symbols, mol.bonds, 100_000, False)
    graph = graph_of(mol)
    for other in mol.xyz[1:]:
        exact = min_rmsds(mol.xyz[0], [other], perms, atoms)[0]
        assert P.pair_rmsd(graph, mol.xyz[0], other).rmsd == pytest.approx(exact, abs=1e-9)


def test_equals_the_exact_minimum_on_a_cp_metal_model() -> None:
    """Equals the exact minimum on a cp metal model."""
    states = [
        cp_methyl_metal(RNG, float(RNG.uniform(0, 72)), float(RNG.uniform(0, 120)))
        for _ in range(6)
    ]
    mol = states[0]
    perms, atoms = _table(mol.symbols, mol.bonds, 100_000, False)
    graph = graph_of(mol)
    for other in states[1:]:
        exact = min_rmsds(mol.xyz[0], [other.xyz[0]], perms, atoms)[0]
        assert P.pair_rmsd(graph, mol.xyz[0], other.xyz[0]).rmsd == pytest.approx(exact, abs=1e-9)


# --- multi-start -------------------------------------------------------------------------------


def test_one_start_can_stop_at_a_higher_minimum_than_the_search() -> None:
    """One start can stop at a higher minimum than the search."""
    mol = embedded("Cc1cc(C)cc(C)c1", n=6)
    graph = graph_of(mol)
    ref = P._centred(mol.xyz[0])
    gaps = []
    for other_xyz in mol.xyz[1:]:
        other = P._centred(other_xyz)
        _, single, _, _ = P._best_for_start(graph, ref, other, np.eye(3))
        full = P.pair_rmsd(graph, mol.xyz[0], other_xyz).rmsd
        gaps.append(single - full)
        assert full <= single + 1e-12
    assert max(gaps) > 0.02  # at least one state where the identity start alone is wrong
    assert any(P.pair_rmsd(graph, mol.xyz[0], x).start != "identity" for x in mol.xyz[1:])


# --- count first -------------------------------------------------------------------------------


def test_guard_is_never_built_for_one_structure() -> None:
    """Guard is never built for one structure."""
    mol = embedded("CC", n=1)

    def boom(*args: object, **kwargs: object) -> P.UncertainAtoms:
        """Boom."""
        raise AssertionError("the guard was evaluated")

    one = P.ensemble_guard(mol.symbols, mol.xyz, mol.bonds, 0.1, 0.1, guard=boom)
    assert one == P.UncertainAtoms()
    with pytest.raises(AssertionError):
        P.ensemble_guard(mol.symbols, mol.xyz * 2, mol.bonds, 0.1, 0.1, guard=boom)


# --- the displacement check --------------------------------------------------------------------


def test_oh_rotamer_is_merged_by_rmsd_and_split_by_displacement() -> None:
    """Oh rotamer is merged by rmsd and split by displacement."""
    mol, xyz, rotamer, h = oh_rotamer_pair()
    n = len(mol.symbols)
    assert n >= 163
    graph = graph_of(mol)
    assert graph.class_size(h) == 1  # partition: the O-H hydrogen is its own part
    for state in (xyz, rotamer):
        assert P.uncertain_atoms(mol.symbols, state, mol.bonds, 0.1, 0.1).atoms == frozenset()
    result = P.pair_rmsd(graph, xyz, rotamer)  # guard: nothing uncertain in either state
    assert result.rmsd < RMSD_MAX  # RMSD alone would call it the same structure
    assert result.moved_atom == h
    assert 1.4 < result.max_displacement < 1.7
    assert P.same_structure(result, RMSD_MAX, 1e9)
    assert not P.same_structure(result, RMSD_MAX, D)


def test_same_structure_operators() -> None:
    """Same structure operators."""
    mol = embedded("CC", n=2)
    result = P.pair_rmsd(graph_of(mol), mol.xyz[0], mol.xyz[1])
    edge = result.rmsd
    assert not P.same_structure(result, edge, 10.0, "lt")
    assert P.same_structure(result, edge, 10.0, "le")
    assert not P.same_structure(result, 10.0, result.max_displacement, "le")


# --- the guard ---------------------------------------------------------------------------------


def test_heavy_contact_inside_b_of_the_cutoff_is_uncertain_and_outside_is_not() -> None:
    """Heavy contact inside b of the cutoff is uncertain and outside is not."""
    mol = metal_hydride()
    xyz = mol.xyz[0]
    r_ir = P._covalent_radius("Ir")
    r_c = P._covalent_radius("C")
    cutoff = r_ir + r_c + P.PERCEIVER_MARGIN
    near = xyz.copy()
    near[2] = [cutoff - 0.04, 0.0, 0.0]
    far = xyz.copy()
    far[2] = [cutoff - 0.30, 0.0, 0.0]
    inside = P.uncertain_atoms(mol.symbols, near, mol.bonds, 0.10, 0.10)
    outside = P.uncertain_atoms(mol.symbols, far, mol.bonds, 0.10, 0.10)
    assert {0, 2} <= inside.atoms
    assert {0, 2}.isdisjoint(outside.atoms)
    assert any(e.kind == "heavy_pair" and e.atoms == (0, 2) for e in inside.events)


def test_agostic_h_gap_rule_fires_below_two_b_h() -> None:
    """Agostic h gap rule fires below two b h."""
    mol = agostic_methyl()
    xyz = mol.xyz[0]
    fired = P.uncertain_atoms(mol.symbols, xyz, mol.bonds, 0.1, 0.5)
    quiet = P.uncertain_atoms(mol.symbols, xyz, mol.bonds, 0.1, 0.3)
    assert fired.atoms == {2}
    assert quiet.atoms == frozenset()
    (event,) = fired.events
    assert event.kind == "h_gap" and event.atoms[:2] == (2, 1)
    assert event.value == pytest.approx(0.71, abs=0.02)


def test_singleton_atoms_only_split_classes() -> None:
    """Singleton atoms only split classes."""
    mol = embedded("CC(C)(C)O")
    free = graph_of(mol)
    h = next(i for i, s in enumerate(mol.symbols) if s == "H" and parent(mol, i) == 0)
    pinned = graph_of(mol, singletons={h})
    assert pinned.class_count > free.class_count
    assert free.class_size(h) > pinned.class_size(h) == 1
    result = P.pair_rmsd(
        pinned, mol.xyz[0], relabel(random_rigid(mol.xyz[0], RNG), np.arange(len(mol.symbols)))
    )
    assert result.mapping[h] == h  # a singleton pairs with itself only


# --- hard cases: partition, guard, one verdict -------------------------------------------------


def contact_at(mol: Mol, metal: int, atom: int, offset: float) -> np.ndarray:
    """Return the first structure with ``atom`` moved along the M line to cutoff + ``offset``."""
    xyz = mol.xyz[0].copy()
    cutoff = (
        P._covalent_radius(mol.symbols[metal])
        + P._covalent_radius(mol.symbols[atom])
        + P.PERCEIVER_MARGIN
    )
    direction = xyz[atom] - xyz[metal]
    xyz[atom] = xyz[metal] + direction / np.linalg.norm(direction) * (cutoff + offset)
    return xyz


def test_cp_ring_is_one_part_when_all_metal_carbon_bonds_are_perceived() -> None:
    """Cp ring: one part, quiet guard, same under a turn; an uncertain M-C contact splits it."""
    mol = cp_methyl_metal(RNG, 0.0, 0.0)
    turned = cp_methyl_metal(RNG, 72.0, 120.0)
    graph = graph_of(mol)
    assert tuple(range(1, 6)) in graph.classes  # partition: ring C one part
    assert tuple(range(6, 11)) in graph.classes
    quiet = P.uncertain_atoms(mol.symbols, mol.xyz[0], mol.bonds, 0.3, 0.25)
    assert quiet.atoms == frozenset()  # guard: every M-C contact is well inside the cutoff
    same = P.pair_rmsd(graph, mol.xyz[0], turned.xyz[0])
    assert P.same_structure(same, RMSD_MAX, D)  # verdict: a ring turn is the same structure
    # an uncertain M-C contact pins that carbon (and the metal): the ring splits, and the same
    # ring turn is then not merged (fail-safe)
    near = contact_at(mol, 0, 1, -0.04)
    guard = P.uncertain_atoms(mol.symbols, near, mol.bonds, 0.1, 0.1)
    assert {0, 1} <= guard.atoms
    pinned = graph_of(mol, singletons=guard.atoms)
    assert tuple(range(1, 6)) not in pinned.classes
    split = P.pair_rmsd(pinned, mol.xyz[0], turned.xyz[0])
    assert not P.same_structure(split, RMSD_MAX, D)


def test_eta2_alkene_both_carbons_are_one_class_and_swap() -> None:
    """Eta2 alkene: C=C ends one class, quiet guard, swap is the same; a pinned carbon splits it."""
    mol = eta2_alkene_metal()
    graph = graph_of(mol)
    assert (1, 2) in graph.classes and (3, 4, 5, 6) in graph.classes  # partition
    quiet = P.uncertain_atoms(mol.symbols, mol.xyz[0], mol.bonds, 0.3, 0.25)
    assert quiet.atoms == frozenset()  # guard: both M-C contacts are far from the cutoff
    swapped = mol.xyz[0].copy()
    swapped[[1, 2]] = swapped[[2, 1]]
    swapped[[3, 4, 5, 6]] = swapped[[5, 6, 3, 4]]
    result = P.pair_rmsd(graph, mol.xyz[0], swapped)
    assert result.rmsd == pytest.approx(0.0, abs=1e-9)
    assert P.same_structure(result, RMSD_MAX, D)  # verdict: the swap is the same structure
    near = contact_at(mol, 0, 1, 0.04)  # one Pd-C contact just past the cutoff: uncertain
    guard = P.uncertain_atoms(mol.symbols, near, mol.bonds, 0.1, 0.1)
    assert {0, 1} <= guard.atoms
    pinned = graph_of(mol, singletons=guard.atoms)
    assert (1, 2) not in pinned.classes
    # the swap is also a proper rotation about z, so the pinned carbon still pairs with itself
    # and the verdict stays "same": the split costs nothing where the geometry is symmetric
    pinned_result = P.pair_rmsd(pinned, mol.xyz[0], swapped)
    assert pinned_result.mapping[1] == 1
    assert P.same_structure(pinned_result, RMSD_MAX, D)


def test_metal_hydride_is_its_own_part_and_a_moved_hydride_is_different() -> None:
    """Hydride: its own part, quiet guard unless bridging, and a moved hydride is different."""
    mol = metal_hydride()
    graph = graph_of(mol)
    assert (1,) in graph.classes and (3, 4, 5) in graph.classes  # partition
    quiet = P.uncertain_atoms(mol.symbols, mol.xyz[0], mol.bonds, 0.3, 0.25)
    assert quiet.atoms == frozenset()  # guard: the hydride has one near metal, no gap to fear
    bridging = mol.xyz[0].copy()
    bridging[1] = [1.0, 0.3, 0.0]  # nearly equidistant to Ir and C
    assert 1 in P.uncertain_atoms(mol.symbols, bridging, mol.bonds, 0.1, 0.1).atoms
    moved = mol.xyz[0].copy()
    moved[1] = [0.0, 1.6, 0.0]
    result = P.pair_rmsd(graph, mol.xyz[0], moved)
    assert result.moved_atom == 1
    assert not P.same_structure(result, RMSD_MAX, D)  # verdict: different
    assert P.same_structure(P.pair_rmsd(graph, mol.xyz[0], mol.xyz[0]), RMSD_MAX, D)


def test_agostic_case_hydrogens_pair_inside_their_parent() -> None:
    """Agostic: methyl H one class as a graph, the gap rule pins the agostic H, opening differs."""
    mol = agostic_methyl()
    graph = graph_of(mol)
    assert (2, 3, 4) in graph.classes  # partition: as a graph the three methyl H are equivalent
    guard = P.uncertain_atoms(mol.symbols, mol.xyz[0], mol.bonds, 0.1, 0.5)
    assert guard.atoms == {2}  # guard: the gap rule fires below 2 B_H
    guarded = graph_of(mol, singletons=guard.atoms)
    assert (3, 4) in guarded.classes and (2,) in guarded.classes
    opened = mol.xyz[0].copy()
    opened[2] = [2.55, 0.85, 0.0]  # the agostic H opened to a terminal site
    result = P.pair_rmsd(guarded, mol.xyz[0], opened)
    assert result.moved_atom == 2
    assert not P.same_structure(result, RMSD_MAX, D)  # verdict: different
    assert P.same_structure(P.pair_rmsd(guarded, mol.xyz[0], mol.xyz[0]), RMSD_MAX, D)


def test_int4atrans_near_cutoff_ru_h_contact_is_not_a_bond_and_the_guard_leaves_it() -> None:
    """The shipped Ru structure: Ru0-H79 is 2.215 A (cutoff 2.22 A) but H79 bonds N75 only."""
    symbols, xyz = read_xyz(INT4ATRANS)
    symbols = [s.capitalize() for s in symbols]
    state = MolecularState(symbols=symbols, coordinates=xyz.tolist(), charge=0, spin_multiplicity=1)
    bonds = perceive_bonds(state)
    assert (0, 79) not in bonds and (75, 79) in bonds
    assert float(np.linalg.norm(xyz[0] - xyz[79])) == pytest.approx(2.2148, abs=1e-3)
    guard = P.uncertain_atoms(symbols, xyz, bonds, 0.05, 0.25)
    assert 79 not in guard.atoms  # nearest N 1.06 A, second-nearest C 2.06 A: no gap to fear
    graph = P.PairingGraph.build(symbols, bonds)
    assert graph.n_atoms == 100 and graph.class_count < 100
    moved = random_rigid(xyz, RNG)
    assert P.pair_rmsd(graph, xyz, moved).rmsd == pytest.approx(0.0, abs=1e-9)
    shifted = xyz.copy()
    shifted[79] += np.array([1.6, 0.0, 0.0])
    result = P.pair_rmsd(graph, xyz, shifted)
    assert result.moved_atom == 79 and result.max_displacement > 1.2
    assert not P.same_structure(result, RMSD_MAX, D)


def test_h_coordinates_swapped_between_methyls_are_not_a_free_assignment() -> None:
    """Zero cost needs an H to cross methyls; the graph forbids it, so the RMSD stays large."""
    mol = embedded("CC(C)(C)O")
    quaternary = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C" and sum(mol.symbols[j] == "C" for j in neighbours(mol.bonds, i)) == 3
    )
    a, b = [j for j in neighbours(mol.bonds, quaternary) if mol.symbols[j] == "C"][:2]
    h_a = [j for j in neighbours(mol.bonds, a) if mol.symbols[j] == "H"]
    h_b = [j for j in neighbours(mol.bonds, b) if mol.symbols[j] == "H"]
    ref = mol.xyz[0]
    other = ref.copy()
    other[h_a], other[h_b] = ref[h_b].copy(), ref[h_a].copy()
    graph = graph_of(mol)
    result = P.pair_rmsd(graph, ref, other)
    assert result.rmsd == pytest.approx(exact_min(mol, ref, other), abs=1e-9)
    assert result.rmsd > 0.3  # a cross-methyl assignment would give 0.0
    assert graph.is_automorphism(result.mapping)


# --- the rigid frame (OPR.0.10.4.10): the local changes in a catalyst-sized structure ----------
#
# In the 6-atom hydride model the Kabsch fit rotates the whole model to absorb the moved atom, so
# the RMSD alone splits it (0.211 A) and the displacement shows 0.321 A, not the move's own. Set
# in a rigid frame of about 100 atoms the same local change shows its real displacement. Table:
# (RMSD, largest displacement) in A, to +-0.002, from missions/release-0.10.4 slice 10.

FRAME_TABLE = {
    "hydride 15 deg": (100, 0.0404, 0.390, "same"),
    "hydride 30 deg": (100, 0.0801, 0.774, "same"),
    "hydride 45 deg": (100, 0.1184, 1.145, "different"),
    "hydride 90 deg": (100, 0.2188, 2.116, "different"),
    "agostic H opened": (99, 0.1036, 1.026, "different"),
}


def framed(case: FrameCase) -> tuple[P.PairingGraph, P.PairResult]:
    """Return the case's graph (frame atoms pinned as singleton classes) and its pairing."""
    graph = P.PairingGraph.build(case.symbols, case.bonds, singletons=case.frame)
    return graph, P.pair_rmsd(graph, case.reference, case.other)


def verdict(result: P.PairResult) -> str:
    """The verdict at RMSD < 0.125 A and D."""
    return "same" if P.same_structure(result, RMSD_MAX, D) else "different"


@pytest.mark.parametrize("case", frame_cases(), ids=lambda c: c.name)
def test_frame_cases_reproduce_the_recorded_table(case: FrameCase) -> None:
    """Each frame case: atom count, RMSD and largest displacement to 0.002 A, and its verdict."""
    atoms, rmsd, disp, expected = FRAME_TABLE[case.name]
    _, result = framed(case)
    assert len(case.symbols) == atoms
    assert result.rmsd == pytest.approx(rmsd, abs=0.002)
    assert result.max_displacement == pytest.approx(disp, abs=0.002)
    assert case.expected == expected == verdict(result)
    assert result.moved_atom == (1 if case.name.startswith("hydride") else 2)


def test_frame_atoms_are_singleton_classes_and_identical_in_both_structures() -> None:
    """Pinned frame: every frame atom its own class and fixed by the pairing, never relabelled."""
    for case in frame_cases():
        graph, result = framed(case)
        model = len(case.symbols) - len(case.frame)
        assert sorted(case.frame) == list(range(model, len(case.symbols)))  # model atoms first
        assert all(graph.class_size(a) == 1 for a in case.frame)
        bare = graph_of(Mol(case.symbols[:model], case.bonds, []))
        assert graph.class_count == bare.class_count + len(case.frame)
        assert all(result.mapping[a] == a for a in case.frame)
        assert np.array_equal(case.reference[model:], case.other[model:])  # the frame never moves
        assert set(case.symbols[model:]) == {"Ar"} and len(case.frame) == 94


def test_hydride_shifts_of_15_and_30_degrees_merge_in_a_frame() -> None:
    """TJ Q-D6 A: a 30 degree hydride shift merges (0.774 A < D); D = 0.428 would split it."""
    for degrees, disp in ((15, 0.390), (30, 0.774)):
        _, result = framed(hydride_in_frame(degrees))
        assert result.rmsd < RMSD_MAX
        assert result.max_displacement == pytest.approx(disp, abs=0.002)
        assert P.same_structure(result, RMSD_MAX, D)


def test_hydride_45_degrees_stays_separate_by_displacement_in_a_frame() -> None:
    """A 45 degree hydride shift: RMSD alone merges it (0.118 A), D keeps it apart (1.145 A)."""
    _, result = framed(hydride_in_frame(45))
    assert result.rmsd < RMSD_MAX and P.same_structure(result, RMSD_MAX, 1e9)
    assert result.max_displacement > D
    assert not P.same_structure(result, RMSD_MAX, D)


def test_hydride_90_degrees_is_split_by_rmsd_alone_whatever_d_is() -> None:
    """A 90 degree hydride in a frame has RMSD 0.219 A: no displacement limit can merge it."""
    _, result = framed(hydride_in_frame(90))
    assert result.rmsd > RMSD_MAX
    for limit in (D, 1e9, float("inf")):
        assert not P.same_structure(result, RMSD_MAX, limit)


def test_agostic_h_opened_in_a_frame_stays_separate_by_displacement() -> None:
    """The upper end: RMSD alone merges the opened agostic H (0.104 A); its 1.026 A keeps it apart.

    D = 1.1 would merge it, which is why D sits below the displacement of this case.
    """
    _, result = framed(agostic_in_frame())
    assert result.rmsd < RMSD_MAX and P.same_structure(result, RMSD_MAX, 1e9)
    assert result.max_displacement == pytest.approx(1.026, abs=0.002)
    assert result.max_displacement > D
    assert not P.same_structure(result, RMSD_MAX, D)
