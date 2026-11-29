"""The scheduler's review records (v0.8.0, slice 19; R61): validators, order, round trips."""

import json
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError
from test_run_plan_models import scheduler_run

from eta_rxncat.core import (
    FrequencyDispositionRecord,
    SampleKeyRecord,
    SchedulerRun,
    SpeciesUnitRecord,
    StallRecord,
    TSUnitRecord,
)

ENGINE: dict[str, Any] = {"name": "xtb_subprocess", "version": "6.8.0"}
OPTIMIZERS: list[dict[str, Any]] = [{"name": "geometric", "version": "1"}]
NODE: dict[str, Any] = {
    "node_id": "R",
    "status": "computed",
    "template_id_used": "t1",
    "fallback": None,
    "g_hartree_by_level": {"low": -1.0},
    "reason_code": None,
}


def ts_unit(node: str = "R", template: str = "t1", level: str = "low") -> dict[str, Any]:
    """A TS unit with every field set."""
    return {
        "node_id": node,
        "template_id": template,
        "level_id": level,
        "engine": ENGINE,
        "optimizers": OPTIMIZERS,
        "fallback": {
            "node_id": node,
            "attempts": [
                {
                    "template_id": template,
                    "rank": 1,
                    "outcome": "chosen",
                    "reason": None,
                    "wall_time_s": 1.5,
                }
            ],
            "chosen_template_id": template,
        },
        "ensemble": {
            "pathway": "endo",
            "temperature_k": 298.15,
            "reactant_key": [["O", 1]],
            "recipe_identity": ENGINE,
            "failed_reason": "no_member",
        },
        "samples": [
            {
                "index": 0,
                "source": "seed",
                "pre_relax_key": "a",
                "ts_opt_key": "b",
                "frequency_key": "c",
            }
        ],
        "stall_cap_reached_bool": True,
    }


def species_unit(
    node: str = "R", template: str = "t1", component: int = 0, level: str = "low"
) -> dict[str, Any]:
    """A species unit with every field set."""
    return {
        "node_id": node,
        "template_id": template,
        "component_index": component,
        "level_id": level,
        "engine": ENGINE,
        "optimizers": OPTIMIZERS,
        "stage_keys": {"geometry_opt": ["a", "b"], "frequency": ["c"]},
        "frequency_dispositions": [
            {
                "frequency_key": "c",
                "kind": "superseded_by_push",
                "reason": None,
                "superseded_by_key": "d",
            },
            {"frequency_key": "d", "kind": "dropped", "reason": "not_a_minimum"},
        ],
    }


def stall(
    node: str = "R", level: str = "low", kind: str = "geometry_opt", index: int | None = 0
) -> dict[str, Any]:
    """A stall record."""
    return {
        "node_id": node,
        "template_id": None,
        "level_id": level,
        "stage_kind": kind,
        "sample_index": index,
        "code": "optimizer_stall",
        "budget_kind": "inactivity",
        "budget_s": 90.0,
        "last_gap_s": 90.25,
        "wall_time_s": None,
    }


def record(**lists: Any) -> dict[str, Any]:
    """A scheduler run over the nodes ``R`` and ``S`` with the given lists."""
    nodes = {"R": NODE, "S": {**NODE, "node_id": "S"}}
    return scheduler_run(nodes=nodes, **lists)


@pytest.mark.parametrize(
    "lists",
    [
        {"ts_units": [ts_unit("R", level="low")]},
        {"ts_units": [ts_unit("R"), ts_unit("R", "t2"), ts_unit("S")]},
        {"species_units": [species_unit(), species_unit(component=1), species_unit("S")]},
        {
            "stalls": [
                stall(index=None),
                stall(index=0),
                stall(index=0),
                stall(index=2),
                stall("S", kind="constrained_preopt"),
            ]
        },
    ],
    ids=["one_ts", "ts", "species", "stalls_with_ties"],
)
def test_ordered_unique_lists_are_accepted(lists: dict[str, Any]) -> None:
    """Canonical order passes; stalls may tie (two components share a conformer id)."""
    SchedulerRun.model_validate(record(**lists))


@pytest.mark.parametrize(
    ("lists", "message"),
    [
        ({"ts_units": [ts_unit(), ts_unit()]}, "ts_units repeat a key"),
        ({"ts_units": [ts_unit("S"), ts_unit("R")]}, "ts_units are not in canonical order"),
        (
            {"ts_units": [ts_unit(level="mid"), ts_unit(level="low")]},
            "ts_units are not in canonical order",
        ),
        ({"species_units": [species_unit(), species_unit()]}, "species_units repeat a key"),
        (
            {"species_units": [species_unit(component=1), species_unit(component=0)]},
            "species_units are not in canonical order",
        ),
        ({"stalls": [stall(index=2), stall(index=0)]}, "stalls are not in canonical order"),
        ({"stalls": [stall(index=0), stall(index=None)]}, "stalls are not in canonical order"),
        (
            {"stalls": [stall(kind="geometry_opt"), stall(kind="constrained_preopt")]},
            "stalls are not in canonical order",
        ),
        ({"ts_units": [ts_unit("Z")]}, r"unknown nodes: \['Z'\]"),
        ({"species_units": [species_unit("Z")]}, r"unknown nodes: \['Z'\]"),
        ({"stalls": [stall("Z")]}, r"unknown nodes: \['Z'\]"),
    ],
)
def test_bad_lists_are_refused(lists: dict[str, Any], message: str) -> None:
    """Repeats, disorder and unknown nodes are refused."""
    with pytest.raises(ValidationError, match=message):
        SchedulerRun.model_validate(record(**lists))


@pytest.mark.parametrize(
    ("model", "data"),
    [
        (SampleKeyRecord, {"index": -1, "source": "seed"}),
        (SampleKeyRecord, {"index": 0, "source": "a b"}),
        (FrequencyDispositionRecord, {"frequency_key": "a", "kind": "lost"}),
        (FrequencyDispositionRecord, {"frequency_key": "a", "kind": "kept", "reason": "a b"}),
        (StallRecord, {**stall(), "code": "a b"}),
        (StallRecord, {**stall(), "budget_s": float("inf")}),
        (StallRecord, {**stall(), "stage_kind": "frequency"}),
        (TSUnitRecord, {**ts_unit(), "fallback": None}),
        (SpeciesUnitRecord, {**species_unit(), "component_index": -1}),
    ],
)
def test_field_refusals(model: type[BaseModel], data: dict[str, Any]) -> None:
    """Codes, signs, literals, finiteness and the required fallback."""
    with pytest.raises(ValidationError):
        model.model_validate(data)


def test_every_new_field_round_trips() -> None:
    """Set every new field; the JSON reads back equal."""
    full = SchedulerRun.model_validate(
        record(ts_units=[ts_unit()], species_units=[species_unit()], stalls=[stall()])
    )
    text = full.model_dump_json()
    assert SchedulerRun.model_validate_json(text) == full
    data = json.loads(text)
    assert [len(data[name]) for name in ("ts_units", "species_units", "stalls")] == [1, 1, 1]


def test_a_record_without_the_lists_is_unchanged() -> None:
    """An old record reads with empty lists and serialises without them."""
    old = SchedulerRun.model_validate(record())
    assert (old.ts_units, old.species_units, old.stalls) == ([], [], [])
    data = old.model_dump(mode="json")
    assert not {"ts_units", "species_units", "stalls"} & set(data)
    text = old.model_dump_json()
    assert SchedulerRun.model_validate_json(text).model_dump_json() == text
