"""Run-plan and scheduler contracts (v0.8.0, slice 02): validators, round trips, codes."""

import json
import math
from typing import Any, get_args

import pytest
import yaml
from pydantic import BaseModel, ValidationError

import eta_rxncat.core as core
from eta_rxncat.core import (
    CODE_PATTERN,
    CycleSpec,
    CycleState,
    EnergeticSpanResult,
    FreeSpecies,
    GraphNodeResult,
    LevelOfTheory,
    RefineLevel,
    RunPlan,
    SchedulerRun,
    SpeciesBinding,
    TaskOutcome,
    TSBinding,
    TSTemplateBinding,
)
from eta_rxncat.review.run_data import Code

HYDROGEN: dict[str, Any] = {
    "symbols": ["H"],
    "coordinates": [[0.0, 0.0, 0.0]],
    "charge": 0,
    "spin_multiplicity": 2,
}


def template(template_id: str, rank: int = 1, n_components: int = 1) -> dict[str, Any]:
    """Return a template of ``n_components`` hydrogen atoms."""
    components = [{"state": HYDROGEN, "count": 1} for _ in range(n_components)]
    return {"id": template_id, "rank": rank, "components": components}


def graph() -> dict[str, Any]:
    """Return a graph with a reactant, an intermediate, a TS and a product node."""

    def node(node_id: str, kind: str, templates: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "id": node_id,
            "label": node_id,
            "kind": kind,
            "priority": 1,
            "templates": templates,
        }

    return {
        "schema_version": 1,
        "name": "cycle",
        "nodes": [
            node("R", "reactant", [template("a", n_components=2)]),
            node("I0", "intermediate", [template("a"), template("b", rank=2)]),
            node("T0", "transition_state", [template("a"), template("b", rank=2)]),
            node("P", "product", [template("a")]),
        ],
    }


def species(node_id: str, index: int = 0, template_id: str = "a") -> dict[str, Any]:
    """Return a species binding."""
    return {
        "node_id": node_id,
        "template_id": template_id,
        "component_index": index,
        "smiles": "[H]",
        "seed_geometries": [HYDROGEN],
        "conformer_options": {"n_conformers": 2, "x": 0.5, "flag": True},
    }


def ts_template(template_id: str = "a") -> dict[str, Any]:
    """Return a TS template binding."""
    return {
        "template_id": template_id,
        "forming_bonds": [[0, 1]],
        "constrained_core": [0],
        "expected_face": [1, -1],
        "orientation_centers": [0],
    }


def cycle(**overrides: Any) -> dict[str, Any]:
    """Return a one-pair cycle, with overrides applied."""
    data: dict[str, Any] = {
        "id": "main",
        "states": [
            {
                "node_id": "I0",
                "kind": "intermediate",
                "free_species": [{"node_id": "R", "count": 1}],
            },
            {"node_id": "T0", "kind": "transition_state"},
        ],
        "overall_reactants": [{"node_id": "R", "count": 1}],
        "overall_products": [{"node_id": "P", "count": 1}],
    }
    data.update(overrides)
    return data


def level(level_id: str) -> dict[str, Any]:
    """Return a GFN2 level."""
    return {
        "id": level_id,
        "engine_stage": {"kind": "geometry_opt", "engine": "xtb_subprocess", "method": "GFN2-xTB"},
        "engine_runtime": {"threads": 4},
        "optimizer": "geometric",
        "optimizer_options": {"maxiter": 100},
    }


def plan(**overrides: Any) -> dict[str, Any]:
    """Return a valid plan, with overrides applied."""
    data: dict[str, Any] = {
        "schema_version": 1,
        "graph": graph(),
        "levels": [level("fast"), level("fine")],
        "opt_level_ids": ["fast"],
        "refine_levels": [{"level_id": "fine", "kind": "ts_refine", "only_lowest_bool": True}],
        "gate_level_id": "fast",
        "energy_level_id": "fine",
        "species": [species("R"), species("R", 1), species("I0"), species("P")],
        "ts": [
            {
                "node_id": "T0",
                "templates": [ts_template("a"), ts_template("b")],
                "reactant_node_ids": ["I0", "R"],
            }
        ],
        "ensemble_options": {},
        "cycles": [cycle()],
    }
    data.update(overrides)
    return data


FALLBACK: dict[str, Any] = {
    "node_id": "T0",
    "attempts": [{"template_id": "a", "rank": 1, "outcome": "chosen", "wall_time_s": 1.0}],
    "chosen_template_id": "a",
    "stop_reason": None,
}


def task(**overrides: Any) -> dict[str, Any]:
    """Return a task outcome, with overrides applied."""
    data: dict[str, Any] = {
        "task_id": "t1",
        "phase": "A",
        "node_id": "I0",
        "template_id": "a",
        "level_id": "fast",
        "stage_kind": "geometry_opt",
        "status": "computed",
        "reason_code": None,
        "stage_keys": ["a" * 64],
        "engine_calls": 3,
        "rows_created": 1,
    }
    data.update(overrides)
    return data


def node_result(**overrides: Any) -> dict[str, Any]:
    """Return a node result, with overrides applied."""
    data: dict[str, Any] = {
        "node_id": "T0",
        "status": "computed",
        "template_id_used": "a",
        "fallback": FALLBACK,
        "g_hartree_by_level": {"fast": -1.5},
        "reason_code": None,
    }
    data.update(overrides)
    return data


def span(**overrides: Any) -> dict[str, Any]:
    """Return an energetic-span result, with overrides applied."""
    data: dict[str, Any] = {
        "cycle_id": "main",
        "energy_level_id": "fine",
        "temperature_k": 298.15,
        "delta_g_rxn_kcal_mol": -6.5,
        "g_rel_kcal_mol_by_state": {"I0": 0.0, "T0": 12.5},
        "energetic_span_kcal_mol": 12.5,
        "tdi_node_id": "I0",
        "tdts_node_id": "T0",
        "tdts_before_tdi_bool": False,
        "tof_span_per_s": 1.0,
        "tof_sos_per_s": 1.0,
        "x_tof_by_state": {"I0": 1.0, "T0": 1.0},
        "refused_reason": None,
        "notes_codes": ["off_cycle_sink_below_tdi:S"],
    }
    data.update(overrides)
    return data


SELECTIVITY: dict[str, Any] = {
    "ddG_dagger_kcal_mol": 1.0,
    "signed_ddG_dagger_kcal_mol": {"b_vs_a": 1.0},
    "ratio": 5.4,
    "selectivity_percent": 68.0,
    "kind": "ee",
    "major_pathway": "a",
    "temperature_k": 298.15,
    "per_pathway": {
        "a": {"G_pathway_hartree": -1.0, "n_members": 1, "n_excluded": 0, "fraction": 0.84},
        "b": {"G_pathway_hartree": -0.99, "n_members": 1, "n_excluded": 0, "fraction": 0.16},
    },
}

PRUNING: dict[str, Any] = {
    "rule_id": "r",
    "pathways": ["a", "b"],
    "ddG_dagger_kcal_mol": 1.0,
    "signed_ddG_dagger_kcal_mol": {"b_vs_a": 1.0},
    "threshold_kcal_mol": 1.5,
    "pruned_node_ids": [],
    "reason": "below_threshold",
}


def scheduler_run(**overrides: Any) -> dict[str, Any]:
    """Return a scheduler run, with overrides applied."""
    data: dict[str, Any] = {
        "schema_version": 1,
        "plan_sha256": "b" * 64,
        "eta_version": "0.7.1",
        "nodes": {"T0": node_result()},
        "tasks": [task()],
        "selectivity": SELECTIVITY,
        "pruning": [PRUNING],
        "cycles": {"main": span()},
        "inert_pruning_rule_ids": ["x"],
        "timings": {"wall_s": 12.0},
    }
    data.update(overrides)
    return data


EXAMPLES: list[tuple[type[BaseModel], dict[str, Any]]] = [
    (LevelOfTheory, level("fast")),
    (RefineLevel, {"level_id": "fine", "kind": "single_point"}),
    (SpeciesBinding, species("R")),
    (TSTemplateBinding, ts_template()),
    (TSBinding, {"node_id": "T0", "templates": [ts_template()], "reactant_node_ids": ["I0"]}),
    (FreeSpecies, {"node_id": "R", "count": 2}),
    (CycleState, {"node_id": "I0", "kind": "intermediate", "free_species": []}),
    (CycleSpec, cycle()),
    (RunPlan, plan()),
    (TaskOutcome, task()),
    (GraphNodeResult, node_result()),
    (EnergeticSpanResult, span()),
    (SchedulerRun, scheduler_run()),
]


@pytest.mark.parametrize(("model", "data"), EXAMPLES, ids=[m.__name__ for m, _ in EXAMPLES])
def test_json_round_trip(model: type[BaseModel], data: dict[str, Any]) -> None:
    """Each model survives canonical JSON and is exported."""
    parsed = model.model_validate(data)
    assert model.model_validate_json(parsed.model_dump_json()) == parsed
    assert model.__name__ in core.__all__


def test_infinite_ratio_round_trip() -> None:
    """An infinite selectivity ratio is accepted, dumped as "Infinity" and read back as inf."""
    parsed = SchedulerRun.model_validate(
        scheduler_run(selectivity={**SELECTIVITY, "ratio": math.inf})
    )
    text = parsed.model_dump_json()
    assert json.loads(text)["selectivity"]["ratio"] == "Infinity"
    reloaded = SchedulerRun.model_validate_json(text)
    assert reloaded == parsed
    assert reloaded.selectivity is not None
    assert reloaded.selectivity.ratio == math.inf


def test_run_plan_yaml_round_trip() -> None:
    """A plan survives a YAML dump and a safe load."""
    parsed = RunPlan.model_validate(plan())
    text = yaml.safe_dump(parsed.model_dump(mode="json"))
    assert RunPlan.model_validate(yaml.safe_load(text)) == parsed


def test_defaults() -> None:
    """Every default is the one the mission lists."""
    minimal = plan()
    for key in ("refine_levels", "gate_level_id", "energy_level_id", "cycles"):
        del minimal[key]
    parsed = RunPlan.model_validate(minimal)
    assert parsed.refine_levels == []
    assert parsed.gate_level_id is None
    assert parsed.energy_level_id is None
    assert parsed.cycles == []
    assert parsed.ts_fallback_bool is True
    bare = LevelOfTheory.model_validate({"id": "l", "engine_stage": level("x")["engine_stage"]})
    assert (bare.engine_runtime, bare.optimizer, bare.optimizer_options) == ({}, None, {})
    assert RefineLevel(level_id="l", kind="reoptimize").only_lowest_bool is False
    binding = SpeciesBinding(node_id="n", template_id="t", component_index=0, smiles="C")
    assert (binding.seed_geometries, binding.conformer_options) == ([], {})
    ts = TSTemplateBinding(template_id="t", forming_bonds=[], constrained_core=[])
    assert (ts.expected_face, ts.orientation_centers) == (None, [])
    assert CycleState(node_id="n", kind="intermediate").free_species == []


@pytest.mark.parametrize(("model", "data"), EXAMPLES, ids=[m.__name__ for m, _ in EXAMPLES])
def test_unknown_keys_refused(model: type[BaseModel], data: dict[str, Any]) -> None:
    """No model accepts a field the contract does not list."""
    with pytest.raises(ValidationError):
        model.model_validate({**data, "extra_field": 1})


def test_plan_valid() -> None:
    """The reference plan passes every validator."""
    RunPlan.model_validate(plan())


@pytest.mark.parametrize(
    "overrides",
    [
        {"levels": []},
        {"opt_level_ids": []},
        {"opt_level_ids": ["nope"]},
        {"refine_levels": [{"level_id": "nope", "kind": "single_point"}]},
        {"gate_level_id": "nope"},
        {"energy_level_id": "nope"},
        {"species": [species("R"), species("R", 1), species("I0"), species("P"), species("Z")]},
        {
            "species": [
                species("R"),
                species("R", 1),
                species("I0"),
                species("P"),
                species("I0", template_id="z"),
            ]
        },
        {"species": [species("R"), species("R", 1), species("I0"), species("P"), species("P", 5)]},
        # every node bound
        {"species": [species("R"), species("I0"), species("P")]},
        {"species": [species("R"), species("R", 1), species("I0", template_id="b"), species("P")]},
        {"ts": []},
        # ts bindings
        {"ts": [{"node_id": "Z", "templates": [ts_template()], "reactant_node_ids": []}]},
        {"ts": [{"node_id": "T0", "templates": [ts_template("z")], "reactant_node_ids": []}]},
        {"ts": [{"node_id": "T0", "templates": [], "reactant_node_ids": []}]},
        {"ts": [{"node_id": "T0", "templates": [ts_template("b")], "reactant_node_ids": []}]},
        {
            "ts": [
                {
                    "node_id": "T0",
                    "templates": [ts_template("a"), ts_template("a")],
                    "reactant_node_ids": [],
                }
            ]
        },
        {"ts": [{"node_id": "T0", "templates": [ts_template()], "reactant_node_ids": ["Z"]}]},
        # cycle references
        {
            "cycles": [
                cycle(
                    states=[
                        {"node_id": "Z", "kind": "intermediate"},
                        {"node_id": "T0", "kind": "transition_state"},
                    ]
                )
            ]
        },
        {
            "cycles": [
                cycle(
                    states=[
                        {
                            "node_id": "I0",
                            "kind": "intermediate",
                            "free_species": [{"node_id": "Z", "count": 1}],
                        },
                        {"node_id": "T0", "kind": "transition_state"},
                    ]
                )
            ]
        },
        {"cycles": [cycle(overall_reactants=[{"node_id": "Z", "count": 1}])]},
        {"cycles": [cycle(overall_products=[{"node_id": "Z", "count": 1}])]},
        {"schema_version": 2},
    ],
)
def test_plan_refused(overrides: dict[str, Any]) -> None:
    """Unresolved ids, unbound nodes and misordered TS bindings are refused."""
    with pytest.raises(ValidationError):
        RunPlan.model_validate(plan(**overrides))


def test_two_pair_cycle_accepted() -> None:
    """A longer alternating cycle is accepted."""
    states = cycle()["states"]
    CycleSpec.model_validate(cycle(states=states + states))


I = {"node_id": "I0", "kind": "intermediate"}  # noqa: E741
T = {"node_id": "T0", "kind": "transition_state"}


@pytest.mark.parametrize("states", [[], [I], [T, I], [I, I], [T, T], [I, T, I], [I, T, T, I]])
def test_cycle_refused(states: list[dict[str, str]]) -> None:
    """Too few, misordered or odd-length states are refused."""
    with pytest.raises(ValidationError):
        CycleSpec.model_validate(cycle(states=states))


@pytest.mark.parametrize(
    ("model", "data"),
    [
        (LevelOfTheory, {**level("l"), "engine_runtime": {"x": math.nan}}),
        (LevelOfTheory, {**level("l"), "optimizer_options": {"x": math.inf}}),
        (LevelOfTheory, {**level("l"), "optimizer": "sella"}),
        (SpeciesBinding, {**species("R"), "conformer_options": {"x": math.inf}}),
        (SpeciesBinding, {**species("R"), "component_index": -1}),
        (SpeciesBinding, {**species("R"), "component_index": True}),
        (TSTemplateBinding, {**ts_template(), "constrained_core": [1.0]}),
        (TSTemplateBinding, {**ts_template(), "forming_bonds": [[0]]}),
        (FreeSpecies, {"node_id": "R", "count": 0}),
        (FreeSpecies, {"node_id": "R", "count": "1"}),
        (TaskOutcome, task(engine_calls=-1)),
        (TaskOutcome, task(rows_created=True)),
        (TaskOutcome, task(phase="D")),
        (TaskOutcome, task(status="unbound")),
        (TaskOutcome, task(reason_code="bad/code")),
        (GraphNodeResult, node_result(reason_code="two words")),
        (GraphNodeResult, node_result(status="cached")),
        (GraphNodeResult, node_result(g_hartree_by_level={"l": math.nan})),
        (EnergeticSpanResult, span(refused_reason="a/b")),
        (EnergeticSpanResult, span(notes_codes=["ok", "no no"])),
        (EnergeticSpanResult, span(temperature_k=math.inf)),
        (EnergeticSpanResult, span(tof_sos_per_s=math.inf)),
        (EnergeticSpanResult, span(x_tof_by_state={"I0": math.nan})),
        (EnergeticSpanResult, span(g_rel_kcal_mol_by_state={"I0": math.inf})),
        (SchedulerRun, scheduler_run(timings={"wall_s": math.inf})),
        (SchedulerRun, scheduler_run(timings={"wall_s": -math.inf})),
        (SchedulerRun, scheduler_run(selectivity={**SELECTIVITY, "ratio": math.nan})),
        (SchedulerRun, scheduler_run(selectivity={**SELECTIVITY, "ratio": -math.inf})),
    ],
)
def test_field_refusals(model: type[BaseModel], data: dict[str, Any]) -> None:
    """Bad literals, non-strict ints, bad codes and non-finite floats are refused."""
    with pytest.raises(ValidationError):
        model.model_validate(data)


def test_nullable_results_accepted() -> None:
    """The nullable result fields accept ``None``."""
    SchedulerRun.model_validate(scheduler_run(selectivity=None))
    EnergeticSpanResult.model_validate(
        span(
            energetic_span_kcal_mol=None,
            tdi_node_id=None,
            tdts_node_id=None,
            tdts_before_tdi_bool=None,
            tof_span_per_s=None,
            tof_sos_per_s=None,
            refused_reason="not_exergonic",
        )
    )


def test_refused_result_without_delta_g_round_trips_as_null() -> None:
    """A refused result may carry no reaction free energy, written as JSON ``null`` (R53)."""
    result = EnergeticSpanResult.model_validate(
        span(delta_g_rxn_kcal_mol=None, refused_reason="missing_state:T0")
    )
    text = result.model_dump_json()
    assert json.loads(text)["delta_g_rxn_kcal_mol"] is None
    assert EnergeticSpanResult.model_validate_json(text) == result


def test_missing_delta_g_without_a_refusal_is_refused() -> None:
    """``None`` is not a reaction free energy unless the analysis refused (R53)."""
    with pytest.raises(ValidationError):
        EnergeticSpanResult.model_validate(span(delta_g_rxn_kcal_mol=None, refused_reason=None))


def candidate_graph(templates: tuple[str, ...] = ("a__c", "b__c")) -> dict[str, Any]:
    """``graph()`` whose TS node's templates are the candidate ``c``'s grafts."""
    data = graph()
    data["nodes"][2]["templates"] = [template(t, rank) for rank, t in enumerate(templates, 1)]
    data["edges"] = [{"source": "R", "target": "T0"}]
    return data


def candidate(**overrides: Any) -> dict[str, Any]:
    """An ``ok`` candidate ``c`` over ``candidate_graph()``."""
    data: dict[str, Any] = {
        "candidate_id": "c",
        "entry_ids_by_site": {},
        "status": "ok",
        "graph": candidate_graph(),
        "records": [],
    }
    data.update(overrides)
    return data


def candidate_plan(**overrides: Any) -> dict[str, Any]:
    """A plan built on the candidate's graph, bound to its grafts."""
    data = plan(
        graph=candidate_graph(),
        candidate=candidate(),
        ts=[
            {
                "node_id": "T0",
                "templates": [ts_template("a__c"), ts_template("b__c")],
                "reactant_node_ids": ["I0", "R"],
            }
        ],
    )
    data.update(overrides)
    return data


def two_pathway_graph(second: str = "x") -> dict[str, Any]:
    """``graph()`` with a second TS node; the two carry the pathways ``n`` and ``second``."""
    data = graph()
    data["nodes"][2]["pathway"] = "n"
    data["nodes"].append({**data["nodes"][2], "id": "T1", "label": "T1", "pathway": second})
    return data


def two_pathway_plan(**overrides: Any) -> dict[str, Any]:
    """A plan over ``two_pathway_graph()``."""
    data = plan(graph=two_pathway_graph(), selectivity_kind="de")
    data["ts"].append({**data["ts"][0], "node_id": "T1"})
    data.update(overrides)
    return data


def test_new_plan_fields_default_to_none() -> None:
    """An existing plan has no candidate and no selectivity kind (R60)."""
    parsed = RunPlan.model_validate(plan())
    assert (parsed.candidate, parsed.selectivity_kind) == (None, None)


def test_candidate_plan_accepted() -> None:
    """A candidate whose graph is the plan's validates."""
    assert RunPlan.model_validate(candidate_plan()).candidate is not None


def test_candidate_may_keep_an_unchanged_ts_node_of_the_base_plan() -> None:
    """A TS node whose templates are not all grafts may differ from the candidate's."""
    changed = candidate_graph()
    changed["nodes"][2]["templates"] = [template("a")]
    ts = [{"node_id": "T0", "templates": [ts_template()], "reactant_node_ids": []}]
    RunPlan.model_validate(candidate_plan(graph=changed, ts=ts))


def _reordered() -> dict[str, Any]:
    data = candidate_graph()
    data["nodes"] = [data["nodes"][1], data["nodes"][0], *data["nodes"][2:]]
    return data


def _other_edges() -> dict[str, Any]:
    return {**candidate_graph(), "edges": [{"source": "I0", "target": "T0"}]}


def _other_ts_node() -> dict[str, Any]:
    data = candidate_graph()
    data["nodes"][2]["label"] = "another"
    return data


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"candidate": candidate(status="unmappable", graph=None, detail="x")}, "not 'ok'"),
        ({"graph": _reordered()}, "node ids differ"),
        ({"graph": _other_edges()}, "edges differ"),
        ({"graph": _other_ts_node()}, "differs from the candidate's"),
    ],
)
def test_candidate_refusals(overrides: dict[str, Any], message: str) -> None:
    """Each disagreement between the plan graph and the candidate is refused."""
    with pytest.raises(ValidationError, match=message):
        RunPlan.model_validate(candidate_plan(**overrides))


def test_selectivity_kind_is_required_and_accepted_with_two_pathways() -> None:
    """Two TS pathway labels need a kind, and accept one."""
    assert RunPlan.model_validate(two_pathway_plan()).selectivity_kind == "de"
    with pytest.raises(ValidationError, match="selectivity_kind is required"):
        RunPlan.model_validate(two_pathway_plan(selectivity_kind=None))


@pytest.mark.parametrize(
    "data",
    [
        plan(selectivity_kind="de"),
        two_pathway_plan(graph=two_pathway_graph(second="n")),
        two_pathway_plan(selectivity_kind="bad"),
    ],
    ids=["no_pathway", "one_label", "unknown_kind"],
)
def test_selectivity_kind_refusals(data: dict[str, Any]) -> None:
    """A kind with fewer than two labels, or an unknown kind, is refused."""
    with pytest.raises(ValidationError):
        RunPlan.model_validate(data)


@pytest.mark.parametrize(
    "data", [candidate_plan(), two_pathway_plan()], ids=["candidate", "selectivity_kind"]
)
def test_new_plan_fields_round_trip(data: dict[str, Any]) -> None:
    """JSON and YAML round trips keep both new fields."""
    parsed = RunPlan.model_validate(data)
    assert parsed.candidate is not None or parsed.selectivity_kind is not None
    assert RunPlan.model_validate_json(parsed.model_dump_json()) == parsed
    text = yaml.safe_dump(parsed.model_dump(mode="json"))
    assert RunPlan.model_validate(yaml.safe_load(text)) == parsed


def test_code_pattern_equals_run_data() -> None:
    """Core may not import review, so both hold the regex; the strings must stay equal."""
    patterns = [m.pattern for m in get_args(Code)[1].metadata if hasattr(m, "pattern")]
    assert patterns == [CODE_PATTERN]
