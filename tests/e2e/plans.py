"""The v0.6.0 Tier 4 harness YAMLs as ``RunPlan``s, and the committed v0.8.0 E2E plans.

``harness_to_plan`` (v0.8.0 slice 07, mission R26, R58) reads a Tier 4 YAML as a user would and
builds the reaction graph and the plan around it. It reads nothing from ``t4.py`` or the fixture
loader and holds no harness constant: an input the YAML does not hold (a start for a pathway
without ``start_xyz``, conformer options for a species without them) is a caller argument.

The graph has one node per species (priority 1), one TS node per pathway (id and template id the
``ts_id``) and, when the YAML has it, the downstream node. A species component is labelled with its
species id and is in ``AddHs(smiles)`` atom order; seed geometries stay as the files give them.

The second half (slice 13) builds the six plans of ``tests/e2e/data/e2e8/`` (``COMMITTED``) and
renders them. It supplies the caller arguments from the harness's own code (the fixture's per-engine
start, ``t4.exo_graft``), so it runs no engine. ``python tests/e2e/plans.py`` rewrites the files;
``test_plans_e2e8.py`` checks that they equal what this module renders. Their provenance is in
``tests/e2e/data/e2e8/SOURCES.md``.
"""

import os
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import yaml
from e2e_env import engine_for
from fixtures import DATA, load_t4_fixture
from t4 import exo_graft

from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.core import (
    Component,
    LevelOfTheory,
    MolecularState,
    ReactionGraph,
    ReactionNode,
    RefineLevel,
    RunPlan,
    SpeciesBinding,
    StageConfig,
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


# --- The committed v0.8.0 E2E plans (slice 13) -------------------------------------------------

E2E5 = DATA / "e2e5"
E2E8 = DATA / "e2e8"
UNMAPPED_YAML = E2E5 / "t4_endo_exo_unmapped.yaml"
MAPPED_YAML = E2E5 / "t4_mapped_selectivity_pruned.yaml"
TS1A_N_YAML = E2E5 / "t3_ts1a_n_unmapped.yaml"

P1B_OPTIONS = ConformerOptions(n_embed=10, seed=42)
"""P1b_x's conformer settings, hardcoded in ``t4.py`` ``run_mapped_pair`` (mission R58)."""

DFT_LEVEL_ID = "m062x"
DFT_OPTIONS = {
    "cartesian_basis": True,
    "density_fit": True,
    "auxbasis": "def2-universal-jkfit",
    "grids_level": 3,
    "conv_tol": 1e-10,
}
"""The PySCF options resolve's PM4 measured (M06-2X/6-31G(d), 6D; ``evidence/.../PM34.md``)."""

HF13_NAME = "e2e8_hf13_ts1b_x_graft"
DFT_NAME = "e2e8_t3_ts1a_n_dft"


def pure_graft_start() -> MolecularState:
    """The exo start of the mapped pair before its run-time relaxation (mission R58).

    ``t4.grafted_exo_start`` grafts cyclobutene onto TS1a_x and then relaxes the graft on the
    engine (``relax_constrained_core``, core ``[1, 2, 3, 5]``, ``maxiter`` 200). A committed plan
    holds only the graft, with the pathway's active atoms: it is **not** the harness's relaxed
    start, which slice 14 computes on the engine.
    """
    fixture = load_t4_fixture(MAPPED_YAML)
    product = exo_graft(fixture)[0].product
    active = list(fixture.pathway("exo").active_atom_indices)
    return MolecularState.model_validate({**product.model_dump(), "active_atom_indices": active})


def tier4_unmapped_plan(engine: str) -> RunPlan:
    """The unmapped Tier 4 plan of ``engine`` (``gfn2`` or ``uma``)."""
    return harness_to_plan(UNMAPPED_YAML, engine)


def tier4_mapped_plan(engine: str) -> RunPlan:
    """The mapped, pruned Tier 4 plan of ``engine``.

    Endo starts from the engine's promoted ``m1_relaxed`` fixture, exo from the pure graft, and
    P1b_x carries ``P1B_OPTIONS``.
    """
    fixture = load_t4_fixture(MAPPED_YAML)
    starts = {
        "endo": fixture.pathway("endo").start_state(ENGINE_NAMES[engine]),
        "exo": pure_graft_start(),
    }
    return harness_to_plan(
        MAPPED_YAML, engine, starts=starts, conformer_options={"P1b_x": P1B_OPTIONS}
    )


def hf13_plan(starts: Mapping[str, MolecularState] | None = None) -> RunPlan:
    """The UMA TS1b_x graft ensemble unit: the reactants and TS1b_x of the mapped plan.

    The endo pathway, the pruning rule and P1b_x are not part of the unit. The TS start is the
    pure graft, as in the mapped plan, unless ``starts`` gives ``exo`` (mission R67: the start
    the v0.6.0 replan-3 runs stalled from, relaxed on the engine).

    Args:
        starts: TS start per pathway label, overriding ``tier4_mapped_plan("uma")``'s (endo is
            not part of the unit, so only ``exo`` changes the plan).
    """
    if starts:
        fixture = load_t4_fixture(MAPPED_YAML)
        defaults = {
            "endo": fixture.pathway("endo").start_state(ENGINE_NAMES["uma"]),
            "exo": pure_graft_start(),
        }
        plan = harness_to_plan(
            MAPPED_YAML,
            "uma",
            starts={**defaults, **starts},
            conformer_options={"P1b_x": P1B_OPTIONS},
        )
    else:
        plan = tier4_mapped_plan("uma")
    keep = {node.id for node in plan.graph.nodes if node.kind == "reactant"} | {"TS1b_x"}
    graph = ReactionGraph.model_validate(
        {
            "schema_version": plan.graph.schema_version,
            "name": HF13_NAME,
            "nodes": [node for node in plan.graph.nodes if node.id in keep],
        }
    )
    return RunPlan.model_validate(
        {
            **dict(plan),
            "graph": graph,
            "species": [b for b in plan.species if b.node_id in keep],
            "ts": [b for b in plan.ts if b.node_id in keep],
            "selectivity_kind": None,
        }
    )


def t3_dft_plan() -> RunPlan:
    """The TS1a_n ladder: UMA opt level, then DFT reoptimisation and lowest-member TS refinement.

    Reactants, TS start, forming bonds and core are ``t3_ts1a_n_unmapped.yaml``'s; the UMA level is
    the v0.5.0 and v0.6.0 Tier 3 runs'. The fixture's barrier window and literature values are
    not plan data: the run reports against them and never gates on them (mission R35).
    """
    data: dict[str, Any] = yaml.safe_load(TS1A_N_YAML.read_text(encoding="utf-8"))
    nodes: list[ReactionNode] = []
    bindings: list[SpeciesBinding] = []
    for block in data["species"]:
        species_id = str(block["species_id"])
        seeds = [_read_xyz(TS1A_N_YAML.parent / rel, block) for rel in block["seed_xyz"]]
        node, binding = _species_node(species_id, species_id, "reactant", 1, None, block, seeds, {})
        nodes.append(node)
        bindings.append(binding)
    block = data["ts"]
    ts_id = str(block["ts_id"])
    start = _read_xyz(TS1A_N_YAML.parent / block["start_xyz"], block)
    nodes.append(
        ReactionNode(
            id=ts_id,
            label=ts_id,
            kind="transition_state",
            priority=1,
            templates=[_template(ts_id, start, None)],
        )
    )
    ts = TSBinding(
        node_id=ts_id,
        templates=[
            TSTemplateBinding(
                template_id=ts_id,
                forming_bonds=[tuple(pair) for pair in block["forming_bonds"]],
                constrained_core=list(block["active_atom_indices"]),
            )
        ],
        reactant_node_ids=[str(s["species_id"]) for s in data["species"]],
    )
    uma_stage, uma_runtime = engine_for("uma")
    uma = LevelOfTheory.model_validate(
        {
            "id": "uma",
            "engine_stage": uma_stage,
            "engine_runtime": uma_runtime,
            "optimizer": "geometric",
        }
    )
    dft = LevelOfTheory(
        id=DFT_LEVEL_ID,
        engine_stage=StageConfig(
            kind="geometry_opt",
            engine="pyscf_gpu_cpu",
            method="m06-2x",
            basis="6-31g*",
            options=dict(DFT_OPTIONS),
        ),
        engine_runtime={"device": "cuda"},
    )
    return RunPlan(
        schema_version=1,
        graph=ReactionGraph(schema_version=1, name=DFT_NAME, nodes=nodes),
        levels=[uma, dft],
        opt_level_ids=["uma"],
        refine_levels=[
            RefineLevel(level_id=DFT_LEVEL_ID, kind="reoptimize"),
            RefineLevel(level_id=DFT_LEVEL_ID, kind="ts_refine", only_lowest_bool=True),
        ],
        energy_level_id=DFT_LEVEL_ID,
        species=bindings,
        ts=[ts],
        ensemble_options=TSEnsembleOptions(),
    )


COMMITTED: dict[str, tuple[Callable[[], RunPlan], Path]] = {
    "t4_endo_exo_unmapped.gfn2": (lambda: tier4_unmapped_plan("gfn2"), UNMAPPED_YAML),
    "t4_endo_exo_unmapped.uma": (lambda: tier4_unmapped_plan("uma"), UNMAPPED_YAML),
    "t4_mapped_selectivity_pruned.gfn2": (lambda: tier4_mapped_plan("gfn2"), MAPPED_YAML),
    "t4_mapped_selectivity_pruned.uma": (lambda: tier4_mapped_plan("uma"), MAPPED_YAML),
    "t3_ts1a_n_dft": (t3_dft_plan, TS1A_N_YAML),
    "hf13_ts1b_x_graft.uma": (hf13_plan, MAPPED_YAML),
}
"""File stem -> (builder, source fixture YAML) of each ``<stem>.plan.yaml`` in ``E2E8``."""


def _seed_paths(source: Path) -> dict[str, list[str]]:
    """Per species node id, its seed XYZ files relative to ``E2E8``, from the source YAML."""
    data: dict[str, Any] = yaml.safe_load(source.read_text(encoding="utf-8"))
    files = {str(s["species_id"]): list(s["seed_xyz"]) for s in data["species"]}
    down = data.get("downstream_exo_minor")
    if down is not None:
        files[str(down["node_id"])] = [down["xyz"]]
    return {
        node_id: [Path(os.path.relpath(source.parent / rel, E2E8)).as_posix() for rel in paths]
        for node_id, paths in files.items()
    }


def plan_text(stem: str) -> str:
    """The bytes of the committed ``<stem>.plan.yaml``.

    Species seeds are written as ``seed_xyz`` paths into ``e2e5`` (the loader embeds them again);
    the graph's geometries are embedded.
    """
    build, source = COMMITTED[stem]
    data = build().model_dump(mode="json")
    files = _seed_paths(source)
    species = []
    for binding in data["species"]:
        entry = {k: v for k, v in binding.items() if k != "seed_geometries"}
        entry["seed_xyz"] = files[binding["node_id"]]
        species.append(entry)
    data["species"] = species
    header = (
        f"# {stem}: generated by tests/e2e/plans.py from "
        f"../e2e5/{source.name}; do not edit.\n# Provenance and citations: SOURCES.md.\n"
    )
    return header + yaml.safe_dump(data, sort_keys=False, width=100, default_flow_style=None)


def main() -> None:
    """Rewrite every committed plan."""
    E2E8.mkdir(parents=True, exist_ok=True)
    for stem in COMMITTED:
        path = E2E8 / f"{stem}.plan.yaml"
        path.write_text(plan_text(stem), encoding="utf-8", newline="\n")
        print(path.relative_to(DATA.parent))


if __name__ == "__main__":
    main()
