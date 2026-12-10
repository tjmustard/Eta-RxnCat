"""Scheduler wiring (v0.8.0, slice 08): fallbacks, the G8 cycle, candidates, gates and the lock.

Species fallback (R10), the energetic-span cycle, the candidate call (R60), member gates (R58),
optimizer options and the run lock's order. The species and TS runners are replaced by recorders
where the subject is the scheduler's own use of them.
"""

import ast
import inspect
import json
import math
import re
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Final

import pytest
from test_scheduler import factory, level, run, template, toy_plan

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import t4
from v070 import enumerate_one

import eta_rxncat.orchestrator.scheduler as module
from eta_rxncat.conformers import EnsembleEmptyError, degeneracy
from eta_rxncat.core import FallbackRecord, RunPlan, TSValidationOptions
from eta_rxncat.optimize import OptimizerWorkerDiedError
from eta_rxncat.orchestrator import species
from eta_rxncat.orchestrator._runlock import StoreInUseError, acquire
from eta_rxncat.orchestrator.run_plan import bind_plan, plan_from_candidate, smiles_ordered
from eta_rxncat.orchestrator.scheduler import result_projection
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo.constants import CAL_J, H_PLANCK, HARTREE_J, K_BOLTZMANN, N_AVOGADRO, R_GAS


def fake_species(g_hartree: float) -> Any:
    """A species result with an ensemble free energy and one conformer (its E is that value)."""
    conformer = SimpleNamespace(thermo=SimpleNamespace(electronic_energy_hartree=g_hartree))
    return SimpleNamespace(
        ensemble=SimpleNamespace(
            ensemble_gibbs_hartree=g_hartree, records=[conformer], lowest_index=0
        )
    )


# --- Species fallback (R10) --------------------------------------------------------------------


def species_plan(*labels: str) -> RunPlan:
    """One reactant whose ranked templates are labelled ``labels``."""
    from orchestrator_helpers import water_state

    templates = []
    bindings = []
    for rank, label in enumerate(labels, 1):
        item = template(f"t{rank}", water_state(), rank)
        item["components"][0]["label"] = label
        templates.append(item)
        bindings.append(
            {"node_id": "R", "template_id": f"t{rank}", "component_index": 0, "smiles": "O"}
        )
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": {
                "schema_version": 1,
                "name": "one",
                "nodes": [
                    {
                        "id": "R",
                        "label": "R",
                        "kind": "reactant",
                        "priority": 1,
                        "templates": templates,
                    }
                ],
            },
            "levels": [level("low")],
            "opt_level_ids": ["low"],
            "species": bindings,
            "ts": [],
            "ensemble_options": {},
        }
    )


def failing(monkeypatch: pytest.MonkeyPatch, failures: dict[str, BaseException]) -> list[str]:
    """Patch ``run_species`` to raise per species id; return the ids it was called with."""
    called: list[str] = []

    def runner(spec: Any, recipe: Any, store: Any) -> Any:
        called.append(spec.species_id)
        if spec.species_id in failures:
            raise failures[spec.species_id]
        return fake_species(-1.0)

    monkeypatch.setattr(module, "run_species", runner)
    return called


@pytest.mark.parametrize(
    "reasons",
    [
        [(0, "not_a_minimum")],
        [(0, "optimization_failed"), (1, "energy_window"), (2, "duplicate_after_push")],
        [(0, "mirror_partner"), (1, "not_a_minimum")],
    ],
)
def test_a_template_fault_falls_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reasons: list[tuple[int, str]]
) -> None:
    """On the table: rank 2 is tried and chosen, recorded as a ``FallbackRecord``."""
    called = failing(monkeypatch, {"bad": EnsembleEmptyError(reasons)})
    record = run(species_plan("bad", "good"), tmp_path / "s.sqlite")
    node = record.nodes["R"]
    assert called == ["bad", "good"]
    assert (node.status, node.template_id_used) == ("computed", "t2")
    assert node.fallback is not None
    assert [a.outcome for a in node.fallback.attempts] == ["fell_through", "chosen"]
    assert node.g_hartree_by_level == {"low": -1.0}


@pytest.mark.parametrize(
    ("reasons", "decided"),
    [
        ([(0, "scf_convergence")], "scf_convergence"),
        ([(0, "not_a_minimum"), (1, "optimizer_stall")], "optimizer_stall"),
        ([(0, "something_new")], "something_new"),
        ([(0, "energy_window")], "energy_window"),
    ],
)
def test_a_host_fault_or_a_benign_only_ensemble_stops(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    reasons: list[tuple[int, str]],
    decided: str,
) -> None:
    """Off the table: ``stopped:<reason>`` and rank 2 is not tried."""
    called = failing(monkeypatch, {"bad": EnsembleEmptyError(reasons)})
    record = run(species_plan("bad", "good"), tmp_path / "s.sqlite")
    node = record.nodes["R"]
    assert called == ["bad"]
    assert (node.status, node.reason_code) == ("stopped", f"stopped:{decided}")
    (task,) = record.tasks
    assert (task.status, task.reason_code) == ("stopped", decided)


def test_a_dead_worker_stops_a_species_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``stopped:optimizer_worker_died``."""
    failing(monkeypatch, {"bad": OptimizerWorkerDiedError(-9)})
    record = run(species_plan("bad", "good"), tmp_path / "s.sqlite")
    assert record.nodes["R"].reason_code == "stopped:optimizer_worker_died"


def test_every_template_failing_fails_the_node(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``all_templates_failed``."""
    error = EnsembleEmptyError([(0, "not_a_minimum")])
    failing(monkeypatch, {"a": error, "b": error})
    record = run(species_plan("a", "b"), tmp_path / "s.sqlite")
    node = record.nodes["R"]
    assert (node.status, node.reason_code) == ("failed", "all_templates_failed")


REASON_FUNCTIONS: Final = (
    species._Runner.optimize,
    species._Runner.frequency,
    species.run_species,
    species._run_species,
    species._dedup_after_push,
    species._frequency_and_thermo,
    species._push,
    degeneracy.mirror_partners,  # v0.10.5 (ADR-0104): it emits ``mirror_partner`` now
)
NOT_REASONS: Final = frozenset(
    {
        "conformer_search",
        "geometry_opt",
        "frequency",
        "single_point",
        "optimization",
        "failed_reason",
        "message",
        "energy_hartree",
        "hessian_hartree_per_bohr2",
        "hessian_method",
        "geometry",
        "imag_mode_push",
        "recovery_steps",
        "kept",
        "superseded_by_push",
        "dropped",
    }
)


def test_every_emitted_species_reason_is_classified() -> None:
    """Every code-like string the reason-emitting functions hold is in R10's table.

    A new reason fails here until it is classified (or listed as not being a reason).
    """
    found: set[str] = set()
    for function in REASON_FUNCTIONS:
        tree = ast.parse(inspect.cleandoc("\n" + inspect.getsource(function)))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)+|kept|dropped", node.value):
                    found.add(node.value)
    emitted = found - NOT_REASONS
    # ``no_embedding`` (v0.9.0, slice 09) is raised by ``generate`` and classified by the
    # scheduler's ``run_species_node``, so no function scanned above holds it
    assert emitted | {"no_embedding"} == set(module.SPECIES_REASONS)


# --- The G8 toy cycle --------------------------------------------------------------------------

G: Final = {"S": -0.101, "I": -0.103, "P": -0.107, "T": -0.197}
"""Distinct prime free energies (Eh, in units of 0.001)."""


def cycle_plan() -> RunPlan:
    """I + S -> T -> I + P over H2 and H4: one free substrate and one free product."""

    def state(n: int) -> dict[str, Any]:
        return {
            "symbols": ["H"] * n,
            "coordinates": [[0.9 * (k % 2), 0.9 * (k // 2), 0.0] for k in range(n)],
            "charge": 0,
            "spin_multiplicity": 1,
        }

    def node(node_id: str, kind: str, n: int) -> dict[str, Any]:
        return {
            "id": node_id,
            "label": node_id,
            "kind": kind,
            "priority": 1,
            "templates": [template("t1", state(n))],  # type: ignore[arg-type]
        }

    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": {
                "schema_version": 1,
                "name": "g8",
                "nodes": [
                    node("S", "reactant", 2),
                    node("I", "intermediate", 2),
                    node("T", "transition_state", 4),
                    node("P", "product", 2),
                ],
            },
            "levels": [level("low")],
            "opt_level_ids": ["low"],
            "species": [
                {"node_id": n, "template_id": "t1", "component_index": 0, "smiles": "[H][H]"}
                for n in ("S", "I", "P")
            ],
            "ts": [
                {
                    "node_id": "T",
                    "templates": [
                        {"template_id": "t1", "forming_bonds": [[1, 2]], "constrained_core": [1, 2]}
                    ],
                    "reactant_node_ids": ["I", "S"],
                }
            ],
            "ensemble_options": {},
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
    )


def test_the_g8_cycle_matches_the_hand_computed_oracle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Graph -> scheduler -> analyzer: span and both TOFs from the G values alone (R37)."""
    monkeypatch.setattr(module, "run_species", lambda s, r, st: fake_species(G[s.species_id]))

    def ensemble(*args: Any, **kwargs: Any) -> Any:
        body = SimpleNamespace(failed_reason=None, members=[1], G_pathway_hartree=G["T"])
        return SimpleNamespace(ensemble=body, samples=(), total_pre_relax_wall_time_s=0.0)

    monkeypatch.setattr(module, "run_ts_ensemble_detailed", ensemble)
    # the fake ensemble has no member rows to read a TS's E from
    monkeypatch.setattr(module.refine, "lowest_member_energy", lambda *args: G["T"])
    result = run(cycle_plan(), tmp_path / "s.sqlite").cycles["c"]

    kcal = HARTREE_J * N_AVOGADRO / (1000.0 * CAL_J)
    rt = R_GAS / (1000.0 * CAL_J) * 298.15
    reference = G["I"] + G["S"]  # -0.204
    barrier = (G["T"] - reference) * kcal  # +0.007 Eh
    dg_r = (G["P"] - G["S"]) * kcal  # -0.006 Eh
    prefactor = K_BOLTZMANN * 298.15 / H_PLANCK
    assert result.refused_reason is None
    assert result.delta_g_rxn_kcal_mol == pytest.approx(dg_r, rel=1e-12)
    assert result.g_rel_kcal_mol_by_state["T"] == pytest.approx(barrier, rel=1e-9)
    assert result.energetic_span_kcal_mol == pytest.approx(barrier, rel=1e-9)
    assert result.tof_span_per_s == pytest.approx(prefactor * math.exp(-barrier / rt), rel=1e-9)
    assert result.tof_sos_per_s == pytest.approx(
        prefactor * (1.0 - math.exp(dg_r / rt)) * math.exp(-barrier / rt), rel=1e-9
    )
    assert (result.tdi_node_id, result.tdts_node_id) == ("I", "T")


# --- Candidate plans (R60) ---------------------------------------------------------------------


def candidate_plan() -> tuple[Any, RunPlan]:
    """The v0.7.0 ethyl candidate and its plan."""
    from test_run_plan_candidate import base_plan

    loaded, candidate = enumerate_one("ethyl")
    plan = plan_from_candidate(candidate, loaded.plan, base_plan(loaded.plan))
    return candidate, plan


def test_a_candidate_ts_node_reaches_run_ts_with_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each grafted TS node calls the v0.7.0 fallback with the plan's candidate and face."""
    candidate, plan = candidate_plan()
    first, second = plan.ts
    windowed = first.templates[0].model_copy(update={"forming_window_angstrom": (1.55, 2.55)})
    first = first.model_copy(update={"templates": [windowed, *first.templates[1:]]})
    plan = plan.model_copy(update={"ts": [first, second]})
    calls: list[dict[str, Any]] = []

    def fallback(cand: Any, node_id: str, pathway: Any, recipe: Any, store: Any, **kw: Any) -> Any:
        calls.append({"candidate": cand, "node": node_id, "pathway": pathway, **kw})
        return (
            FallbackRecord(node_id=node_id, attempts=[], stop_reason="stopped:stub"),
            None,
        )

    def never(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("a candidate TS node never takes the generic walk")

    monkeypatch.setattr(module, "run_ts_with_fallback", fallback)
    monkeypatch.setattr(module, "run_ts_ensemble_detailed", never)
    monkeypatch.setattr(module, "run_species", lambda s, r, st: fake_species(-1.0))
    record = run(plan, tmp_path / "s.sqlite")
    assert [c["node"] for c in calls] == ["TS1a_n", "TS1a_x"]
    for call, face in zip(calls, ((1, 1), (-1, -1)), strict=True):
        assert call["candidate"] == candidate
        assert call["pathway"].expected_face == face
        assert list(call["orientation_centers"]) == [7]
    # v0.10.1 R24: each template's window reaches the fallback; a node without one passes none
    assert [c["forming_windows"] for c in calls] == [
        {windowed.template_id: (1.55, 2.55)},
        {},
    ]
    assert record.nodes["TS1a_n"].reason_code == "stopped:stub"


def test_a_candidate_node_without_a_face_is_refused_before_the_lock(tmp_path: Path) -> None:
    """``run_ts_with_fallback`` needs an expected face."""
    _, plan = candidate_plan()
    ts = [
        b.model_copy(
            update={
                "templates": [t.model_copy(update={"expected_face": None}) for t in b.templates]
            }
        )
        for b in plan.ts
    ]
    with pytest.raises(ValueError, match="no expected face"):
        run(plan.model_copy(update={"ts": ts}), tmp_path / "s.sqlite")
    assert list(tmp_path.iterdir()) == []


def test_a_real_fallback_gets_one_task_group_per_template(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The v0.7.0 fallback itself: its lookups are split by template; rank 2 is chosen."""
    import test_ts_fallback as surface

    built = surface.candidate(n_templates=2)
    graph = built.graph
    assert graph is not None
    first, second = graph.nodes[-1].templates
    state = first.components[0].state.model_copy(update={"metadata": {"tag": "two_imag"}})
    component = first.components[0].model_copy(update={"state": state})
    first = first.model_copy(update={"components": [component]})
    ts_node = graph.nodes[-1].model_copy(update={"templates": [first, second]})
    graph = graph.model_copy(update={"nodes": [*graph.nodes[:-1], ts_node]})
    built = built.model_copy(update={"graph": graph})

    smiles = {"cp": "C1=CCC=C1", "cyclopropene": "C1=CC1"}
    nodes = [*graph.nodes]
    for index, node in enumerate(nodes[:-1]):
        (item,) = node.templates
        (part,) = item.components
        ordered = smiles_ordered(part.state, smiles[node.id])
        item = item.model_copy(update={"components": [part.model_copy(update={"state": ordered})]})
        nodes[index] = node.model_copy(update={"templates": [item]})
    plan = RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": graph.model_copy(update={"nodes": nodes}),
            "candidate": built,
            "levels": [level("low")],
            "opt_level_ids": ["low"],
            "species": [
                {"node_id": n, "template_id": "t1", "component_index": 0, "smiles": s}
                for n, s in smiles.items()
            ],
            "ts": [
                {
                    "node_id": "ts",
                    "templates": [
                        {
                            "template_id": t.id,
                            "forming_bonds": [list(p) for p in surface.FORMING],
                            "constrained_core": surface.CORE,
                            "expected_face": [1, 1],
                        }
                        for t in ts_node.templates
                    ],
                    "reactant_node_ids": list(smiles),
                }
            ],
            "ensemble_options": {"n_perturb": 2, "max_research": 2},
        }
    )
    monkeypatch.setattr(module, "run_species", lambda s, r, st: fake_species(-1.0))
    record = run(plan, tmp_path / "s.sqlite")
    node = record.nodes["ts"]
    assert (node.status, node.template_id_used) == ("computed", second.id)
    assert node.fallback is not None
    assert [(a.outcome, a.reason) for a in node.fallback.attempts] == [
        ("fell_through", "seed:ts_validation_failed"),
        ("chosen", None),
    ]
    tasks = [t for t in record.tasks if t.node_id == "ts"]
    assert [(t.template_id, t.stage_kind, t.status) for t in tasks] == [
        (first.id, "constrained_preopt", "computed"),
        (first.id, "ts_opt", "computed"),
        (first.id, "frequency", "failed"),
        (second.id, "constrained_preopt", "computed"),
        (second.id, "ts_opt", "computed"),
        (second.id, "frequency", "computed"),
    ]
    assert not set(tasks[0].stage_keys) & set(tasks[3].stage_keys)
    # the candidate walk's E is the chosen seed's frequency energy (ADR-0093)
    (unit,) = [u for u in record.ts_units if (u.node_id, u.template_id) == ("ts", second.id)]
    key = unit.samples[0].frequency_key
    with sqlite3.connect(tmp_path / "s.sqlite") as conn:
        (text,) = conn.execute(
            "SELECT payload_json FROM stage_artifacts WHERE key = ?", (key,)
        ).fetchone()
    assert node.e_hartree_by_level == {"low": json.loads(text)["energy_hartree"]}
    again = run(plan, tmp_path / "s.sqlite")
    assert result_projection(again) == result_projection(record)


# --- Member gates (R58) ------------------------------------------------------------------------


def validation(**failing_checks: bool) -> Any:
    """A validation result with every check passing except those named."""
    values: dict[str, Any] = {
        "mode_count_passed_bool": True,
        "active_core_passed_bool": True,
        "identity_passed_bool": True,
        "forming_stretch_overlap": 0.99,
        "forming_bonds_in_phase_bool": True,
        "options": TSValidationOptions(),
        "bond_motion": None,  # no G-E opt-in (v0.10.5); a real TSValidation always has the field
    }
    values.update(failing_checks)
    return SimpleNamespace(**values)


@pytest.mark.parametrize(
    "result",
    [
        None,
        validation(),
        validation(mode_count_passed_bool=False),
        validation(active_core_passed_bool=False),
        validation(identity_passed_bool=False),
        validation(forming_stretch_overlap=0.0),
        validation(forming_stretch_overlap=None),
        validation(forming_bonds_in_phase_bool=False),
        validation(forming_bonds_in_phase_bool=None),
    ],
)
@pytest.mark.parametrize(("engine", "recipe"), [("xtb_subprocess", "gfn2"), ("uma_direct", "uma")])
def test_member_gates_equal_the_harness_rule(result: Any, engine: str, recipe: str) -> None:
    """``member_gates_for`` gives ``t4.member_gates``'s ``{check: passed}``."""
    bound = bind_plan(toy_plan()).levels["low"]
    if engine != "xtb_subprocess":
        stage = bound.engine_stage.model_copy(update={"engine": engine})
        bound = bound.__class__(bound.level_id, stage, {}, None, {})
    run_result: Any = SimpleNamespace(validation=result)
    assert module.member_gates_for(bound)(run_result) == t4.member_gates(recipe)(run_result)


def test_another_engine_takes_the_stricter_branch() -> None:
    """Any engine but GFN2 gates the full identity."""
    bound = bind_plan(toy_plan()).levels["low"]
    stage = bound.engine_stage.model_copy(update={"engine": "mace"})
    bound = bound.__class__(bound.level_id, stage, {}, None, {})
    gates = module.member_gates_for(bound)(SimpleNamespace(validation=validation()))  # type: ignore[arg-type]
    assert sorted(gates) == ["active_core", "identity", "mode_count"]


# --- Optimizer options (R60) -------------------------------------------------------------------


@pytest.mark.parametrize("optimizer", ["geometric", "prfo"])
def test_optimizer_options_reach_only_the_named_optimizer(
    monkeypatch: pytest.MonkeyPatch, optimizer: str
) -> None:
    """``geometric``: every geomeTRIC call; ``prfo``: the P-RFO; never the other."""
    options = {"maxiter": 41} if optimizer == "geometric" else {"max_steps": 41}
    plan = toy_plan(levels=[level("low", optimizer=optimizer, optimizer_options=options)])
    bound = bind_plan(plan).levels["low"]
    monkeypatch.undo()  # the real optimizer builders
    minimizer = module._minimizer(bound)
    scheduler: Any = SimpleNamespace(plan=plan)
    species_recipe = module._Scheduler.species_recipe(scheduler, bound, minimizer)
    ts_recipe = module._Scheduler.ts_recipe(scheduler, bound)
    geometric = optimizer == "geometric"
    assert dict(species_recipe.optimizer_options) == (options if geometric else {})
    assert dict(ts_recipe.ts_options) == ({} if geometric else options)
    pre_relax = minimizer.resolved_options({"maxiter": 200})
    assert pre_relax["maxiter"] == (41 if geometric else 200)
    assert minimizer.identity.name == "geometric"


def test_optimizer_options_enter_the_keys(tmp_path: Path) -> None:
    """A level's ``maxiter`` changes the opt keys through the existing ``opt.`` prefix."""
    plain = species_plan("a")
    with_options = plain.model_copy(
        update={
            "levels": [plain.levels[0].model_copy(update={"optimizer_options": {"maxiter": 99}})]
        }
    )
    first = run(plain, tmp_path / "s.sqlite")
    second = run(with_options, tmp_path / "s.sqlite")
    keys = [{t.stage_kind: t.stage_keys for t in record.tasks} for record in (first, second)]
    assert keys[0]["geometry_opt"] != keys[1]["geometry_opt"]
    assert keys[0]["conformer_search"] == keys[1]["conformer_search"]


# --- The run lock around the store -------------------------------------------------------------


def test_the_lock_is_taken_before_the_store_and_released_after(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """acquire, open, close, release; a second run is refused while the first holds it."""
    order: list[str] = []
    path = tmp_path / "s.sqlite"

    def locked(store_path: Any) -> Any:
        lock = acquire(store_path)
        order.append("acquire")
        release = lock.release

        def released() -> None:
            order.append("release")
            release()

        lock.release = released  # type: ignore[method-assign]
        return lock

    class Store(module._RecordingStore):
        def __init__(self, *args: Any) -> None:
            order.append("open")
            super().__init__(*args)

        def close(self) -> None:
            super().close()
            order.append("close")

    def runner(spec: Any, recipe: Any, store: ArtifactStore) -> Any:
        with pytest.raises(StoreInUseError):
            run(species_plan("a"), path)
        order.append("run")
        return fake_species(-1.0)

    monkeypatch.setattr(module, "acquire", locked)
    monkeypatch.setattr(module, "_RecordingStore", Store)
    monkeypatch.setattr(module, "run_species", runner)
    module.run_plan(species_plan("a"), path, _engine_factory=factory)
    assert order == ["acquire", "open", "run", "close", "release"]
