"""Helpers of the v0.8.0 slice 14 E2Es: orchestrated Tier 4, kill-and-resume and HF-13.

**Tier 4 (mission G10).** A ``run_plan`` of one slice 13 plan is compared with TJ's promoted
``tests/fixtures/v0.6.0/`` files (read only). The structures, forming bonds, cores, windows and
reference barriers are Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642,
DOI 10.1021/ja408437u; the free energies are quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18, 9955,
DOI 10.1002/chem.201200497). The bounds are TJ's (v0.6.0 mission R31): ``compare_pair`` and the
energy and ddG bounds of ``acceptance_record_v060``, used unchanged. Per-pathway ensembles are
also compared member by member in ascending free energy (``_match_by_energy``, the rule v0.6.0
used for its flexible ensembles) under the same energy bound. No bound is widened.

**Observer (lead ruling A on the slice 14 G11 question).** ``WorkerObserver`` wraps
``WorkerClient._turn`` in this process. It calls the original with the same arguments, returns its
result or re-raises its exception, and only notes the child-turn gap and, on a stall, the
exception's ``request``. No record holds either, so both are written to ``worker_turns.json``.

Candidates are written to ``tests/candidate_outputs/v0.8.0/<run>/`` and never read back. Values
one command passes to the next go to the state directory (``ETA_RXNCAT_V080_STATE``), outside the
repository.
"""

import copy
import hashlib
import json
import math
import os
import signal
import sqlite3
import sys
import time
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from acceptance_record_v060 import (
    PROMOTED_V060,
    REGRESSION_BOUNDS,
    _match_by_energy,
    compare_pair,
)
from e2e_env import REPO
from v070 import STALL_REASONS, TIMEOUT_REASONS, stored_row

from eta_rxncat.core import MolecularState, RunPlan, SchedulerRun, TaskOutcome
from eta_rxncat.engines import Engine
from eta_rxncat.optimize.errors import OptimizerStallError
from eta_rxncat.optimize.worker_client import WorkerClient, source_root
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection, run_plan
from eta_rxncat.review import (
    TRAJECTORY_BYTE_BUDGET,
    canonical_run_data_json,
    export_scheduler_run,
)
from eta_rxncat.store import ArtifactStore

CANDIDATES_V080 = REPO / "tests" / "candidate_outputs" / "v0.8.0"
THREAD_VARIABLES = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
OLD_CODES = TIMEOUT_REASONS
STALL_CODES = STALL_REASONS
STALL_REASON = "pre_relax_failed:OptimizerStallError"
KILL_SLACK_S = 5.0
"""A stalled child is killed within its budget plus this (mission G6)."""
PRE_RELAX_KIND = "constrained_preopt"
KILL_AT_JOB_CALL = 5
"""The kill lands on this evaluation of the worker job in progress (four have returned)."""
WORKER_MODULE = "eta_rxncat._geometric_worker"
MARKER_VARIABLE = "ETA_V080_MARKER"


# --- Directories and the environment record ------------------------------------------------------


def candidate_dir(run_name: str) -> Path:
    """``<ETA_RXNCAT_CANDIDATE_DIR or tests/candidate_outputs/v0.8.0>/<run_name>`` (write only)."""
    override = os.environ.get("ETA_RXNCAT_CANDIDATE_DIR")
    path = (Path(override) if override else CANDIDATES_V080) / run_name
    path.mkdir(parents=True, exist_ok=True)
    return path


def state_dir() -> Path:
    """``ETA_RXNCAT_V080_STATE``: stores and values handed between commands, outside the repo."""
    base = os.environ.get("ETA_RXNCAT_V080_STATE")
    assert base, "set ETA_RXNCAT_V080_STATE to a directory outside the repository"
    path = Path(base).resolve()
    assert REPO not in (path, *path.parents), "the state directory must be outside the repository"
    path.mkdir(parents=True, exist_ok=True)
    return path


def check_environment() -> dict[str, Any]:
    """Assert the seat's engine environment and record the parent's thread settings (R6).

    The parent's three BLAS thread variables must be unset, so the engine runs at host threads as
    in v0.6.0; the geomeTRIC worker sets its own to 4.
    """
    assert os.environ.get("ETA_RXNCAT_ACCEPTANCE") == "1", "ETA_RXNCAT_ACCEPTANCE=1 is required"
    tmpdir = os.environ.get("TMPDIR")
    assert tmpdir and not tmpdir.startswith("/tmp"), f"TMPDIR is {tmpdir!r}"
    threads = {name: os.environ.get(name) for name in THREAD_VARIABLES}
    assert all(value is None for value in threads.values()), (
        f"unset the thread variables: {threads}"
    )
    return {
        "parent_thread_variables": {k: "unset" for k in threads},
        "os_cpu_count": os.cpu_count(),
        "worker_blas_threads": 4,
        "tmpdir": tmpdir,
        "xtb": os.environ.get("ETA_RXNCAT_XTB"),
        "pythonfaulthandler": os.environ.get("PYTHONFAULTHANDLER"),
        "load_average": os.getloadavg(),
    }


@contextmanager
def scratch_cwd(name: str) -> Iterator[Path]:
    """Run in a fresh scratch directory; afterwards no ``HT.v_*`` file is left there or in REPO."""
    path = state_dir() / "cwd" / name
    assert not path.exists(), f"{path} exists: every command uses a fresh scratch directory"
    path.mkdir(parents=True)
    previous = os.getcwd()
    os.chdir(path)
    try:
        yield path
    finally:
        os.chdir(previous)
        left = [str(p) for root in (path, REPO) for p in root.glob("HT.v_*")]
        assert left == [], f"HT.v_* files left: {left}"


def dump_json(path: Path, value: Any) -> None:
    """Write sorted, indented JSON."""
    path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def save_state(name: str, state: MolecularState) -> None:
    """Hand a geometry to a later command."""
    (state_dir() / f"{name}.json").write_text(state.model_dump_json(), encoding="utf-8")


def load_state(name: str) -> MolecularState:
    """A geometry an earlier command handed on."""
    path = state_dir() / f"{name}.json"
    assert path.is_file(), f"{path} is missing: run the command that makes it first"
    return MolecularState.model_validate_json(path.read_bytes())


# --- The worker observer and the engine-call counter ---------------------------------------------


class WorkerObserver:
    """Note every geomeTRIC child turn of this process; change nothing (module docstring)."""

    def __init__(self) -> None:
        """Hold no turn yet."""
        self.turns: list[dict[str, Any]] = []
        self.stalls: list[dict[str, Any]] = []
        self._original: Any = None

    def __enter__(self) -> "WorkerObserver":
        """Wrap ``WorkerClient._turn``."""
        original = WorkerClient._turn
        self._original = original
        observer = self

        def observed(
            client: WorkerClient,
            budget_kind: Any,
            budget_s: float,
            sent: float,
            request: Mapping[str, Any],
        ) -> tuple[bytes, bytes]:
            try:
                message = original(client, budget_kind, budget_s, sent, request)
            except OptimizerStallError as exc:
                observer.stalls.append(
                    {
                        "budget_kind": exc.budget_kind,
                        "budget_s": exc.budget_s,
                        "last_gap_s": exc.last_gap_s,
                        "request": copy.deepcopy(exc.request),
                    }
                )
                raise
            observer.turns.append(
                {"budget_kind": budget_kind, "gap_s": round(time.monotonic() - sent, 4)}
            )
            return message

        WorkerClient._turn = observed  # type: ignore[method-assign]
        return self

    def __exit__(self, *exc: object) -> None:
        """Restore the original."""
        WorkerClient._turn = self._original  # type: ignore[method-assign]

    def report(self) -> dict[str, Any]:
        """The harness-measured turns: count and largest gap per budget kind, and each stall."""
        by_kind: dict[str, list[float]] = {}
        for turn in self.turns:
            by_kind.setdefault(turn["budget_kind"], []).append(turn["gap_s"])
        return {
            "measured_by": "tests/e2e/v080.py WorkerObserver (harness; no product record)",
            "completed_turns": len(self.turns),
            "max_gap_s_by_budget_kind": {k: max(v) for k, v in sorted(by_kind.items())},
            "turns_by_budget_kind": {k: len(v) for k, v in sorted(by_kind.items())},
            "stalls": self.stalls,
        }


@contextmanager
def counted_calls() -> Iterator[Counter[str]]:
    """Count the engine evaluations that return (as ``v070.counted_engine_calls`` does)."""
    calls: Counter[str] = Counter()
    original = Engine.evaluate

    def counting(self: Engine, state: MolecularState, **kwargs: Any) -> Any:
        result = original(self, state, **kwargs)
        calls["evaluate"] += 1
        return result

    Engine.evaluate = counting  # type: ignore[method-assign]
    try:
        yield calls
    finally:
        Engine.evaluate = original  # type: ignore[method-assign]


# --- Reading a run back from its record and store ------------------------------------------------


def code_counts(record: SchedulerRun) -> dict[str, dict[str, int]]:
    """Every old timeout code and stall code in exclusions, fallback attempts and stalls (R57)."""
    found: Counter[str] = Counter()
    for unit in record.ts_units:
        if unit.ensemble is not None:
            found.update(e.reason for e in unit.ensemble.excluded)
    for node in record.nodes.values():
        if node.fallback is not None:
            found.update(a.reason for a in node.fallback.attempts if a.reason is not None)
    species = Counter(s.code for s in record.stalls if s.stage_kind == "geometry_opt")
    found.update(species)
    return {
        "old_timeout_codes": {code: found[code] for code in OLD_CODES},
        "stall_codes": {code: found[code] for code in STALL_CODES},
    }


def worker_threads_recorded(store: ArtifactStore) -> list[int]:
    """The ``worker_blas_threads`` values the run's optimization payloads recorded."""
    found: set[int] = set()

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            if "worker_blas_threads" in value:
                found.add(value["worker_blas_threads"])
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    for kind in (PRE_RELAX_KIND, "geometry_opt"):
        for key in store.query(kind):
            walk(stored_row(store, kind, key))
    return sorted(found)


def seed_ts_block(store: ArtifactStore, ts_opt_key: str, frequency_key: str) -> dict[str, Any]:
    """The seed's TS as the v0.6.0 fixtures hold it: final geometry, energy and keys."""
    search = stored_row(store, "ts_opt", ts_opt_key)
    frequency = stored_row(store, "frequency", frequency_key)
    ok = search is not None and "failed_reason" not in search
    fok = frequency is not None and "failed_reason" not in frequency
    return {
        "state": search["final_state"] if ok and search is not None else None,
        "thermo": {
            "electronic_energy_hartree": frequency["energy_hartree"]
            if fok and frequency is not None
            else None
        },
        "keys": {"ts_opt": ts_opt_key, "frequency": frequency_key},
    }


def build_fragment(record: SchedulerRun, plan: RunPlan, store: ArtifactStore) -> dict[str, Any]:
    """The run in the shape of a v0.6.0 candidate, for the comparison."""
    nodes = {node.id: node for node in plan.graph.nodes}
    level = plan.opt_level_ids[0]
    pathways: dict[str, Any] = {}
    for unit in record.ts_units:
        label = nodes[unit.node_id].pathway or unit.node_id
        assert label not in pathways, f"two TS units for pathway {label}"
        assert unit.ensemble is not None, f"no ensemble for {unit.node_id}"
        seed = unit.samples[0]
        assert seed.index == 0 and seed.ts_opt_key and seed.frequency_key, seed
        pathways[label] = {
            "node_id": unit.node_id,
            "ensemble": unit.ensemble.model_dump(mode="json"),
            "seed_ts": seed_ts_block(store, seed.ts_opt_key, seed.frequency_key),
            "samples": [s.model_dump(mode="json") for s in unit.samples],
        }
    selectivity = record.selectivity
    fragment: dict[str, Any] = {
        "pathways": pathways,
        "score": None if selectivity is None else selectivity.model_dump(mode="json"),
        "reactants": {
            node.id: {"ensemble_gibbs_hartree": record.nodes[node.id].g_hartree_by_level.get(level)}
            for node in plan.graph.nodes
            if node.kind == "reactant"
        },
    }
    if plan.graph.pathway_pruning_rules:
        downstream = {
            node.id: record.nodes[node.id] for node in plan.graph.nodes if node.kind == "product"
        }
        fragment["pruning"] = {
            "decisions": [d.model_dump(mode="json") for d in record.pruning],
            "nodes": {
                node_id: {
                    "status": result.status,
                    "ensemble_gibbs_hartree": result.g_hartree_by_level.get(level),
                }
                for node_id, result in downstream.items()
            },
        }
        branches = {r.status for r in downstream.values()}
        assert len(branches) == 1, branches
        fragment["checks"] = {"tier_gates": {"pruning_g6": {"branch": branches.pop()}}}
    return fragment


# --- G10 -----------------------------------------------------------------------------------------


def _stall_or_timeout_count(ensemble: Mapping[str, Any]) -> int:
    codes = (*OLD_CODES, *STALL_CODES)
    return sum(1 for e in ensemble.get("excluded", []) if e.get("reason") in codes)


def _reasons(ensemble: Mapping[str, Any]) -> dict[str, int]:
    return dict(sorted(Counter(e["reason"] for e in ensemble.get("excluded", [])).items()))


def _delta(a: float | None, b: float | None) -> float | None:
    return None if a is None or b is None else abs(float(a) - float(b))


def _bounded(problems: list[str], name: str, delta: float | None, bound: float) -> dict[str, Any]:
    within = delta is not None and delta <= bound
    if not within:
        problems.append(name)
    return {"abs_delta": delta, "bound": bound, "within_bool": within}


def first_stage_keys(
    fragment: Mapping[str, Any], fixture: Mapping[str, Any], relaxed: Sequence[str]
) -> dict[str, Any]:
    """Seed ``ts_opt`` keys (byte-equal where the start is a given file) and the later differences.

    Args:
        fragment: The run.
        fixture: The promoted file.
        relaxed: Pathways whose start was relaxed on the engine in this run, so their seed key is
            a later-stage key (the geometry differs under the worker's thread cap).
    """
    gated: dict[str, bool] = {}
    later = {"seed_ts_opt": [], "seed_frequency": [], "member_start_sha256": []}
    compared = {"seed_ts_opt": 0, "seed_frequency": 0, "member_start_sha256": 0}
    for label, block in sorted(fragment["pathways"].items()):
        new = block["seed_ts"]["keys"]
        old = fixture["pathways"][label]["seed_ts"]["keys"]
        equal = new["ts_opt"] == old["ts_opt"]
        if label in relaxed:
            compared["seed_ts_opt"] += 1
            if not equal:
                later["seed_ts_opt"].append(label)
        else:
            gated[label] = equal
        compared["seed_frequency"] += 1
        if new["frequency"] != old["frequency"]:
            later["seed_frequency"].append(label)
        old_starts = {
            m["index"]: m["start_sha256"] for m in fixture["pathways"][label]["ensemble"]["members"]
        }
        for member in block["ensemble"]["members"]:
            if member["index"] in old_starts:
                compared["member_start_sha256"] += 1
                if member["start_sha256"] != old_starts[member["index"]]:
                    later["member_start_sha256"].append(f"{label}:{member['index']}")
    return {
        "first_stage_seed_ts_opt_byte_equal": gated,
        "all_gated_equal_bool": all(gated.values()),
        "later_stage_differences": later,
        "later_stage_compared": compared,
    }


def compare_g10(
    fragment: Mapping[str, Any],
    fixture: Mapping[str, Any],
    recipe: str,
    name: str,
    relaxed: Sequence[str] = (),
) -> dict[str, Any]:
    """Compare a run with its promoted v0.6.0 file; ``status`` is ``pass`` or ``fail``.

    Gated: ``compare_pair`` (seed TS energy and heavy-atom RMSD, member counts, ddG, pruning
    branch); each pathway's member free energies and pathway free energy under the energy bound;
    the score's major pathway, kind and temperature, and its ddG; the pruning decision and the
    downstream node's outcome; the first-stage seed keys. A member count that differs through a
    timeout or stall exclusion is reported, not failed (v0.6.0 R28, mission R57). Reactant
    ensemble free energies are reported with the energy bound.
    """
    bounds = REGRESSION_BOUNDS[recipe]
    energy_bound = bounds["abs_delta_ts_energy_hartree"]
    ddg_bound = bounds["abs_delta_ddG_dagger_kcal_mol"]
    pair = compare_pair(dict(fragment), dict(fixture), recipe, name)
    problems: list[str] = []
    ensembles: dict[str, Any] = {}
    stall_explained: list[str] = []
    for label in sorted(set(fragment["pathways"]) | set(fixture["pathways"])):
        if label not in fragment["pathways"] or label not in fixture["pathways"]:
            problems.append(f"pathway_missing.{label}")
            continue
        new = fragment["pathways"][label]["ensemble"]
        old = fixture["pathways"][label]["ensemble"]
        g_new = [float(m["G_hartree"]) for m in new["members"]]
        g_old = [float(m["G_hartree"]) for m in old["members"]]
        counts = [len(g_new), len(g_old)]
        explained = counts[0] != counts[1] and bool(
            _stall_or_timeout_count(new) or _stall_or_timeout_count(old)
        )
        if explained:
            stall_explained.append(f"n_members.{label}")
        deltas, only_new, only_old = _match_by_energy(g_new, g_old)
        ensembles[label] = {
            "n_members": counts,
            "difference_explained_by_timeout_or_stall_bool": explained,
            "exclusions_by_reason": {"run": _reasons(new), "promoted": _reasons(old)},
            "n_merges": [len(new["merges"]), len(old["merges"])],
            "member_G_hartree": {"run": sorted(g_new), "promoted": sorted(g_old)},
            "unmatched_member_G_hartree": {"run": only_new, "promoted": only_old},
            "max_abs_delta_member_G": _bounded(
                problems,
                f"member_G.{label}",
                max(deltas) if deltas else None,
                energy_bound,
            ),
            "abs_delta_G_pathway": _bounded(
                problems,
                f"G_pathway.{label}",
                _delta(new["G_pathway_hartree"], old["G_pathway_hartree"]),
                energy_bound,
            ),
        }
    score_new, score_old = fragment.get("score") or {}, fixture.get("score") or {}
    score = {
        "major_pathway": [score_new.get("major_pathway"), score_old.get("major_pathway")],
        "kind": [score_new.get("kind"), score_old.get("kind")],
        "temperature_k": [score_new.get("temperature_k"), score_old.get("temperature_k")],
        "ddG_dagger_kcal_mol": [
            score_new.get("ddG_dagger_kcal_mol"),
            score_old.get("ddG_dagger_kcal_mol"),
        ],
        "abs_delta_ddG_dagger": _bounded(
            problems,
            "score.ddG_dagger",
            _delta(score_new.get("ddG_dagger_kcal_mol"), score_old.get("ddG_dagger_kcal_mol")),
            ddg_bound,
        ),
    }
    for key in ("major_pathway", "kind", "temperature_k"):
        if score[key][0] is None or score[key][0] != score[key][1]:
            problems.append(f"score.{key}")
    pruning = None
    if "pruning" in fixture:
        pruning = _compare_pruning(
            fragment.get("pruning") or {}, fixture["pruning"], energy_bound, ddg_bound, problems
        )
    reactants = {
        species: {
            "abs_delta_G_hartree": _delta(
                (fragment["reactants"].get(species) or {}).get("ensemble_gibbs_hartree"),
                old["ensemble_gibbs_hartree"],
            ),
            "energy_bound_hartree_reported": energy_bound,
        }
        for species, old in sorted(fixture["reactants"].items())
    }
    keys = first_stage_keys(fragment, fixture, relaxed)
    if not keys["all_gated_equal_bool"]:
        problems.append("first_stage_keys")
    pair_problems = [m for m in pair["mismatches"] if m not in stall_explained]
    failed = pair_problems + problems
    return {
        "status": "fail" if failed else "pass",
        "fixture": f"tests/fixtures/v0.6.0/{name}",
        "bounds": dict(bounds),
        "mismatches": failed,
        "excused_member_count_differences": stall_explained,
        "compare_pair": pair,
        "ensembles": ensembles,
        "score": score,
        "pruning": pruning,
        "reactants_reported": reactants,
        "stage_keys": keys,
    }


def _compare_pruning(
    new: Mapping[str, Any],
    old: Mapping[str, Any],
    energy_bound: float,
    ddg_bound: float,
    problems: list[str],
) -> dict[str, Any]:
    decisions_new, decisions_old = new.get("decisions") or [], old["decisions"]
    if len(decisions_new) != len(decisions_old):
        problems.append("pruning.n_decisions")
    out: dict[str, Any] = {"decisions": [], "nodes": {}}
    for a, b in zip(decisions_new, decisions_old, strict=False):
        entry: dict[str, Any] = {
            key: [a.get(key), b.get(key)]
            for key in ("rule_id", "threshold_kcal_mol", "pruned_node_ids", "ddG_dagger_kcal_mol")
        }
        for key in ("rule_id", "threshold_kcal_mol", "pruned_node_ids"):
            if a.get(key) != b.get(key):
                problems.append(f"pruning.{key}")
        entry["abs_delta_ddG_dagger"] = _bounded(
            problems,
            "pruning.ddG_dagger",
            _delta(a.get("ddG_dagger_kcal_mol"), b.get("ddG_dagger_kcal_mol")),
            ddg_bound,
        )
        out["decisions"].append(entry)
    for node_id, node_old in sorted(old["nodes"].items()):
        node_new = (new.get("nodes") or {}).get(node_id) or {}
        entry = {"status": [node_new.get("status"), node_old["status"]]}
        if node_new.get("status") != node_old["status"]:
            problems.append(f"pruning.node_status.{node_id}")
        if node_old["status"] == "computed":
            entry["abs_delta_G"] = _bounded(
                problems,
                f"pruning.node_G.{node_id}",
                _delta(node_new.get("ensemble_gibbs_hartree"), node_old["ensemble_gibbs_hartree"]),
                energy_bound,
            )
        out["nodes"][node_id] = entry
    return out


def load_fixture(name: str) -> dict[str, Any]:
    """One of TJ's promoted v0.6.0 files (read only), or its numbers file once it left."""
    path = PROMOTED_V060 / name
    if not path.is_file():
        path = path.with_name(name.removesuffix(".json") + ".numbers.json")
    return dict(json.loads(path.read_text(encoding="utf-8")))


# --- One engine unit -----------------------------------------------------------------------------


def run_unit(run_name: str, plan: RunPlan) -> dict[str, Any]:
    """Run ``plan`` once on a fresh store and write its candidates; return the unit's facts.

    Candidates: ``plan.json``, ``scheduler_run.json``, ``run_data.json``, ``worker_turns.json``;
    the caller adds ``proof.json``. The record is also kept in the state directory.
    """
    environment = check_environment()
    store_dir = state_dir() / "stores" / run_name
    assert not store_dir.exists(), f"{store_dir} exists: every command uses a fresh store"
    store_dir.mkdir(parents=True)
    store_path = store_dir / "store.sqlite"
    out = candidate_dir(run_name)
    started = time.monotonic()
    with scratch_cwd(run_name), WorkerObserver() as observer, counted_calls() as calls:
        try:
            record = run_plan(plan, store_path)
        finally:
            dump_json(out / "worker_turns.json", observer.report())
    wall = time.monotonic() - started
    record_bytes = canonical_json(record.model_dump(mode="json"))
    (out / "plan.json").write_bytes(canonical_json(plan.model_dump(mode="json")))
    (out / "scheduler_run.json").write_bytes(record_bytes)
    (state_dir() / f"{run_name}.scheduler_run.json").write_bytes(record_bytes)
    with ArtifactStore(store_path) as store:
        data = export_scheduler_run(
            record, plan, store, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET
        )
        (out / "run_data.json").write_bytes(canonical_run_data_json(data))
        threads = worker_threads_recorded(store)
    return {
        "run": run_name,
        "record": record,
        "run_data": data.model_dump(mode="json"),
        "store_path": store_path,
        "observer": observer.report(),
        "facts": {
            "run": run_name,
            "environment": environment,
            "worker_blas_threads_recorded": threads,
            "wall_time_s": wall,
            "engine_calls_hooked": calls["evaluate"],
            "engine_calls_in_tasks": sum(t.engine_calls for t in record.tasks),
            "plan_sha256": record.plan_sha256,
            "result_projection_sha256": projection_sha256(record),
            "engines": sorted({u.engine.model_dump_json() for u in record.ts_units}),
            "codes": code_counts(record),
            "timings": record.timings,
            "task_statuses": dict(sorted(Counter(t.status for t in record.tasks).items())),
            "node_statuses": {k: v.status for k, v in sorted(record.nodes.items())},
        },
    }


def projection_sha256(record: SchedulerRun) -> str:
    """sha256 of the canonical ``result_projection``."""
    return hashlib.sha256(canonical_json(result_projection(record))).hexdigest()


# --- G11: the HF-13 cure -------------------------------------------------------------------------


def judge_hf13(
    record: SchedulerRun,
    run_data: Mapping[str, Any],
    observer: Mapping[str, Any],
    stored_pre_relax_keys: set[str],
) -> dict[str, Any]:
    """The cure's conditions for one completed command (SPEC G11; lead ruling A).

    Every stall: an uncached ``pre_relax_failed:OptimizerStallError`` exclusion; killed within
    its budget plus ``KILL_SLACK_S``; a ``StallEntry`` with the record's fields; the observer's
    captured request (non-empty for an inactivity stall); no store row. Every drawn sample is
    judged, so the run carried on past each stall. No old timeout code appears.
    """
    problems: list[str] = []
    stalls: list[dict[str, Any]] = []
    entries = {(e["node_id"], e["sample_index"]): e for e in run_data["run_summary"]["stalls"]}
    captured = list(observer["stalls"])
    units = {(u.node_id, u.level_id): u for u in record.ts_units}
    for stall in record.stalls:
        label = f"{stall.node_id}:{stall.sample_index}"
        unit = units.get((stall.node_id, stall.level_id))
        entry = entries.get((stall.node_id, stall.sample_index))
        match = next((c for c in captured if math.isclose(c["last_gap_s"], stall.last_gap_s)), None)
        sample = None
        excluded = False
        if unit is not None and unit.ensemble is not None:
            sample = next((s for s in unit.samples if s.index == stall.sample_index), None)
            excluded = any(
                e.index == stall.sample_index and e.reason == STALL_REASON
                for e in unit.ensemble.excluded
            )
        within = stall.last_gap_s <= stall.budget_s + KILL_SLACK_S
        row = sample is not None and sample.pre_relax_key in stored_pre_relax_keys
        checks = {
            "code": stall.code == STALL_REASON,
            "excluded_with_code": excluded,
            "killed_within_budget": within,
            "stall_entry": entry is not None
            and entry["code"] == stall.code
            and entry["budget_s"] == stall.budget_s
            and entry["last_gap_s"] == stall.last_gap_s,
            "request_captured": match is not None
            and (stall.budget_kind == "startup" or bool(match["request"])),
            "no_store_row": sample is not None and not row,
        }
        problems.extend(f"stall {label}: {k}" for k, ok in checks.items() if not ok)
        stalls.append({**stall.model_dump(mode="json"), "checks": checks})
    if len(captured) != len(record.stalls):
        problems.append(f"observer saw {len(captured)} stalls, the record {len(record.stalls)}")
    samples: dict[str, Any] = {}
    for unit in record.ts_units:
        assert unit.ensemble is not None
        judged = (
            {m.index for m in unit.ensemble.members}
            | {e.index for e in unit.ensemble.excluded}
            | {m.merged_index for m in unit.ensemble.merges}
        )
        drawn = {s.index for s in unit.samples}
        samples[unit.node_id] = {
            "n_drawn": len(drawn),
            "n_judged": len(judged),
            "n_members": len(unit.ensemble.members),
            "failed_reason": unit.ensemble.failed_reason,
            "stall_cap_reached_bool": unit.stall_cap_reached_bool,
            "exclusions_by_reason": _reasons(unit.ensemble.model_dump(mode="json")),
        }
        if judged != drawn or unit.stall_cap_reached_bool:
            problems.append(f"{unit.node_id}: not every sample was run ({samples[unit.node_id]})")
    codes = code_counts(record)
    if any(codes["old_timeout_codes"].values()):
        problems.append(f"old timeout codes: {codes['old_timeout_codes']}")
    gaps = observer["max_gap_s_by_budget_kind"]
    return {
        "status": "fail" if problems else "pass",
        "problems": problems,
        "n_stalls": len(record.stalls),
        "time_lost_to_stalls_s": math.fsum(s.wall_time_s or 0.0 for s in record.stalls),
        "stalls": stalls,
        "max_think_gap_s_harness_measured": gaps,
        "gap_source": "harness WorkerObserver, not a product record (lead ruling A)",
        "samples": samples,
        "codes": codes,
    }


def pre_relax_keys(store_path: Path) -> set[str]:
    """The keys of the store's pre-relaxation rows."""
    with ArtifactStore(store_path) as store:
        return set(store.query(PRE_RELAX_KIND))


# --- G4: kill and resume -------------------------------------------------------------------------


def row_counts(store_path: str | Path) -> dict[str, int]:
    """Completed rows per stage kind, over a read-only connection."""
    connection = sqlite3.connect(f"file:{store_path}?mode=ro", uri=True)
    try:
        rows = connection.execute(
            "SELECT stage_kind, COUNT(*) FROM stage_artifacts WHERE status = 'completed' "
            "GROUP BY stage_kind"
        ).fetchall()
    finally:
        connection.close()
    return {str(kind): int(n) for kind, n in rows}


def _in_worker_job() -> bool:
    """Whether the caller is answering a live geomeTRIC child (inside ``WorkerClient.run``)."""
    frame = sys._getframe()
    while frame is not None:
        code = frame.f_code
        if code.co_qualname == "WorkerClient.run" and code.co_filename.endswith("worker_client.py"):
            return True
        frame = frame.f_back
    return False


def process_table() -> dict[int, tuple[str, int]]:
    """Every live process id -> (state, parent pid)."""
    found: dict[int, tuple[str, int]] = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            text = (entry / "stat").read_text()
        except OSError:
            continue
        state, ppid = text.rpartition(")")[2].split()[:2]
        found[int(entry.name)] = (state, int(ppid))
    return found


def _read_proc(pid: int, name: str) -> bytes:
    try:
        return Path(f"/proc/{pid}/{name}").read_bytes()
    except OSError:
        return b""


def survivors(parent: int, marker: str, known: Sequence[int]) -> list[dict[str, Any]]:
    """Live processes a dead run left: its children, anything marked, and its known workers."""
    found = []
    for pid, (state, ppid) in process_table().items():
        if state == "Z":
            continue
        marked = f"{MARKER_VARIABLE}={marker}".encode() in _read_proc(pid, "environ")
        if ppid == parent or marked or pid in known:
            found.append({"pid": pid, "cmdline": _cmdline(pid)})
    return found


def _cmdline(pid: int) -> str:
    return _read_proc(pid, "cmdline").replace(b"\0", b" ").decode(errors="replace")


def worker_dirs(tmpdir: Path, pid: int) -> list[str]:
    """The ``eta-geometric-worker-<pid>-*`` directories of ``pid`` under ``tmpdir``."""
    return sorted(p.name for p in tmpdir.glob(f"eta-geometric-worker-{pid}-*"))


def interrupted_task(baseline: SchedulerRun, resumed: SchedulerRun) -> TaskOutcome:
    """The task whose geomeTRIC job the kill stopped, as the resume shows it.

    The kill lands inside a worker job, so it is a ``constrained_preopt`` or ``geometry_opt``
    task, and it is the one such task the resume finished in part: more than no calls and fewer
    than the uninterrupted run's. (Record order is not execution order, and the TS runner's
    other stage tasks of that unit are also partly done.)
    """
    before = {t.task_id: t.engine_calls for t in baseline.tasks}
    partial = [
        t
        for t in resumed.tasks
        if t.stage_kind in (PRE_RELAX_KIND, "geometry_opt")
        and 0 < t.engine_calls < before[t.task_id]
    ]
    assert len(partial) == 1, [t.task_id for t in partial]
    return partial[0]


def child_main() -> None:
    """Run a plan in this process: ``<plan> <store> <kill after pre-relax rows|0> <out dir>``.

    It appends one line to ``calls`` per engine evaluation that returned. With a kill count ``K``,
    once the store holds ``K`` pre-relaxation rows, on entering the ``KILL_AT_JOB_CALL``-th
    evaluation a geomeTRIC child waits for (so some of that job's calls must be repeated) it
    writes ``kill.json`` and SIGKILLs itself. A run that ends writes ``record.json``.
    """
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    plan_path, store, kill_text, out_text = sys.argv[-4:]
    kill_rows, out = int(kill_text), Path(out_text)
    original = Engine.evaluate
    done = [0]
    job_calls = [0]
    log = (out / "calls").open("a", encoding="ascii")

    def counting(self: Engine, state: MolecularState, **kwargs: Any) -> Any:
        if kill_rows and _in_worker_job():
            counts = row_counts(store)
            if counts.get(PRE_RELAX_KIND, 0) >= kill_rows:
                job_calls[0] += 1
            if job_calls[0] == KILL_AT_JOB_CALL:
                me = os.getpid()
                children = [
                    {"pid": pid, "cmdline": _cmdline(pid)}
                    for pid, (_, ppid) in process_table().items()
                    if ppid == me
                ]
                dump_json(
                    out / "kill.json",
                    {
                        "pid": me,
                        "row_counts": counts,
                        "calls_returned": done[0],
                        "children": children,
                        "worker_dirs": worker_dirs(Path(os.environ["TMPDIR"]), me),
                    },
                )
                os.kill(me, signal.SIGKILL)
        result = original(self, state, **kwargs)
        done[0] += 1
        log.write("1\n")
        log.flush()
        return result

    Engine.evaluate = counting  # type: ignore[method-assign]
    record = run_plan(load_run_plan(plan_path), store)
    (out / "record.json").write_bytes(canonical_json(record.model_dump(mode="json")))
    (out / "resume_pid").write_text(str(os.getpid()), encoding="ascii")


CHILD_PROGRAM = (
    "import sys; sys.path[:0] = sys.argv[1:3]; from v080 import child_main; child_main()"
)
"""``python -I -c``; the first two arguments are eta's source root and ``tests/e2e``."""


def child_argv(plan: Path, store: Path, kill_rows: int, out: Path) -> list[str]:
    """The command of one child run."""
    return [
        sys.executable,
        "-I",
        "-B",
        "-X",
        "faulthandler",
        "-c",
        CHILD_PROGRAM,
        source_root(),
        str(Path(__file__).resolve().parent),
        str(plan),
        str(store),
        str(kill_rows),
        str(out),
    ]
