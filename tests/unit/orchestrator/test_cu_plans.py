"""The Cu TS plans against the committed xyz, and one run end to end (v0.10.0 R14, PM8).

The forming bonds are TJ's named pairs. Fake engine only; the structure is openconf's example
(``tests/e2e/data/openconf_cu/SOURCES.md``).
"""

import hashlib
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
from cu_fake import CU_DIR, FORMING, cu_state, mode_hessian
from test_ts_ensemble import TagRelax
from test_ts_runner import FakeEngine, FakeTS

import eta_rxncat.orchestrator.scheduler as scheduler_module
from eta_rxncat.conformers.ts_sampler import ts_openconf_settings
from eta_rxncat.core import (
    EngineIdentity,
    MolecularState,
    OptimizationResult,
    SchedulerRun,
    StageConfig,
)
from eta_rxncat.engines import OptionSpec, RawResult
from eta_rxncat.engines.base import EngineKeying
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import run_plan
from eta_rxncat.review import export_scheduler_run
from eta_rxncat.store import ArtifactStore

SHA256 = "09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604"
ENGINES = ("gfn2", "uma")
MAX_OUT = {"gfn2": 1, "uma": 4}


def distance(state: MolecularState, i: int, j: int) -> float:
    """The distance of atoms ``i`` and ``j``."""
    xyz = np.asarray(state.coordinates)
    return float(np.linalg.norm(xyz[i] - xyz[j]))


def test_the_named_pairs_agree_with_the_committed_xyz() -> None:
    """Elements Cu, H, C, C at 78-81; both pairs within 3 A; only C80-C81 of the two is bonded."""
    assert hashlib.sha256((CU_DIR / "hydrocupration_ts.xyz").read_bytes()).hexdigest() == SHA256
    state = cu_state()
    assert state.symbols[78:82] == ["Cu", "H", "C", "C"]
    for i, j in FORMING:
        assert distance(state, i, j) <= 3.0
    bonds = {tuple(sorted(pair)) for pair in perceive_bonds(state)}
    assert (79, 81) not in bonds
    assert (80, 81) in bonds


@pytest.mark.parametrize("engine", ENGINES)
def test_the_plan_holds_exactly_what_r14_names(engine: str) -> None:
    """The committed start, the pairs, the core, no selectivity atoms, report, TS-only."""
    plan = load_run_plan(CU_DIR / f"cu_ts.{engine}.plan.yaml")
    (node,) = plan.graph.nodes
    assert node.kind == "transition_state"
    assert node.templates[0].components[0].state == cu_state()
    (ts,) = plan.ts
    (template,) = ts.templates
    assert [tuple(p) for p in template.forming_bonds] == FORMING
    assert template.constrained_core == [78, 79, 80, 81]
    assert template.selectivity_atoms == []
    assert ts.reactant_node_ids == []
    assert plan.species == []
    assert plan.topology_policy == "report"
    # replan 4: rapid gives no sample on the Cu TS; both values reach the TS sampler
    settings = ts_openconf_settings(plan.ensemble_options, metal_bool=True)
    assert (settings.preset, settings.max_out) == ("transition_metal", MAX_OUT[engine])
    (level,) = plan.levels
    assert level.engine_runtime == ({"device": "cuda"} if engine == "uma" else {})
    bound = bind_plan(plan).ts["cu_ts"].templates[0]
    assert {78, 79, 80, 81} <= set(bound.frozen.indices)


class CuEngine(FakeEngine):
    """The fake xtb engine on the Cu TS: one imaginary mode along its forming bonds."""

    hessian: ClassVar[list[list[float]] | None] = None
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {
        "accuracy": OptionSpec(float, 1.0),
        "alpb_state": OptionSpec(str, "gsolv"),
    }

    @classmethod
    def keying(cls, stage: StageConfig, **runtime: Any) -> EngineKeying:
        """The resolved stage and the fixed fake identity."""
        identity = EngineIdentity(name="xtb_subprocess", version="fake-1")
        return EngineKeying(cls._base_stage(stage, runtime), identity)

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        if hessian and type(self).hessian is None:
            type(self).hessian = mode_hessian(cu_state(), FORMING)
        return RawResult(
            energy_hartree=-100.0,
            device="cpu",
            forces_hartree_per_bohr=np.zeros((len(state.symbols), 3)).tolist() if forces else None,
            hessian_hartree_per_bohr2=type(self).hessian if hessian else None,
            hessian_method="analytic" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


class StubPreRelax(GeometricOptimizer):
    """The scheduler's minimizer, closing like geomeTRIC's, with ``TagRelax``'s pre-relax."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> OptimizationResult:
        """Return the state with its core nudged."""
        return TagRelax().minimize(state, engine, **kwargs)


def test_a_ts_only_plan_runs_end_to_end(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """PM8: one TS node, no reactant: it is located, recorded and exported."""
    monkeypatch.setattr(scheduler_module, "_ts_optimizer", lambda level: FakeTS())
    monkeypatch.setattr(scheduler_module, "_minimizer", lambda level: StubPreRelax())
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    plan = load_run_plan(CU_DIR / "cu_ts.gfn2.plan.yaml")
    path = tmp_path / "s.sqlite"
    record = run_plan(plan, path, _engine_factory=lambda stage: CuEngine)

    assert record.nodes["cu_ts"].status == "computed", record.nodes["cu_ts"]
    (unit,) = record.ts_units
    assert unit.ensemble is not None and unit.ensemble.failed_reason is None
    assert unit.ensemble.members
    assert unit.ensemble.sampler_used == "openconf"
    assert unit.ensemble.rmsd_heavy_atom_only is None  # ADR-0098: no heavy-only table
    assert unit.frozen_atoms is not None
    assert record.selectivity is None
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    assert data.network is not None
