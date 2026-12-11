"""The principal-moment pre-filter in front of the pairing (OPR.0.10.5.6, ADR-0106).

TJ Q-K2 "A + C (Rec)" (12-10): a pair whose relative principal-moment difference exceeds
``PREFILTER_MOMENT_TOLERANCE_REL`` (0.061) is not the same structure and is not paired; otherwise
the pairing decides as before. The TS ensemble's seed-RMSD site is in
``tests/unit/orchestrator/test_dedup_prefilter_ts.py``. Mutations and the test that catches each:

* the filter removed -> ``test_a_pair_over_the_tolerance_is_not_paired``;
* the tolerance set to 0.0 -> ``test_a_pair_under_the_tolerance_is_decided_by_the_pairing``;
* the small-moment floor dropped -> ``test_the_floor_keeps_a_near_linear_copy_for_the_pairing``;
* the floor set to the noise M x r^2 (not over the tolerance) ->
  ``test_the_floor_covers_the_band_up_to_noise_over_the_tolerance``;
* the floor set to fix round 1's M x r^2 / 0.061 (the second-order term only) ->
  ``test_the_floor_keeps_every_bowed_copy_the_pairing_merges`` and
  ``test_the_floor_keeps_every_noisy_diiodobenzene_copy_the_pairing_merges``;
* a skip returned as ``same=True`` -> ``test_a_pair_over_the_tolerance_is_not_paired``;
* the seed RMSD routed through the filter -> ``test_dedup_prefilter_ts.py``.

Geometries are RDKit embeddings relaxed with MMFF94 (``test_mirror_pairing.relaxed``) or written
here; nothing is read from a third party. Under the exact floor a structure as small as butane is
never skipped (its largest moment, 110 amu A^2, is below its floor of 1,563), so the skip tests use
a planar C12 zigzag chain, straight and folded, whose two large moments are above its floor.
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
from eta_rxncat.thermo.masses import atomic_masses_amu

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


def own_moments(pairing: P.EnsemblePairing, xyz: np.ndarray, symbols: list[str]) -> np.ndarray:
    """The moments over the pairing's own atoms (the free-rotor H left out)."""
    assert pairing.graph is not None
    keep = list(pairing.graph.keep)
    return P.principal_moments(xyz[keep], atomic_masses_amu([symbols[i] for i in keep]))


def own_floor(pairing: P.EnsemblePairing, symbols: list[str]) -> float:
    """The small-moment floor the pairing applies at ``RMSD_MAX`` (its own atoms' masses)."""
    assert pairing.graph is not None
    masses = atomic_masses_amu([symbols[i] for i in pairing.graph.keep])
    return P.prefilter_moment_floor(masses, RMSD_MAX)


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
    """The pairing of C12 chains as a merge site builds it (``build``: filter on)."""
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


def test_the_tolerance_and_floor_are_pinned() -> None:
    """ADR-0106 decision 2's 0.061 and the floor W / (1 - sqrt(1 - 0.061))^2, about 1,042 W.

    W is the worst mass-weighted residual a merged pair can have: N r^2 of unit-mass residual put
    on the heaviest atoms first, each up to D^2 (D = 0.781 A).
    """
    assert P.PREFILTER_MOMENT_TOLERANCE_REL == 0.061
    factor = 1.0 / (1.0 - math.sqrt(1.0 - 0.061)) ** 2
    assert factor == pytest.approx(1041.935, abs=1e-3)
    # N r^2 below D^2: all of it on the heaviest atom (6 x 0.125^2 = 0.09375 A^2 on one iodine)
    iodo = atomic_masses_amu(["I", "C", "C", "C", "C", "I"])
    assert P.prefilter_moment_floor(iodo, 0.125) == pytest.approx(
        float(iodo.max()) * 6 * 0.125**2 * factor
    )
    assert P.prefilter_moment_floor(iodo, 0.125) == pytest.approx(12396.2, abs=0.1)
    # N r^2 above D^2: the heaviest atom gets D^2, the next D^2, the third the remainder
    masses = np.array([100.0] + [10.0] * 99)
    d2 = P.DISPLACEMENT_MAX_ANGSTROM**2
    rest = 100 * 0.125**2 - 2 * d2
    assert 0.0 < rest < d2
    expected = (100.0 * d2 + 10.0 * d2 + 10.0 * rest) * factor
    assert P.prefilter_moment_floor(masses, 0.125) == pytest.approx(expected)
    assert P.prefilter_moment_floor(masses, 0.125) == pytest.approx(73478.8, abs=0.1)
    assert P.prefilter_moment_floor(masses[::-1], 0.125) == P.prefilter_moment_floor(masses, 0.125)


def test_a_pair_over_the_tolerance_is_not_paired(pair_calls: list[int]) -> None:
    """A straight and a folded C12 chain differ in their moments: not the same, never paired."""
    straight, folded = chain_xyz(), chain_xyz(folded=True)
    symbols = carbon_chain()[0]
    pairing = chain_pairing(straight, folded)
    floor = own_floor(pairing, symbols)
    m_straight = own_moments(pairing, straight, symbols)
    assert m_straight[1] >= floor  # the large moments count under the exact floor
    difference = P.moment_difference(m_straight, own_moments(pairing, folded, symbols), floor)
    assert difference > P.PREFILTER_MOMENT_TOLERANCE_REL
    found = pairing.compare(straight, folded, RMSD_MAX, "le")
    assert pair_calls == []
    assert found.same is False and found.prefiltered is True and found.refused is False
    assert found.pair.start == "prefiltered" and found.in_gap is False
    assert pairing.pairs_prefiltered == 1
    assert (pairing.pairs_compared, pairing.starts, pairing.iterations_total) == (0, 0, 0)
    record = pairing.record()
    assert record.pairs_prefiltered == 1
    assert record.prefilter_moment_tolerance_rel == P.PREFILTER_MOMENT_TOLERANCE_REL


def test_a_pair_under_the_tolerance_is_decided_by_the_pairing(pair_calls: list[int]) -> None:
    """A moved, slightly perturbed copy is paired, with the unfiltered pairing's exact result."""
    straight = chain_xyz()
    symbols, bonds = carbon_chain()
    rng = np.random.default_rng(3)
    turn = P._rotation(2, 40.0) @ P._rotation(0, 25.0)
    copy = straight @ turn.T + np.array([1.5, -2.0, 0.7]) + rng.normal(0.0, 0.01, (12, 3))
    pairing = chain_pairing(straight, straight)
    difference = P.moment_difference(
        own_moments(pairing, straight, symbols),
        own_moments(pairing, copy, symbols),
        own_floor(pairing, symbols),
    )
    assert 0.0 < difference <= P.PREFILTER_MOMENT_TOLERANCE_REL
    found = pairing.compare(straight, copy, RMSD_MAX, "le")
    assert len(pair_calls) == 1 and found.prefiltered is False
    assert found.same is True and pairing.pairs_compared == 1 and pairing.pairs_prefiltered == 0
    unfiltered = P.EnsemblePairing(symbols, bonds, [straight, copy])
    assert unfiltered.prefilter is False
    assert unfiltered.compare(straight, copy, RMSD_MAX, "le") == found
    assert pairing.record().model_dump_json() == unfiltered.record().model_dump_json()


def test_the_moments_ignore_rotation_translation_and_atom_order() -> None:
    """The filter needs no pairing: the moments do not see a rigid move or a renumbering."""
    a = anti()
    xyz = xyz_of(a)
    masses = atomic_masses_amu(a.symbols)
    base = P.principal_moments(xyz, masses)
    assert np.all(np.diff(base) >= 0.0)
    moved = xyz @ (P._rotation(1, 73.0) @ P._rotation(2, -31.0)).T + np.array([4.0, 0.5, -9.0])
    order = np.random.default_rng(11).permutation(len(xyz))
    for other, weights in ((moved, masses), (xyz[order], masses[order])):
        assert np.allclose(P.principal_moments(other, weights), base, rtol=1e-12, atol=1e-9)
        assert P.moment_difference(base, P.principal_moments(other, weights), 0.0) < 1e-12


def diacetylene() -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    """H-C#C-C#C-H on the x axis (linear: its smallest moment is zero)."""
    symbols = ["C", "C", "C", "C", "H", "H"]
    bonds = [(0, 1), (1, 2), (2, 3), (0, 4), (3, 5)]
    x = [0.0, 1.20, 2.58, 3.78, -1.06, 4.84]
    return symbols, bonds, np.array([[v, 0.0, 0.0] for v in x])


def test_the_floor_keeps_a_near_linear_copy_for_the_pairing(pair_calls: list[int]) -> None:
    """A near-linear copy is not skipped on its smallest moment, and the pairing merges it.

    The copy is 0.03 A off the axis: its smallest moment is noise (relative difference 1), below
    the floor, so it does not count.
    """
    symbols, bonds, line = diacetylene()
    bent = line.copy()
    bent[:, 1] = [0.03, -0.02, 0.03, -0.02, 0.0, 0.03]
    bent[:, 2] = [0.0, 0.02, -0.03, 0.01, 0.03, -0.01]
    masses = atomic_masses_amu(symbols)
    m_line, m_bent = P.principal_moments(line, masses), P.principal_moments(bent, masses)
    raw = np.abs(m_line - m_bent) / np.maximum(m_line, m_bent)
    assert raw[0] > P.PREFILTER_MOMENT_TOLERANCE_REL  # the noise the floor is for
    floor = P.prefilter_moment_floor(masses, RMSD_MAX)
    assert max(m_line[0], m_bent[0]) < floor
    assert raw[1:].max() <= P.PREFILTER_MOMENT_TOLERANCE_REL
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


def test_the_floor_covers_the_band_up_to_noise_over_the_tolerance(pair_calls: list[int]) -> None:
    """Two bowed copies the pairing merges are not skipped, though a smallest moment is >= 10.

    The slice 06 audit's first probe (12-11, iteration 1): the copies' smallest moments are 7.29
    and 12.97 amu A^2, relative difference 0.44. A floor of 10 amu A^2 (the noise M x r^2 itself)
    counted that component and skipped the pair; the floor here is 12,396 amu A^2.
    """
    symbols, bonds, low = diiododiacetylene(0.30)
    high = diiododiacetylene(0.40)[2]
    masses = atomic_masses_amu(symbols)
    m_low, m_high = P.principal_moments(low, masses), P.principal_moments(high, masses)
    floor = P.prefilter_moment_floor(masses, RMSD_MAX)
    assert 10.0 <= m_high[0] < floor  # in the band the old floor counted
    assert (m_high[0] - m_low[0]) / m_high[0] > P.PREFILTER_MOMENT_TOLERANCE_REL
    unfiltered = P.EnsemblePairing(symbols, bonds, [low, high])
    assert unfiltered.compare(low, high, RMSD_MAX, "le").same is True
    pairing = P.EnsemblePairing.build(symbols, bonds, [low, high])
    assert pairing is not None
    pair_calls.clear()
    found = pairing.compare(low, high, RMSD_MAX, "le")
    assert len(pair_calls) == 1 and found.prefiltered is False and found.same is True
    assert pairing.pairs_prefiltered == 0


def round1_floor(masses: np.ndarray) -> float:
    """Fix round 1's floor, M x r^2 / 0.061: the second-order term only (the audit's finding)."""
    return float(masses.sum()) * RMSD_MAX**2 / P.PREFILTER_MOMENT_TOLERANCE_REL


def test_the_floor_keeps_every_bowed_copy_the_pairing_merges() -> None:
    """The slice 06 audit's probe 2 (12-11): no I-C#C-C#C-I pair the pairing merges is skipped.

    Three families at r = 0.125 A, operator ``le``: the chain bowed (ends up, middle down), only
    the two iodines moved (the residual on the heaviest atoms), and the bow at a larger sag
    ("bigbow"). In the bigbow pairs the smallest moment (81 to 375 amu A^2) is above round 1's
    floor of 77.3 and differs by 0.135 to 0.174 (the first-order term): that floor skipped four of
    the five, all of which the pairing merges.
    """
    symbols, bonds, _ = diiododiacetylene(0.0)
    masses = atomic_masses_amu(symbols)
    ends = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 1.0])
    families = [
        ("bow", None, ((0.0, 0.10), (0.10, 0.20), (0.15, 0.25), (0.20, 0.30), (0.30, 0.40))),
        ("ends", ends, ((0.0, 0.15), (0.15, 0.30), (0.30, 0.45), (0.45, 0.60), (0.60, 0.75))),
        ("bigbow", None, ((0.80, 0.90), (1.00, 1.10), (1.20, 1.30), (1.50, 1.62), (2.00, 2.15))),
    ]
    merged = 0
    round1_skips = 0
    for name, vector, amplitudes in families:
        for a, b in amplitudes:
            low, high = diiododiacetylene(a)[2], diiododiacetylene(b)[2]
            if vector is not None:
                low[:, 1], high[:, 1] = a * vector, b * vector
            unfiltered = P.EnsemblePairing(symbols, bonds, [low, high])
            if not unfiltered.compare(low, high, RMSD_MAX, "le").same:
                continue
            merged += 1
            m_low, m_high = P.principal_moments(low, masses), P.principal_moments(high, masses)
            old = P.moment_difference(m_low, m_high, round1_floor(masses))
            round1_skips += int(old > P.PREFILTER_MOMENT_TOLERANCE_REL)
            pairing = P.EnsemblePairing.build(symbols, bonds, [low, high])
            assert pairing is not None
            found = pairing.compare(low, high, RMSD_MAX, "le")
            assert found.prefiltered is False and found.same is True, (name, a, b)
    assert merged == 15
    assert round1_skips == 4  # the audit's count: round 1's floor changed these merges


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


def test_the_floor_keeps_every_noisy_diiodobenzene_copy_the_pairing_merges() -> None:
    """The slice 06 audit's probe 3 (12-11): seeded noisy copies of p-C6H4I2, none skipped.

    100 copies at each of sigma 0.05 and 0.07 A per Cartesian component. Every copy the pairing
    merges is kept for it. For each, the bound the floor rests on is checked on the pairing's own
    residuals e: |sqrt(I_k^a) - sqrt(I_k^b)| <= sqrt(sum m |e|^2) <= sqrt(W), W the floor's worst
    case. Round 1's floor (84.5 amu A^2, below I1 = 88.0) skipped some of these merged copies.
    """
    symbols, bonds, base = p_diiodobenzene()
    masses = atomic_masses_amu(symbols)
    floor = P.prefilter_moment_floor(masses, RMSD_MAX)
    worst = floor * (1.0 - math.sqrt(1.0 - P.PREFILTER_MOMENT_TOLERANCE_REL)) ** 2
    m_base = P.principal_moments(base, masses)
    rng = np.random.default_rng(20261211)
    merged = round1_skips = 0
    for sigma in (0.05, 0.07):
        for _ in range(100):
            copy = base + rng.normal(0.0, sigma, base.shape)
            found = P.EnsemblePairing(symbols, bonds, [base, copy]).compare(
                base, copy, RMSD_MAX, "le"
            )
            if not found.same:
                continue
            merged += 1
            m_copy = P.principal_moments(copy, masses)
            old = P.moment_difference(m_base, m_copy, round1_floor(masses))
            round1_skips += int(old > P.PREFILTER_MOMENT_TOLERANCE_REL)
            _, resid = P._fit(
                P._centred(base), P._centred(copy), np.asarray(found.pair.mapping, dtype=np.intp)
            )
            weighted = float((masses[:, None] * resid**2).sum())
            assert weighted <= worst
            assert np.all(np.abs(np.sqrt(m_base) - np.sqrt(m_copy)) <= math.sqrt(weighted) + 1e-9)
            pairing = P.EnsemblePairing.build(symbols, bonds, [base, copy])
            assert pairing is not None
            kept = pairing.compare(base, copy, RMSD_MAX, "le")
            assert kept.prefiltered is False and kept.same is True
    assert merged > 150
    assert round1_skips > 0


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


def test_the_record_omits_both_fields_at_zero() -> None:
    """``pairs_prefiltered`` and the tolerance appear together, and only above 0."""
    base: dict[str, Any] = {
        "displacement_max_angstrom": 0.781,
        "guard_B_angstrom": 0.3063,
        "guard_B_H_angstrom": 0.2487,
        "n_classes": 3,
        "largest_class": 2,
    }
    plain = json.loads(DedupPairingRecord(**base).model_dump_json())
    assert "pairs_prefiltered" not in plain and "prefilter_moment_tolerance_rel" not in plain
    skipped = json.loads(
        DedupPairingRecord(
            **base, pairs_prefiltered=2, prefilter_moment_tolerance_rel=0.061
        ).model_dump_json()
    )
    assert skipped["pairs_prefiltered"] == 2 and skipped["prefilter_moment_tolerance_rel"] == 0.061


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
