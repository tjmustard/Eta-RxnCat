"""The start selection of ``tests/e2e/loose_pucker_diagnostic.py`` (v0.10.0 R31; engine-free).

The block is slice 10's loose fixture (``tests/data/crest``), a mechanism input: CREST's output
with only the forming-bond atoms and the face closure frozen.
"""

import sys
from pathlib import Path

import numpy as np

from eta_rxncat.conformers import search_ts_samples
from eta_rxncat.conformers.crest_sampler import parse_conformers
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.ts_ensemble import _crest_start_check

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import loose_pucker_diagnostic as diagnostic  # noqa: E402

DATA = Path(__file__).resolve().parents[2] / "data" / "crest"
FORMING = [(8, 10)]
OPTIONS = TSEnsembleOptions(sampler="crest")


def proline_seed() -> MolecularState:
    """The recorded proline_N ``N_Anti_12`` TS seed."""
    lines = (DATA / "TS_proline_N.N_Anti_12.uma.m1.xyz").read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def seed_bonds(seed: MolecularState) -> list[tuple[int, int]]:
    """The seed's perceived bonds without the forming one."""
    return [b for b in perceive_bonds(seed) if tuple(sorted(b)) not in set(FORMING)]


def test_the_loose_set_is_the_forming_atoms_and_the_face_closure() -> None:
    """Probe indices 7-12: the constrained core is not frozen."""
    seed = proline_seed()
    found = diagnostic.loose_frozen(len(seed.symbols), FORMING, seed_bonds(seed))
    assert found == [7, 8, 9, 10, 11, 12]


def test_the_seed_has_the_recorded_pucker() -> None:
    """The three ring torsions of the seed: about +3, -26 and +39 degrees.

    v0.10.7: the seed is our own chosen N_Anti_12 TS and it sits in the other pucker of the same
    ring than the v0.10.0 seed (+2.4, +23.0, -38.7), so the torsions have the opposite sign; the
    flip is the data, not a bug. Read by ``torsion`` over ``RING_TORSIONS`` on the seed file.
    """
    seed = proline_seed()
    first, second, third = (
        diagnostic.torsion(seed.coordinates, q) for q in diagnostic.RING_TORSIONS
    )
    assert np.allclose([first, second, third], [3.2, -26.0, 38.8], atol=0.1)
    assert not diagnostic.other_pucker(seed.coordinates, seed.coordinates)
    mirrored = np.asarray(seed.coordinates) * np.array([1.0, 1.0, -1.0])
    assert diagnostic.other_pucker(seed.coordinates, mirrored)


def test_the_furthest_other_pucker_start_is_chosen() -> None:
    """4 distinct starts, 2 in the other pucker, the larger of the two at 0.31 A heavy-atom.

    v0.10.7: values read from our own block (0.304 and 0.307 A for the two other-pucker starts, so
    the choice is real); the v0.10.0 block gave 5 starts and 0.51 A.
    """
    seed = proline_seed()
    bonds = seed_bonds(seed)
    frozen = diagnostic.loose_frozen(len(seed.symbols), FORMING, bonds)
    block = parse_conformers(
        (DATA / "proline_N_loose.gfnff.crest_conformers.xyz").read_text(encoding="utf-8"),
        seed.symbols,
    )[0]
    sampling = search_ts_samples(
        seed,
        frozen,
        FORMING,
        bonds,
        OPTIONS,
        crest_block=block,
        crest_check=_crest_start_check(seed, bonds, FORMING, {8, 10}),
    )
    selection = diagnostic.select_loose_start(
        seed, sampling.samples, bonds, OPTIONS.max_automorphisms
    )
    others = [row for row in selection.rows if row["other_pucker_bool"]]
    assert (len(selection.rows), len(others)) == (4, 2)
    assert selection.chosen is not None
    chosen = selection.rows[selection.chosen]
    assert chosen["other_pucker_bool"]
    assert chosen["heavy_rmsd_to_seed_angstrom"] == max(
        row["heavy_rmsd_to_seed_angstrom"] for row in others
    )
    assert abs(chosen["heavy_rmsd_to_seed_angstrom"] - 0.307) < 0.01


def test_no_other_pucker_start_chooses_none() -> None:
    """The "not reproduced" outcome: nothing is chosen, however far the starts are."""
    seed = proline_seed()
    bonds = seed_bonds(seed)
    frozen = diagnostic.loose_frozen(len(seed.symbols), FORMING, bonds)
    sampling = search_ts_samples(
        seed,
        frozen,
        FORMING,
        bonds,
        OPTIONS,
        crest_block=[seed.coordinates],
        crest_check=_crest_start_check(seed, bonds, FORMING, {8, 10}),
    )
    selection = diagnostic.select_loose_start(
        seed, sampling.samples, bonds, OPTIONS.max_automorphisms
    )
    assert selection.chosen is None
