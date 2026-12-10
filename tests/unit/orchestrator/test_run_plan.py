"""The plan binder and loader (v0.8.0, slice 07): twelve closed refusals, one entry point each.

Five codes are raised by ``load_run_plan`` from the raw mapping, so each is driven through a plan
file and checked to agree with the contracts' own ``ValidationError``; seven are raised by
``bind_plan`` on a validated ``RunPlan`` (mission R51, R52).
"""

import copy
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError

import eta_rxncat.orchestrator.run_plan as module
from eta_rxncat.core import CODE_PATTERN, RunPlan, StageConfig
from eta_rxncat.orchestrator.run_plan import (
    BoundPlan,
    PlanBindingError,
    bind_plan,
    load_run_plan,
)

CLOSED_CODES = {
    "unbound_node",
    "unknown_level",
    "binding_atom_order_mismatch",
    "charged_run_not_supported_v080",
    "cycle_not_alternating",
    "cycle_unknown_node",
    "composition_mismatch",
    "ts_binding_missing_rank1",
    "reactant_priority_after_ts",
    "duplicate_level",
    "duplicate_cycle",
    "duplicate_binding",
    "selectivity_atom_out_of_range",  # v0.10.0, R3 (the three below)
    "selectivity_atom_duplicate",
    "frozen_atoms_cover_all",
    "seeds_only_without_seed",  # v0.10.1
    "breaking_bond_out_of_range",  # v0.10.4, R7 and R8 (the ten below)
    "breaking_bond_self",
    "breaking_bond_duplicate",
    "breaking_bond_is_forming",
    "allowed_h_move_out_of_range",
    "allowed_h_move_not_h",
    "allowed_h_move_partner_element",
    "allowed_h_move_same_partner",
    "allowed_h_move_not_active",
    "allowed_h_move_duplicate",
    "open_shell_run_not_supported_v0105",  # v0.10.5, ADR-0102 (the six below)
    "charged_run_not_supported_v070",
    "level_engine_neutral_only",
    "charged_ts_sampling_not_supported_v0105",
    "charged_graph_sampling_not_supported_v0105",
    "graph_key_charge_conflict",
    "bond_motion_without_breaking_bonds",  # v0.10.5, ADR-0103 (G-E bind rules, two)
    "bond_motion_partial_opt_in",
}

RETIRED_CODES = {"charged_run_not_supported_v080"}
"""Closed codes ``bind_plan`` no longer raises (v0.10.5 lifts the charged refusal); they stay in
the closed set, so a record that carries one still reads."""

H2: dict[str, Any] = {
    "symbols": ["H", "H"],
    "coordinates": [[0.0, 0.0, 0.0], [0.74, 0.0, 0.0]],
    "charge": 0,
    "spin_multiplicity": 1,
}
H4: dict[str, Any] = {
    "symbols": ["H", "H", "H", "H"],
    "coordinates": [[0.0, 0.0, 0.0], [0.9, 0.0, 0.0], [0.0, 0.9, 0.0], [0.9, 0.9, 0.0]],
    "charge": 0,
    "spin_multiplicity": 1,
}


def template(template_id: str, state: dict[str, Any], rank: int = 1) -> dict[str, Any]:
    """A one-component template."""
    return {"id": template_id, "rank": rank, "components": [{"state": state, "count": 1}]}


def node(
    node_id: str, kind: str, templates: list[dict[str, Any]], priority: int = 1
) -> dict[str, Any]:
    """A graph node."""
    return {
        "id": node_id,
        "label": node_id,
        "kind": kind,
        "priority": priority,
        "templates": templates,
    }


def plan_dict() -> dict[str, Any]:
    """A valid plan: H2 + H2 over one intermediate and one TS (all H2 and H4)."""
    graph = {
        "schema_version": 1,
        "name": "toy",
        "nodes": [
            node("R", "reactant", [template("a", H2)]),
            node("I", "intermediate", [template("a", H4)]),
            node("T", "transition_state", [template("a", H4), template("b", H4, 2)], 2),
            node("P", "product", [template("a", H2)], 2),
        ],
    }
    species = [
        {"node_id": n, "template_id": "a", "component_index": 0, "smiles": s}
        for n, s in (("R", "[H][H]"), ("I", "[H][H].[H][H]"), ("P", "[H][H]"))
    ]
    return {
        "schema_version": 1,
        "graph": graph,
        "levels": [
            {
                "id": "low",
                "engine_stage": {
                    "kind": "geometry_opt",
                    "engine": "xtb_subprocess",
                    "method": "gfn2",
                },
            }
        ],
        "opt_level_ids": ["low"],
        "species": species,
        "ts": [
            {
                "node_id": "T",
                "templates": [
                    {"template_id": "a", "forming_bonds": [[1, 2]], "constrained_core": [1, 2]},
                    {"template_id": "b", "forming_bonds": [[0, 3]], "constrained_core": [0, 3]},
                ],
                "reactant_node_ids": ["R"],
            }
        ],
        "ensemble_options": {},
        "cycles": [
            {
                "id": "c1",
                "states": [
                    {"node_id": "I", "kind": "intermediate"},
                    {"node_id": "T", "kind": "transition_state"},
                ],
                "overall_reactants": [{"node_id": "R", "count": 2}],
                "overall_products": [{"node_id": "P", "count": 2}],
            }
        ],
    }


def write(tmp_path: Path, data: Any, name: str = "plan.yaml") -> Path:
    """Write a plan file."""
    path = tmp_path / name
    text = json.dumps(data) if path.suffix == ".json" else yaml.safe_dump(data)
    path.write_text(text, encoding="utf-8")
    return path


def plan_of(change: Callable[[dict[str, Any]], None]) -> RunPlan:
    """A validated plan after ``change``."""
    data = plan_dict()
    change(data)
    return RunPlan.model_validate(data)


# --- a valid plan ----------------------------------------------------------------------------


def test_bind_valid_plan_constructs_no_engine_and_opens_no_store(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A valid plan binds with no engine built and no store opened; the bound fields are right."""

    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("binding is pure")

    monkeypatch.setattr("eta_rxncat.orchestrator.species.build_engine", refuse)
    monkeypatch.setattr("eta_rxncat.store.ArtifactStore.__init__", refuse)
    bound = bind_plan(plan_of(lambda _: None))
    assert isinstance(bound, BoundPlan)
    assert bound.tiers == (("I", "R"), ("P", "T"))
    assert set(bound.species) == {"R", "I", "P"}
    (r,) = bound.species["R"]
    assert (r.spec.species_id, r.spec.smiles, r.count) == ("R", "[H][H]", 1)
    ts = bound.ts["T"]
    assert [t.template_id for t in ts.templates] == ["a", "b"]
    assert ts.reactant_key == (("[H][H]", 1),)
    first = ts.templates[0]
    assert first.spec.ts_id == "a"
    assert first.spec.start.active_atom_indices == [1, 2]
    assert first.spec.forming_bonds == ((1, 2),)
    assert first.core_indices == (1, 2)
    assert bound.cycles == tuple(bound.plan.cycles)
    level = bound.levels["low"]
    assert level.stage("frequency").kind == "frequency"
    frozen = level.stage("constrained_preopt", [1, 2])
    assert frozen == StageConfig(
        kind="constrained_preopt",
        engine="xtb_subprocess",
        method="gfn2",
        frozen_atom_indices=[1, 2],
    )


def test_codes_are_the_closed_set() -> None:
    """The module raises exactly the closed codes of the missions, less the retired ones."""
    source = Path(str(module.__file__)).read_text(encoding="utf-8")
    raised = set(re.findall(r'PlanBindingError\(\s*"([a-z0-9_]+)"', source))
    assert RETIRED_CODES <= CLOSED_CODES
    assert raised == CLOSED_CODES - RETIRED_CODES


# --- the five codes of load_run_plan ---------------------------------------------------------


def _drop_species(data: dict[str, Any]) -> None:
    del data["species"][1]


def _unknown_level(data: dict[str, Any]) -> None:
    data["opt_level_ids"] = ["high/er"]


def _no_rank1(data: dict[str, Any]) -> None:
    del data["ts"][0]["templates"][0]


def _not_alternating(data: dict[str, Any]) -> None:
    data["cycles"][0]["states"].reverse()


def _unknown_node(data: dict[str, Any]) -> None:
    data["cycles"][0]["overall_products"][0]["node_id"] = "Z"


RAW_CASES = {
    "unbound_node": (_drop_species, "unbound_node:I"),
    "unknown_level": (_unknown_level, "unknown_level:high_er"),
    "ts_binding_missing_rank1": (_no_rank1, "ts_binding_missing_rank1:T"),
    "cycle_not_alternating": (_not_alternating, "cycle_not_alternating:c1"),
    "cycle_unknown_node": (_unknown_node, "cycle_unknown_node:c1:Z"),
}


@pytest.mark.parametrize("name", list(RAW_CASES))
def test_load_run_plan_refuses(name: str, tmp_path: Path) -> None:
    """Each of the five raw codes comes from ``load_run_plan`` on a plan file."""
    change, code = RAW_CASES[name]
    data = plan_dict()
    change(data)
    with pytest.raises(PlanBindingError) as info:
        load_run_plan(write(tmp_path, data))
    assert info.value.code == code
    assert re.match(CODE_PATTERN, code)


@pytest.mark.parametrize("name", list(RAW_CASES))
def test_model_refuses_the_same_mapping(name: str) -> None:
    """For each raw code the contracts refuse the same mapping too (agreement)."""
    data = plan_dict()
    RAW_CASES[name][0](data)
    with pytest.raises(ValidationError):
        RunPlan.model_validate(data)


def test_load_run_plan_ts_node_without_binding_is_unbound(tmp_path: Path) -> None:
    """A TS node with no TS binding is ``unbound_node``."""
    data = plan_dict()
    data["ts"] = []
    with pytest.raises(PlanBindingError) as info:
        load_run_plan(write(tmp_path, data))
    assert info.value.code == "unbound_node:T"


def test_load_run_plan_first_failure_wins(tmp_path: Path) -> None:
    """The raw checks run in order: an unknown level is reported first."""
    data = plan_dict()
    for change in (_unknown_level, _drop_species, _no_rank1, _not_alternating):
        change(data)
    with pytest.raises(PlanBindingError) as info:
        load_run_plan(write(tmp_path, data))
    assert info.value.code == "unknown_level:high_er"


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d.update(levels="low"),
        lambda d: d.update(species={"node_id": "R"}),
        lambda d: d["ts"][0]["templates"].__setitem__(0, {"template_id": "zz"}),
        lambda d: d["species"].append({**d["species"][0], "node_id": "Q"}),
        lambda d: d.update(cycles=[{"id": 3}]),
        lambda d: d["cycles"][0]["states"][0].update(kind="banana"),
        lambda d: d.pop("graph"),
        lambda d: d["graph"]["nodes"][0].update(priority=0),
    ],
)
def test_load_run_plan_other_defects_stay_validation_errors(
    change: Callable[[dict[str, Any]], None], tmp_path: Path
) -> None:
    """Every other defect, or a field of the wrong shape, is the contracts' own error."""
    data = plan_dict()
    change(data)
    with pytest.raises(ValidationError):
        load_run_plan(write(tmp_path, data))


def test_load_run_plan_refuses_non_mapping_and_duplicate_keys(tmp_path: Path) -> None:
    """A non-mapping file, a repeated key and an unknown extension are refused."""
    with pytest.raises(ValidationError):
        load_run_plan(write(tmp_path, [1, 2]))
    path = tmp_path / "twice.yaml"
    path.write_text("schema_version: 1\nschema_version: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate key"):
        load_run_plan(path)
    with pytest.raises(ValueError, match="unsupported extension"):
        load_run_plan(tmp_path / "plan.txt")


# --- loading embeds every path ----------------------------------------------------------------


@pytest.mark.parametrize("suffix", [".yaml", ".json"])
def test_load_run_plan_embeds_graph_and_seeds(suffix: str, tmp_path: Path) -> None:
    """``graph_path`` and ``seed_xyz`` are embedded and no path survives in the dump."""
    inputs = tmp_path / "inputs"
    inputs.mkdir()
    data = plan_dict()
    write(inputs, data.pop("graph"), f"graph{suffix}")
    (inputs / "seed.xyz").write_text("2\nc\nH 0 0 0\nH 0.8 0 0\n", encoding="utf-8")
    data["graph_path"] = f"inputs/graph{suffix}"
    data["species"][0]["seed_xyz"] = ["inputs/seed.xyz"]
    plan = load_run_plan(write(tmp_path, data, f"plan{suffix}"))
    (seed,) = plan.species[0].seed_geometries
    assert seed.symbols == ["H", "H"]
    assert seed.coordinates[1] == [0.8, 0.0, 0.0]
    assert (seed.charge, seed.spin_multiplicity) == (0, 1)
    dump = plan.model_dump_json()
    for text in ("graph_path", "seed_xyz", "inputs/", "seed.xyz", str(tmp_path)):
        assert text not in dump
    assert RunPlan.model_validate_json(dump) == plan


def test_load_run_plan_leaves_ambiguous_paths_to_the_model(tmp_path: Path) -> None:
    """A plan with both ``graph`` and ``graph_path`` is refused, never merged."""
    data = plan_dict()
    data["graph_path"] = "graph.yaml"
    with pytest.raises(ValidationError, match="graph_path"):
        load_run_plan(write(tmp_path, data))


def test_load_run_plan_bad_xyz_is_a_value_error(tmp_path: Path) -> None:
    """A truncated XYZ file is a ``ValueError``."""
    (tmp_path / "bad.xyz").write_text("2\nc\nH 0 0 0\n", encoding="utf-8")
    data = plan_dict()
    data["species"][0]["seed_xyz"] = ["bad.xyz"]
    with pytest.raises(ValueError, match="XYZ"):
        load_run_plan(write(tmp_path, data))


# --- the seven codes of bind_plan -------------------------------------------------------------


def _expect(change: Callable[[dict[str, Any]], None], code: str) -> None:
    plan = plan_of(change)
    with pytest.raises(PlanBindingError) as info:
        bind_plan(plan)
    assert info.value.code == code


def test_bind_plan_duplicate_level() -> None:
    """``bind_plan`` refuses two levels sharing an id."""
    _expect(lambda d: d["levels"].append(copy.deepcopy(d["levels"][0])), "duplicate_level:low")


def test_bind_plan_duplicate_cycle() -> None:
    """``bind_plan`` refuses two cycles sharing an id."""
    _expect(lambda d: d["cycles"].append(copy.deepcopy(d["cycles"][0])), "duplicate_cycle:c1")


@pytest.mark.parametrize("kind", ["ts", "species"])
def test_bind_plan_duplicate_binding(kind: str) -> None:
    """``bind_plan`` refuses two TS bindings of a node, or two bindings of one component."""
    node_id = {"ts": "T", "species": "R"}[kind]
    _expect(lambda d: d[kind].append(copy.deepcopy(d[kind][0])), f"duplicate_binding:{node_id}")


@pytest.mark.parametrize(
    "smiles",
    ["[HH].[HH]", "C", "not a smiles", "[H][H].[H].[H]"],
    ids=["other-bonds", "other-elements", "unparsable", "unbonded"],
)
def test_bind_plan_binding_atom_order_mismatch(smiles: str) -> None:
    """``bind_plan`` refuses SMILES whose atoms or bonds are not the component's."""
    target = 0 if smiles == "[HH].[HH]" else 1
    node_id = ("R", "I")[target]
    _expect(
        lambda d: d["species"][target].update(smiles=smiles),
        f"binding_atom_order_mismatch:{node_id}:a:0",
    )


def test_bind_plan_atom_order_of_the_right_molecule() -> None:
    """Same formula, atoms out of order: the order is refused even though the molecule fits."""
    carbon_last = {
        "symbols": ["H", "H", "H", "H", "C"],
        "coordinates": [
            [0.63, 0.63, 0.63],
            [-0.63, -0.63, 0.63],
            [-0.63, 0.63, -0.63],
            [0.63, -0.63, -0.63],
            [0.0, 0.0, 0.0],
        ],
        "charge": 0,
        "spin_multiplicity": 1,
    }

    def change(data: dict[str, Any]) -> None:
        data["graph"]["nodes"][0]["templates"][0] = template("a", carbon_last)
        data["species"][0]["smiles"] = "C"
        data["cycles"] = []

    _expect(change, "binding_atom_order_mismatch:R:a:0")


def test_bind_plan_charged_closed_shell_binds() -> None:
    """``bind_plan`` accepts a charged closed-shell component (v0.10.5, TJ Q-J1 A, 12-01)."""

    def change(data: dict[str, Any]) -> None:
        charged = {**H2, "symbols": ["H"], "coordinates": [[0.0, 0.0, 0.0]], "charge": 1}
        data["graph"]["nodes"].append(node("X", "off_cycle_sink", [template("a", charged)]))
        data["species"].append(
            {"node_id": "X", "template_id": "a", "component_index": 0, "smiles": "[H+]"}
        )

    bound = bind_plan(plan_of(change))
    assert [item.spec.charge for item in bound.species["X"]] == [1]


def test_bind_plan_open_shell_is_refused() -> None:
    """``bind_plan`` refuses an open-shell component (v0.10.5 code)."""

    def change(data: dict[str, Any]) -> None:
        radical = {**H2, "symbols": ["H"], "coordinates": [[0.0, 0.0, 0.0]], "spin_multiplicity": 2}
        data["graph"]["nodes"].append(node("X", "off_cycle_sink", [template("a", radical)]))
        data["species"].append(
            {"node_id": "X", "template_id": "a", "component_index": 0, "smiles": "[H]"}
        )

    _expect(change, "open_shell_run_not_supported_v0105:X")


@pytest.mark.parametrize(
    ("change", "state"),
    [
        (lambda c: c["states"][1].update(free_species=[{"node_id": "R", "count": 1}]), "T"),
        (lambda c: c["overall_products"][0].update(count=1), "overall"),
    ],
)
def test_bind_plan_composition_mismatch(
    change: Callable[[dict[str, Any]], None], state: str
) -> None:
    """``bind_plan`` refuses an unbalanced state or overall reaction."""
    _expect(lambda d: change(d["cycles"][0]), f"composition_mismatch:c1:{state}")


def test_bind_plan_reactant_priority_after_ts() -> None:
    """``bind_plan`` refuses a reactant that runs after its TS."""

    def change(data: dict[str, Any]) -> None:
        data["graph"]["nodes"][0]["priority"] = 3

    _expect(change, "reactant_priority_after_ts:T:R")


def test_bind_plan_reactant_in_the_ts_tier_is_allowed() -> None:
    """A reactant in the TS's own tier binds."""

    def change(data: dict[str, Any]) -> None:
        data["graph"]["nodes"][0]["priority"] = 2

    bind_plan(plan_of(change))


def test_bind_plan_duplicates_come_before_chemistry() -> None:
    """A duplicate is reported before a chemistry defect."""

    def change(data: dict[str, Any]) -> None:
        data["species"][0]["smiles"] = "C"
        data["levels"].append(copy.deepcopy(data["levels"][0]))

    _expect(change, "duplicate_level:low")


# --- bindings that would be dropped are refused, without a code -------------------------------


def test_bind_plan_refuses_species_binding_on_a_ts_node() -> None:
    """A species binding that would be dropped is refused, without a code."""
    plan = plan_of(
        lambda d: d["species"].append(
            {"node_id": "T", "template_id": "a", "component_index": 0, "smiles": "[H][H].[H][H]"}
        )
    )
    with pytest.raises(ValueError, match="transition-state node") as info:
        bind_plan(plan)
    assert not isinstance(info.value, PlanBindingError)


def test_bind_plan_refuses_ts_binding_on_another_node() -> None:
    """A TS binding on a non-TS node is refused, without a code."""
    plan = plan_of(
        lambda d: d["ts"].append(
            {
                "node_id": "I",
                "templates": [{"template_id": "a", "forming_bonds": [], "constrained_core": []}],
                "reactant_node_ids": [],
            }
        )
    )
    with pytest.raises(ValueError, match="not a transition state"):
        bind_plan(plan)
