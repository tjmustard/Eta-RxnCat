"""``export_scheduler_run`` and the v0.8.0 sections (v0.8.0, slice 11; R16, R57, R61, R63).

Runs come from the scheduler on the toy graph and fake engine of ``test_scheduler``.
"""

import sys
from pathlib import Path
from typing import Any

import pytest

ORCHESTRATOR = Path(__file__).parents[1] / "orchestrator"
sys.path.insert(0, str(ORCHESTRATOR))
sys.path.insert(0, str(Path(__file__).parents[1] / "mapping"))

import test_refine_scheduler as refining  # noqa: E402
import test_scheduler_wiring as wiring  # noqa: E402
import test_ts_fallback as surface  # noqa: E402
from review_helpers import put, stub_record  # noqa: E402
from test_scheduler import (  # noqa: E402
    level,
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    toy_plan,
)
from test_scheduler_units import stall_on  # noqa: E402

import eta_rxncat.orchestrator.scheduler as module  # noqa: E402
from eta_rxncat.core import RunPlan, SchedulerRun  # noqa: E402
from eta_rxncat.orchestrator.refine import HESSIAN_METHODS_FIELD  # noqa: E402
from eta_rxncat.orchestrator.run_plan import smiles_ordered  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    RunData,
    RunRecord,
    canonical_run_data_json,
    export_run_data,
    export_scheduler_run,
    read_run_data,
)
from eta_rxncat.review.export import (  # noqa: E402
    _HESSIAN_METHODS_FIELD,
    ExportError,
)
from eta_rxncat.review.run_data import CycleResult, TrajectoryMissing  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402

STALL = "pre_relax_failed:OptimizerStallError"


def export(path: Path, record: SchedulerRun, plan: RunPlan) -> RunData:
    """Export ``record`` from the store at ``path``."""
    with ArtifactStore(path) as store:
        return export_scheduler_run(record, plan, store)


def ran(plan: RunPlan, path: Path) -> tuple[SchedulerRun, RunData]:
    """Run ``plan`` and export it."""
    record = run(plan, path)
    return record, export(path, record, plan)


def edited(plan: RunPlan, change: Any) -> RunPlan:
    """The plan rebuilt after ``change`` edits its JSON form in place."""
    data = plan.model_dump(mode="json")
    change(data)
    return RunPlan.model_validate(data)


def candidates_of(data: RunData, node_id: str) -> list[Any]:
    """The candidate entries of one TS node."""
    return [c for c in data.candidates if c.node_id == node_id]


# --- Mapping -----------------------------------------------------------------------------------


def test_a_fall_through_exports_one_run_per_node_and_level(tmp_path: Path) -> None:
    """R63: ``endo=("two_imag", "seed")`` is one run holding both templates' samples."""
    plan = toy_plan(endo=("two_imag", "seed"))
    record, data = ran(plan, tmp_path / "s.sqlite")
    (tsn,) = candidates_of(data, "TSn")
    engine = record.ts_units[0].engine
    assert tsn.candidate_entry_id == f"plan|endo|{engine.name}|{engine.version}|none"
    assert tsn.candidate_id == "plan" and tsn.entry_ids_by_site == {}
    assert [(a.rank, a.outcome) for a in tsn.fallback_attempts] == [
        (1, "fell_through"),
        (2, "chosen"),
    ]
    assert tsn.chosen_template_id == "TSn2" and tsn.species_id == "TSn2"
    chosen = next(u for u in record.ts_units if u.template_id == "TSn2")
    assert chosen.ensemble is not None
    assert [m.member_index for m in tsn.members] == [m.index for m in chosen.ensemble.members]
    templates = [d.template_id for d in tsn.sample_dispositions]
    assert templates == sorted(templates) and set(templates) == {"TSn1", "TSn2"}
    assert {d.kind for d in tsn.sample_dispositions if d.template_id == "TSn1"} == {"fell_through"}
    assert tsn.frequency_ids and tsn.trajectory_ids
    assert tsn.endpoint_frequency_ids and tsn.endpoint_trajectory_ids
    assert {d.kind for d in tsn.endpoint_dispositions} == {"kept"}


def test_the_export_holds_v070_content_and_the_new_sections(tmp_path: Path) -> None:
    """Candidates, rows, the selectivity gap, the network and the summary."""
    plan = toy_plan()
    record, data = ran(plan, tmp_path / "s.sqlite")
    assert {c.node_id for c in data.candidates} == {"TSn", "TSx"}
    assert {t.status for t in data.trajectories} == {"stored"}
    assert any(f.status == "completed" for f in data.frequencies)
    assert record.selectivity is not None
    gaps = {c.ddG_dagger_kcal_mol for c in data.candidates}
    assert gaps == {record.selectivity.ddG_dagger_kcal_mol}
    assert {c.dG_dagger_kcal_mol for c in data.candidates} == {None}

    network = data.network
    assert network is not None
    assert [n.id for n in network.nodes] == ["Dn", "Dx", "R", "TSn", "TSx"]
    pruned = network.nodes[1]
    assert (pruned.status, pruned.tier, pruned.pathway) == ("pruned", 2, "exo")
    assert network.nodes[3].g_hartree_by_level == record.nodes["TSn"].g_hartree_by_level
    assert [(t.tier, t.node_ids) for t in network.tiers] == [
        (1, ["R", "TSn", "TSx"]),
        (2, ["Dn", "Dx"]),
    ]
    (decision,) = network.pruning
    assert decision.reason_code == "ddG_dagger_above_threshold"
    assert decision.pruned_node_ids == ["Dx"]
    assert data.cycles == []

    summary = data.run_summary
    assert summary is not None
    assert summary.rows_created == sum(t.rows_created for t in record.tasks) > 0
    assert summary.engine_calls == sum(t.engine_calls for t in record.tasks) > 0
    cached = [t for t in record.tasks if t.status == "cached"]
    assert summary.cache_hits == sum(len(t.stage_keys) for t in cached) > 0
    assert sum(summary.task_counts.values()) == len(record.tasks)
    assert summary.inert_pruning_rule_ids == ["inert"]
    assert summary.stalls == []


def test_two_exports_are_byte_equal_and_read_back(tmp_path: Path) -> None:
    """Requirement 4: deterministic, canonical and readable by the current reader."""
    path = tmp_path / "s.sqlite"
    plan = toy_plan(endo=("two_imag", "seed"))
    record, data = ran(plan, path)
    first = canonical_run_data_json(data)
    assert canonical_run_data_json(export(path, record, plan)) == first
    assert canonical_run_data_json(read_run_data(first)) == first


def test_an_uncomputed_pruning_decision_keeps_its_code(tmp_path: Path) -> None:
    """``no_valid_member:<pathway>`` is already a code."""
    _, data = ran(toy_plan(exo=("fail",)), tmp_path / "s.sqlite")
    assert data.network is not None
    assert [p.reason_code for p in data.network.pruning] == ["no_valid_member:exo"]


def test_a_decision_that_prunes_nothing_says_so(tmp_path: Path) -> None:
    """A gap under the threshold prunes nothing."""
    plan = toy_plan(exo=("seed",))
    _, data = ran(plan, tmp_path / "s.sqlite")
    assert data.network is not None
    assert [p.reason_code for p in data.network.pruning] == ["ddG_dagger_not_above_threshold"]


def test_a_gap_above_the_threshold_with_nothing_to_prune_reads_above(tmp_path: Path) -> None:
    """R65, the slice 11 audit's repro: without Dx's pathway nothing can be pruned."""

    def change(data: dict[str, Any]) -> None:
        (dx,) = [n for n in data["graph"]["nodes"] if n["id"] == "Dx"]
        del dx["pathway"]

    record, data = ran(edited(toy_plan(), change), tmp_path / "s.sqlite")
    assert data.network is not None
    (decision,) = data.network.pruning
    assert decision.ddG_dagger_kcal_mol is not None
    assert decision.ddG_dagger_kcal_mol > decision.threshold_kcal_mol
    assert decision.reason_code == "ddG_dagger_above_threshold"
    assert decision.pruned_node_ids == []
    assert record.pruning[0].reason.endswith(
        "pruned the 0 priority>=2 node(s) of minor pathway exo"
    )


def test_only_the_energy_levels_units_carry_the_gap(tmp_path: Path) -> None:
    """R65: ``high`` and ``extra`` share an engine identity; only ``high`` shows the gap."""
    extra = level("extra")
    extra["engine_stage"]["options"] = {"accuracy": 0.25}
    plan = toy_plan(
        levels=[level("high"), extra], opt_level_ids=["high", "extra"], energy_level_id="high"
    )
    record, data = ran(plan, tmp_path / "s.sqlite")
    engines = {u.level_id: u.engine for u in record.ts_units}
    assert set(engines) == {"high", "extra"} and engines["high"] == engines["extra"]
    assert record.selectivity is not None
    levels = [c.candidate_entry_id.rsplit("|", 1)[1] for c in data.candidates]
    assert sorted(levels) == ["extra", "extra", "high", "high"]
    for level_id, candidate in zip(levels, data.candidates, strict=True):
        expected = record.selectivity.ddG_dagger_kcal_mol if level_id == "high" else None
        assert candidate.ddG_dagger_kcal_mol == expected, level_id


# --- Cycle state order (R66) --------------------------------------------------------------------


def cycle_of(*nodes: str) -> list[dict[str, Any]]:
    """One cycle over R and the TS nodes, each state one water and one TS-sized species.

    The state ``TSx`` lies about 4 kcal/mol above the others, so it is the TDTS and the first
    state (before it) the TDI.
    """
    partner = {"R": "TSn", "TSn": "R", "TSx": "R"}
    states = [
        {
            "node_id": node,
            "kind": "intermediate" if position % 2 == 0 else "transition_state",
            "free_species": [{"node_id": partner[node], "count": 1}],
        }
        for position, node in enumerate(nodes)
    ]
    return [
        {
            "id": "c",
            "states": states,
            "overall_reactants": [{"node_id": "TSx", "count": 1}],
            "overall_products": [{"node_id": "TSn", "count": 1}],
        }
    ]


def test_state_keys_keep_the_plan_order_through_canonical_bytes(tmp_path: Path) -> None:
    """The builder's repro: canonical bytes sort the dicts; ``state_keys`` keeps the order."""
    plan = toy_plan(cycles=cycle_of("R", "TSx", "R", "TSn"))
    record, data = ran(plan, tmp_path / "s.sqlite")
    assert data.cycles is not None
    (cycle,) = data.cycles
    assert cycle.state_keys == ["R", "TSx", "R@2", "TSn"]
    assert cycle.refused_reason is None
    assert (cycle.tdi_node_id, cycle.tdts_node_id) == ("R", "TSx")
    assert list(cycle.g_rel_kcal_mol_by_state) == cycle.state_keys
    assert cycle.g_rel_kcal_mol_by_state["TSx"] == pytest.approx(4.0, abs=0.1)
    assert [cycle.g_rel_kcal_mol_by_state[k] for k in ("R", "R@2")] == [0.0, 0.0]
    back = read_run_data(canonical_run_data_json(data))
    assert back.cycles is not None
    assert back.cycles[0].state_keys == cycle.state_keys
    assert list(back.cycles[0].g_rel_kcal_mol_by_state) != cycle.state_keys


def test_a_refused_cycle_still_has_state_keys(tmp_path: Path) -> None:
    """The plan always has the states, also when the analysis was refused before ``g_rel``."""
    plan = toy_plan(cycles=cycle_of("R", "TSx"), exo=("fail",))
    _, data = ran(plan, tmp_path / "s.sqlite")
    assert data.cycles is not None
    (cycle,) = data.cycles
    assert cycle.refused_reason is not None
    assert cycle.g_rel_kcal_mol_by_state == {}
    assert cycle.state_keys == ["R", "TSx"]


@pytest.mark.parametrize("name", ["g_rel_kcal_mol_by_state", "x_tof_by_state"])
def test_a_key_outside_state_keys_is_refused(tmp_path: Path, name: str) -> None:
    """Every relative energy and degree of control belongs to a stated state."""
    _, data = ran(toy_plan(cycles=cycle_of("R", "TSx")), tmp_path / "s.sqlite")
    assert data.cycles is not None
    entry = data.cycles[0].model_dump(mode="json")
    entry[name] = {**entry[name], "Z": 1.0}
    with pytest.raises(ValueError, match="unknown cycle state"):
        CycleResult.model_validate(entry)
    entry[name].pop("Z")
    entry["state_keys"] = ["R", "R"]
    with pytest.raises(ValueError, match="duplicate state key"):
        CycleResult.model_validate(entry)


def test_a_document_without_state_keys_loads_and_leaves_the_key_out(tmp_path: Path) -> None:
    """An older document loads; the absent key is not written."""
    _, data = ran(toy_plan(cycles=cycle_of("R", "TSx")), tmp_path / "s.sqlite")
    document = data.model_dump(mode="json")
    del document["cycles"][0]["state_keys"]
    old = read_run_data(canonical_run_data_json(RunData.model_validate(document)))
    assert old.cycles is not None and old.cycles[0].state_keys is None
    assert b'"state_keys"' not in canonical_run_data_json(old)


def test_a_mismatched_plan_is_refused(tmp_path: Path) -> None:
    """Requirement 4: the sha of the plan must be the run's."""
    path = tmp_path / "s.sqlite"
    record = run(toy_plan(), path)
    with pytest.raises(ExportError, match="plan_sha256"):
        export(path, record, toy_plan(exo=("seed",)))


def test_two_ts_nodes_on_one_pathway_get_node_ids(tmp_path: Path) -> None:
    """R63: the run id adds ``|<node_id>`` only then."""

    def change(data: dict[str, Any]) -> None:
        data["graph"]["pathway_pruning_rules"] = []
        data["selectivity_kind"] = None
        for item in data["graph"]["nodes"]:
            if item["id"] in ("TSx", "Dx"):
                item["pathway"] = "endo"
            if item["id"] == "TSx":
                item["priority"] = 2

    _, data = ran(edited(toy_plan(exo=("seed",)), change), tmp_path / "s.sqlite")
    ids = [c.candidate_entry_id for c in data.candidates]
    assert [i.rsplit("|", 1)[1] for i in ids] == ["TSn", "TSx"]
    assert {c.pathway for c in data.candidates} == {"endo"}


def test_units_at_two_levels_get_level_ids(tmp_path: Path) -> None:
    """A node with units at two levels adds ``|<level_id>``."""
    _, data = ran(toy_plan(opt_level_ids=["low", "mid"]), tmp_path / "s.sqlite")
    ids = sorted(c.candidate_entry_id.rsplit("|", 1)[1] for c in data.candidates)
    assert ids == ["low", "low", "mid", "mid"]


def test_a_node_with_two_bound_templates_qualifies_its_species(tmp_path: Path) -> None:
    """R63: ``<species_id>@<node>.<template>.<component>``; unchanged plans keep their ids."""
    _, plain = ran(toy_plan(), tmp_path / "plain.sqlite")
    assert [s.species_id for s in plain.species] == ["Dn", "Dx", "R", "TSn1", "TSx1"]

    def change(data: dict[str, Any]) -> None:
        reactant = data["graph"]["nodes"][0]
        second = {**reactant["templates"][0], "id": "t2", "rank": 2}
        state = second["components"][0]["state"]
        moved = [[x + 0.01, y, z] for x, y, z in state["coordinates"]]
        second["components"] = [
            {**second["components"][0], "state": {**state, "coordinates": moved}}
        ]
        reactant["templates"].append(second)
        data["species"].append({**data["species"][0], "template_id": "t2"})

    _, data = ran(edited(toy_plan(), change), tmp_path / "two.sqlite")
    ids = [s.species_id for s in data.species]
    assert ids == ["Dn", "Dx", "R@R.t1.0", "R@R.t2.0", "TSn1", "TSx1"]
    used = {t.species_id for t in data.trajectories}
    assert "R@R.t1.0" in used and "R" not in used


def test_two_ts_nodes_sharing_a_template_id_get_node_qualified_ids(tmp_path: Path) -> None:
    """R63: ``<ts_id>@<node>`` for samples, trajectories and the candidate."""

    def change(data: dict[str, Any]) -> None:
        for item in data["graph"]["nodes"]:
            if item["id"].startswith("TS"):
                item["templates"][0]["id"] = "T"
        for binding in data["ts"]:
            binding["templates"][0]["template_id"] = "T"

    _, data = ran(edited(toy_plan(), change), tmp_path / "s.sqlite")
    assert {s.species_id for s in data.species} >= {"T@TSn", "T@TSx"}
    assert {c.species_id for c in data.candidates} == {"T@TSn", "T@TSx"}
    assert {t.species_id for t in data.trajectories if t.kind != "endpoint_opt"} == {
        "T@TSn",
        "T@TSx",
    }


@pytest.mark.parametrize("field", ["engine", "fallback"])
def test_units_that_disagree_are_refused(tmp_path: Path, field: str) -> None:
    """R63: the units of one node and level must share their engine and fallback."""
    path = tmp_path / "s.sqlite"
    plan = toy_plan(endo=("two_imag", "seed"))
    record = run(plan, path)
    units = list(record.ts_units)
    index = next(i for i, u in enumerate(units) if u.template_id == "TSn2")
    if field == "engine":
        update: dict[str, Any] = {
            "engine": units[index].engine.model_copy(update={"version": "other"})
        }
    else:
        fallback = units[index].fallback
        update = {"fallback": fallback.model_copy(update={"node_id": "other"})}
    units[index] = units[index].model_copy(update=update)
    broken = record.model_copy(update={"ts_units": units})
    with pytest.raises(ExportError, match=f"disagree on the {field}"):
        export(path, broken, plan)


def test_a_refined_run_exports_its_rows(tmp_path: Path) -> None:
    """A refined ``ts_opt`` row carries ``hessian_methods``; the export reads past it."""
    assert _HESSIAN_METHODS_FIELD == HESSIAN_METHODS_FIELD
    path = tmp_path / "s.sqlite"
    plan = refining.refine_plan("reoptimize", "ts_refine")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(module, "_ts_optimizer", lambda level: refining.RefTS())
        record = refining.run(plan, path)
    data = export(path, record, plan)
    high = [c for c in data.candidates if c.candidate_entry_id.endswith("|high")]
    assert [c.node_id for c in high] == ["TSn", "TSx"]
    assert all(c.members and c.frequency_ids for c in high)
    assert any(t.status == "stored" and t.kind == "ts_search" for t in data.trajectories)


def test_a_candidate_plan_exports_its_candidate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``plan.candidate`` gives the candidate id and sites, and grafts' templates their samples."""
    plan = candidate_plan()
    monkeypatch.setattr(module, "run_species", lambda s, r, st: wiring.fake_species(-1.0))
    path = tmp_path / "s.sqlite"
    record, data = ran(plan, path)
    assert plan.candidate is not None
    (entry,) = data.candidates
    assert entry.candidate_id == plan.candidate.candidate_id
    assert entry.entry_ids_by_site == plan.candidate.entry_ids_by_site
    assert entry.candidate_entry_id.startswith(f"{plan.candidate.candidate_id}|")
    assert entry.chosen_template_id == record.nodes["ts"].template_id_used


def candidate_plan() -> RunPlan:
    """The two-template candidate of ``test_a_real_fallback_gets_one_task_group_per_template``."""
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
    for index, item_node in enumerate(nodes[:-1]):
        (item,) = item_node.templates
        (part,) = item.components
        ordered = smiles_ordered(part.state, smiles[item_node.id])
        item = item.model_copy(update={"components": [part.model_copy(update={"state": ordered})]})
        nodes[index] = item_node.model_copy(update={"templates": [item]})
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


# --- Stalls (R57) ------------------------------------------------------------------------------


def missing_trajectories(data: RunData) -> list[TrajectoryMissing]:
    """The ``missing`` trajectory entries."""
    return [t for t in data.trajectories if isinstance(t, TrajectoryMissing)]


def test_a_stalled_sample_has_its_missing_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stalled pre-relaxation is ``missing`` with the stall code; its record is summarised."""
    stall_on(monkeypatch, wants_ts=True, times=1)
    _, data = ran(toy_plan(), tmp_path / "s.sqlite")
    (entry,) = missing_trajectories(data)
    assert entry.missing_reason == STALL
    assert data.run_summary is not None
    (stall,) = data.run_summary.stalls
    assert (stall.node_id, stall.template_id, stall.code) == ("TSn", "TSn1", STALL)
    assert (stall.budget_kind, stall.budget_s, stall.last_gap_s) == ("inactivity", 90.0, 90.25)
    assert b'"wall_time_s"' not in canonical_run_data_json(data)


def test_a_graft_stall_is_summarised_with_null_budgets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A graft stall is known only from its fallback attempt's code."""
    stall_on(monkeypatch, wants_ts=True, times=1)
    monkeypatch.setattr(module, "run_species", lambda s, r, st: wiring.fake_species(-1.0))
    record, data = ran(candidate_plan(), tmp_path / "s.sqlite")
    assert record.stalls == []
    assert record.nodes["ts"].reason_code == "stopped:graft_pre_relax_stall"
    assert data.run_summary is not None
    (stall,) = data.run_summary.stalls
    assert (stall.node_id, stall.code, stall.stage_kind) == (
        "ts",
        "graft_pre_relax_stall",
        "constrained_preopt",
    )
    assert (stall.sample_index, stall.budget_kind, stall.budget_s, stall.last_gap_s) == (
        None,
        None,
        None,
        None,
    )


@pytest.mark.parametrize("where", ["exclusion", "attempt"])
def test_a_record_stall_marks_only_its_missing_row(tmp_path: Path, where: str) -> None:
    """The ``RunRecord`` path: the exclusion or attempt code; other missing rows have none."""
    path = tmp_path / "stub.sqlite"
    put(path, {})
    data = stub_record().model_dump(mode="json")
    unit = data["runs"][0]
    gone = unit["samples"][1]
    gone["pre_relax_key"] = "e" * 64
    other = {**gone, "sample_index": 2, "pre_relax_key": "f" * 64}
    unit["samples"].append(other)
    if where == "exclusion":
        unit["ensemble"]["excluded"] = [{"index": 1, "source": gone["source"], "reason": STALL}]
        expected = STALL
    else:
        gone["template_id"] = "t1__r=ethyl"
        unit["fallback"]["attempts"].insert(
            0,
            {
                "template_id": "t1__r=ethyl",
                "rank": 1,
                "outcome": "stopped",
                "reason": "optimizer_worker_died",
                "wall_time_s": 0.0,
            },
        )
        expected = "optimizer_worker_died"
    with ArtifactStore(path) as store:
        exported = export_run_data(RunRecord.model_validate(data), store)
    reasons = {
        t.stage_key: t.missing_reason
        for t in missing_trajectories(exported)
        if t.kind == "pre_relax"
    }
    assert reasons == {"e" * 64: expected, "f" * 64: None}
    text = canonical_run_data_json(exported)
    assert text.count(b'"missing_reason"') == 1
