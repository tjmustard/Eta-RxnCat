"""The heavy-only dedup fallback for an over-cap non-metal graph (v0.10.4, slice 04, R12, Q-I2 A).

A non-metal graph whose H-included automorphisms pass ``max_automorphisms`` deduplicates on its
heavy atoms, as a metal graph does, and the basis is recorded as ``heavy_only_fallback``. A graph
under the cap, a metal graph and the species path (``molecule_permutations``) are unchanged.
"""

from pathlib import Path

import numpy as np
import pytest
from test_ts_openconf import (
    PROLINE,
    PROLINE_BONDS,
    PROLINE_FORMING,
    PROLINE_FROZEN,
)

from eta_rxncat.conformers import DedupCappedError
from eta_rxncat.conformers._rmsd import (
    molecule_permutations,
    permutations_and_atoms,
    permutations_atoms_basis,
)
from eta_rxncat.conformers.ts_sampler import search_ts_samples
from eta_rxncat.core import MolecularState, TSEnsemble, TSEnsembleOptions
from eta_rxncat.mapping import perceive_bonds

CASES = Path(__file__).resolve().parents[2] / "e2e" / "data" / "cases"
CAP = 100_000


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


# neopentane: 4! x (3!)^4 = 31,104 automorphisms with hydrogens, 24 on its five heavy atoms
NEOPENTANE = ["C"] * 5 + ["H"] * 12
NEOPENTANE_BONDS = [(0, k) for k in (1, 2, 3, 4)] + [(1 + k // 3, 5 + k) for k in range(12)]


def test_a_toy_graph_over_the_cap_dedups_on_its_heavy_atoms() -> None:
    """Neopentane past the cap (31,103 < 31,104) takes its 24 heavy-atom automorphisms."""
    perms, atoms, basis = permutations_atoms_basis(NEOPENTANE, NEOPENTANE_BONDS, 31_103)
    assert basis == "heavy_only_fallback"
    assert perms.shape == (24, 17) and atoms.tolist() == [0, 1, 2, 3, 4]
    # each permutation leaves the hydrogens where they are
    assert (perms[:, 5:] == np.arange(5, 17)).all()


def test_a_toy_graph_at_the_cap_is_unchanged() -> None:
    """At the cap the table is the one with hydrogens, equal to the pre-fallback result."""
    perms, atoms, basis = permutations_atoms_basis(NEOPENTANE, NEOPENTANE_BONDS, 31_104)
    assert basis == "all_atoms" and perms.shape == (31_104, 17) and len(atoms) == 17
    kept, kept_atoms = permutations_and_atoms(
        NEOPENTANE, NEOPENTANE_BONDS, 31_104, heavy_fallback=False
    )
    assert np.array_equal(perms, kept) and np.array_equal(atoms, kept_atoms)


def test_the_fallback_can_be_declined() -> None:
    """``heavy_fallback=False`` keeps the typed refusal."""
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_and_atoms(NEOPENTANE, NEOPENTANE_BONDS, 31_103, heavy_fallback=False)


def test_a_heavy_only_table_past_the_cap_still_raises() -> None:
    """The fallback is not a way past the cap: a capped heavy-only table raises."""
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(NEOPENTANE, NEOPENTANE_BONDS, 23)


@pytest.mark.parametrize("name", ["TS5RR", "TS5SS"])
def test_nhc_ts_goes_from_a_capped_graph_to_192(name: str) -> None:
    """The real path, on the SI geometry: > 100,000 with hydrogens (1,990,656), 192 without."""
    state = read_state(CASES / "nhc-michael-wang2020" / "xyz" / f"{name}.xyz")
    bonds = perceive_bonds(state)
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_and_atoms(state.symbols, bonds, CAP, heavy_fallback=False)
    perms, atoms, basis = permutations_atoms_basis(state.symbols, bonds, CAP)
    assert basis == "heavy_only_fallback"
    assert perms.shape == (192, 104)
    assert atoms.tolist() == [i for i, s in enumerate(state.symbols) if s != "H"]


def test_a_graph_under_the_cap_keeps_its_hydrogens() -> None:
    """CPA's TS (65,536 automorphisms) is under the cap: all atoms, the same table as before."""
    state = read_state(CASES / "cpa-aza-cope-falcone2021" / "xyz" / "TS-1-major.xyz")
    bonds = perceive_bonds(state)
    perms, atoms, basis = permutations_atoms_basis(state.symbols, bonds, CAP)
    assert basis == "all_atoms" and perms.shape == (65_536, 123) and len(atoms) == 123
    kept, kept_atoms = permutations_and_atoms(state.symbols, bonds, CAP, heavy_fallback=False)
    assert np.array_equal(perms, kept) and np.array_equal(atoms, kept_atoms)


def test_a_metal_graph_is_heavy_only_and_never_falls_back() -> None:
    """A metal graph is heavy-only by T10 and its own cap still raises."""
    state = read_state(CASES / "ru-metathesis-martinez2022" / "xyz" / "TS_cis.xyz")
    bonds = perceive_bonds(state)
    perms, atoms, basis = permutations_atoms_basis(state.symbols, bonds, CAP)
    assert basis == "heavy_only_metal" and perms.shape == (32, 100) and len(atoms) == 50
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(state.symbols, bonds, 31)


def test_the_species_path_keeps_its_recorded_cap() -> None:
    """R10: a perceived-graph species past the cap is ``dedup_capped``, not a heavy-only table."""
    cap = 95  # proline's TS graph has 96 automorphisms with hydrogens and 4 without
    permutations_and_atoms(PROLINE.symbols, PROLINE_BONDS, cap)  # the fallback applies here...
    with pytest.raises(DedupCappedError, match="cap"):
        molecule_permutations(PROLINE, "", PROLINE_BONDS, True, cap)  # ...and not on the species


def test_the_sampler_table_uses_the_fallback() -> None:
    """ADR-0092's uncaught raise is gone: the sampler samples a capped graph and says how."""
    options = TSEnsembleOptions(max_automorphisms=95)
    found = search_ts_samples(
        PROLINE, PROLINE_FROZEN.indices, PROLINE_FORMING, perceive_bonds(PROLINE), options
    )
    assert found.dedup_atoms == "heavy_only_fallback"
    assert found.rmsd_heavy_atom_only is None  # a heavy-only RMSD may merge every sample


def test_the_sampler_under_the_cap_records_nothing() -> None:
    """At the cap the sampler records no basis."""
    found = search_ts_samples(
        PROLINE,
        PROLINE_FROZEN.indices,
        PROLINE_FORMING,
        perceive_bonds(PROLINE),
        TSEnsembleOptions(max_automorphisms=96),
    )
    assert found.dedup_atoms is None and found.samples


def test_the_sampler_still_raises_when_the_heavy_graph_is_capped_too() -> None:
    """A heavy-only table past the cap is still ``DedupCappedError``."""
    with pytest.raises(DedupCappedError, match="cap"):
        search_ts_samples(
            PROLINE,
            PROLINE_FROZEN.indices,
            PROLINE_FORMING,
            perceive_bonds(PROLINE),
            TSEnsembleOptions(max_automorphisms=3),
        )


def test_dedup_atoms_is_left_out_of_a_dump_at_the_default() -> None:
    """No shipped dump moves: the field is omitted while ``None``."""
    base = {
        "pathway": "P",
        "temperature_k": 298.15,
        "reactant_key": [["C", 1]],
        "recipe_identity": {"name": "rdkit_ff", "model": "uff", "version": "1"},
    }
    plain = TSEnsemble.model_validate(base)
    assert "dedup_atoms" not in plain.model_dump()
    assert "dedup_atoms" not in plain.model_dump(mode="json")
    marked = TSEnsemble.model_validate({**base, "dedup_atoms": "heavy_only_fallback"})
    assert marked.model_dump()["dedup_atoms"] == "heavy_only_fallback"
    assert TSEnsemble.model_validate_json(marked.model_dump_json()) == marked
    with pytest.raises(ValueError, match="dedup_atoms"):
        TSEnsemble.model_validate({**base, "dedup_atoms": "heavy"})
