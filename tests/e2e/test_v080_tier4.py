"""v0.8.0 slice 14: the orchestrated Tier 4 E2Es and the GFN2 kill-and-resume E2E (G4, G10).

One engine command per test node, in this order (mission R48): for each engine, GFN2 first,
``test_exo_start`` (the exo graft relaxed as ``t4.grafted_exo_start`` does, R58),
``test_t4_unmapped`` and ``test_t4_pruned``; then ``test_kill_resume`` (GFN2, after the GFN2
unmapped run, which is its uninterrupted baseline).

Structures, forming bonds, cores, windows and reference barriers: Liu, Paton, Kim, Liang, Houk,
J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u. Quasi-RRHO free energies: Grimme,
Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497. A value outside a promoted bound fails
the test after the candidates are written; it is attributed (mission R56) before it is called a
regression, and no bound is widened.
"""

import json
import os
import signal
import subprocess
import time
import uuid
from pathlib import Path

import numpy as np
import plans
import pytest
import v080
from e2e_env import recipe_for
from fixtures import t4
from t4 import exo_graft, grafted_exo_start

from eta_rxncat.core import SchedulerRun
from eta_rxncat.mapping import superpose
from eta_rxncat.orchestrator._runlock import acquire
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection
from eta_rxncat.review import (
    TRAJECTORY_BYTE_BUDGET,
    canonical_run_data_json,
    export_scheduler_run,
)
from eta_rxncat.store import ArtifactStore

pytestmark = [pytest.mark.e2e, pytest.mark.slow]

ENGINES = [
    pytest.param("xtb", marks=pytest.mark.xtb, id="xtb"),
    pytest.param("uma", marks=pytest.mark.mlip_uma, id="uma"),
]
PLAN_ENGINE = {"xtb": "gfn2", "uma": "uma"}
KILL_AFTER_PRE_RELAX_ROWS = 4
"""Kill inside the fifth pre-relaxation of the first ensemble: a geomeTRIC child is mid-job.

``v080.KILL_AT_JOB_CALL`` picks the evaluation of that job the kill lands on."""
CHILD_TIMEOUT_S = 3500.0
KILL_RUN = "kill_resume_mid_job.xtb"
"""The run name: its state, scratch and candidate directories."""


def _rmsd(a: list[list[float]], b: list[list[float]], keep: list[int]) -> float:
    pa = np.asarray(a, dtype=np.float64)[keep]
    pb = np.asarray(b, dtype=np.float64)[keep]
    return float(superpose(pa, pb).rmsd_angstrom)


def exo_start_rmsd(state) -> dict[str, float]:  # type: ignore[no-untyped-def]
    """The relaxed exo start against the pure graft (same atom order, Horn superposition)."""
    pure = plans.pure_graft_start()
    assert state.symbols == pure.symbols
    every = list(range(len(pure.symbols)))
    heavy = [k for k, s in enumerate(pure.symbols) if s != "H"]
    return {
        "all_atom_angstrom": _rmsd(state.coordinates, pure.coordinates, every),
        "heavy_atom_angstrom": _rmsd(state.coordinates, pure.coordinates, heavy),
    }


@pytest.mark.parametrize("name", ENGINES)
def test_exo_start(name: str) -> None:
    """Relax the exo graft on the engine, once, and hand the state to the later commands (R58)."""
    environment = v080.check_environment()
    fixture = t4("t4_mapped_selectivity_pruned.yaml")
    run_name = f"exo_start.{name}"
    out = v080.candidate_dir(run_name)
    started = time.monotonic()
    with v080.scratch_cwd(run_name), v080.WorkerObserver() as observer:
        with v080.counted_calls() as calls:
            try:
                state, summary = grafted_exo_start(fixture, recipe_for(name))
            finally:
                v080.dump_json(out / "worker_turns.json", observer.report())
    wall = time.monotonic() - started
    assert summary["graft_to_reference_map"] == exo_graft(fixture)[1]
    promoted = v080.load_fixture(f"t4_mapped.{name}.json")["exo_graft"]["pre_relax"]
    proof = {
        "environment": environment,
        "wall_time_s": wall,
        "engine_calls_hooked": calls["evaluate"],
        "relaxation": summary,
        "rmsd_to_pure_graft": exo_start_rmsd(state),
        "promoted_v060_pre_relax_reported": promoted,
        "worker": observer.report()["max_gap_s_by_budget_kind"],
    }
    v080.save_state(f"exo_start.{name}", state)
    (out / "exo_start.json").write_text(state.model_dump_json(), encoding="utf-8")
    v080.dump_json(out / "proof.json", proof)
    print(f"\n{run_name}: {json.dumps(proof, sort_keys=True)}")
    assert observer.stalls == []


def _finish(unit: dict, g10: dict, extra: dict | None = None) -> None:  # type: ignore[type-arg]
    out = v080.candidate_dir(unit["run"])
    proof = {**unit["facts"], **(extra or {}), "g10": g10}
    v080.dump_json(out / "proof.json", proof)
    v080.dump_json(v080.state_dir() / f"{unit['run']}.facts.json", unit["facts"])
    print(f"\n{unit['run']}: {json.dumps(unit['facts'], sort_keys=True)}")
    print(
        f"G10 {g10['status']}: mismatches {g10['mismatches']}; "
        f"keys {json.dumps(g10['stage_keys'], sort_keys=True)}"
    )
    assert unit["facts"]["worker_blas_threads_recorded"] == [4]
    assert g10["status"] == "pass", g10["mismatches"]


@pytest.mark.parametrize("name", ENGINES)
def test_t4_unmapped(name: str) -> None:
    """The committed unmapped plan equals the promoted v0.6.0 result within its bounds (G10)."""
    plan_path = plans.E2E8 / f"t4_endo_exo_unmapped.{PLAN_ENGINE[name]}.plan.yaml"
    plan = load_run_plan(plan_path)
    unit = v080.run_unit(f"t4_unmapped.{name}", plan)
    with ArtifactStore(unit["store_path"]) as store:
        fragment = v080.build_fragment(unit["record"], plan, store)
    fixture_name = f"t4_unmapped.{name}.json"
    g10 = v080.compare_g10(fragment, v080.load_fixture(fixture_name), name, fixture_name)
    _finish(unit, g10, {"plan_file": plan_path.name})


@pytest.mark.parametrize("name", ENGINES)
def test_t4_pruned(name: str) -> None:
    """The pruned fixture from the engine-relaxed exo start equals the promoted result (R58)."""
    fixture = t4("t4_mapped_selectivity_pruned.yaml")
    exo = v080.load_state(f"exo_start.{name}")
    plan = plans.harness_to_plan(
        plans.MAPPED_YAML,
        PLAN_ENGINE[name],
        starts={"endo": fixture.pathway("endo").start_state(name), "exo": exo},
        conformer_options={"P1b_x": plans.P1B_OPTIONS},
    )
    unit = v080.run_unit(f"t4_pruned.{name}", plan)
    with ArtifactStore(unit["store_path"]) as store:
        fragment = v080.build_fragment(unit["record"], plan, store)
    fixture_name = f"t4_mapped.{name}.json"
    g10 = v080.compare_g10(
        fragment, v080.load_fixture(fixture_name), name, fixture_name, relaxed=("exo",)
    )
    _finish(unit, g10, {"exo_start_rmsd_to_pure_graft": exo_start_rmsd(exo)})


@pytest.mark.xtb
def test_kill_resume() -> None:
    """SIGKILL the GFN2 unmapped run once, resume on the same store: the same projection (G4).

    No child of the killed run survives, the sidecar lock is free, the resume's projection equals
    the uninterrupted run's byte for byte (R28, R62), the calls repeated are at most the
    interrupted task's, and no scratch directory of the killed run remains (slice 20).
    """
    environment = v080.check_environment()
    state = v080.state_dir()
    baseline_path = state / "t4_unmapped.xtb.scheduler_run.json"
    facts_path = state / "t4_unmapped.xtb.facts.json"
    assert baseline_path.is_file() and facts_path.is_file(), "run test_t4_unmapped[xtb] first"
    baseline = SchedulerRun.model_validate_json(baseline_path.read_bytes())
    baseline_calls = json.loads(facts_path.read_text(encoding="utf-8"))["engine_calls_hooked"]
    plan_path = plans.E2E8 / "t4_endo_exo_unmapped.gfn2.plan.yaml"
    work = state / KILL_RUN
    assert not work.exists(), f"{work} exists: the kill-and-resume run needs a fresh store"
    tmp, killed_out, resumed_out = work / "tmp", work / "killed", work / "resumed"
    for path in (tmp, killed_out, resumed_out):
        path.mkdir(parents=True)
    store = work / "store.sqlite"
    marker = uuid.uuid4().hex
    env = {**os.environ, "TMPDIR": str(tmp), v080.MARKER_VARIABLE: marker}
    out = v080.candidate_dir(KILL_RUN)
    started = time.monotonic()
    with v080.scratch_cwd(KILL_RUN) as cwd:
        killed = subprocess.run(
            v080.child_argv(plan_path, store, KILL_AFTER_PRE_RELAX_ROWS, killed_out),
            env=env,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=CHILD_TIMEOUT_S,
        )
        killed_wall = time.monotonic() - started
        assert killed.returncode == -signal.SIGKILL, (killed.returncode, killed.stderr[-4000:])
        kill = json.loads((killed_out / "kill.json").read_text(encoding="utf-8"))
        workers = [c for c in kill["children"] if v080.WORKER_MODULE in c["cmdline"]]
        assert workers, f"no geomeTRIC child was alive at the kill: {kill['children']}"
        known = [c["pid"] for c in kill["children"]]
        deadline = time.monotonic() + 2.0
        while (left := v080.survivors(kill["pid"], marker, known)) and time.monotonic() < deadline:
            time.sleep(0.05)
        assert left == [], f"survivors of the killed run: {left}"
        acquire(store).release()
        dirs_before = sorted(p.name for p in tmp.glob("eta-geometric-worker-*"))
        assert v080.worker_dirs(tmp, kill["pid"]), "the killed run left no worker directory"
        restarted = time.monotonic()
        resumed = subprocess.run(
            v080.child_argv(plan_path, store, 0, resumed_out),
            env=env,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=CHILD_TIMEOUT_S,
        )
        resumed_wall = time.monotonic() - restarted
        assert resumed.returncode == 0, resumed.stderr[-4000:]
    dirs_after = sorted(p.name for p in tmp.glob("eta-geometric-worker-*"))
    record = SchedulerRun.model_validate_json((resumed_out / "record.json").read_bytes())
    calls_killed = len((killed_out / "calls").read_text().splitlines())
    calls_resumed = len((resumed_out / "calls").read_text().splitlines())
    extra = calls_killed + calls_resumed - baseline_calls
    interrupted = v080.interrupted_task(baseline, record)
    interrupted_calls = next(
        t.engine_calls for t in baseline.tasks if t.task_id == interrupted.task_id
    )
    projection = canonical_json(result_projection(record))
    expected = canonical_json(result_projection(baseline))
    plan = load_run_plan(plan_path)
    (out / "scheduler_run.json").write_bytes(canonical_json(record.model_dump(mode="json")))
    with ArtifactStore(store) as opened:
        data = export_scheduler_run(
            record, plan, opened, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET
        )
    (out / "run_data.json").write_bytes(canonical_run_data_json(data))
    proof = {
        "environment": environment,
        "child_tmpdir": str(tmp),
        "kill": kill,
        "survivors_after_kill": left,
        "sidecar_lock_free_after_kill_bool": True,
        "worker_dirs_after_kill": dirs_before,
        "worker_dirs_after_resume": dirs_after,
        "calls": {
            "uninterrupted": baseline_calls,
            "killed": calls_killed,
            "resumed": calls_resumed,
            "extra": extra,
            "interrupted_task": interrupted.task_id,
            "interrupted_task_calls_uninterrupted": interrupted_calls,
        },
        "projection_sha256": {
            "uninterrupted": v080.projection_sha256(baseline),
            "resumed": v080.projection_sha256(record),
        },
        "projection_byte_equal_bool": projection == expected,
        "wall_time_s": {"killed": killed_wall, "resumed": resumed_wall},
        "codes": v080.code_counts(record),
    }
    v080.dump_json(out / "proof.json", proof)
    print(f"\nkill_resume: {json.dumps(proof, sort_keys=True)}")
    assert projection == expected, "the resumed projection differs"
    assert 0 < extra <= interrupted_calls, "the job in progress must have repeated calls"
    assert [d for d in dirs_after if f"-{kill['pid']}-" in d] == []
    assert Path(store).is_file()
