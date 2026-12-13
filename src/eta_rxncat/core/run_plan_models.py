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
    model_serializer,
    model_validator,
)

from eta_rxncat.core.enumeration_models import EnumeratedCandidate, FallbackRecord
from eta_rxncat.core.graph import ReactionGraph, ReactionNode
from eta_rxncat.core.models import (
    CoreModel,
    EngineIdentity,
    MolecularState,
    NonNegativeInt,
    PositiveFiniteFloat,
    PositiveInt,
    ScalarValue,
    StageConfig,
    _non_finite_keys,
    omit_unset_provisional,
)
from eta_rxncat.core.optimization_models import OptimizerIdentity
from eta_rxncat.core.selectivity_models import (
    DedupRunRecord,
    FrozenAtoms,
    HMoved,
    IdentityReason,
    IdentityRule,
    MetalContact,
    PruningDecision,
    SelectivityKind,
    SelectivityResult,
    TSEnsemble,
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


def _check_rings(rings: list[list[int]]) -> None:
    """Refuse a spectator ring with fewer than 3 atoms, a repeated atom or a negative index."""
    for ring in rings:
        if len(ring) < 3 or len(set(ring)) != len(ring) or min(ring) < 0:
            raise ValueError(f"spectator_rings: {ring} is not a ring of 3 or more distinct atoms")


def _without_empty_rings(data: dict[str, Any], rings: list[list[int]]) -> dict[str, Any]:
    """Drop ``spectator_rings`` from a dump while it is empty, so a v0.8.0 plan's bytes hold."""
    if not rings:
        data.pop("spectator_rings", None)
    return data


class SpeciesBinding(CoreModel):
    """The species behind one component of one template of a non-TS node.

    Attributes:
        node_id: The graph node.
        template_id: The node's template.
        component_index: Index of the component within the template.
        smiles: SMILES of the species; empty (and omitted) for a ``perceived_graph`` species.
        seed_geometries: Embedded starting geometries.
        conformer_options: Scalar conformer-search settings.
        spectator_rings: Atom sets of rings that must stay intact (v0.9.0, R6); omitted from the
            dump while empty, so a plan without any keeps its ``plan_sha256``.
        identity: ``smiles``, or ``perceived_graph``: the species is the bond graph perceived from
            its first seed, for a molecule with no usable SMILES such as a metal complex (v0.10.0,
            R11). Omitted from the dump at ``smiles``.
    """

    node_id: str
    template_id: str
    component_index: NonNegativeInt
    smiles: str = ""
    seed_geometries: list[MolecularState] = Field(default_factory=list)
    conformer_options: dict[str, ScalarValue] = Field(default_factory=dict)
    spectator_rings: list[list[NonNegativeInt]] = Field(default_factory=list)
    identity: Literal["smiles", "perceived_graph"] = "smiles"

    @model_validator(mode="after")
    def _check_options(self) -> Self:
        _check_finite_options("conformer_options", self.conformer_options)
        _check_rings(self.spectator_rings)
        if self.identity == "smiles" and not self.smiles:
            raise ValueError("smiles is required with identity 'smiles'")
        if self.identity == "perceived_graph" and self.smiles:
            raise ValueError("smiles must be absent with identity 'perceived_graph'")
        return self

    @model_serializer(mode="wrap")
    def _omit_default_rings(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.identity == "smiles":
            data.pop("identity", None)
        else:
            data.pop("smiles", None)
        return _without_empty_rings(data, self.spectator_rings)


class TSTemplateBinding(CoreModel):
    """The transition-state inputs of one template; its geometry is the graph's template.

    Attributes:
        template_id: The node's template.
        forming_bonds: Atom pairs whose bonds form.
        constrained_core: Atoms held in the constrained core.
        expected_face: Expected face descriptor, if one is checked.
        orientation_centers: Atoms that define orientation.
        spectator_rings: Atom sets of rings that must stay intact (v0.9.0, R6); omitted from the
            dump while empty, so a plan without any keeps its ``plan_sha256``.
        selectivity_atoms: Atoms that control selectivity without taking part in bond change
            (v0.10.0, R3). The binder adds them to the frozen set; the gate's active core does not
            change. Omitted from the dump while empty, as ``spectator_rings`` is.
        forming_window_angstrom: ``(min, max)`` forming-distance window of every validation of
            this template, replacing the validator's default window (v0.10.1, R24); an
            element-pair table entry still wins for its pair. Omitted from the dump at ``None``.
        min_forming_stretch_overlap: Least forming-stretch overlap of this template's imaginary
            mode, in (0, 1], at every level of the plan, replacing the validator's default
            (v0.10.3, ADR-0094). Omitted from the dump at ``None``.
        breaking_bonds: Atom pairs whose bond breaks (v0.10.4, TJ Q-I7 A). Read by the structure
            identity rule, where a declared pair is set aside like a forming one; by the TS face
            and the frozen atoms, which leave out a breaking partner when two other neighbours
            remain (v0.10.6, ADR-0107); and by G-E (ADR-0103) where a template opts in. Without
            that opt-in, never by P-RFO's mode pick, the overlap, the distance window or the
            in-phase check. Keyed in the ``ts_opt`` stage while non-empty. Omitted from the dump
            while empty, so a plan without any keeps its ``plan_sha256`` and its cached keys.
        allowed_h_moves: Declared ``[H, X, Y]`` triples (v0.10.4, TJ Q-I1 A): the H may sit on X
            or on Y and either counts as the same structure. The binder checks that H is an H, X
            and Y are N, O or S, X differs from Y and all three are declared active atoms. Not
            keyed: it changes a verdict, not a computed value. Omitted from the dump while empty.
        min_bond_motion_score: Least per-bond score of G-E (v0.10.5, ADR-0103), in (0, 1]: every
            declared forming and breaking bond must move the declared way by at least this much
            along the imaginary mode. Set together with ``breaking_bonds`` and
            ``min_forming_stretch_overlap``, it opts the template into G-E: the signed P-RFO
            first-step pick and the signed overlap (a partial opt-in is a bind error). The value
            is verdict-only and never keyed; the switch is keyed through the optimizer. Omitted
            from the dump at ``None``.
    """

    template_id: str
    forming_bonds: list[tuple[StrictInt, StrictInt]]
    constrained_core: list[StrictInt]
    expected_face: tuple[StrictInt, ...] | None = None
    orientation_centers: list[StrictInt] = Field(default_factory=list)
    spectator_rings: list[list[NonNegativeInt]] = Field(default_factory=list)
    selectivity_atoms: list[NonNegativeInt] = Field(default_factory=list)
    forming_window_angstrom: tuple[PositiveFiniteFloat, PositiveFiniteFloat] | None = None
    min_forming_stretch_overlap: Annotated[float, Field(gt=0, le=1, allow_inf_nan=False)] | None = (
        None
    )
    breaking_bonds: list[tuple[StrictInt, StrictInt]] = Field(default_factory=list)
    allowed_h_moves: list[tuple[StrictInt, StrictInt, StrictInt]] = Field(default_factory=list)
    min_bond_motion_score: Annotated[float, Field(gt=0, le=1, allow_inf_nan=False)] | None = None

    @model_validator(mode="after")
    def _check_spectator_rings(self) -> Self:
        _check_rings(self.spectator_rings)
        window = self.forming_window_angstrom
        if window is not None and not window[0] < window[1]:
            raise ValueError(f"forming_window_angstrom {list(window)} needs min below max")
        return self

    @model_serializer(mode="wrap")
    def _omit_default_rings(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if not self.selectivity_atoms:
            data.pop("selectivity_atoms", None)
        if self.forming_window_angstrom is None:
            data.pop("forming_window_angstrom", None)
        if self.min_forming_stretch_overlap is None:
            data.pop("min_forming_stretch_overlap", None)
        if not self.breaking_bonds:
            data.pop("breaking_bonds", None)
        if not self.allowed_h_moves:
            data.pop("allowed_h_moves", None)
        if self.min_bond_motion_score is None:
            data.pop("min_bond_motion_score", None)
        return _without_empty_rings(data, self.spectator_rings)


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
        topology_policy: ``gate`` drops a conformer whose covalent topology changed from its
            declared graph before dedup and the energy window; ``report`` keeps it and records the
            change (v0.9.0, R3). Omitted from the dump at its default, so a v0.8.0 plan keeps its
            ``plan_sha256``.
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
    topology_policy: Literal["gate", "report"] = "gate"

    @model_serializer(mode="wrap")
    def _omit_default_topology_policy(
        self, handler: SerializerFunctionWrapHandler
    ) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.topology_policy == "gate":
            data.pop("topology_policy", None)
        return data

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
            n_atoms = len(template.components[binding.component_index].state.symbols)
            for ring in binding.spectator_rings:
                if max(ring) >= n_atoms:
                    raise ValueError(
                        f"species binding: node '{node.id}' spectator ring {ring} names an atom "
                        f"beyond the component's {n_atoms}"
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
            geometry = {t.id: t for t in node.templates}
            for template in binding.templates:
                n_atoms = sum(
                    len(c.state.symbols) for c in geometry[template.template_id].components
                )
                for ring in template.spectator_rings:
                    if max(ring) >= n_atoms:
                        raise ValueError(
                            f"ts binding '{node.id}': spectator ring {ring} of template "
                            f"'{template.template_id}' names an atom beyond its {n_atoms}"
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
        sigma_provisional_reason: Why a free energy of this node rests on a provisional sigma
            (v0.10.0, R12); omitted from the dump while ``None``.
        e_hartree_by_level: Electronic energy (Eh) per level id: that of the member with the
            lowest G at the level (ties to the lowest member index), count-summed over a species
            node's components as G is. It is not the object G is: for a multi-member ensemble G
            is the ensemble's, E one member's (ADR-0093). A single point's level holds that
            member's single-point E, reported and never gated (ADR-0047). Omitted from the dump
            while empty.
    """

    node_id: str
    status: NodeStatus
    template_id_used: str | None
    fallback: FallbackRecord | None
    g_hartree_by_level: dict[str, FiniteFloat]
    reason_code: _Code | None
    sigma_provisional_reason: _Code | None = None
    e_hartree_by_level: dict[str, FiniteFloat] = Field(default_factory=dict)

    @model_serializer(mode="wrap")
    def _omit_unset(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data = omit_unset_provisional(handler(self))
        if not self.e_hartree_by_level:
            data.pop("e_hartree_by_level", None)
        return data


def _check_ordered(name: str, keys: list[Any], *, unique: bool) -> None:
    """Refuse a list that is not in key order or, when ``unique``, repeats a key."""
    if any(a > b for a, b in zip(keys, keys[1:], strict=False)):
        raise ValueError(f"{name} are not in canonical order")
    if unique and len(set(keys)) != len(keys):
        raise ValueError(f"{name} repeat a key")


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


class SampleKeyRecord(CoreModel):
    """The stage keys of one TS ensemble sample (v0.8.0, R61).

    Attributes:
        index: The sample's index in the ensemble; 0 is the seed.
        source: ``seed``, ``openconf:<k>``, ``fragment_embed:<k>`` or ``perturb:<k>``.
        pre_relax_key: The ``constrained_preopt`` row's key, if pre-relaxed.
        ts_opt_key: The ``ts_opt`` row's key, if searched.
        frequency_key: The ``frequency`` row's key, if computed.
        ff_energy_kcal_mol: openconf's force-field energy of an ``openconf`` sample, provenance
            only (v0.10.0, R8); omitted from the dump when ``None``.
        sampling_energy_rel_kcal_mol: A ``crest`` sample's energy at CREST's level relative to
            its block's lowest, in kcal/mol, provenance only (v0.10.4, R16); omitted when
            ``None``.
    """

    index: NonNegativeInt
    source: _Code
    pre_relax_key: str | None = None
    ts_opt_key: str | None = None
    frequency_key: str | None = None
    ff_energy_kcal_mol: FiniteFloat | None = None
    sampling_energy_rel_kcal_mol: FiniteFloat | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_energy(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in ("ff_energy_kcal_mol", "sampling_energy_rel_kcal_mol"):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data


class FrequencyDispositionRecord(CoreModel):
    """What a species run did with one ``frequency`` row (v0.8.0, R61).

    Attributes:
        frequency_key: The row's stage key.
        kind: ``kept``, ``superseded_by_push`` or ``dropped``.
        reason: The drop reason; ``None`` unless ``dropped``.
        superseded_by_key: The pushed row's key; ``None`` unless ``superseded_by_push``.
    """

    frequency_key: str
    kind: Literal["kept", "superseded_by_push", "dropped"]
    reason: _Code | None = None
    superseded_by_key: str | None = None


class StallRecord(CoreModel):
    """One optimization the geomeTRIC watchdog stopped in this run (v0.8.0, R61).

    Stalls are never cached, so a rerun that hits every row has none.

    Attributes:
        node_id: The node.
        template_id: The template, if any.
        level_id: The level.
        stage_kind: ``constrained_preopt`` (a TS sample) or ``geometry_opt`` (a conformer).
        sample_index: The TS sample index, or the species conformer id.
        code: The reason code of the stall.
        budget_kind: The watchdog budget missed.
        budget_s: That budget (s).
        last_gap_s: Seconds from the parent's last send (or the spawn) to the kill.
        wall_time_s: The pre-relaxation's wall time; ``None`` for a species stall.
    """

    node_id: str
    template_id: str | None
    level_id: str
    stage_kind: Literal["constrained_preopt", "geometry_opt"]
    sample_index: NonNegativeInt | None
    code: _Code
    budget_kind: Literal["startup", "inactivity"]
    budget_s: FiniteFloat
    last_gap_s: FiniteFloat
    wall_time_s: FiniteFloat | None


class TSUnitRecord(CoreModel):
    """One TS template attempted at one level (v0.8.0, R61).

    Attributes:
        node_id: The TS node.
        template_id: The template.
        level_id: The level.
        engine: The level's engine identity.
        optimizers: The identities of the unit's optimizers.
        fallback: The walk's full record, also when every attempt was the chosen one.
        ensemble: The ensemble, if the walk returned this template's run.
        samples: The seed and every sample drawn, in order.
        stall_cap_reached_bool: Sampling stopped at the stall cap.
        frozen_atoms: The atoms held in sampling and pre-relaxation, with their reasons
            (v0.10.0, R2); omitted from the dump when ``None`` (a record written before).
        min_forming_stretch_overlap: The template's per-TS identity overlap threshold at this
            level (v0.10.3, ADR-0094); omitted from the dump when ``None`` (the default).
        min_bond_motion_score: The template's G-E least per-bond score (v0.10.5, ADR-0103);
            omitted from the dump when ``None`` (a template that does not opt in).
    """

    node_id: str
    template_id: str
    level_id: str
    engine: EngineIdentity
    optimizers: list[OptimizerIdentity] = Field(default_factory=list)
    fallback: FallbackRecord
    ensemble: TSEnsemble | None = None
    samples: list[SampleKeyRecord] = Field(default_factory=list)
    stall_cap_reached_bool: bool = False
    frozen_atoms: FrozenAtoms | None = None
    min_forming_stretch_overlap: PositiveFiniteFloat | None = None
    min_bond_motion_score: PositiveFiniteFloat | None = None

    @model_serializer(mode="wrap")
    def _omit_absent_frozen(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.frozen_atoms is None:
            data.pop("frozen_atoms", None)
        if self.min_forming_stretch_overlap is None:
            data.pop("min_forming_stretch_overlap", None)
        if self.min_bond_motion_score is None:
            data.pop("min_bond_motion_score", None)
        return data


class SpeciesUnitRecord(CoreModel):
    """One bound component of a template run at one level (v0.8.0, R61).

    Attributes:
        node_id: The node.
        template_id: The template.
        component_index: Index of the component within the template.
        level_id: The level.
        engine: The level's engine identity.
        optimizers: The identities of the unit's optimizers.
        stage_keys: The runner's keys, stage kind to keys in run order.
        frequency_dispositions: One entry per ``frequency`` row used, in visit order.
    """

    node_id: str
    template_id: str
    component_index: NonNegativeInt
    level_id: str
    engine: EngineIdentity
    optimizers: list[OptimizerIdentity] = Field(default_factory=list)
    stage_keys: dict[str, list[str]] = Field(default_factory=dict)
    frequency_dispositions: list[FrequencyDispositionRecord] = Field(default_factory=list)


def ts_unit_order(unit: TSUnitRecord) -> tuple[str, str, str]:
    """The canonical sort key of a TS unit."""
    return unit.node_id, unit.template_id, unit.level_id


def species_unit_order(unit: SpeciesUnitRecord) -> tuple[str, str, int, str]:
    """The canonical sort key of a species unit."""
    return unit.node_id, unit.template_id, unit.component_index, unit.level_id


class ConformerMemberRecord(CoreModel):
    """One kept conformer of a species ensemble (v0.9.0, R11, T12).

    Attributes:
        member_index: The member's index in the ensemble.
        source_ids: The pool ids that converged to this member, sorted.
        g_hartree: The member's quasi-RRHO Gibbs free energy (Eh).
        g_rel_kcal_mol: ``g_hartree`` relative to the ensemble's lowest member (kcal/mol).
        degeneracy: 2 for a chiral conformer of a graph-achiral molecule, else 1.
        boltzmann_weight: The member's Boltzmann weight (degeneracy included).
        frequency_key: The stage key of the ``frequency`` row the runner used for this member
            (T15); empty in a record written without it, and then left out of the serialised
            form. It equals the key of the member's ``kept`` row in ``SpeciesUnitRecord``.
    """

    member_index: NonNegativeInt
    source_ids: list[NonNegativeInt] = Field(min_length=1)
    g_hartree: FiniteFloat
    g_rel_kcal_mol: FiniteFloat
    degeneracy: Literal[1, 2]
    boltzmann_weight: FiniteFloat
    frequency_key: str = ""

    @model_serializer(mode="wrap")
    def _omit_empty_key(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if not self.frequency_key:
            data.pop("frequency_key", None)
        return data


class DroppedConformerRecord(CoreModel):
    """One conformer the runner left out of the ensemble (v0.9.0, R11, T12).

    Attributes:
        source_id: The pool id.
        reason_code: The runner's drop code verbatim (``energy_window``, ``mirror_partner``,
            ``topology_changed:<kind>``, ...).
    """

    source_id: NonNegativeInt
    reason_code: _Code


class SpeciesConformerRecord(CoreModel):
    """The conformer ensemble of one species unit, recorded where the runner built it (T12).

    The key is the key of the unit's ``SpeciesUnitRecord``.

    Attributes:
        node_id: The node.
        template_id: The template.
        component_index: Index of the component within the template.
        level_id: The level.
        temperature_k: The ensemble's temperature (K).
        ensemble_gibbs_hartree: The ensemble free energy (Eh).
        lowest_index: Index of the lowest-G member.
        members: The kept conformers, in ensemble order.
        dropped: The dropped conformers, sorted by ``source_id``.
        sampler_used: Which sampler made the pool (v0.10.0, R4c). ``None`` only on a record
            written before v0.10.0, which used ETKDG (``sampler`` reads that). ``seeds_only``:
            no sampler ran (v0.10.1).
        sampler_fallback_reason: openconf's code behind an ``etkdg_fallback``.
        torsion_supplement: The openconf torsion supplement, when openconf made the pool.
        torsion_supplement_sha256: The sha256 of the supplement's rule (absent for ``none``).
        rmsd_heavy_atom_only: ``True`` for a metal-containing species. It names the v0.10.0 (T10)
            basis, heavy-atom RMSD over H-suppressed automorphisms. Since v0.10.4 (ADR-0098) a
            species of two or more conformers is deduplicated by the graph-consistent pairing over
            every atom (``dedup_run`` says what it did), so for such a record the flag no longer
            says how it was deduplicated. It is still written, so a released record keeps its bytes.
        pool_size: Conformers in the pool, seeds included (v0.10.4, R17); ``None`` in an older
            record and then left out of the dump.
        pre_dedup_survivors: How many of them the pre-dedup kept (v0.10.4, R17).
        lowest_is_seed_bool: Whether the lowest-G member came from a seed (v0.10.4, R17).
        pool_dedup: What the pairing did in the pool pre-dedup, and each merge it decided
            (ADR-0098, decision 7); ``None`` when fewer than two structures were compared.
        dedup_run: The same for the dedup after the optimizations.
        dedup_after_push_run: The same for the dedup after the imaginary-mode pushes (R53).
        mirror_method: ``pairing`` for a graph-achiral SMILES species, whose g the mirror pairing
            decided (v0.10.5, ADR-0104). ``None`` for any other species (g is 1 with no geometric
            check) and in a record written before v0.10.5, whose g came from the SMILES
            automorphism table; omitted from the dump while ``None``.
        mirror_outcome: ``mirror_pairing_refused`` when a mirror pairing was refused
            (``PairingError``, ADR-0104): that g is 1 and those partners were kept. Omitted while
            ``None``.

    The sampler fields and ``rmsd_heavy_atom_only`` are omitted from a dump while ``None``, as is
    ``sigma_provisional_reason`` (v0.10.0, R12): set when any member's sigma is a provisional 1,
    so every free energy of the set carries it.
    """

    node_id: str
    template_id: str
    component_index: NonNegativeInt
    level_id: str
    temperature_k: FiniteFloat
    ensemble_gibbs_hartree: FiniteFloat
    lowest_index: NonNegativeInt
    members: list[ConformerMemberRecord] = Field(min_length=1)
    dropped: list[DroppedConformerRecord] = Field(default_factory=list)
    sampler_used: Literal["etkdg", "openconf", "etkdg_fallback", "seeds_only"] | None = None
    sampler_fallback_reason: _Code | None = None
    torsion_supplement: _Code | None = None
    torsion_supplement_sha256: str | None = None
    rmsd_heavy_atom_only: bool | None = None
    sigma_provisional_reason: _Code | None = None
    pool_size: NonNegativeInt | None = None
    pre_dedup_survivors: NonNegativeInt | None = None
    lowest_is_seed_bool: bool | None = None
    pool_dedup: DedupRunRecord | None = None
    dedup_run: DedupRunRecord | None = None
    dedup_after_push_run: DedupRunRecord | None = None
    mirror_method: Literal["pairing"] | None = None
    mirror_outcome: Literal["mirror_pairing_refused"] | None = None

    @property
    def sampler(self) -> Literal["etkdg", "openconf", "etkdg_fallback", "seeds_only"]:
        """The sampler of this record; a record without ``sampler_used`` is a legacy ETKDG one."""
        return "etkdg" if self.sampler_used is None else self.sampler_used

    @model_serializer(mode="wrap")
    def _omit_absent_sampler(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in (
            "sampler_used",
            "sampler_fallback_reason",
            "torsion_supplement",
            "torsion_supplement_sha256",
            "rmsd_heavy_atom_only",
            "sigma_provisional_reason",
            "pool_size",
            "pre_dedup_survivors",
            "lowest_is_seed_bool",
            "pool_dedup",
            "dedup_run",
            "dedup_after_push_run",
            "mirror_method",
            "mirror_outcome",
        ):
            if getattr(self, name) is None:
                data.pop(name, None)
        return data


def species_conformer_order(record: SpeciesConformerRecord) -> tuple[str, str, int, str]:
    """The canonical sort key of a species conformer record (the key of its species unit)."""
    return record.node_id, record.template_id, record.component_index, record.level_id


def stall_order(stall: StallRecord) -> tuple[str, str, str, int]:
    """The canonical sort key of a stall (a missing sample index sorts first)."""
    index = -1 if stall.sample_index is None else stall.sample_index
    return stall.node_id, stall.level_id, stall.stage_kind, index


BondChangeKind = Literal["spectator_broken", "spectator_formed", "active_broken", "active_formed"]
"""A covalent bond that differs from the reference; ``active_*`` touches an active atom (M-2)."""


class BondChange(CoreModel):
    """One bond that differs between the reference graph and the perceived end structure.

    Defined here, beside the record that embeds it (``core`` never imports ``orchestrator``), and
    re-exported by ``eta_rxncat.orchestrator.topology_audit``.

    Attributes:
        atoms: The two atom indices, ``i < j``.
        kind: Broken or formed, and whether an active atom is involved.
        distance_start_angstrom: The pair's distance in the start geometry; ``None`` when no start
            geometry was given.
        distance_end_angstrom: The pair's distance in the end geometry.
    """

    atoms: tuple[NonNegativeInt, NonNegativeInt]
    kind: BondChangeKind
    distance_start_angstrom: FiniteFloat | None
    distance_end_angstrom: FiniteFloat

    @model_validator(mode="after")
    def _check_order(self) -> Self:
        if self.atoms[0] >= self.atoms[1]:
            raise ValueError(f"atoms {self.atoms} must have i < j")
        return self


class TopologyAudit(CoreModel):
    """The covalent-topology comparison of one structure with its reference graph (R1, R2).

    Bond lists are not stored (M-3c): the changes, the counts and the fragment counts are.

    Attributes:
        n_bonds_reference: Bonds of the reference graph.
        n_bonds_end: Bonds perceived in the end structure.
        changes: Every differing bond, sorted by atoms; the allowed ones are included.
        allowed_changes: Atom pairs whose change is expected (a TS's forming bonds), sorted.
        fragments_reference: Connected components of the reference graph.
        fragments_end: Connected components of the perceived graph.
        intact_bool: No change remains once the allowed ones are removed.
        identity_rule: ``h_relabel`` when the structure is the reference's chemistry with
            hydrogens relabelled; the changes, counts and fragments are then those of the
            relabelled structure (v0.10.0, slice 08).
        h_relabel: The ``(label, found index)`` pairs that moved, ascending.

    ``identity_rule`` and ``h_relabel`` are omitted from a dump at ``exact``.
    """

    n_bonds_reference: NonNegativeInt
    n_bonds_end: NonNegativeInt
    changes: list[BondChange] = Field(default_factory=list)
    allowed_changes: list[tuple[NonNegativeInt, NonNegativeInt]] = Field(default_factory=list)
    fragments_reference: PositiveInt
    fragments_end: PositiveInt
    intact_bool: bool
    identity_rule: IdentityRule = "exact"
    h_relabel: list[tuple[NonNegativeInt, NonNegativeInt]] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_exact_identity(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.identity_rule == "exact":
            data.pop("identity_rule", None)
            data.pop("h_relabel", None)
        return data

    @model_validator(mode="after")
    def _check_audit(self) -> Self:
        if (self.identity_rule == "h_relabel") != bool(self.h_relabel):
            raise ValueError("identity_rule disagrees with the relabelled pairs")
        if self.h_relabel != sorted(set(self.h_relabel)):
            raise ValueError("h_relabel pairs are not ascending and unique")
        pairs = [c.atoms for c in self.changes]
        if pairs != sorted(pairs) or len(set(pairs)) != len(pairs):
            raise ValueError("changes are not sorted by atoms or repeat a pair")
        if self.allowed_changes != sorted(self.allowed_changes):
            raise ValueError("allowed_changes are not sorted")
        allowed = set(self.allowed_changes)
        remaining = any(c.atoms not in allowed for c in self.changes)
        if self.intact_bool == remaining:
            raise ValueError("intact_bool disagrees with the changes left after the allowed ones")
        return self


AuditCheck = Literal["after_optimize", "after_push", "ts_sample", "refined_ts"]
"""Where in a run the audit was taken."""

AuditRole = Literal["species_member", "ts_sample", "refined_member"]
"""What was audited."""


class TopologyAuditRecord(CoreModel):
    """One audit of one structure, as the run records it (v0.9.0, R7).

    Attributes:
        node_id: The node.
        template_id: The template; ``None`` for a species run outside a template walk.
        component_index: The component of a species template; ``None`` for a TS.
        level_id: The level.
        stage_kind: The stage whose result was audited (``geometry_opt``, ``constrained_preopt``
            or ``ts_opt``).
        member_index: The conformer's source id (species) or the sample or member index (TS).
        check: ``after_optimize`` and ``after_push`` (species), ``ts_sample`` or ``refined_ts``.
        role: ``species_member``, ``ts_sample`` or ``refined_member``.
        start_matches_declared_bool: Whether the perceived start equals the declared graph;
            ``None`` for a TS. Recorded, never gating.
        audit: The comparison.
        disposition: ``kept``, ``excluded`` (a gated species member) or ``recorded`` (a TS).
        reason_code: ``topology_changed:<kind>`` for an excluded member, or a kept one under
            ``report`` that changed; otherwise ``None``. A member the identity rule excluded
            carries ``identity_changed:<reason>`` (v0.10.4).
        identity_reason: Why the structure is not its reference's chemistry (v0.10.4).
        h_moved: ``(H, reference parent, found parent)`` for each H whose neighbour changed.
        metal_contacts_formed: ``(i, j, d_ref_A, d_found_A)`` of each metal-heavy pair gained.
        metal_contacts_lost: The same for each pair lost. Recorded, never gated.
        h_move: ``(H, from, to)`` of each declared H move the structure made.

    The five identity fields are left out of the serialised form while empty, so a record made
    before v0.10.4 keeps its bytes.
    """

    node_id: str
    template_id: str | None
    component_index: NonNegativeInt | None
    level_id: str
    stage_kind: Literal["geometry_opt", "constrained_preopt", "ts_opt"]
    member_index: NonNegativeInt
    check: AuditCheck
    role: AuditRole
    start_matches_declared_bool: bool | None
    audit: TopologyAudit
    disposition: Literal["kept", "excluded", "recorded"]
    reason_code: _Code | None = None
    identity_reason: IdentityReason | None = None
    h_moved: list[HMoved] = Field(default_factory=list)
    metal_contacts_formed: list[MetalContact] = Field(default_factory=list)
    metal_contacts_lost: list[MetalContact] = Field(default_factory=list)
    h_move: list[HMoved] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_empty_identity(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if self.identity_reason is None:
            data.pop("identity_reason", None)
        for name in ("h_moved", "metal_contacts_formed", "metal_contacts_lost", "h_move"):
            if not getattr(self, name):
                data.pop(name, None)
        return data


def topology_audit_order(
    record: TopologyAuditRecord,
) -> tuple[str, str, int, str, str, int, str]:
    """The canonical sort key of an audit record (a missing template or component sorts first)."""
    return (
        record.node_id,
        "" if record.template_id is None else record.template_id,
        -1 if record.component_index is None else record.component_index,
        record.level_id,
        record.stage_kind,
        record.member_index,
        record.check,
    )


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
        ts_units: TS review data, one per (node, template, level), sorted (v0.8.0, R61).
        species_units: Species review data, one per (node, template, component, level), sorted.
        stalls: The stalls of this run, sorted by (node, level, stage kind, sample index).
        topology_audits: The covalent-topology audits of this run, sorted by
            ``topology_audit_order`` (v0.9.0, R7).
        species_conformers: The conformer ensemble of each species unit that ran, sorted by
            ``species_conformer_order`` (v0.9.0, R11, T12).

    The last five lists are left out of the serialised form when empty, so a record without
    them is unchanged. They are not part of ``result_projection``.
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
    ts_units: list[TSUnitRecord] = Field(default_factory=list)
    species_units: list[SpeciesUnitRecord] = Field(default_factory=list)
    stalls: list[StallRecord] = Field(default_factory=list)
    topology_audits: list[TopologyAuditRecord] = Field(default_factory=list)
    species_conformers: list[SpeciesConformerRecord] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_units(self) -> Self:
        """Units are unique, name a node of ``nodes`` and are in canonical order (R61)."""
        _check_ordered("ts_units", [ts_unit_order(u) for u in self.ts_units], unique=True)
        _check_ordered(
            "species_units", [species_unit_order(u) for u in self.species_units], unique=True
        )
        _check_ordered("stalls", [stall_order(s) for s in self.stalls], unique=False)
        _check_ordered(
            "species_conformers",
            [species_conformer_order(c) for c in self.species_conformers],
            unique=True,
        )
        _check_ordered(
            "topology_audits", [topology_audit_order(a) for a in self.topology_audits], unique=False
        )
        named = {u.node_id for u in self.ts_units} | {u.node_id for u in self.species_units}
        named |= {a.node_id for a in self.topology_audits}
        unknown = sorted((named | {s.node_id for s in self.stalls}) - set(self.nodes))
        if unknown:
            raise ValueError(f"units, stalls or audits of unknown nodes: {unknown}")
        return self

    @model_serializer(mode="wrap")
    def _omit_empty_review_lists(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for name in (
            "ts_units",
            "species_units",
            "stalls",
            "topology_audits",
            "species_conformers",
        ):
            if not getattr(self, name):
                data.pop(name, None)
        return data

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
