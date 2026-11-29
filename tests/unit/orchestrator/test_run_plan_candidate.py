"""``plan_from_candidate`` on a real v0.7.0 enumerated candidate (v0.8.0, slice 07).

The inputs are the v0.7.0 E2E enumeration (``v070_enumeration.yaml``): ethyl grafted onto both
TS1a pathways and onto cyclopropene.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

from v070 import ENUMERATION_YAML, enumerate_one

from eta_rxncat.core import (
    EnumeratedCandidate,
    EnumerationPlan,
    RunPlan,
    SpeciesBinding,
    TSBinding,
    TSEnsembleOptions,
    TSTemplateBinding,
)
from eta_rxncat.orchestrator import TSRecipe, enumerated_pathway_inputs
from eta_rxncat.orchestrator.run_plan import bind_plan, plan_from_candidate, smiles_ordered

CENTERS = [7]
SMILES = {"cyclopentadiene": "C1=CCC=C1", "cyclopropene": "C1=CC1"}


def base_plan(plan: EnumerationPlan) -> RunPlan:
    """A plan of the reference graph: both reactants and both TS nodes, in ``AddHs`` order."""
    nodes = []
    for node in plan.reference_graph.nodes:
        if node.id in SMILES:
            (template,) = node.templates
            (component,) = template.components
            state = smiles_ordered(component.state, SMILES[node.id])
            template = template.model_copy(
                update={"components": [component.model_copy(update={"state": state})]}
            )
            node = node.model_copy(update={"templates": [template]})
        nodes.append(node)
    graph = plan.reference_graph.model_copy(update={"nodes": nodes})
    species = [
        SpeciesBinding(
            node_id=node_id,
            template_id=node_id,
            component_index=0,
            smiles=smiles,
            conformer_options={"n_embed": 7},
        )
        for node_id, smiles in SMILES.items()
    ]
    ts = [
        TSBinding(
            node_id=node_id,
            templates=[
                TSTemplateBinding(
                    template_id=node_id,
                    forming_bonds=[(1, 2), (3, 5)],
                    constrained_core=[0, 1, 2, 3, 4, 5],
                    orientation_centers=CENTERS,
                )
            ],
            reactant_node_ids=list(SMILES),
        )
        for node_id in ("TS1a_n", "TS1a_x")
    ]
    return RunPlan(
        schema_version=1,
        # The v0.7.0 endo/exo pathways are scored as % de (CHANGELOG [0.7.0]); lead ruling A.
        selectivity_kind="de",
        graph=graph,
        levels=[
            {
                "id": "low",
                "engine_stage": {
                    "kind": "geometry_opt",
                    "engine": "xtb_subprocess",
                    "method": "gfn2",
                },
            }
        ],
        opt_level_ids=["low"],
        species=species,
        ts=ts,
        ensemble_options=TSEnsembleOptions(),
    )


@pytest.fixture(scope="module")
def inputs() -> tuple[EnumerationPlan, EnumeratedCandidate]:
    """The enumeration plan and its ethyl candidate."""
    loaded, candidate = enumerate_one("ethyl")
    assert candidate.status == "ok", (ENUMERATION_YAML, candidate.detail)
    return loaded.plan, candidate


def test_plan_from_candidate_binds(inputs: tuple[EnumerationPlan, EnumeratedCandidate]) -> None:
    """The candidate's plan validates, binds, and carries the enumeration's seed inputs."""
    enumeration_plan, candidate = inputs
    base = base_plan(enumeration_plan)
    plan = plan_from_candidate(candidate, enumeration_plan, base)
    assert (plan.levels, plan.ensemble_options) == (base.levels, base.ensemble_options)
    assert plan.candidate == candidate
    assert plan.selectivity_kind == base.selectivity_kind
    bound = bind_plan(plan)
    for node_id, face in (("TS1a_n", (1, 1)), ("TS1a_x", (-1, -1))):
        template = bound.ts[node_id].templates[0]
        template_id = f"{node_id}__ethyl"
        expected = enumerated_pathway_inputs(
            candidate,
            node_id,
            template_id,
            TSRecipe(name="low", engine_stage=base.levels[0].engine_stage, ts_optimizer=None),  # type: ignore[arg-type]
            lambda _: {},
        )
        assert template.template_id == template_id
        assert template.spec.start == expected.seed.start
        assert template.spec.forming_bonds == expected.seed.forming_bonds
        assert template.core_indices == tuple(expected.core_indices)
        assert template.expected_face == face
        assert template.orientation_centers == (7,)


def test_plan_from_candidate_substituted_reactant(
    inputs: tuple[EnumerationPlan, EnumeratedCandidate],
) -> None:
    """The grafted reactant binds its perceived SMILES with no seed; the other keeps its binding."""
    enumeration_plan, candidate = inputs
    base = base_plan(enumeration_plan)
    plan = plan_from_candidate(candidate, enumeration_plan, base)
    bound = bind_plan(plan)
    (changed,) = bound.species["cyclopropene"]
    assert changed.template_id == "cyclopropene__ethyl"
    assert changed.spec.smiles == "CCC1C=C1"
    assert changed.spec.seed_geometries == ()
    assert changed.spec.conformer_options.n_embed == 7
    (kept,) = bound.species["cyclopentadiene"]
    assert (kept.template_id, kept.spec.smiles) == ("cyclopentadiene", "C1=CCC=C1")
    key = bound.ts["TS1a_n"].reactant_key
    assert key == (("C1=CCC=C1", 1), ("CCC1C=C1", 1))


@pytest.mark.parametrize("missing", ["species", "ts"])
def test_plan_from_candidate_refuses_a_missing_base_binding(
    missing: str, inputs: tuple[EnumerationPlan, EnumeratedCandidate]
) -> None:
    """A substituted node with no base binding is refused."""
    enumeration_plan, candidate = inputs
    base = base_plan(enumeration_plan)
    update = (
        {"species": [b for b in base.species if b.node_id != "cyclopropene"]}
        if missing == "species"
        else {"ts": [b for b in base.ts if b.node_id != "TS1a_n"]}
    )
    with pytest.raises(ValueError, match="base plan has no"):
        plan_from_candidate(candidate, enumeration_plan, base.model_copy(update=update))


def test_plan_from_candidate_refuses_a_candidate_that_is_not_ok(
    inputs: tuple[EnumerationPlan, EnumeratedCandidate],
) -> None:
    """Only an ``ok`` candidate has a graph to plan."""
    enumeration_plan, candidate = inputs
    bad = candidate.model_copy(update={"status": "unmappable", "graph": None, "detail": "x"})
    with pytest.raises(ValueError, match="not 'ok'"):
        plan_from_candidate(bad, enumeration_plan, base_plan(enumeration_plan))
