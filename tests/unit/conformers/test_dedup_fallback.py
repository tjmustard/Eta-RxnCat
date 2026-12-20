"""ADR-0096's heavy-only fallback is gone; the tables that remain keep their cap (slice 09).

Slice 04 tested the fallback (a non-metal graph past ``max_automorphisms`` deduplicated on its heavy
atoms, recorded ``heavy_only_fallback``). ADR-0098 supersedes it: the conformer dedup has no table,
so no cap and no fallback. This file keeps what is still true, rewritten to the pairing basis:

* ``permutations_atoms_basis`` is the table of the mirror/degeneracy check and of thermo, with its
  two bases and its cap (the species path keeps ``dedup_capped`` there);
* the TS sampler samples a graph past the cap and compares it with the pairing.
"""

from pathlib import Path

import numpy as np
import pytest
from invented_graph import invented_graph
from si_data import requires_cpa, requires_nhc
from test_ts_openconf import (
    PROLINE,
    PROLINE_BONDS,
    PROLINE_FORMING,
    PROLINE_FROZEN,
)

from eta_rxncat.casestudy.si import resolve_case_file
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


def test_a_toy_graph_past_the_cap_raises_and_has_no_heavy_only_fallback() -> None:
    """Neopentane past the cap (31,103 < 31,104) raises; no fallback to its 24 heavy ones."""
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(NEOPENTANE, NEOPENTANE_BONDS, 31_103)
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_and_atoms(NEOPENTANE, NEOPENTANE_BONDS, 31_103)


def test_a_toy_graph_at_the_cap_keeps_its_hydrogens() -> None:
    """At the cap the table is the one with hydrogens."""
    perms, atoms, basis = permutations_atoms_basis(NEOPENTANE, NEOPENTANE_BONDS, 31_104)
    assert basis == "all_atoms" and perms.shape == (31_104, 17) and len(atoms) == 17
    kept, kept_atoms = permutations_and_atoms(NEOPENTANE, NEOPENTANE_BONDS, 31_104)
    assert np.array_equal(perms, kept) and np.array_equal(atoms, kept_atoms)


NEOPENTANE_BONDS_SHIFTED = [(i + 1, j + 1) for i, j in NEOPENTANE_BONDS]


def test_a_heavy_only_table_past_the_cap_still_raises() -> None:
    """A metal graph's heavy-only table is capped too (Ru on neopentane: 5 equivalent arms)."""
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(["Ru", *NEOPENTANE], [(0, 1), *NEOPENTANE_BONDS_SHIFTED], 23)


@pytest.mark.parametrize("name", ["TS5RR", "TS5SS"])
@requires_nhc
def test_nhc_ts_is_past_the_table_cap_and_no_table_dedups_it(name: str) -> None:
    """The SI geometry has 1,990,656 automorphisms: past the cap, and no fallback."""
    state = read_state(resolve_case_file(CASES / "nhc-michael-wang2020" / "xyz" / f"{name}.xyz"))
    bonds = perceive_bonds(state)
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(state.symbols, bonds, CAP)


def test_an_invented_graph_under_the_cap_keeps_its_hydrogens() -> None:
    """65,536 automorphisms, as CPA's TS has: under the cap, so all atoms."""
    symbols, bonds = invented_graph()
    perms, atoms, basis = permutations_atoms_basis(symbols, bonds, CAP)
    assert basis == "all_atoms" and perms.shape == (65_536, 123) and len(atoms) == 123


@requires_cpa
def test_a_graph_under_the_cap_keeps_its_hydrogens() -> None:
    """CPA's TS (65,536 automorphisms) is under the cap: all atoms, as the mirror check reads."""
    path = CASES / "cpa-aza-cope-falcone2021" / "xyz" / "TS-1-major.xyz"
    state = read_state(resolve_case_file(path))
    bonds = perceive_bonds(state)
    perms, atoms, basis = permutations_atoms_basis(state.symbols, bonds, CAP)
    assert basis == "all_atoms" and perms.shape == (65_536, 123) and len(atoms) == 123


def test_a_metal_graph_is_heavy_only_and_its_cap_still_raises() -> None:
    """A metal graph is heavy-only by T10 (the table of thermo and the mirror check)."""
    state = read_state(CASES / "ru-metathesis-martinez2022" / "xyz" / "TS_cis.xyz")
    bonds = perceive_bonds(state)
    perms, atoms, basis = permutations_atoms_basis(state.symbols, bonds, CAP)
    assert basis == "heavy_only_metal" and perms.shape == (32, 100) and len(atoms) == 50
    with pytest.raises(DedupCappedError, match="cap"):
        permutations_atoms_basis(state.symbols, bonds, 31)


def test_the_species_table_keeps_its_recorded_cap() -> None:
    """R10: the table is still capped (``dedup_capped``).

    Since v0.10.5 no dedup or mirror check reads it (ADR-0104); thermo keeps its own table.
    """
    cap = 95  # proline's TS graph has 96 automorphisms with hydrogens
    with pytest.raises(DedupCappedError, match="cap"):
        molecule_permutations(PROLINE, "", PROLINE_BONDS, True, cap)


def test_the_sampler_samples_a_graph_past_the_cap_with_the_pairing() -> None:
    """The sampler has no table: a cap of 1 changes nothing, and the pairing's record is made."""
    found = search_ts_samples(
        PROLINE,
        PROLINE_FROZEN.indices,
        PROLINE_FORMING,
        perceive_bonds(PROLINE),
        TSEnsembleOptions(max_automorphisms=1),
    )
    assert found.dedup_atoms is None and found.rmsd_heavy_atom_only is None
    assert found.dedup is not None and found.dedup.pairing.pairs_compared > 0


def test_dedup_atoms_names_are_left_out_of_a_dump_at_the_default() -> None:
    """No shipped dump moves: the field is omitted while ``None``; old names load."""
    base = {
        "pathway": "P",
        "temperature_k": 298.15,
        "reactant_key": [["C", 1]],
        "recipe_identity": {"name": "rdkit_ff", "model": "uff", "version": "1"},
    }
    plain = TSEnsemble.model_validate(base)
    assert "dedup_atoms" not in plain.model_dump()
    assert "dedup_atoms" not in plain.model_dump(mode="json")
    for name in ("heavy_only_fallback", "heavy_only_metal", "pairing"):
        marked = TSEnsemble.model_validate({**base, "dedup_atoms": name})
        assert marked.model_dump()["dedup_atoms"] == name
        assert TSEnsemble.model_validate_json(marked.model_dump_json()) == marked
    with pytest.raises(ValueError, match="dedup_atoms"):
        TSEnsemble.model_validate({**base, "dedup_atoms": "heavy"})
