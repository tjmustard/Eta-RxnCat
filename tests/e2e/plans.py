"""The v0.6.0 Tier 4 harness YAMLs as ``RunPlan``s (v0.8.0 slice 07, mission R26, R58).

``harness_to_plan`` reads a Tier 4 YAML as a user would and builds the reaction graph and the plan
around it. It reads nothing from ``t4.py`` or the fixture loader and holds no harness constant: an
input the YAML does not hold (a start for a pathway without ``start_xyz``, conformer options for a
species without them) is a caller argument.

The graph has one node per species (priority 1), one TS node per pathway (id and template id the
``ts_id``) and, when the YAML has it, the downstream node. A species component is labelled with its
species id and is in ``AddHs(smiles)`` atom order; seed geometries stay as the files give them.
"""

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from e2e_env import engine_for

from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.core import (
    Component,
    MolecularState,
    ReactionGraph,
    ReactionNode,
    RunPlan,
    SpeciesBinding,
    TemplateGeometry,
    TSBinding,
    TSEnsembleOptions,
    TSTemplateBinding,
)
from eta_rxncat.orchestrator.run_plan import smiles_ordered

ENGINE_NAMES = {"gfn2": "xtb", "uma": "uma"}
"""Plan engine name -> the ``e2e_env`` level definition."""


def harness_to_plan(
    path: str | Path,
    engine: str,
    *,
    starts: Mapping[str, MolecularState] | None = None,
    conformer_options: Mapping[str, ConformerOptions] | None = None,
) -> RunPlan:
    """Build the plan of one Tier 4 fixture YAML at one engine's level of theory.

    Args:
        path: The fixture YAML (``schema: 1``); files it names are relative to it.
        engine: ``"gfn2"`` or ``"uma"``.
        starts: TS start per pathway label, used for a pathway with no ``start_xyz``.
        conformer_options: Options per species id; a species not named here keeps the YAML's
            ``conformer_options``, else eta's default.

    Returns:
        The plan, with its graph.

    Raises:
        ValueError: An unknown engine, a wrong schema, or a pathway with neither a ``start_xyz``
            nor a supplied start.
    """
    if engine not in ENGINE_NAMES:
        raise ValueError(f"engine must be one of {sorted(ENGINE_NAMES)}, got {engine!r}")
    path = Path(path)
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1:
        raise ValueError(f"{path}: schema must be 1")
    starts = starts or {}
    options = conformer_options or {}
    nodes: list[ReactionNode] = []
    bindings: list[SpeciesBinding] = []
    ts: list[TSBinding] = []
    reactants = [str(s["species_id"]) for s in data["species"]]

    for block in data["species"]:
        species_id = str(block["species_id"])
        seeds = [_read_xyz(path.parent / rel, block) for rel in block.get("seed_xyz", [])]
        if not seeds:
            raise ValueError(f"{path}: species {species_id} has no seed_xyz to place in the graph")
        node, binding = _species_node(
            species_id, species_id, "reactant", 1, None, block, seeds, options
        )
        nodes.append(node)
        bindings.append(binding)

    for block in data["pathways"]:
        label, ts_id = str(block["pathway"]), str(block["ts_id"])
        if "start_xyz" in block:
            start = _read_xyz(path.parent / block["start_xyz"], block)
        elif label in starts:
            start = starts[label]
        else:
            raise ValueError(
                f"{path}: pathway {label!r} has no start_xyz and no start was supplied"
            )
        nodes.append(
            ReactionNode(
                id=ts_id,
                label=ts_id,
                kind="transition_state",
                priority=1,
                pathway=label,
                templates=[_template(ts_id, start, None)],
            )
        )
        ts.append(
            TSBinding(
                node_id=ts_id,
                templates=[
                    TSTemplateBinding(
                        template_id=ts_id,
                        forming_bonds=[tuple(pair) for pair in block["forming_bonds"]],
                        constrained_core=list(block["active_atom_indices"]),
                    )
                ],
                reactant_node_ids=reactants,
            )
        )

    down = data.get("downstream_exo_minor")
    if down is not None:
        seed = _read_xyz(path.parent / down["xyz"], down)
        node, binding = _species_node(
            str(down["node_id"]),
            str(down["species_id"]),
            "product",
            int(down["priority"]),
            str(down["pathway"]),
            down,
            [seed],
            options,
        )
        nodes.append(node)
        bindings.append(binding)

    rules = [data["pruning_rule"]] if "pruning_rule" in data else []
    graph = ReactionGraph.model_validate(
        {
            "schema_version": 1,
            "name": str(data["fixture"]),
            "nodes": nodes,
            "pathway_pruning_rules": rules,
        }
    )
    stage, runtime = engine_for(ENGINE_NAMES[engine])
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": graph,
            "levels": [
                {
                    "id": engine,
                    "engine_stage": stage,
                    "engine_runtime": runtime,
                    "optimizer": "geometric",
                }
            ],
            "opt_level_ids": [engine],
            "species": bindings,
            "ts": ts,
            "ensemble_options": TSEnsembleOptions(),
            "selectivity_kind": data["selectivity"]["kind"] if "selectivity" in data else None,
        }
    )


def _species_node(
    node_id: str,
    species_id: str,
    kind: str,
    priority: int,
    pathway: str | None,
    block: Mapping[str, Any],
    seeds: list[MolecularState],
    options: Mapping[str, ConformerOptions],
) -> tuple[ReactionNode, SpeciesBinding]:
    """A species node (its component in ``AddHs`` order) and the binding with its raw seeds."""
    smiles = str(block["smiles"])
    supplied = options.get(species_id)
    chosen = (
        supplied.model_dump() if supplied is not None else dict(block.get("conformer_options", {}))
    )
    node = ReactionNode.model_validate(
        {
            "id": node_id,
            "label": species_id,
            "kind": kind,
            "priority": priority,
            "pathway": pathway,
            "templates": [_template("t1", smiles_ordered(seeds[0], smiles), species_id)],
        }
    )
    binding = SpeciesBinding(
        node_id=node_id,
        template_id="t1",
        component_index=0,
        smiles=smiles,
        seed_geometries=seeds,
        conformer_options=chosen,
    )
    return node, binding


def _template(template_id: str, state: MolecularState, label: str | None) -> TemplateGeometry:
    return TemplateGeometry(
        id=template_id, rank=1, components=[Component(state=state, count=1, label=label)]
    )


def _read_xyz(path: Path, block: Mapping[str, Any]) -> MolecularState:
    """Read an XYZ file (count, comment, ``symbol x y z`` rows) with the block's charge and spin."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = [line.split() for line in lines[2 : 2 + int(lines[0].split()[0])]]
    return MolecularState(
        symbols=[row[0] for row in rows],
        coordinates=[[float(x) for x in row[1:4]] for row in rows],
        charge=int(block["charge"]),
        spin_multiplicity=int(block["spin_multiplicity"]),
    )
