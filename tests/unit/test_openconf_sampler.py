"""The openconf adapter and the metal-molecule builder (v0.10.0, slice 01; R1a-R1d, C-1).

These tests run in both uv.lock numpy forks (2.4.6 with the extras, 2.5.5 without), so every
pinned count here holds in both (R1b).
"""

import hashlib
import random
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest
from openconf import OpenConfRuntimeError
from rdkit import Chem
from rdkit.Chem import AllChem

from eta_rxncat.conformers import ConformerInputError, openconf_sampler
from eta_rxncat.conformers.openconf_sampler import (
    OpenconfError,
    OpenconfSearch,
    OpenconfSettings,
    build_openconf_mol,
    search_from_pose,
    search_minimum,
)
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping.report import perceive_bonds

CU_TS = Path(__file__).resolve().parents[1] / "e2e" / "data" / "openconf_cu"
CU_TS_SHA256 = "09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604"
DIENE = "C=C(/C=C/OC)OC"
"""Tier 1's diene."""


def organic(smiles: str) -> Chem.Mol:
    """Return an all-atom, ``NoImplicit`` molecule without coordinates."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    for atom in mol.GetAtoms():
        atom.SetNoImplicit(True)
    return mol


def embedded(smiles: str) -> tuple[MolecularState, list[tuple[int, int]]]:
    """Return an embedded geometry of ``smiles`` in its charge state, with its perceived bonds."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(mol, randomSeed=7) == 0
    charge = Chem.GetFormalCharge(mol)
    electrons = sum(a.GetAtomicNum() for a in mol.GetAtoms()) - charge
    state = MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=mol.GetConformer().GetPositions().tolist(),
        charge=charge,
        spin_multiplicity=1 + electrons % 2,
    )
    return state, perceive_bonds(state)


def read_xyz(path: Path) -> MolecularState:
    """Read the Cu TS file."""
    lines = path.read_text().splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0])]]
    return MolecularState(
        symbols=[r[0] for r in rows],
        coordinates=[[float(v) for v in r[1:4]] for r in rows],
        charge=0,
        spin_multiplicity=1,
    )


def pairs(mol: Chem.Mol) -> set[tuple[int, int]]:
    """Return the bonds of ``mol`` as sorted atom pairs."""
    return {
        (min(b.GetBeginAtomIdx(), b.GetEndAtomIdx()), max(b.GetBeginAtomIdx(), b.GetEndAtomIdx()))
        for b in mol.GetBonds()
    }


def coordinate_bytes(search: OpenconfSearch) -> list[tuple[bytes, float | None]]:
    """Return what must be equal between two identical searches."""
    return [(c.coordinates.tobytes(), c.ff_energy_kcal_mol) for c in search.conformers]


def settings(**changes: object) -> OpenconfSettings:
    """Return the ``ensemble`` preset at seed 42, with ``changes``."""
    values: dict[str, object] = {"preset": "ensemble", "random_seed": 42, **changes}
    return OpenconfSettings(**values)  # type: ignore[arg-type]


def test_two_calls_are_byte_equal_and_in_the_input_atom_order() -> None:
    """Determinism (H-3): the same call twice gives the same bytes; the input is not modified."""
    mol = organic(DIENE)
    first = search_minimum(mol, settings())
    second = search_minimum(mol, settings())
    assert first.conformers
    assert coordinate_bytes(first) == coordinate_bytes(second)
    assert first.generated_before_truncation == second.generated_before_truncation
    for conformer in first.conformers:
        for i, j in pairs(mol):
            length = np.linalg.norm(conformer.coordinates[i] - conformer.coordinates[j])
            assert 0.7 < length < 1.7
    assert mol.GetNumConformers() == 0


def test_the_global_rng_states_are_unchanged() -> None:
    """The adapter restores ``random`` and ``numpy.random``, which openconf seeds (H-3)."""
    random.seed(1234)
    np.random.seed(1234)
    python_state = random.getstate()
    numpy_state = np.random.get_state()
    search_minimum(organic(DIENE), settings(max_out=2))
    assert random.getstate() == python_state
    after = np.random.get_state()
    assert after[0] == numpy_state[0]
    assert np.array_equal(after[1], numpy_state[1])
    assert after[2:] == numpy_state[2:]


def test_the_rng_states_are_restored_when_openconf_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """The restore is in a ``finally``, and an openconf error becomes its closed code."""

    def fail(*args: object, **kwargs: object) -> None:
        random.seed(0)
        np.random.seed(0)
        raise OpenConfRuntimeError("forced")

    monkeypatch.setattr(openconf_sampler, "generate_conformers", fail)
    python_state = random.getstate()
    numpy_state = np.random.get_state()
    with pytest.raises(OpenconfError) as caught:
        search_minimum(organic(DIENE), settings())
    assert caught.value.code == "openconf_error:OpenConfRuntimeError"
    assert random.getstate() == python_state
    assert np.array_equal(np.random.get_state()[1], numpy_state[1])


@pytest.mark.parametrize("seed", [0, -1])
def test_seed_zero_is_refused(seed: int) -> None:
    """Seeds below 1 are refused, because openconf treats seed 0 as unseeded."""
    with pytest.raises(OpenconfError) as caught:
        settings(random_seed=seed)
    assert caught.value.code == "openconf_seed_not_positive"


def test_max_out_above_the_pool_is_refused() -> None:
    """An explicit ``pool_max`` below ``max_out`` is refused (M-4)."""
    with pytest.raises(OpenconfError) as caught:
        settings(max_out=11, pool_max=10)
    assert caught.value.code == "openconf_max_out_exceeds_pool"


def test_the_settings_fill_openconfs_configuration() -> None:
    """Unset values are the preset's; ``pool_max`` grows with ``max_out``; one thread."""
    default = settings().config()
    assert (default.max_out, default.pool_max, default.num_threads) == (50, 500, 1)
    assert default.random_seed == 42
    wide = settings(max_out=800, n_steps=7, energy_window_kcal_mol=33.0).config()
    assert (wide.max_out, wide.pool_max, wide.n_steps) == (800, 800, 7)
    assert wide.energy_window_kcal == 33.0
    assert settings(max_out=5, pool_max=9).config().pool_max == 9


def test_generated_before_truncation_counts_the_pool_before_the_cut() -> None:
    """The count does not depend on ``max_out`` (M-2)."""
    mol = organic(DIENE)
    whole = search_minimum(mol, settings())
    cut = search_minimum(mol, settings(max_out=2))
    assert len(cut.conformers) <= 2 < cut.generated_before_truncation
    assert cut.generated_before_truncation == whole.generated_before_truncation
    assert len(whole.conformers) <= whole.generated_before_truncation


@pytest.mark.parametrize("flag", ["implicit", "no_implicit_unset"])
def test_a_mol_without_noimplicit_everywhere_is_refused(flag: str) -> None:
    """The input contract (L-5): every hydrogen an atom, ``NoImplicit`` on every atom."""
    if flag == "implicit":
        mol = Chem.MolFromSmiles("CCO")
    else:
        mol = organic("CCO")
        mol.GetAtomWithIdx(0).SetNoImplicit(False)
    with pytest.raises(ConformerInputError, match="NoImplicit"):
        search_minimum(mol, settings())


def test_a_pose_search_needs_a_conformer_and_valid_frozen_atoms() -> None:
    """A pose search is refused without a pose or with a frozen atom outside the molecule."""
    mol = organic("CCO")
    with pytest.raises(ConformerInputError, match="needs a conformer"):
        search_from_pose(mol, [0], settings())
    assert AllChem.EmbedMolecule(mol, randomSeed=7) == 0
    with pytest.raises(ConformerInputError, match="outside"):
        search_from_pose(mol, [mol.GetNumAtoms()], settings())


def test_another_openconf_version_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    """The version guard: only the pinned openconf runs."""
    monkeypatch.setattr(openconf_sampler.importlib.metadata, "version", lambda name: "0.0.22")
    with pytest.raises(OpenconfError) as caught:
        search_minimum(organic("CCO"), settings())
    assert caught.value.code == "openconf_version_mismatch"


def test_a_mol_that_does_not_sanitize_has_its_code() -> None:
    """A pentavalent carbon is ``openconf_sanitize_failed``."""
    mol = Chem.RWMol()
    for symbol in ["C", "H", "H", "H", "H", "H"]:
        atom = Chem.Atom(symbol)
        atom.SetNoImplicit(True)
        mol.AddAtom(atom)
    for hydrogen in range(1, 6):
        mol.AddBond(0, hydrogen, Chem.BondType.SINGLE)
    with pytest.raises(OpenconfError) as caught:
        search_minimum(mol.GetMol(), settings())
    assert caught.value.code == "openconf_sanitize_failed"


class _Ensemble:
    """A stand-in openconf result."""

    def __init__(self, mol: Chem.Mol, n_conformers: int) -> None:
        self.mol = mol
        self.n_conformers = n_conformers
        self.records: list[object] = []


@pytest.mark.parametrize(
    ("result", "code"),
    [
        (_Ensemble(organic("CCO"), 0), "openconf_no_conformers"),
        (
            _Ensemble(Chem.RenumberAtoms(organic("CCO"), [2, 1, 0, 3, 4, 5, 6, 7, 8]), 1),
            "openconf_atom_order_changed",
        ),
    ],
    ids=["empty", "renumbered"],
)
def test_a_bad_openconf_result_has_its_code(
    monkeypatch: pytest.MonkeyPatch, result: _Ensemble, code: str
) -> None:
    """An empty ensemble and a changed atom order are closed failures."""
    monkeypatch.setattr(openconf_sampler, "generate_conformers", lambda *a, **k: result)
    with pytest.raises(OpenconfError) as caught:
        search_minimum(organic("CCO"), settings())
    assert caught.value.code == code


def test_organic_bond_orders_come_from_the_geometry() -> None:
    """Acrolein's two double bonds are determined, and every atom is ``NoImplicit``."""
    state, bonds = embedded("C=CC=O")
    mol = build_openconf_mol(state, bonds)
    assert pairs(mol) == set(bonds)
    orders = sorted(b.GetBondTypeAsDouble() for b in mol.GetBonds())
    assert orders.count(2.0) == 2
    assert all(a.GetNoImplicit() for a in mol.GetAtoms())


@pytest.mark.parametrize("smiles", ["[Cu]<-[C-]#[O+]", "[Cu]<-n1ccccc1", "[Cu]Cl"])
def test_a_metal_complex_keeps_the_connectivity_and_every_atom(smiles: str) -> None:
    """Per-ligand bond orders never change the atoms, the bonds or the geometry (C-1)."""
    state, bonds = embedded(smiles)
    mol = build_openconf_mol(state, bonds)
    assert [a.GetSymbol() for a in mol.GetAtoms()] == state.symbols
    assert pairs(mol) == set(bonds)
    assert np.array_equal(mol.GetConformer().GetPositions(), np.array(state.coordinates))


@pytest.mark.parametrize(
    "smiles",
    ["[Cu]N(C)C", "CC(=O)[O-]"],
    ids=["amido-ligand", "organic-anion"],
)
def test_undeterminable_bond_orders_are_a_closed_failure(smiles: str) -> None:
    """A ligand or organic fragment without bond orders is refused, never guessed."""
    state, bonds = embedded(smiles)
    with pytest.raises(OpenconfError) as caught:
        build_openconf_mol(state, bonds)
    assert caught.value.code == "openconf_ligand_bond_orders_failed"


def test_the_cu_ts_file_is_openconfs_exactly() -> None:
    """The committed file is openconf v0.0.21's, byte for byte (M-9)."""
    digest = hashlib.sha256((CU_TS / "hydrocupration_ts.xyz").read_bytes()).hexdigest()
    assert digest == CU_TS_SHA256


def _out_of_plane(coordinates: np.ndarray, ring: Sequence[int]) -> float:
    """Return the largest distance of a ring atom from the ring's best plane."""
    points = coordinates[list(ring)] - coordinates[list(ring)].mean(axis=0)
    normal = np.linalg.svd(points)[2][-1]
    return float(np.abs(points @ normal).max())


def test_the_cu_ts_donor_bonds_are_dative_and_cu_hydride_is_single() -> None:
    """R10c (T18): closed-shell donors point to Cu; the hydride stays single; no radical on P."""
    state = read_xyz(CU_TS / "hydrocupration_ts.xyz")
    mol = build_openconf_mol(state, perceive_bonds(state))
    copper = state.symbols.index("Cu")
    found = {
        (b.GetBeginAtomIdx(), b.GetEndAtomIdx()): b.GetBondType()
        for b in mol.GetAtomWithIdx(copper).GetBonds()
    }
    assert found == {
        (0, copper): Chem.BondType.DATIVE,
        (1, copper): Chem.BondType.DATIVE,
        (80, copper): Chem.BondType.DATIVE,
        (81, copper): Chem.BondType.DATIVE,
        (copper, 79): Chem.BondType.SINGLE,
    }
    assert [mol.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in (0, 1)] == [0, 0]
    assert [state.symbols[i] for i in (0, 1, 79, 80, 81)] == ["P", "P", "H", "C", "C"]


def test_the_cu_ts_builds_and_searches_with_planar_aryl_rings() -> None:
    """C-1 on the Cu TS: sanitizes, planar aryl rings, frozen Cu shell byte-equal."""
    state = read_xyz(CU_TS / "hydrocupration_ts.xyz")
    bonds = perceive_bonds(state)
    mol = build_openconf_mol(state, bonds)
    assert pairs(mol) == set(bonds)
    Chem.SanitizeMol(Chem.Mol(mol))

    # v0.10.0 R10c: closed-shell donors are dative, so no atom carries a radical
    # (slice 01 pinned one radical on each phosphorus).
    assert not [a.GetIdx() for a in mol.GetAtoms() if a.GetNumRadicalElectrons()]
    rings = [
        ring
        for ring in mol.GetRingInfo().AtomRings()
        if all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in ring)
    ]
    assert len(rings) == 8

    copper = state.symbols.index("Cu")
    shell = sorted({atom for pair in bonds if copper in pair for atom in pair})
    assert [state.symbols[i] for i in shell] == ["P", "P", "Cu", "H", "C", "C"]
    start = np.array(state.coordinates)
    search = search_from_pose(
        mol,
        shell,
        OpenconfSettings(preset="transition_metal", random_seed=42, energy_window_kcal_mol=100.0),
    )
    # v0.10.0 R10c: the dative build gives 10 samples (slice 01 pinned 7 with the radicals).
    assert len(search.conformers) == 10
    assert search.generated_before_truncation == 10
    for conformer in search.conformers:
        assert conformer.coordinates.shape == start.shape
        assert max(_out_of_plane(conformer.coordinates, ring) for ring in rings) < 0.1
        assert conformer.coordinates[shell].tobytes() == start[shell].tobytes()
