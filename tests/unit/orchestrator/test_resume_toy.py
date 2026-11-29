"""The toy plan, fake engine and subprocess entry point of the resume harness (v0.8.0, slice 10).

This module holds no test. ``test_resume`` imports it, and the killed run imports it in a fresh
``python -I`` process through :func:`child_main`.

The plan is ``test_scheduler``'s toy graph (two tiers, one typed pruning rule) with a
``single_point`` refinement, a balanced cycle, and a node ``S`` whose rank-1 template
(dimethyl ether) fails to optimize, so ``S`` falls through to rank 2 (ethanol). Species are
minimised by geomeTRIC in its worker process on RDKit UFF.
"""

import json
import os
import signal
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, ClassVar

from rdkit import Chem
from rdkit.Chem import AllChem
from test_scheduler import HybridMinimizer, SurfaceEngine, level, template, toy_plan
from test_ts_ensemble import DE_KCAL, TagTS

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.core import MolecularState, OptimizationResult, RunPlan, SchedulerRun, StageConfig
from eta_rxncat.engines import RawResult
from eta_rxncat.optimize import OptimizationFailedError

Patch = Callable[[Any, str, Any], None]


class ResumeEngine(SurfaceEngine):
    """``SurfaceEngine`` that numbers its evaluations and can stop the process at one of them.

    ``kill_at`` kills the process with SIGKILL on entering that evaluation; ``hold_at`` reports
    ``held`` and sleeps there instead. Both first write the process's children to ``pids_path``.
    """

    calls_made: ClassVar[int] = 0
    kill_at: ClassVar[int | None] = None
    hold_at: ClassVar[int | None] = None
    pids_path: ClassVar[Path | None] = None

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        ResumeEngine.calls_made += 1
        if ResumeEngine.calls_made in (ResumeEngine.kill_at, ResumeEngine.hold_at):
            assert ResumeEngine.pids_path is not None
            ResumeEngine.pids_path.write_text(json.dumps(children_of(os.getpid())))
            if ResumeEngine.calls_made == ResumeEngine.kill_at:
                os.kill(os.getpid(), signal.SIGKILL)
            print("held", flush=True)
            time.sleep(60)
        return super()._evaluate(state, forces=forces, hessian=hessian)


class ResumeMinimizer(HybridMinimizer):
    """``HybridMinimizer`` that fails dimethyl ether after one evaluation."""

    def minimize(self, state: MolecularState, engine: Any, **kwargs: Any) -> OptimizationResult:
        """Fail a C-O-C start, else behave as ``HybridMinimizer``."""
        if list(state.symbols[:3]) == ["C", "O", "C"]:
            engine.evaluate(state, forces=True)
            raise OptimizationFailedError("stub", steps=(), last_energy_hartree=None)
        return super().minimize(state, engine, **kwargs)


def install(patch: Patch) -> None:
    """Put the scripted optimizers and an idle host into the process (R44 leaves these to tests)."""
    patch(module, "_ts_optimizer", lambda level: TagTS())
    patch(module, "_minimizer", lambda level: ResumeMinimizer())
    patch(os, "getloadavg", lambda: (0.0, 0.0, 0.0))
    patch(DE_KCAL, "costly", 4.0)


def factory(stage: StageConfig) -> type[ResumeEngine]:
    """Every stage runs on ``ResumeEngine``."""
    return ResumeEngine


def _embedded(smiles: str) -> MolecularState:
    """A deterministic geometry of ``smiles`` in ``AddHs`` atom order."""
    molecule = Chem.AddHs(Chem.MolFromSmiles(smiles))
    assert AllChem.EmbedMolecule(molecule, randomSeed=7) == 0
    return MolecularState(
        symbols=[a.GetSymbol() for a in molecule.GetAtoms()],
        coordinates=molecule.GetConformer().GetPositions().tolist(),
        charge=0,
        spin_multiplicity=1,
    )


def resume_plan(*refine_ids: str) -> RunPlan:
    """The harness plan with one ``single_point`` refinement per id (default: ``high``).

    The cycle is arithmetic only: both states hold R and TSn, and the overall reaction turns the
    costly TS pathway into the other one, which makes it exergonic.
    """
    base = toy_plan().model_dump(mode="json")
    smiles = {"S1": "COC", "S2": "CCO"}
    base["graph"]["nodes"].append(
        {
            "id": "S",
            "label": "S",
            "kind": "product",
            "priority": 2,
            "templates": [
                template(template_id, _embedded(text), rank)
                for rank, (template_id, text) in enumerate(smiles.items(), 1)
            ],
        }
    )
    base["species"] += [
        {
            "node_id": "S",
            "template_id": template_id,
            "component_index": 0,
            "smiles": text,
            "conformer_options": {"n_embed": 1},
        }
        for template_id, text in smiles.items()
    ]
    ids = refine_ids or ("high",)
    # "extra" differs from "high" in one engine option, so it has keys of its own
    extra = level("extra")
    extra["engine_stage"]["options"] = {"accuracy": 0.25}
    base["levels"].append(extra)
    base["refine_levels"] = [{"level_id": i, "kind": "single_point"} for i in ids]
    base["energy_level_id"] = "high"
    base["cycles"] = [
        {
            "id": "c",
            "states": [
                {
                    "node_id": "R",
                    "kind": "intermediate",
                    "free_species": [{"node_id": "TSn", "count": 1}],
                },
                {
                    "node_id": "TSn",
                    "kind": "transition_state",
                    "free_species": [{"node_id": "R", "count": 1}],
                },
            ],
            "overall_reactants": [{"node_id": "TSx", "count": 1}],
            "overall_products": [{"node_id": "TSn", "count": 1}],
        }
    ]
    return RunPlan.model_validate(base)


def run(plan: RunPlan, path: Path) -> SchedulerRun:
    """Run ``plan`` on the fake engine."""
    return module.run_plan(plan, path, _engine_factory=factory)


def stat_fields(pid: int) -> tuple[str, int] | None:
    """``(state, parent pid)`` of a process, or ``None`` when it is gone."""
    try:
        text = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return None
    state, ppid = text.rpartition(")")[2].split()[:2]
    return state, int(ppid)


def process_ids() -> list[int]:
    """Every process id of the host."""
    return [int(p.name) for p in Path("/proc").iterdir() if p.name.isdigit()]


def children_of(parent: int) -> list[int]:
    """The ids of the live children of ``parent``."""
    found = []
    for pid in process_ids():
        fields = stat_fields(pid)
        if fields is not None and fields[0] != "Z" and fields[1] == parent:
            found.append(pid)
    return found


def child_main() -> None:
    """Run the plan in a fresh process: ``<store> <kill|hold> <call index> <pids file>``."""
    store, mode, index, pids = sys.argv[-4:]
    install(lambda target, name, value: _set(target, name, value))
    ResumeEngine.pids_path = Path(pids)
    if mode == "kill":
        ResumeEngine.kill_at = int(index)
    else:
        ResumeEngine.hold_at = int(index)
    run(resume_plan(), Path(store))


def _set(target: Any, name: str, value: Any) -> None:
    """``setattr``, or item assignment on a mapping."""
    if isinstance(target, dict):
        target[name] = value
    else:
        setattr(target, name, value)
