"""``PairingError`` at the TS ensemble and the refinement; the species' mirror record (ADR-0104).

Slice OPR.0.10.5.4 (red team M-4; TJ Q-D3, 12-04; TJ page 4A, 12-10). Sites 2
(``orchestrator/ts_ensemble.py``) and 3 (``orchestrator/refine.py``) of T4; T5 and T6 through
``run_species``; the run record's ``mirror_method`` and ``mirror_outcome``. The conformer sites
and the mirror functions are in ``tests/unit/conformers/test_mirror_pairing.py``.

Mutations: the ``compare`` catch dropped (``PairingError`` escapes) or a refusal flipped to
``same = True`` (the copies merge) fails every ``test_t4_*`` here.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import test_ts_ensemble as surface
from orchestrator_helpers import uff_recipe
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolTransforms
from test_dedup_sites_ts import refine_results
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

import eta_rxncat.conformers.degeneracy as degeneracy
import eta_rxncat.orchestrator.species as species_module
from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers._rmsd import smiles_graph
from eta_rxncat.core import MolecularState, TSEnsembleOptions
from eta_rxncat.core.run_plan_models import SpeciesConformerRecord
from eta_rxncat.orchestrator import run_species
from eta_rxncat.orchestrator.refine import _merge_shapes
from eta_rxncat.orchestrator.scheduler import _conformer_record
from eta_rxncat.orchestrator.species import SpeciesSpec
from eta_rxncat.store import ArtifactStore

__all__ = ["idle_host", "surface", "tag_engine"]


@pytest.fixture
def refuse_pairs(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every pairing of two structures raise ``PairingError`` (a malformed geometry)."""

    def refuse(self: P.RotorFreeGraph, *a: object, **k: object) -> P.PairResult:
        raise P.PairingError("forced by the test")

    monkeypatch.setattr(P.RotorFreeGraph, "pair", refuse)


# --- T4, site 2: the TS ensemble ---------------------------------------------------------------


def test_t4_site_2_the_ensemble_keeps_every_member_on_a_refusal(
    tmp_path: Path, refuse_pairs: None
) -> None:
    """The run continues: no merge, every searched member kept, each refusal counted.

    Without a refusal the re-converged copies merge into ``[0, 4]``
    (``test_dedup_sites_ts.test_the_ensemble_decides_with_the_pairing``).
    """
    run, relax = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    result = run.ensemble
    assert result.failed_reason is None and relax.calls > 0
    assert result.merges == []
    assert [m.index for m in result.members] == list(range(relax.calls + 1))
    assert result.dedup_pairing is not None and result.dedup_pairing.pairs_refused > 0
    assert result.dedup_pairing.pairs_compared == 0
    assert all(np.isfinite(m.rmsd_to_seed_angstrom) for m in result.members)
    assert result.sampler_dedup is not None and result.sampler_dedup.pairing.pairs_refused > 0


# --- T4, site 3: the refinement ----------------------------------------------------------------


def test_t4_site_3_the_refinement_keeps_every_member_on_a_refusal(refuse_pairs: None) -> None:
    """A rigid copy (merged without a refusal) is kept; the three pairs are counted as refused."""
    source = SimpleNamespace(options=TSEnsembleOptions())
    members, merges, flagged, pairing = _merge_shapes(
        source,  # type: ignore[arg-type]
        refine_results(surface.SEED_XYZ.copy()),  # type: ignore[arg-type]
        surface.BONDS,
        surface.FORMING,
    )
    assert [m.index for m in members] == [0, 1, 2] and merges == [] and flagged == []
    assert pairing is not None
    record = pairing.record()
    assert (record.pairs_refused, record.pairs_compared) == (3, 0)


# --- the species: T5, T6 and the record --------------------------------------------------------


def gauche_seed() -> MolecularState:
    """Gauche butane (chiral, C2), MMFF94-relaxed, as the only seed."""
    mol = Chem.AddHs(Chem.MolFromSmiles("CCCC"))
    assert AllChem.EmbedMolecule(mol, randomSeed=42) == 0
    rdMolTransforms.SetDihedralDeg(mol.GetConformer(), 0, 1, 2, 3, 65.0)
    AllChem.MMFFOptimizeMolecule(mol)
    return MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=mol.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def gauche_species(bonds: tuple[tuple[int, int], ...] | None = None) -> SpeciesSpec:
    """Seeds-only gauche butane, a SMILES species or (with ``bonds``) a ``perceived_graph`` one."""
    return SpeciesSpec(
        "n_butane",
        "CCCC",
        0,
        1,
        ConformerOptions(seeds_only_bool=True),
        seed_geometries=(gauche_seed(),),
        bonds=bonds,
    )


def test_a_graph_achiral_smiles_species_names_the_pairing(tmp_path: Path) -> None:
    """The chiral gauche has g = 2; the result names the mirror method and no refusal."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(gauche_species(), uff_recipe(), store)
    assert [r.degeneracy for r in result.ensemble.records] == [2]
    assert (result.mirror_method, result.mirror_outcome) == ("pairing", None)


def test_t5_a_refused_mirror_pairing_gives_g_1_and_the_outcome(
    tmp_path: Path, refuse_pairs: None
) -> None:
    """The same species with the pairing refused: g = 1 and ``mirror_pairing_refused``."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(gauche_species(), uff_recipe(), store)
    assert [r.degeneracy for r in result.ensemble.records] == [1]
    assert (result.mirror_method, result.mirror_outcome) == ("pairing", "mirror_pairing_refused")


def test_t6_a_perceived_graph_species_stays_g_1_with_no_mirror_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``perceived_graph``: g = 1, no mirror enumeration, nothing named (a known limit)."""
    calls: list[str] = []
    for name in ("degeneracy_check", "mirror_partners"):
        real = getattr(species_module, name)

        def spy(*a: Any, _real: Any = real, _name: str = name, **k: Any) -> Any:
            calls.append(_name)
            return _real(*a, **k)

        monkeypatch.setattr(species_module, name, spy)
    bonds = smiles_graph("CCCC")[1]
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(gauche_species(bonds), uff_recipe(), store)
    assert [r.degeneracy for r in result.ensemble.records] == [1]
    assert (result.mirror_method, result.mirror_outcome) == (None, None)
    assert calls == []


def test_a_graph_chiral_smiles_species_names_nothing(tmp_path: Path) -> None:
    """A stereocentre: g is 1 by ``graph_achiral`` with no geometric check, so nothing is named."""
    assert not degeneracy.graph_achiral("C[C@H](O)CC")
    mol = Chem.AddHs(Chem.MolFromSmiles("C[C@H](O)CC"))
    assert AllChem.EmbedMolecule(mol, randomSeed=42) == 0
    seed = MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=mol.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )
    spec = SpeciesSpec(
        "butanol",
        "C[C@H](O)CC",
        0,
        1,
        ConformerOptions(seeds_only_bool=True),
        seed_geometries=(seed,),
    )
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(spec, uff_recipe(), store)
    assert (result.mirror_method, result.mirror_outcome) == (None, None)


def conformer_record(**mirror: Any) -> SpeciesConformerRecord:
    """The scheduler's record of a one-member species result carrying ``mirror``."""
    member = SimpleNamespace(
        state=SimpleNamespace(symbols=["C", "H"]),
        thermo=SimpleNamespace(gibbs_free_energy_hartree=-1.0, sigma_provisional_reason=None),
        source_ids=[0],
        degeneracy=1,
    )
    result = SimpleNamespace(
        ensemble=SimpleNamespace(
            records=[member],
            boltzmann_weights=[1.0],
            lowest_index=0,
            temperature_k=298.15,
            ensemble_gibbs_hartree=-1.0,
        ),
        frequency_keys={},
        dropped=(),
        sampler_used="etkdg",
        sampler_fallback_reason=None,
        torsion_supplement=None,
        torsion_supplement_sha256=None,
        pool_dedup=None,
        dedup_run=None,
        dedup_after_push_run=None,
        mirror_method=None,
        mirror_outcome=None,
    )
    for name, value in mirror.items():
        setattr(result, name, value)
    work = SimpleNamespace(node_id="R", level_id="low")
    return _conformer_record(work, "t1", 0, result)  # type: ignore[arg-type]


def test_the_record_omits_both_mirror_fields_while_none() -> None:
    """A record without them keeps its bytes (every released record and every non-SMILES one)."""
    dumped = conformer_record().model_dump(mode="json")
    assert "mirror_method" not in dumped and "mirror_outcome" not in dumped


def test_the_record_carries_the_method_and_the_outcome() -> None:
    """The scheduler copies both from the species result; a dump round-trips them."""
    record = conformer_record(mirror_method="pairing", mirror_outcome="mirror_pairing_refused")
    dumped = record.model_dump(mode="json")
    assert dumped["mirror_method"] == "pairing"
    assert dumped["mirror_outcome"] == "mirror_pairing_refused"
    assert SpeciesConformerRecord.model_validate(dumped) == record
