"""Charged closed-shell plans bind and run; what is not charge-safe is refused at bind (v0.10.5).

Slice OPR.0.10.5.1, ADR-0102 (PROPOSED). TJ Q-J1 A (12-01): charge != 0 at multiplicity 1 binds;
open shell is refused. Every refusal here is raised by ``bind_plan``, before any engine call.
The runs use ``test_scheduler``'s factory with the species and TS runners replaced by recorders,
as ``test_scheduler_wiring``'s G8 cycle does, so the charge each runner receives is observed.
"""

import copy
import importlib
import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Final

import numpy as np
import pytest
from test_run_plan import H2, node, plan_of
from test_run_plan import template as run_plan_template
from test_scheduler import (
    level,
    run,
    stubs,  # noqa: F401  (an autouse fixture)
    template,
    toy_plan,
)
from test_scheduler_wiring import candidate_plan, fake_species
from test_ts_ensemble import tag_of

import eta_rxncat.orchestrator.scheduler as module
import eta_rxncat.orchestrator.ts_ensemble as ts_module
from eta_rxncat.conformers import ConformerOptions, generate
from eta_rxncat.conformers.ts_sampler import NoAnchorError, _anchor
from eta_rxncat.core import NEUTRAL_ONLY_ENGINES, RunPlan, SchedulerRun
from eta_rxncat.orchestrator.reporting import RunPair, csv_text, summarize
from eta_rxncat.orchestrator.run_plan import PlanBindingError, bind_plan, node_charge_state
from eta_rxncat.orchestrator.ts_fallback import falls_through
from eta_rxncat.review.export import _network
from eta_rxncat.thermo.constants import CAL_J, HARTREE_J, N_AVOGADRO

# --- Charged states (closed shell: an even electron count at multiplicity 1) ---------------------

WATER: Final = ("O", [[0.0, 0.0, 0.0], [0.96, 0.0, 0.0], [-0.24, 0.93, 0.0]])
HYDROXIDE: Final = ("[OH-]", [[0.0, 0.0, 0.0], [0.97, 0.0, 0.0]])
HYDRONIUM: Final = (
    "[OH3+]",
    [[0.0, 0.0, 0.0], [0.98, 0.0, 0.0], [-0.33, 0.92, 0.0], [-0.33, -0.46, 0.8]],
)
# H3O2- and H5O2+: the bridging H (index 2 or 3) forms its bond to the far O
TS_MINUS: Final = (
    ["O", "H", "H", "O", "H"],
    [[0.0, 0.0, 0.0], [-0.32, 0.91, 0.0], [1.2, 0.0, 0.0], [2.45, 0.0, 0.0], [2.77, 0.91, 0.0]],
    [2, 3],
)
TS_PLUS: Final = (
    ["O", "H", "H", "H", "O", "H", "H"],
    [
        [0.0, 0.0, 0.0],
        [-0.32, 0.91, 0.0],
        [-0.32, -0.45, 0.79],
        [1.2, 0.0, 0.0],
        [2.4, 0.0, 0.0],
        [2.72, 0.91, 0.0],
        [2.72, -0.45, 0.79],
    ],
    [3, 4],
)

G: Final = {"S": -0.101, "I": -0.103, "P": -0.107, "T": -0.197}
"""The G8 free energies (Eh), so the barrier is the hand-computed one."""


def state(symbols: list[str], coordinates: list[list[float]], charge: int) -> dict[str, Any]:
    """A state mapping."""
    return {
        "symbols": symbols,
        "coordinates": coordinates,
        "charge": charge,
        "spin_multiplicity": 1,
    }


def smiles_state(item: tuple[str, list[list[float]]], charge: int) -> dict[str, Any]:
    """The state of a SMILES species in ``AddHs`` order (O first, then its H)."""
    return state(["O", *["H"] * (len(item[1]) - 1)], item[1], charge)


def charged_cycle_plan(sign: int, **overrides: Any) -> RunPlan:
    """I + S -> T -> I + P, the G8 cycle on charged water clusters.

    ``sign`` -1: S and P are hydroxide, T is H3O2-. ``sign`` +1: S and P are hydronium, T is
    H5O2+. I is water. Every TS is seeds-only (C-3).
    """
    free = HYDROXIDE if sign < 0 else HYDRONIUM
    symbols, coordinates, core = TS_MINUS if sign < 0 else TS_PLUS

    def species_node(node_id: str, kind: str, item: Any, charge: int) -> dict[str, Any]:
        return {
            "id": node_id,
            "label": node_id,
            "kind": kind,
            "priority": 1,
            "templates": [template("t1", smiles_state(item, charge))],  # type: ignore[arg-type]
        }

    data: dict[str, Any] = {
        "schema_version": 1,
        "graph": {
            "schema_version": 1,
            "name": "charged",
            "nodes": [
                species_node("S", "reactant", free, sign),
                species_node("I", "intermediate", WATER, 0),
                {
                    "id": "T",
                    "label": "T",
                    "kind": "transition_state",
                    "priority": 1,
                    "templates": [template("t1", state(symbols, coordinates, sign))],  # type: ignore[arg-type]
                },
                species_node("P", "product", free, sign),
            ],
        },
        "levels": [level("low")],
        "opt_level_ids": ["low"],
        "species": [
            {"node_id": n, "template_id": "t1", "component_index": 0, "smiles": s}
            for n, s in (("S", free[0]), ("I", WATER[0]), ("P", free[0]))
        ],
        "ts": [
            {
                "node_id": "T",
                "templates": [
                    {"template_id": "t1", "forming_bonds": [core], "constrained_core": core}
                ],
                "reactant_node_ids": ["I", "S"],
            }
        ],
        "ensemble_options": {"seeds_only_bool": True},
        "cycles": [
            {
                "id": "c",
                "states": [
                    {
                        "node_id": "I",
                        "kind": "intermediate",
                        "free_species": [{"node_id": "S", "count": 1}],
                    },
                    {"node_id": "T", "kind": "transition_state"},
                ],
                "overall_reactants": [{"node_id": "S", "count": 1}],
                "overall_products": [{"node_id": "P", "count": 1}],
            }
        ],
    }
    data.update(overrides)
    return RunPlan.model_validate(data)


def refused(plan: RunPlan) -> str:
    """The binder's code for ``plan``."""
    with pytest.raises(PlanBindingError) as info:
        bind_plan(plan)
    return info.value.code


def with_data(plan: RunPlan, change: Any) -> RunPlan:
    """``plan`` after ``change`` on its JSON mapping."""
    data = copy.deepcopy(plan.model_dump(mode="json"))
    change(data)
    return RunPlan.model_validate(data)


# --- C-1: charge != 0 at multiplicity 1 binds; open shell is refused -----------------------------


@pytest.mark.parametrize("sign", [-1, 1])
def test_a_charged_closed_shell_plan_binds(sign: int) -> None:
    """Both charges bind; each bound species and TS keeps its charge."""
    bound = bind_plan(charged_cycle_plan(sign))
    assert [item.spec.charge for item in bound.species["S"]] == [sign]
    assert [item.spec.charge for item in bound.species["I"]] == [0]
    assert bound.ts["T"].templates[0].spec.start.charge == sign
    free = (HYDROXIDE if sign < 0 else HYDRONIUM)[0]
    assert bound.ts["T"].reactant_key == tuple(sorted([(free, 1), ("O", 1)]))


def test_an_open_shell_component_is_refused() -> None:
    """A doublet is refused with the v0.10.5 code, before any engine call."""

    def change(data: dict[str, Any]) -> None:
        radical = {**H2, "symbols": ["H"], "coordinates": [[0.0, 0.0, 0.0]], "spin_multiplicity": 2}
        data["graph"]["nodes"].append(
            node("X", "off_cycle_sink", [run_plan_template("a", radical)])
        )
        data["species"].append(
            {"node_id": "X", "template_id": "a", "component_index": 0, "smiles": "[H]"}
        )

    assert refused(plan_of(change)) == "open_shell_run_not_supported_v0105:X"


def test_an_open_shell_charged_component_is_refused_as_open_shell() -> None:
    """Open shell is checked first: a charged doublet names the open-shell code."""

    def change(data: dict[str, Any]) -> None:
        # H2-: three electrons, a doublet
        anion = {**H2, "charge": -1, "spin_multiplicity": 2}
        data["graph"]["nodes"].append(node("X", "off_cycle_sink", [run_plan_template("a", anion)]))
        data["species"].append(
            {"node_id": "X", "template_id": "a", "component_index": 0, "smiles": "[H][H-]"}
        )

    with pytest.raises(PlanBindingError) as info:
        bind_plan(plan_of(change))
    assert info.value.code == "open_shell_run_not_supported_v0105:X"


def test_the_retired_code_is_no_longer_raised_for_a_charged_species() -> None:
    """``[H+]`` (the v0.8.0 refusal's example) now binds."""

    def change(data: dict[str, Any]) -> None:
        proton = {**H2, "symbols": ["H"], "coordinates": [[0.0, 0.0, 0.0]], "charge": 1}
        data["graph"]["nodes"].append(node("X", "off_cycle_sink", [run_plan_template("a", proton)]))
        data["species"].append(
            {"node_id": "X", "template_id": "a", "component_index": 0, "smiles": "[H+]"}
        )

    bound = bind_plan(plan_of(change))
    assert [item.spec.charge for item in bound.species["X"]] == [1]


# --- C-5: a candidate plan with a charged node -------------------------------------------------


def test_a_candidate_plan_with_a_charged_node_is_refused_at_bind() -> None:
    """The enumeration fallback refuses charge at run time; the binder now refuses it first."""
    candidate, neutral = candidate_plan()
    bind_plan(neutral)  # the neutral candidate plan binds
    charged = charged_cycle_plan(-1).model_copy(update={"candidate": candidate})
    assert refused(charged) == "charged_run_not_supported_v070:S"


def test_a_charged_plan_without_a_candidate_is_not_refused_by_the_candidate_check() -> None:
    """The same charged plan binds without its candidate."""
    assert bind_plan(charged_cycle_plan(-1)).plan.candidate is None


# --- C-2: neutral-only engines ----------------------------------------------------------------


def test_the_neutral_only_set_is_mace_and_rdkit_ff() -> None:
    """The capability set beside the engine registry."""
    assert frozenset({"mace", "rdkit_ff"}) == NEUTRAL_ONLY_ENGINES


def _engine(level_id: str, engine: str, method: str) -> dict[str, Any]:
    return {
        "id": level_id,
        "engine_stage": {"kind": "geometry_opt", "engine": engine, "method": method},
        "optimizer": "geometric",
    }


@pytest.mark.parametrize(("engine", "method"), [("mace", "medium"), ("rdkit_ff", "uff")])
def test_an_opt_level_on_a_neutral_only_engine_is_refused(engine: str, method: str) -> None:
    """The first opt level runs every node; the first charged node is named."""

    def change(data: dict[str, Any]) -> None:
        data["levels"] = [_engine("cheap", engine, method), *data["levels"]]
        data["opt_level_ids"] = ["cheap", "low"]

    code = refused(with_data(charged_cycle_plan(-1), change))
    assert code == f"level_engine_neutral_only:cheap:{engine}:S"


@pytest.mark.parametrize(
    ("kind", "node_id"), [("single_point", "S"), ("reoptimize", "S"), ("ts_refine", "T")]
)
def test_a_refine_level_on_a_neutral_only_engine_is_refused(kind: str, node_id: str) -> None:
    """A refinement is checked on the nodes it applies to (``ts_refine``: TS nodes only)."""

    def change(data: dict[str, Any]) -> None:
        data["levels"].append(_engine("ff", "rdkit_ff", "uff"))
        data["refine_levels"] = [{"level_id": "ff", "kind": kind}]

    # S is the first charged node; ts_refine skips it and reaches T
    assert refused(with_data(charged_cycle_plan(-1), change)) == (
        f"level_engine_neutral_only:ff:rdkit_ff:{node_id}"
    )


def test_a_ts_refine_on_a_neutral_only_engine_spares_charged_species() -> None:
    """``ts_refine`` never runs a species: a plan whose only charged node is a species binds."""

    def change(data: dict[str, Any]) -> None:
        data["levels"].append(_engine("ff", "rdkit_ff", "uff"))
        data["refine_levels"] = [{"level_id": "ff", "kind": "ts_refine"}]
        data["cycles"] = []
        data["graph"]["nodes"] = [n for n in data["graph"]["nodes"] if n["id"] != "T"]
        data["ts"] = []

    bind_plan(with_data(charged_cycle_plan(-1), change))


def test_a_neutral_plan_on_a_neutral_only_engine_binds() -> None:
    """The capability check reads only charged nodes."""

    def change(data: dict[str, Any]) -> None:
        data["levels"] = [_engine("ff", "rdkit_ff", "uff")]
        data["opt_level_ids"] = ["ff"]

    bind_plan(plan_of(change))


# --- C-3: charged TS sampling -----------------------------------------------------------------


@pytest.mark.parametrize("sampler", ["openconf", "etkdg", "crest"])
def test_a_charged_ts_that_would_be_sampled_is_refused(sampler: str) -> None:
    """Any TS sampler on a charged TS is refused; seeds-only is the one allowed path."""

    def change(data: dict[str, Any]) -> None:
        data["ensemble_options"] = {"sampler": sampler}

    assert refused(with_data(charged_cycle_plan(1), change)) == (
        "charged_ts_sampling_not_supported_v0105:T"
    )


def test_a_seeds_only_charged_ts_binds() -> None:
    """The S_N2 shape: a seeds-only charged TS."""
    bound = bind_plan(charged_cycle_plan(1))
    assert bound.plan.ensemble_options.seeds_only_bool


def test_a_sampled_plan_whose_only_charged_node_is_a_species_binds() -> None:
    """The TS check reads charged TS nodes only."""

    def change(data: dict[str, Any]) -> None:
        data["ensemble_options"] = {}
        data["cycles"] = []
        data["graph"]["nodes"] = [n for n in data["graph"]["nodes"] if n["id"] != "T"]
        data["ts"] = []

    bind_plan(with_data(charged_cycle_plan(-1), change))


# --- C-4 and C-6: perceived-graph species -------------------------------------------------------

OH_PLUS: Final = [[0.0, 0.0, 0.0], [1.03, 0.0, 0.0]]


def graph_binding(node_id: str, charge: int, **options: Any) -> tuple[dict[str, Any], Any]:
    """An OH node bound as ``perceived_graph`` at ``charge`` (-1 or +1, both closed shell)."""
    seed = state(["O", "H"], OH_PLUS, charge)
    graph_node = node(node_id, "off_cycle_sink", [run_plan_template("a", seed)])
    binding = {
        "node_id": node_id,
        "template_id": "a",
        "component_index": 0,
        "identity": "perceived_graph",
        "seed_geometries": [seed],
        "conformer_options": options,
    }
    return graph_node, binding


def with_graph_species(*items: tuple[dict[str, Any], Any]) -> RunPlan:
    """The run-plan toy with ``items`` added."""

    def change(data: dict[str, Any]) -> None:
        for graph_node, binding in items:
            data["graph"]["nodes"].append(graph_node)
            data["species"].append(binding)

    return plan_of(change)


def test_a_sampled_charged_graph_species_is_refused() -> None:
    """A sampler would build a charged perceived graph neutral (openconf, C-4)."""
    plan = with_graph_species(graph_binding("X", -1))
    assert refused(plan) == "charged_graph_sampling_not_supported_v0105:X"


def test_a_seeds_only_charged_graph_species_binds() -> None:
    """Seeds-only runs no sampler."""
    bound = bind_plan(with_graph_species(graph_binding("X", -1, seeds_only_bool=True)))
    assert [item.spec.charge for item in bound.species["X"]] == [-1]


def test_two_charges_of_one_graph_key_are_refused() -> None:
    """OH- and OH+ share ``graph_key``; the pool would mix them (C-6)."""
    plan = with_graph_species(
        graph_binding("X", -1, seeds_only_bool=True), graph_binding("Y", 1, seeds_only_bool=True)
    )
    assert refused(plan) == "graph_key_charge_conflict:X:Y"


def test_one_charge_of_one_graph_key_twice_binds() -> None:
    """Two nodes with the same graph and the same charge share a key, as before."""
    bind_plan(
        with_graph_species(
            graph_binding("X", -1, seeds_only_bool=True),
            graph_binding("Y", -1, seeds_only_bool=True),
        )
    )


# --- C-4: a charged SMILES species keeps its formal charge through both samplers ----------------


@pytest.mark.parametrize("sampler", ["openconf", "etkdg"])
@pytest.mark.parametrize(("smiles", "charge"), [("C[N+](C)(C)C", 1), ("CC(=O)[O-]", -1)])
def test_a_charged_smiles_species_keeps_its_formal_charge(
    smiles: str, charge: int, sampler: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The molecule each sampler embeds carries the formal charge, and every member the charge."""
    # the package's ``generate`` function shadows the module of the same name
    generate_module = importlib.import_module("eta_rxncat.conformers.generate")
    seen: list[int] = []
    real_openconf = generate_module.search_minimum
    real_embed = generate_module._embed

    def openconf(mol: Any, settings: Any) -> Any:
        seen.append(sum(a.GetFormalCharge() for a in mol.GetAtoms()))
        return real_openconf(mol, settings)

    def embed(mol_h: Any, options: Any, free: bool) -> Any:
        seen.append(sum(a.GetFormalCharge() for a in mol_h.GetAtoms()))
        return real_embed(mol_h, options, free)

    monkeypatch.setattr(generate_module, "search_minimum", openconf)
    monkeypatch.setattr(generate_module, "_embed", embed)
    pool = generate(
        smiles,
        charge=charge,
        spin_multiplicity=1,
        options=ConformerOptions(sampler=sampler, n_embed=2),  # type: ignore[arg-type]
    )
    assert pool.sampler_used == sampler
    assert seen and set(seen) == {charge}
    assert pool.members and {m.state.charge for m in pool.members} == {charge}
    assert ("+" if charge > 0 else "-") in pool.canonical_smiles


# --- The charged plan runs (fake runners), species and TS paths, barrier composition ----------


@pytest.mark.parametrize("sign", [-1, 1])
def test_a_charged_plan_runs_and_composes_the_barrier(
    sign: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Graph -> scheduler -> analyzer: each runner receives the charge; the span is the G8 one."""
    received: dict[str, int] = {}

    def species(spec: Any, recipe: Any, store: Any) -> Any:
        received[spec.species_id] = spec.charge
        return fake_species(G[spec.species_id])

    def ensemble(seed: Any, *args: Any, **kwargs: Any) -> Any:
        received["T"] = seed.start.charge
        body = SimpleNamespace(failed_reason=None, members=[1], G_pathway_hartree=G["T"])
        return SimpleNamespace(ensemble=body, samples=(), total_pre_relax_wall_time_s=0.0)

    monkeypatch.setattr(module, "run_species", species)
    monkeypatch.setattr(module, "run_ts_ensemble_detailed", ensemble)
    monkeypatch.setattr(module.refine, "lowest_member_energy", lambda *args: G["T"])
    record = run(charged_cycle_plan(sign), tmp_path / "s.sqlite")
    assert received == {"S": sign, "I": 0, "P": sign, "T": sign}
    assert {n.status for n in record.nodes.values()} == {"computed"}
    result = record.cycles["c"]
    kcal = HARTREE_J * N_AVOGADRO / (1000.0 * CAL_J)
    barrier = (G["T"] - (G["I"] + G["S"])) * kcal
    assert result.refused_reason is None
    assert result.energetic_span_kcal_mol == pytest.approx(barrier, rel=1e-9)
    assert (result.tdi_node_id, result.tdts_node_id) == ("I", "T")
    assert math.isfinite(result.delta_g_rxn_kcal_mol or math.nan)


def test_a_charged_cycle_that_does_not_balance_is_refused() -> None:
    """The composition sums charges: a neutral product of a charged substrate is refused."""

    def change(data: dict[str, Any]) -> None:
        for n in data["graph"]["nodes"]:
            if n["id"] == "P":
                n["templates"][0]["components"][0]["state"] = smiles_state(WATER, 0)
        for b in data["species"]:
            if b["node_id"] == "P":
                b["smiles"] = "O"

    assert refused(with_data(charged_cycle_plan(-1), change)) == "composition_mismatch:c:overall"


# --- C-7: charge and multiplicity in the summary and the RunData network ------------------------


def charged_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sign: int) -> SchedulerRun:
    """The charged plan's run on the fake runners."""
    monkeypatch.setattr(module, "run_species", lambda s, r, st: fake_species(G[s.species_id]))

    def ensemble(*args: Any, **kwargs: Any) -> Any:
        body = SimpleNamespace(failed_reason=None, members=[1], G_pathway_hartree=G["T"])
        return SimpleNamespace(ensemble=body, samples=(), total_pre_relax_wall_time_s=0.0)

    monkeypatch.setattr(module, "run_ts_ensemble_detailed", ensemble)
    monkeypatch.setattr(module.refine, "lowest_member_energy", lambda *args: G["T"])
    return run(charged_cycle_plan(sign), tmp_path / "s.sqlite")


def test_node_charge_state_is_the_rank1_template_total() -> None:
    """Charge is summed over components; a closed-shell node is multiplicity 1."""
    plan = charged_cycle_plan(-1)
    nodes = {n.id: n for n in plan.graph.nodes}
    assert node_charge_state(nodes["S"]) == (-1, 1)
    assert node_charge_state(nodes["I"]) == (0, 1)
    assert node_charge_state(nodes["T"]) == (-1, 1)


def test_the_summary_shows_charge_only_on_charged_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``nodes`` gains the two columns; a neutral row leaves them empty and omits the keys."""
    record = charged_record(tmp_path, monkeypatch, -1)
    plan = charged_cycle_plan(-1)
    report = summarize([RunPair(record, plan, "0" * 64)])
    (summary,) = report.runs
    rows = {row["node_id"]: row for row in summary.nodes}
    assert (rows["S"]["charge"], rows["S"]["spin_multiplicity"]) == (-1, 1)
    assert (rows["T"]["charge"], rows["T"]["spin_multiplicity"]) == (-1, 1)
    assert "charge" not in rows["I"] and "spin_multiplicity" not in rows["I"]
    assert report.csv_columns["nodes"][-2:] == ["charge", "spin_multiplicity"]
    lines = csv_text(report, "nodes").splitlines()
    assert lines[0].endswith(",charge,spin_multiplicity")
    by_node = {line.split(",")[1]: line for line in lines[1:]}
    assert by_node["I"].endswith(",,")
    assert by_node["S"].endswith(",-1,1")


def test_the_run_data_network_shows_charge_only_on_charged_nodes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``NetworkNode`` carries charge and multiplicity off 0/1 and omits them at 0/1."""
    record = charged_record(tmp_path, monkeypatch, 1)
    network = _network(charged_cycle_plan(1), record)
    dumped = {n["id"]: n for n in network.model_dump(mode="json")["nodes"]}
    assert (dumped["S"]["charge"], dumped["S"]["spin_multiplicity"]) == (1, 1)
    assert (dumped["T"]["charge"], dumped["T"]["spin_multiplicity"]) == (1, 1)
    assert "charge" not in dumped["I"] and "spin_multiplicity" not in dumped["I"]


# --- C-8: seed:no_anchor falls through --------------------------------------------------------

COLLINEAR: Final = np.array([[0.0, 0.0, 0.0], [1.2, 0.0, 0.0], [2.4, 0.0, 0.0], [3.6, 0.0, 0.0]])


def test_a_collinear_fragment_has_no_anchor() -> None:
    """The real ``_anchor`` on a linear fragment raises ``NoAnchorError``, a ConformerInputError."""
    neighbours = [[1], [0, 2], [1, 3], [2]]
    with pytest.raises(NoAnchorError, match="no usable anchor"):
        _anchor([0, 1, 2, 3], {0, 1}, COLLINEAR, ["C", "C", "C", "C"], neighbours)


def test_no_anchor_is_on_the_fall_through_list() -> None:
    """``seed:no_anchor`` has the nature of ``seed:no_embedding`` (ADR-0050 amendment)."""
    assert falls_through("seed:no_anchor")
    assert falls_through("seed:no_embedding")


def no_anchor_for(monkeypatch: pytest.MonkeyPatch, *tags: str) -> None:
    """The TS sampler meets an anchor-less fragment for a seed tagged in ``tags``."""
    real = ts_module.search_ts_samples

    def sampler(seed: Any, *args: Any, **kwargs: Any) -> Any:
        if tag_of(seed) in tags:
            _anchor([0, 1, 2, 3], {0, 1}, COLLINEAR, ["C"] * 4, [[1], [0, 2], [1, 3], [2]])
        return real(seed, *args, **kwargs)

    monkeypatch.setattr(ts_module, "search_ts_samples", sampler)


def test_a_template_without_an_anchor_falls_through_to_the_next(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rank 1 records ``seed:no_anchor``, rank 2 runs and is chosen, the plan continues."""
    no_anchor_for(monkeypatch, "costly")
    record = run(toy_plan(exo=("costly", "seed")), tmp_path / "s.sqlite")
    node_run = record.nodes["TSx"]
    assert (node_run.status, node_run.template_id_used) == ("computed", "TSx2")
    assert node_run.fallback is not None
    attempts = [(a.rank, a.outcome, a.reason) for a in node_run.fallback.attempts]
    assert attempts == [(1, "fell_through", "seed:no_anchor"), (2, "chosen", None)]
    units = [u for u in record.ts_units if u.node_id == "TSx" and u.template_id == "TSx1"]
    assert units and units[0].ensemble is not None
    assert units[0].ensemble.failed_reason == "seed:no_anchor"
    assert record.nodes["TSn"].status == "computed"
