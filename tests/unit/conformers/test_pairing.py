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
    methyl_turned_in_frame,
    neighbours,
    oh_rotamer_pair,
    random_rigid,
    read_xyz,
    rotor_model,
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


# --- moved_atom of a round-off pair (OPR.0.10.7.7, T-21) ----------------------------------------


def _noise_residuals(n: int, atom: int) -> np.ndarray:
    """Residuals that are all round-off, with the largest on ``atom`` (a numpy-build accident)."""
    resid = np.full((n, 3), 1e-16)
    resid[atom] = 1.3e-15
    return resid


@pytest.mark.parametrize("atom", [0, 5, 11, 17])
def test_moved_atom_of_a_round_off_pair_is_atom_zero_whatever_the_noise(atom: int) -> None:
    """An exact duplicate pair reports atom 0, wherever the round-off peak falls (both sites)."""
    moves = np.linalg.norm(_noise_residuals(18, atom), axis=1)
    assert P._moved_atom(moves) == 0


def test_moved_atom_keeps_a_clear_leader_and_the_floor_decides_close_ones() -> None:
    """A leader clear of the floor keeps its atom; displacements inside it take the lowest."""
    floor = P.MOVED_ATOM_FLOOR_ANGSTROM
    assert floor == 1e-9
    assert P._moved_atom(np.array([0.1, 0.1, 0.5, 0.2])) == 2
    assert P._moved_atom(np.array([0.1, 1.0, 1.0 - 0.5 * floor, 0.2])) == 1
    assert P._moved_atom(np.array([0.1, 1.0, 1.0 + 2.0 * floor, 0.2])) == 2
    assert P._moved_atom(np.array([0.1, 1.0 - 2.0 * floor, 1.0, 0.2])) == 2


@pytest.mark.parametrize("atom", [5, 11])
def test_pair_rmsd_of_a_duplicate_reports_atom_zero_at_the_main_site(
    atom: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``pair_rmsd`` on an exact duplicate: ``moved_atom`` 0, ``max_displacement`` the largest."""
    mol = embedded("CC(C)(C)O")
    n = len(mol.symbols)
    monkeypatch.setattr(P, "_fit", lambda ref, other, perm: (0.0, _noise_residuals(n, atom)))
    result = P.pair_rmsd(graph_of(mol), mol.xyz[0], mol.xyz[0])
    assert result.moved_atom == 0
    assert result.max_displacement == pytest.approx(1.3e-15 * np.sqrt(3.0), rel=1e-9)


@pytest.mark.parametrize("atom", [2, 3])
def test_refused_pair_of_a_duplicate_reports_atom_zero_at_the_second_site(
    atom: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The refused-pair fit takes the same rule."""
    ref = np.arange(12.0).reshape(4, 3) + np.eye(4, 3)
    monkeypatch.setattr(P, "_fit", lambda ref, other, perm: (0.0, _noise_residuals(4, atom)))
    result = P._refused_pair(ref, ref.copy())
    assert result.moved_atom == 0
    assert result.max_displacement > 0.0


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


# --- the free-rotor rule (OPR.0.10.4.11, ADR-0098 decision 8, TJ b': contact test, D 0.781) ------
#
# The H of a contact-free CH3, NH3 or SiH3 leave the comparison; every other H stays in. Table
# values are (RMSD, largest displacement) in A, to +-0.002, from resolve's 12-08 measurement.


def rotor_pair(case: FrameCase) -> tuple[P.FreeRotors, P.PairResult, P.PairResult]:
    """Return a case's rotors, its pairing without the rule, and its pairing with the rule."""
    rotors = P.free_rotor_hydrogens(case.symbols, case.bonds, [case.reference, case.other])
    plain = P.pair_rmsd(
        P.PairingGraph.build(case.symbols, case.bonds, singletons=case.frame),
        case.reference,
        case.other,
    )
    ruled = P.RotorFreeGraph(case.symbols, case.bonds, rotors, singletons=case.frame).pair(
        case.reference, case.other
    )
    return rotors, plain, ruled


def test_methyl_turned_60_degrees_in_the_frame_flips_from_different_to_same_with_the_rule() -> None:
    """Ir-CH3 turned 60 deg in 100 atoms: RMSD 0.176 A and 1.020 A without; identical with."""
    case = methyl_turned_in_frame(60.0)
    rotors, plain, ruled = rotor_pair(case)
    assert len(case.symbols) == 100
    assert plain.rmsd == pytest.approx(0.1762, abs=0.002)
    assert plain.max_displacement == pytest.approx(1.020, abs=0.002)
    assert not P.same_structure(plain, RMSD_MAX, D)  # without the rule: different
    assert rotors.centres == (2,) and rotors.hydrogens == {3, 4, 5} and rotors.refused == ()
    assert ruled.rmsd == pytest.approx(0.0, abs=0.002)
    assert ruled.max_displacement == pytest.approx(0.0, abs=0.002)
    assert P.same_structure(ruled, RMSD_MAX, D)  # with the rule: same


@pytest.mark.parametrize(
    ("degrees", "rmsd", "disp", "expected"),
    [(30, 0.0809, 0.766, "same"), (45, 0.1196, 1.132, "different")],
)
def test_the_hydride_verdicts_are_unchanged_by_the_rule(
    degrees: int, rmsd: float, disp: float, expected: str
) -> None:
    """The hydride is not a rotor H, so 30 deg still merges and 45 deg still splits (D = 0.781)."""
    _, _, ruled = rotor_pair(hydride_in_frame(degrees))
    assert ruled.rmsd == pytest.approx(rmsd, abs=0.002)
    assert ruled.max_displacement == pytest.approx(disp, abs=0.002)
    assert ruled.moved_atom == 1
    assert verdict(ruled) == expected


def test_agostic_methyl_is_refused_by_the_contact_test_and_stays_different() -> None:
    """The agostic H has one bond (to C), so the CH3 is a candidate; its Ti-H 1.85 A refuses it."""
    mol = agostic_methyl()
    opened = mol.xyz[0].copy()
    opened[2] = [2.55, 0.85, 0.0]
    rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [mol.xyz[0], opened])
    assert rotors.hydrogens == frozenset() and rotors.centres == ()
    (refusal,) = rotors.refused
    assert (refusal.centre, refusal.reason, refusal.atoms) == (1, "contact", (2, 0))
    assert refusal.value == pytest.approx(1.85, abs=0.005)
    assert refusal.cutoff == pytest.approx(2.36, abs=0.01) and refusal.value < refusal.cutoff
    # the same, in the frame: the opened agostic H is 1.026 A away, so it stays different at D
    case = agostic_in_frame()
    rotors, plain, ruled = rotor_pair(case)
    assert rotors.hydrogens == frozenset() and [r.reason for r in rotors.refused] == ["contact"]
    assert ruled == plain  # nothing left out: the result is the plain pairing, field for field
    assert ruled.max_displacement == pytest.approx(1.026, abs=0.002) and ruled.moved_atom == 2
    assert verdict(ruled) == "different"
    # a contact in the reference alone refuses it; the opened member alone has no contact
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, [mol.xyz[0], opened]).refused
    far = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [opened, opened.copy()])
    assert far.centres == (1,) and far.refused == ()
    # an H bonded to the metal as well is no longer one of three H bonded only to the carbon
    with_bond = P.free_rotor_hydrogens(mol.symbols, [*mol.bonds, (0, 2)], [mol.xyz[0], opened])
    assert with_bond == P.FreeRotors()


def test_oh_rotamer_stays_different_with_the_rule() -> None:
    """O-H (two neighbours) is never a rotor; only the far CH3 is, and it does not move."""
    mol, xyz, rotamer, h = oh_rotamer_pair()
    rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [xyz, rotamer])
    o = mol.symbols.index("O")
    assert rotors.centres == (70,) and o not in rotors.centres and h not in rotors.hydrogens
    ruled = P.RotorFreeGraph(mol.symbols, mol.bonds, rotors).pair(xyz, rotamer)
    assert ruled.rmsd == pytest.approx(0.1127, abs=0.002)
    assert ruled.max_displacement == pytest.approx(1.625, abs=0.002)
    assert ruled.moved_atom == h
    assert verdict(ruled) == "different"


def test_each_methyl_of_a_tbutyl_is_a_rotor_and_one_turned_60_degrees_merges() -> None:
    """t-BuOH: three methyl rotors (the OH is not); one turned 60 deg merges only with the rule."""
    mol = embedded("CC(C)(C)O", n=3)
    quaternary = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C" and sum(mol.symbols[j] == "C" for j in neighbours(mol.bonds, i)) == 3
    )
    methyls = [j for j in neighbours(mol.bonds, quaternary) if mol.symbols[j] == "C"]
    ref = mol.xyz[0]
    turned = turn_group(
        ref,
        [j for j in neighbours(mol.bonds, methyls[0]) if mol.symbols[j] == "H"],
        quaternary,
        methyls[0],
        60.0,
    )
    rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [ref, turned])
    assert rotors.centres == tuple(sorted(methyls)) and len(rotors.hydrogens) == 9
    assert rotors.refused == ()
    plain = P.pair_rmsd(graph_of(mol), ref, turned)
    assert plain.rmsd > 0.1 and plain.max_displacement > 0.9  # without the rule it is a new one
    ruled = P.RotorFreeGraph(mol.symbols, mol.bonds, rotors).pair(ref, turned)
    assert ruled.rmsd == pytest.approx(0.0, abs=1e-6)
    assert ruled.max_displacement == pytest.approx(0.0, abs=1e-6)
    assert P.same_structure(ruled, RMSD_MAX, D)


def with_third_atom(mol: Mol, near_h: int, distance: float) -> tuple[Mol, np.ndarray]:
    """Return ``mol`` plus one bondless O atom ``distance`` A from ``near_h``, and the xyz."""
    xyz = mol.xyz[0]
    direction = xyz[near_h] - xyz[neighbours(mol.bonds, near_h)[0]]
    position = xyz[near_h] + distance * direction / np.linalg.norm(direction)
    return Mol([*mol.symbols, "O"], list(mol.bonds), []), np.vstack([xyz, position])


def test_contact_test_refuses_only_the_rotor_whose_h_has_a_contact_in_one_member() -> None:
    """A third atom 1.2 A from one methyl H (cutoff 1.42 A) in one member refuses that methyl."""
    mol = embedded("CC(C)(C)O", n=2)
    quaternary = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C" and sum(mol.symbols[j] == "C" for j in neighbours(mol.bonds, i)) == 3
    )
    methyls = sorted(j for j in neighbours(mol.bonds, quaternary) if mol.symbols[j] == "C")
    target = next(j for j in neighbours(mol.bonds, methyls[1]) if mol.symbols[j] == "H")
    # the third atom: far in the reference, 1.2 A from the H in the member
    ref_mol, ref_xyz = with_third_atom(mol, target, 6.0)
    _, member_xyz = with_third_atom(Mol(mol.symbols, mol.bonds, [mol.xyz[0]]), target, 1.2)
    assert float(np.linalg.norm(member_xyz[-1] - member_xyz[target])) == pytest.approx(1.2)
    both = P.free_rotor_hydrogens(ref_mol.symbols, ref_mol.bonds, [ref_xyz, member_xyz])
    assert both.centres == (methyls[0], methyls[2])
    (refusal,) = both.refused
    assert (refusal.centre, refusal.reason) == (methyls[1], "contact")
    assert refusal.atoms == (target, len(mol.symbols)) and refusal.value == pytest.approx(1.2)
    assert (
        refusal.cutoff == pytest.approx(0.31 + 0.66 + 0.45, abs=0.05)
        and refusal.value < refusal.cutoff
    )
    far_only = P.free_rotor_hydrogens(ref_mol.symbols, ref_mol.bonds, [ref_xyz, ref_xyz.copy()])
    assert (
        len(far_only.centres) == 3 and far_only.refused == ()
    )  # no member, no contact, no refusal


def test_a_rotor_whose_centre_or_h_is_uncertain_is_refused_whatever_the_geometry() -> None:
    """The fail-safe (decision 5): an uncertain centre or H keeps the whole rotor in."""
    mol = rotor_model("C", "C", "H")
    pair = [mol.xyz[0], mol.xyz[0].copy()]
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, pair).centres == (1,)
    for atom in (1, 3):  # the centre, then one H
        rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, pair, uncertain={atom})
        assert rotors.hydrogens == frozenset() and rotors.centres == ()
        (refusal,) = rotors.refused
        assert (refusal.centre, refusal.reason, refusal.atoms) == (1, "uncertain", (atom,))
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, pair, uncertain={0}).centres == (1,)


@pytest.mark.parametrize(
    ("centre", "anchor", "terminal", "is_rotor"),
    [
        ("C", "C", "H", True),  # CH3
        ("N", "Ti", "H", True),  # NH3 on a metal
        ("Si", "C", "H", True),  # SiH3
        ("C", "C", "F", True),  # CF3: a CX3 rotor since v0.10.5 (ADR-0105, TJ Q-K5 B)
    ],
)
def test_rotor_candidates(centre: str, anchor: str, terminal: str, is_rotor: bool) -> None:
    """CH3, NH3 and SiH3 are rotors; so is a contact-free CF3 (ADR-0105)."""
    mol = rotor_model(centre, anchor, terminal)
    rotors = P.free_rotor_hydrogens(mol.symbols, mol.bonds, [mol.xyz[0], mol.xyz[0].copy()])
    assert rotors.refused == ()
    assert rotors.centres == ((1,) if is_rotor else ())
    assert rotors.hydrogens == (frozenset({2, 3, 4}) if is_rotor else frozenset())


def test_methane_methylene_and_hydroxyl_are_not_rotor_candidates() -> None:
    """CH4 (four H, no heavy neighbour), CH2 (two H) and OH (two neighbours) are no candidates."""
    methane = rotor_model("C", "H", "H")  # the "anchor" is a fourth H: C(H)4
    assert (
        P.free_rotor_hydrogens(
            methane.symbols, methane.bonds, [methane.xyz[0], methane.xyz[0].copy()]
        )
        == P.FreeRotors()
    )
    propane = embedded("CCC", n=1)
    rotors = P.free_rotor_hydrogens(
        propane.symbols, propane.bonds, [propane.xyz[0], propane.xyz[0].copy()]
    )
    middle = next(
        i
        for i, s in enumerate(propane.symbols)
        if s == "C" and sum(propane.symbols[j] == "C" for j in neighbours(propane.bonds, i)) == 2
    )
    assert middle not in rotors.centres and len(rotors.centres) == 2  # only the two CH3
    water_like = embedded("CO", n=1)  # CH3-OH: the methyl is a rotor, the O-H is not
    found = P.free_rotor_hydrogens(
        water_like.symbols, water_like.bonds, [water_like.xyz[0], water_like.xyz[0].copy()]
    )
    assert [water_like.symbols[c] for c in found.centres] == ["C"]
    assert water_like.symbols.index("O") not in found.centres


def test_the_rotor_set_is_empty_below_two_structures_and_nothing_is_evaluated() -> None:
    """Count first: with one structure (or none) the result is empty and no coordinate is read."""
    mol = rotor_model("C", "C", "H")
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, []) == P.FreeRotors()
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, [object()]) == P.FreeRotors()  # type: ignore[list-item]
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, mol.xyz).centres == ()
    assert P.free_rotor_hydrogens(mol.symbols, mol.bonds, mol.xyz * 2).centres == (1,)


def test_with_the_rule_equals_the_explicitly_reduced_structure_and_maps_back() -> None:
    """On a 100-atom case: RMSD, displacement and moved atom equal pairing the reduced structure.

    The methyl is turned and a frame atom (index 50, past the removed H 3-5) is displaced, so the
    moved atom is only right when it is mapped back to the original numbering.
    """
    case = methyl_turned_in_frame(60.0)
    other = case.other.copy()
    other[50] += [0.9, 0.0, 0.0]
    rotors = P.free_rotor_hydrogens(case.symbols, case.bonds, [case.reference, other])
    assert rotors.hydrogens == {3, 4, 5}
    ruled = P.RotorFreeGraph(case.symbols, case.bonds, rotors, singletons=case.frame).pair(
        case.reference, other
    )
    keep = [i for i in range(len(case.symbols)) if i not in rotors.hydrogens]
    new = {old: k for k, old in enumerate(keep)}
    reduced = P.pair_rmsd(
        P.PairingGraph.build(
            [case.symbols[i] for i in keep],
            [(new[i], new[j]) for i, j in case.bonds if i in new and j in new],
            singletons=[new[i] for i in case.frame],
        ),
        case.reference[keep],
        other[keep],
    )
    assert ruled.rmsd == pytest.approx(reduced.rmsd, abs=1e-12)
    assert ruled.max_displacement == pytest.approx(reduced.max_displacement, abs=1e-12)
    assert reduced.moved_atom == new[50] and new[50] != 50  # the reduced index is not the original
    assert ruled.moved_atom == 50  # mapped back
    assert ruled.max_displacement > 0.8
    expected = list(range(len(case.symbols)))
    for k, image in enumerate(reduced.mapping):
        expected[keep[k]] = keep[image]
    assert list(ruled.mapping) == expected
    assert all(ruled.mapping[i] == i for i in rotors.hydrogens)  # removed H map to themselves
    assert P.PairingGraph.build(case.symbols, case.bonds).is_automorphism(ruled.mapping)


def test_no_rotor_set_leaves_the_pairing_byte_identical() -> None:
    """With nothing removed, the rule's graph gives the plain pairing, field for field."""
    mol = embedded("CC(C)(C)O", n=3)
    plain = P.pair_rmsd(graph_of(mol), mol.xyz[0], mol.xyz[2])
    assert P.RotorFreeGraph(mol.symbols, mol.bonds).pair(mol.xyz[0], mol.xyz[2]) == plain
    assert (
        P.RotorFreeGraph(mol.symbols, mol.bonds, P.FreeRotors()).pair(mol.xyz[0], mol.xyz[2])
        == plain
    )
    with pytest.raises(P.PairingError):
        P.RotorFreeGraph(mol.symbols, mol.bonds).pair(mol.xyz[0][:-1], mol.xyz[2][:-1])
