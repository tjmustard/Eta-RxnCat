"""The scheduler's review units (v0.8.0, slice 19; R61): TS and species units and stalls.

Runs on the toy graph and fake engine of ``test_scheduler``.
"""

from pathlib import Path
from typing import Any, ClassVar

import pytest
from stall_stubs import stall_error
from test_scheduler import (
    HybridMinimizer,
    SurfaceEngine,
    etkdg_plan,
    factory,
    level,
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)
from test_ts_ensemble import SEED_STATE

from eta_rxncat.core import MolecularState, RunPlan, SchedulerRun, StageConfig
from eta_rxncat.engines import RawResult
from eta_rxncat.orchestrator.run_plan import smiles_ordered
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection, run_plan

TS_ATOMS = len(SEED_STATE.symbols)


class PushedSurface(SurfaceEngine):
    """The fake engine whose first small-molecule Hessian has an imaginary mode."""

    pushed: ClassVar[bool] = False

    def _evaluate(self, state: MolecularState, *, forces: bool, hessian: bool) -> RawResult:
        raw = super()._evaluate(state, forces=forces, hessian=hessian)
        if not hessian or len(state.symbols) == TS_ATOMS or type(self).pushed:
            return raw
        type(self).pushed = True
        assert raw.hessian_hartree_per_bohr2 is not None
        matrix = [list(row) for row in raw.hessian_hartree_per_bohr2]
        for i in (3, 4, 5):  # atom 1 (a hydrogen), every axis
            matrix[i][i] -= 2.0
        return RawResult(
            energy_hartree=raw.energy_hartree,
            device=raw.device,
            forces_hartree_per_bohr=raw.forces_hartree_per_bohr,
            hessian_hartree_per_bohr2=matrix,
            hessian_method=raw.hessian_method,
            hessian_max_asymmetry=raw.hessian_max_asymmetry,
        )


def stall_on(monkeypatch: pytest.MonkeyPatch, wants_ts: bool, times: int) -> None:
    """Make the first ``times`` minimizations of a TS (else a species) geometry stall."""
    left = [times]
    original = HybridMinimizer.minimize

    def minimize(self: Any, state: MolecularState, engine: Any, **kwargs: Any) -> Any:
        if (len(state.symbols) == TS_ATOMS) == wants_ts and left[0]:
            left[0] -= 1
            raise stall_error()
        return original(self, state, engine, **kwargs)

    monkeypatch.setattr(HybridMinimizer, "minimize", minimize)


# --- Units -------------------------------------------------------------------------------------


def test_a_toy_run_fills_one_unit_per_template_and_component(tmp_path: Path) -> None:
    """TS units (ensemble, samples, full all-chosen fallback) and species units (keys)."""
    record = run(etkdg_plan(toy_plan()), tmp_path / "s.sqlite")  # two ETKDG samples per TS
    assert [(u.node_id, u.template_id, u.level_id) for u in record.ts_units] == [
        ("TSn", "TSn1", "low"),
        ("TSx", "TSx1", "low"),
    ]
    unit = record.ts_units[0]
    identity = SurfaceEngine.keying(StageConfig(**level("low")["engine_stage"])).identity
    assert unit.engine == identity
    assert [o.name for o in unit.optimizers] == ["geometric", "prfo"]
    assert record.nodes["TSn"].fallback is None
    assert unit.fallback.chosen_template_id == "TSn1"
    assert [a.outcome for a in unit.fallback.attempts] == ["chosen"]
    assert unit.ensemble is not None and unit.ensemble.members
    assert [s.index for s in unit.samples] == [0, 1, 2]
    assert unit.samples[0].source == "seed" and unit.samples[0].ts_opt_key
    assert all(s.pre_relax_key and s.frequency_key for s in unit.samples[1:])
    assert not unit.stall_cap_reached_bool
    # Dx is pruned, so it has no unit
    assert [u.node_id for u in record.species_units] == ["Dn", "R"]
    water = record.species_units[1]
    assert (water.component_index, [o.name for o in water.optimizers]) == (0, ["geometric"])
    assert water.engine == identity
    keys = {
        t.stage_kind: t.stage_keys
        for t in record.tasks
        if t.node_id == "R" and t.stage_kind is not None
    }
    assert {k: v for k, v in water.stage_keys.items() if v} == keys
    assert [d.kind for d in water.frequency_dispositions] == ["kept"]
    assert record.stalls == []
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record


def test_a_pushed_species_records_the_superseded_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``superseded_by_push`` names the row that replaced it."""
    monkeypatch.setattr(PushedSurface, "pushed", False)
    record = run_plan(
        toy_plan(), tmp_path / "s.sqlite", _engine_factory=lambda stage: PushedSurface
    )
    unit = next(u for u in record.species_units if u.node_id == "R")
    old, new = unit.frequency_dispositions
    assert (old.kind, new.kind) == ("superseded_by_push", "kept")
    assert old.superseded_by_key == new.frequency_key
    assert unit.stage_keys["frequency"] == [old.frequency_key, new.frequency_key]


def test_every_attempt_carries_the_walks_full_record(tmp_path: Path) -> None:
    """A fall-through gives one unit per attempt; levels get their own units."""
    plan = toy_plan(endo=("two_imag", "seed"), opt_level_ids=["low", "mid"])
    record = run(plan, tmp_path / "s.sqlite")
    units = [u for u in record.ts_units if u.node_id == "TSn"]
    assert [(u.template_id, u.level_id) for u in units] == [
        ("TSn1", "low"),
        ("TSn1", "mid"),
        ("TSn2", "low"),
        ("TSn2", "mid"),
    ]
    assert units[0].fallback == units[2].fallback
    assert units[1].fallback == units[3].fallback == record.nodes["TSn"].fallback
    assert units[0].ensemble is not None
    assert units[0].ensemble.failed_reason == "seed:ts_validation_failed"
    assert [u.level_id for u in record.species_units] == ["low", "mid"] * 2


def test_an_all_hit_rerun_has_the_same_units(tmp_path: Path) -> None:
    """Units are recorded on cache hits, with keying identities and no construction."""
    path = tmp_path / "s.sqlite"
    first = run(toy_plan(endo=("two_imag", "seed")), path)
    built = SurfaceEngine.built
    second = run(toy_plan(endo=("two_imag", "seed")), path)
    assert SurfaceEngine.built == built
    assert {t.status for t in second.tasks} <= {"cached", "failed"}
    assert sum(t.rows_created for t in second.tasks) == 0
    assert second.ts_units == first.ts_units
    assert second.species_units == first.species_units
    assert first.ts_units and first.species_units
    assert second.stalls == []


def test_the_projection_ignores_the_review_lists(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Equal with the three lists emptied, so G4 and G10 see no change."""
    stall_on(monkeypatch, wants_ts=True, times=1)
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.ts_units and record.species_units and record.stalls
    emptied = record.model_copy(update={"ts_units": [], "species_units": [], "stalls": []})
    assert canonical_json(result_projection(emptied)) == canonical_json(result_projection(record))


# --- Stalls ------------------------------------------------------------------------------------


def test_a_ts_stall_has_a_wall_time(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """One stalled pre-relaxation gives one record on its unit's sample; the unit keeps it."""
    stall_on(monkeypatch, wants_ts=True, times=1)
    record = run(toy_plan(), tmp_path / "s.sqlite")
    (stall,) = record.stalls
    assert (stall.node_id, stall.template_id, stall.level_id) == ("TSn", "TSn1", "low")
    assert (stall.stage_kind, stall.sample_index) == ("constrained_preopt", 1)
    assert stall.code == "pre_relax_failed:OptimizerStallError"
    assert (stall.budget_kind, stall.budget_s, stall.last_gap_s) == ("inactivity", 90.0, 90.25)
    assert stall.wall_time_s is not None
    unit = record.ts_units[0]
    assert unit.ensemble is not None
    assert [(e.index, e.reason) for e in unit.ensemble.excluded] == [(1, stall.code)]
    assert unit.samples[1].pre_relax_key and unit.samples[1].ts_opt_key is None


def test_a_species_stall_on_the_empty_ensemble_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The only conformer stalls: ``EnsembleEmptyError`` still delivers the budget fields."""
    stall_on(monkeypatch, wants_ts=False, times=1)
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.nodes["R"].reason_code == "stopped:optimizer_stall"
    (stall,) = record.stalls
    assert (stall.node_id, stall.template_id, stall.level_id) == ("R", "t1", "low")
    assert (stall.stage_kind, stall.code) == ("geometry_opt", "optimizer_stall")
    assert (stall.budget_kind, stall.budget_s, stall.last_gap_s) == ("inactivity", 90.0, 90.25)
    assert stall.sample_index is not None
    assert stall.wall_time_s is None
    unit = next(u for u in record.species_units if u.node_id == "R")
    assert unit.stage_keys == {} and unit.frequency_dispositions == []
    # nothing about a stall is cached: the rerun runs the conformer and has none
    again = run(toy_plan(), tmp_path / "s.sqlite")
    assert again.stalls == [] and again.nodes["R"].status == "computed"


# --- The candidate path ------------------------------------------------------------------------


def fallback_plan() -> RunPlan:
    """A candidate whose rank-1 graft fails TS validation and whose rank 2 is chosen."""
    import test_ts_fallback as surface

    built = surface.candidate(n_templates=2)
    graph = built.graph
    assert graph is not None
    first, second = graph.nodes[-1].templates
    state = first.components[0].state.model_copy(update={"metadata": {"tag": "two_imag"}})
    component = first.components[0].model_copy(update={"state": state})
    first = first.model_copy(update={"components": [component]})
    ts_node = graph.nodes[-1].model_copy(update={"templates": [first, second]})
    graph = graph.model_copy(update={"nodes": [*graph.nodes[:-1], ts_node]})
    built = built.model_copy(update={"graph": graph})
    smiles = {"cp": "C1=CCC=C1", "cyclopropene": "C1=CC1"}
    nodes = [*graph.nodes]
    for index, node in enumerate(nodes[:-1]):
        (item,) = node.templates
        (part,) = item.components
        ordered = smiles_ordered(part.state, smiles[node.id])
        item = item.model_copy(update={"components": [part.model_copy(update={"state": ordered})]})
        nodes[index] = node.model_copy(update={"templates": [item]})
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": graph.model_copy(update={"nodes": nodes}),
            "candidate": built,
            "levels": [level("low")],
            "opt_level_ids": ["low"],
            "species": [
                {"node_id": n, "template_id": "t1", "component_index": 0, "smiles": s}
                for n, s in smiles.items()
            ],
            "ts": [
                {
                    "node_id": "ts",
                    "templates": [
                        {
                            "template_id": t.id,
                            "forming_bonds": [list(p) for p in surface.FORMING],
                            "constrained_core": surface.CORE,
                            "expected_face": [1, 1],
                        }
                        for t in ts_node.templates
                    ],
                    "reactant_node_ids": list(smiles),
                }
            ],
            "ensemble_options": {"n_perturb": 2, "max_research": 2},
        }
    )


def test_a_candidate_node_records_units_from_the_returned_run(tmp_path: Path) -> None:
    """The chosen graft carries the run; the fell-through one has the fallback record only."""
    plan = fallback_plan()
    record = run_plan(plan, tmp_path / "s.sqlite", _engine_factory=factory)
    first, second = (u for u in record.ts_units if u.node_id == "ts")
    assert first.fallback == second.fallback
    assert [a.outcome for a in first.fallback.attempts] == ["fell_through", "chosen"]
    assert (first.ensemble, first.samples) == (None, [])
    assert second.ensemble is not None and second.template_id == second.fallback.chosen_template_id
    assert second.samples[0].pre_relax_key and second.samples[0].ts_opt_key
    again = run_plan(plan, tmp_path / "s.sqlite", _engine_factory=factory)
    assert again.ts_units == record.ts_units
