"""Bind and load a ``RunPlan`` before any engine call (v0.8.0, mission R1, R11, R26, R38, R51, R52).

``load_run_plan`` reads a plan file, embeds the graph and seed geometries it names, and refuses
five defects from the raw mapping. ``bind_plan`` checks a validated plan's chemistry, refuses the
rest and returns the ``BoundPlan`` the scheduler runs. ``plan_from_candidate`` builds a plan from
a v0.7.0 enumerated candidate. Binding is pure: no engine is constructed and no store is opened.

The refusals are a closed set of codes (``PlanBindingError.code``). Every other plan defect
is a pydantic ``ValidationError`` from the contracts, or a plain ``ValueError`` where the contracts
admit a binding this module would otherwise drop.
"""

import json
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import yaml
from rdkit import Chem

from eta_rxncat.conformers import (
    ConformerInputError,
    ConformerOptions,
    OpenconfError,
    frozen_atoms,
    graph_key,
    match_graph,
    ts_openconf_settings,
)
from eta_rxncat.conformers.generate import _check_seed, _parse
from eta_rxncat.conformers.openconf_sampler import contains_metal
from eta_rxncat.core import (
    NEUTRAL_ONLY_ENGINES,
    CycleSpec,
    CycleState,
    EnumeratedCandidate,
    EnumerationPlan,
    FreeSpecies,
    FrozenAtoms,
    GraphValidationError,
    MolecularState,
    ReactionGraph,
    ReactionNode,
    RunPlan,
    SpeciesBinding,
    StageConfig,
    StageKind,
    TemplateGeometry,
    TSBinding,
    TSTemplateBinding,
)
from eta_rxncat.core.io import _parse_yaml, _reject_duplicate_pairs
from eta_rxncat.core.models import ScalarValue
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.mapping.enumerator import map_template_indices
from eta_rxncat.optimize import PRFOOptimizer
from eta_rxncat.orchestrator.energetic_span import _state_keys
from eta_rxncat.orchestrator.species import SpeciesSpec
from eta_rxncat.orchestrator.ts import TSRecipe, TSSpec
from eta_rxncat.orchestrator.ts_fallback import _canonical_smiles, enumerated_pathway_inputs

_NOT_CODE: Final = re.compile(r"[^A-Za-z0-9_.:+=,@-]")


class PlanBindingError(ValueError):
    """A plan refused by one of the closed binder codes.

    Attributes:
        code: ``<name>:<id>[:...]``, matching RunData ``Code`` (``/`` and spaces become ``_``).
    """

    def __init__(self, *parts: str) -> None:
        """Join ``parts`` into the code, which is also the message."""
        self.code = ":".join(_NOT_CODE.sub("_", part) for part in parts)
        super().__init__(self.code)


# --- The bound plan -----------------------------------------------------------------------------


@dataclass(frozen=True)
class BoundLevel:
    """One level of theory as the scheduler runs it.

    Attributes:
        level_id: The plan's level id.
        engine_stage: The level's engine stage; its kind is replaced by ``stage``.
        engine_runtime: Unkeyed engine constructor arguments.
        optimizer: The optimizer the level names, or ``None``.
        optimizer_options: The level's scalar optimizer settings.
    """

    level_id: str
    engine_stage: StageConfig
    engine_runtime: Mapping[str, ScalarValue]
    optimizer: str | None
    optimizer_options: Mapping[str, ScalarValue]

    def stage(self, kind: StageKind, frozen_atom_indices: Sequence[int] = ()) -> StageConfig:
        """The level's stage of ``kind`` (``constrained_preopt`` needs the frozen atoms)."""
        data = self.engine_stage.model_dump()
        data["kind"] = kind
        if frozen_atom_indices:
            data["frozen_atom_indices"] = list(frozen_atom_indices)
        return StageConfig.model_validate(data)


@dataclass(frozen=True)
class BoundSpecies:
    """One bound component of a non-TS node.

    Attributes:
        node_id: The node.
        template_id: The node's template.
        component_index: Index of the component within the template.
        count: The component's stoichiometric count.
        spec: The species runner's request. Its id is the component's ``label``, else the node id
            (``<node>.<index>`` when the template has several components).
    """

    node_id: str
    template_id: str
    component_index: int
    count: int
    spec: SpeciesSpec


@dataclass(frozen=True)
class BoundTSTemplate:
    """One bound template of a TS node.

    Attributes:
        template_id: The node's template.
        rank: Its rank.
        spec: The TS request: ``ts_id`` is the template id, the start is the graph template's
            geometry with the constrained core as active atoms, and there is no reference.
        core_indices: The template's constrained core.
        expected_face: The face the pathway must have, or ``None``.
        orientation_centers: Atoms whose orientation every member must keep.
        frozen: The frozen atoms with their reasons (v0.10.0, R2): forming-bond atoms and the
            core, the face closure, and the declared ``selectivity_atoms``.
        forming_window_angstrom: The binding's forming-distance window, or ``None``.
    """

    template_id: str
    rank: int
    spec: TSSpec
    core_indices: tuple[int, ...]
    expected_face: tuple[int, ...] | None
    orientation_centers: tuple[int, ...]
    frozen: FrozenAtoms
    forming_window_angstrom: tuple[float, float] | None = None

    @property
    def frozen_indices(self) -> tuple[int, ...]:
        """Atoms the ensemble and its relaxations never move."""
        return tuple(self.frozen.indices)


@dataclass(frozen=True)
class BoundTS:
    """The bound templates of a TS node, in rank order.

    Attributes:
        node_id: The node.
        templates: The templates, rank 1 first.
        reactant_node_ids: The nodes the TS is measured against.
        reactant_key: Sorted ``(SMILES, count)`` over the reactant nodes' rank-1 components.
    """

    node_id: str
    templates: tuple[BoundTSTemplate, ...]
    reactant_node_ids: tuple[str, ...]
    reactant_key: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class BoundPlan:
    """A plan whose bindings all resolved, ready for the scheduler.

    Attributes:
        plan: The validated plan (graph, level order, refinements, gate and energy levels,
            ensemble options, fallback switch).
        levels: Every level, by id.
        species: Per non-TS node, its bound components by (template rank, component index).
        ts: Per TS node, its bound templates.
        tiers: Node ids by ascending priority, sorted by id within a tier.
        cycles: The cycles to analyse.
    """

    plan: RunPlan
    levels: Mapping[str, BoundLevel]
    species: Mapping[str, tuple[BoundSpecies, ...]]
    ts: Mapping[str, BoundTS]
    tiers: tuple[tuple[str, ...], ...]
    cycles: tuple[CycleSpec, ...]


# --- Binding ------------------------------------------------------------------------------------


def bind_plan(plan: RunPlan) -> BoundPlan:
    """Check a validated plan and resolve every binding, before any engine call.

    The checks run in this order and the first failure wins: duplicate level ids, cycle ids and
    bindings; species identity, atom order and, if seeds-only, a seed; charge support (closed
    shell, and a charged node only where every path it takes is charge-safe; v0.10.5); cycle
    compositions; reactant priority; then, per TS template, its ``selectivity_atoms`` and frozen
    atoms.

    Args:
        plan: The plan.

    Returns:
        The bound plan.

    Raises:
        PlanBindingError: ``duplicate_level:<id>``, ``duplicate_cycle:<id>``,
            ``duplicate_binding:<node>``, ``binding_atom_order_mismatch:<node>:<template>:<i>``,
            ``metal_requires_perceived_graph:<node>:<template>:<i>``,
            ``etkdg_needs_smiles:<node>:<template>:<i>``,
            ``perceived_graph_needs_seed:<node>:<template>:<i>``,
            ``seed_graph_mismatch:<node>:<template>:<i>``,
            then (v0.10.5) ``open_shell_run_not_supported_v0105:<node>``,
            ``charged_run_not_supported_v070:<node>`` (a candidate plan with a charged node),
            ``level_engine_neutral_only:<level>:<engine>:<node>``,
            ``charged_ts_sampling_not_supported_v0105:<node>``,
            ``charged_graph_sampling_not_supported_v0105:<node>``,
            ``graph_key_charge_conflict:<node>:<node>``, then
            ``composition_mismatch:<cycle>:<state>``
            (``<state>`` is ``overall`` for the overall reaction),
            ``reactant_priority_after_ts:<ts>:<species>``,
            ``seeds_only_without_seed:<node>``,
            ``selectivity_atom_out_of_range:<node>:<template>:<i>``,
            ``selectivity_atom_duplicate:<node>:<template>:<i>``,
            ``frozen_atoms_cover_all:<node>:<template>``, then (v0.10.4)
            ``breaking_bond_out_of_range``, ``breaking_bond_self``, ``breaking_bond_duplicate``,
            ``breaking_bond_is_forming``, ``allowed_h_move_out_of_range``,
            ``allowed_h_move_not_h``, ``allowed_h_move_partner_element``,
            ``allowed_h_move_same_partner``, ``allowed_h_move_not_active`` or
            ``allowed_h_move_duplicate``, each ``:<node>:<template>:<pair or triple, - joined>``,
            then (v0.10.5, G-E) ``bond_motion_without_breaking_bonds:<node>:<template>`` and
            ``bond_motion_partial_opt_in:<node>:<template>``.
        ValueError: A species binding on a TS node, a TS binding on another node, a TS template
            that is not a single species, invalid conformer options or atom indices, or TS
            ensemble options openconf refuses (``openconf_max_out_exceeds_pool``).
    """
    _check_duplicates(plan)
    nodes = {node.id: node for node in plan.graph.nodes}
    for binding in plan.species:
        _check_identity(nodes[binding.node_id], binding)
    _check_charge_support(plan, nodes)
    for cycle in plan.cycles:
        _check_composition(nodes, cycle)
    for ts in plan.ts:
        for reactant in ts.reactant_node_ids:
            if nodes[reactant].priority > nodes[ts.node_id].priority:
                raise PlanBindingError("reactant_priority_after_ts", ts.node_id, reactant)

    species = _bind_species(plan, nodes)
    _check_ts_openconf_options(plan, nodes)
    return BoundPlan(
        plan=plan,
        levels={
            level.id: BoundLevel(
                level_id=level.id,
                engine_stage=level.engine_stage,
                engine_runtime=dict(level.engine_runtime),
                optimizer=level.optimizer,
                optimizer_options=dict(level.optimizer_options),
            )
            for level in plan.levels
        },
        species=species,
        ts={ts.node_id: _bind_ts(nodes, ts, species) for ts in plan.ts},
        tiers=_tiers(plan.graph),
        cycles=tuple(plan.cycles),
    )


def _check_ts_openconf_options(plan: RunPlan, nodes: Mapping[str, ReactionNode]) -> None:
    """Refuse TS openconf settings the sampler would refuse only after the seed search."""
    if plan.ensemble_options.sampler != "openconf":
        return
    for ts in plan.ts:
        for node_template in nodes[ts.node_id].templates:
            symbols = [s for c in node_template.components for s in c.state.symbols]
            try:
                ts_openconf_settings(plan.ensemble_options, contains_metal(symbols))
            except OpenconfError as exc:
                raise ValueError(str(exc)) from exc


def _first_duplicate(values: Iterable[Any]) -> Any:
    seen: set[Any] = set()
    for value in values:
        if value in seen:
            return value
        seen.add(value)
    return None


def _check_duplicates(plan: RunPlan) -> None:
    level = _first_duplicate(level.id for level in plan.levels)
    if level is not None:
        raise PlanBindingError("duplicate_level", level)
    cycle = _first_duplicate(cycle.id for cycle in plan.cycles)
    if cycle is not None:
        raise PlanBindingError("duplicate_cycle", cycle)
    ts_node = _first_duplicate(ts.node_id for ts in plan.ts)
    if ts_node is not None:
        raise PlanBindingError("duplicate_binding", ts_node)
    slot = _first_duplicate((b.node_id, b.template_id, b.component_index) for b in plan.species)
    if slot is not None:
        raise PlanBindingError("duplicate_binding", slot[0])


def _template(node: ReactionNode, template_id: str) -> TemplateGeometry:
    return next(t for t in node.templates if t.id == template_id)


def _check_atom_order(node: ReactionNode, binding: SpeciesBinding) -> None:
    """Refuse unless ``AddHs(smiles)`` has the component's elements, charge and bonds, in order."""
    state = _template(node, binding.template_id).components[binding.component_index].state
    molecule = Chem.MolFromSmiles(binding.smiles)
    if molecule is not None:
        with_h = Chem.AddHs(molecule)
        bonds = sorted(
            tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in with_h.GetBonds()
        )
        if (
            Chem.GetFormalCharge(molecule) == state.charge
            and [a.GetSymbol() for a in with_h.GetAtoms()] == state.symbols
            and bonds == perceive_bonds(state)
        ):
            return
    raise PlanBindingError(
        "binding_atom_order_mismatch",
        node.id,
        binding.template_id,
        str(binding.component_index),
    )


def _check_identity(node: ReactionNode, binding: SpeciesBinding) -> None:
    """Check one binding's species identity (v0.10.0, R11).

    A ``smiles`` species must hold no metal and must be in ``AddHs(smiles)`` order; a
    ``perceived_graph`` species must pass ``_graph_species``.
    """
    if binding.identity == "perceived_graph":
        _graph_species(node, binding)
        return
    state = _template(node, binding.template_id).components[binding.component_index].state
    if contains_metal(state.symbols):
        _refuse_binding("metal_requires_perceived_graph", node, binding)
    _check_atom_order(node, binding)


def _refuse_binding(code: str, node: ReactionNode, binding: SpeciesBinding) -> None:
    raise PlanBindingError(code, node.id, binding.template_id, str(binding.component_index))


def _graph_species(
    node: ReactionNode, binding: SpeciesBinding
) -> tuple[str, tuple[tuple[int, int], ...], tuple[MolecularState, ...]]:
    """Return the key, the bonds and the seeds of a ``perceived_graph`` species (GW-1).

    The graph is perceived from the first seed, which keeps its atom order; every other seed is
    reordered onto it. The bound component must be the same graph.

    Raises:
        PlanBindingError: ``etkdg_needs_smiles``, ``perceived_graph_needs_seed`` or
            ``seed_graph_mismatch`` (another graph, charge or multiplicity).
    """
    state = _template(node, binding.template_id).components[binding.component_index].state
    if ConformerOptions.model_validate(binding.conformer_options).sampler == "etkdg":
        _refuse_binding("etkdg_needs_smiles", node, binding)
    if not binding.seed_geometries:
        _refuse_binding("perceived_graph_needs_seed", node, binding)
    first = binding.seed_geometries[0]
    bonds = tuple(perceive_bonds(first))

    def ordered(other: MolecularState) -> MolecularState:
        order = match_graph(first.symbols, bonds, other.symbols, perceive_bonds(other))
        if order is None or (other.charge, other.spin_multiplicity) != (
            state.charge,
            state.spin_multiplicity,
        ):
            _refuse_binding("seed_graph_mismatch", node, binding)
        assert order is not None
        return MolecularState(
            symbols=first.symbols,
            coordinates=[list(other.coordinates[i]) for i in order],
            charge=other.charge,
            spin_multiplicity=other.spin_multiplicity,
            metadata=dict(other.metadata),
        )

    ordered(state)  # the component is the same species
    seeds = tuple(ordered(seed) for seed in binding.seed_geometries)
    return graph_key(first.symbols, bonds), bonds, seeds


def _states(node: ReactionNode) -> Iterable[MolecularState]:
    return (component.state for template in node.templates for component in template.components)


def _charged(node: ReactionNode) -> bool:
    return any(state.charge != 0 for state in _states(node))


def node_charge_state(node: ReactionNode) -> tuple[int, int]:
    """A node's ``(charge, spin multiplicity)`` as reports show them (v0.10.5, C-7).

    The charge is the rank-1 template's total (a node's templates all agree, R13). The
    multiplicity is ``1 + sum(count x (m - 1))`` over its components: 1 for a closed-shell node,
    the only kind that binds.
    """
    template = min(node.templates, key=lambda t: t.rank)
    unpaired = sum(c.count * (c.state.spin_multiplicity - 1) for c in template.components)
    return template.total_charge, 1 + unpaired


def _node_level_ids(plan: RunPlan, node: ReactionNode) -> list[str]:
    """Every level ``node`` runs on: the opt levels, then each refinement that applies to it.

    The rule is ``refine.applies`` (``reoptimize`` skips TS nodes, ``ts_refine`` runs only on
    them); that module imports this one, so it is restated here.
    """
    is_ts = node.kind == "transition_state"
    refined = [
        r.level_id
        for r in plan.refine_levels
        if r.kind == "single_point" or (r.kind == "ts_refine") == is_ts
    ]
    return list(dict.fromkeys([*plan.opt_level_ids, *refined]))


def _check_charge_support(plan: RunPlan, nodes: Mapping[str, ReactionNode]) -> None:
    """Accept charged closed-shell nodes; refuse what is not charge-safe (v0.10.5, ADR-0102).

    The checks run in this order and the first failure wins: an open-shell component
    (C-1); a candidate plan with any charged node, which the enumeration fallback refuses only at
    run time (C-5); a charged node on a level whose engine is neutral-only (C-2); a charged TS
    node that would run a TS sampler (C-3); a charged ``perceived_graph`` species that is not
    seeds-only (C-4); two ``perceived_graph`` species with one ``graph_key`` and different
    charges (C-6).
    """
    graph_nodes = plan.graph.nodes
    for node in graph_nodes:
        if any(state.spin_multiplicity != 1 for state in _states(node)):
            raise PlanBindingError("open_shell_run_not_supported_v0105", node.id)
    charged = [node for node in graph_nodes if _charged(node)]
    if not charged:
        return
    if plan.candidate is not None:
        raise PlanBindingError("charged_run_not_supported_v070", charged[0].id)
    levels = {level.id: level for level in plan.levels}
    for node in charged:
        for level_id in _node_level_ids(plan, node):
            engine = levels[level_id].engine_stage.engine
            if engine in NEUTRAL_ONLY_ENGINES:
                raise PlanBindingError("level_engine_neutral_only", level_id, engine, node.id)
    if not plan.ensemble_options.seeds_only_bool:
        for node in charged:
            if node.kind == "transition_state":
                raise PlanBindingError("charged_ts_sampling_not_supported_v0105", node.id)
    keys: dict[str, tuple[int, str]] = {}
    for binding in plan.species:
        if binding.identity != "perceived_graph":
            continue
        node = nodes[binding.node_id]
        component = _template(node, binding.template_id).components[binding.component_index]
        charge = component.state.charge
        options = ConformerOptions.model_validate(binding.conformer_options)
        if charge != 0 and not options.seeds_only_bool:
            raise PlanBindingError("charged_graph_sampling_not_supported_v0105", node.id)
        # graph_key has no charge (its digest never changes), so one key may not hold two charges
        key = _graph_species(node, binding)[0]
        seen = keys.setdefault(key, (charge, node.id))
        if seen[0] != charge:
            raise PlanBindingError("graph_key_charge_conflict", seen[1], node.id)


def _composition(
    nodes: Mapping[str, ReactionNode], terms: Iterable[tuple[str, int]]
) -> tuple[Counter[str], int]:
    """Summed elements and charge of ``(node, count)`` terms (a node's templates all agree)."""
    atoms: Counter[str] = Counter()
    charge = 0
    for node_id, count in terms:
        template = nodes[node_id].templates[0]
        for symbol, number in template.element_counts.items():
            atoms[symbol] += count * number
        charge += count * template.total_charge
    return atoms, charge


def _side(species: Sequence[FreeSpecies]) -> list[tuple[str, int]]:
    return [(s.node_id, s.count) for s in species]


def _state_terms(state: CycleState) -> list[tuple[str, int]]:
    return [(state.node_id, 1), *_side(state.free_species)]


def _check_composition(nodes: Mapping[str, ReactionNode], cycle: CycleSpec) -> None:
    """Every state has the first state's composition, and the overall reaction balances (R13)."""
    first = _composition(nodes, _state_terms(cycle.states[0]))
    for key, state in zip(_state_keys(cycle.states), cycle.states, strict=True):
        if _composition(nodes, _state_terms(state)) != first:
            raise PlanBindingError("composition_mismatch", cycle.id, key)
    reactants = _composition(nodes, _side(cycle.overall_reactants))
    if reactants != _composition(nodes, _side(cycle.overall_products)):
        raise PlanBindingError("composition_mismatch", cycle.id, "overall")


def _bind_species(
    plan: RunPlan, nodes: Mapping[str, ReactionNode]
) -> dict[str, tuple[BoundSpecies, ...]]:
    bound: dict[str, list[tuple[int, BoundSpecies]]] = {}
    for binding in plan.species:
        node = nodes[binding.node_id]
        if node.kind == "transition_state":
            raise ValueError(f"species binding on transition-state node '{node.id}'")
        template = _template(node, binding.template_id)
        component = template.components[binding.component_index]
        species_id = component.label or (
            node.id if len(template.components) == 1 else f"{node.id}.{binding.component_index}"
        )
        smiles, bonds, seeds = binding.smiles, None, tuple(binding.seed_geometries)
        if binding.identity == "perceived_graph":
            smiles, bonds, seeds = _graph_species(node, binding)
        options = ConformerOptions.model_validate(binding.conformer_options)
        if options.seeds_only_bool and not seeds:
            raise PlanBindingError("seeds_only_without_seed", node.id)
        spec = SpeciesSpec(
            species_id=species_id,
            smiles=smiles,
            charge=component.state.charge,
            spin_multiplicity=component.state.spin_multiplicity,
            conformer_options=options,
            seed_geometries=seeds,
            bonds=bonds,
        )
        item = BoundSpecies(node.id, template.id, binding.component_index, component.count, spec)
        bound.setdefault(node.id, []).append((template.rank, item))
    return {
        node_id: tuple(
            item for _, item in sorted(items, key=lambda p: (p[0], p[1].component_index))
        )
        for node_id, items in bound.items()
    }


def _bind_frozen(
    node_id: str, template_id: str, start: MolecularState, binding: TSTemplateBinding
) -> FrozenAtoms:
    """Check ``selectivity_atoms`` and compute the template's frozen atoms (v0.10.0, R2, R3)."""
    n_atoms = len(start.symbols)
    declared = binding.selectivity_atoms
    outside = sorted(a for a in declared if a >= n_atoms)
    if outside:
        raise PlanBindingError(
            "selectivity_atom_out_of_range", node_id, template_id, str(outside[0])
        )
    repeated = _first_duplicate(declared)
    if repeated is not None:
        raise PlanBindingError("selectivity_atom_duplicate", node_id, template_id, str(repeated))
    forming = {tuple(sorted(pair)) for pair in binding.forming_bonds}
    bonds = [b for b in perceive_bonds(start) if tuple(sorted(b)) not in forming]
    try:
        frozen = frozen_atoms(
            n_atoms,
            binding.forming_bonds,
            binding.constrained_core,
            declared,
            bonds,
            binding.breaking_bonds,
        )
    except ConformerInputError as exc:
        raise ValueError(f"node '{node_id}', template '{template_id}': {exc}") from exc
    if len(frozen.indices) == n_atoms:
        raise PlanBindingError("frozen_atoms_cover_all", node_id, template_id)
    return frozen


def _bind_identity_fields(
    node_id: str, template_id: str, start: MolecularState, binding: TSTemplateBinding
) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[int, int, int], ...]]:
    """Check ``breaking_bonds`` and ``allowed_h_moves`` and return them (v0.10.4, R7, R8).

    ``breaking_bonds`` come back as sorted pairs: each in range, distinct from its end, not
    repeated and disjoint from the forming pairs. ``allowed_h_moves`` are ``[H, X, Y]``: all in
    range, H an H, X and Y each N, O or S and different, and all three declared active atoms (the
    constrained core or an atom of a forming or breaking pair).
    """
    n_atoms = len(start.symbols)
    forming = {tuple(sorted(pair)) for pair in binding.forming_bonds}
    breaking: list[tuple[int, int]] = []
    for i, j in binding.breaking_bonds:
        pair = (min(i, j), max(i, j))
        text = f"{i}-{j}"
        if pair[0] < 0 or pair[1] >= n_atoms:
            raise PlanBindingError("breaking_bond_out_of_range", node_id, template_id, text)
        if i == j:
            raise PlanBindingError("breaking_bond_self", node_id, template_id, text)
        if pair in breaking:
            raise PlanBindingError("breaking_bond_duplicate", node_id, template_id, text)
        if pair in forming:
            raise PlanBindingError("breaking_bond_is_forming", node_id, template_id, text)
        breaking.append(pair)
    active = {
        *binding.constrained_core,
        *(a for pair in forming for a in pair),
        *(a for pair in breaking for a in pair),
    }
    moves: list[tuple[int, int, int]] = []
    for h, x, y in binding.allowed_h_moves:
        text = f"{h}-{x}-{y}"
        if any(a < 0 or a >= n_atoms for a in (h, x, y)):
            raise PlanBindingError("allowed_h_move_out_of_range", node_id, template_id, text)
        if start.symbols[h] != "H":
            raise PlanBindingError("allowed_h_move_not_h", node_id, template_id, text)
        if any(start.symbols[a] not in _H_MOVE_PARTNERS for a in (x, y)):
            raise PlanBindingError("allowed_h_move_partner_element", node_id, template_id, text)
        if x == y:
            raise PlanBindingError("allowed_h_move_same_partner", node_id, template_id, text)
        if not {h, x, y} <= active:
            raise PlanBindingError("allowed_h_move_not_active", node_id, template_id, text)
        if (h, x, y) in moves:
            raise PlanBindingError("allowed_h_move_duplicate", node_id, template_id, text)
        moves.append((h, x, y))
    return tuple(breaking), tuple(moves)


_H_MOVE_PARTNERS = frozenset({"N", "O", "S"})
"""The elements an allowed H move may name as its two partners (TJ Q-I1 A: tight limits)."""


def _bind_bond_motion(node_id: str, template_id: str, binding: TSTemplateBinding) -> None:
    """Refuse a partial G-E opt-in (v0.10.5, ADR-0103).

    G-E is on only with ``breaking_bonds``, ``min_forming_stretch_overlap`` and
    ``min_bond_motion_score`` all set. A score without breaking bonds is
    ``bond_motion_without_breaking_bonds``; breaking bonds with exactly one of the two values is
    ``bond_motion_partial_opt_in``. Breaking bonds with neither value stay identity-only (CPA).
    """
    score = binding.min_bond_motion_score
    overlap = binding.min_forming_stretch_overlap
    if score is not None and not binding.breaking_bonds:
        raise PlanBindingError("bond_motion_without_breaking_bonds", node_id, template_id)
    if binding.breaking_bonds and (score is None) != (overlap is None):
        raise PlanBindingError("bond_motion_partial_opt_in", node_id, template_id)


def _bind_ts(
    nodes: Mapping[str, ReactionNode],
    binding: TSBinding,
    species: Mapping[str, tuple[BoundSpecies, ...]],
) -> BoundTS:
    node = nodes[binding.node_id]
    if node.kind != "transition_state":
        raise ValueError(f"ts binding on node '{node.id}', which is not a transition state")
    templates = []
    for bound in binding.templates:
        template = _template(node, bound.template_id)
        if len(template.components) != 1 or template.components[0].count != 1:
            raise ValueError(
                f"node '{node.id}': TS template '{template.id}' is not a single species"
            )
        start = MolecularState.model_validate(
            {
                **template.components[0].state.model_dump(),
                "active_atom_indices": list(bound.constrained_core),
            }
        )
        frozen = _bind_frozen(node.id, template.id, start, bound)
        breaking, allowed_h_moves = _bind_identity_fields(node.id, template.id, start, bound)
        _bind_bond_motion(node.id, template.id, bound)
        templates.append(
            BoundTSTemplate(
                template_id=template.id,
                rank=template.rank,
                spec=TSSpec(
                    ts_id=template.id,
                    start=start,
                    forming_bonds=tuple(bound.forming_bonds),
                    breaking_bonds=breaking,
                    allowed_h_moves=allowed_h_moves,
                ),
                core_indices=tuple(bound.constrained_core),
                expected_face=bound.expected_face,
                orientation_centers=tuple(bound.orientation_centers),
                frozen=frozen,
                forming_window_angstrom=bound.forming_window_angstrom,
            )
        )
    key: Counter[str] = Counter()
    for reactant in binding.reactant_node_ids:
        first = min(nodes[reactant].templates, key=lambda t: t.rank)
        for item in species.get(reactant, ()):
            if item.template_id == first.id:
                key[item.spec.smiles] += item.count
    return BoundTS(
        node_id=node.id,
        templates=tuple(templates),
        reactant_node_ids=tuple(binding.reactant_node_ids),
        reactant_key=tuple(sorted(key.items())),
    )


def _tiers(graph: ReactionGraph) -> tuple[tuple[str, ...], ...]:
    tiers: dict[int, list[str]] = {}
    for node in graph.nodes:
        tiers.setdefault(node.priority, []).append(node.id)
    return tuple(tuple(sorted(tiers[priority])) for priority in sorted(tiers))


# --- Loading ------------------------------------------------------------------------------------


def load_run_plan(path: str | Path) -> RunPlan:
    """Read a YAML or JSON plan, embed what it names by path, check it and validate it.

    ``graph_path`` and every species binding's ``seed_xyz`` (a list of XYZ files) are resolved
    relative to the plan file and replaced by ``graph`` and ``seed_geometries``; a seed takes the
    charge and multiplicity of its bound component. A path that cannot be placed is left for the
    model to refuse.

    Args:
        path: The plan file.

    Returns:
        The validated plan, which holds no path.

    Raises:
        PlanBindingError: ``unknown_level:<id>``, ``unbound_node:<id>``,
            ``ts_binding_missing_rank1:<node>``, ``cycle_not_alternating:<cycle>`` or
            ``cycle_unknown_node:<cycle>:<node>``, in that order.
        pydantic.ValidationError: Any other defect of the graph or the plan.
        ValueError: A file that does not parse, repeats a key or is not a valid XYZ file.
        OSError: A file that cannot be read.
    """
    path = Path(path)
    raw = _read_document(path)
    if isinstance(raw, dict):
        raw = _embed(raw, path.parent)
        _check_raw(raw)
    return RunPlan.model_validate(raw)


def _read_document(path: Path) -> Any:
    """Parse one YAML or JSON file, refusing duplicate keys."""
    suffix = path.suffix.lower()
    if suffix not in {".yaml", ".yml", ".json"}:
        raise ValueError(f"{path}: unsupported extension '{path.suffix}' (.yaml, .yml or .json)")
    text = path.read_text(encoding="utf-8")
    try:
        if suffix == ".json":
            return json.loads(text, object_pairs_hook=_reject_duplicate_pairs)
        return _parse_yaml(text)
    except (GraphValidationError, yaml.YAMLError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def _dicts(value: Any) -> list[dict[str, Any]] | None:
    """``value`` if it is a list of mappings, else ``None``."""
    if isinstance(value, list) and all(isinstance(item, dict) for item in value):
        return value
    return None


def _case_file(path: Path) -> Path:
    """The file to read for a path a plan names: itself, or the user's external SI copy.

    A case with ``si.sha256`` keeps listed files outside the repository (v0.10.4, slice 13); the
    resolver checks each one's sha256. The path a record keeps stays the one the plan wrote.
    """
    # a function-level import: the casestudy package imports this module
    from eta_rxncat.casestudy.si import resolve_case_file

    return resolve_case_file(path)


def _embed(raw: dict[str, Any], base: Path) -> dict[str, Any]:
    out = dict(raw)
    if "graph" not in out and isinstance(out.get("graph_path"), str):
        out["graph"] = _read_document(_case_file(base / out.pop("graph_path")))
    species = out.get("species")
    if isinstance(species, list):
        out["species"] = [_embed_seeds(item, out.get("graph"), base) for item in species]
    return out


def _embed_seeds(binding: Any, graph: Any, base: Path) -> Any:
    if not isinstance(binding, dict) or "seed_geometries" in binding:
        return binding
    files = binding.get("seed_xyz")
    if not isinstance(files, list) or not all(isinstance(f, str) for f in files):
        return binding
    state = _raw_component_state(graph, binding)
    if state is None:
        return binding
    out = {k: v for k, v in binding.items() if k != "seed_xyz"}
    out["seed_geometries"] = [
        _read_xyz(_case_file(base / f), state["charge"], state["spin_multiplicity"]) for f in files
    ]
    return out


def _raw_component_state(graph: Any, binding: Mapping[str, Any]) -> dict[str, Any] | None:
    """The raw state of the component a species binding names, if the graph has it."""
    if not isinstance(graph, dict):
        return None
    index = binding.get("component_index")
    for node in _dicts(graph.get("nodes")) or []:
        if node.get("id") != binding.get("node_id"):
            continue
        for template in _dicts(node.get("templates")) or []:
            components = _dicts(template.get("components"))
            if template.get("id") != binding.get("template_id") or components is None:
                continue
            if isinstance(index, int) and 0 <= index < len(components):
                state = components[index].get("state")
                if isinstance(state, dict) and {"charge", "spin_multiplicity"} <= state.keys():
                    return state
    return None


def _read_xyz(path: Path, charge: int, multiplicity: int) -> dict[str, Any]:
    """Read one XYZ file (atom count, comment, ``symbol x y z`` rows) as a raw state."""
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        count = int(lines[0].split()[0])
        rows = [lines[2 + i].split() for i in range(count)]
        return {
            "symbols": [row[0] for row in rows],
            "coordinates": [[float(row[k]) for k in (1, 2, 3)] for row in rows],
            "charge": charge,
            "spin_multiplicity": multiplicity,
        }
    except (IndexError, ValueError) as exc:
        raise ValueError(f"{path}: not a valid XYZ file: {exc}") from exc


# --- The five raw checks (R51) ------------------------------------------------------------------


def _check_raw(raw: Mapping[str, Any]) -> None:
    """Raise the five codes a validated plan can no longer show; skip fields of the wrong shape."""
    graph = ReactionGraph.model_validate(raw.get("graph"))
    _check_raw_levels(raw)
    _check_raw_bound(raw, graph)
    _check_raw_rank1(raw, graph)
    _check_raw_cycles(raw, graph)


def _check_raw_levels(raw: Mapping[str, Any]) -> None:
    levels = _dicts(raw.get("levels"))
    if levels is None or not all(isinstance(level.get("id"), str) for level in levels):
        return
    known = {level["id"] for level in levels}
    referenced: list[Any] = []
    opt = raw.get("opt_level_ids")
    if isinstance(opt, list):
        referenced += opt
    referenced += [r.get("level_id") for r in _dicts(raw.get("refine_levels")) or []]
    referenced += [raw.get("gate_level_id"), raw.get("energy_level_id")]
    for level_id in referenced:
        if isinstance(level_id, str) and level_id not in known:
            raise PlanBindingError("unknown_level", level_id)


def _check_raw_bound(raw: Mapping[str, Any], graph: ReactionGraph) -> None:
    ts = _dicts(raw.get("ts"))
    ts_ok = ts is not None and all(isinstance(b.get("node_id"), str) for b in ts)
    species = _dicts(raw.get("species"))
    species_ok = species is not None and all(
        isinstance(b.get("node_id"), str)
        and isinstance(b.get("template_id"), str)
        and isinstance(b.get("component_index"), int)
        for b in species
    )
    ts_bound = {b["node_id"] for b in ts or []} if ts_ok else set()
    bound = (
        {(b["node_id"], b["template_id"], b["component_index"]) for b in species or []}
        if species_ok
        else set()
    )
    for node in graph.nodes:
        if node.kind == "transition_state":
            if ts_ok and node.id not in ts_bound:
                raise PlanBindingError("unbound_node", node.id)
        elif species_ok:
            first = min(node.templates, key=lambda t: t.rank)
            if any((node.id, first.id, i) not in bound for i in range(len(first.components))):
                raise PlanBindingError("unbound_node", node.id)


def _check_raw_rank1(raw: Mapping[str, Any], graph: ReactionGraph) -> None:
    nodes = {node.id: node for node in graph.nodes}
    for binding in _dicts(raw.get("ts")) or []:
        node_id = binding.get("node_id")
        templates = _dicts(binding.get("templates"))
        if not isinstance(node_id, str) or node_id not in nodes or templates is None:
            continue
        ids = [t.get("template_id") for t in templates]
        known = {t.id for t in nodes[node_id].templates}
        if not all(isinstance(i, str) and i in known for i in ids):
            continue
        first = min(nodes[node_id].templates, key=lambda t: t.rank)
        if not ids or ids[0] != first.id:
            raise PlanBindingError("ts_binding_missing_rank1", node_id)


def _check_raw_cycles(raw: Mapping[str, Any], graph: ReactionGraph) -> None:
    known = {node.id for node in graph.nodes}
    for cycle in _dicts(raw.get("cycles")) or []:
        cycle_id = cycle.get("id")
        if not isinstance(cycle_id, str):
            continue
        states = _dicts(cycle.get("states"))
        if states is not None:
            kinds = [state.get("kind") for state in states]
            if all(k in ("intermediate", "transition_state") for k in kinds):
                pairs = ["intermediate", "transition_state"] * (len(kinds) // 2)
                if len(kinds) < 2 or kinds != pairs:
                    raise PlanBindingError("cycle_not_alternating", cycle_id)
        terms: list[dict[str, Any]] = list(states or [])
        for state in states or []:
            terms += _dicts(state.get("free_species")) or []
        terms += _dicts(cycle.get("overall_reactants")) or []
        terms += _dicts(cycle.get("overall_products")) or []
        for term in terms:
            node_id = term.get("node_id")
            if isinstance(node_id, str) and node_id not in known:
                raise PlanBindingError("cycle_unknown_node", cycle_id, node_id)


# --- Plans from enumerated candidates -----------------------------------------------------------


def plan_from_candidate(
    candidate: EnumeratedCandidate, enumeration_plan: EnumerationPlan, base_plan: RunPlan
) -> RunPlan:
    """Build the plan of one ``ok`` candidate from a plan of the reference graph.

    Levels, refinements, cycles, ensemble options and the selectivity kind are ``base_plan``'s,
    and the plan carries ``candidate`` (R60). So are the nodes the
    candidate leaves unchanged, with their bindings (the base plan's graph holds them in the atom
    order its bindings need). For every node the enumeration substituted:

    * a TS node binds every candidate template in rank order, with the forming bonds and core of
      ``enumerated_pathway_inputs``, the expected face of the selectivity set naming the node, and
      the reference template's orientation centers carried onto the product;
    * any other node binds each template to the SMILES perceived from its grafted geometry, with
      the reference binding's conformer options and no seed. Its graph component is reordered to
      ``AddHs(smiles)`` atom order.

    Args:
        candidate: An ``ok`` candidate of ``enumeration_plan``.
        enumeration_plan: The plan it was enumerated from.
        base_plan: A plan binding the reference graph.

    Returns:
        The candidate's plan, on the candidate's graph.

    Raises:
        FallbackInputError: As ``enumerated_pathway_inputs``.
        ValueError: The candidate is not ``ok``, ``base_plan`` lacks a binding that a substituted
            node needs, or two selectivity sets expect different faces of one node.
    """
    if candidate.status != "ok" or candidate.graph is None:
        raise ValueError(f"candidate '{candidate.candidate_id}' is {candidate.status!r}, not 'ok'")
    suffix = f"__{candidate.candidate_id}"
    base_nodes = {node.id: node for node in base_plan.graph.nodes}
    nodes: list[ReactionNode] = []
    species: list[SpeciesBinding] = []
    ts: list[TSBinding] = []
    for node in candidate.graph.nodes:
        if not all(t.id.endswith(suffix) for t in node.templates):
            if node.id not in base_nodes:
                raise ValueError(f"the base plan has no node '{node.id}'")
            nodes.append(base_nodes[node.id])
            species += [b for b in base_plan.species if b.node_id == node.id]
            ts += [b for b in base_plan.ts if b.node_id == node.id]
        elif node.kind == "transition_state":
            nodes.append(node)
            ts.append(_candidate_ts(candidate, enumeration_plan, base_plan, node, suffix))
        else:
            node, bound = _candidate_species(base_plan, node, suffix)
            nodes.append(node)
            species += bound
    graph = ReactionGraph.model_validate({**dict(candidate.graph), "nodes": nodes})
    return RunPlan.model_validate(
        {
            **dict(base_plan),
            "graph": graph,
            "species": species,
            "ts": ts,
            "candidate": candidate,
        }
    )


def _candidate_ts(
    candidate: EnumeratedCandidate,
    enumeration_plan: EnumerationPlan,
    base_plan: RunPlan,
    node: ReactionNode,
    suffix: str,
) -> TSBinding:
    base = next((b for b in base_plan.ts if b.node_id == node.id), None)
    if base is None:
        raise ValueError(f"the base plan has no ts binding for node '{node.id}'")
    faces = {
        p.expected_face
        for s in enumeration_plan.selectivity_sets
        for p in s.pathways
        if p.node_id == node.id
    }
    if len(faces) > 1:
        raise ValueError(f"node '{node.id}' has different expected faces: {sorted(faces)}")
    templates = []
    for template in sorted(node.templates, key=lambda t: t.rank):
        # The recipe and gates only pass through to the returned inputs; only the seed is used.
        level = base_plan.levels[0]
        inputs = enumerated_pathway_inputs(
            candidate,
            node.id,
            template.id,
            TSRecipe(name=level.id, engine_stage=level.engine_stage, ts_optimizer=PRFOOptimizer()),
            lambda _: {},
        )
        reference = template.id.removesuffix(suffix)
        centers = next(
            (list(t.orientation_centers) for t in base.templates if t.template_id == reference),
            [],
        )
        for record in candidate.records:
            if (record.status, record.node_id, record.template_id) == ("ok", node.id, reference):
                centers = map_template_indices(record, centers)
        templates.append(
            TSTemplateBinding(
                template_id=template.id,
                forming_bonds=list(inputs.seed.forming_bonds),
                constrained_core=list(inputs.core_indices),
                expected_face=next(iter(faces), None),
                orientation_centers=centers,
            )
        )
    return TSBinding(
        node_id=node.id, templates=templates, reactant_node_ids=list(base.reactant_node_ids)
    )


def _candidate_species(
    base_plan: RunPlan, node: ReactionNode, suffix: str
) -> tuple[ReactionNode, list[SpeciesBinding]]:
    templates: list[TemplateGeometry] = []
    bindings: list[SpeciesBinding] = []
    for template in node.templates:
        reference = template.id.removesuffix(suffix)
        base = next(
            (
                b
                for b in base_plan.species
                if (b.node_id, b.template_id, b.component_index) == (node.id, reference, 0)
            ),
            None,
        )
        if base is None:
            raise ValueError(
                f"the base plan has no species binding for node '{node.id}', template '{reference}'"
            )
        (component,) = template.components
        smiles = _canonical_smiles(component.state, node.id)
        state = smiles_ordered(component.state, smiles)
        templates.append(
            TemplateGeometry.model_validate(
                {**dict(template), "components": [{**dict(component), "state": state}]}
            )
        )
        bindings.append(
            SpeciesBinding(
                node_id=node.id,
                template_id=template.id,
                component_index=0,
                smiles=smiles,
                conformer_options=dict(base.conformer_options),
            )
        )
    return ReactionNode.model_validate({**dict(node), "templates": templates}), bindings


def smiles_ordered(state: MolecularState, smiles: str) -> MolecularState:
    """Return ``state`` with its atoms in ``AddHs(smiles)`` order, as the conformer search does.

    Raises:
        eta_rxncat.conformers.ConformerInputError: The geometry is not the molecule of ``smiles``.
    """
    _, with_h, canonical = _parse(smiles, state.charge, state.spin_multiplicity)
    return _check_seed(0, state, with_h, canonical, state.charge, state.spin_multiplicity)
