"""The mirror check on the pairing and ``PairingError`` caught in ``EnsemblePairing`` (ADR-0104).

Slice OPR.0.10.5.4 (TJ Q-D3, 12-04: "B: move it too"; TJ page 4A, 12-10; red team M-3, M-4). The
TS ensemble and the refinement, and the species record, are in
``tests/unit/orchestrator/test_pairing_refusal_ts.py``. Mutations and the test that catches each:

* the guard put back into the g build -> ``test_t3_a_guard_singleton_geometry_keeps_g_1``;
* the ``compare`` catch dropped -> every ``test_t4_*`` (``PairingError`` escapes);
* a refusal flipped to ``same = True`` -> every ``test_t4_*`` (the two structures merge).

Geometries are RDKit embeddings relaxed with MMFF94 (RDKit's own force field); nothing is read
from a third party.
"""

from collections.abc import Callable
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
from pairing_cases import oh_rotamer_pair
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolTransforms
from test_dedup_sites import int4atrans, pool, sample, state_of

import eta_rxncat.conformers.degeneracy as degeneracy
from eta_rxncat.conformers import ConformerOptions, _rmsd, dedup_with_record
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers._rmsd import smiles_graph
from eta_rxncat.conformers.generate import _pre_dedup
from eta_rxncat.core import MolecularState

OPTIONS = ConformerOptions()
MIRROR = np.array([-1.0, 1.0, 1.0])
P1A_N = "C1=C[C@H]2C[C@@H]1[C@H]1C[C@H]12"
TURN = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])


def relaxed(
    smiles: str, dihedral: tuple[int, int, int, int, float] | None = None
) -> MolecularState:
    """One MMFF94-relaxed embedding (seed 42), optionally with a dihedral set first."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(mol, randomSeed=42) == 0
    AllChem.MMFFOptimizeMolecule(mol)
    if dihedral is not None:
        rdMolTransforms.SetDihedralDeg(mol.GetConformer(), *dihedral)
        AllChem.MMFFOptimizeMolecule(mol)
    return MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=mol.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def anti() -> MolecularState:
    """Anti butane (C2h): its own mirror image."""
    return relaxed("CCCC", (0, 1, 2, 3, 180.0))


def gauche() -> MolecularState:
    """Gauche butane (C2): chiral, its image is the other gauche."""
    return relaxed("CCCC", (0, 1, 2, 3, 65.0))


def mirrored(state: MolecularState) -> MolecularState:
    """The x-inverted image of ``state``."""
    return state.model_copy(
        update={"coordinates": (np.asarray(state.coordinates) * MIRROR).tolist()}
    )


def rec(state: MolecularState, g_hartree: float) -> Any:
    """A record as ``mirror_partners`` reads it: the state and its free energy."""
    return SimpleNamespace(state=state, thermo=SimpleNamespace(gibbs_free_energy_hartree=g_hartree))


@pytest.fixture
def refuse_pairs(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every pairing of two structures raise ``PairingError`` (a malformed geometry)."""

    def refuse(self: P.RotorFreeGraph, *a: object, **k: object) -> P.PairResult:
        raise P.PairingError("forced by the test")

    monkeypatch.setattr(P.RotorFreeGraph, "pair", refuse)


@pytest.fixture
def refuse_builds(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every pairing graph's build raise ``PairingError``."""

    def refuse(*a: object, **k: object) -> P.PairingGraph:
        raise P.PairingError("forced by the test")

    monkeypatch.setattr(P.PairingGraph, "build", refuse)


# --- g on the pairing --------------------------------------------------------------------------


def test_t1_a_chiral_and_an_achiral_conformer_give_g_2_and_g_1() -> None:
    """Butane is graph-achiral: gauche (C2) is chiral, g = 2; anti (C2h) is not, g = 1."""
    assert degeneracy.graph_achiral("CCCC")
    assert degeneracy.degeneracy_check(gauche(), "CCCC", OPTIONS) == (2, False)
    assert degeneracy.degeneracy_check(anti(), "CCCC", OPTIONS) == (1, False)
    assert degeneracy.assign_degeneracy(gauche(), "CCCC", OPTIONS) == 2
    assert degeneracy.conformer_chiral(gauche(), "CCCC", OPTIONS)
    assert not degeneracy.conformer_chiral(anti(), "CCCC", OPTIONS)


def test_a_graph_chiral_molecule_builds_nothing_and_keeps_g_1(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """``graph_achiral`` still decides whether g can be 2: a stereocentre never builds a pairing."""
    built: list[int] = []
    real = P.EnsemblePairing.__init__

    def init(self: P.EnsemblePairing, *a: Any, **k: Any) -> None:
        built.append(1)
        real(self, *a, **k)

    monkeypatch.setattr(P.EnsemblePairing, "__init__", init)
    state = relaxed("C[C@H](O)CC")
    assert degeneracy.degeneracy_check(state, "C[C@H](O)CC", OPTIONS) == (1, False)
    assert built == []


def test_t3_a_guard_singleton_geometry_keeps_g_1() -> None:
    """TJ page 4A: P1a_n (Cs) has a heavy pair near the perceiver cutoff, and g stays 1.

    C2 and C4 sit 2.24 A apart, inside B of their 1.97 A cutoff, so the ensemble guard makes them
    singletons; with them the true mirror automorphism is blocked and g would read 2 (the 22
    replayed changes of PM-D2). The g build has no guard, so g is 1.

    Mutation: the guard put back into the g build (``guard=True``) gives g = 2 here.
    """
    state = relaxed(P1A_N)
    xyz = np.asarray(state.coordinates)
    bonds = list(smiles_graph(P1A_N)[1])
    # the premise: the guard does flag the pair, and with it the pairing calls the image distinct
    flagged = P.ensemble_guard(
        state.symbols,
        [xyz, xyz * MIRROR],
        bonds,
        P.GUARD_HEAVY_SPREAD_ANGSTROM,
        P.GUARD_H_SPREAD_ANGSTROM,
    )
    assert {2, 4} <= flagged.atoms
    guarded = P.EnsemblePairing(state.symbols, bonds, [xyz, xyz * MIRROR])
    assert not guarded.compare(xyz, xyz * MIRROR, OPTIONS.rmsd_dedup_angstrom, "le").same
    assert degeneracy.degeneracy_check(state, P1A_N, OPTIONS) == (1, False)
    assert not degeneracy.conformer_chiral(state, P1A_N, OPTIONS)


def test_the_g_build_skips_the_guard_and_only_it_does() -> None:
    """``guard=False`` leaves the uncertain set empty; the default keeps the guard (every site)."""
    state = relaxed(P1A_N)
    xyz = np.asarray(state.coordinates)
    bonds = list(smiles_graph(P1A_N)[1])
    assert P.EnsemblePairing(state.symbols, bonds, [xyz, xyz], guard=False).uncertain.atoms == set()
    assert {2, 4} <= P.EnsemblePairing(state.symbols, bonds, [xyz, xyz]).uncertain.atoms


# --- partners on the pairing -------------------------------------------------------------------


def test_t2_a_mirror_partner_is_dropped_at_the_lower_g() -> None:
    """The image of a gauche is its partner: the lower-G one stays, whichever comes first."""
    g_plus = gauche()
    g_minus = mirrored(g_plus)
    records = [rec(anti(), -1.0), rec(g_minus, -0.999), rec(g_plus, -0.9995)]
    found = degeneracy.mirror_partners(records, "CCCC", OPTIONS)
    assert found.dropped == [(1, "mirror_partner")] and not found.refused
    assert found.kept == [records[0], records[2]]
    flipped = [rec(anti(), -1.0), rec(g_minus, -0.9995), rec(g_plus, -0.999)]
    assert degeneracy.drop_mirror_partners(flipped, "CCCC", OPTIONS) == (
        [flipped[0], flipped[1]],
        [(2, "mirror_partner")],
    )


def test_partners_build_one_guarded_pairing_and_nothing_for_one_record(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """One pairing per species over every record and image, with the guard; count first."""
    built: list[tuple[int, bool]] = []
    real = P.EnsemblePairing.__init__

    def init(self: P.EnsemblePairing, symbols: Any, bonds: Any, structures: Any, **k: Any) -> None:
        built.append((len(structures), k.get("guard", True)))
        real(self, symbols, bonds, structures, **k)

    monkeypatch.setattr(P.EnsemblePairing, "__init__", init)
    records = [rec(anti(), -1.0), rec(gauche(), -0.9)]
    degeneracy.mirror_partners(records, "CCCC", OPTIONS)
    assert built == [(4, True)]
    built.clear()
    assert degeneracy.mirror_partners(records[:1], "CCCC", OPTIONS).kept == records[:1]
    assert built == []


def test_t7_the_old_table_is_not_called_on_the_mirror_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """No automorphism table, RMSD table or capped order check is reached by either decision."""

    def no_table(*a: object, **k: object) -> None:
        raise AssertionError("the mirror path asked for the automorphism table")

    for name in (
        "_table",
        "_graph",
        "graph_permutations",
        "atom_subset",
        "check_order",
        "molecule_permutations",
        "permutations_and_atoms",
        "permutations_atoms_basis",
        "min_rmsds",
    ):
        monkeypatch.setattr(_rmsd, name, no_table)
        monkeypatch.setattr(degeneracy, name, no_table, raising=False)
    g_plus = gauche()
    assert degeneracy.assign_degeneracy(g_plus, "CCCC", OPTIONS) == 2
    records = [rec(g_plus, -1.0), rec(mirrored(g_plus), -0.9)]
    assert degeneracy.drop_mirror_partners(records, "CCCC", OPTIONS)[1] == [(1, "mirror_partner")]


def test_a_species_past_the_automorphism_cap_is_decided(monkeypatch: pytest.MonkeyPatch) -> None:
    """The cap left the mirror path with the table (ADR-0104): a cap of 1 changes nothing."""
    capped = ConformerOptions(max_automorphisms=1)
    g_plus = gauche()
    assert degeneracy.assign_degeneracy(g_plus, "CCCC", capped) == 2
    records = [rec(g_plus, -1.0), rec(mirrored(g_plus), -0.9)]
    assert degeneracy.drop_mirror_partners(records, "CCCC", capped)[1] == [(1, "mirror_partner")]


def test_an_atom_order_other_than_the_smiles_is_refused() -> None:
    """Both decisions still check the AddHs atom order first."""
    state = gauche()
    swapped = state.model_copy(update={"symbols": list(reversed(state.symbols))})
    with pytest.raises(degeneracy.ConformerInputError):
        degeneracy.assign_degeneracy(swapped, "CCCC", OPTIONS)
    with pytest.raises(degeneracy.ConformerInputError):
        degeneracy.mirror_partners([rec(swapped, -1.0)], "CCCC", OPTIONS)


# --- PairingError at every site (T4) and on the mirror path (T5) -------------------------------


def test_t5_the_mirror_paths_refusal_gives_g_1_and_says_so(refuse_pairs: None) -> None:
    """A refused g pairing is g = 1 (not 2: a refused pair is "not the same", never "chiral")."""
    assert degeneracy.degeneracy_check(gauche(), "CCCC", OPTIONS) == (1, True)
    assert degeneracy.mirror_check(gauche(), "CCCC", OPTIONS) == degeneracy.MirrorCheck(
        chiral=False, refused=True
    )
    assert degeneracy.assign_degeneracy(gauche(), "CCCC", OPTIONS) == 1


def test_t4_site_6_mirror_partners_are_kept_on_a_refusal(refuse_pairs: None) -> None:
    """Partners: a refused pair keeps both records, and the refusal is reported."""
    g_plus = gauche()
    records = [rec(g_plus, -1.0), rec(mirrored(g_plus), -0.9)]
    found = degeneracy.mirror_partners(records, "CCCC", OPTIONS)
    assert found.kept == records and found.dropped == [] and found.refused


def test_t4_site_6_a_refused_build_keeps_everything(refuse_builds: None) -> None:
    """A refused build compares nothing: g = 1, partners kept, both refusals reported."""
    g_plus = gauche()
    assert degeneracy.degeneracy_check(g_plus, "CCCC", OPTIONS) == (1, True)
    records = [rec(g_plus, -1.0), rec(mirrored(g_plus), -0.9)]
    found = degeneracy.mirror_partners(records, "CCCC", OPTIONS)
    assert found.kept == records and found.refused


def test_t4_site_4_the_species_dedup_keeps_both_on_a_refusal(refuse_pairs: None) -> None:
    """``conformers.dedup``: two copies that merge are kept, ``pairs_refused`` = 1."""
    symbols, bonds, xyz = int4atrans()
    states = [state_of(symbols, xyz), state_of(symbols, xyz @ TURN + 3.0)]
    kept, record = dedup_with_record(states, [-1.0, -0.99], OPTIONS, smiles="", bonds=bonds)
    assert [k.index for k in kept] == [0, 1]
    assert record is not None and record.merges == []
    assert (record.pairing.pairs_refused, record.pairing.pairs_compared) == (1, 0)
    assert record.pairing.model_dump()["pairs_refused"] == 1


def test_t4_site_5_the_pool_pre_dedup_keeps_both_on_a_refusal(refuse_pairs: None) -> None:
    """``generate``'s pre-dedup: a rigid copy (merged otherwise) stays."""
    mol, xyz, _, _ = oh_rotamer_pair()
    members = pool("openconf", xyz, xyz @ TURN + 5.0, symbols=mol.symbols)
    survivors, record = _pre_dedup(members, mol.bonds, OPTIONS)
    assert survivors == (0, 1)
    assert record is not None and record.merges == [] and record.pairing.pairs_refused == 1


def test_t4_site_1_the_ts_sampler_keeps_both_on_a_refusal(
    monkeypatch: pytest.MonkeyPatch, refuse_pairs: None
) -> None:
    """The TS sampler's pre-dedup: a rigid copy of the seed (merged otherwise) is sampled."""
    mol, xyz, _, _ = oh_rotamer_pair()
    frozen = [i for i, s in enumerate(mol.symbols) if s == "C"][:3]
    found = sample(monkeypatch, mol.symbols, mol.bonds, xyz, [xyz @ TURN + 2.0], frozen)
    assert [s.source for s in found.samples] == ["crest:0"]
    assert found.dedup is not None and found.dedup.merges == []
    assert found.dedup.pairing.pairs_refused == 1


def test_the_unrefused_sites_merge_the_same_copies(monkeypatch: pytest.MonkeyPatch) -> None:
    """The premise of the T4 site tests: without a refusal each of those copies merges."""
    symbols, bonds, xyz = int4atrans()
    states = [state_of(symbols, xyz), state_of(symbols, xyz @ TURN + 3.0)]
    kept, record = dedup_with_record(states, [-1.0, -0.99], OPTIONS, smiles="", bonds=bonds)
    assert [k.index for k in kept] == [0] and record is not None
    assert "pairs_refused" not in record.pairing.model_dump()
    mol, oxyz, _, _ = oh_rotamer_pair()
    assert _pre_dedup(
        pool("openconf", oxyz, oxyz @ TURN + 5.0, symbols=mol.symbols), mol.bonds, OPTIONS
    )[0] == (0,)
    frozen = [i for i, s in enumerate(mol.symbols) if s == "C"][:3]
    found = sample(monkeypatch, mol.symbols, mol.bonds, oxyz, [oxyz @ TURN + 2.0], frozen)
    assert list(found.samples) == [] and found.dedup is not None and len(found.dedup.merges) == 1


# --- EnsemblePairing's own fail-safe -----------------------------------------------------------


def test_a_refused_compare_is_not_the_same_and_is_counted(refuse_pairs: None) -> None:
    """``same`` false, ``refused`` true, the identity fit reported, nothing counted as compared."""
    state = gauche()
    xyz = np.asarray(state.coordinates)
    pairing = P.EnsemblePairing(state.symbols, list(smiles_graph("CCCC")[1]), [xyz, xyz + 1.0])
    found = pairing.compare(xyz, xyz + 1.0, OPTIONS.rmsd_dedup_angstrom, "le")
    assert (found.same, found.refused, found.in_gap) == (False, True, False)
    assert found.pair.start == "refused" and found.pair.rmsd == pytest.approx(0.0, abs=1e-9)
    assert found.pair.mapping == tuple(range(len(xyz)))
    assert (pairing.pairs_refused, pairing.pairs_compared) == (1, 0)


def test_a_refused_build_compares_nothing_and_records_no_partition(refuse_builds: None) -> None:
    """Every pair of a refused build is refused; the record has 0 classes and counts each pair."""
    state = gauche()
    xyz = np.asarray(state.coordinates)
    pairing = P.EnsemblePairing.build(state.symbols, list(smiles_graph("CCCC")[1]), [xyz, xyz])
    assert pairing is not None and pairing.build_refused
    for _ in range(3):
        assert not pairing.compare(xyz, xyz, OPTIONS.rmsd_dedup_angstrom, "le").same
    record = pairing.record()
    assert (record.n_classes, record.largest_class, record.pairs_refused) == (0, 0, 3)
    assert record.pairs_compared == 0


def test_a_refused_pairs_fit_stays_finite_for_any_input() -> None:
    """The reported fit is finite whatever the coordinates (a caller may record its RMSD)."""
    cases: list[tuple[Callable[[], Any], Callable[[], Any]]] = [
        (lambda: np.zeros((3, 3)), lambda: np.ones((4, 3))),
        (lambda: np.full((3, 3), np.nan), lambda: np.zeros((3, 3))),
        (lambda: np.zeros((0, 3)), lambda: np.zeros((0, 3))),
    ]
    for ref, other in cases:
        result = P._refused_pair(ref(), other())
        assert np.isfinite(result.rmsd) and np.isfinite(result.max_displacement)
        assert result.start == "refused"
