"""Run-plan and scheduler contracts (v0.8.0): the plan, its bindings and cycles, and the run record.

``RunPlan`` sits beside ``ReactionGraph`` schema 1 and embeds it. Validators here are cheap and
chemistry-free: ids resolve, bindings are complete and cycles alternate. They raise pydantic
``ValidationError``; the binder's closed refusal codes and its chemistry checks live in
``orchestrator``. Every float is finite, except ``SchedulerRun.selectivity.ratio``, which may be
+inf and is written as ``"Infinity"``; each model round-trips through canonical JSON.
"""

import math
from typing import Annotated, Any, Literal, Self

from pydantic import (
    Field,
    FiniteFloat,
    SerializerFunctionWrapHandler,
    StrictInt,
    field_serializer,
    model_validator,
)

from eta_rxncat.core.enumeration_models import EnumeratedCandidate, FallbackRecord
from eta_rxncat.core.graph import ReactionGraph, ReactionNode
from eta_rxncat.core.models import (
    CoreModel,
    MolecularState,
    NonNegativeInt,
    PositiveInt,
    ScalarValue,
    StageConfig,
    _non_finite_keys,
)
from eta_rxncat.core.selectivity_models import (
    PruningDecision,
    SelectivityKind,
    SelectivityResult,
    TSEnsembleOptions,
)

CODE_PATTERN = r"^[A-Za-z0-9_.:+=,@-]+$"
"""A reason or label code; equal to the pattern of ``review.run_data.Code``."""

_Code = Annotated[str, Field(pattern=CODE_PATTERN)]

TaskStatus = Literal["computed", "cached", "pruned", "failed", "stopped", "skipped_upstream"]
"""How a scheduler task ended."""

NodeStatus = Literal["computed", "pruned", "failed", "stopped", "unbound"]
"""How a graph node ended."""


def _check_finite_options(name: str, values: dict[str, ScalarValue]) -> None:
    """Refuse a non-finite float in an option map (it would not round-trip through JSON)."""
    bad = _non_finite_keys(values)
    if bad:
        raise ValueError(f"{name} with non-finite values: {bad}")


class LevelOfTheory(CoreModel):
    """One level of theory of a plan.

    Attributes:
        id: Level identifier.
        engine_stage: Engine, method and options; ``kind`` is ignored (the scheduler sets it).
        engine_runtime: Unkeyed engine runtime settings.
        optimizer: Optimizer of the level, if it names one.
        optimizer_options: Scalar optimizer settings.
    """

    id: str
    engine_stage: StageConfig
    engine_runtime: dict[str, ScalarValue] = Field(default_factory=dict)
    optimizer: Literal["geometric", "prfo"] | None = None
    optimizer_options: dict[str, ScalarValue] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_options(self) -> Self:
        _check_finite_options("engine_runtime", self.engine_runtime)
        _check_finite_options("optimizer_options", self.optimizer_options)
        return self


class RefineLevel(CoreModel):
    """A refinement step applied after the optimization levels.

    Attributes:
        level_id: The level refined at.
        kind: What the refinement does.
        only_lowest_bool: Whether only the lowest TS member is refined.
    """

    level_id: str
    kind: Literal["single_point", "reoptimize", "ts_refine"]
    only_lowest_bool: bool = False


class SpeciesBinding(CoreModel):
    """The species behind one component of one template of a non-TS node.

    Attributes:
        node_id: The graph node.
        template_id: The node's template.
        component_index: Index of the component within the template.
        smiles: SMILES of the species.
        seed_geometries: Embedded starting geometries.
        conformer_options: Scalar conformer-search settings.
    """

    node_id: str
    template_id: str
    component_index: NonNegativeInt
    smiles: str
    seed_geometries: list[MolecularState] = Field(default_factory=list)
    conformer_options: dict[str, ScalarValue] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _check_options(self) -> Self:
        _check_finite_options("conformer_options", self.conformer_options)
        return self


class TSTemplateBinding(CoreModel):
    """The transition-state inputs of one template; its geometry is the graph's template.

    Attributes:
        template_id: The node's template.
        forming_bonds: Atom pairs whose bonds form.
        constrained_core: Atoms held in the constrained core.
        expected_face: Expected face descriptor, if one is checked.
        orientation_centers: Atoms that define orientation.
    """

    template_id: str
    forming_bonds: list[tuple[StrictInt, StrictInt]]
    constrained_core: list[StrictInt]
    expected_face: tuple[StrictInt, ...] | None = None
    orientation_centers: list[StrictInt] = Field(default_factory=list)


class TSBinding(CoreModel):
    """The ranked TS templates of one TS node.

    Attributes:
        node_id: The graph node.
        templates: Template bindings in rank order, the rank-1 template first.
        reactant_node_ids: The nodes the TS is measured against.
    """

    node_id: str
    templates: list[TSTemplateBinding]
    reactant_node_ids: list[str]


class FreeSpecies(CoreModel):
    """A separated species counted beside a cycle state.

    Attributes:
        node_id: The reactant or product node.
        count: How many of it.
    """

    node_id: str
    count: PositiveInt


class CycleState(CoreModel):
    """One state of a catalytic cycle.

    Attributes:
        node_id: The graph node.
        kind: Intermediate or transition state.
        free_species: Species carried beside the state.
    """

    node_id: str
    kind: Literal["intermediate", "transition_state"]
    free_species: list[FreeSpecies] = Field(default_factory=list)


class CycleSpec(CoreModel):
    """A catalytic cycle: alternating states, starting with an intermediate, and its overall step.

    Attributes:
        id: Cycle identifier.
        states: ``I0, T0, ..., I(n-1), T(n-1)``; at least one pair, since the cycle closes on I0.
        overall_reactants: Reactants of the overall reaction.
        overall_products: Products of the overall reaction.
    """

    id: str
    states: list[CycleState] = Field(min_length=2)
    overall_reactants: list[FreeSpecies]
    overall_products: list[FreeSpecies]

    @model_validator(mode="after")
    def _check_alternation(self) -> Self:
        kinds = [state.kind for state in self.states]
        expected = ["intermediate", "transition_state"] * (len(kinds) // 2)
        if kinds != expected:
            raise ValueError(
                f"cycle '{self.id}': states must alternate intermediate and transition_state, "
                f"starting with an intermediate and ending with a transition_state, got {kinds}"
            )
        return self


class RunPlan(CoreModel):
    """Everything a run needs: the graph, the levels, the bindings and the cycles.

    Attributes:
        schema_version: Plan schema version; only ``1`` exists.
        graph: The embedded reaction graph.
        levels: Levels of theory.
        opt_level_ids: Optimization levels, in order.
        refine_levels: Refinements after the optimization levels, in order.
        gate_level_id: Level whose energies gate pruning.
        energy_level_id: Level whose energies feed the cycle analysis.
        species: Species bindings of the non-TS nodes.
        ts: TS bindings of the TS nodes.
        ensemble_options: TS conformer-search settings.
        ts_fallback_bool: Whether TS templates fall back by rank.
        cycles: Catalytic cycles to analyse.
        candidate: The enumerated candidate the plan was built from, if any (v0.8.0, R60). Its
            graph's node ids, order and edges are the plan graph's, and every TS node whose
            templates are all its grafts equals the candidate's node.
        selectivity_kind: What selectivity to score; required exactly when the graph's TS nodes
            carry two or more distinct ``pathway`` labels (R60).
    """

    schema_version: Literal[1]
    graph: ReactionGraph
    levels: list[LevelOfTheory] = Field(min_length=1)
    opt_level_ids: list[str] = Field(min_length=1)
    refine_levels: list[RefineLevel] = Field(default_factory=list)
    gate_level_id: str | None = None
    energy_level_id: str | None = None
    species: list[SpeciesBinding]
    ts: list[TSBinding]
    ensemble_options: TSEnsembleOptions
    ts_fallback_bool: bool = True
    cycles: list[CycleSpec] = Field(default_factory=list)
    candidate: EnumeratedCandidate | None = None
    selectivity_kind: SelectivityKind | None = None

    @model_validator(mode="after")
    def _check_plan(self) -> Self:
        self._check_level_ids()
        nodes = {node.id: node for node in self.graph.nodes}
        self._check_species(nodes)
        self._check_ts(nodes)
        self._check_cycle_nodes(nodes)
        self._check_every_node_bound()
        self._check_candidate(nodes)
        self._check_selectivity_kind()
        return self

    def _check_candidate(self, nodes: dict[str, ReactionNode]) -> None:
        """The candidate is ``ok`` and the plan graph is its graph (R60)."""
        candidate = self.candidate
        if candidate is None:
            return
        graph = candidate.graph
        if candidate.status != "ok" or graph is None:
            raise ValueError(f"candidate '{candidate.candidate_id}' is not 'ok'")
        if [n.id for n in self.graph.nodes] != [n.id for n in graph.nodes]:
            raise ValueError(
                f"candidate '{candidate.candidate_id}': the plan graph's node ids differ"
            )
        if self.graph.edges != graph.edges:
            raise ValueError(f"candidate '{candidate.candidate_id}': the plan graph's edges differ")
        suffix = f"__{candidate.candidate_id}"
        for node in graph.nodes:
            if node.kind != "transition_state":
                continue
            planned = nodes[node.id]
            if all(t.id.endswith(suffix) for t in planned.templates) and planned != node:
                raise ValueError(
                    f"candidate '{candidate.candidate_id}': TS node '{node.id}' differs from the "
                    "candidate's"
                )

    def _check_selectivity_kind(self) -> None:
        """``selectivity_kind`` is set exactly when two or more TS pathways compete (R60)."""
        labels = sorted(
            {
                node.pathway
                for node in self.graph.nodes
                if node.kind == "transition_state" and node.pathway is not None
            }
        )
        if len(labels) >= 2 and self.selectivity_kind is None:
            raise ValueError(f"selectivity_kind is required: TS pathways {labels} compete")
        if len(labels) < 2 and self.selectivity_kind is not None:
            raise ValueError(
                f"selectivity_kind needs two or more TS pathway labels, the graph has {labels}"
            )

    def _check_level_ids(self) -> None:
        known = {level.id for level in self.levels}
        referenced = [("opt_level_ids", i) for i in self.opt_level_ids]
        referenced += [("refine_levels", r.level_id) for r in self.refine_levels]
        for name, value in (
            ("gate_level_id", self.gate_level_id),
            ("energy_level_id", self.energy_level_id),
        ):
            if value is not None:
                referenced.append((name, value))
        for name, level_id in referenced:
            if level_id not in known:
                raise ValueError(f"{name}: unknown level id '{level_id}'")

    def _check_species(self, nodes: dict[str, ReactionNode]) -> None:
        for binding in self.species:
            node = _resolve_node(nodes, binding.node_id, "species binding")
            templates = {t.id: t for t in node.templates}
            template = templates.get(binding.template_id)
            if template is None:
                raise ValueError(
                    f"species binding: node '{node.id}' has no template '{binding.template_id}'"
                )
            if binding.component_index >= len(template.components):
                raise ValueError(
                    f"species binding: node '{node.id}' template '{template.id}' has no "
                    f"component {binding.component_index}"
                )

    def _check_ts(self, nodes: dict[str, ReactionNode]) -> None:
        for binding in self.ts:
            node = _resolve_node(nodes, binding.node_id, "ts binding")
            ranks = {t.id: t.rank for t in node.templates}
            for template in binding.templates:
                if template.template_id not in ranks:
                    raise ValueError(
                        f"ts binding: node '{node.id}' has no template '{template.template_id}'"
                    )
            bound = [ranks[t.template_id] for t in binding.templates]
            if not bound or bound[0] != min(ranks.values()):
                raise ValueError(f"ts binding '{node.id}': the rank-1 template is not bound first")
            if any(a >= b for a, b in zip(bound, bound[1:], strict=False)):
                raise ValueError(f"ts binding '{node.id}': templates are not in rank order")
            for reactant in binding.reactant_node_ids:
                _resolve_node(nodes, reactant, f"ts binding '{node.id}' reactant")

    def _check_cycle_nodes(self, nodes: dict[str, ReactionNode]) -> None:
        for cycle in self.cycles:
            referenced = [state.node_id for state in cycle.states]
            referenced += [f.node_id for state in cycle.states for f in state.free_species]
            referenced += [f.node_id for f in cycle.overall_reactants]
            referenced += [f.node_id for f in cycle.overall_products]
            for node_id in referenced:
                _resolve_node(nodes, node_id, f"cycle '{cycle.id}'")

    def _check_every_node_bound(self) -> None:
        """Every TS node has a TS binding; every other node's rank-1 components are bound."""
        ts_bound = {b.node_id for b in self.ts}
        species_bound = {(b.node_id, b.template_id, b.component_index) for b in self.species}
        for node in self.graph.nodes:
            if node.kind == "transition_state":
                if node.id not in ts_bound:
                    raise ValueError(f"transition-state node '{node.id}' has no ts binding")
                continue
            first = min(node.templates, key=lambda t: t.rank)
            missing = [
                i
                for i in range(len(first.components))
                if (node.id, first.id, i) not in species_bound
            ]
            if missing:
                raise ValueError(
                    f"node '{node.id}' template '{first.id}': components {missing} are not bound"
                )


def _resolve_node(nodes: dict[str, ReactionNode], node_id: str, where: str) -> ReactionNode:
    """Return the graph node ``node_id`` or refuse, naming ``where`` it was referenced."""
    node = nodes.get(node_id)
    if node is None:
        raise ValueError(f"{where}: unknown node id '{node_id}'")
    return node


class TaskOutcome(CoreModel):
    """How one scheduler task ended.

    Attributes:
        task_id: Task identifier.
        phase: Scheduler phase.
        node_id: The node.
        template_id: The template, if the task has one.
        level_id: The level, if the task has one.
        stage_kind: The stage, if the task has one.
        status: How it ended.
        reason_code: Why, when a reason applies.
        stage_keys: Store keys of the task's stages.
        engine_calls: Engine evaluations made.
        rows_created: Store rows written.
    """

    task_id: str
    phase: Literal["A", "B", "C"]
    node_id: str
    template_id: str | None
    level_id: str | None
    stage_kind: str | None
    status: TaskStatus
    reason_code: _Code | None
    stage_keys: list[str]
    engine_calls: NonNegativeInt
    rows_created: NonNegativeInt


class GraphNodeResult(CoreModel):
    """The result of one graph node.

    Attributes:
        node_id: The node.
        status: How it ended.
        template_id_used: The template that produced the result.
        fallback: The ranked attempts, when the node fell back.
        g_hartree_by_level: Free energy (Eh) per level id.
        reason_code: Why, when a reason applies.
    """

    node_id: str
    status: NodeStatus
    template_id_used: str | None
    fallback: FallbackRecord | None
    g_hartree_by_level: dict[str, FiniteFloat]
    reason_code: _Code | None


class EnergeticSpanResult(CoreModel):
    """The energetic-span analysis of one cycle at one level.

    Attributes:
        cycle_id: The cycle.
        energy_level_id: The level of the energies.
        temperature_k: Temperature (K).
        delta_g_rxn_kcal_mol: Reaction free energy (kcal/mol); negative is exergonic. ``None``
            only when the analysis refused before a finite value existed (v0.8.0, R53).
        g_rel_kcal_mol_by_state: Free energy relative to the first state, keyed by state.
        energetic_span_kcal_mol: The energetic span.
        tdi_node_id: The turnover-determining intermediate.
        tdts_node_id: The turnover-determining transition state.
        tdts_before_tdi_bool: Whether the TDTS precedes the TDI in the cycle.
        tof_span_per_s: Turnover frequency from the span (1/s).
        tof_sos_per_s: Turnover frequency from the sum over states (1/s).
        x_tof_by_state: Degree of TOF control, keyed by state.
        refused_reason: Why no analysis was made, if so.
        notes_codes: Notes on the analysis.
    """

    cycle_id: str
    energy_level_id: str
    temperature_k: FiniteFloat
    delta_g_rxn_kcal_mol: FiniteFloat | None
    g_rel_kcal_mol_by_state: dict[str, FiniteFloat]
    energetic_span_kcal_mol: FiniteFloat | None
    tdi_node_id: str | None
    tdts_node_id: str | None
    tdts_before_tdi_bool: bool | None
    tof_span_per_s: FiniteFloat | None
    tof_sos_per_s: FiniteFloat | None
    x_tof_by_state: dict[str, FiniteFloat]
    refused_reason: _Code | None
    notes_codes: list[_Code]

    @model_validator(mode="after")
    def _check_delta_g(self) -> Self:
        if self.delta_g_rxn_kcal_mol is None and self.refused_reason is None:
            raise ValueError("delta_g_rxn_kcal_mol is None without a refused_reason")
        return self


class SchedulerRun(CoreModel):
    """The record of one scheduler run.

    Attributes:
        schema_version: Record schema version; only ``1`` exists.
        plan_sha256: Digest of the canonical plan JSON.
        eta_version: eta-rxncat version that ran.
        nodes: Node results keyed by node id.
        tasks: Task outcomes in scheduler order.
        selectivity: The selectivity result, if one was scored.
        pruning: Pruning decisions.
        cycles: Cycle analyses keyed by cycle id.
        inert_pruning_rule_ids: Untyped rules the scheduler did not evaluate.
        timings: Wall times and host samples.
    """

    schema_version: Literal[1]
    plan_sha256: str
    eta_version: str
    nodes: dict[str, GraphNodeResult]
    tasks: list[TaskOutcome]
    selectivity: SelectivityResult | None
    pruning: list[PruningDecision]
    cycles: dict[str, EnergeticSpanResult]
    inert_pruning_rule_ids: list[str]
    timings: dict[str, FiniteFloat]

    @field_serializer("selectivity", mode="wrap", when_used="json")
    def _infinite_ratio(
        self, selectivity: SelectivityResult | None, handler: SerializerFunctionWrapHandler
    ) -> Any:
        """Write an infinite ``ratio`` as ``"Infinity"``, which reads back as ``inf``.

        JSON has no infinity and the default writes ``null``, which does not read back.
        """
        data = handler(selectivity)
        if selectivity is not None and math.isinf(selectivity.ratio):
            data["ratio"] = "Infinity"
        return data
