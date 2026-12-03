"""A metal complex binds as ``identity: perceived_graph`` and is searched by openconf (GW-1).

Slice 04, requirement 1 (mission R11; v0.10.3 amendment 1 §3 with a seed and an openconf search).
The species is chlorido(pyridine)copper(I); its energies come from a fake engine, a network of
springs between every atom pair of the seed, so the seed geometry is its minimum.
"""

import csv
import io
from collections.abc import Mapping
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
from rdkit import Chem
from rdkit.Chem import AllChem

import eta_rxncat.orchestrator.scheduler as scheduler_module
from eta_rxncat.conformers import graph_key, match_graph
from eta_rxncat.core import EngineIdentity, MolecularState, RunPlan, SchedulerRun, StageConfig
from eta_rxncat.engines import Engine, OptionSpec, RawResult
from eta_rxncat.engines.base import EngineKeying
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator.reporting import RunPair, csv_text, summarize
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan
from eta_rxncat.orchestrator.scheduler import run_plan
from eta_rxncat.review import export_scheduler_run, write_review_bundle
from eta_rxncat.store import ArtifactStore

SMILES = "[Cu](Cl)<-n1ccccc1"
BOHR = 0.529177210903
SPRING = 0.05  # Eh/Bohr^2


def seed_state() -> MolecularState:
    """An embedded geometry of the complex."""
    mol = Chem.AddHs(Chem.MolFromSmiles(SMILES))
    assert AllChem.EmbedMolecule(mol, randomSeed=11) == 0
    return MolecularState(
        symbols=[a.GetSymbol() for a in mol.GetAtoms()],
        coordinates=np.round(mol.GetConformer().GetPositions(), 4).tolist(),
        charge=0,
        spin_multiplicity=1,
    )


SEED = seed_state()
ORDER = list(range(len(SEED.symbols)))[::-1]


def permuted(state: MolecularState, order: list[int]) -> MolecularState:
    """``state`` with its atoms in ``order``."""
    return state.model_copy(
        update={
            "symbols": [state.symbols[i] for i in order],
            "coordinates": [state.coordinates[i] for i in order],
        }
    )


class SpringEngine(Engine):
    """Springs between all atom pairs at the seed's distances, in the seed's atom order."""

    tag = "xtb_subprocess"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}
    reference: ClassVar[list[list[float]]] = SEED.coordinates

    @property
    def identity(self) -> EngineIdentity:
        """A fixed fake identity."""
        return EngineIdentity(name="xtb_subprocess", version="spring-1")

    @classmethod
    def keying(cls, stage: StageConfig, **runtime: Any) -> EngineKeying:
        """The resolved stage and the fixed fake identity."""
        identity = EngineIdentity(name="xtb_subprocess", version="spring-1")
        return EngineKeying(cls._base_stage(stage, runtime), identity)

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        xyz = np.asarray(state.coordinates, dtype=np.float64) / BOHR
        reference = np.asarray(type(self).reference, dtype=np.float64) / BOHR
        if list(state.symbols) != list(SEED.symbols):
            raise AssertionError(f"unexpected atom order {state.symbols}")
        n = len(xyz)
        energy = -100.0
        gradient = np.zeros((n, 3))
        second = np.zeros((3 * n, 3 * n))
        for i in range(n):
            for j in range(i + 1, n):
                r = xyz[i] - xyz[j]
                d = float(np.linalg.norm(r))
                d0 = float(np.linalg.norm(reference[i] - reference[j]))
                unit = r / d
                energy += 0.5 * SPRING * (d - d0) ** 2
                gradient[i] += SPRING * (d - d0) * unit
                gradient[j] -= SPRING * (d - d0) * unit
                block = SPRING * np.outer(unit, unit)
                for a, b, sign in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
                    second[3 * a : 3 * a + 3, 3 * b : 3 * b + 3] += sign * block
        return RawResult(
            energy_hartree=energy,
            device="cpu",
            forces_hartree_per_bohr=-gradient if forces else None,
            hessian_hartree_per_bohr2=second if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


def factory(stage: StageConfig) -> type[SpringEngine]:
    """Every stage runs on the springs."""
    return SpringEngine


@pytest.fixture(autouse=True)
def stubs(monkeypatch: pytest.MonkeyPatch) -> None:
    """The geomeTRIC minimizer on an idle host."""
    monkeypatch.setattr(scheduler_module, "_minimizer", lambda level: GeometricOptimizer())
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))


def binding(**overrides: Any) -> dict[str, Any]:
    """The species binding of the complex, with ``overrides``."""
    data: dict[str, Any] = {
        "node_id": "M",
        "template_id": "t1",
        "component_index": 0,
        "identity": "perceived_graph",
        "seed_geometries": [SEED.model_dump(mode="json")],
    }
    data.update(overrides)
    return {key: value for key, value in data.items() if value is not None}


def plan(species: Mapping[str, Any], state: MolecularState = SEED, **overrides: Any) -> RunPlan:
    """One reactant node holding the complex."""
    data: dict[str, Any] = {
        "schema_version": 1,
        "graph": {
            "schema_version": 1,
            "name": "metal",
            "nodes": [
                {
                    "id": "M",
                    "label": "M",
                    "kind": "reactant",
                    "priority": 1,
                    "templates": [
                        {
                            "id": "t1",
                            "rank": 1,
                            "components": [{"state": state.model_dump(mode="json"), "count": 1}],
                        }
                    ],
                }
            ],
        },
        "levels": [
            {
                "id": "low",
                "engine_stage": {
                    "kind": "geometry_opt",
                    "engine": "xtb_subprocess",
                    "method": "gfn2",
                },
                "optimizer": "geometric",
            }
        ],
        "opt_level_ids": ["low"],
        "species": [dict(species)],
        "ts": [],
        "ensemble_options": {},
    }
    data.update(overrides)
    return RunPlan.model_validate(data)


def refused(found: RunPlan) -> str:
    """The binder's code for ``found``."""
    with pytest.raises(PlanBindingError) as caught:
        bind_plan(found)
    return caught.value.code.split(":")[0]


# --- Identity and the graph key --------------------------------------------------------------


def test_the_graph_key_does_not_depend_on_the_atom_order() -> None:
    """The key names the graph, and ``match_graph`` finds the order of an isomorphic one."""
    bonds = perceive_bonds(SEED)
    other = permuted(SEED, ORDER)
    other_bonds = perceive_bonds(other)
    key = graph_key(SEED.symbols, bonds)
    assert key.startswith("graph:") and len(key) == len("graph:") + 12
    assert graph_key(other.symbols, other_bonds) == key
    order = match_graph(SEED.symbols, bonds, other.symbols, other_bonds)
    assert order is not None
    assert permuted(other, list(order)).symbols == SEED.symbols
    assert match_graph(SEED.symbols, bonds, other.symbols, other_bonds[:-1]) is None


def test_a_smiles_binding_keeps_its_bytes() -> None:
    """``identity`` is omitted at its default and ``smiles`` at ``perceived_graph``."""
    smiles = plan(binding(identity=None, smiles="O"), state=SEED).species[0].model_dump()
    assert "identity" not in smiles and smiles["smiles"] == "O"
    graph = plan(binding()).species[0].model_dump()
    assert graph["identity"] == "perceived_graph" and "smiles" not in graph


def test_the_identity_fields_are_checked() -> None:
    """``smiles`` goes with ``smiles`` and not with ``perceived_graph``."""
    with pytest.raises(ValueError, match="smiles"):
        plan(binding(smiles=SMILES))
    with pytest.raises(ValueError, match="smiles"):
        plan(binding(identity="smiles"))


# --- Refusals --------------------------------------------------------------------------------


def test_a_metal_under_smiles_is_refused() -> None:
    """A metal's bonding is not a SMILES identity."""
    assert refused(plan(binding(identity=None, smiles=SMILES))) == (
        "metal_requires_perceived_graph"
    )


def test_etkdg_on_a_graph_species_is_refused() -> None:
    """ETKDG embeds a SMILES."""
    found = plan(binding(conformer_options={"sampler": "etkdg"}))
    assert refused(found) == "etkdg_needs_smiles"


def test_a_graph_species_needs_a_seed() -> None:
    """The search starts from a seed."""
    assert refused(plan(binding(seed_geometries=None))) == "perceived_graph_needs_seed"


def test_a_seed_of_another_graph_is_refused() -> None:
    """A seed with an atom pulled off is another molecule."""
    coordinates = [list(row) for row in SEED.coordinates]
    coordinates[SEED.symbols.index("Cl")] = [30.0, 0.0, 0.0]
    broken = SEED.model_copy(update={"coordinates": coordinates})
    found = plan(binding(seed_geometries=[SEED.model_dump(), broken.model_dump()]))
    assert refused(found) == "seed_graph_mismatch"


def test_seeds_take_the_first_seeds_atom_order() -> None:
    """A seed in another atom order is checked by isomorphism and reordered."""
    other = permuted(SEED, ORDER)
    found = bind_plan(plan(binding(seed_geometries=[SEED.model_dump(), other.model_dump()])))
    (component,) = found.species["M"]
    spec = component.spec
    assert spec.smiles == graph_key(SEED.symbols, perceive_bonds(SEED))
    assert spec.bonds == tuple(perceive_bonds(SEED))
    first, second = spec.seed_geometries
    assert first.symbols == second.symbols == SEED.symbols
    assert set(perceive_bonds(second)) == set(spec.bonds)


# --- The run ---------------------------------------------------------------------------------


def test_the_metal_species_is_searched_by_openconf_and_recorded(tmp_path: Path) -> None:
    """The record, the audit, the thermochemistry, the tables and the bundle."""
    found = plan(binding())
    path = tmp_path / "s.sqlite"
    record = run_plan(found, path, _engine_factory=factory)

    assert record.nodes["M"].status == "computed"
    assert record.nodes["M"].reason_code is None
    (conformers,) = record.species_conformers
    assert conformers.sampler_used == "openconf"
    assert conformers.sampler_fallback_reason is None
    assert conformers.rmsd_heavy_atom_only is True
    assert conformers.members
    assert {m.degeneracy for m in conformers.members} == {1}
    assert record.topology_audits
    assert {a.disposition for a in record.topology_audits} == {"kept"}
    assert all(a.audit.intact_bool for a in record.topology_audits)
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record

    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, found, store)
    write_review_bundle(data, tmp_path / "bundle")
    report = summarize([RunPair(record, found, "0" * 64)])
    rows = list(csv.DictReader(io.StringIO(csv_text(report, "samplers"))))
    assert [r["sampler_used"] for r in rows] == ["openconf"]


def test_a_metal_graph_change_is_reported_and_never_gated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Under the default ``gate`` policy the lost Cu-Cl bond is listed and the member kept."""
    copper, chlorine = SEED.symbols.index("Cu"), SEED.symbols.index("Cl")
    coordinates = np.array(SEED.coordinates)
    away = coordinates[chlorine] - coordinates[copper]
    coordinates[chlorine] += 2.0 * away / np.linalg.norm(away)
    monkeypatch.setattr(SpringEngine, "reference", coordinates.tolist())
    record = run_plan(plan(binding()), tmp_path / "s.sqlite", _engine_factory=factory)

    assert record.nodes["M"].status == "computed"
    assert {a.disposition for a in record.topology_audits} == {"kept"}
    changed = [a for a in record.topology_audits if not a.audit.intact_bool]
    assert changed
    pairs = {tuple(sorted(c.atoms)) for a in changed for c in a.audit.changes}
    assert tuple(sorted((copper, chlorine))) in pairs


def test_a_failed_search_stops_with_the_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No ETKDG fallback: ``openconf_failed:<code>``."""
    import importlib

    from eta_rxncat.conformers import OpenconfError

    def search(*args: Any, **kwargs: Any) -> Any:
        raise OpenconfError("openconf_sanitize_failed", "forced")

    generate_module = importlib.import_module("eta_rxncat.conformers.generate")
    monkeypatch.setattr(generate_module, "search_minimum", search)
    record = run_plan(plan(binding()), tmp_path / "s.sqlite", _engine_factory=factory)
    assert record.nodes["M"].status in {"stopped", "failed"}
    assert record.nodes["M"].reason_code is not None
    assert "openconf_failed:openconf_sanitize_failed" in record.nodes["M"].reason_code
