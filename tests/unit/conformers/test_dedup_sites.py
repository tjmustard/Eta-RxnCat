"""The pairing at the dedup sites of the conformer package (OPR.0.10.4.9, ADR-0098).

Sites 1 (the TS sampler's pre-dedup), 4 (``conformers.dedup``) and 5 (the pool pre-dedup in
``conformers.generate``). The TS ensemble and the refinement are in
``tests/unit/orchestrator/test_dedup_sites_ts.py``. Each guard the slice names has a test that
fails under its mutation:

* a site left on the automorphism table -> ``test_every_site_decides_with_the_pairing``;
* the guard built before the count check -> ``test_one_state_passes_unchanged_and_builds_nothing``;
* the displacement check dropped at a site ->
  ``test_an_oh_rotamer_is_kept_apart_at_a_sampled_ts_site``;
* D or its lower end changed -> ``test_the_named_constants_are_pinned``.

Structures are the ones of ``pairing_cases`` (the slice 08, 10 and 11 hard cases); nothing is
read from a third party.
"""

import re
from pathlib import Path

import numpy as np
import pytest
from pairing_cases import (
    INT4ATRANS,
    Mol,
    agostic_in_frame,
    neighbours,
    oh_rotamer_pair,
    read_xyz,
    turn_group,
)
from rdkit import Chem

import eta_rxncat.conformers.ts_sampler as sampler
from eta_rxncat.conformers import ConformerOptions, dedup, dedup_with_record, search_ts_samples
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers.generate import PoolMember, _pre_dedup
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.core.selectivity_models import DedupAtomsName
from eta_rxncat.mapping import perceive_bonds

SRC = Path(__file__).resolve().parents[3] / "src" / "eta_rxncat"


def state_of(symbols: list[str], xyz: np.ndarray) -> MolecularState:
    """A neutral state, a doublet when the electron count is odd (the models check parity)."""
    table = Chem.GetPeriodicTable()
    odd = sum(table.GetAtomicNumber(s) for s in symbols) % 2 == 1
    return MolecularState(
        symbols=symbols, coordinates=xyz.tolist(), charge=0, spin_multiplicity=2 if odd else 1
    )


@pytest.fixture
def spy(monkeypatch: pytest.MonkeyPatch) -> dict[str, int]:
    """Count the pairing's comparisons and the pairings built (the sites must reach them)."""
    seen = {"compare": 0, "built": 0}
    real_compare = P.EnsemblePairing.compare
    real_init = P.EnsemblePairing.__init__

    def compare(self: P.EnsemblePairing, *args: object, **kw: object) -> P.Comparison:
        seen["compare"] += 1
        return real_compare(self, *args, **kw)  # type: ignore[arg-type]

    def init(self: P.EnsemblePairing, *args: object, **kw: object) -> None:
        seen["built"] += 1
        real_init(self, *args, **kw)  # type: ignore[arg-type]

    monkeypatch.setattr(P.EnsemblePairing, "compare", compare)
    monkeypatch.setattr(P.EnsemblePairing, "__init__", init)
    return seen


def sample(
    monkeypatch: pytest.MonkeyPatch,
    symbols: list[str],
    bonds: list[tuple[int, int]],
    seed_xyz: np.ndarray,
    starts: list[np.ndarray],
    frozen: list[int],
    refuse: str | None = None,
) -> sampler.TSSampling:
    """Run the sampler's CREST path over ``starts`` placed on ``seed_xyz`` (face stubbed)."""
    monkeypatch.setattr(sampler, "forming_bond_configuration", lambda *a, **k: ())
    return search_ts_samples(
        state_of(symbols, seed_xyz),
        frozen,
        (bonds[0],),  # a real bond: the reference graph is the bonds united with it
        bonds,
        TSEnsembleOptions(sampler="crest"),
        crest_block=[s.tolist() for s in starts],
        crest_check=lambda state: refuse,  # type: ignore[arg-type,return-value]
    )


def alkanol() -> tuple[Mol, np.ndarray, np.ndarray, int, list[int]]:
    """The 213-atom alkanol of slice 08, its OH rotamer, the OH hydrogen, three frozen carbons."""
    mol, xyz, rotamer, h = oh_rotamer_pair()
    carbons = [i for i, s in enumerate(mol.symbols) if s == "C"][:3]
    return mol, xyz, rotamer, h, carbons


# --- the constants ---------------------------------------------------------------------------


def test_the_named_constants_are_pinned() -> None:
    """D and its lower end are TJ's and slice 11's numbers; one name each, no per-site literal."""
    assert P.DISPLACEMENT_MAX_ANGSTROM == 0.781  # TJ Q-D6 A, kept by b'
    assert P.DISPLACEMENT_SAME_END_ANGSTROM == 0.507  # CPA TS-1-major, under the rotor rule
    assert P.GUARD_HEAVY_SPREAD_ANGSTROM == 0.3063 and P.GUARD_H_SPREAD_ANGSTROM == 0.2487
    assert P.DEDUP_RULE == 2
    sites = [
        "conformers/ts_sampler.py",
        "conformers/dedup.py",
        "conformers/generate.py",
        "orchestrator/ts_ensemble.py",
        "orchestrator/refine.py",
        "orchestrator/species.py",
    ]
    literal = re.compile(r"\b0\.781\b|\b0\.507\b|\b0\.3063\b|\b0\.2487\b")
    for site in sites:
        assert not literal.search((SRC / site).read_text()), site


def test_a_merge_is_in_gap_only_above_the_lower_end() -> None:
    """``in_gap`` is a merge whose displacement passes 0.507; the margin is D minus it."""
    mol, xyz, _, _, carbons = alkanol()
    pairing = P.EnsemblePairing.build(mol.symbols, mol.bonds, [xyz, xyz.copy()])
    assert pairing is not None
    same = pairing.compare(xyz, xyz, 0.125, "lt")
    assert same.same and not same.in_gap
    assert same.displacement_margin == pytest.approx(P.DISPLACEMENT_MAX_ANGSTROM)
    far = P.PairResult(0.01, 0.6, 3, (), "identity", 1, False)
    assert P.same_structure(far, 0.125, P.DISPLACEMENT_MAX_ANGSTROM)
    assert far.max_displacement > P.DISPLACEMENT_SAME_END_ANGSTROM  # the in_gap condition


# --- site 1: the sampler's pre-dedup ---------------------------------------------------------


def test_an_oh_rotamer_is_kept_apart_at_a_sampled_ts_site(monkeypatch: pytest.MonkeyPatch) -> None:
    """RMSD 0.113 A is under 0.125 A, but the H moves 1.625 A: not one structure (D = 0.781).

    Mutation: the displacement check dropped at the site (D infinite) merges it.
    """
    mol, xyz, rotamer, h, frozen = alkanol()
    found = sample(monkeypatch, mol.symbols, mol.bonds, xyz, [rotamer], frozen)
    assert [s.source for s in found.samples] == ["crest:0"]
    assert found.dedup is not None and found.dedup.merges == []
    assert found.dedup.pairing.pairs_compared == 1


def test_a_methyl_rotamer_merges_at_a_sampled_ts_site(monkeypatch: pytest.MonkeyPatch) -> None:
    """A free CH3 turned 60 deg is the same conformer; its H are recorded as left out."""
    mol, xyz, _, _, frozen = alkanol()
    centre = next(
        i
        for i, s in enumerate(mol.symbols)
        if s == "C"
        and sorted(mol.symbols[j] for j in neighbours(mol.bonds, i)) == ["C", "H", "H", "H"]
    )
    hydrogens = [j for j in neighbours(mol.bonds, centre) if mol.symbols[j] == "H"]
    anchor = next(j for j in neighbours(mol.bonds, centre) if mol.symbols[j] == "C")
    turned = turn_group(xyz, hydrogens, anchor, centre, 60.0)
    found = sample(monkeypatch, mol.symbols, mol.bonds, xyz, [turned], frozen)
    assert found.samples == ()  # dropped as the seed's duplicate
    assert found.dedup is not None
    (merge,) = found.dedup.merges
    assert (merge.kept, merge.merged) == ("seed", "crest:0")
    assert merge.max_displacement_angstrom == pytest.approx(0.0, abs=1e-6)
    assert merge.displacement_margin_angstrom == pytest.approx(P.DISPLACEMENT_MAX_ANGSTROM)
    assert not merge.in_gap_bool
    assert set(hydrogens) <= set(found.dedup.pairing.free_rotor_hydrogens)


def test_an_agostic_pair_stays_apart_at_a_sampled_ts_site(monkeypatch: pytest.MonkeyPatch) -> None:
    """The agostic H opened 1.026 A is not a free rotor's H: its contact refuses the rotor."""
    case = agostic_in_frame()
    frozen = sorted(case.frame)[:3]
    # the frame's Ar atoms bond nothing, which a real graph never has (slice 10 made them singletons
    # by hand); a chain through them keeps the classes small
    ordered = sorted(case.frame)
    bonds = [*case.bonds, *zip(ordered, ordered[1:], strict=False)]
    found = sample(monkeypatch, case.symbols, bonds, case.reference, [case.other], frozen)
    assert [s.source for s in found.samples] == ["crest:0"]
    assert found.dedup is not None and found.dedup.merges == []
    assert [r.reason for r in found.dedup.pairing.refused_rotors] == ["contact"]
    assert found.dedup.pairing.free_rotor_hydrogens == []


def test_the_sampler_records_nothing_when_nothing_is_compared(
    monkeypatch: pytest.MonkeyPatch, spy: dict[str, int]
) -> None:
    """Count first: no candidate means no pairing, no guard and no record."""
    mol, xyz, _, _, frozen = alkanol()
    found = sample(monkeypatch, mol.symbols, mol.bonds, xyz, [xyz], frozen, refuse="clash")
    assert found.samples == () and found.dedup is None and found.crest_excluded_clash == 1
    assert spy == {"compare": 0, "built": 0}


def test_the_sampler_no_longer_has_a_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    """ADR-0098: ``max_automorphisms`` does not reach the pre-dedup, so no cap is ever raised."""
    mol, xyz, rotamer, _, frozen = alkanol()
    monkeypatch.setattr(sampler, "forming_bond_configuration", lambda *a, **k: ())
    found = search_ts_samples(
        state_of(mol.symbols, xyz),
        frozen,
        (mol.bonds[0],),
        mol.bonds,
        TSEnsembleOptions(sampler="crest", max_automorphisms=1),
        crest_block=[rotamer.tolist()],
        crest_check=lambda state: None,
    )
    assert found.dedup is not None and found.dedup_atoms is None
    assert found.rmsd_heavy_atom_only is None


def test_the_reference_graph_is_the_bonds_with_the_forming_pairs() -> None:
    """Decision 1: ``reference_graph`` unites them, sorted and normalised."""
    assert sampler.reference_graph([(2, 1), (0, 3)], [(4, 1), (1, 2)]) == [(0, 3), (1, 2), (1, 4)]


# --- site 4: conformers.dedup -----------------------------------------------------------------


def int4atrans() -> tuple[list[str], list[tuple[int, int]], np.ndarray]:
    """The shipped Ru structure: Ru0-H79 is 2.215 A, near the perceiver's cutoff."""
    symbols, xyz = read_xyz(INT4ATRANS)
    symbols = [s.capitalize() for s in symbols]
    bonds = perceive_bonds(state_of(symbols, xyz))
    return symbols, bonds, xyz


def test_one_state_passes_unchanged_and_builds_nothing(
    monkeypatch: pytest.MonkeyPatch, spy: dict[str, int]
) -> None:
    """A one-state metal species with a near-cutoff contact is returned as it is (count first).

    Mutation: the guard built before the count check evaluates it here.
    """
    symbols, bonds, xyz = int4atrans()
    guarded: list[int] = []
    real = P.ensemble_guard
    monkeypatch.setattr(P, "ensemble_guard", lambda *a, **k: guarded.append(1) or real(*a, **k))
    state = state_of(symbols, xyz)
    result, record = dedup_with_record([state], [-1.0], ConformerOptions(), smiles="", bonds=bonds)
    assert [(k.index, k.source_ids) for k in result] == [(0, (0,))]
    assert record is None and guarded == [] and spy == {"compare": 0, "built": 0}
    assert dedup([state], [-1.0], ConformerOptions(), smiles="", bonds=bonds) == result


def test_two_identical_metal_states_merge_with_a_record(spy: dict[str, int]) -> None:
    """Two copies (one rigidly moved) are one conformer; the record names the pairing's work."""
    symbols, bonds, xyz = int4atrans()
    moved = xyz @ np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]) + 3.0
    states = [state_of(symbols, xyz), state_of(symbols, moved)]

    kept, record = dedup_with_record(
        states, [-1.0, -0.99], ConformerOptions(), smiles="", bonds=bonds
    )
    assert [(k.index, k.source_ids) for k in kept] == [(0, (0, 1))]
    assert record is not None and spy["compare"] == 1
    (merge,) = record.merges
    assert (merge.kept, merge.merged) == ("0", "1")
    assert merge.max_displacement_angstrom == pytest.approx(0.0, abs=1e-6)
    assert record.pairing.displacement_max_angstrom == P.DISPLACEMENT_MAX_ANGSTROM
    assert record.pairing.guard_B_angstrom == P.GUARD_HEAVY_SPREAD_ANGSTROM
    assert 79 not in record.pairing.uncertain_atoms  # the near-cutoff Ru-H stays a non-bond


def test_include_h_in_rmsd_false_is_inert_and_recorded() -> None:
    """The option is accepted, changes nothing, and is recorded when false (decision 4)."""
    symbols, bonds, xyz = int4atrans()

    states = [state_of(symbols, xyz), state_of(symbols, xyz + 1.0)]
    on, rec_on = dedup_with_record(states, [-1.0, -0.9], ConformerOptions(), smiles="", bonds=bonds)
    off, rec_off = dedup_with_record(
        states, [-1.0, -0.9], ConformerOptions(include_h_in_rmsd=False), smiles="", bonds=bonds
    )
    assert on == off
    assert rec_on is not None and rec_on.pairing.include_h_in_rmsd_false_bool is None
    assert rec_off is not None and rec_off.pairing.include_h_in_rmsd_false_bool is True


# --- site 5: the pool pre-dedup ---------------------------------------------------------------


def pool(origin: str, *xyzs: np.ndarray, symbols: list[str]) -> list[PoolMember]:
    """Pool members, the first ``origin``, ids in order."""
    return [PoolMember(i, origin, state_of(symbols, x)) for i, x in enumerate(xyzs)]  # type: ignore[arg-type]


def test_the_pool_pre_dedup_keeps_an_oh_rotamer_and_drops_a_rigid_copy(spy: dict[str, int]) -> None:
    """Site 5 decides with the pairing: a moved copy goes, an OH rotamer stays; a seed stays."""
    mol, xyz, rotamer, _, _ = alkanol()
    copy = xyz @ np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]) + 5.0
    members = pool("openconf", xyz, copy, rotamer, symbols=mol.symbols)
    survivors, record = _pre_dedup(members, mol.bonds, ConformerOptions())
    assert survivors == (0, 2)
    assert record is not None and [(m.kept, m.merged) for m in record.merges] == [("0", "1")]
    assert spy["compare"] >= 2
    seeded = [members[0], PoolMember(9, "seed", members[1].state)]
    assert _pre_dedup(seeded, mol.bonds, ConformerOptions())[0] == (0, 9)  # a seed is never removed


def test_the_pool_pre_dedup_builds_nothing_for_one_member(spy: dict[str, int]) -> None:
    """Count first: one member (a seeds-only pool of one) builds no pairing and no record."""
    mol, xyz, _, _, _ = alkanol()
    survivors, record = _pre_dedup(
        pool("seed", xyz, symbols=mol.symbols), mol.bonds, ConformerOptions()
    )
    assert survivors == (0,) and record is None and spy == {"compare": 0, "built": 0}


# --- every site decides with the pairing ------------------------------------------------------


def test_every_site_decides_with_the_pairing(
    monkeypatch: pytest.MonkeyPatch, spy: dict[str, int]
) -> None:
    """Sites 1, 4 and 5 each reach ``EnsemblePairing.compare``; none builds an automorphism table.

    Mutation: a site left on ``min_rmsds`` never reaches the spy.
    """
    from eta_rxncat.conformers import _rmsd

    def no_table(*a: object, **k: object) -> None:
        raise AssertionError("a dedup site asked for an automorphism table")

    for name in ("_table", "permutations_atoms_basis", "permutations_and_atoms", "min_rmsds"):
        monkeypatch.setattr(_rmsd, name, no_table)
    mol, xyz, rotamer, _, frozen = alkanol()
    sample(monkeypatch, mol.symbols, mol.bonds, xyz, [rotamer], frozen)
    after_sampler = spy["compare"]
    assert after_sampler >= 1
    dedup_with_record(
        [state_of(mol.symbols, xyz), state_of(mol.symbols, rotamer)],
        [-1.0, -0.9],
        ConformerOptions(),
        smiles="",
        bonds=mol.bonds,
    )
    after_species = spy["compare"]
    assert after_species > after_sampler
    _pre_dedup(pool("openconf", xyz, rotamer, symbols=mol.symbols), mol.bonds, ConformerOptions())
    assert spy["compare"] > after_species


# --- the removal ------------------------------------------------------------------------------


def test_the_heavy_only_fallback_is_gone() -> None:
    """ADR-0096's branch and parameter are deleted; the two remaining bases stay."""
    import inspect

    from eta_rxncat.conformers import _rmsd

    assert "heavy_fallback" not in inspect.signature(_rmsd.permutations_atoms_basis).parameters
    assert "heavy_fallback" not in inspect.signature(_rmsd.permutations_and_atoms).parameters
    assert "heavy_only_fallback" not in _rmsd.DedupBasis.__args__
    assert set(_rmsd.DedupBasis.__args__) == {"all_atoms", "heavy_only_metal"}
    assert "table_fell_back" not in (SRC / "orchestrator" / "ts_ensemble.py").read_text()


def test_old_records_keep_their_values_and_the_name_pairing_is_added() -> None:
    """``DedupAtomsName`` keeps ``heavy_only_*`` for old records and gains ``pairing``."""
    assert set(DedupAtomsName.__args__) == {"heavy_only_metal", "heavy_only_fallback", "pairing"}
