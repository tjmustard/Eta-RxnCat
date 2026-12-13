"""The S_N2 GFN2 plan on its stored saddle, through binder, ensemble and refine (ADR-0107).

v0.10.6 slice 01. No engine runs: ``xtb_subprocess`` is a stand-in that returns the stored GFN2
Cartesian Hessian and a zero gradient, so the plan's own G-E P-RFO converges at its start. The
saddle's leaving Cl is inside the bond cutoff.
"""

from dataclasses import replace
from pathlib import Path
from typing import Any, ClassVar

import numpy as np
import pytest
from test_refine_kinds import IDENTITY
from test_ts_ensemble import TagRelax

import eta_rxncat.orchestrator.ts_ensemble as ensemble_module
from eta_rxncat.core import EngineIdentity, MolecularState, RunPlan
from eta_rxncat.engines import Engine, OptionSpec, RawResult
from eta_rxncat.orchestrator import ENGINE_CLASSES, run_ts_ensemble_detailed
from eta_rxncat.orchestrator.refine import LevelGeometry, TSJob, refine_ts_ensemble
from eta_rxncat.orchestrator.run_plan import BoundPlan, bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import _Scheduler, member_gates_for  # noqa: PLC2701
from eta_rxncat.store import ArtifactStore

HERE = Path(__file__).resolve().parents[2]
SADDLE = HERE / "data" / "bond_motion_sn2" / "gfn2"
PLAN = HERE / "e2e" / "data" / "cases" / "sn2-cl-identity-parthiban2001" / "plans"


def saddle_coordinates() -> list[list[float]]:
    """The committed GFN2 saddle."""
    lines = (SADDLE / "ts_forming_only.xyz").read_text().splitlines()[2:]
    return [[float(v) for v in line.split()[1:4]] for line in lines if line]


class SaddleEngine(Engine):
    """The stored saddle's Hessian and a zero gradient at every geometry."""

    tag = "xtb_subprocess"
    ENGINE_IMPL: ClassVar[int] = 1
    OPTIONS: ClassVar[dict[str, OptionSpec]] = {}

    @property
    def identity(self) -> EngineIdentity:
        """A fixed stub identity."""
        return EngineIdentity(name="xtb_subprocess", version="saddle-stub-1")

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        return RawResult(
            energy_hartree=-1.0,
            device="cpu",
            forces_hartree_per_bohr=np.zeros((len(state.symbols), 3)).tolist() if forces else None,
            hessian_hartree_per_bohr2=(
                np.load(SADDLE / "ts_forming_only.hessian.npy").tolist() if hessian else None
            ),
            hessian_method="finite_difference" if hessian else None,
            hessian_max_asymmetry=0.0 if hessian else None,
        )


@pytest.fixture(autouse=True)
def saddle_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    """Route ``xtb_subprocess`` to the stored saddle."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", SaddleEngine)


def plan_on_the_saddle() -> tuple[RunPlan, BoundPlan]:
    """The shipped GFN2 plan, its TS template started at the stored saddle."""
    plan = load_run_plan(PLAN / "gfn2.plan.yaml")
    nodes = []
    for node in plan.graph.nodes:
        if node.id == "ts":
            template = node.templates[0]
            component = template.components[0]
            state = component.state.model_copy(update={"coordinates": saddle_coordinates()})
            component = component.model_copy(update={"state": state})
            template = template.model_copy(update={"components": [component]})
            node = node.model_copy(update={"templates": [template]})
        nodes.append(node)
    plan = plan.model_copy(update={"graph": plan.graph.model_copy(update={"nodes": nodes})})
    return plan, bind_plan(plan)


def run_saddle(store: ArtifactStore) -> tuple[Any, Any, Any]:
    """Run the plan's TS ensemble; return (run, template, the level's recipe)."""
    plan, bound = plan_on_the_saddle()
    scheduler = _Scheduler.__new__(_Scheduler)
    scheduler.plan = plan
    level = bound.levels["gfn2"]
    template = bound.ts["ts"].templates[0]
    recipe = scheduler.template_recipe(level, "ts", template)
    run = run_ts_ensemble_detailed(
        template.spec,
        recipe,
        store,
        optimizer=TagRelax(),
        core_indices=template.frozen_indices,
        pathway="ts",
        reactant_key=(("cpx", 1),),
        options=plan.ensemble_options,
        member_gates=member_gates_for(level),
    )
    return run, template, recipe


def test_the_binder_freezes_the_atoms_the_face_reads() -> None:
    """``run_plan.py``: on the saddle's graph H5 is a face reference in Cl0's place."""
    _, bound = plan_on_the_saddle()
    assert list(bound.ts["ts"].templates[0].frozen_indices) == [0, 1, 2, 3, 4]


def test_the_gfn2_plan_gives_one_member_with_face_minus_one(tmp_path: Path) -> None:
    """Requirement 5: seeds-only, the seed is judged without Cl0, not ``face_undetermined``."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run, _, _ = run_saddle(store)
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    assert [(m.source, m.face) for m in run.ensemble.members] == [("seed", [-1])]


def test_a_sampled_member_is_judged_without_the_breaking_partner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``ts_ensemble.py``, the member's face: a second sample, H5 nudged, is not excluded."""
    real = ensemble_module.search_ts_samples

    def with_a_member(*args: Any, **kwargs: Any) -> Any:
        found = real(*args, **kwargs)
        (only,) = found.samples
        coords = np.asarray(only.state.coordinates, dtype=np.float64)
        coords[5] += [0.02, 0.01, 0.01]
        state = only.state.model_copy(update={"coordinates": coords.tolist()})
        extra = replace(only, source="crest:0", state=state)
        return replace(found, samples=(only, extra))

    monkeypatch.setattr(ensemble_module, "search_ts_samples", with_a_member)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run, _, _ = run_saddle(store)
    assert run.ensemble.failed_reason is None, run.ensemble.failed_reason
    assert [e.reason for e in run.ensemble.excluded if "face" in e.reason] == []
    assert [s.index for s in run.samples] == [0, 1]
    assert all(m.face == [-1] for m in run.ensemble.members)


def test_a_refined_member_is_judged_without_the_breaking_partner(tmp_path: Path) -> None:
    """``refine.py``: the higher level reads the face on a graph that holds Cl0-C1."""
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run, template, recipe = run_saddle(store)
        _, bound = plan_on_the_saddle()
        job = TSJob(
            template=template.spec,
            recipe=recipe,
            gates=member_gates_for(bound.levels["gfn2"]),
            identity=IDENTITY,
        )
        outcome = refine_ts_ensemble(
            LevelGeometry(ensemble=run.ensemble, samples=run.samples),
            job,
            store,
            only_lowest_bool=True,
        )
    assert outcome.failed_reason is None, outcome.failed_reason
    assert outcome.ensemble is not None
    assert [m.face for m in outcome.ensemble.members] == [[-1]]
