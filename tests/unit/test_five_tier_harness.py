"""Offline proof of the v0.9.0 five-tier harness (slice 05, mission R17-R22, G5).

Four things, with no engine: the committed plans for every tier and engine bind and equal what the
builders render (Tier 4 by reference); the tier table is complete and well formed; every assertion
row fails on one mutated record (a report-only row changes its reported value and neither fails nor
passes as a gate), plus one physics mutation per tier; and the harness's own path (store, summary,
walls) runs end to end on a real ``run_plan`` with a fake force-field engine.

The records are built by a golden builder that makes a valid ``SchedulerRun`` for each plan: fake
free energies, three conformers per species, topology audits, TS ensembles, selectivity, pruning
and the Tier 5 cycle. A mutation is a tweak the builder applies, so a mutated record is as valid
as the golden one. Free energies follow Grimme, Chem. Eur. J. 2012, 18, 9955 (DOI
10.1002/chem.201200497); the Tier 5 values follow Cheong & Houk, J. Am. Chem. Soc. 2004, 126,
13912 (DOI 10.1021/ja0464746); Tiers 1-4 follow Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc.
2013, 135, 15642 (DOI 10.1021/ja408437u).
"""

import hashlib
import json
import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "e2e"))

import five_tier as ft  # noqa: E402
import plans  # noqa: E402
import t4 as t4_module  # noqa: E402
import yaml  # noqa: E402
from json_close import assert_json_close_coords  # noqa: E402

from eta_rxncat.core import (  # noqa: E402
    EnergeticSpanResult,
    EngineIdentity,
    FallbackAttempt,
    FallbackRecord,
    GraphNodeResult,
    OptimizerIdentity,
    PathwaySelectivity,
    PruningDecision,
    SampleKeyRecord,
    SchedulerRun,
    SelectivityResult,
    TaskOutcome,
    TopologyAudit,
    TopologyAuditRecord,
    TSEnsemble,
    TSEnsembleMember,
    TSUnitRecord,
)
from eta_rxncat.core.run_plan_models import (  # noqa: E402
    ConformerMemberRecord,
    FrequencyDispositionRecord,
    SpeciesConformerRecord,
    SpeciesUnitRecord,
    topology_audit_order,
)
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan  # noqa: E402
from eta_rxncat.orchestrator.scheduler import _check_plan, canonical_json  # noqa: E402

KCAL = ft.KCAL_PER_HARTREE
PER_ELEMENT = {"C": -38.0, "H": -0.5, "N": -54.0, "O": -75.0}
KT_HARTREE = 0.000944  # k_B T at 298.15 K in hartree, for the fake Boltzmann weights
ENGINE_TAGS = {"gfn2": "xtb_subprocess", "uma": "uma_direct"}

# Barriers of the golden TS nodes (kcal/mol, 1 M): inside every UMA window and with the signs the
# rows gate (endo major); the proline pair reproduces the literature. ``TS_dma_O`` has no barrier:
# O-13 was dropped (TJ, 2026-12-21), so the plans hold no such node (v0.10.7, slice 09).
BARRIERS = {
    "TS1a_n": 17.7,
    "TS1b_n": 25.9,
    "TS1a_x": 19.5,
    "TS1b_x": 21.7,
    "TS_proline_O": 20.3,
    "TS_proline_N": 22.8,
    "TS_dma_N": 18.5,
    "TS_dma_N14": 30.0,
}
SPECIES_OFFSET_KCAL = {"P1a_n": -30.0}
SOLVATED_EXTRA_KCAL = {"P1a_n": -4.2}
"""P1a_n's free energy relative to its elements, so dG_r(gas) = -30 and dG_r(SP) = -34.2."""


# --- Plans ----------------------------------------------------------------------------------------

ALL_PLANS = [
    (tier, engine, label, path)
    for tier in ft.TIERS
    for engine in ft.ENGINES
    for label, path in ft.committed_plan_paths(tier, engine).items()
]


@pytest.mark.parametrize("stem", ft.generated_stems())
def test_regeneration_gives_the_committed_plan(stem: str) -> None:
    """The builder renders the committed file byte for byte."""
    built = ft.build_generated(stem)
    committed = (ft.E2E9 / f"{stem}.plan.yaml").read_text(encoding="utf-8")
    assert ft.plan_text(built, stem) == committed


@pytest.mark.parametrize(("tier", "engine", "label", "path"), ALL_PLANS)
def test_every_plan_binds_offline(tier: str, engine: str, label: str, path: Path) -> None:
    """Every plan of every tier and engine loads, binds and passes the pre-run checks."""
    plan = load_run_plan(path)
    bound = bind_plan(plan)
    _check_plan(bound)
    assert sorted([*bound.species, *bound.ts]) == sorted(n.id for n in plan.graph.nodes)
    assert [lv.id for lv in plan.levels][0] == engine
    assert not any(str(Path(path).parents[2]) in line for line in path.read_text().splitlines())
    print(f"| {tier}.{engine}.{label} | species {sorted(bound.species)} | ts {sorted(bound.ts)} |")


def test_tier4_is_the_e2e8_plans_by_reference_and_not_a_copy() -> None:
    """Tier 4's plan paths are the e2e8 files; no t4 plan exists under e2e9."""
    for engine in ft.ENGINES:
        paths = ft.committed_plan_paths("t4", engine)
        assert {p.parent for p in paths.values()} == {ft.E2E8}
        assert all(p.is_file() for p in paths.values())
    assert sorted(p.name for p in ft.E2E9.glob("t4*")) == []


def test_tier2_plans_hold_the_gfn2_alpb_dioxane_single_point_in_both_engines() -> None:
    """The gas plan has no refine level; the full plan adds a GFN2 ALPB(dioxane) single point."""
    for engine in ft.ENGINES:
        paths = ft.committed_plan_paths("t2", engine)
        gas, full = load_run_plan(paths["gas"]), load_run_plan(paths["main"])
        assert [lv.id for lv in gas.levels] == [engine] and gas.refine_levels == []
        assert [lv.id for lv in full.levels] == [engine, ft.SP_LEVEL_ID]
        (refine,) = full.refine_levels
        assert (refine.level_id, refine.kind) == (ft.SP_LEVEL_ID, "single_point")
        stage = full.levels[1].engine_stage
        assert (stage.engine, stage.method) == ("xtb_subprocess", "gfn2")
        assert (stage.solvation.model, stage.solvation.solvent) == ("alpb", "dioxane")
        assert gas.graph == full.graph or gas.graph.nodes == full.graph.nodes


def test_tier3_plan_has_the_unmapped_and_mapped_ts_with_their_forming_bonds() -> None:
    """TS1a_n starts from its XYZ, TS1b_n from the engine's relaxed graft; two C-C bonds each."""
    starts = {}
    for engine in ft.ENGINES:
        plan = load_run_plan(ft.committed_plan_paths("t3", engine)["main"])
        ts = {b.node_id: b for b in plan.ts}
        assert sorted(ts) == ["TS1a_n", "TS1b_n"]
        for binding in ts.values():
            (template,) = binding.templates
            assert [list(p) for p in template.forming_bonds] == [[1, 2], [3, 5]]
            assert template.constrained_core == [0, 1, 2, 3, 4, 5]
        assert ts["TS1a_n"].reactant_node_ids == ["cyclopentadiene", "cyclopropene"]
        assert ts["TS1b_n"].reactant_node_ids == ["cyclopentadiene", "cyclobutene"]
        node = next(n for n in plan.graph.nodes if n.id == "TS1b_n")
        starts[engine] = node.templates[0].components[0].state.coordinates
    assert starts["gfn2"] != starts["uma"]  # each engine's own promoted relaxed graft


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_tier5_amendments_n14_fifth_node_and_ensemble_sizes(engine: str) -> None:
    """N-14 is a TS node (reported only); UMA keeps 10 + 10, GFN2 takes 5 + 5 (T16).

    R30 (slice 09): the plan holds four TS nodes, not five; ``TS_dma_O`` went with O-13.
    """
    plan = load_run_plan(ft.committed_plan_paths("t5", engine)["main"])
    assert sorted(b.node_id for b in plan.ts) == sorted(ft.T5_TS_NODES)
    assert len(ft.T5_TS_NODES) == 4 and "TS_dma_O" not in ft.T5_TS_NODES
    n14 = next(b for b in plan.ts if b.node_id == "TS_dma_N14")
    assert [t.template_id for t in n14.templates] == ["N_14"]
    assert next(n for n in plan.graph.nodes if n.id == "TS_dma_N14").pathway is None
    sizes = (plan.ensemble_options.n_embed, plan.ensemble_options.n_perturb)
    assert sizes == {"gfn2": (5, 5), "uma": (10, 10)}[engine]


@pytest.mark.parametrize("engine", ft.ENGINES)
@pytest.mark.parametrize("node_id", ft.T5_TS_NODES)
def test_the_per_ts_node_entry_binds_and_holds_only_what_the_node_needs(
    engine: str, node_id: str
) -> None:
    """One TS node, its reactants and (for the O-attack TS) the cycle; no selectivity."""
    whole = load_run_plan(ft.committed_plan_paths("t5", engine)["main"])
    plan = ft.t5_node_plan(engine, node_id)
    _check_plan(bind_plan(plan))
    assert [b.node_id for b in plan.ts] == [node_id]
    assert plan.selectivity_kind is None
    assert plan.ensemble_options == whole.ensemble_options
    assert bool(plan.cycles) == (node_id == ft.T5_PRIMARY_NODE)
    kept = {n.id for n in plan.graph.nodes}
    assert {node_id, *plan.ts[0].reactant_node_ids} <= kept
    if node_id == ft.T5_PRIMARY_NODE:
        assert {"propanal", "product", "proline_enamine", "nitrosobenzene"} <= kept
    else:
        assert kept == {node_id, *plan.ts[0].reactant_node_ids}
    # the TS template is the whole plan's, byte for byte
    ours = next(n for n in plan.graph.nodes if n.id == node_id)
    theirs = next(n for n in whole.graph.nodes if n.id == node_id)
    assert ours == theirs


def test_the_per_node_entry_refuses_a_name_that_is_not_a_ts_node() -> None:
    """A species node or a typo is refused, naming the TS nodes."""
    with pytest.raises(ValueError, match="TS_proline_O"):
        ft.t5_node_plan("gfn2", "proline_enamine")
    with pytest.raises(ValueError, match="Tier 5 only"):
        ft.tier_commands("t3", "gfn2", ts_node="TS1a_n")


def test_the_atm_to_molar_conversion() -> None:
    """dG(1 M) = dG(1 atm) + dn R T ln 24.46: -1.894 kcal/mol for dn = -1, none for dn = 0."""
    assert ft.one_atm_to_one_molar(19.637, -1) == pytest.approx(17.742, abs=2e-3)
    assert ft.one_atm_to_one_molar(25.0, 0) == 25.0
    assert ft.one_atm_to_one_molar(0.0, -1) == pytest.approx(
        -1.8943, abs=2e-4
    )  # the e2e5 fixtures'


# --- The tier table -------------------------------------------------------------------------------


def test_every_row_has_an_observer_a_known_op_and_a_unique_id() -> None:
    """The table is complete: five tiers, unique ids, observers for every target."""
    cases = ft.tier_table()
    assert [c.tier for c in cases] == list(ft.TIERS)
    ids = [a.id for c in cases for a in c.assertions]
    assert len(ids) == len(set(ids))
    ops = {"==", "<", "<=", ">", ">=", "window", "approx", "finite", "report"}
    for case in cases:
        for row in case.assertions:
            assert row.id.startswith(f"{case.tier}.")
            assert row.target in ft.OBSERVERS, row.target
            assert row.op in ops and row.engine_scope in {"all", "uma"}
            assert row.kind in {"physics", "wiring"} and row.source and row.unit


def test_the_windows_in_the_table_are_the_committed_data_never_converted() -> None:
    """T2's and T3's UMA windows equal the e2e5 YAML values (already 1 M, T13)."""
    rows = {a.id: a for c in ft.tier_table() for a in c.assertions}
    e2e5 = ft.E2E5
    t2 = yaml.safe_load((e2e5 / "t2_cp_cyclopropene.yaml").read_text())
    assert list(rows["t2.dG_r_gas_window"].bound) == t2["window_dG_r_1M_kcal_mol"] == [-42.0, -20.0]
    a = yaml.safe_load((e2e5 / "t3_ts1a_n_unmapped.yaml").read_text())
    b = yaml.safe_load((e2e5 / "t3_ts1b_n_mapped.yaml").read_text())
    assert (
        list(rows["t3.TS1a_n_dG_dagger_window"].bound)
        == a["barrier"]["window_dG_dagger_1M_kcal_mol"]
    )
    assert (
        list(rows["t3.TS1b_n_dG_dagger_window"].bound)
        == b["barrier"]["window_dG_dagger_1M_kcal_mol"]
    )
    for row in (rows["t2.dG_r_gas_window"], rows["t3.TS1a_n_dG_dagger_window"]):
        assert "no conversion" in row.source and row.engine_scope == "uma"


def test_the_proline_pair_is_report_only_and_the_dimethylamine_pair_is_gated_on_uma() -> None:
    """TJ's Decision 1 = A: no gate on the proline gap, span or per-node outcome (R19 T5)."""
    rows = {a.id: a for c in ft.tier_table() for a in c.assertions}
    proline = [r for k, r in rows.items() if k.startswith("t5.proline")]
    assert len(proline) == 4 and all(r.op == "report" for r in proline)
    assert rows["t5.N14_outcome_reported"].op == "report"
    gated = ["t5.dma_O13_ts_gate", "t5.dma_N14p_ts_gate", "t5.dma_gap_negative"]
    assert all(rows[k].engine_scope == "uma" and rows[k].op != "report" for k in gated)
    wiring = [r for r in rows.values() if r.id.startswith("t5.wiring")]
    assert len(wiring) == 5 and all(r.kind == "wiring" for r in wiring)
    assert rows["t5.proline_gap_reported"].bound == 2.5
    assert rows["t5.proline_span_reported"].bound == 22.2
    assert "10.1002/chem.201200497" in rows["t5.proline_span_reported"].source
    assert "10.1021/ja0464746" in rows["t5.proline_span_reported"].source
    assert "report" not in {r.op for r in rows.values() if r.kind == "wiring"}


def test_the_table_renders() -> None:
    """The Markdown table the proof prints names every row."""
    text = ft.render_table()
    print("\n" + text)
    assert all(a.id in text for c in ft.tier_table() for a in c.assertions)


# --- The golden records ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Tweaks:
    """What a mutation changes in a golden record (everything defaults to the golden value)."""

    g_shift_kcal: dict[str, float] = field(default_factory=dict)
    ts_failed: dict[str, str] = field(default_factory=dict)
    ensemble_reasons: dict[str, str] = field(default_factory=dict)
    n_members: int = 3
    weight_error: float = 0.0
    gba_shift_hartree: float = 0.0
    lowest_freq_kind: str = "kept"
    broken_species_audit: bool = False
    drop_audits: bool = False
    gas_task_status: str = "cached"
    sp_task_status: str = "computed"
    forming_allowed: bool = True
    selectivity_swap: bool = False
    prune_fires: bool = True
    prune_status: str = "pruned"
    cycle_refused: str | None = None
    ring_broken_node: str | None = None
    gas_stage_keys: int = 3
    scis_with: int = 2
    seed_only: tuple[str, ...] = ()  # TS nodes that sampled the seed only: no audit written
    unaudited: tuple[str, ...] = ()  # TS nodes that drew a sample no search returned: no audit


def _digest(plan: Any) -> str:
    return hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()


def _species_g(node: Any) -> float:
    counts = node.templates[0].element_counts
    return sum(PER_ELEMENT[e] * n for e, n in counts.items())


def _levels(plan: Any) -> list[str]:
    return [*plan.opt_level_ids, *[r.level_id for r in plan.refine_levels]]


def _engine(plan: Any, level_id: str) -> EngineIdentity:
    stage = next(lv for lv in plan.levels if lv.id == level_id).engine_stage
    return EngineIdentity(name=stage.engine, version="fake-1")


def _node_g(plan: Any, node: Any, level: str, tw: Tweaks, binding: Any | None) -> float:
    shift = tw.g_shift_kcal.get(node.id, 0.0) / KCAL
    if node.kind == "transition_state":
        reactants = [
            _species_g(next(n for n in plan.graph.nodes if n.id == r))
            + _species_offset(plan, r, level)
            for r in binding.reactant_node_ids
        ]
        return sum(reactants) + BARRIERS[node.id] / KCAL + shift
    return _species_g(node) + _species_offset(plan, node.id, level) + shift


def _species_offset(plan: Any, node_id: str, level: str) -> float:
    kcal = SPECIES_OFFSET_KCAL.get(node_id, 0.0)
    if level == ft.SP_LEVEL_ID:
        kcal += SOLVATED_EXTRA_KCAL.get(node_id, 0.0)
    return kcal / KCAL


def _audit(
    forming: list[tuple[int, int]], *, intact: bool = True, broken: bool = False
) -> TopologyAudit:
    changes: list[Any] = []
    if not intact or broken:
        from eta_rxncat.core.run_plan_models import BondChange

        changes = [
            BondChange(
                atoms=(0, 1),
                kind="spectator_broken",
                distance_start_angstrom=1.5,
                distance_end_angstrom=2.9,
            )
        ]
    return TopologyAudit(
        n_bonds_reference=10,
        n_bonds_end=10 - len(changes),
        changes=changes,
        allowed_changes=sorted(forming),
        fragments_reference=1,
        fragments_end=1,
        intact_bool=not changes,
    )


def golden_record(
    plan: Any, engine: str, label: str, tw: Tweaks = Tweaks(), *, first_run: bool = False
) -> SchedulerRun:
    """A valid ``SchedulerRun`` of ``plan`` with fake energies; ``tw`` mutates it."""
    ts_bindings = {b.node_id: b for b in plan.ts}
    levels = _levels(plan)
    results: dict[str, GraphNodeResult] = {}
    tasks: list[TaskOutcome] = []
    species_units, conformers, audits, ts_units = [], [], [], []
    labelled: dict[str, str] = {}
    pruned_node_ids: list[str] = []
    rules = list(plan.graph.pathway_pruning_rules)
    for node in plan.graph.nodes:
        is_ts = node.kind == "transition_state"
        failed = tw.ts_failed.get(node.id)
        status, reason, used = "computed", None, node.templates[0].id
        if failed:
            status, reason = "failed", failed
        if node.pathway and node.priority >= 2 and rules and tw.prune_fires:
            status, reason = tw.prune_status, "pruned_by:" + rules[0].id
            pruned_node_ids.append(node.id)
        g_by_level = {}
        if status == "computed":
            g_by_level = {
                lv: _node_g(plan, node, lv, tw, ts_bindings.get(node.id)) for lv in levels
            }
        results[node.id] = GraphNodeResult(
            node_id=node.id,
            status=status,  # type: ignore[arg-type]
            template_id_used=used if status == "computed" else None,
            fallback=None,
            g_hartree_by_level=g_by_level,
            reason_code=reason,
        )
        if is_ts and node.pathway and status == "computed":
            labelled[node.pathway] = node.id
        if is_ts:
            _ts_records(
                plan, engine, node, ts_bindings[node.id], status, reason, tw, audits, ts_units
            )
        elif status == "computed":
            _species_records(
                plan, engine, node, tw, tasks, species_units, conformers, audits, first_run
            )
    selectivity = _selectivity(plan, results, labelled, tw)
    decisions = _pruning(plan, results, labelled, pruned_node_ids, tw)
    record = SchedulerRun(
        schema_version=1,
        plan_sha256=_digest(plan),
        eta_version="0.9.0",
        nodes=dict(sorted(results.items())),
        tasks=tasks,
        selectivity=selectivity,
        pruning=decisions,
        cycles=_cycles(plan, results, tw),
        inert_pruning_rule_ids=[],
        timings={"wall_time_s": 1.5, "phase_a_wall_time_s": 1.0},
        ts_units=sorted(ts_units, key=lambda u: (u.node_id, u.template_id, u.level_id)),
        species_units=sorted(
            species_units, key=lambda u: (u.node_id, u.template_id, u.component_index, u.level_id)
        ),
        species_conformers=sorted(
            conformers, key=lambda c: (c.node_id, c.template_id, c.component_index, c.level_id)
        ),
        topology_audits=sorted([] if tw.drop_audits else audits, key=topology_audit_order),
    )
    return record


def _species_records(plan, engine, node, tw, tasks, units, conformers, audits, first_run) -> None:  # type: ignore[no-untyped-def]
    opt = plan.opt_level_ids[-1]
    sp = plan.refine_levels[-1].level_id if plan.refine_levels else None
    n = tw.n_members
    base = (
        _species_g(node)
        + _species_offset(plan, node.id, opt)
        + tw.g_shift_kcal.get(node.id, 0.0) / KCAL
    )
    gs = [base + 0.0008 * i for i in range(n)]
    weights = [math.exp(-(g - gs[0]) / KT_HARTREE) for g in gs]
    total = sum(weights)
    weights = [w / total for w in weights]
    weights[-1] += tw.weight_error
    g_ba = gs[0] - KT_HARTREE * math.log(total) + tw.gba_shift_hartree
    keys = [f"freq:{node.id}:{i}" for i in range(n)]
    dispositions = [FrequencyDispositionRecord(frequency_key=k, kind="kept") for k in keys]
    if tw.lowest_freq_kind != "kept":
        dispositions[0] = FrequencyDispositionRecord(
            frequency_key=keys[0],
            kind=tw.lowest_freq_kind,
            reason="imaginary_mode",  # type: ignore[arg-type]
        )
    units.append(
        SpeciesUnitRecord(
            node_id=node.id,
            template_id="t1",
            component_index=0,
            level_id=opt,
            engine=_engine(plan, opt),
            optimizers=[OptimizerIdentity(name="geometric", version="fake-1")],
            frequency_dispositions=dispositions,
        )
    )
    conformers.append(
        SpeciesConformerRecord(
            node_id=node.id,
            template_id="t1",
            component_index=0,
            level_id=opt,
            temperature_k=298.15,
            ensemble_gibbs_hartree=g_ba,
            lowest_index=0,
            members=[
                ConformerMemberRecord(
                    member_index=i,
                    source_ids=[i],
                    g_hartree=gs[i],
                    g_rel_kcal_mol=(gs[i] - gs[0]) * KCAL,
                    degeneracy=1,
                    boltzmann_weight=weights[i],
                    frequency_key=keys[i],
                )
                for i in range(n)
            ],
        )
    )
    for i in range(n):
        broken = tw.broken_species_audit and i == 0
        audits.append(
            TopologyAuditRecord(
                node_id=node.id,
                template_id="t1",
                component_index=0,
                level_id=opt,
                stage_kind="geometry_opt",
                member_index=i,
                check="after_optimize",
                role="species_member",
                start_matches_declared_bool=True,
                audit=_audit([], intact=not broken),
                disposition="kept",
            )
        )
    for stage in ("conformer_search", "geometry_opt", "frequency"):
        cached = (not first_run) and tw.gas_task_status == "cached" and sp is not None
        status = "cached" if cached else "computed"
        tasks.append(
            _task(
                node.id,
                opt,
                stage,
                status,
                0 if cached else 3,
                0 if cached else 3,
                tw.gas_stage_keys,
            )
        )
    if sp is not None:
        for stage in ("conformer_search", "geometry_opt", "frequency"):
            tasks.append(_task(node.id, sp, stage, "cached", 0, 0))
        status = tw.sp_task_status
        tasks.append(
            _task(node.id, sp, "single_point", status, 3, 3 if status == "computed" else 0)
        )


def _task(
    node_id: str, level: str, stage: str, status: str, calls: int, rows: int, n_keys: int = 3
) -> TaskOutcome:
    return TaskOutcome(
        task_id=f"A:1:{level}:{node_id}:t1:0:{stage}",
        phase="A",
        node_id=node_id,
        template_id="t1",
        level_id=level,
        stage_kind=stage,
        status=status,  # type: ignore[arg-type]
        reason_code=None,
        stage_keys=[f"{node_id}:{stage}:{i}" for i in range(n_keys)]
        if calls or status == "cached"
        else [],
        engine_calls=calls,
        rows_created=rows,
    )


def _ts_records(plan, engine, node, binding, status, reason, tw, audits, ts_units) -> None:  # type: ignore[no-untyped-def]
    level = plan.opt_level_ids[-1]
    forming = {t.template_id: [tuple(p) for p in t.forming_bonds] for t in binding.templates}
    ensemble_fail = reason if status == "failed" else None
    if status == "failed" and node.id in tw.ensemble_reasons:
        # the node's reason differs from its ensemble's
        ensemble_fail = tw.ensemble_reasons[node.id]
    first = binding.templates[0].template_id
    attempt = FallbackAttempt(
        template_id=first,
        rank=1,
        outcome="chosen" if status == "computed" else "stopped",
        reason=None if status == "computed" else (reason or "failed"),
        wall_time_s=1.0,
    )
    fallback = FallbackRecord(
        node_id=node.id,
        attempts=[attempt],
        chosen_template_id=first if status == "computed" else None,
        stop_reason=None if status == "computed" else (reason or "failed"),
    )
    members = []
    if status == "computed":
        members = [
            TSEnsembleMember(
                index=i,
                source="seed" if i == 0 else f"perturb:{i}",
                start_sha256="0" * 64,
                G_hartree=-1.0 + 0.001 * i,
                degeneracy=1,
                rmsd_to_seed_angstrom=0.1 * i,
                face=[1],
                validation_passed_bool=True,
                weight=1.0 / 3.0 if i < 2 else 1.0 - 2.0 / 3.0,
            )
            for i in range(3)
        ]
        # weights sum to 1 within 1e-12 by construction
    ensemble = TSEnsemble(
        pathway=node.pathway or node.id,
        temperature_k=298.15,
        reactant_key=(("A", 1),),
        recipe_identity=_engine(plan, level),
        members=members,
        G_pathway_hartree=-1.0 if members else None,
        failed_reason=ensemble_fail,
    )
    drawn = []
    if node.id in (*tw.seed_only, *tw.unaudited):
        drawn = [SampleKeyRecord(index=0, source="seed")]
        if node.id in tw.unaudited:
            drawn.append(SampleKeyRecord(index=1, source="openconf:0"))
    ts_units.append(
        TSUnitRecord(
            node_id=node.id,
            template_id=first,
            level_id=level,
            engine=_engine(plan, level),
            fallback=fallback,
            ensemble=ensemble,
            samples=drawn,
        )
    )
    template_id = first
    for sample in range(0 if drawn else 3):
        broken = tw.ring_broken_node == node.id and sample == 0
        allowed = forming[template_id] if tw.forming_allowed else []
        audits.append(
            TopologyAuditRecord(
                node_id=node.id,
                template_id=template_id,
                component_index=None,
                level_id=level,
                stage_kind="ts_opt",
                member_index=sample,
                check="ts_sample",
                role="ts_sample",
                start_matches_declared_bool=None,
                audit=_audit(allowed, intact=True, broken=broken),
                disposition="recorded",
            )
        )


def _selectivity(plan, results, labelled, tw) -> SelectivityResult | None:  # type: ignore[no-untyped-def]
    if plan.selectivity_kind is None or len(labelled) < 2:
        return None
    g = {
        label: results[node].g_hartree_by_level[ft.energy_level(plan)]
        for label, node in labelled.items()
    }
    major = min(g, key=lambda k: g[k])
    minor = next(k for k in g if k != major)
    gap = (g[minor] - g[major]) * KCAL
    if tw.selectivity_swap:
        major, minor = minor, major
    ratio = math.exp(gap / (ft.GAS_CONSTANT_KCAL * ft.TEMPERATURE_K))
    return SelectivityResult(
        ddG_dagger_kcal_mol=gap,
        signed_ddG_dagger_kcal_mol={f"{minor}_vs_{major}": gap},
        ratio=ratio,
        selectivity_percent=100.0 * (ratio - 1.0) / (ratio + 1.0),
        kind=plan.selectivity_kind,
        major_pathway=major,
        temperature_k=298.15,
        per_pathway={
            k: PathwaySelectivity(G_pathway_hartree=v, n_members=3, n_excluded=0, fraction=0.5)
            for k, v in g.items()
        },
    )


def _pruning(plan, results, labelled, pruned_node_ids, tw) -> list[PruningDecision]:  # type: ignore[no-untyped-def]
    rules = list(plan.graph.pathway_pruning_rules)
    if not rules or not tw.prune_fires:
        return []
    rule = rules[0]
    a, b = rule.pathways
    level = ft.energy_level(plan)
    gap = (
        abs(
            results[labelled[a]].g_hartree_by_level[level]
            - results[labelled[b]].g_hartree_by_level[level]
        )
        * KCAL
    )
    return [
        PruningDecision(
            rule_id=rule.id,
            pathways=(a, b),
            ddG_dagger_kcal_mol=gap,
            signed_ddG_dagger_kcal_mol={f"{b}_vs_{a}": gap},
            threshold_kcal_mol=rule.threshold_kcal_mol,
            pruned_node_ids=sorted(pruned_node_ids),
            reason="gap_above_threshold",
        )
    ]


def _cycles(plan, results, tw) -> dict[str, EnergeticSpanResult]:  # type: ignore[no-untyped-def]
    out = {}
    for cycle in plan.cycles:
        level = ft.energy_level(plan)
        ts = results.get("TS_proline_O")
        if ts is None or ts.status != "computed" or tw.cycle_refused:
            reason = tw.cycle_refused or f"missing_energy:{cycle.states[-1].node_id}"
            out[cycle.id] = EnergeticSpanResult(
                cycle_id=cycle.id,
                energy_level_id=level,
                temperature_k=298.15,
                delta_g_rxn_kcal_mol=-12.0 if tw.cycle_refused else None,
                g_rel_kcal_mol_by_state={},
                energetic_span_kcal_mol=None,
                tdi_node_id=None,
                tdts_node_id=None,
                tdts_before_tdi_bool=None,
                tof_span_per_s=None,
                tof_sos_per_s=None,
                x_tof_by_state={},
                refused_reason=reason,
                notes_codes=[],
            )
            continue
        span = ft.KCAL_PER_HARTREE * (
            ts.g_hartree_by_level[level]
            - results["proline_enamine"].g_hartree_by_level[level]
            - results["nitrosobenzene"].g_hartree_by_level[level]
        )
        out[cycle.id] = EnergeticSpanResult(
            cycle_id=cycle.id,
            energy_level_id=level,
            temperature_k=298.15,
            delta_g_rxn_kcal_mol=-12.0,
            g_rel_kcal_mol_by_state={"proline_enamine": 0.0, "TS_proline_O": span},
            energetic_span_kcal_mol=span,
            tdi_node_id="proline_enamine",
            tdts_node_id="TS_proline_O",
            tdts_before_tdi_bool=False,
            tof_span_per_s=1.0e-3,
            tof_sos_per_s=2.0e-3,
            x_tof_by_state={"proline_enamine": 0.0, "TS_proline_O": 1.0},
            refused_reason=None,
            notes_codes=[],
        )
    return out


def fake_relaxed_exo() -> Any:
    """A stand-in for the engine-relaxed exo start: the pure graft with every atom shifted."""
    graft = plans.pure_graft_start()
    moved = [[x + 0.05, y - 0.03, z + 0.02] for x, y, z in graft.coordinates]
    return graft.model_copy(update={"coordinates": moved})


def build_evidence(
    tmp_path: Path,
    tier: str,
    engine: str,
    tweaks: dict[str, Tweaks] | Tweaks | None = None,
    *,
    ts_node: str | None = None,
) -> ft.Evidence:
    """Write a tier x engine's golden runs under ``tmp_path`` and assemble them (the real path)."""
    if isinstance(tweaks, Tweaks) or tweaks is None:
        tweaks = {"*": tweaks or Tweaks()}
    out = ft.tier_dir(tier, engine, tmp_path)
    exo = fake_relaxed_exo() if tier == "t4" else None
    for order, (label, plan) in enumerate(ft.tier_commands(tier, engine, ts_node, exo_start=exo)):
        tw = tweaks.get(label, tweaks.get("*", Tweaks()))
        first = tier == "t2" and label == "gas"
        record = golden_record(plan, engine, label, tw, first_run=first)
        ft.write_run(out, label, order, plan, record, 10.0 + order)
    if tier == "t1":
        # the supplement file the store-reading step writes, with golden counts
        scis = {"openconf": {"diene_v1": {"s_cis": tweaks["*"].scis_with, "total": 3}}}
        (out / ft.SCIS_FILE).write_text(json.dumps(scis), encoding="utf-8")
    return ft.assemble(out, tier, engine)


# --- Golden runs pass every gated row, on both engines -----------------------------------------


@pytest.mark.parametrize("engine", ft.ENGINES)
@pytest.mark.parametrize("tier", ft.TIERS)
def test_golden_records_pass_every_gated_row(tmp_path: Path, tier: str, engine: str) -> None:
    """The unmutated record: no row fails; reported rows carry values; the summary is consistent."""
    evidence = build_evidence(tmp_path, tier, engine)
    results = ft.evaluate(ft.case_for(tier), evidence)
    assert _unexpected(results) == [], [r.as_json() for r in _unexpected(results)]
    by_id = {r.id: r for r in results}
    for row in ft.case_for(tier).assertions:
        if row.id in NO_O13_ROWS:
            # the recorded outcome of slice 05 (promoted ``assertions.json``), not a pass
            got = by_id[row.id]
            assert got.status == NO_O13_ROWS[row.id][engine], got
            assert "no_node:TS_dma_O" in got.note, got
        elif row.op == "report":
            assert by_id[row.id].status == "reported", by_id[row.id]
        elif row.engine_scope == "uma" and engine == "gfn2":
            assert by_id[row.id].status == "reported"
        else:
            assert by_id[row.id].status == "pass", by_id[row.id]
    out = ft.tier_dir(tier, engine, tmp_path)
    assert (out / "summary" / "summary.json").is_file() and (out / "walls.json").is_file()
    assert (out / "scheduler_run.json").is_file() and (out / "plan.json").is_file()
    ft.write_assertions(out, results)
    assert json.loads((out / "assertions.json").read_text())[0]["id"].startswith(tier)


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_assert_rows_takes_the_recorded_outcome_of_the_no_o13_rows(
    tmp_path: Path, engine: str
) -> None:
    """R30, slice 09: ``assert_rows(results, engine)`` accepts the recorded outcome and no other.

    The by-hand ``test_tier[t5.uma]`` and ``test_t5_assemble[t5.uma]`` call it with the engine, so
    the two rows ruled in advance no longer fail them; any other failed row, or a recorded row that
    reads something else, still does. Without the engine the UMA failures are raised, as before.
    """
    results = ft.evaluate(ft.case_for("t5"), build_evidence(tmp_path, "t5", engine))
    ft.assert_rows(results, engine)
    if engine == "uma":
        with pytest.raises(AssertionError, match="dma_O13_ts_gate"):
            ft.assert_rows(results)
    other = "gfn2" if engine == "uma" else "uma"
    if NO_O13_ROWS["t5.dma_O13_ts_gate"][other] != NO_O13_ROWS["t5.dma_O13_ts_gate"][engine]:
        with pytest.raises(AssertionError, match="recorded"):
            ft.assert_rows(results, other)
    ring = next(r for r in results if r.id == "t5.spectator_rings_intact")
    broke = [replace(ring, status="fail") if r.id == ring.id else r for r in results]
    with pytest.raises(AssertionError, match="spectator_rings_intact"):
        ft.assert_rows(broke, engine)


def test_the_t2_directory_holds_both_commands_and_the_primary_is_the_second(tmp_path: Path) -> None:
    """Gas then main on one store; the top-level files are the gas + SP run's; walls per command."""
    ev = build_evidence(tmp_path, "t2", "uma")
    out = ft.tier_dir("t2", "uma", tmp_path)
    assert [r.label for r in ev.runs] == ["gas", "main"]
    assert sorted(p.name for p in (out / "runs").iterdir()) == ["gas", "main"]
    assert (out / "scheduler_run.json").read_bytes() == (
        out / "runs" / "main" / "scheduler_run.json"
    ).read_bytes()
    walls = json.loads((out / "walls.json").read_text())
    assert [c["label"] for c in walls["commands"]] == ["gas", "main"]
    assert walls["stall_count"] == 0 and set(walls) >= {"commands", "nodes", "stall_count"}


def test_summary_is_byte_deterministic_across_assemblies(tmp_path: Path) -> None:
    """eta-rxncat summary on the harness's files writes the same bytes twice (R9 through R20)."""
    build_evidence(tmp_path, "t4", "uma")
    out = ft.tier_dir("t4", "uma", tmp_path)
    first = {p.name: p.read_bytes() for p in (out / "summary").iterdir()}
    ft.assemble(out, "t4", "uma")
    assert {p.name: p.read_bytes() for p in (out / "summary").iterdir()} == first
    assert sorted(first) == [
        "candidates.csv",
        "cycles.csv",
        "nodes.csv",
        "samplers.csv",
        "selectivity.csv",
        "summary.json",
        "topology.csv",
    ]


# --- One mutated record per row -------------------------------------------------------------------

# row id -> (the tweaks that break it, the command label it applies to or "*")
BREAKS: dict[str, Tweaks] = {
    "t1.conformers": Tweaks(n_members=1),
    "t1.lowest_has_no_imaginary_mode": Tweaks(lowest_freq_kind="dropped"),
    "t1.weights_sum_to_one": Tweaks(weight_error=1e-6),
    "t1.boltzmann_g_not_above_lowest": Tweaks(gba_shift_hartree=1e-3),
    "t1.kept_members_topology_intact": Tweaks(broken_species_audit=True),
    "t2.dG_r_gas_present": Tweaks(ts_failed={"P1a_n": "optimization_failed"}),
    "t2.dG_r_gas_window": Tweaks(g_shift_kcal={"P1a_n": +25.0}),
    "t2.second_run_gas_tasks_cached": Tweaks(gas_task_status="computed"),
    "t2.second_run_sp_tasks_computed": Tweaks(sp_task_status="cached"),
    "t3.ts_gates_pass": Tweaks(ts_failed={"TS1a_n": "ts_search_failed:no_reaction_mode"}),
    "t3.TS1a_n_dG_dagger_window": Tweaks(g_shift_kcal={"TS1a_n": +20.0}),
    "t3.TS1b_n_dG_dagger_window": Tweaks(g_shift_kcal={"TS1b_n": -20.0}),
    "t3.ts_topology_records_allowed_forming": Tweaks(forming_allowed=False),
    "t4.ts_gates_pass": Tweaks(ts_failed={"TS1a_x": "ts_search_failed:no_reaction_mode"}),
    "t4.major_is_endo": Tweaks(selectivity_swap=True),
    "t4.ddG_dagger_above_half": Tweaks(g_shift_kcal={"TS1a_x": -1.6}),
    "t4.pruning_consistent": Tweaks(prune_status="computed"),
    "t4.ts_topology_records_allowed_forming": Tweaks(forming_allowed=False),
    "t5.dma_N14p_ts_gate": Tweaks(ts_failed={"TS_dma_N": "ts_validation_failed"}),
    "t5.spectator_rings_intact": Tweaks(ring_broken_node="TS_dma_N"),
}
NO_O13_ROWS = ft.NO_O13_ROWS
"""R30, slice 09: the recorded outcomes of the three rows that read ``TS_dma_O`` (``five_tier``).

A test that mutated those rows to fail them (``test_each_gated_row_fails_on_one_mutated_record``,
``test_a_uma_window_miss_on_gfn2_...``, ``REPORT_CHANGES``) goes, by these names.
TJ 2026-12-22: "DMA test without gate: FINE".
"""
RECORDED_FAILS = frozenset(r for r, by in NO_O13_ROWS.items() if "fail" in by.values())


def _unexpected(results: list[ft.RowResult]) -> list[ft.RowResult]:
    """The failed rows other than the two that read ``TS_dma_O`` (their outcome is recorded)."""
    return [r for r in ft.failures(results) if r.id not in RECORDED_FAILS]


"""Rows broken by a tweak of the record the builder writes. The other rows are broken below:
wiring rows by a wrong cycle value, summary rows by a bad summary file, report rows by a change."""

REPORT_CHANGES: dict[str, Tweaks] = {
    "t1.scis_supplement_reported": Tweaks(scis_with=0),
    "t2.dG_r_solvated_reported": Tweaks(g_shift_kcal={"P1a_n": +3.0}),
    "t2.second_run_gas_cache_hits_reported": Tweaks(gas_stage_keys=5),
    "t4.pruning_fired_reported": Tweaks(prune_fires=False),
    "t3.ts_topology_seed_only_nodes": Tweaks(seed_only=("TS1a_n",)),
    "t4.ts_topology_seed_only_nodes": Tweaks(seed_only=("TS1a_n",)),
    "t5.proline_gap_reported": Tweaks(g_shift_kcal={"TS_proline_N": +1.0}),
    "t5.proline_span_reported": Tweaks(g_shift_kcal={"TS_proline_O": +1.0}),
    "t5.proline_O_outcome_reported": Tweaks(
        ts_failed={"TS_proline_O": "ts_search_failed:no_reaction_mode"}
    ),
    "t5.proline_N_outcome_reported": Tweaks(ts_failed={"TS_proline_N": "ts_validation_failed"}),
    "t5.N14_outcome_reported": Tweaks(ts_failed={"TS_dma_N14": "ts_validation_failed"}),
}
WIRING_BREAKS: dict[str, tuple[str, Any]] = {
    "t5.wiring_tdi_is_enamine": ("tdi_node_id", "TS_proline_N"),
    "t5.wiring_tdts_is_O_Anti_10": ("tdts_node_id", "TS_proline_N"),
    "t5.wiring_tof_span_positive": ("tof_span_per_s", -1.0),
    "t5.wiring_tof_sos_positive": ("tof_sos_per_s", 0.0),
    "t5.wiring_dG_rxn_finite": ("delta_g_rxn_kcal_mol", None),
}


def _tweaks_for(row_id: str, tw: Tweaks) -> dict[str, Tweaks]:
    """The commands a tweak applies to: T4's pruning only the pruned command, T2/T4 both."""
    tier = row_id.split(".")[0]
    if row_id == "t4.pruning_consistent" or row_id == "t4.pruning_fired_reported":
        return {"pruned": tw}
    if tier in ("t2", "t4"):
        return {"main": tw, "gas": tw, "unmapped": tw, "pruned": tw}
    return {"*": tw}


def test_every_row_has_a_mutation() -> None:
    """The proof covers the whole table: no row is untested."""
    rows = {a.id for c in ft.tier_table() for a in c.assertions}
    summary_rows = {f"{t}.summary_written" for t in ft.TIERS}
    covered = (
        set(BREAKS) | set(REPORT_CHANGES) | set(WIRING_BREAKS) | summary_rows | set(NO_O13_ROWS)
    )
    assert rows == covered, (rows - covered, covered - rows)


def _gated_rows() -> list[tuple[str, str, str]]:
    out = []
    for case in ft.tier_table():
        for row in case.assertions:
            if row.id in BREAKS:
                engines = ft.ENGINES if row.engine_scope == "all" else ("uma",)
                out += [(case.tier, row.id, engine) for engine in engines]
    return out


@pytest.mark.parametrize(("tier", "row_id", "engine"), _gated_rows())
def test_each_gated_row_fails_on_one_mutated_record(
    tmp_path: Path, tier: str, row_id: str, engine: str
) -> None:
    """The golden record passes the row; the mutated one fails that row (R21)."""
    case = ft.case_for(tier)
    golden = {r.id: r for r in ft.evaluate(case, build_evidence(tmp_path / "good", tier, engine))}
    assert golden[row_id].status == "pass"
    mutated = build_evidence(tmp_path / "bad", tier, engine, _tweaks_for(row_id, BREAKS[row_id]))
    results = {r.id: r for r in ft.evaluate(case, mutated)}
    assert results[row_id].status == "fail", results[row_id]
    print(
        f"| {row_id} | {engine} | {results[row_id].value!r} vs {results[row_id].bound!r} | "
        f"{results[row_id].note} |"
    )


@pytest.mark.parametrize("row_id", ["t2.dG_r_gas_window", "t3.TS1a_n_dG_dagger_window"])
def test_a_uma_window_miss_on_gfn2_is_reported_never_a_failure(tmp_path: Path, row_id: str) -> None:
    """ADR-0047: the mutated GFN2 record misses the window and the row is reported, not failed."""
    tier = row_id.split(".")[0]
    mutated = build_evidence(tmp_path, tier, "gfn2", _tweaks_for(row_id, BREAKS[row_id]))
    result = {r.id: r for r in ft.evaluate(ft.case_for(tier), mutated)}[row_id]
    assert result.status == "reported" and "outside" in result.note
    # only the mutated row's window moved, and it is reported: no row of the tier fails
    assert ft.failures(ft.evaluate(ft.case_for(tier), mutated)) == []


@pytest.mark.parametrize("tier", ft.TIERS)
def test_summary_row_fails_on_a_wrong_run_list_or_a_wrong_csv_header(
    tmp_path: Path, tier: str
) -> None:
    """The summary row compares summary.json's runs and each CSV header with the tier's (R20)."""
    row_id = f"{tier}.summary_written"
    ev = build_evidence(tmp_path / "a", tier, "uma")
    assert {r.id: r for r in ft.evaluate(ft.case_for(tier), ev)}[row_id].status == "pass"
    ev.summary["runs"] = (
        ev.summary["runs"][1:] if len(ev.summary["runs"]) > 1 else [{"plan_sha256": "0"}]
    )
    assert {r.id: r for r in ft.evaluate(ft.case_for(tier), ev)}[row_id].status == "fail"
    ev2 = build_evidence(tmp_path / "b", tier, "uma")
    assert ev2.summary_dir is not None
    (ev2.summary_dir / "nodes.csv").write_text("wrong,header\n", encoding="utf-8")
    assert {r.id: r for r in ft.evaluate(ft.case_for(tier), ev2)}[row_id].status == "fail"


@pytest.mark.parametrize("row_id", sorted(WIRING_BREAKS))
def test_each_wiring_row_fails_on_one_mutated_cycle_value(tmp_path: Path, row_id: str) -> None:
    """The five Tier 5 wiring rows are checks: a wrong cycle value in the summary fails its row."""
    column, wrong = WIRING_BREAKS[row_id]
    ev = build_evidence(tmp_path, "t5", "uma")
    assert {r.id: r for r in ft.evaluate(ft.case_for("t5"), ev)}[row_id].status == "pass"
    for entry in ev.summary["runs"]:
        for row in entry["cycles"]:
            row[column] = wrong
    assert {r.id: r for r in ft.evaluate(ft.case_for("t5"), ev)}[row_id].status == "fail"


@pytest.mark.parametrize("row_id", sorted(REPORT_CHANGES))
@pytest.mark.parametrize("engine", ft.ENGINES)
def test_a_report_row_changes_its_value_and_never_gates(
    tmp_path: Path, row_id: str, engine: str
) -> None:
    """R21 for a report-only row: the mutated record changes the reported value; nothing fails."""
    tier = row_id.split(".")[0]
    case = ft.case_for(tier)
    good = {r.id: r for r in ft.evaluate(case, build_evidence(tmp_path / "g", tier, engine))}
    bad_ev = build_evidence(
        tmp_path / "b", tier, engine, _tweaks_for(row_id, REPORT_CHANGES[row_id])
    )
    bad = {r.id: r for r in ft.evaluate(case, bad_ev)}
    assert good[row_id].status == "reported"
    assert bad[row_id].status in {"reported", "not_computable"}
    assert (bad[row_id].value, bad[row_id].status) != (good[row_id].value, good[row_id].status)
    assert [r.id for r in bad.values() if r.status == "fail" and r.id not in RECORDED_FAILS] == []


# --- Tier 5: report-only rows, wiring rows and the per-node entry ------------------------------


def _t5(tmp_path: Path, engine: str, tw: Tweaks = Tweaks()) -> dict[str, ft.RowResult]:
    return {
        r.id: r for r in ft.evaluate(ft.case_for("t5"), build_evidence(tmp_path, "t5", engine, tw))
    }


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_a_mutated_record_changes_a_report_only_value_and_never_gates_it(
    tmp_path: Path, engine: str
) -> None:
    """Swapped O/N TS energies flip the proline gap's sign in the reported row; nothing fails."""
    good = _t5(tmp_path / "g", engine)
    swapped = _t5(
        tmp_path / "s", engine, Tweaks(g_shift_kcal={"TS_proline_O": +5.0, "TS_proline_N": -5.0})
    )
    assert good["t5.proline_gap_reported"].value == pytest.approx(2.5, abs=1e-6)
    assert swapped["t5.proline_gap_reported"].value == pytest.approx(-7.5, abs=1e-6)
    assert swapped["t5.proline_span_reported"].value == pytest.approx(
        good["t5.proline_span_reported"].value + 5.0, abs=1e-6
    )
    for results in (good, swapped):
        for row_id in ("t5.proline_gap_reported", "t5.proline_span_reported"):
            assert results[row_id].status == "reported"
        assert not _unexpected(list(results.values()))


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_a_missing_o_attack_ts_is_reported_and_the_wiring_rows_are_not_computable(
    tmp_path: Path, engine: str
) -> None:
    """No O-attack saddle (T14): outcome reported, cycle rows not computable, nothing fails."""
    results = _t5(
        tmp_path, engine, Tweaks(ts_failed={"TS_proline_O": "ts_search_failed:no_reaction_mode"})
    )
    assert results["t5.proline_O_outcome_reported"].status == "reported"
    assert "no_reaction_mode" in results["t5.proline_O_outcome_reported"].value
    assert results["t5.proline_gap_reported"].status == "not_computable"
    wiring = [r for r in results.values() if r.id.startswith("t5.wiring")]
    assert len(wiring) == 5
    assert {r.status for r in wiring} == {"not_computable"}
    assert all("no O-attack TS converged" in r.note for r in wiring)
    assert not _unexpected(list(results.values()))


def test_a_gfn2_not_exergonic_refusal_is_reported_not_failed(tmp_path: Path) -> None:
    """M-1: on GFN2 a refused cycle leaves the TOF rows not computable; on UMA they fail."""
    gfn2 = _t5(tmp_path / "g", "gfn2", Tweaks(cycle_refused="not_exergonic"))
    assert gfn2["t5.wiring_tof_span_positive"].status == "not_computable"
    assert "not_exergonic" in gfn2["t5.wiring_tof_span_positive"].note
    assert gfn2["t5.wiring_dG_rxn_finite"].status == "pass"
    assert not [r for r in gfn2.values() if r.status == "fail"]
    uma = _t5(tmp_path / "u", "uma", Tweaks(cycle_refused="not_exergonic"))
    assert uma["t5.wiring_tof_span_positive"].status == "fail"


def test_a_wiring_row_fails_on_a_wrong_value_when_the_cycle_exists(tmp_path: Path) -> None:
    """Wiring rows are checks too: a TDTS on the N node fails the TDTS row."""
    ev = build_evidence(tmp_path, "t5", "uma")
    cycle_id = ft.CYCLE_ID
    for entry in ev.summary["runs"]:
        for row in entry["cycles"]:
            if row["cycle_id"] == cycle_id:
                row["tdts_node_id"] = "TS_proline_N"
                row["tof_span_per_s"] = -1.0
    results = {r.id: r for r in ft.evaluate(ft.case_for("t5"), ev)}
    assert results["t5.wiring_tdts_is_O_Anti_10"].status == "fail"
    assert results["t5.wiring_tof_span_positive"].status == "fail"
    assert results["t5.wiring_tdi_is_enamine"].status == "pass"


def test_n14_is_reported_only(tmp_path: Path) -> None:
    """N-14 30 kcal/mol up or failing outright never fails a row (TJ's early row C)."""
    tweaks = (
        Tweaks(g_shift_kcal={"TS_dma_N14": +40.0}),
        Tweaks(ts_failed={"TS_dma_N14": "ts_validation_failed"}),
    )
    for index, tw in enumerate(tweaks):
        results = _t5(tmp_path / f"n14-{index}", "uma", tw)
        assert results["t5.N14_outcome_reported"].status == "reported"
        assert not _unexpected(list(results.values()))


NO_EMBED = Tweaks(
    ts_failed={
        "TS_dma_N": "all_templates_failed",
        "TS_proline_N": "all_templates_failed",
        "TS_dma_N14": "all_templates_failed",
    },
    ensemble_reasons={
        "TS_dma_N": "seed:no_embedding",
        "TS_proline_N": "seed:no_embedding",
        "TS_dma_N14": "seed:no_embedding",
    },
)
OUTCOME = "failed:all_templates_failed (seed:no_embedding)"


def test_the_outcome_names_the_ensemble_reason_when_it_differs_from_the_nodes(
    tmp_path: Path,
) -> None:
    """Slice 09: a node that failed ``all_templates_failed`` shows why its ensemble failed."""
    ev = build_evidence(tmp_path, "t5", "uma", NO_EMBED)
    assert ft._t5_node_outcome(ev, "TS_dma_N") == OUTCOME
    # every other form is unchanged: a computed node, and a node whose two reasons agree
    assert ft._t5_node_outcome(ev, "TS_proline_O").startswith("computed")
    assert ft._t5_node_outcome(ev, "TS_dma_O") == "not_run"  # no such node (R30, slice 09)
    same = build_evidence(
        tmp_path / "same", "t5", "uma", Tweaks(ts_failed={"TS_dma_N": "ts_validation_failed"})
    )
    assert ft._t5_node_outcome(same, "TS_dma_N") == "failed:ts_validation_failed"


def test_a_no_embedding_node_fails_the_dimethylamine_gate_and_only_reports_the_rest(
    tmp_path: Path,
) -> None:
    """Slice 09: the dimethylamine gate row FAILs on UMA; the proline and N-14 rows only report."""
    results = _t5(tmp_path, "uma", NO_EMBED)
    assert results["t5.dma_N14p_ts_gate"].status == "fail"
    # the recorded outcome (R30, slice 09): the node is not in the plan, so the row fails
    assert results["t5.dma_O13_ts_gate"].status == "fail"
    assert "no_node:TS_dma_O" in results["t5.dma_O13_ts_gate"].note
    for row_id in ("t5.proline_N_outcome_reported", "t5.N14_outcome_reported"):
        assert results[row_id].status == "reported"
        assert results[row_id].value == OUTCOME
    assert {r.id for r in results.values() if r.status == "fail"} >= {"t5.dma_N14p_ts_gate"}
    assert not [r for r in results.values() if r.status == "fail" and r.id.startswith("t5.proline")]


def test_a_uma_scoped_row_is_not_computable_on_gfn2_and_fails_on_uma(tmp_path: Path) -> None:
    """R35: ``t5.dma_gap_negative`` (scope uma): GFN2 skips, UMA fails; recorded outcome (slice 09).

    Without ``TS_dma_O`` in the plan the row reads ``no_node:TS_dma_O`` before the missing
    ``TS_dma_N`` energy (which this test used to name); its outcome is the recorded one.
    """
    gfn2 = _t5(tmp_path / "g", "gfn2", NO_EMBED)["t5.dma_gap_negative"]
    assert gfn2.status == "not_computable"
    assert gfn2.value is None
    assert "no_node:TS_dma_O" in gfn2.note and "gated on uma only" in gfn2.note
    uma = _t5(tmp_path / "u", "uma", NO_EMBED)["t5.dma_gap_negative"]
    assert uma.status == "fail"
    assert uma.note.startswith("not computable: ")


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_report_and_wiring_rows_stay_not_computable_when_the_inputs_are_missing(
    tmp_path: Path, engine: str
) -> None:
    """R35: a report row and a wiring row are ``not_computable`` on both engines, as before."""
    results = _t5(
        tmp_path, engine, Tweaks(ts_failed={"TS_proline_O": "ts_search_failed:no_reaction_mode"})
    )
    assert results["t5.proline_gap_reported"].status == "not_computable"
    assert results["t5.wiring_tdts_is_O_Anti_10"].status == "not_computable"
    assert not _unexpected(list(results.values()))


def test_a_gfn2_run_with_a_missing_dma_energy_has_no_failed_uma_scoped_row(tmp_path: Path) -> None:
    """R35: on GFN2 no row scoped to UMA fails when the dimethylamine N energy is missing."""
    case = {row.id: row for row in ft.case_for("t5").assertions}
    results = _t5(tmp_path, "gfn2", NO_EMBED)
    scoped = [r for r in results.values() if case[r.id].engine_scope == "uma"]
    assert scoped and not [r for r in scoped if r.status == "fail"]


def test_t5_node_mode_assembles_the_evidence_of_four_per_node_commands(tmp_path: Path) -> None:
    """GFN2 one TS node per command: four run directories, one summary, every row evaluated."""
    out = ft.tier_dir("t5", "gfn2", tmp_path)
    for order, node_id in enumerate(ft.T5_TS_NODES):
        plan = ft.t5_node_plan("gfn2", node_id)
        record = golden_record(plan, "gfn2", node_id)
        ft.write_run(out, node_id, order, plan, record, 100.0 + order)
        evidence = ft.assemble(out, "t5", "gfn2")
        assert [r.label for r in evidence.runs] == list(ft.T5_TS_NODES[: order + 1])
    results = {r.id: r for r in ft.evaluate(ft.case_for("t5"), evidence)}
    assert not _unexpected(list(results.values())), [
        r.as_json() for r in _unexpected(list(results.values()))
    ]
    assert results["t5.proline_gap_reported"].value == pytest.approx(
        2.5, abs=1e-6
    )  # from node energies
    assert results["t5.wiring_tdts_is_O_Anti_10"].status == "pass"
    assert results["t5.dma_gap_literature"].status == "not_computable"  # no TS_dma_O (slice 09)
    walls = json.loads((out / "walls.json").read_text())
    assert walls["nodes"]["TS_proline_N"] == {"wall_time_s": 101.0, "basis": "per_node_command"}
    assert (out / "scheduler_run.json").read_bytes() == (
        out / "runs" / "TS_proline_O" / "scheduler_run.json"
    ).read_bytes()


def test_t5_partial_node_evidence_reports_the_absent_nodes(tmp_path: Path) -> None:
    """With only the dimethylamine N node run, a row that needs the other nodes fails."""
    out = ft.tier_dir("t5", "uma", tmp_path)
    plan = ft.t5_node_plan("uma", "TS_dma_N")
    ft.write_run(out, "TS_dma_N", 0, plan, golden_record(plan, "uma", "TS_dma_N"), 5.0)
    results = {r.id: r for r in ft.evaluate(ft.case_for("t5"), ft.assemble(out, "t5", "uma"))}
    assert (
        results["t5.dma_gap_negative"].status == "fail"
        and "not computable" in results["t5.dma_gap_negative"].note
    )
    assert results["t5.proline_O_outcome_reported"].value == "not_run"
    assert results["t5.wiring_tdi_is_enamine"].status == "not_computable"


# --- One physics mutation per tier -------------------------------------------------------------

PHYSICS = {
    "t1": (Tweaks(weight_error=0.01), "t1.weights_sum_to_one"),
    "t2": (Tweaks(g_shift_kcal={"P1a_n": +30.0}), "t2.dG_r_gas_window"),
    "t3": (Tweaks(g_shift_kcal={"TS1b_n": +15.0}), "t3.TS1b_n_dG_dagger_window"),
    "t4": (Tweaks(g_shift_kcal={"TS1a_n": +5.0, "TS1b_n": +5.0}), "t4.major_is_endo"),
    # R30, slice 09: was ``g_shift_kcal={"TS_dma_O": -10.0}`` -> ``t5.dma_gap_negative``. No gated
    # Tier 5 row reads an energy since O-13 left (the cycle has one TS, so none moves the TDTS);
    # the energy path is in REPORT_CHANGES (``proline_gap_reported``, ``proline_span_reported``).
    "t5": (Tweaks(ts_failed={"TS_dma_N": "ts_validation_failed"}), "t5.dma_N14p_ts_gate"),
}


@pytest.mark.parametrize("tier", ft.TIERS)
def test_one_physics_mutation_per_tier_fails_its_row(tmp_path: Path, tier: str) -> None:
    """A bad weight, a wrong-sign gap, a shifted barrier: the tier's physics row fails on UMA."""
    tw, row_id = PHYSICS[tier]
    tweaks = _tweaks_for(row_id, tw)
    if tier == "t4":  # the exo pathway becomes the lower one: swapped TS energies flip the major
        tweaks = {"unmapped": Tweaks(g_shift_kcal={"TS1a_n": +5.0}), "pruned": Tweaks()}
    results = {
        r.id: r
        for r in ft.evaluate(ft.case_for(tier), build_evidence(tmp_path, tier, "uma", tweaks))
    }
    assert results[row_id].status == "fail", results[row_id]


# --- The path on a real run_plan with a fake force-field engine --------------------------------


def _uff_plan(plan: Any, n_embed: int) -> Any:
    """``plan`` with every level on the rdkit_ff UFF engine and small conformer pools."""
    from eta_rxncat.core import StageConfig

    levels = [
        lv.model_copy(
            update={
                "engine_stage": StageConfig(kind="geometry_opt", engine="rdkit_ff", method="uff"),
                "engine_runtime": {},
            }
        )
        for lv in plan.levels
    ]
    species = [
        b.model_copy(update={"conformer_options": {**b.conformer_options, "n_embed": n_embed}})
        for b in plan.species
    ]
    return plan.model_copy(update={"levels": levels, "species": species})


@pytest.fixture
def v090_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The harness's state directory outside the repository, and an idle host."""
    state = tmp_path / "state"
    monkeypatch.setenv("ETA_RXNCAT_V090_STATE", str(state))
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    return state


def _uff_factory(stage: Any) -> Any:
    from eta_rxncat.engines import RDKitFFEngine

    return RDKitFFEngine


def test_tier1_runs_end_to_end_on_a_real_scheduler_record(tmp_path: Path, v090_state: Path) -> None:
    """run_tier on the Tier 1 plan with UFF: a real record with conformers and audits; rows pass."""
    plan = _uff_plan(load_run_plan(ft.committed_plan_paths("t1", "uma")["main"]), 8)
    plan = plan.model_copy(update={"opt_level_ids": [plan.levels[0].id]})
    evidence = ft.run_tier(
        "t1",
        "uma",
        out=ft.tier_dir("t1", "uma", tmp_path / "out"),
        engine_factory=_uff_factory,
        commands=[("main", plan)],
    )
    results = {r.id: r for r in ft.evaluate(ft.case_for("t1"), evidence)}
    for row_id in (
        "t1.conformers",
        "t1.lowest_has_no_imaginary_mode",
        "t1.weights_sum_to_one",
        "t1.boltzmann_g_not_above_lowest",
        "t1.kept_members_topology_intact",
        "t1.summary_written",
    ):
        assert results[row_id].status == "pass", results[row_id]
    supplement = results["t1.scis_supplement_reported"]
    assert supplement.status == "reported", supplement
    counts = supplement.value["openconf"]
    assert counts["diene_v1"]["s_cis"] >= 1 and counts["none"]["s_cis"] == 0, counts
    (members,) = supplement.value["engine_members"]
    assert members["total"] >= 2 and members["without_geometry"] == 0, members
    assert 0 <= members["s_cis"] <= members["total"]
    walls = json.loads((ft.tier_dir("t1", "uma", tmp_path / "out") / "walls.json").read_text())
    assert walls["commands"][0]["wall_time_s"] > 0 and walls["stall_count"] == 0


def test_tier2_second_run_hits_the_cache_on_a_real_scheduler_record(
    tmp_path: Path, v090_state: Path
) -> None:
    """Gas plan then gas + SP plan on one store with UFF: the cache rows pass; ΔG_r are derived."""
    paths = ft.committed_plan_paths("t2", "uma")
    commands = []
    for label, path in paths.items():
        plan = _uff_plan(load_run_plan(path), 4)
        if label == "main":  # the SP level is a second UFF level here (the real one needs xtb)
            from eta_rxncat.core import StageConfig

            sp = plan.levels[1].model_copy(
                update={
                    "engine_stage": StageConfig(
                        kind="single_point", engine="rdkit_ff", method="mmff94"
                    )
                }
            )
            plan = plan.model_copy(update={"levels": [plan.levels[0], sp]})
        commands.append((label, plan))
    evidence = ft.run_tier(
        "t2",
        "uma",
        out=ft.tier_dir("t2", "uma", tmp_path / "out"),
        engine_factory=_uff_factory,
        commands=commands,
    )
    results = {r.id: r for r in ft.evaluate(ft.case_for("t2"), evidence)}
    assert results["t2.second_run_gas_tasks_cached"].status == "pass", results[
        "t2.second_run_gas_tasks_cached"
    ]
    assert results["t2.second_run_sp_tasks_computed"].status == "pass", results[
        "t2.second_run_sp_tasks_computed"
    ]
    assert results["t2.dG_r_gas_present"].status == "pass"
    assert results["t2.dG_r_solvated_reported"].status == "reported"
    assert results["t2.second_run_gas_cache_hits_reported"].value
    assert results["t2.summary_written"].status == "pass"


def test_the_e2e_module_collects_a_test_per_tier_and_engine() -> None:
    """test_e2e9_five_tier.py is collected (not run): tier x engine ids and the markers."""
    import subprocess

    out = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-m",
            "e2e",
            str(Path(__file__).parents[1] / "e2e" / "test_e2e9_five_tier.py"),
            "-p",
            "no:cacheprovider",
        ],
        capture_output=True,
        text=True,
        check=False,
        cwd=Path(__file__).parents[2],
    )
    print(out.stdout[-3000:])
    assert out.returncode == 0, out.stderr[-2000:]
    ids = [line for line in out.stdout.splitlines() if "::" in line]
    for tier in ft.TIERS:
        for engine in ft.ENGINES:
            assert any(f"{tier}.{engine}" in line for line in ids), (tier, engine)
    assert any("TS_proline_O" in line for line in ids)


# --- Tier 4's pruned run starts TS1b_x from the engine-relaxed exo graft (slice 10, R33) ----------


def _ts1b_x_state(plan: Any) -> Any:
    node = next(n for n in plan.graph.nodes if n.id == "TS1b_x")
    return node.templates[0].components[0].state


class FakeRelax:
    """A stand-in for ``t4.grafted_exo_start``: returns a known state and records its calls."""

    def __init__(self) -> None:
        """Start with no calls recorded."""
        self.state = fake_relaxed_exo()
        self.calls: list[tuple[Any, Any]] = []
        self.cwds: list[Path] = []

    def __call__(self, fixture: Any, recipe: Any) -> tuple[Any, dict[str, Any]]:
        """Record the call and its cwd; return the known state and a summary."""
        import os

        self.calls.append((fixture, recipe))
        self.cwds.append(Path(os.getcwd()))
        return self.state, {
            "graft_to_reference_map": {"0": 1},
            "alignment_rmsd_angstrom": 0.1,
            "close_contacts": [],
            "pre_relax": {"n_steps": 7, "n_engine_calls": 9, "final_energy_hartree": -1.5},
        }


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_pruned_ts1b_x_starts_from_the_relaxed_state(engine: str) -> None:
    """Requirement 1: the pruned plan carries the relaxed state, active atoms and all."""
    relaxed = fake_relaxed_exo()
    plan = dict(ft.tier_commands("t4", engine, exo_start=relaxed))["pruned"]
    state = _ts1b_x_state(plan)
    assert state.coordinates == relaxed.coordinates
    assert state.active_atom_indices == relaxed.active_atom_indices
    assert state.symbols == relaxed.symbols


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_the_pure_graft_is_never_fed_straight_in(engine: str) -> None:
    """Requirement 2: no Tier 4 command is the committed pruned yaml as loaded."""
    pure = plans.pure_graft_start()
    commands = dict(ft.tier_commands("t4", engine, exo_start=fake_relaxed_exo()))
    assert _ts1b_x_state(commands["pruned"]).coordinates != pure.coordinates
    committed = load_run_plan(ft.committed_plan_paths("t4", engine)["pruned"])
    assert commands["pruned"] != committed
    assert all(plan != committed for plan in commands.values())
    with pytest.raises(ValueError, match="exo_start"):
        ft.tier_commands("t4", engine)


def test_the_default_relax_function_is_grafted_exo_start() -> None:
    """Requirement 2: the seam's default is ``t4.grafted_exo_start`` itself."""
    assert ft.EXO_START is t4_module.grafted_exo_start


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_with_the_pure_graft_the_plans_are_the_committed_yaml(engine: str) -> None:
    """Requirement 3: the relaxed start is the only difference from the committed plans."""
    commands = dict(ft.tier_commands("t4", engine, exo_start=plans.pure_graft_start()))
    paths = ft.committed_plan_paths("t4", engine)
    # the graft's last bits differ across CPUs (slices 16, 09): coordinates and the alignment RMSD
    # within 1e-9 Å, all else exact
    for label in ("pruned", "unmapped"):
        assert_json_close_coords(
            commands[label].model_dump(mode="json"),
            load_run_plan(paths[label]).model_dump(mode="json"),
        )


@pytest.mark.parametrize("engine", ft.ENGINES)
def test_run_tier_relaxes_once_in_its_own_cwd_and_runs_the_relaxed_plan(
    tmp_path: Path, v090_state: Path, monkeypatch: pytest.MonkeyPatch, engine: str
) -> None:
    """Requirement 4: relax after the unmapped command, before the pruned one; evidence on disk."""
    fake = FakeRelax()
    seen: list[tuple[str, Path, bool]] = []

    def recorder(plan: Any, store: Any, *, _engine_factory: Any = None) -> SchedulerRun:
        label = "pruned" if any(n.id == "TS1b_x" for n in plan.graph.nodes) else "unmapped"
        import os

        seen.append((label, Path(os.getcwd()), bool(fake.calls)))
        return golden_record(plan, engine, label)

    monkeypatch.setattr(ft, "run_plan", recorder)
    out = ft.tier_dir("t4", engine, tmp_path / "out")
    ft.run_tier("t4", engine, out=out, exo_start=fake)

    assert [s[0] for s in seen] == ["unmapped", "pruned"]
    assert [s[2] for s in seen] == [False, True]  # the relaxation ran between them
    assert len(fake.calls) == 1
    fixture, recipe = fake.calls[0]
    assert Path(fixture.path).name == "t4_mapped_selectivity_pruned.yaml"
    assert recipe.name == plans.ENGINE_NAMES[engine]
    assert fake.cwds[0] == v090_state / "cwd" / f"t4.{engine}.exo_start"
    evidence = json.loads((out / "exo_start.json").read_text(encoding="utf-8"))
    assert set(evidence) == {"state", "summary", "wall_time_s"}
    assert evidence["state"]["coordinates"] == [list(c) for c in fake.state.coordinates]
    assert evidence["summary"]["pre_relax"]["n_engine_calls"] == 9
    assert evidence["wall_time_s"] >= 0
    pruned = json.loads((out / "runs" / "pruned" / "plan.json").read_text(encoding="utf-8"))
    ts1b_x = next(n for n in pruned["graph"]["nodes"] if n["id"] == "TS1b_x")
    coords = ts1b_x["templates"][0]["components"][0]["state"]["coordinates"]
    assert coords == [list(c) for c in fake.state.coordinates]
    assert "exo_start" not in json.loads((out / "walls.json").read_text(encoding="utf-8"))


def test_run_tier_with_commands_given_does_not_relax(
    tmp_path: Path, v090_state: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Requirement 4: slice 05's offline path (explicit commands) relaxes nothing."""
    fake = FakeRelax()
    monkeypatch.setattr(ft, "run_plan", lambda plan, store, **kw: golden_record(plan, "uma", "x"))
    commands = ft.tier_commands("t4", "uma", exo_start=fake_relaxed_exo())
    out = ft.tier_dir("t4", "uma", tmp_path / "out")
    ft.run_tier("t4", "uma", out=out, commands=commands, exo_start=fake)
    assert fake.calls == []
    assert not (out / "exo_start.json").exists()


def test_a_failed_ts_without_audits_still_fails_the_topology_row(tmp_path: Path) -> None:
    """Requirement 5: the row stays strict: a TS node that failed at its seed fails it.

    The golden builder's pruning decision needs both pathways computed, so the failed node is
    TS1a_x of the unmapped command (the same record shape as TS1b_x's: ``failed``, no audits).
    """
    import dataclasses

    seed_failure = Tweaks(ts_failed={"TS1a_x": "ts_search_failed:no_reaction_mode"})
    evidence = build_evidence(tmp_path, "t4", "gfn2", {"unmapped": seed_failure})
    runs = []
    for run in evidence.runs:  # a seed failure writes no ts_sample audit (the golden builder does)
        kept = [a for a in run.record.topology_audits if a.node_id != "TS1a_x"]
        record = run.record.model_copy(update={"topology_audits": kept})
        runs.append(dataclasses.replace(run, record=record))
    evidence = dataclasses.replace(evidence, runs=runs)
    row = {r.id: r for r in ft.evaluate(ft.case_for("t4"), evidence)}[
        "t4.ts_topology_records_allowed_forming"
    ]
    assert row.status == "fail", row.as_json()


def _topology_rows(tmp_path: Path, tier: str, tweaks: Any = None) -> tuple[Any, Any]:
    """The Tier 3 or 4 topology row and its seed-only companion on a golden GFN2 record."""
    evidence = build_evidence(tmp_path, tier, "gfn2", tweaks)
    rows = {r.id: r for r in ft.evaluate(ft.case_for(tier), evidence)}
    return (
        rows[f"{tier}.ts_topology_records_allowed_forming"],
        rows[f"{tier}.ts_topology_seed_only_nodes"],
    )


def _every_command(tw: Tweaks) -> dict[str, Tweaks]:
    return {"*": tw}


T3_NODES = ("TS1a_n", "TS1b_n")
T4_NODES = ("TS1a_n", "TS1a_x", "TS1b_n", "TS1b_x")


@pytest.mark.parametrize("tier", ["t3", "t4"])
def test_topology_a_every_audit_matches_and_none_is_seed_only(tmp_path: Path, tier: str) -> None:
    """TJ replan 7 (a): the row passes and the companion is empty."""
    gate, report = _topology_rows(tmp_path, tier)
    assert gate.status == "pass", gate.as_json()
    assert (report.status, report.value) == ("reported", {})


@pytest.mark.parametrize("tier", ["t3", "t4"])
def test_topology_b_one_audit_that_differs_fails(tmp_path: Path, tier: str) -> None:
    """(b): one audit alone allows other changes."""
    import dataclasses

    evidence = build_evidence(tmp_path, tier, "gfn2")
    run = evidence.runs[0]
    audits = list(run.record.topology_audits)
    at = next(i for i, a in enumerate(audits) if a.check == "ts_sample")
    audits[at] = audits[at].model_copy(update={"audit": _audit([])})
    record = run.record.model_copy(update={"topology_audits": audits})
    runs = [dataclasses.replace(run, record=record), *evidence.runs[1:]]
    assert ft.obs_ts_topology(evidence) is True
    assert ft.obs_ts_topology(dataclasses.replace(evidence, runs=runs)) is False


@pytest.mark.parametrize(("tier", "label"), [("t3", "main"), ("t4", "unmapped")])
def test_topology_c_a_seed_only_node_is_reported_not_failed(
    tmp_path: Path, tier: str, label: str
) -> None:
    """(c): the other audits match; the node is named under its run label."""
    tweaks = {label: Tweaks(seed_only=("TS1a_n",))}
    gate, report = _topology_rows(tmp_path, tier, tweaks)
    assert gate.status == "pass", gate.as_json()
    assert report.value == {label: ["TS1a_n"]}


@pytest.mark.parametrize(
    ("tier", "named"),
    [
        ("t3", {"main": list(T3_NODES)}),
        ("t4", {"unmapped": ["TS1a_n", "TS1a_x"], "pruned": ["TS1b_n", "TS1b_x"]}),
    ],
)
def test_topology_d_no_audit_at_all_fails_and_every_node_is_named(
    tmp_path: Path, tier: str, named: dict[str, list[str]]
) -> None:
    """(d): every TS node is seed-only, so nothing was checked."""
    nodes = T3_NODES if tier == "t3" else T4_NODES
    gate, report = _topology_rows(tmp_path, tier, _every_command(Tweaks(seed_only=nodes)))
    assert gate.status == "fail", gate.as_json()
    assert report.value == named


@pytest.mark.parametrize(("tier", "label"), [("t3", "main"), ("t4", "unmapped")])
def test_topology_e_drawn_but_unaudited_samples_fail(tmp_path: Path, tier: str, label: str) -> None:
    """(e): a node that drew a sample and has no audit is not seed-only."""
    gate, report = _topology_rows(tmp_path, tier, {label: Tweaks(unaudited=("TS1a_n",))})
    assert gate.status == "fail", gate.as_json()
    assert report.value == {}


def test_topology_g_a_failed_seed_recorded_with_its_seed_sample_fails(tmp_path: Path) -> None:
    """(g): a failed seed in the scheduler's real shape is never seed-only.

    That shape is an ensemble with ``failed_reason`` holding the seed as its only sample.
    """
    failed = Tweaks(
        ts_failed={"TS1a_x": "seed:ts_search_failed:no_reaction_mode"}, seed_only=("TS1a_x",)
    )
    gate, report = _topology_rows(tmp_path, "t4", {"unmapped": failed})
    assert gate.status == "fail", gate.as_json()
    assert report.value == {}


ROW_FUNCTION_DIGESTS = {
    "obs_ts_topology": "91222afaedfb5ef91515ee20b5c374d8eb5a2c83ee4c3d5d9344458021b52443",
    "ts_topology_scan": "01b1ae3ed0698e22d335a6520c21387fbdff8bcae810b1fee65f071590d78d65",
    "obs_t4_ts_status": "475d5f3ace7616fd152c664cfc5ab7e796789bd0f6408afb04ce3a89dd513ad1",
}
"""sha256 of each function's source. ``obs_t4_ts_status`` holds the source at a717c15 (v0.9.0
slice 10). ``obs_ts_topology`` and its scan changed deliberately in v0.10.0 slice 13: TJ's replan 7
ruling (every existing ``ts_sample`` audit allows exactly the forming bonds, at least one exists, a
seed-only TS node is reported and not failed)."""


def test_the_tier4_row_functions_are_unchanged_from_the_start_commit() -> None:
    """The topology row's functions and ``obs_t4_ts_status`` hold their source (digest)."""
    import inspect

    digests = {
        name: hashlib.sha256(inspect.getsource(getattr(ft, name)).encode()).hexdigest()
        for name in ROW_FUNCTION_DIGESTS
    }
    assert digests == ROW_FUNCTION_DIGESTS


# --- v0.10.0: the tier delta (R13) ---------------------------------------------------------------


@pytest.mark.parametrize(("tier", "engine"), [("t1", "gfn2"), ("t3", "uma")])
def test_tier_delta_sets_v090_beside_this_run(tmp_path: Path, tier: str, engine: str) -> None:
    """Every row of both sides, the member counts, the samplers and the TS ensemble sizes."""
    evidence = build_evidence(tmp_path, tier, engine)
    out = ft.tier_dir(tier, engine, tmp_path)
    results = ft.evaluate(ft.case_for(tier), evidence)
    delta = json.loads(ft.write_tier_delta(out, tier, engine, results).read_text())

    old = ft.V090_FIXTURES / f"{tier}.{engine}" / "assertions.json"
    promoted = {r["id"]: r for r in json.loads(old.read_text())}
    rows = {r["id"]: r for r in delta["rows"]}
    assert set(rows) == set(promoted) | {r.id for r in results}
    for row_id, row in promoted.items():
        assert rows[row_id]["v0.9.0"] == {"status": row["status"], "value": row["value"]}
    for result in results:
        assert rows[result.id]["v0.10.0"]["status"] == result.status
    assert delta["changed_row_ids"] == sorted(
        r["id"] for r in delta["rows"] if r["v0.9.0"] != r["v0.10.0"]
    )
    assert set(delta["v0.9.0"]) == set(delta["v0.10.0"])
    new = delta["v0.10.0"]
    assert new["sampler_used"]
    if tier == "t1":
        assert set(new["species_member_counts"].values()) == {3}
    else:
        assert new["ts_ensemble_sizes"]
        for key, size in new["ts_ensemble_sizes"].items():
            assert sum(new["ts_member_counts_by_origin"][key].values()) == size


def test_tier_delta_without_a_v090_fixture_has_null_on_that_side(tmp_path: Path) -> None:
    """Tier 5 has no promoted v0.9.0 record."""
    evidence = build_evidence(tmp_path, "t5", "uma")
    out = ft.tier_dir("t5", "uma", tmp_path)
    results = ft.evaluate(ft.case_for("t5"), evidence)
    delta = json.loads(
        ft.write_tier_delta(out, "t5", "uma", results, fixtures=tmp_path / "none").read_text()
    )
    assert delta["v0.9.0"] is None
    assert {r["v0.9.0"] for r in delta["rows"]} == {None}
