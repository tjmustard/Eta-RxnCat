"""The exact RMSD lower bound in front of the pairing (OPR.0.10.6.2, ADR-0108).

TJ Q-L2 "A: replace it (Rec)" (12-13): the principal-moment filter of v0.10.5, which skipped no
pair, is replaced by ``rmsd_lower_bound``, the distance between the singular values of the two
centred coordinate matrices (Mirsky's inequality, DOI 10.1093/qmath/11.1.50). A pair whose bound
is over the site's RMSD limit by more than 1e-9 A is not the same structure and is not paired;
otherwise the pairing decides as before. The TS ensemble's seed-RMSD site is in
``tests/unit/orchestrator/test_dedup_prefilter_ts.py``. Mutations and the test that catches each:

* the filter removed -> ``test_a_distant_pair_is_skipped_without_pairing``;
* the eigenvalue form in place of the SVD -> ``test_a_nearly_flat_pair_under_the_limit_merges``;
* the division by N dropped, or the centring dropped ->
  ``test_the_bound_never_exceeds_the_pairing_rmsd``;
* all atoms used in place of the kept ones -> ``test_the_bound_leaves_out_the_free_rotor_h``;
* a skip returned as ``same=True`` -> ``test_a_distant_pair_is_skipped_without_pairing``;
* the seed RMSD routed through ``compare`` -> ``test_dedup_prefilter_ts.py``;
* the constructor's default set to filter -> ``test_the_mirror_checks_are_never_filtered``;
* a ``null`` tolerance written by the serializer -> ``test_the_three_record_shapes``.

Geometries are RDKit embeddings relaxed with MMFF94 (``test_mirror_pairing.relaxed``) or written
here; nothing is read from a third party.
"""

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from test_mirror_pairing import OPTIONS, anti, gauche, mirrored, rec

import eta_rxncat.conformers.degeneracy as degeneracy
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers._rmsd import smiles_graph
from eta_rxncat.core import MolecularState
from eta_rxncat.core.selectivity_models import DedupPairingRecord

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "v0.10.4"
RMSD_MAX = 0.125


def xyz_of(state: MolecularState) -> np.ndarray:
    """The state's coordinates as an array."""
    return np.asarray(state.coordinates, dtype=np.float64)


def butane_pairing(*states: MolecularState) -> P.EnsemblePairing:
    """The pairing of butane conformers as a merge site builds it (``build``: filter on)."""
    pairing = P.EnsemblePairing.build(
        states[0].symbols, list(smiles_graph("CCCC")[1]), [xyz_of(s) for s in states]
    )
    assert pairing is not None and pairing.prefilter
    return pairing


def carbon_chain(n: int = 12) -> tuple[list[str], list[tuple[int, int]]]:
    """The symbols and bonds of a carbon chain of ``n`` atoms (coordinates: ``chain_xyz``)."""
    return ["C"] * n, [(i, i + 1) for i in range(n - 1)]


def chain_xyz(n: int = 12, *, folded: bool = False) -> np.ndarray:
    """A planar zigzag C chain (1.54 A, 112 deg); ``folded`` turns its second half by 90 deg."""
    half = math.radians(112.0) / 2
    points = [np.zeros(3)]
    for k in range(1, n):
        side = 1.0 if k % 2 else -1.0
        points.append(points[-1] + [1.54 * math.sin(half), side * 1.54 * math.cos(half), 0.0])
    xyz = np.array(points)
    if folded:
        pivot = xyz[n // 2].copy()
        quarter = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
        xyz[n // 2 :] = (xyz[n // 2 :] - pivot) @ quarter.T + pivot
    return xyz


def chain_pairing(*structures: np.ndarray) -> P.EnsemblePairing:
    """The pairing of C chains as a merge site builds it (``build``: filter on)."""
    symbols, bonds = carbon_chain(len(structures[0]))
    pairing = P.EnsemblePairing.build(symbols, bonds, list(structures))
    assert pairing is not None and pairing.prefilter
    return pairing


@pytest.fixture
def pair_calls(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """One entry per pairing computed (``RotorFreeGraph.pair``)."""
    seen: list[int] = []
    real = P.RotorFreeGraph.pair

    def pair(self: P.RotorFreeGraph, *a: Any, **k: Any) -> P.PairResult:
        seen.append(1)
        return real(self, *a, **k)

    monkeypatch.setattr(P.RotorFreeGraph, "pair", pair)
    return seen


def kept_bound(pairing: P.EnsemblePairing, a: np.ndarray, b: np.ndarray) -> float:
    """The bound over the pairing's own atoms (the free-rotor H left out)."""
    assert pairing.graph is not None
    keep = list(pairing.graph.keep)
    return P.rmsd_lower_bound(a[keep], b[keep])


def test_a_distant_pair_is_skipped_without_pairing(pair_calls: list[int]) -> None:
    """A straight and a folded C6 chain: the bound (0.49 A) is over the limit, never paired."""
    straight, folded = chain_xyz(6), chain_xyz(6, folded=True)
    symbols, bonds = carbon_chain(6)
    assert (
        P.EnsemblePairing(symbols, bonds, [straight, folded])
        .compare(straight, folded, RMSD_MAX, "le")
        .same
        is False
    )
    pairing = chain_pairing(straight, folded)
    pair_calls.clear()
    found = pairing.compare(straight, folded, RMSD_MAX, "le")
    assert pair_calls == []
    assert found.same is False and found.prefiltered is True and found.refused is False
    assert found.pair.start == "prefiltered" and found.in_gap is False
    assert pairing.pairs_prefiltered == 1
    assert (pairing.pairs_compared, pairing.starts, pairing.iterations_total) == (0, 0, 0)
    record = pairing.record()
    assert record.pairs_prefiltered == 1 and record.prefilter_moment_tolerance_rel is None
    assert kept_bound(pairing, straight, folded) == pytest.approx(0.49, abs=0.01)


def test_a_close_pair_is_decided_by_the_pairing(pair_calls: list[int]) -> None:
    """A moved, slightly perturbed copy is paired, with the unfiltered pairing's exact result."""
    straight = chain_xyz()
    symbols, bonds = carbon_chain()
    rng = np.random.default_rng(3)
    turn = P._rotation(2, 40.0) @ P._rotation(0, 25.0)
    copy = straight @ turn.T + np.array([1.5, -2.0, 0.7]) + rng.normal(0.0, 0.01, (12, 3))
    pairing = chain_pairing(straight, straight)
    assert 0.0 < kept_bound(pairing, straight, copy) <= RMSD_MAX
    found = pairing.compare(straight, copy, RMSD_MAX, "le")
    assert len(pair_calls) == 1 and found.prefiltered is False
    assert found.same is True and pairing.pairs_compared == 1 and pairing.pairs_prefiltered == 0
    unfiltered = P.EnsemblePairing(symbols, bonds, [straight, copy])
    assert unfiltered.prefilter is False
    assert unfiltered.compare(straight, copy, RMSD_MAX, "le") == found
    assert pairing.record().model_dump_json() == unfiltered.record().model_dump_json()


def test_coordinates_that_are_not_two_finite_arrays_are_never_skipped() -> None:
    """A wrong shape or a non-finite value goes to the pairing as before, never to the bound."""
    straight = chain_xyz(6)
    broken = straight.copy()
    broken[0, 0] = np.nan
    pairing = chain_pairing(straight, straight)
    assert pairing._skips(straight, straight[:5], RMSD_MAX) is False
    assert pairing._skips(straight, broken, RMSD_MAX) is False
    found = pairing.compare(straight, straight[:5], RMSD_MAX, "le")
    assert found.refused is True and found.prefiltered is False
    assert (pairing.pairs_refused, pairing.pairs_prefiltered) == (1, 0)


def test_the_bound_ignores_rotation_translation_and_atom_order() -> None:
    """The bound needs no pairing: it does not see a rigid move or a renumbering."""
    xyz = xyz_of(anti())
    moved = xyz @ (P._rotation(1, 73.0) @ P._rotation(2, -31.0)).T + np.array([4.0, 0.5, -9.0])
    order = np.random.default_rng(11).permutation(len(xyz))
    for other in (moved, xyz[order]):
        assert P.rmsd_lower_bound(xyz, other) < 1e-12


def turned_methyl(state: MolecularState, degrees: float) -> np.ndarray:
    """``state`` with the H of its first methyl turned about the C-C bond."""
    xyz = xyz_of(state)
    _, bonds = smiles_graph("CCCC")
    carbon = next(b for b in bonds if 0 in b)
    partner = carbon[1] if carbon[0] == 0 else carbon[0]
    hydrogens = [
        j for i, j in (*bonds, *[(b, a) for a, b in bonds]) if i == 0 and state.symbols[j] == "H"
    ]
    assert len(hydrogens) == 3
    axis = xyz[0] - xyz[partner]
    axis /= np.linalg.norm(axis)
    theta = math.radians(degrees)
    out = xyz.copy()
    for h in hydrogens:
        v = xyz[h] - xyz[0]
        out[h] = xyz[0] + (
            v * math.cos(theta)
            + np.cross(axis, v) * math.sin(theta)
            + axis * np.dot(axis, v) * (1.0 - math.cos(theta))
        )
    return np.asarray(out, dtype=np.float64)


def test_the_bound_leaves_out_the_free_rotor_h() -> None:
    """Two butanes that differ by a turned methyl: the bound is 0 on the atoms the pairing keeps."""
    state = anti()
    xyz, turned = xyz_of(state), turned_methyl(state, 40.0)
    pairing = butane_pairing(state, state)
    assert kept_bound(pairing, xyz, turned) < 1e-12
    assert P.rmsd_lower_bound(xyz, turned) > 1e-6
    assert pairing._skips(xyz, turned, 1e-6) is False


def nearly_flat_pair(seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Two C24 "chains", both flat but for tiny heights, whose RMSD is 3e-9 A under the limit."""
    rng = np.random.default_rng(seed)
    flat = np.zeros((24, 3))
    flat[:, :2] = rng.normal(0.0, 6.0, (24, 2))
    flat -= flat.mean(axis=0)
    z = rng.normal(0.0, 1.0, 24)
    basis = np.linalg.qr(np.column_stack([np.ones(24), flat[:, 0], flat[:, 1]]))[0]
    z -= basis @ (basis.T @ z)
    z /= np.sqrt((z**2).mean())
    turn, _ = np.linalg.qr(rng.normal(0.0, 1.0, (3, 3)))
    turn[:, 0] *= np.sign(np.linalg.det(turn))
    low, high = flat.copy(), flat.copy()
    low[:, 2] = 1e-7 * z
    high[:, 2] = (1e-7 + RMSD_MAX - 3e-9) * z
    return low @ turn.T, high


def test_a_nearly_flat_pair_under_the_limit_merges() -> None:
    """Red team M-1: eigenvalues of XtX lose half the digits on a flat structure.

    The pairs' RMSD is 3e-9 A under the 0.125 A limit (operator ``lt``), so all merge and the
    bound, from a direct SVD, is under it too. The eigenvalue form skips about half of them.
    """
    symbols, bonds = carbon_chain(24)
    for seed in range(60):
        low, high = nearly_flat_pair(seed)
        unfiltered = P.EnsemblePairing(symbols, bonds, [low, high], guard=False)
        assert unfiltered.compare(low, high, RMSD_MAX, "lt").same is True, seed
        pairing = P.EnsemblePairing(symbols, bonds, [low, high], guard=False, prefilter=True)
        found = pairing.compare(low, high, RMSD_MAX, "lt")
        assert found.same is True and found.prefiltered is False, seed


def property_structures() -> list[tuple[str, list[str], list[tuple[int, int]], np.ndarray, list]]:
    """Name, symbols, bonds, coordinates and graph automorphisms of six shapes.

    Linear (C6), planar (benzene), spherical (SF6), generic (a branched 10-atom tree), four atoms
    (C4) and two atoms (CO).
    """
    identity = lambda n: list(range(n))  # noqa: E731
    linear_symbols, linear_bonds = carbon_chain(6)
    linear = np.array([[1.3 * k, 0.0, 0.0] for k in range(6)])
    angles = np.deg2rad(np.arange(6) * 60.0)
    ring = np.column_stack([1.39 * np.cos(angles), 1.39 * np.sin(angles), np.zeros(6)])
    benzene = np.vstack([ring, ring * (2.47 / 1.39)])
    benzene_bonds = [(i, (i + 1) % 6) for i in range(6)] + [(i, i + 6) for i in range(6)]
    dihedral = [
        [(sign * i + shift) % 6 for i in range(6)] for sign in (1, -1) for shift in range(6)
    ]
    benzene_perms = [p + [j + 6 for j in p] for p in dihedral]
    octahedron = np.array(
        [
            [0, 0, 0],
            [1.56, 0, 0],
            [-1.56, 0, 0],
            [0, 1.56, 0],
            [0, -1.56, 0],
            [0, 0, 1.56],
            [0, 0, -1.56],
        ],
        dtype=np.float64,
    )
    sf6_perms = [
        [0, *p] for p in (np.random.default_rng(seed).permutation(6) + 1 for seed in range(40))
    ]
    rng = np.random.default_rng(101)
    tree = [np.zeros(3)]
    tree_bonds = []
    for child, parent in enumerate((0, 1, 1, 2, 4, 4, 5, 5, 7), start=1):
        step = rng.normal(0.0, 1.0, 3)
        tree.append(tree[parent] + 1.5 * step / np.linalg.norm(step))
        tree_bonds.append((parent, child))
    butane = np.array([[0.0, 0.0, 0.0], [1.54, 0.0, 0.0], [2.06, 1.45, 0.0], [3.55, 1.6, 0.6]])
    return [
        ("linear", linear_symbols, linear_bonds, linear, [identity(6), identity(6)[::-1]]),
        ("planar", ["C"] * 6 + ["H"] * 6, benzene_bonds, benzene, benzene_perms),
        ("spherical", ["S"] + ["F"] * 6, [(0, i) for i in range(1, 7)], octahedron, sf6_perms),
        ("generic", ["C"] * 10, tree_bonds, np.array(tree), [identity(10)]),
        ("four", ["C"] * 4, [(0, 1), (1, 2), (2, 3)], butane, [identity(4), identity(4)[::-1]]),
        ("two", ["C", "O"], [(0, 1)], np.array([[0.0, 0.0, 0.0], [1.13, 0.0, 0.0]]),
         [identity(2)]),
    ]  # fmt: skip


def noisy_copy(rng: np.random.Generator, xyz: np.ndarray, perms: list, aimed: bool) -> np.ndarray:
    """``xyz`` with noise, a graph automorphism of its atoms, then a random rotation and shift.

    ``aimed`` noise stretches the structure along its principal axes, where the bound is tight.
    """
    size = rng.uniform(0.05, 0.2)
    centred = xyz - xyz.mean(axis=0)
    if aimed:
        axes = np.linalg.svd(centred, full_matrices=False)[2]
        along = centred @ axes.T
        rmsd_of = np.sqrt((along**2).sum(axis=0) / len(xyz))
        stretch = rng.normal(0.0, 1.0, len(rmsd_of)) / np.maximum(rmsd_of, 1.0)
        noisy = xyz + (along * stretch * size) @ axes
    else:
        noisy = xyz + rng.normal(0.0, size, xyz.shape)
    turn, _ = np.linalg.qr(rng.normal(0.0, 1.0, (3, 3)))
    turn[:, 0] *= np.sign(np.linalg.det(turn))
    order = perms[rng.integers(len(perms))]
    return np.asarray(noisy[order] @ turn.T + rng.normal(0.0, 3.0, 3), dtype=np.float64)


def test_the_bound_never_exceeds_the_pairing_rmsd() -> None:
    """1,024 seeded pairs: bound <= the pairing's RMSD + 1e-9 A, and no merged pair is skipped.

    The spherical structure gets 24 pairs, not 200: its equal moments add the grid of turns, so one
    pairing takes over a second.
    """
    rng = np.random.default_rng(20261213)
    pairs = merged = 0
    worst_ratio = 0.0
    for name, symbols, bonds, xyz, perms in property_structures():
        for k in range(24 if name == "spherical" else 200):
            copy = noisy_copy(rng, xyz, perms, aimed=k % 2 == 0)
            pairing = P.EnsemblePairing(symbols, bonds, [xyz, copy], guard=False, prefilter=True)
            fit = pairing.measure(xyz, copy, RMSD_MAX, "le")
            bound = kept_bound(pairing, xyz, copy)
            assert fit.refused is False
            assert bound <= fit.pair.rmsd + 1e-9, (name, k, bound, fit.pair.rmsd)
            pairs += 1
            if fit.same:
                merged += 1
                worst_ratio = max(worst_ratio, bound / RMSD_MAX)
                assert pairing.compare(xyz, copy, RMSD_MAX, "le").prefiltered is False
    print(f"property: pairs {pairs}, merged {merged}, max merged bound/limit {worst_ratio:.4f}")
    assert pairs == 1024 and merged > 200


def diacetylene() -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    """H-C#C-C#C-H on the x axis (linear: its smallest moment is zero)."""
    symbols = ["C", "C", "C", "C", "H", "H"]
    bonds = [(0, 1), (1, 2), (2, 3), (0, 4), (3, 5)]
    x = [0.0, 1.20, 2.58, 3.78, -1.06, 4.84]
    return symbols, bonds, np.array([[v, 0.0, 0.0] for v in x])


def test_the_bound_keeps_a_near_linear_copy_for_the_pairing(pair_calls: list[int]) -> None:
    """A near-linear copy is not skipped, and the pairing merges it (v0.10.5 audit)."""
    symbols, bonds, line = diacetylene()
    bent = line.copy()
    bent[:, 1] = [0.03, -0.02, 0.03, -0.02, 0.0, 0.03]
    bent[:, 2] = [0.0, 0.02, -0.03, 0.01, 0.03, -0.01]
    pairing = P.EnsemblePairing.build(symbols, bonds, [line, bent])
    assert pairing is not None
    found = pairing.compare(line, bent, RMSD_MAX, "le")
    assert len(pair_calls) == 1 and found.prefiltered is False and found.same is True
    assert pairing.pairs_prefiltered == 0


def diiododiacetylene(amplitude: float) -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    """I-C#C-C#C-I bent into a bow (ends up, middle down) by ``amplitude`` A at the iodines."""
    symbols = ["I", "C", "C", "C", "C", "I"]
    bonds = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    x = np.array([0.0, 2.00, 3.20, 4.58, 5.78, 7.78])
    bow = np.array([1.0, -0.2, -0.6, -0.6, -0.2, 1.0])
    return symbols, bonds, np.column_stack([x, amplitude * bow, np.zeros_like(x)])


def test_the_bound_keeps_the_band_pairs_the_pairing_merges(pair_calls: list[int]) -> None:
    """Two bowed copies the pairing merges are not skipped (slice 06 audit, probe 1, v0.10.5)."""
    symbols, bonds, low = diiododiacetylene(0.30)
    high = diiododiacetylene(0.40)[2]
    unfiltered = P.EnsemblePairing(symbols, bonds, [low, high])
    assert unfiltered.compare(low, high, RMSD_MAX, "le").same is True
    pairing = P.EnsemblePairing.build(symbols, bonds, [low, high])
    assert pairing is not None
    pair_calls.clear()
    found = pairing.compare(low, high, RMSD_MAX, "le")
    assert len(pair_calls) == 1 and found.prefiltered is False and found.same is True
    assert pairing.pairs_prefiltered == 0


def test_the_bound_keeps_every_bowed_copy_the_pairing_merges() -> None:
    """The slice 06 audit's probe 2 (v0.10.5): no I-C#C-C#C-I pair the pairing merges is skipped.

    Three families at r = 0.125 A, operator ``le``: the chain bowed (ends up, middle down), only
    the two iodines moved, and the bow at a larger sag ("bigbow").
    """
    symbols, bonds, _ = diiododiacetylene(0.0)
    ends = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 1.0])
    families = [
        ("bow", None, ((0.0, 0.10), (0.10, 0.20), (0.15, 0.25), (0.20, 0.30), (0.30, 0.40))),
        ("ends", ends, ((0.0, 0.15), (0.15, 0.30), (0.30, 0.45), (0.45, 0.60), (0.60, 0.75))),
        ("bigbow", None, ((0.80, 0.90), (1.00, 1.10), (1.20, 1.30), (1.50, 1.62), (2.00, 2.15))),
    ]
    merged = 0
    for name, vector, amplitudes in families:
        for a, b in amplitudes:
            low, high = diiododiacetylene(a)[2], diiododiacetylene(b)[2]
            if vector is not None:
                low[:, 1], high[:, 1] = a * vector, b * vector
            unfiltered = P.EnsemblePairing(symbols, bonds, [low, high])
            if not unfiltered.compare(low, high, RMSD_MAX, "le").same:
                continue
            merged += 1
            pairing = P.EnsemblePairing.build(symbols, bonds, [low, high])
            assert pairing is not None
            found = pairing.compare(low, high, RMSD_MAX, "le")
            assert found.prefiltered is False and found.same is True, (name, a, b)
    assert merged == 15


def p_diiodobenzene() -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    """p-C6H4I2, planar: ring C-C 1.39 A, C-H 1.08 A, C-I 2.10 A (I1 = 88.0 amu A^2)."""
    symbols = ["C"] * 6 + ["H"] * 4 + ["I", "I"]
    angles = np.deg2rad(np.arange(6) * 60.0)
    ring = np.column_stack([1.39 * np.cos(angles), 1.39 * np.sin(angles), np.zeros(6)])
    hydrogens = [ring[i] * (1 + 1.08 / 1.39) for i in (1, 2, 4, 5)]
    iodines = [ring[0] * (1 + 2.10 / 1.39), ring[3] * (1 + 2.10 / 1.39)]
    bonds = [(i, (i + 1) % 6) for i in range(6)]
    bonds += [(1, 6), (2, 7), (4, 8), (5, 9), (0, 10), (3, 11)]
    return symbols, bonds, np.vstack([ring, hydrogens, iodines])


def test_the_bound_keeps_every_noisy_diiodobenzene_copy_the_pairing_merges() -> None:
    """The slice 06 audit's probe 3 (v0.10.5): seeded noisy copies of p-C6H4I2, none skipped.

    100 copies at each of sigma 0.05 and 0.07 A per Cartesian component; every copy the pairing
    merges is kept for it.
    """
    symbols, bonds, base = p_diiodobenzene()
    rng = np.random.default_rng(20261211)
    merged = 0
    for sigma in (0.05, 0.07):
        for _ in range(100):
            copy = base + rng.normal(0.0, sigma, base.shape)
            found = P.EnsemblePairing(symbols, bonds, [base, copy]).compare(
                base, copy, RMSD_MAX, "le"
            )
            if not found.same:
                continue
            merged += 1
            pairing = P.EnsemblePairing.build(symbols, bonds, [base, copy])
            assert pairing is not None
            kept = pairing.compare(base, copy, RMSD_MAX, "le")
            assert kept.prefiltered is False and kept.same is True
    assert merged > 150


def test_the_mirror_checks_are_never_filtered(monkeypatch: pytest.MonkeyPatch) -> None:
    """The g check and the partner check pair every pair (they construct, never ``build``)."""
    asked: list[int] = []
    real = P.EnsemblePairing._skips

    def skips(self: P.EnsemblePairing, *a: Any) -> bool:
        asked.append(1)
        return real(self, *a)

    monkeypatch.setattr(P.EnsemblePairing, "_skips", skips)
    g_plus = gauche()
    assert degeneracy.mirror_check(g_plus, "CCCC", OPTIONS).chiral
    records = [rec(anti(), -1.0), rec(mirrored(g_plus), -0.999), rec(g_plus, -0.9995)]
    found = degeneracy.mirror_partners(records, "CCCC", OPTIONS)
    assert found.dropped == [(1, "mirror_partner")]
    assert asked == []


def test_the_three_record_shapes() -> None:
    """No skip: neither key. Skips: the count only. A v0.10.5 record: both, byte for byte."""
    base: dict[str, Any] = {
        "displacement_max_angstrom": 0.781,
        "guard_B_angstrom": 0.3063,
        "guard_B_H_angstrom": 0.2487,
        "n_classes": 3,
        "largest_class": 2,
    }
    plain = json.loads(DedupPairingRecord(**base).model_dump_json())
    assert "pairs_prefiltered" not in plain and "prefilter_moment_tolerance_rel" not in plain
    skipped = json.loads(DedupPairingRecord(**base, pairs_prefiltered=2).model_dump_json())
    assert skipped == {**plain, "pairs_prefiltered": 2}
    values = {**skipped, "prefilter_moment_tolerance_rel": 0.061}
    stored = {k: values[k] for k in DedupPairingRecord.model_fields if k in values}
    back = DedupPairingRecord.model_validate(stored)
    assert back.prefilter_moment_tolerance_rel == 0.061
    assert json.loads(back.model_dump_json()) == stored
    assert back.model_dump_json() == json.dumps(stored, separators=(",", ":"))


# --- C: the profiled speedup is bit-identical ----------------------------------------------------


def old_squared_distances(ref: np.ndarray, moved: np.ndarray) -> np.ndarray:
    """``_squared_distances`` as it was at the slice's Start (7d8d02f)."""
    return np.asarray(((ref[:, None, :] - moved[None, :, :]) ** 2).sum(axis=2), dtype=np.float64)


def old_best_for_start(
    graph: P.PairingGraph, ref: np.ndarray, other: np.ndarray, rotation: np.ndarray
) -> tuple[np.ndarray, float, int, bool]:
    """``_best_for_start`` as it was at the slice's Start (7d8d02f), distances inline."""
    rot = rotation
    last = None
    best_perm = None
    best_rmsd = np.inf
    for step in range(1, P.MAX_ITERATIONS + 1):
        moved = other @ rot.T
        dist = ((ref[:, None, :] - moved[None, :, :]) ** 2).sum(axis=2)
        perm, _ = graph.assign(dist)
        rmsd, _ = P._fit(ref, other, perm)
        if rmsd < best_rmsd:
            best_perm, best_rmsd = perm, rmsd
        if last is not None and np.array_equal(perm, last):
            assert best_perm is not None
            return best_perm, best_rmsd, step, False
        last = perm
        rot = P._kabsch(ref, other[perm])
    assert best_perm is not None
    return best_perm, best_rmsd, P.MAX_ITERATIONS, True


def test_squared_distances_are_bit_identical_to_the_start() -> None:
    """The per-axis sum equals the summed squared difference bit for bit."""
    rng = np.random.default_rng(5)
    for n in (1, 2, 7, 33, 120):
        ref = rng.normal(0.0, 4.0, (n, 3))
        moved = rng.normal(0.0, 4.0, (n, 3)) @ P._rotation(1, 37.0).T
        new, old = P._squared_distances(ref, moved), old_squared_distances(ref, moved)
        assert new.shape == old.shape and new.dtype == old.dtype
        assert new.tobytes() == old.tobytes()


def test_the_pairing_is_bit_identical_to_the_start(monkeypatch: pytest.MonkeyPatch) -> None:
    """Mapping, RMSD, displacement, start, starts and iterations equal the Start functions'."""
    from pairing_cases import embedded, random_rigid

    rng = np.random.default_rng(17)
    cases = []
    for smiles in ("CCCC", "OCC(C)CN", "c1ccccc1CC(=O)O", "CC(C)(C)c1ccc(O)cc1"):
        mol = embedded(smiles, n=4, seed=7)
        graph = P.RotorFreeGraph(mol.symbols, mol.bonds)
        for a in range(len(mol.xyz)):
            for b in range(len(mol.xyz)):
                cases.append((graph, mol.xyz[a], random_rigid(mol.xyz[b], rng)))
    new = [graph.pair(a, b) for graph, a, b in cases]
    monkeypatch.setattr(P, "_squared_distances", old_squared_distances)
    monkeypatch.setattr(P, "_best_for_start", old_best_for_start)
    old = [graph.pair(a, b) for graph, a, b in cases]
    assert new == old
    assert any(r.rmsd < RMSD_MAX for r in new) and any(r.rmsd > RMSD_MAX for r in new)


def pairing_records(node: Any) -> list[dict[str, Any]]:
    """Every stored pairing record in a run record (a dict holding ``n_classes``)."""
    if isinstance(node, dict):
        found = [node] if "n_classes" in node and "guard_B_angstrom" in node else []
        return found + [r for v in node.values() for r in pairing_records(v)]
    if isinstance(node, list):
        return [r for v in node for r in pairing_records(v)]
    return []


def test_a_v0104_record_round_trips_to_its_bytes() -> None:
    """Every pairing record of the v0.10.4 CPA fixture reads and writes back unchanged."""
    path = FIXTURES / "cpa-aza-cope-falcone2021.uma-ens" / "scheduler_run.json"
    records = pairing_records(json.loads(path.read_bytes()))
    assert records
    for stored in records:
        back = DedupPairingRecord.model_validate(stored).model_dump(mode="json")
        assert json.dumps(back, sort_keys=True) == json.dumps(stored, sort_keys=True)
