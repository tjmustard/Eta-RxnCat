"""Helpers of the v0.8.0 slice 15 E2E: the DFT refinement of TS1a_n (mission G9, R15, R35, R48).

Three commands share one store (ADR-0073, PROPOSED: a mixed UMA/DFT plan runs as two commands;
mission R36, R67): ``uma`` runs the plan at its opt levels only, ``dft`` runs the full plan, where
every UMA task is a cache hit and no UMA engine is built (R47), and ``rerun`` runs the full plan
again, which must be all hits. :func:`judge_g9` judges the gated items; :func:`report_values`
writes the reported ones, which gate nothing (R35).

Structures, forming bonds, core, window and reference energies and barriers: Liu, Paton, Kim,
Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u. Free energies are
quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.

Candidates go to ``tests/candidate_outputs/v0.8.0/dft_ts1a_n/`` and are never read back; values one
command passes to the next go to ``ETA_RXNCAT_V080_STATE``, outside the repository. Home paths are
written as ``<home>``, and a host check is copied without its process lines.
"""

import json
import os
import re
import resource
import subprocess
import time
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import plans
import v080
from fixtures import load_ts_fixture
from v070 import stored_row

from eta_rxncat.core import (
    RunPlan,
    SampleKeyRecord,
    SchedulerRun,
    ThermoAnalysisOptions,
    TSSearchResult,
    TSUnitRecord,
    TSValidationOptions,
)
from eta_rxncat.engines import HARTREE_KCAL_MOL, Engine
from eta_rxncat.optimize import NoiseAwarePRFOOptimizer, PRFOOptimizer
from eta_rxncat.orchestrator import refine
from eta_rxncat.orchestrator.reaction import standard_state_shift_kcal_mol
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection, run_plan
from eta_rxncat.orchestrator.species import ENGINE_CLASSES
from eta_rxncat.review import (
    TRAJECTORY_BYTE_BUDGET,
    canonical_run_data_json,
    export_scheduler_run,
)
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo import validate_transition_state
from eta_rxncat.thermo.near_tie import pick

RUN_NAME = "dft_ts1a_n"
PLAN_PATH = plans.E2E8 / "t3_ts1a_n_dft.plan.yaml"
DFT_LEVEL = "m062x"
UMA_LEVEL = "uma"
TS_NODE = "TS1a_n"
REACTANTS = ("cyclopentadiene", "cyclopropene")
UMA_ENGINE = "UMADirectEngine"
DFT_ENGINE = "PySCFEngine"
VRAM_BUDGET_BYTES = 6_979_321_856
"""ADR-0008's budget on this host, as resolve's PM4 read it from the engine."""
HOSTCHECK_MAX_AGE_S = 600.0
CPU_FALLBACK_REASONS = ("vram_estimate_over_budget", "gpu_oom")
ENGINE_PROCESS = re.compile(r"python|xtb|torch|uma|metis", re.IGNORECASE)
"""A GPU compute process the host check counts. Desktop clients are display use (lead ruling
7749eb32, 08:09Z amendment)."""
WALL_FACTOR = 3.0
PM4: dict[str, Any] = {
    "source": "resolve measurement PM4 (v0.8.0), M06-2X/6-31G(d) Cartesian d, one member",
    "step_wall_s": {
        "prfo": 218.0,
        "ts_frequency": 88.0,
        "cyclopentadiene_opt_freq": 24.0,
        "cyclopropene_opt_freq": 8.0,
    },
    "prfo_steps": 4,
    "uma_ts_imaginary_cm1": -453.22,
    "dft_ts_imaginary_cm1": -380.42,
    "dG_dagger_1M_kcal_mol": 16.86,
    "dG_dagger_1atm_kcal_mol": 18.75,
    "abs_dE_ts_vs_liu_hartree": 3.5e-5,
    "member": "the inline UMA search from TS1a_n.xyz (ensemble seed, index 0)",
}


# --- Plans ---------------------------------------------------------------------------------------


def full_plan() -> RunPlan:
    """The committed slice 13 plan."""
    return load_run_plan(PLAN_PATH)


def opt_levels_plan(plan: RunPlan) -> RunPlan:
    """Command 1's plan: the opt levels only (no refinement, no refinement level or energy)."""
    data = plan.model_dump()
    data["refine_levels"] = []
    data["energy_level_id"] = None
    data["levels"] = [lv for lv in data["levels"] if lv["id"] in plan.opt_level_ids]
    return RunPlan.model_validate(data)


# --- Recording -----------------------------------------------------------------------------------


def scrub(value: Any) -> Any:
    """``value`` with the user's home directory written as ``<home>``."""
    home = str(Path.home())
    return json.loads(json.dumps(value).replace(home, "<home>"))


def dump(path: Path, value: Any) -> None:
    """Write scrubbed, sorted, indented JSON."""
    v080.dump_json(path, scrub(value))


def host_check_summary(text: str) -> dict[str, Any]:
    """A host check's time, memory, GPU, counts and verdict; no process line or path."""
    lines = text.splitlines()
    assert lines, "empty host check"
    verdicts = [line for line in lines if line.startswith("verdict:")]
    assert len(verdicts) == 1, "the host check holds no single verdict line"
    memory = lines.index("== free -g")
    gpu = lines.index("== nvidia-smi")
    apps = []
    for line in lines[gpu + 2 :]:
        if line.startswith("=="):
            break
        apps.append(line)
    return {
        "utc": lines[0],
        "free_g": lines[memory + 1 : memory + 4],
        "gpu_util_and_memory": lines[gpu + 1],
        "n_gpu_compute_apps_listed": len(apps),
        "n_engine_gpu_apps": int(re.findall(r"gpu_apps=(\d+)", verdicts[0])[0]),
        "verdict": verdicts[0],
        "host_free_bool": lines[-1] == "HOST FREE",
    }


def read_host_check() -> dict[str, Any]:
    """The check made just before this command (``ETA_RXNCAT_V080_HOSTCHECK``), which passed."""
    name = os.environ.get("ETA_RXNCAT_V080_HOSTCHECK")
    assert name, "set ETA_RXNCAT_V080_HOSTCHECK to this command's host check file"
    path = Path(name)
    age = time.time() - path.stat().st_mtime
    assert 0 <= age <= HOSTCHECK_MAX_AGE_S, f"the host check is {age:.0f} s old"
    summary = host_check_summary(path.read_text(encoding="utf-8"))
    assert summary["host_free_bool"], summary
    return {**summary, "age_at_start_s": round(age, 1)}


def check_command_environment() -> dict[str, Any]:
    """The slice 14 environment assertions plus the fault handler and the xtb path."""
    assert os.environ.get("PYTHONFAULTHANDLER") == "1", "PYTHONFAULTHANDLER=1 is required"
    assert os.environ.get("ETA_RXNCAT_XTB"), "ETA_RXNCAT_XTB is required"
    return dict(scrub(v080.check_environment()))


def _nvidia(*query: str) -> str:
    return subprocess.run(
        ["nvidia-smi", *query, "--format=csv,noheader,nounits"],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    ).stdout


def parse_apps(text: str, own_pid: int) -> dict[str, Any]:
    """Peaks from ``pid, process_name, used_memory`` sample lines (MiB), own and others'."""
    own = 0
    other: dict[str, int] = {}
    engines: dict[str, dict[str, Any]] = {}
    samples = 0
    for line in text.splitlines():
        fields = [f.strip() for f in line.split(",")]
        if len(fields) < 3 or not (fields[0].isdigit() and fields[-1].isdigit()):
            continue
        samples += 1
        pid, used = int(fields[0]), int(fields[-1])
        program = fields[1].split(" ")[0]
        if pid == own_pid:
            own = max(own, used)
        else:
            other[str(pid)] = max(other.get(str(pid), 0), used)
            if ENGINE_PROCESS.search(program):
                engines[str(pid)] = {"name": Path(program).name, "peak_mib": other[str(pid)]}
    return {
        "n_app_samples": samples,
        "own_peak_bytes": own * 2**20,
        "other_compute_pids_peak_mib": other,
        "other_engine_compute_pids": engines,
    }


def _cgroup() -> dict[str, Any]:
    """The capped scope's memory limit, peak and OOM kills; empty outside a capped cgroup."""
    try:
        rel = Path("/proc/self/cgroup").read_text(encoding="ascii").strip().split("::")[1]
        base = Path("/sys/fs/cgroup") / rel.lstrip("/")
        limit = (base / "memory.max").read_text(encoding="ascii").strip()
        if limit == "max":
            return {}
        events = (base / "memory.events").read_text(encoding="ascii").split()
        return {
            "memory_max_bytes": int(limit),
            "memory_peak_bytes": int((base / "memory.peak").read_text(encoding="ascii")),
            "oom_kill": int(events[events.index("oom_kill") + 1]),
        }
    except (OSError, ValueError, IndexError):
        return {}


@contextmanager
def resource_record(samples: Path) -> Iterator[dict[str, Any]]:
    """Record free VRAM before, sampled VRAM peaks, RSS and cgroup peaks and the wall time."""
    out: dict[str, Any] = {}
    total, used, free = (
        int(v) for v in _nvidia("--query-gpu=memory.total,memory.used,memory.free").split(",")
    )
    out["vram_before_mib"] = {"total": total, "used": used, "free": free}
    apps_path = samples.with_suffix(".apps.csv")
    device_path = samples.with_suffix(".device.csv")
    assert not apps_path.exists() and not device_path.exists(), f"{samples} samples exist"
    with apps_path.open("w") as apps, device_path.open("w") as device:
        common = ["--format=csv,noheader,nounits", "-lms", "500"]
        samplers = [
            subprocess.Popen(
                ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", *common],
                stdout=apps,
            ),
            subprocess.Popen(["nvidia-smi", "--query-gpu=memory.used", *common], stdout=device),
        ]
        started = time.monotonic()
        try:
            yield out
        finally:
            out["wall_time_s"] = time.monotonic() - started
            for sampler in samplers:
                sampler.terminate()
                sampler.wait(timeout=30)
    out.update(parse_apps(apps_path.read_text(), os.getpid()))
    values = [int(v) for v in device_path.read_text().split() if v.isdigit()]
    out["device_used_peak_bytes"] = max(values, default=0) * 2**20
    out["vram_budget_bytes"] = VRAM_BUDGET_BYTES
    out["max_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    out["max_child_rss_bytes"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss * 1024
    out["cgroup"] = _cgroup()


@contextmanager
def engine_observer() -> Iterator[dict[str, Any]]:
    """Count real engine constructions and note each evaluation, refinement and saddle search.

    It wraps ``Engine.__init__``, ``Engine.evaluate``, ``refine.run_refinement`` and
    ``PRFOOptimizer.find_saddle`` and ``NoiseAwarePRFOOptimizer.find_saddle`` (the DFT level's
    search, v0.10.7 slice 14, overrides it and does not call the base's); each original runs with
    the same arguments and its result or exception is passed on. Only the outermost search call is
    recorded and flags its evaluations, so a search that reaches both wrapped methods counts once.
    Only the classes of ``ENGINE_CLASSES`` are counted, so wrappers (lazy, counting, recording) are
    not.
    """
    seen: dict[str, Any] = {
        "constructed": Counter(),
        "evaluations": [],
        "refinements": [],
        "saddle_searches": [],
        "vram_budgets": set(),
    }
    real = set(ENGINE_CLASSES.values())
    originals = (
        Engine.__init__,
        Engine.evaluate,
        refine.run_refinement,
        PRFOOptimizer.find_saddle,
        NoiseAwarePRFOOptimizer.find_saddle,
    )
    init, evaluate, run_refinement, find_saddle, noise_aware_find_saddle = originals
    context: dict[str, Any] = {"node": None, "level": None, "saddle": False}

    def counting_init(self: Engine, *args: Any, **kwargs: Any) -> None:
        init(self, *args, **kwargs)
        if type(self) in real:
            seen["constructed"][type(self).__name__] += 1

    def observed_evaluate(self: Engine, state: Any, **kwargs: Any) -> Any:
        started = time.monotonic()
        result = evaluate(self, state, **kwargs)
        if type(self) in real:
            budget = getattr(self, "vram_budget_bytes", None)
            if budget is not None:
                seen["vram_budgets"].add(budget)
            seen["evaluations"].append(
                {
                    "engine": type(self).__name__,
                    "node": context["node"],
                    "level": context["level"],
                    "in_saddle_search_bool": context["saddle"],
                    "hessian_bool": bool(kwargs.get("hessian")),
                    "hessian_method": result.hessian_method,
                    "device": result.device,
                    "device_reason": result.device_reason,
                    "wall_time_s": time.monotonic() - started,
                }
            )
        return result

    def timed_refinement(node_id: str, level: Any, store: Any, job: Any) -> Any:
        context.update(node=node_id, level=level.level_id)
        started = time.monotonic()
        try:
            return run_refinement(node_id, level, store, job)
        finally:
            seen["refinements"].append(
                {
                    "node": node_id,
                    "level": level.level_id,
                    "kind": level.kind,
                    "wall_time_s": time.monotonic() - started,
                }
            )
            context.update(node=None, level=None)

    def timed(original: Any) -> Any:
        def timed_saddle(self: PRFOOptimizer, *args: Any, **kwargs: Any) -> Any:
            if context["saddle"]:  # inside a recorded search: not a second search
                return original(self, *args, **kwargs)
            context["saddle"] = True
            started = time.monotonic()
            try:
                return original(self, *args, **kwargs)
            finally:
                seen["saddle_searches"].append(
                    {
                        "node": context["node"],
                        "level": context["level"],
                        "wall_time_s": time.monotonic() - started,
                    }
                )
                context["saddle"] = False

        return timed_saddle

    Engine.__init__ = counting_init  # type: ignore[method-assign]
    Engine.evaluate = observed_evaluate  # type: ignore[method-assign]
    refine.run_refinement = timed_refinement  # type: ignore[assignment]
    PRFOOptimizer.find_saddle = timed(find_saddle)  # type: ignore[method-assign]
    NoiseAwarePRFOOptimizer.find_saddle = timed(noise_aware_find_saddle)  # type: ignore[method-assign]
    try:
        yield seen
    finally:
        Engine.__init__ = originals[0]  # type: ignore[method-assign]
        Engine.evaluate = originals[1]  # type: ignore[method-assign]
        refine.run_refinement = originals[2]
        PRFOOptimizer.find_saddle = originals[3]  # type: ignore[method-assign]
        NoiseAwarePRFOOptimizer.find_saddle = originals[4]  # type: ignore[method-assign]


def store_path() -> Path:
    """The one store of the three commands."""
    return v080.state_dir() / "stores" / RUN_NAME / "store.sqlite"


def run_command(command: str, plan: RunPlan) -> dict[str, Any]:
    """One command on the shared store: environment, host check, run, resources, observations."""
    environment = check_command_environment()
    host = read_host_check()
    path = store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    assert path.exists() is (command != "uma"), f"command {command!r} out of order: {path}"
    rows_before = v080.row_counts(path) if path.exists() else {}
    state = v080.state_dir()
    out = v080.candidate_dir(RUN_NAME)
    dump(out / f"host_check.{command}.json", host)
    with (
        v080.scratch_cwd(f"dft_{command}"),
        resource_record(state / f"dft_{command}") as resources,
        v080.WorkerObserver() as worker,
        engine_observer() as seen,
    ):
        record = run_plan(plan, path)
    # Kept first, so a fault in what follows can be mended without another engine command.
    (state / f"dft_{command}.scheduler_run.json").write_bytes(
        canonical_json(record.model_dump(mode="json"))
    )
    observed = {**seen, "vram_budgets": sorted(seen["vram_budgets"]), "resources": resources}
    v080.dump_json(state / f"dft_{command}.observed.json", observed)
    evaluations = seen["evaluations"]
    facts = {
        "command": command,
        "environment": environment,
        "host_check": host,
        "resources": resources,
        "plan_sha256": record.plan_sha256,
        "result_projection_sha256": v080.projection_sha256(record),
        "engines_constructed": dict(seen["constructed"]),
        "engine_calls_hooked": len(evaluations),
        "engine_calls_in_tasks": sum(t.engine_calls for t in record.tasks),
        "rows_created": sum(t.rows_created for t in record.tasks),
        "row_counts_before": rows_before,
        "row_counts_after": v080.row_counts(path),
        "task_statuses": dict(sorted(Counter(t.status for t in record.tasks).items())),
        "node_statuses": {k: v.status for k, v in sorted(record.nodes.items())},
        "node_reasons": {
            k: v.reason_code for k, v in sorted(record.nodes.items()) if v.reason_code
        },
        "tasks": [t.model_dump(mode="json") for t in record.tasks],
        "evaluations": evaluations,
        "refinements": seen["refinements"],
        "saddle_searches": seen["saddle_searches"],
        "engine_vram_budgets_bytes": sorted(seen["vram_budgets"]),
        "worker": worker.report()["max_gap_s_by_budget_kind"],
        "codes": v080.code_counts(record),
    }
    dump(out / f"command.{command}.json", facts)
    return {"record": record, "facts": facts, "out": out}


def saved_run(command: str) -> SchedulerRun:
    """An earlier command's record, from the state directory."""
    path = v080.state_dir() / f"dft_{command}.scheduler_run.json"
    assert path.is_file(), f"{path} is missing: run command {command!r} first"
    return SchedulerRun.model_validate_json(path.read_bytes())


def write_run(out: Path, plan: RunPlan, record: SchedulerRun) -> None:
    """``plan.json``, ``scheduler_run.json`` and ``run_data.json``, refused if they name home."""
    with ArtifactStore(store_path()) as store:
        data = export_scheduler_run(
            record, plan, store, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET
        )
    files = {
        "plan.json": canonical_json(plan.model_dump(mode="json")),
        "scheduler_run.json": canonical_json(record.model_dump(mode="json")),
        "run_data.json": canonical_run_data_json(data),
    }
    home = str(Path.home()).encode()
    for name, content in files.items():
        raw = content if isinstance(content, bytes) else content.encode()
        assert home not in raw, f"{name} names the home directory: stop and ask"
        (out / name).write_bytes(raw)


# --- Reading the DFT result back -----------------------------------------------------------------


def _unit(record: SchedulerRun, level_id: str) -> TSUnitRecord:
    found = [u for u in record.ts_units if u.node_id == TS_NODE and u.level_id == level_id]
    assert len(found) == 1, f"{len(found)} TS units at {level_id}"
    return found[0]


def lowest_member(record: SchedulerRun) -> dict[str, Any]:
    """The lowest UMA member (the one ``only_lowest_bool`` refines) and the ensemble's size."""
    ensemble = _unit(record, UMA_LEVEL).ensemble
    assert ensemble is not None and ensemble.members, "no UMA member"
    member = pick(ensemble.members, g=lambda m: m.G_hartree, index=lambda m: m.index)
    return {
        "index": member.index,
        "source": member.source,
        "G_hartree": member.G_hartree,
        "degeneracy": member.degeneracy,
        "n_members": len(ensemble.members),
        "G_pathway_hartree": ensemble.G_pathway_hartree,
        "exclusions_by_reason": dict(sorted(Counter(e.reason for e in ensemble.excluded).items())),
        "member_G_hartree": {str(m.index): m.G_hartree for m in ensemble.members},
    }


def _sample(unit: TSUnitRecord, index: int) -> SampleKeyRecord | None:
    found = [s for s in unit.samples if s.index == index]
    return found[0] if found else None


def ts_result(record: SchedulerRun, plan: RunPlan, store: ArtifactStore) -> dict[str, Any]:
    """The DFT TS as its rows hold it, with the validator run again on its final Hessian."""
    index = lowest_member(record)["index"]
    unit = _unit(record, DFT_LEVEL)
    sample = _sample(unit, index)
    out: dict[str, Any] = {
        "refined_member_index": index,
        "refined_samples": [s.index for s in unit.samples],
        "failed_reason": None if unit.ensemble is None else unit.ensemble.failed_reason,
        "converged_bool": False,
        "search": None,
        "frequency": None,
        "validation": None,
        "hessian_methods": None,
    }
    if sample is None or sample.ts_opt_key is None:
        return out
    row = stored_row(store, "ts_opt", sample.ts_opt_key)
    assert row is not None
    out["hessian_methods"] = row.pop(refine.HESSIAN_METHODS_FIELD, None)
    if "failed_reason" in row:
        out["failed_reason"] = row["failed_reason"]
        return out
    search = TSSearchResult.model_validate(row)
    out["converged_bool"] = search.converged
    out["search"] = search.model_dump(mode="json", exclude={"history", "final_state"})
    out["final_state"] = search.final_state.model_dump(mode="json")
    frequency = (
        None
        if sample.frequency_key is None
        else stored_row(store, "frequency", sample.frequency_key)
    )
    if frequency is None or "failed_reason" in frequency:
        return out
    out["frequency"] = {
        "energy_hartree": frequency["energy_hartree"],
        "hessian_method": frequency.get("hessian_method"),
    }
    binding = next(t for t in plan.ts if t.node_id == TS_NODE).templates[0]
    validation = validate_transition_state(
        search.final_state,
        frequency["hessian_hartree_per_bohr2"],
        forming_bonds=sorted((min(i, j), max(i, j)) for i, j in binding.forming_bonds),
        options=TSValidationOptions(),
        analysis=ThermoAnalysisOptions(),
    )
    out["validation"] = validation.model_dump(mode="json")
    return out


def reactant_rows(record: SchedulerRun, store: ArtifactStore) -> dict[str, Any]:
    """Each reactant's DFT frequency rows (energy, Hessian method) and its free energy."""
    out: dict[str, Any] = {}
    for node_id in REACTANTS:
        keys = [
            key
            for unit in record.species_units
            if unit.node_id == node_id and unit.level_id == DFT_LEVEL
            for key in unit.stage_keys.get("frequency", [])
        ]
        rows = []
        for key in keys:
            row = stored_row(store, "frequency", key)
            assert row is not None
            rows.append(
                {
                    "energy_hartree": row.get("energy_hartree"),
                    "hessian_method": row.get("hessian_method"),
                    "failed_reason": row.get("failed_reason"),
                }
            )
        out[node_id] = {
            "G_hartree": record.nodes[node_id].g_hartree_by_level.get(DFT_LEVEL),
            "frequency_rows": rows,
        }
    return out


# --- G9: gates -----------------------------------------------------------------------------------


def judge_g9(
    ts: Mapping[str, Any],
    reactants: Mapping[str, Any],
    facts: Mapping[str, Any],
) -> dict[str, Any]:
    """The gated items of G9 that the DFT command decides (the all-hit rerun is judged apart).

    Args:
        ts: :func:`ts_result`.
        reactants: :func:`reactant_rows`.
        facts: The DFT command's facts.

    Returns:
        ``{"items": {name: {"passed_bool", "evidence"}}, "status": "pass" | "fail"}``.
    """
    items: dict[str, dict[str, Any]] = {}

    def item(name: str, passed: bool, evidence: Any) -> None:
        items[name] = {"passed_bool": bool(passed), "evidence": evidence}

    validation = ts["validation"] or {}
    search = ts["search"] or {}
    item(
        "ts_converged",
        ts["converged_bool"] is True and ts["failed_reason"] is None,
        {"failed_reason": ts["failed_reason"], "n_steps": search.get("n_steps")},
    )
    item(
        "exactly_one_imaginary_mode",
        validation.get("n_imaginary") == 1 and validation.get("mode_count_passed_bool") is True,
        {
            "n_imaginary": validation.get("n_imaginary"),
            "imaginary_frequency_cm1": validation.get("imaginary_frequency_cm1"),
        },
    )
    overlap = validation.get("forming_stretch_overlap")
    threshold = (validation.get("options") or {}).get("min_forming_stretch_overlap")
    core = {
        "mode_count": validation.get("mode_count_passed_bool") is True,
        "active_core": validation.get("active_core_passed_bool") is True,
        "forming_overlap": overlap is not None and threshold is not None and overlap >= threshold,
        "forming_in_phase": validation.get("forming_bonds_in_phase_bool") is True,
    }
    item(
        "ts_identity_core",
        all(core.values()),
        {
            "checks": core,
            "active_core_ke_fraction": validation.get("active_core_ke_fraction"),
            "forming_stretch_overlap": overlap,
            "threshold": threshold,
            "identity_passed_bool_reported": validation.get("identity_passed_bool"),
        },
    )
    dft = [e for e in facts["evaluations"] if e["engine"] == DFT_ENGINE]
    fallbacks = Counter(
        e["device_reason"] for e in dft if e["device_reason"] in CPU_FALLBACK_REASONS
    )
    resources = facts["resources"]
    peak = resources["own_peak_bytes"]
    item(
        "vram_within_budget_or_recorded_cpu_fallback",
        bool(dft)
        and (0 < peak <= VRAM_BUDGET_BYTES or bool(fallbacks))
        and all(e["device"] == "cuda" or e["device_reason"] for e in dft),
        {
            "own_peak_bytes": peak,
            "budget_bytes": VRAM_BUDGET_BYTES,
            "engine_budgets_bytes": facts["engine_vram_budgets_bytes"],
            "devices": dict(Counter(f"{e['device']}:{e['device_reason']}" for e in dft)),
            "cpu_fallbacks": dict(fallbacks),
        },
    )
    methods = ts["hessian_methods"]
    hessians = [e for e in dft if e["hessian_bool"]]
    species_methods = [
        row["hessian_method"] for r in reactants.values() for row in r["frequency_rows"]
    ]
    frequency = ts["frequency"] or {}
    item(
        "hessian_method_recorded_per_call",
        methods is not None
        and len(methods) == search.get("n_hessian_calls")
        and all(m in ("analytic", "finite_difference") for m in methods)
        and bool(frequency.get("hessian_method"))
        and bool(species_methods)
        and all(species_methods)
        and bool(hessians)
        and all(e["hessian_method"] for e in hessians),
        {
            "ts_opt_hessian_methods": methods,
            "ts_opt_n_hessian_calls": search.get("n_hessian_calls"),
            "ts_frequency": frequency.get("hessian_method"),
            "reactant_frequencies": species_methods,
            "every_hessian_evaluation": [e["hessian_method"] for e in hessians],
        },
    )
    host = facts["host_check"]
    others = resources["other_engine_compute_pids"]
    item(
        "one_dft_hessian_job_on_host",
        host["host_free_bool"] and host["n_engine_gpu_apps"] == 0 and not others,
        {
            "host_check_verdict": host["verdict"],
            "other_engine_compute_pids_during_run": others,
            "all_other_compute_pids_peak_mib": resources["other_compute_pids_peak_mib"],
        },
    )
    status = "pass" if all(i["passed_bool"] for i in items.values()) else "fail"
    return {"status": status, "items": items}


def judge_all_hit(facts: Mapping[str, Any], projection_equal: bool) -> dict[str, Any]:
    """The rerun: 0 rows, 0 engine calls, 0 engines constructed, the same projection."""
    evidence = {
        "rows_created": facts["rows_created"],
        "store_rows_unchanged_bool": facts["row_counts_before"] == facts["row_counts_after"],
        "engine_calls_hooked": facts["engine_calls_hooked"],
        "engine_calls_in_tasks": facts["engine_calls_in_tasks"],
        "engines_constructed": facts["engines_constructed"],
        "task_statuses": facts["task_statuses"],
        "projection_byte_equal_bool": projection_equal,
    }
    passed = (
        facts["rows_created"] == 0
        and evidence["store_rows_unchanged_bool"]
        and facts["engine_calls_hooked"] == 0
        and facts["engine_calls_in_tasks"] == 0
        and sum(facts["engines_constructed"].values()) == 0
        and set(facts["task_statuses"]) == {"cached"}
        and projection_equal
    )
    return {"passed_bool": passed, "evidence": evidence}


def uma_all_cached(facts: Mapping[str, Any]) -> dict[str, Any]:
    """Command 2's UMA side (R36, R47): every UMA task a hit and no UMA engine built."""
    tasks = [t for t in facts["tasks"] if t["level_id"] == UMA_LEVEL]
    evidence = {
        "n_uma_tasks": len(tasks),
        "n_not_cached": sum(1 for t in tasks if t["status"] != "cached"),
        "engine_calls": sum(t["engine_calls"] for t in tasks),
        "rows_created": sum(t["rows_created"] for t in tasks),
        "uma_engines_constructed": facts["engines_constructed"].get(UMA_ENGINE, 0),
    }
    passed = bool(tasks) and not any(v for k, v in evidence.items() if k != "n_uma_tasks")
    return {"passed_bool": passed, "evidence": evidence}


def step_walls(facts: Mapping[str, Any]) -> dict[str, Any]:
    """Each PM4 step's wall in the DFT command and whether it is over 3 x PM4's.

    A command that refined ``TS_NODE`` with no recorded search for it has no ``prfo`` wall: that is
    a missing measurement and fails the step (``missing_bool``), never a pass.
    """
    refinements = {r["node"]: r["wall_time_s"] for r in facts["refinements"]}
    searches = [s for s in facts["saddle_searches"] if s["node"] == TS_NODE]
    final = [
        e["wall_time_s"]
        for e in facts["evaluations"]
        if e["node"] == TS_NODE and e["hessian_bool"] and not e["in_saddle_search_bool"]
    ]
    walls: dict[str, float | None] = {
        "prfo": sum(s["wall_time_s"] for s in searches) if searches else None,
        "ts_frequency": sum(final) if final else None,
        **{f"{n}_opt_freq": refinements.get(n) for n in REACTANTS},
    }
    out: dict[str, Any] = {}
    for step, limit in PM4["step_wall_s"].items():
        wall = walls[step]
        missing = step == "prfo" and wall is None and TS_NODE in refinements
        out[step] = {
            "wall_time_s": wall,
            "pm4_wall_time_s": limit,
            "limit_s": WALL_FACTOR * limit,
            "missing_bool": missing,
            "over_limit_bool": missing or (wall is not None and wall > WALL_FACTOR * limit),
        }
    return out


# --- Reported values (never gated) ----------------------------------------------------------------


def report_values(
    record: SchedulerRun,
    plan: RunPlan,
    ts: Mapping[str, Any],
    reactants: Mapping[str, Any],
    facts: Mapping[str, Any],
) -> dict[str, Any]:
    """G9's reported items: barriers against Liu and the window, |dE| and the ensemble cost.

    The barrier is eta's: the refined member's free energy (degeneracy 1) minus the reactants'
    ensemble free energies, at the plan's 1 M standard state; the 1 atm value removes the
    standard-state shift (``delta_n`` = -1).
    """
    fixture = load_ts_fixture(plans.TS1A_N_YAML)
    literature = fixture.literature
    config = plan.graph.thermo
    g_ts = record.nodes[TS_NODE].g_hartree_by_level.get(DFT_LEVEL)
    g_reactants = [reactants[n]["G_hartree"] for n in REACTANTS]
    delta_n = 1 - len(REACTANTS)
    barrier: dict[str, Any] = {"dG_dagger_1M_kcal_mol": None, "dG_dagger_1atm_kcal_mol": None}
    if g_ts is not None and None not in g_reactants:
        one_molar = (g_ts - sum(g_reactants)) * HARTREE_KCAL_MOL
        barrier = {
            "dG_dagger_1M_kcal_mol": one_molar,
            "dG_dagger_1atm_kcal_mol": one_molar - delta_n * standard_state_shift_kcal_mol(config),
        }
    low, high = fixture.window_dG_dagger_1M_kcal_mol
    value = barrier["dG_dagger_1M_kcal_mol"]
    energies: dict[str, float | None] = {
        TS_NODE: None if ts["frequency"] is None else ts["frequency"]["energy_hartree"]
    }
    for node_id in REACTANTS:
        found = [
            r["energy_hartree"]
            for r in reactants[node_id]["frequency_rows"]
            if r["energy_hartree"] is not None
        ]
        energies[node_id] = min(found) if found else None
    abs_de = {}
    for node_id, energy in energies.items():
        liu = literature["structures"][node_id]["E_hartree"]
        delta = None if energy is None else abs(energy - liu)
        abs_de[node_id] = {
            "energy_hartree": energy,
            "liu_energy_hartree": liu,
            "abs_dE_hartree": delta,
            "abs_dE_kcal_mol": None if delta is None else delta * HARTREE_KCAL_MOL,
        }
    member = lowest_member(record)
    refined = {r["node"]: r["wall_time_s"] for r in facts["refinements"]}
    reactant_s = sum(refined.get(n, 0.0) for n in REACTANTS)
    per_member = refined.get(TS_NODE)
    vs_liu = {
        key: None if barrier[key] is None else barrier[key] - literature[key] for key in barrier
    }
    return {
        "gated": False,
        "temperature_k": config.temperature_k,
        "entropy_model": config.entropy_model,
        "free_energy_citation": "Grimme, Chem. Eur. J. 2012, 18, 9955, "
        "DOI 10.1002/chem.201200497 (quasi-RRHO)",
        "reference_citation": literature["source"],
        "barrier": barrier,
        "liu_barrier": {k: literature[k] for k in barrier},
        "barrier_minus_liu_kcal_mol": vs_liu,
        "window_dG_dagger_1M_kcal_mol": [low, high],
        "inside_window_bool": None if value is None else low <= value <= high,
        "abs_dE_vs_liu": abs_de,
        "g_hartree_by_level": {k: v.g_hartree_by_level for k, v in sorted(record.nodes.items())},
        "lowest_uma_member": member,
        "pm4": PM4,
        "same_member_index_as_pm4_bool": member["index"] == 0,
        "projected_ensemble_cost": {
            "n_uma_members": member["n_members"],
            "measured_ts_refine_s_per_member": per_member,
            "measured_reactants_s": reactant_s,
            "projected_total_s": None
            if per_member is None
            else member["n_members"] * per_member + reactant_s,
            "assumption": "every UMA member costs what the lowest member cost; one DFT job at a "
            "time; reactants once",
        },
    }


def xyz_text(state: Mapping[str, Any], comment: str) -> str:
    """An XYZ block of a stored state."""
    rows = [
        f"{s} {x:.8f} {y:.8f} {z:.8f}"
        for s, (x, y, z) in zip(state["symbols"], state["coordinates"], strict=True)
    ]
    return "\n".join([str(len(rows)), comment, *rows]) + "\n"


def readme_text(commands: Sequence[str]) -> str:
    """The candidate directory's README: contents and citations (R49)."""
    return f"""# Candidate: DFT TS refinement of TS1a_n (v0.8.0 slice 15, OPR.0.8.0.15)

Unverified output awaiting review; not a fixture. Commands: {", ".join(commands)}.
Level: M06-2X/6-31G(d), Cartesian d, density fitting; TS start: the lowest UMA ensemble member.

- `report.json`: reported values (ΔG‡ at 1 M and 1 atm, the window, |ΔE| against Liu, the
  projected ensemble cost). Nothing in it is gated.
- `gates.json`: the G9 gated items.
- `command.*.json`, `host_check.*.json`: each command's host check, wall time, RSS and VRAM peaks,
  engine constructions and calls.
- `plan.json`, `scheduler_run.json`, `run_data.json`: the full plan's run (the DFT command).
- `ts1a_n.m062x.xyz`: the refined transition state.

Free energies, and so every ΔG‡ here, use the quasi-RRHO treatment of Grimme, Chem. Eur. J.
2012, 18, 9955, DOI 10.1002/chem.201200497.

References:

- Structures, window, reference energies and barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem.
  Soc. 2013, 135, 15642, DOI 10.1021/ja408437u (Supporting Information).
- M06-2X: Zhao, Truhlar, Theor. Chem. Acc. 2008, 120, 215, DOI 10.1007/s00214-007-0310-x.
- 6-31G(d): Hehre, Ditchfield, Pople, J. Chem. Phys. 1972, 56, 2257, DOI 10.1063/1.1677527;
  Hariharan, Pople, Theor. Chim. Acta 1973, 28, 213, DOI 10.1007/bf00533485.
- Density fitting basis: Weigend, Phys. Chem. Chem. Phys. 2006, 8, 1057, DOI 10.1039/b515623h.
- UMA: Wood et al., Adv. Neural Inf. Process. Syst. 2025, 38, 143528, DOI 10.52202/085713-4310.
- PySCF: Sun et al., J. Chem. Phys. 2020, 153, 024109, DOI 10.1063/5.0006074. GPU4PySCF: Li et al.,
  arXiv:2407.09700; Wu et al., arXiv:2404.09452.
"""


def projection_equal(a: SchedulerRun, b: SchedulerRun) -> bool:
    """Whether two runs' canonical projections are byte-equal."""
    return canonical_json(result_projection(a)) == canonical_json(result_projection(b))
