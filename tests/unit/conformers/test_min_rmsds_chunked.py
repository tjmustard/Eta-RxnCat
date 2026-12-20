"""``min_rmsds`` is exact when it works in chunks (v0.10.4, slice 04, R13, lead F-5).

The unchunked reference below is the v0.10.3 body of ``min_rmsds``, kept verbatim. The fixed sets
are case geometries read by path, CPA's TS-1-major (123 atoms, 65,536 automorphisms over all
atoms) and Ru's TS_cis (50 heavy atoms, 32 automorphisms), and an invented graph with CPA's two
numbers (``invented_graph``). CPA's structure is supporting information outside the repository,
so its cases skip without it; the invented ones always run. Equality is byte equality.
"""

import tracemalloc
from pathlib import Path

import numpy as np
import pytest
from invented_graph import invented_graph, invented_state
from numpy.typing import NDArray
from si_data import requires_cpa

from eta_rxncat.casestudy.si import resolve_case_file
from eta_rxncat.conformers import _rmsd
from eta_rxncat.conformers._rmsd import min_rmsds, permutations_and_atoms
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.thermo._geometry import _proper_rotation_rmsd

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"
CPA = CASES / "cpa-aza-cope-falcone2021" / "xyz" / "TS-1-major.xyz"
RU = CASES / "ru-metathesis-martinez2022" / "xyz" / "TS_cis.xyz"
Array = NDArray[np.float64]
Index = NDArray[np.intp]
LARGE = [pytest.param(CPA, marks=requires_cpa, id="cpa"), pytest.param(None, id="invented")]
"""The 123-atom inputs: CPA's TS-1-major (a path), and the invented graph (``None``)."""


def reference_min_rmsds(reference: Array, others: list[Array], perms: Index, atoms: Index) -> Array:
    """The unchunked ``min_rmsds`` of v0.10.3, kept as the oracle."""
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


def read_state(path: Path) -> MolecularState:
    """Read a plain xyz file (a count line, a title, then ``symbol x y z`` rows)."""
    lines = path.read_text().splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState.model_validate(
        {
            "symbols": [r[0] for r in rows],
            "coordinates": [[float(x) for x in r[1:4]] for r in rows],
            "charge": 0,
            "spin_multiplicity": 1,
        }
    )


def read_input(path: Path | None) -> tuple[MolecularState, list[tuple[int, int]]]:
    """``(state, bonds)`` of a case geometry, or of the invented graph for ``None``."""
    if path is None:
        return invented_state(), invented_graph()[1]
    state = read_state(resolve_case_file(path))
    return state, perceive_bonds(state)


def fixed_set(path: Path | None, count: int, seed: int) -> tuple[Array, list[Array], Index, Index]:
    """Return ``(reference, others, perms, atoms)`` for an input.

    ``others`` are noisy, rigidly rotated copies of the reference; the first is also relabelled by
    one of the graph's automorphisms, so the least RMSD is reached at a permutation other than the
    identity and at a different one for each ``others`` member.
    """
    state, bonds = read_input(path)
    perms, atoms = permutations_and_atoms(state.symbols, bonds, 100_000)
    reference = np.asarray(state.coordinates, dtype=np.float64)
    rng = np.random.default_rng(seed)
    others: list[Array] = []
    for k in range(count):
        axis = rng.normal(size=3)
        axis /= np.linalg.norm(axis)
        angle = rng.uniform(0.0, 2.0 * np.pi)
        cross = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        rotation = np.eye(3) + np.sin(angle) * cross + (1 - np.cos(angle)) * (cross @ cross)
        moved = reference[perms[int(rng.integers(len(perms)))]] if k % 2 == 0 else reference
        others.append(moved @ rotation.T + rng.normal(scale=0.04, size=reference.shape))
    return reference, others, perms, atoms


@pytest.mark.parametrize("large", LARGE)
def test_the_large_set_has_the_expected_shape(large: Path | None) -> None:
    """The premise: 65,536 automorphisms over all 123 atoms, as measured in resolve's M-5."""
    _, _, perms, atoms = fixed_set(large, 1, 1)
    assert perms.shape == (65_536, 123) and len(atoms) == 123


def test_the_ru_set_has_the_expected_shape() -> None:
    """The premise: 32 automorphisms over the 50 heavy atoms (T10)."""
    _, _, perms, atoms = fixed_set(RU, 1, 1)
    assert perms.shape == (32, 100) and len(atoms) == 50


@pytest.mark.parametrize("large", LARGE)
def test_min_rmsds_matches_the_unchunked_reference_on_123_atoms(large: Path | None) -> None:
    """The default budget returns the unchunked reference's bytes on the large graph."""
    reference, others, perms, atoms = fixed_set(large, 3, 20261207)
    expected = reference_min_rmsds(reference, others, perms, atoms)
    got = min_rmsds(reference, others, perms, atoms)
    assert got.dtype == np.float64 and got.shape == (3,)
    assert np.array_equal(got, expected)
    assert float(expected.min()) < 0.2  # the relabelled copies really are found at some permutation


def test_min_rmsds_matches_the_unchunked_reference_on_ru() -> None:
    """The default budget returns the unchunked reference's bytes on Ru's TS."""
    reference, others, perms, atoms = fixed_set(RU, 5, 20261207)
    expected = reference_min_rmsds(reference, others, perms, atoms)
    got = min_rmsds(reference, others, perms, atoms)
    assert got.dtype == np.float64 and got.shape == (5,)
    assert np.array_equal(got, expected)


def test_min_rmsds_of_nothing_is_empty() -> None:
    """No others, no results."""
    reference, _, perms, atoms = fixed_set(RU, 1, 1)
    assert min_rmsds(reference, [], perms, atoms).shape == (0,)


def pair_bytes(perms: Index, atoms: Index) -> int:
    """The budget that holds exactly one (other, automorphism) pair in ``min_rmsds``."""
    return _rmsd._pair_bytes(perms.shape[1], len(atoms))


# how many others (K): 1 is the dedup of one candidate, 2 and 5 the rest; the layout differs by K
@pytest.mark.parametrize("count", [1, 2, 5])
@pytest.mark.parametrize("pairs", [1, 2, 3, 4, 7, 10, 31, 32, 33, 100_000])
def test_every_chunk_shape_is_byte_identical_on_ru(count: int, pairs: int) -> None:
    """One pair a chunk, a chunk across the others, ragged last chunks and no chunking at all."""
    reference, others, perms, atoms = fixed_set(RU, count, 20261207)
    expected = reference_min_rmsds(reference, others, perms, atoms)
    budget = pairs * pair_bytes(perms, atoms)
    assert np.array_equal(min_rmsds(reference, others, perms, atoms, budget_bytes=budget), expected)


@pytest.mark.parametrize("large", LARGE)
@pytest.mark.parametrize("count", [1, 2])
@pytest.mark.parametrize("pairs", [1, 2, 5_000, 65_535, 65_536, 65_537, 100_000])
def test_every_chunk_shape_is_byte_identical_on_123_atoms(
    large: Path | None, count: int, pairs: int
) -> None:
    """On a 65,536-automorphism graph, a chunk of one pair up to the whole table."""
    reference, others, perms, atoms = fixed_set(large, count, 20261207)
    if pairs < 5_000:  # one SVD call per pair: an automorphism slice keeps the test short
        perms = perms[:97]
    expected = reference_min_rmsds(reference, others, perms, atoms)
    budget = pairs * pair_bytes(perms, atoms)
    assert np.array_equal(min_rmsds(reference, others, perms, atoms, budget_bytes=budget), expected)


def test_the_running_minimum_crosses_chunks() -> None:
    """The least RMSD of an ``other`` sits in a late chunk: a per-chunk minimum would miss it."""
    reference, _, perms, atoms = fixed_set(RU, 1, 20261207)
    # an ``other`` that is the reference relabelled by automorphism 29, so it fits at the inverse
    # of 29, which the first chunks (automorphisms 0-3) do not hold
    inverse = next(
        j for j in range(len(perms)) if np.array_equal(perms[29][perms[j]], np.arange(100))
    )
    assert inverse > 3
    others = [reference[perms[29]]]
    expected = reference_min_rmsds(reference, others, perms, atoms)
    budget = 4 * pair_bytes(perms, atoms)
    assert expected[0] < 1e-6
    assert np.array_equal(min_rmsds(reference, others, perms, atoms, budget_bytes=budget), expected)
    # the first chunk alone cannot reach it
    assert reference_min_rmsds(reference, others, perms[:4], atoms)[0] > 0.1


@pytest.mark.parametrize(
    ("path", "seed"),
    [
        pytest.param(RU, 0, id="ru"),
        pytest.param(CPA, 0, marks=requires_cpa, id="cpa97"),
        # at seed 0 the invented graph gives the same bytes without the join; seed 1 doesn't
        pytest.param(None, 1, id="invented97"),
    ],
)
def test_a_trailing_one_pair_chunk_joins_the_one_before_it(path: Path | None, seed: int) -> None:
    """The ``_spans`` join: one other, best fit at the LAST automorphism, a budget of (m - 1) pairs.

    The budget leaves a trailing chunk of one pair. Without the join that chunk is laid out
    differently by numpy and the last bit moves (about 2e-12 on CPA); the test pins byte equality.
    """
    state, bonds = read_input(path)
    perms, atoms = permutations_and_atoms(state.symbols, bonds, 100_000)
    if path != RU:
        perms = perms[:97]
    reference = np.asarray(state.coordinates, dtype=np.float64)
    m = len(perms)
    rng = np.random.default_rng(seed)  # a seed at which the join-free spans differ on this set
    other = reference[np.argsort(perms[m - 1])] + rng.normal(scale=1e-3, size=reference.shape)
    expected = reference_min_rmsds(reference, [other], perms, atoms)
    budget = (m - 1) * pair_bytes(perms, atoms)
    assert m % (m - 1) == 1  # the trailing chunk is one pair
    got = min_rmsds(reference, [other], perms, atoms, budget_bytes=budget)
    assert np.array_equal(got, expected)


@pytest.mark.parametrize("large", LARGE)
def test_the_working_set_stays_within_the_budget(large: Path | None) -> None:
    """R13: 4 others against 65,536 automorphisms peak under 32 MiB, not at ~2.3 GiB."""
    reference, others, perms, atoms = fixed_set(large, 4, 20261207)
    budget = 32 * 2**20
    unchunked = len(others) * len(perms) * len(atoms) * 3 * 8  # one coordinate copy
    assert unchunked > 20 * budget
    tracemalloc.start()
    try:
        got = min_rmsds(reference, others, perms, atoms, budget_bytes=budget)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak <= budget
    assert got.shape == (4,)


def test_the_default_budget_is_the_stated_one() -> None:
    """The stated working-set budget is 256 MiB."""
    assert _rmsd.MIN_RMSDS_BUDGET_BYTES == 256 * 2**20
