"""The v0.9.0 five-tier harness (slice 05, mission R17-R22): tier table, plans, evidence, rows.

One ``TierCase`` per tier holds a table of named ``TierAssertion`` rows (target, op, bound, unit,
engine scope, kind, source). A tier x engine run is a list of commands (plans on one store); each
command writes ``runs/<label>/{plan.json,scheduler_run.json,command.json}``; ``assemble`` then runs
``eta-rxncat summary`` over those files, writes ``walls.json`` and returns the ``Evidence`` that
``evaluate`` reads. The harness reads only records: ``scheduler_run.json`` and its plan, and the
written ``summary.json`` (R20); it never reads a store. Slice 06 runs it on the engines; slice 05
proves it offline (``tests/unit/test_five_tier_harness.py``).

Directory layout (``<candidates>/v0.9.0/<tier>.<engine>/``, which slice 06's generator reads)::

    plan.json, scheduler_run.json   the primary run (T2 the gas + SP run, T4 the unmapped plan,
                                    T5 the whole plan, or the TS_proline_O command in node mode)
    runs/<label>/...                every command (T2 gas then main, T4 unmapped then pruned, T5 per
                                    TS node on a per-node entry), each with its wall in command.json
    exo_start.json                  Tier 4 only: the relaxed TS1b_x start, its summary and wall

Tier 4 plans are the committed e2e8 files by reference (R18), except that the pruned command's
TS1b_x start is the committed pure graft relaxed on the engine at run time by
``t4.grafted_exo_start`` (R33), exactly as v0.8.0 ran it (``../e2e8/SOURCES.md``).
    summary/                        ``eta-rxncat summary`` over every run of the tier x engine
    walls.json                      per command and per node wall, stall count
    assertions.json                 every row's outcome

Row outcomes: ``pass``/``fail`` for a gated row; ``reported`` for a row that is report-only or whose
window is gated on UMA only and the engine is GFN2 (ADR-0047: a GFN2 window miss is reported, never
a failure); ``not_computable`` for a wiring row whose inputs do not exist (T16: "no O-attack TS
converged", or a GFN2 ``not_exergonic`` refusal, M-1), and for a row gated on UMA only whose
value cannot be computed on GFN2 (R35: the row is never a GFN2 failure, ADR-0047). On its gating
engine a value that cannot be computed is a ``fail``.

Citations: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642 (DOI
10.1021/ja408437u): Tiers 1-4. Cheong & Houk, J. Am. Chem. Soc. 2004, 126, 13912 (DOI
10.1021/ja0464746): Tier 5. Every free energy: quasi-RRHO, Grimme, Chem. Eur. J. 2012, 18, 9955
(DOI 10.1002/chem.201200497).
"""

import json
import math
import os
import time
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from e2e_env import REPO, engine_for, recipe_for
from fixtures import DATA, t2, t3
from fixtures import t4 as t4_fixture
from plans import (
    E2E5,
    E2E8,
    ENGINE_NAMES,
    MAPPED_YAML,
    P1B_OPTIONS,
    _read_xyz,
    _species_node,
    _template,
    harness_to_plan,
)
from t4 import grafted_exo_start

from eta_rxncat.core import (
    LevelOfTheory,
    MolecularState,
    ReactionGraph,
    ReactionNode,
    RefineLevel,
    RunPlan,
    SchedulerRun,
    Solvation,
    StageConfig,
    TSBinding,
    TSEnsembleOptions,
    TSTemplateBinding,
)
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, run_plan

E2E9 = DATA / "e2e9"
ENGINES = ("gfn2", "uma")
TIERS = ("t1", "t2", "t3", "t4", "t5")
VERSION_DIR = "v0.9.0"
KCAL_PER_HARTREE = 627.5094740631
GAS_CONSTANT_KCAL = 1.987204258640832e-3
"""R in kcal/(mol K), CODATA 2018 (the value ``thermo.constants`` holds in J/(mol K) over 4184)."""
TEMPERATURE_K = 298.15
SP_LEVEL_ID = "gfn2_alpb_dioxane"
"""Tier 2's single-point level: xtb GFN2 ALPB (dioxane), in both plans (UMA refuses solvation)."""
CYCLE_ID = "minimal_one_pair_cycle"

LIU_2013 = "Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u"
CHEONG_2004 = "Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI 10.1021/ja0464746"
GRIMME_2012 = "Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497"

T5_TS_NODES = ("TS_proline_O", "TS_proline_N", "TS_dma_O", "TS_dma_N", "TS_dma_N14")
"""The five Tier 5 TS nodes; ``TS_dma_N14`` (the SI's N-14) is reported only (TJ's early row)."""
T5_PRIMARY_NODE = "TS_proline_O"
"""The node whose command carries the cycle, so it is the primary run in node mode."""

# Literature values of Tier 5 (Cheong & Houk 2004, as reported; solvated, never re-converted).
PROLINE_GAP_LITERATURE_KCAL_MOL = 2.5
PROLINE_SPAN_LITERATURE_KCAL_MOL = 22.2
DMA_GAP_LITERATURE_KCAL_MOL = -3.7


def one_atm_to_one_molar(value_atm_kcal_mol: float, delta_n: int) -> float:
    """Convert a free-energy change from the 1 atm to the 1 M standard state (mission R17).

    ``dG(1 M) = dG(1 atm) + delta_n R T ln 24.46`` at 298.15 K, with ``24.46 = c° R T / p°`` in
    the units of 1 mol/L and 1 atm. A window the data already labels 1 M is never passed through
    this function again (T13).
    """
    return value_atm_kcal_mol + delta_n * GAS_CONSTANT_KCAL * TEMPERATURE_K * math.log(24.46)


# --- Plans ----------------------------------------------------------------------------------------


def _level(engine: str) -> LevelOfTheory:
    stage, runtime = engine_for(ENGINE_NAMES[engine])
    return LevelOfTheory.model_validate(
        {"id": engine, "engine_stage": stage, "engine_runtime": runtime, "optimizer": "geometric"}
    )


def sp_level() -> LevelOfTheory:
    """The Tier 2 single-point level: xtb GFN2, ALPB (dioxane), the same for both engines."""
    return LevelOfTheory(
        id=SP_LEVEL_ID,
        engine_stage=StageConfig(
            kind="single_point",
            engine="xtb_subprocess",
            method="gfn2",
            options={"alpb_state": "gsolv"},
            solvation=Solvation(model="alpb", solvent="dioxane"),
        ),
    )


def _yaml(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data


def _species_from(
    path: Path, kinds: Mapping[str, tuple[str, int]] | None = None
) -> tuple[list[ReactionNode], list[Any], dict[str, list[str]]]:
    """The species nodes, bindings and seed paths (relative to ``E2E9``) of one e2e5 fixture."""
    data = _yaml(path)
    kinds = kinds or {}
    nodes, bindings, seeds = [], [], {}
    for block in data["species"]:
        species_id = str(block["species_id"])
        states = [_read_xyz(path.parent / rel, block) for rel in block["seed_xyz"]]
        kind, priority = kinds.get(species_id, ("reactant", 1))
        node, binding = _species_node(
            species_id, species_id, kind, priority, None, block, states, {}
        )
        nodes.append(node)
        bindings.append(binding)
        seeds[species_id] = [
            Path(os.path.relpath(path.parent / rel, E2E9)).as_posix() for rel in block["seed_xyz"]
        ]
    return nodes, bindings, seeds


@dataclass(frozen=True)
class BuiltPlan:
    """A plan with the seed paths its committed file names (the loader embeds them again)."""

    plan: RunPlan
    seeds: Mapping[str, list[str]]
    source: str


def t1_plan(engine: str) -> BuiltPlan:
    """Tier 1: the 1,3-dimethoxybutadiene conformer ensemble at one level (no TS, no cycle)."""
    path = E2E5 / "t1_dimethoxybutadiene.yaml"
    nodes, bindings, seeds = _species_from(path)
    graph = ReactionGraph(schema_version=1, name="e2e9_t1", nodes=nodes)
    plan = RunPlan(
        schema_version=1,
        graph=graph,
        levels=[_level(engine)],
        opt_level_ids=[engine],
        species=bindings,
        ts=[],
        ensemble_options=TSEnsembleOptions(),
    )
    return BuiltPlan(plan, seeds, path.name)


def t2_plan(engine: str, *, with_solvation: bool) -> BuiltPlan:
    """Tier 2: Cp + cyclopropene -> P1a_n. ``with_solvation`` adds the GFN2 ALPB single point."""
    path = E2E5 / "t2_cp_cyclopropene.yaml"
    nodes, bindings, seeds = _species_from(path, {"P1a_n": ("product", 2)})
    graph = ReactionGraph(schema_version=1, name="e2e9_t2", nodes=nodes)
    levels = [_level(engine)] + ([sp_level()] if with_solvation else [])
    plan = RunPlan(
        schema_version=1,
        graph=graph,
        levels=levels,
        opt_level_ids=[engine],
        refine_levels=[RefineLevel(level_id=SP_LEVEL_ID, kind="single_point")]
        if with_solvation
        else [],
        species=bindings,
        ts=[],
        ensemble_options=TSEnsembleOptions(),
    )
    return BuiltPlan(plan, seeds, path.name)


def t3_plan(engine: str) -> BuiltPlan:
    """Tier 3: TS1a_n (unmapped start) and TS1b_n (the engine's relaxed M1 graft start)."""
    recipe = ENGINE_NAMES[engine]
    a_path, b_path = E2E5 / "t3_ts1a_n_unmapped.yaml", E2E5 / "t3_ts1b_n_mapped.yaml"
    a_nodes, a_bindings, seeds = _species_from(a_path)
    b_nodes, b_bindings, b_seeds = _species_from(b_path)
    have = {n.id for n in a_nodes}
    nodes = a_nodes + [n for n in b_nodes if n.id not in have]
    bindings = a_bindings + [b for b in b_bindings if b.node_id not in have]
    seeds.update(b_seeds)
    ts_nodes, ts_bindings = [], []
    for fixture_name in (a_path.name, b_path.name):
        fixture = t3(fixture_name)
        start = fixture.start_state(recipe)
        ts_nodes.append(
            ReactionNode(
                id=fixture.ts_id,
                label=fixture.ts_id,
                kind="transition_state",
                priority=1,
                templates=[_template(fixture.ts_id, start, None)],
            )
        )
        ts_bindings.append(
            TSBinding(
                node_id=fixture.ts_id,
                templates=[
                    TSTemplateBinding(
                        template_id=fixture.ts_id,
                        forming_bonds=[tuple(pair) for pair in fixture.forming_bonds],
                        constrained_core=list(fixture.active_atom_indices),
                    )
                ],
                reactant_node_ids=[s.species_id for s in fixture.species],
            )
        )
    plan = RunPlan(
        schema_version=1,
        graph=ReactionGraph(schema_version=1, name="e2e9_t3", nodes=nodes + ts_nodes),
        levels=[_level(engine)],
        opt_level_ids=[engine],
        species=bindings,
        ts=ts_bindings,
        ensemble_options=TSEnsembleOptions(),
    )
    return BuiltPlan(plan, seeds, f"{a_path.name} and {b_path.name}")


GENERATED: dict[str, Callable[[str], BuiltPlan]] = {
    "t1.{engine}": t1_plan,
    "t2.{engine}.gas": lambda engine: t2_plan(engine, with_solvation=False),
    "t2.{engine}": lambda engine: t2_plan(engine, with_solvation=True),
    "t3.{engine}": t3_plan,
}
"""Committed-file stem pattern -> builder. T4 is the e2e8 plans by reference; T5 is slice 02's."""


def plan_text(built: BuiltPlan, stem: str) -> str:
    """The bytes of a committed plan: seeds as ``seed_xyz`` paths, the graph embedded."""
    data = built.plan.model_dump(mode="json")
    species = []
    for binding in data["species"]:
        entry = {k: v for k, v in binding.items() if k != "seed_geometries"}
        entry["seed_xyz"] = list(built.seeds[binding["node_id"]])
        species.append(entry)
    data["species"] = species
    header = (
        f"# {stem}: generated by tests/e2e/five_tier.py from ../e2e5/{built.source}; do not edit.\n"
        "# Provenance and citations: SOURCES.md.\n"
    )
    return header + yaml.safe_dump(data, sort_keys=False, width=100, default_flow_style=None)


def generated_stems() -> list[str]:
    """Every committed file stem the harness generates, engine by engine."""
    return sorted(pattern.format(engine=engine) for pattern in GENERATED for engine in ENGINES)


def build_generated(stem: str) -> BuiltPlan:
    """The builder output of a generated stem such as ``t2.uma.gas``."""
    for pattern, builder in GENERATED.items():
        for engine in ENGINES:
            if pattern.format(engine=engine) == stem:
                return builder(engine)
    raise ValueError(f"{stem!r} is not a generated plan stem")


def committed_plan_paths(tier: str, engine: str) -> dict[str, Path]:
    """Command label -> committed plan file, in run order (T4 by path reference, never a copy)."""
    if tier == "t1":
        return {"main": E2E9 / f"t1.{engine}.plan.yaml"}
    if tier == "t2":
        return {
            "gas": E2E9 / f"t2.{engine}.gas.plan.yaml",
            "main": E2E9 / f"t2.{engine}.plan.yaml",
        }
    if tier == "t3":
        return {"main": E2E9 / f"t3.{engine}.plan.yaml"}
    if tier == "t4":
        return {
            "unmapped": E2E8 / f"t4_endo_exo_unmapped.{engine}.plan.yaml",
            "pruned": E2E8 / f"t4_mapped_selectivity_pruned.{engine}.plan.yaml",
        }
    if tier == "t5":
        return {"main": E2E9 / f"t5.{engine}.plan.yaml"}
    raise ValueError(f"unknown tier {tier!r}")


PRIMARY_LABEL = {"t1": "main", "t2": "main", "t3": "main", "t4": "unmapped", "t5": "main"}


def t5_node_plan(engine: str, ts_node_id: str) -> RunPlan:
    """The per-TS-node Tier 5 plan: one TS node and its reactant species.

    The O-attack TS also carries the cycle and its species, so the wiring rows run in that one
    command. This is the T5 entry point for slice 06 to run GFN2 one TS node per command when one
    command would exceed 5400 s (T16). A one-node plan has fewer than two pathway labels, so it
    scores no selectivity (``selectivity_kind`` None); the gap is derived from node free energies.
    """
    plan = load_run_plan(committed_plan_paths("t5", engine)["main"])
    binding = next((b for b in plan.ts if b.node_id == ts_node_id), None)
    if binding is None:
        raise ValueError(
            f"{ts_node_id!r} is not a Tier 5 TS node: {sorted(b.node_id for b in plan.ts)}"
        )
    keep = {ts_node_id, *binding.reactant_node_ids}
    cycles = []
    if ts_node_id == T5_PRIMARY_NODE:
        cycles = list(plan.cycles)
        for cycle in cycles:
            keep |= {s.node_id for s in cycle.states}
            keep |= {f.node_id for s in cycle.states for f in s.free_species}
            keep |= {f.node_id for f in (*cycle.overall_reactants, *cycle.overall_products)}
    graph = ReactionGraph.model_validate(
        {
            "schema_version": plan.graph.schema_version,
            "name": f"{plan.graph.name}__{ts_node_id}",
            "nodes": [n for n in plan.graph.nodes if n.id in keep],
            "thermo": plan.graph.thermo,
        }
    )
    return RunPlan.model_validate(
        {
            **dict(plan),
            "graph": graph,
            "species": [b for b in plan.species if b.node_id in keep],
            "ts": [b for b in plan.ts if b.node_id in keep],
            "cycles": cycles,
            "selectivity_kind": None,
        }
    )


# --- The tier table -------------------------------------------------------------------------------


@dataclass(frozen=True)
class TierAssertion:
    """One named assertion row.

    Attributes:
        id: The row's name (``<tier>.<what>``).
        target: The observer that reads the value from the evidence (``OBSERVERS``).
        op: ``==``, ``<``, ``<=``, ``>``, ``>=``, ``window`` (bound ``(low, high)``), ``approx``
            (bound ``(centre, tolerance)``), ``finite`` or ``report`` (never gated).
        bound: The bound; for ``report`` the literature value shown beside the observed one.
        unit: The value's unit, in the name's style (``kcal_mol``, ``count``, ``bool``).
        engine_scope: ``all`` (gated on both engines) or ``uma`` (gated on UMA, reported on GFN2).
        kind: ``physics`` or ``wiring`` (a wiring row may be ``not_computable``, never failed).
        source: The paper and the conversion, if any, as the bound was taken.
    """

    id: str
    target: str
    op: str
    bound: Any
    unit: str
    engine_scope: str
    kind: str
    source: str


@dataclass(frozen=True)
class TierCase:
    """One tier: its plans per engine, the engines and its assertion rows."""

    tier: str
    title: str
    plan_paths: Mapping[str, Mapping[str, Path]]
    engines: tuple[str, ...]
    assertions: tuple[TierAssertion, ...]


def _row(
    tier: str,
    name: str,
    target: str,
    op: str,
    bound: Any,
    unit: str,
    source: str,
    *,
    scope: str = "all",
    kind: str = "physics",
) -> TierAssertion:
    return TierAssertion(f"{tier}.{name}", target, op, bound, unit, scope, kind, source)


def _summary_row(tier: str) -> TierAssertion:
    return _row(
        tier,
        "summary_written",
        "summary.consistent",
        "==",
        True,
        "bool",
        "R20: eta-rxncat summary over this tier's runs; csv headers equal csv_columns",
        kind="wiring",
    )


def _t1_rows() -> tuple[TierAssertion, ...]:
    src = f"{LIU_2013} (Tier 1); {GRIMME_2012}"
    return (
        _row("t1", "conformers", "t1.n_conformers", ">=", 2, "count", src),
        _row(
            "t1", "lowest_has_no_imaginary_mode", "t1.lowest_member_kept", "==", True, "bool", src
        ),
        _row(
            "t1",
            "weights_sum_to_one",
            "t1.weights_sum_deviation",
            "<=",
            1e-12,
            "dimensionless",
            "mission R19 T1: weights sum to 1 (+-1e-12)",
        ),
        _row(
            "t1",
            "boltzmann_g_not_above_lowest",
            "t1.gba_minus_glow_hartree",
            "<=",
            1e-12,
            "hartree",
            "G_BA <= G_low; 1e-12 Eh is the float-sum tolerance",
        ),
        _row(
            "t1",
            "kept_members_topology_intact",
            "t1.kept_members_intact",
            "==",
            True,
            "bool",
            "R19 T1; topology audit of every kept member",
        ),
        _summary_row("t1"),
    )


def _t2_rows() -> tuple[TierAssertion, ...]:
    window = t2().window_dG_r_1M_kcal_mol
    assert window is not None
    src = f"{LIU_2013}; window already 1 M in the e2e5 fixture, no conversion; {GRIMME_2012}"
    return (
        _row("t2", "dG_r_gas_present", "t2.dG_r_gas_kcal_mol", "finite", None, "kcal_mol", src),
        _row(
            "t2",
            "dG_r_gas_window",
            "t2.dG_r_gas_kcal_mol",
            "window",
            tuple(window),
            "kcal_mol",
            src,
            scope="uma",
        ),
        _row(
            "t2",
            "dG_r_solvated_reported",
            "t2.dG_r_solvated_kcal_mol",
            "report",
            -34.17,
            "kcal_mol",
            f"beside the gas value; literature 1 M {LIU_2013}; ALPB(dioxane) SP; {GRIMME_2012}",
        ),
        _row(
            "t2",
            "second_run_gas_tasks_cached",
            "t2.second_run_gas_cached",
            "==",
            True,
            "bool",
            "mission R19 T2 (scheduler.py:629): every gas-level task cached, 0 calls, 0 rows",
        ),
        _row(
            "t2",
            "second_run_sp_tasks_computed",
            "t2.second_run_sp_computed",
            "==",
            True,
            "bool",
            "every single_point task at the SP level computed, rows_created > 0",
        ),
        _row(
            "t2",
            "second_run_gas_cache_hits_reported",
            "t2.second_run_gas_stage_keys",
            "report",
            None,
            "count",
            "len(stage_keys) of the gas tasks, the per-task hit count",
        ),
        _summary_row("t2"),
    )


def _t3_rows() -> tuple[TierAssertion, ...]:
    a = t3("t3_ts1a_n_unmapped.yaml").window_dG_dagger_1M_kcal_mol
    b = t3("t3_ts1b_n_mapped.yaml").window_dG_dagger_1M_kcal_mol
    src = f"{LIU_2013}; window labelled 1 M in the e2e5 fixture, no conversion; {GRIMME_2012}"
    return (
        _row(
            "t3",
            "ts_gates_pass",
            "t3.ts_node_status",
            "==",
            {"TS1a_n": "computed", "TS1b_n": "computed"},
            "status",
            "ADR-0047: GFN2 and UMA gate TS convergence, modes and identity",
        ),
        _row(
            "t3",
            "TS1a_n_dG_dagger_window",
            "t3.TS1a_n.dG_dagger_kcal_mol",
            "window",
            tuple(a),
            "kcal_mol",
            src,
            scope="uma",
        ),
        _row(
            "t3",
            "TS1b_n_dG_dagger_window",
            "t3.TS1b_n.dG_dagger_kcal_mol",
            "window",
            tuple(b),
            "kcal_mol",
            src,
            scope="uma",
        ),
        _row(
            "t3",
            "ts_topology_records_allowed_forming",
            "ts.topology_allowed_equals_forming",
            "==",
            True,
            "bool",
            "R19 T3: the topology record of each TS has allowed changes = the forming bonds",
        ),
        _summary_row("t3"),
    )


def _t4_rows() -> tuple[TierAssertion, ...]:
    src = f"{LIU_2013} (v0.8.0 slice 14, v0.6.0 R31)"
    return (
        _row(
            "t4",
            "ts_gates_pass",
            "t4.ts_node_status",
            "==",
            True,
            "bool",
            "ADR-0047: every TS node of the unmapped plan computed",
        ),
        _row("t4", "major_is_endo", "t4.major_pathway", "==", "endo", "pathway", src, scope="uma"),
        _row(
            "t4",
            "ddG_dagger_above_half",
            "t4.ddG_dagger_kcal_mol",
            ">",
            0.5,
            "kcal_mol",
            f"{src}; {GRIMME_2012}",
            scope="uma",
        ),
        _row(
            "t4",
            "pruning_consistent",
            "t4.pruning_consistent",
            "==",
            True,
            "bool",
            "downstream_exo_minor pruned when the rule fires (v0.8.0 slice 14)",
        ),
        _row(
            "t4",
            "pruning_fired_reported",
            "t4.pruning_fired",
            "report",
            None,
            "count",
            "which rules fired in the pruned run",
        ),
        _row(
            "t4",
            "ts_topology_records_allowed_forming",
            "ts.topology_allowed_equals_forming",
            "==",
            True,
            "bool",
            "R19 T4",
        ),
        _summary_row("t4"),
    )


def _t5_rows() -> tuple[TierAssertion, ...]:
    src = f"{CHEONG_2004}; {GRIMME_2012}"
    d1 = "TJ Decision 1 = A (report-only)"
    return (
        # Gated on UMA: the dimethylamine pair, T16.
        _row(
            "t5",
            "dma_O13_ts_gate",
            "t5.TS_dma_O.node_status",
            "==",
            "computed",
            "status",
            f"{src}; slice 08 window",
            scope="uma",
        ),
        _row(
            "t5",
            "dma_N14p_ts_gate",
            "t5.TS_dma_N.node_status",
            "==",
            "computed",
            "status",
            f"{src}; slice 08 window",
            scope="uma",
        ),
        _row(
            "t5",
            "dma_gap_negative",
            "t5.dma_gap_kcal_mol",
            "<",
            0.0,
            "kcal_mol",
            f"{src}; PM1 -6.75 vs literature {DMA_GAP_LITERATURE_KCAL_MOL}, margin met; "
            "dG(N-14') - dG(O-13)",
            scope="uma",
        ),
        _row(
            "t5",
            "spectator_rings_intact",
            "t5.spectator_rings_intact",
            "==",
            True,
            "bool",
            "every species member and the dimethylamine TS members keep their declared rings",
            scope="uma",
        ),
        # Reported, never gated, on both engines: proline O/N and N-14 (TJ D1 A, mission T16).
        _row(
            "t5",
            "dma_gap_literature",
            "t5.dma_gap_kcal_mol",
            "report",
            DMA_GAP_LITERATURE_KCAL_MOL,
            "kcal_mol",
            f"{src}; beside the gated sign row",
        ),
        _row(
            "t5",
            "proline_gap_reported",
            "t5.proline_gap_kcal_mol",
            "report",
            PROLINE_GAP_LITERATURE_KCAL_MOL,
            "kcal_mol",
            f"{src}; {d1}; G(N) - G(O); literature as reported, never re-converted",
        ),
        _row(
            "t5",
            "proline_span_reported",
            "t5.proline_span_kcal_mol",
            "report",
            PROLINE_SPAN_LITERATURE_KCAL_MOL,
            "kcal_mol",
            f"{src}; {d1}; G(O-TS) - G(enamine) - G(PhNO) at 1 M; literature as reported",
        ),
        _row(
            "t5",
            "proline_O_outcome_reported",
            "t5.TS_proline_O.outcome",
            "report",
            None,
            "status",
            f"{src}; {d1}; a ts_search_failed:no_reaction_mode is an expected outcome",
        ),
        _row(
            "t5",
            "proline_N_outcome_reported",
            "t5.TS_proline_N.outcome",
            "report",
            None,
            "status",
            f"{src}; {d1}",
        ),
        _row(
            "t5",
            "N14_outcome_reported",
            "t5.TS_dma_N14.outcome",
            "report",
            None,
            "status",
            "TJ's early row C: run both; N-14 reported only",
        ),
        # Wiring rows: run where the proline O-TS converges, else not computable (T16, M-1).
        _row(
            "t5",
            "wiring_tdi_is_enamine",
            "t5.cycle_tdi",
            "==",
            "proline_enamine",
            "node_id",
            "R15 minimal one-pair cycle; wiring check",
            kind="wiring",
        ),
        _row(
            "t5",
            "wiring_tdts_is_O_Anti_10",
            "t5.cycle_tdts",
            "==",
            ["TS_proline_O", "O_Anti_10"],
            "node_id,template_id",
            "R15; TDTS = node TS_proline_O at template O_Anti_10; wiring check",
            kind="wiring",
        ),
        _row(
            "t5",
            "wiring_tof_span_positive",
            "t5.tof_span_per_s",
            ">",
            0.0,
            "per_s",
            f"{GRIMME_2012}; wiring check",
            kind="wiring",
        ),
        _row(
            "t5",
            "wiring_tof_sos_positive",
            "t5.tof_sos_per_s",
            ">",
            0.0,
            "per_s",
            f"{GRIMME_2012}; wiring check",
            kind="wiring",
        ),
        _row(
            "t5",
            "wiring_dG_rxn_finite",
            "t5.delta_g_rxn_kcal_mol",
            "finite",
            None,
            "kcal_mol",
            f"{GRIMME_2012}; reported, never gated against literature; wiring check",
            kind="wiring",
        ),
        _summary_row("t5"),
    )


def _case(tier: str, title: str, rows: tuple[TierAssertion, ...]) -> TierCase:
    return TierCase(
        tier=tier,
        title=title,
        plan_paths={engine: committed_plan_paths(tier, engine) for engine in ENGINES},
        engines=ENGINES,
        assertions=rows,
    )


def tier_table() -> tuple[TierCase, ...]:
    """The five tier cases (mission R17); built on call so the windows come from the e2e5 data."""
    return (
        _case("t1", "Tier 1: 1,3-dimethoxybutadiene conformers", _t1_rows()),
        _case(
            "t2", "Tier 2: Cp + cyclopropene -> P1a_n, gas then GFN2 ALPB(dioxane) SP", _t2_rows()
        ),
        _case("t3", "Tier 3: TS1a_n (unmapped) and TS1b_n (mapped)", _t3_rows()),
        _case(
            "t4",
            "Tier 4: endo/exo selectivity and pruning (e2e8 plans by reference; the pruned "
            "command's TS1b_x start is the committed graft relaxed on the engine at run time)",
            _t4_rows(),
        ),
        _case("t5", "Tier 5: proline alpha-aminoxylation, minimal one-pair cycle", _t5_rows()),
    )


def case_for(tier: str) -> TierCase:
    """The case of ``tier``."""
    return next(c for c in tier_table() if c.tier == tier)


def render_table(cases: Sequence[TierCase] | None = None) -> str:
    """The tier table as Markdown (for the proof)."""
    lines = [
        "| row | target | op | bound | unit | scope | kind | source |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for case in cases or tier_table():
        for a in case.assertions:
            lines.append(
                f"| {a.id} | {a.target} | {a.op} | {json.dumps(a.bound)} | {a.unit} | "
                f"{a.engine_scope} | {a.kind} | {a.source} |"
            )
    return "\n".join(lines)


# --- Evidence on disk -----------------------------------------------------------------------------


@dataclass(frozen=True)
class TierRun:
    """One command of a tier x engine: its plan, record and wall."""

    label: str
    order: int
    plan: RunPlan
    record: SchedulerRun
    wall_time_s: float | None


@dataclass
class Evidence:
    """Everything a row may read: the runs, ``summary.json`` as written, and the engine."""

    tier: str
    engine: str
    runs: list[TierRun]
    summary: dict[str, Any] = field(default_factory=dict)
    summary_dir: Path | None = None

    def run(self, label: str) -> TierRun:
        """The run labelled ``label``."""
        for item in self.runs:
            if item.label == label:
                return item
        raise NotComputable(f"no_run:{label}")

    def primary(self) -> TierRun:
        """The tier's primary run."""
        for label in (PRIMARY_LABEL[self.tier], T5_PRIMARY_NODE):
            for item in self.runs:
                if item.label == label:
                    return item
        raise NotComputable("no_primary_run")

    def summary_run(self, run: TierRun) -> dict[str, Any]:
        """The ``summary.json`` entry of ``run`` (paired by plan digest)."""
        for entry in self.summary.get("runs", []):
            if entry["plan_sha256"] == run.record.plan_sha256:
                return dict(entry)
        raise NotComputable(f"not_in_summary:{run.label}")


def tier_dir(tier: str, engine: str, root: Path | None = None) -> Path:
    """``<candidates>/v0.9.0/<tier>.<engine>`` (``ETA_RXNCAT_CANDIDATE_DIR`` overrides the root)."""
    if root is None:
        override = os.environ.get("ETA_RXNCAT_CANDIDATE_DIR")
        root = Path(override) if override else REPO / "tests" / "candidate_outputs"
    return root / VERSION_DIR / f"{tier}.{engine}"


def write_run(
    out: Path,
    label: str,
    order: int,
    plan: RunPlan,
    record: SchedulerRun,
    wall_time_s: float | None,
) -> Path:
    """Write one command's ``runs/<label>/`` files; return the directory."""
    run_dir = out / "runs" / label
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "plan.json").write_bytes(canonical_json(plan.model_dump(mode="json")))
    (run_dir / "scheduler_run.json").write_bytes(canonical_json(record.model_dump(mode="json")))
    command = {"label": label, "order": order, "wall_time_s": wall_time_s}
    (run_dir / "command.json").write_text(
        json.dumps(command, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )
    return run_dir


def read_runs(out: Path) -> list[TierRun]:
    """Every command of ``out`` in run order."""
    runs = []
    for run_dir in sorted((out / "runs").iterdir()):
        command = json.loads((run_dir / "command.json").read_text(encoding="utf-8"))
        runs.append(
            TierRun(
                label=str(command["label"]),
                order=int(command["order"]),
                plan=load_run_plan(run_dir / "plan.json"),
                record=SchedulerRun.model_validate_json(
                    (run_dir / "scheduler_run.json").read_bytes()
                ),
                wall_time_s=command["wall_time_s"],
            )
        )
    return sorted(runs, key=lambda r: (r.order, r.label))


def run_summary(out: Path, runs: Sequence[TierRun]) -> int:
    """Run ``eta-rxncat summary`` on the written files (R20); return its exit code."""
    from eta_rxncat.cli import main

    argv = ["summary"]
    argv += [str(out / "runs" / r.label / "scheduler_run.json") for r in runs]
    for r in runs:
        argv += ["--plan", str(out / "runs" / r.label / "plan.json")]
    argv += ["--out", str(out / "summary")]
    return main(argv)


def walls(tier: str, engine: str, runs: Sequence[TierRun]) -> dict[str, Any]:
    """The walls record: per command, per node (command wall of a per-node entry) and stalls."""
    commands, nodes = [], {}
    per_node = tier == "t5" and any(r.label in T5_TS_NODES for r in runs)
    for r in runs:
        timings = r.record.timings
        commands.append(
            {
                "label": r.label,
                "wall_time_s": r.wall_time_s,
                "scheduler_wall_time_s": timings.get("wall_time_s"),
                "phase_a_wall_time_s": timings.get("phase_a_wall_time_s"),
                "stall_count": len(r.record.stalls),
                "stall_cap_reached_node_ids": sorted(
                    u.node_id for u in r.record.ts_units if u.stall_cap_reached_bool
                ),
            }
        )
        for unit in r.record.ts_units:
            basis = "per_node_command" if per_node else "not_measured_whole_run"
            nodes[unit.node_id] = {
                "wall_time_s": r.wall_time_s if per_node else None,
                "basis": basis,
            }
    return {
        "tier": tier,
        "engine": engine,
        "commands": commands,
        "nodes": nodes,
        "stall_count": sum(len(r.record.stalls) for r in runs),
    }


def assemble(out: Path, tier: str, engine: str) -> Evidence:
    """Summarize ``out``'s runs, write ``walls.json`` and the primary copies, return the evidence.

    Raises:
        AssertionError: ``eta-rxncat summary`` exits non-zero (the harness cannot assert its rows).
    """
    runs = read_runs(out)
    assert runs, f"{out}/runs holds no command"
    code = run_summary(out, runs)
    assert code == 0, f"eta-rxncat summary exited {code} on {out}"
    (out / "walls.json").write_text(
        json.dumps(walls(tier, engine, runs), sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )
    evidence = Evidence(tier, engine, runs, summary_dir=out / "summary")
    evidence.summary = json.loads((out / "summary" / "summary.json").read_text(encoding="utf-8"))
    try:
        primary = evidence.primary()
    except NotComputable:
        return evidence
    for name in ("plan.json", "scheduler_run.json"):
        (out / name).write_bytes((out / "runs" / primary.label / name).read_bytes())
    return evidence


# --- Observers ------------------------------------------------------------------------------------


class NotComputable(Exception):
    """A value its inputs do not hold (no run, no energy, no converged TS)."""


def energy_level(plan: RunPlan) -> str:
    """The level the scheduler takes energies from (``Scheduler.phase_c``)."""
    return plan.energy_level_id or (
        plan.refine_levels[-1].level_id if plan.refine_levels else plan.opt_level_ids[-1]
    )


def _node_rows(ev: Evidence) -> list[dict[str, Any]]:
    return [row for run in ev.runs for row in ev.summary_run(run)["nodes"]]


def node_g(ev: Evidence, node_id: str, level_id: str) -> float:
    """G (Eh) of a node at a level, from the summary's node rows."""
    for row in _node_rows(ev):
        if (
            row["node_id"] == node_id
            and row["level_id"] == level_id
            and row["g_hartree"] is not None
        ):
            return float(row["g_hartree"])
    raise NotComputable(f"no_energy:{node_id}@{level_id}")


def node_state(ev: Evidence, node_id: str) -> tuple[str, str | None]:
    """The status and reason code of a node, from the summary."""
    for row in _node_rows(ev):
        if row["node_id"] == node_id:
            return str(row["status"]), row["reason_code"]
    raise NotComputable(f"no_node:{node_id}")


def _reactants(ev: Evidence, ts_node_id: str) -> list[str]:
    for run in ev.runs:
        for binding in run.plan.ts:
            if binding.node_id == ts_node_id:
                return list(binding.reactant_node_ids)
    raise NotComputable(f"no_ts_binding:{ts_node_id}")


def _level_for(ev: Evidence, node_id: str) -> str:
    for run in ev.runs:
        if any(n.id == node_id for n in run.plan.graph.nodes):
            return energy_level(run.plan)
    raise NotComputable(f"no_node:{node_id}")


def dg_dagger(ev: Evidence, ts_node_id: str, level_id: str | None = None) -> float:
    """dG-dagger (kcal/mol) = G(TS node) - sum G(its reactant nodes) (mission T13)."""
    level = level_id or _level_for(ev, ts_node_id)
    total = node_g(ev, ts_node_id, level) - sum(
        node_g(ev, r, level) for r in _reactants(ev, ts_node_id)
    )
    return total * KCAL_PER_HARTREE


def _species_records(run: TierRun) -> list[Any]:
    return list(run.record.species_conformers)


def _unit_for(run: TierRun, record: Any) -> Any:
    for unit in run.record.species_units:
        if (unit.node_id, unit.template_id, unit.component_index, unit.level_id) == (
            record.node_id,
            record.template_id,
            record.component_index,
            record.level_id,
        ):
            return unit
    raise NotComputable(f"no_species_unit:{record.node_id}")


def _t1_run(ev: Evidence) -> TierRun:
    return ev.primary()


def obs_n_conformers(ev: Evidence) -> int:
    """Fewest kept conformers over the species records (T1)."""
    records = _species_records(_t1_run(ev))
    if not records:
        raise NotComputable("no_species_conformers")
    return min(len(r.members) for r in records)


def obs_lowest_member_kept(ev: Evidence) -> bool:
    """Whether the lowest member's frequency row, joined by key, is ``kept`` (T15, lead D3)."""
    run = _t1_run(ev)
    records = _species_records(run)
    if not records:
        raise NotComputable("no_species_conformers")
    for record in records:
        key = record.members[record.lowest_index].frequency_key
        unit = _unit_for(run, record)
        kinds = [d.kind for d in unit.frequency_dispositions if d.frequency_key == key]
        if not key or kinds != ["kept"]:
            return False
    return True


def obs_weights_deviation(ev: Evidence) -> float:
    """Largest ``|sum of Boltzmann weights - 1|`` over the species records."""
    records = _species_records(_t1_run(ev))
    if not records:
        raise NotComputable("no_species_conformers")
    return max(abs(sum(m.boltzmann_weight for m in r.members) - 1.0) for r in records)


def obs_gba_minus_glow(ev: Evidence) -> float:
    """Largest ``G_BA - G_low`` (Eh) over the species records; at most 0 by construction."""
    records = _species_records(_t1_run(ev))
    if not records:
        raise NotComputable("no_species_conformers")
    return max(r.ensemble_gibbs_hartree - r.members[r.lowest_index].g_hartree for r in records)


def obs_kept_members_intact(ev: Evidence) -> bool:
    """Whether every kept member has audits (joined by source id) and all are intact."""
    run = _t1_run(ev)
    records = _species_records(run)
    if not records:
        raise NotComputable("no_species_conformers")
    for record in records:
        audits = [
            a
            for a in run.record.topology_audits
            if a.role == "species_member"
            and (a.node_id, a.template_id, a.component_index, a.level_id)
            == (record.node_id, record.template_id, record.component_index, record.level_id)
        ]
        for member in record.members:
            mine = [a for a in audits if a.member_index in member.source_ids]
            if not mine or not all(a.audit.intact_bool for a in mine):
                return False
    return True


def _t2_runs(ev: Evidence) -> tuple[TierRun, TierRun]:
    return ev.run("gas"), ev.run("main")


def _gas_and_sp(run: TierRun) -> tuple[str, str]:
    if not run.plan.refine_levels:
        raise NotComputable("no_sp_level")
    return run.plan.opt_level_ids[-1], run.plan.refine_levels[-1].level_id


def _dg_r(ev: Evidence, level: str) -> float:
    g = {n: node_g(ev, n, level) for n in ("cyclopentadiene", "cyclopropene", "P1a_n")}
    return (g["P1a_n"] - g["cyclopentadiene"] - g["cyclopropene"]) * KCAL_PER_HARTREE


def obs_dg_r_gas(ev: Evidence) -> float:
    """T2's dG_r (kcal/mol) at the gas level, derived from node G (T13, lead D1)."""
    gas, _ = _gas_and_sp(ev.run("main"))
    return _dg_r(ev, gas)


def obs_dg_r_solvated(ev: Evidence) -> float:
    """T2's dG_r (kcal/mol) at the GFN2 ALPB(dioxane) single-point level."""
    _, sp = _gas_and_sp(ev.run("main"))
    return _dg_r(ev, sp)


def _second_run_tasks(ev: Evidence) -> tuple[list[Any], list[Any], str, str]:
    main = ev.run("main")
    gas, sp = _gas_and_sp(main)
    tasks = main.record.tasks
    return (
        [t for t in tasks if t.level_id == gas],
        [t for t in tasks if t.level_id == sp and t.stage_kind == "single_point"],
        gas,
        sp,
    )


def obs_second_run_gas_cached(ev: Evidence) -> bool:
    """Every gas-level task of the second run is cached with 0 engine calls and 0 rows."""
    gas_tasks, _, _, _ = _second_run_tasks(ev)
    if not gas_tasks:
        raise NotComputable("no_gas_tasks")
    return all(
        t.status == "cached" and t.engine_calls == 0 and t.rows_created == 0 for t in gas_tasks
    )


def obs_second_run_sp_computed(ev: Evidence) -> bool:
    """Every single-point task of the second run is computed and wrote rows."""
    _, sp_tasks, _, _ = _second_run_tasks(ev)
    if not sp_tasks:
        raise NotComputable("no_sp_tasks")
    return all(t.status == "computed" and t.rows_created > 0 for t in sp_tasks)


def obs_second_run_stage_keys(ev: Evidence) -> dict[str, int]:
    """The per-task hit count (``len(stage_keys)``) of the second run's gas tasks."""
    gas_tasks, _, _, _ = _second_run_tasks(ev)
    return {t.task_id: len(t.stage_keys) for t in gas_tasks}


def _ts_nodes(run: TierRun) -> list[str]:
    return [b.node_id for b in run.plan.ts]


def obs_t3_ts_status(ev: Evidence) -> dict[str, str]:
    """The status of each TS node of the primary run, from the summary."""
    run = ev.primary()
    return {n: node_state(ev, n)[0] for n in _ts_nodes(run)}


def obs_t3_dg(node_id: str) -> Callable[[Evidence], float]:
    """An observer of one TS node's dG-dagger (kcal/mol, 1 M)."""
    return lambda ev: dg_dagger(ev, node_id)


def obs_ts_topology(ev: Evidence) -> bool:
    """Whether each TS node has TS-sample audits whose allowed changes are its forming bonds."""
    checked = 0
    for run in ev.runs:
        forming = {
            (b.node_id, t.template_id): sorted(sorted(p) for p in t.forming_bonds)
            for b in run.plan.ts
            for t in b.templates
        }
        for node_id in _ts_nodes(run):
            audits = [
                a
                for a in run.record.topology_audits
                if a.node_id == node_id and a.check == "ts_sample"
            ]
            if not audits:
                return False
            for a in audits:
                allowed = sorted(sorted(p) for p in a.audit.allowed_changes)
                if allowed != forming.get((node_id, a.template_id)):
                    return False
                checked += 1
    return checked > 0


def obs_t4_ts_status(ev: Evidence) -> bool:
    """Whether every TS node of the unmapped plan is computed."""
    run = ev.run("unmapped")
    nodes = _ts_nodes(run)
    return bool(nodes) and all(node_state(ev, n)[0] == "computed" for n in nodes)


def _selectivity(ev: Evidence, label: str) -> dict[str, Any]:
    row = ev.summary_run(ev.run(label))["selectivity"]
    if row is None:
        raise NotComputable(f"no_selectivity:{label}")
    return dict(row)


def obs_t4_major(ev: Evidence) -> str:
    """The unmapped run's major pathway, from the summary's selectivity row."""
    return str(_selectivity(ev, "unmapped")["major_pathway"])


def obs_t4_ddg(ev: Evidence) -> float:
    """The unmapped run's ddG-dagger (kcal/mol), from the summary's selectivity row."""
    return float(_selectivity(ev, "unmapped")["ddG_dagger_kcal_mol"])


def obs_t4_pruning_consistent(ev: Evidence) -> bool:
    """Whether every node a pruning decision names is ``pruned`` in the record and the summary."""
    run = ev.run("pruned")
    states = {n: node_state(ev, n) for n in run.record.nodes}
    for decision in run.record.pruning:
        for node_id in decision.pruned_node_ids:
            status, reason = states.get(node_id, ("missing", None))
            if status != "pruned" or not (reason or "").startswith("pruned_by:"):
                return False
    return True


def obs_t4_pruning_fired(ev: Evidence) -> dict[str, list[str]]:
    """The rules that pruned something in the pruned run, with the nodes they pruned."""
    run = ev.run("pruned")
    return {d.rule_id: list(d.pruned_node_ids) for d in run.record.pruning if d.pruned_node_ids}


def _t5_node_outcome(ev: Evidence, node_id: str) -> str:
    try:
        status, reason = node_state(ev, node_id)
    except NotComputable:
        return "not_run"
    ensemble_reason = None
    for run in ev.runs:
        for unit in run.record.ts_units:
            if unit.node_id == node_id and unit.ensemble is not None:
                ensemble_reason = unit.ensemble.failed_reason or ensemble_reason
    used = next(
        (n.template_id_used for r in ev.runs for n in [r.record.nodes.get(node_id)] if n), None
    )
    detail = reason or ensemble_reason
    if reason and ensemble_reason and reason != ensemble_reason:
        # the node's own reason hides why its ensemble failed (v0.9.0 slice 09): show both
        detail = f"{reason} ({ensemble_reason})"
    return f"{status}:{detail}" if detail else f"{status}@{used}" if used else status


def _t5_gap(ev: Evidence, a_node: str, b_node: str) -> float:
    """G(b) - G(a) in kcal/mol at the energy level."""
    level = _level_for(ev, a_node)
    return (node_g(ev, b_node, level) - node_g(ev, a_node, level)) * KCAL_PER_HARTREE


def obs_t5_proline_gap(ev: Evidence) -> float:
    """G(N-TS) - G(O-TS) (kcal/mol): the selectivity row's pair, else from node energies."""
    for run in ev.runs:
        row = ev.summary_run(run)["selectivity"]
        if row is not None:
            signed = row["signed_ddG_dagger_kcal_mol"]
            if "N_vs_O" in signed:
                return float(signed["N_vs_O"])
            if "O_vs_N" in signed:
                return -float(signed["O_vs_N"])
    return _t5_gap(ev, "TS_proline_O", "TS_proline_N")


def obs_t5_proline_span(ev: Evidence) -> float:
    """G(O-attack TS) - G(enamine) - G(PhNO) (kcal/mol) at the energy level (1 M)."""
    level = _level_for(ev, "TS_proline_O")
    total = (
        node_g(ev, "TS_proline_O", level)
        - node_g(ev, "proline_enamine", level)
        - node_g(ev, "nitrosobenzene", level)
    )
    return total * KCAL_PER_HARTREE


def obs_t5_dma_gap(ev: Evidence) -> float:
    """G(N-14' TS node) - G(O-13 TS node) (kcal/mol) at the energy level (T13)."""
    return _t5_gap(ev, "TS_dma_O", "TS_dma_N")


def obs_t5_rings(ev: Evidence) -> bool:
    """Whether every kept species member and the dimethylamine TS members kept their rings."""
    examined = 0
    for run in ev.runs:
        audits = run.record.topology_audits
        for a in audits:
            if a.role == "species_member" and a.disposition == "kept":
                examined += 1
                if not a.audit.intact_bool:
                    return False
        for unit in run.record.ts_units:
            if unit.node_id not in ("TS_dma_O", "TS_dma_N") or unit.ensemble is None:
                continue
            kept = {m.index for m in unit.ensemble.members}
            for a in audits:
                if a.node_id == unit.node_id and a.check == "ts_sample" and a.member_index in kept:
                    examined += 1
                    if any(c.kind == "spectator_broken" for c in a.audit.changes):
                        return False
    return examined > 0


def _cycle_row(ev: Evidence) -> dict[str, Any]:
    for run in ev.runs:
        for row in ev.summary_run(run)["cycles"]:
            if row["cycle_id"] == CYCLE_ID:
                try:
                    status, _ = node_state(ev, T5_PRIMARY_NODE)
                except NotComputable:
                    status = "not_run"
                if status != "computed":
                    raise NotComputable("not computable: no O-attack TS converged")
                return dict(row)
    raise NotComputable("not computable: no cycle record")


def _cycle_value(ev: Evidence, column: str) -> Any:
    row = _cycle_row(ev)
    value = row[column]
    if value is None and row["refused_reason"] is not None and ev.engine == "gfn2":
        raise NotComputable(f"refused:{row['refused_reason']}")
    return value


def obs_t5_tdts(ev: Evidence) -> list[str | None]:
    """The cycle's TDTS node and the template that node used (R19 T5 wiring)."""
    tdts = _cycle_value(ev, "tdts_node_id")
    used = next(
        (
            r.record.nodes[T5_PRIMARY_NODE].template_id_used
            for r in ev.runs
            if T5_PRIMARY_NODE in r.record.nodes
        ),
        None,
    )
    return [tdts, used]


def obs_summary_consistent(ev: Evidence) -> bool:
    """summary.json lists exactly this tier's runs and each CSV's header equals ``csv_columns``."""
    if ev.summary_dir is None or not ev.summary:
        return False
    digests = sorted(r.record.plan_sha256 for r in ev.runs)
    if sorted(e["plan_sha256"] for e in ev.summary["runs"]) != digests:
        return False
    for table, columns in ev.summary["csv_columns"].items():
        header = (ev.summary_dir / f"{table}.csv").read_text(encoding="utf-8").splitlines()[0]
        if header.split(",") != columns:
            return False
    return True


OBSERVERS: dict[str, Callable[[Evidence], Any]] = {
    "t1.n_conformers": obs_n_conformers,
    "t1.lowest_member_kept": obs_lowest_member_kept,
    "t1.weights_sum_deviation": obs_weights_deviation,
    "t1.gba_minus_glow_hartree": obs_gba_minus_glow,
    "t1.kept_members_intact": obs_kept_members_intact,
    "t2.dG_r_gas_kcal_mol": obs_dg_r_gas,
    "t2.dG_r_solvated_kcal_mol": obs_dg_r_solvated,
    "t2.second_run_gas_cached": obs_second_run_gas_cached,
    "t2.second_run_sp_computed": obs_second_run_sp_computed,
    "t2.second_run_gas_stage_keys": obs_second_run_stage_keys,
    "t3.ts_node_status": obs_t3_ts_status,
    "t3.TS1a_n.dG_dagger_kcal_mol": obs_t3_dg("TS1a_n"),
    "t3.TS1b_n.dG_dagger_kcal_mol": obs_t3_dg("TS1b_n"),
    "ts.topology_allowed_equals_forming": obs_ts_topology,
    "t4.ts_node_status": obs_t4_ts_status,
    "t4.major_pathway": obs_t4_major,
    "t4.ddG_dagger_kcal_mol": obs_t4_ddg,
    "t4.pruning_consistent": obs_t4_pruning_consistent,
    "t4.pruning_fired": obs_t4_pruning_fired,
    "t5.TS_dma_O.node_status": lambda ev: node_state(ev, "TS_dma_O")[0],
    "t5.TS_dma_N.node_status": lambda ev: node_state(ev, "TS_dma_N")[0],
    "t5.dma_gap_kcal_mol": obs_t5_dma_gap,
    "t5.spectator_rings_intact": obs_t5_rings,
    "t5.proline_gap_kcal_mol": obs_t5_proline_gap,
    "t5.proline_span_kcal_mol": obs_t5_proline_span,
    "t5.TS_proline_O.outcome": lambda ev: _t5_node_outcome(ev, "TS_proline_O"),
    "t5.TS_proline_N.outcome": lambda ev: _t5_node_outcome(ev, "TS_proline_N"),
    "t5.TS_dma_N14.outcome": lambda ev: _t5_node_outcome(ev, "TS_dma_N14"),
    "t5.cycle_tdi": lambda ev: _cycle_value(ev, "tdi_node_id"),
    "t5.cycle_tdts": obs_t5_tdts,
    "t5.tof_span_per_s": lambda ev: _cycle_value(ev, "tof_span_per_s"),
    "t5.tof_sos_per_s": lambda ev: _cycle_value(ev, "tof_sos_per_s"),
    "t5.delta_g_rxn_kcal_mol": lambda ev: _cycle_value(ev, "delta_g_rxn_kcal_mol"),
    "summary.consistent": obs_summary_consistent,
}


# --- Evaluation -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class RowResult:
    """The outcome of one row on one tier x engine."""

    id: str
    status: str
    value: Any
    bound: Any
    unit: str
    kind: str
    engine: str
    note: str

    def as_json(self) -> dict[str, Any]:
        """The row as ``assertions.json`` holds it."""
        return {
            "id": self.id,
            "status": self.status,
            "value": self.value,
            "bound": self.bound,
            "unit": self.unit,
            "kind": self.kind,
            "engine": self.engine,
            "note": self.note,
        }


def holds(op: str, value: Any, bound: Any) -> bool:
    """Whether ``value`` meets ``bound`` under ``op`` (a wrong type is a miss, never an error)."""
    try:
        if op == "finite":
            return (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
            )
        if op == "==":
            return bool(value == bound)
        if op == "<":
            return bool(value < bound)
        if op == "<=":
            return bool(value <= bound)
        if op == ">":
            return bool(value > bound)
        if op == ">=":
            return bool(value >= bound)
        if op == "window":
            return bool(bound[0] <= value <= bound[1])
        if op == "approx":
            return bool(abs(value - bound[0]) <= bound[1])
    except TypeError:
        return False
    raise ValueError(f"unknown op {op!r}")


def _json_safe(value: Any) -> Any:
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, tuple):
        return [_json_safe(v) for v in value]
    return value


def evaluate_row(row: TierAssertion, ev: Evidence) -> RowResult:
    """One row's outcome (see the module docstring for the statuses)."""

    def result(status: str, value: Any, note: str) -> RowResult:
        return RowResult(
            row.id,
            status,
            _json_safe(value),
            _json_safe(row.bound),
            row.unit,
            row.kind,
            ev.engine,
            note,
        )

    try:
        value = OBSERVERS[row.target](ev)
    except NotComputable as exc:
        if row.op == "report":
            return result("not_computable", None, str(exc))
        if row.kind == "wiring":
            return result("not_computable", None, str(exc))
        if row.engine_scope != "all" and ev.engine != row.engine_scope:
            return result(
                "not_computable", None, f"{exc}; gated on {row.engine_scope} only (ADR-0047)"
            )
        return result("fail", None, f"not computable: {exc}")
    except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError, AttributeError) as exc:
        return result("fail", None, f"observer_error:{type(exc).__name__}:{exc}")
    if row.op == "report":
        return result("reported", value, "report-only, never gated")
    gated = row.engine_scope == "all" or ev.engine == row.engine_scope
    met = holds(row.op, value, row.bound)
    if not gated:
        return result(
            "reported",
            value,
            f"{'within' if met else 'outside'} the bound; gated on {row.engine_scope} only"
            " (ADR-0047)",
        )
    return result("pass" if met else "fail", value, "")


def evaluate(case: TierCase, ev: Evidence) -> list[RowResult]:
    """Every row of ``case`` on ``ev``."""
    return [evaluate_row(row, ev) for row in case.assertions]


def write_assertions(out: Path, results: Sequence[RowResult]) -> None:
    """Write ``assertions.json``."""
    payload = [r.as_json() for r in results]
    (out / "assertions.json").write_text(
        json.dumps(payload, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )


def failures(results: Sequence[RowResult]) -> list[RowResult]:
    """The rows that failed."""
    return [r for r in results if r.status == "fail"]


def assert_rows(results: Sequence[RowResult]) -> None:
    """Fail with every failed row named, its value, its bound and its note."""
    bad = failures(results)
    assert not bad, "; ".join(
        f"{r.id}: value {r.value!r} vs {r.bound!r} {r.unit} {r.note}" for r in bad
    )


# --- Running (slice 06) ---------------------------------------------------------------------------


def state_dir() -> Path:
    """``ETA_RXNCAT_V090_STATE``: stores and scratch directories, outside the repository."""
    base = os.environ.get("ETA_RXNCAT_V090_STATE")
    assert base, "set ETA_RXNCAT_V090_STATE to a directory outside the repository"
    path = Path(base).resolve()
    assert REPO not in (path, *path.parents), "the state directory must be outside the repository"
    path.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def scratch_cwd(name: str) -> Iterator[Path]:
    """Run in a fresh scratch directory (geomeTRIC writes ``HT.v_*`` files into the cwd)."""
    path = state_dir() / "cwd" / name
    assert not path.exists(), f"{path} exists: every command uses a fresh scratch directory"
    path.mkdir(parents=True)
    previous = os.getcwd()
    os.chdir(path)
    try:
        yield path
    finally:
        os.chdir(previous)


EXO_START = grafted_exo_start
"""The function that makes Tier 4's relaxed TS1b_x start (the seam an offline test replaces)."""


def t4_pruned_plan(engine: str, exo_start: MolecularState) -> RunPlan:
    """Tier 4's pruned plan with TS1b_x starting from ``exo_start`` (the engine-relaxed graft).

    Built as v0.8.0's ``test_t4_pruned`` built it; the committed e2e8 pruned yaml holds only the
    pure graft, which ``grafted_exo_start`` relaxes on the engine first (R33).
    """
    fixture = t4_fixture("t4_mapped_selectivity_pruned.yaml")
    return harness_to_plan(
        MAPPED_YAML,
        engine,
        starts={
            "endo": fixture.pathway("endo").start_state(ENGINE_NAMES[engine]),
            "exo": exo_start,
        },
        conformer_options={"P1b_x": P1B_OPTIONS},
    )


def relax_exo_start(
    engine: str,
    out: Path,
    relax: Callable[..., tuple[MolecularState, dict[str, Any]]] | None = None,
) -> MolecularState:
    """Relax Tier 4's exo graft on ``engine`` once and write ``<out>/exo_start.json``.

    Runs in its own fresh scratch directory (geomeTRIC writes ``HT.v_*`` files into the cwd).
    ``relax`` defaults to ``EXO_START`` (``t4.grafted_exo_start``); the file holds the relaxed
    state, the function's summary as returned and the wall in seconds.
    """
    relax = relax or EXO_START
    fixture = t4_fixture("t4_mapped_selectivity_pruned.yaml")
    recipe = recipe_for(ENGINE_NAMES[engine])
    started = time.monotonic()
    with scratch_cwd(f"t4.{engine}.exo_start"):
        state, summary = relax(fixture, recipe)
    wall = time.monotonic() - started
    out.mkdir(parents=True, exist_ok=True)
    record = {
        "state": state.model_dump(mode="json"),
        "summary": summary,
        "wall_time_s": wall,
    }
    (out / "exo_start.json").write_text(
        json.dumps(record, sort_keys=True, indent=1, default=str) + "\n", encoding="utf-8"
    )
    return state


def tier_commands(
    tier: str,
    engine: str,
    ts_node: str | None = None,
    *,
    exo_start: MolecularState | None = None,
) -> list[tuple[str, RunPlan]]:
    """The commands of a tier x engine in run order: ``(label, plan)``.

    ``ts_node`` selects the per-TS-node Tier 5 entry (one command for that node). Tier 4's pruned
    command needs ``exo_start``, the graft relaxed on the engine: the committed pure graft is never
    run as it stands (R33).
    """
    if ts_node is not None:
        if tier != "t5":
            raise ValueError("a per-TS-node entry exists for Tier 5 only")
        return [(ts_node, t5_node_plan(engine, ts_node))]
    if tier == "t4":
        if exo_start is None:
            raise ValueError("Tier 4's pruned command needs exo_start, the engine-relaxed graft")
        paths = committed_plan_paths(tier, engine)
        return [
            ("unmapped", load_run_plan(paths["unmapped"])),
            ("pruned", t4_pruned_plan(engine, exo_start)),
        ]
    return [
        (label, load_run_plan(path)) for label, path in committed_plan_paths(tier, engine).items()
    ]


def _t4_commands(
    engine: str, out: Path, relax: Callable[..., tuple[MolecularState, dict[str, Any]]] | None
) -> Iterator[tuple[str, RunPlan]]:
    """Tier 4's commands: the unmapped plan, then (after the relaxation) the pruned plan."""
    paths = committed_plan_paths("t4", engine)
    yield "unmapped", load_run_plan(paths["unmapped"])
    yield "pruned", t4_pruned_plan(engine, relax_exo_start(engine, out, relax))


def run_tier(
    tier: str,
    engine: str,
    *,
    ts_node: str | None = None,
    out: Path | None = None,
    engine_factory: Any = None,
    start_order: int = 0,
    commands: Sequence[tuple[str, RunPlan]] | None = None,
    exo_start: Callable[..., tuple[MolecularState, dict[str, Any]]] | None = None,
) -> Evidence:
    """Run a tier x engine (or one Tier 5 TS node), write its files and return the evidence.

    The commands of one tier share one store (T2's second command needs the first's rows). The
    caller checks the host first (SR-2); this function runs no engine unless called.
    ``commands`` replaces the committed plans (the offline fake-engine proof passes its own, and
    then nothing is relaxed). Tier 4 runs the unmapped command, then relaxes the exo graft on the
    engine once (``exo_start``, default ``EXO_START``) and runs the pruned command from it (R33).
    """
    out = out or tier_dir(tier, engine)
    store = state_dir() / "stores" / f"{tier}.{engine}" / "store.sqlite"
    store.parent.mkdir(parents=True, exist_ok=True)
    chosen: Iterable[tuple[str, RunPlan]]
    if commands is not None:
        chosen = list(commands)
    elif tier == "t4" and ts_node is None:
        chosen = _t4_commands(engine, out, exo_start)
    else:
        chosen = tier_commands(tier, engine, ts_node)
    for order, (label, plan) in enumerate(chosen, start=start_order):
        started = time.monotonic()
        with scratch_cwd(f"{tier}.{engine}.{label}"):
            record = run_plan(plan, store, _engine_factory=engine_factory)
        write_run(out, label, order, plan, record, time.monotonic() - started)
    return assemble(out, tier, engine)


def main() -> None:
    """Rewrite every committed plan the harness generates."""
    E2E9.mkdir(parents=True, exist_ok=True)
    for stem in generated_stems():
        path = E2E9 / f"{stem}.plan.yaml"
        path.write_text(plan_text(build_generated(stem), stem), encoding="utf-8", newline="\n")
        print(path.relative_to(DATA.parent))


if __name__ == "__main__":
    main()
