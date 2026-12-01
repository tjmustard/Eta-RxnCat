r"""Derive docs/prd/v0.8.0/ACCEPTANCE_RESULT.json from the v0.8.0 candidate files (slice 16).

Usage::

    uv run python tests/e2e/acceptance_record_v080.py <candidates_root> <out.json>

``<candidates_root>`` is ``tests/candidate_outputs/v0.8.0``: this release's own candidates, which
slice 16 alone reads (mission G14). Every value is read from a file below it and each block names
its source files; ``inputs`` holds their sha256. Nothing is typed by hand. It fails closed
(``RecordError``): a missing file, a gate that is not ``pass``, or two files that disagree. Suite
counts and skips are the slice 17 verdict's, not this record's.

Gated: G9 (the DFT TS refinement), G10 (orchestrated Tier 4 against the promoted v0.6.0 files)
and G11 (the HF-13 cure). Reported, never gated: the barrier against Liu 2013 and the window, the
HF-13 stall rate, time lost and largest gap, and the stall count of every run (mission R57).

Structures, window and reference barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013,
135, 15642, DOI 10.1021/ja408437u. Every free energy, and so every dG-dagger and ddG-dagger, is
quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import hashlib
import json
import math
import sys
from collections import Counter
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from v070 import STALL_REASONS, TIMEOUT_REASONS

from eta_rxncat.core import SchedulerRun
from eta_rxncat.engines import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator.scheduler import canonical_json, result_projection

CANDIDATE_PATH = "tests/candidate_outputs/v0.8.0"
"""How a source file is named in the record: this prefix and its path below the root."""

STALL_CODES = (*TIMEOUT_REASONS, *STALL_REASONS)
"""Mission R57: the old timeout codes and the v0.8.0 watchdog's codes."""

T4_RUNS = ("t4_unmapped.xtb", "t4_pruned.xtb", "t4_unmapped.uma", "t4_pruned.uma")
KILL_RUNS = ("kill_resume_mid_job.xtb", "kill_resume.xtb")
HF13_RUNS = tuple(f"hf13_{n:02d}.uma" for n in range(1, 14))
DFT_RUN = "dft_ts1a_n"
RUNS = (*T4_RUNS, *KILL_RUNS, *HF13_RUNS, DFT_RUN)
"""Every v0.8.0 E2E scheduler run."""

NOT_BUNDLED = ("exo_start.xtb", "exo_start.uma")
"""One graft relaxation each, no scheduler run, so no run data to bundle or count."""

REVIEW = "review"
"""The bundle's directory below the candidate root."""

G9_ITEMS = (
    "ts_converged",
    "exactly_one_imaginary_mode",
    "ts_identity_core",
    "vram_within_budget_or_recorded_cpu_fallback",
    "hessian_method_recorded_per_call",
    "one_dft_hessian_job_on_host",
    "uma_all_cache_hits",
    "all_hit_rerun",
)

CITATIONS = {
    "reference_structures_window_barriers": "Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. "
    "2013, 135, 15642, DOI 10.1021/ja408437u",
    "free_energies_quasi_rrho": "Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497",
    "m06_2x": "Zhao, Truhlar, Theor. Chem. Acc. 2008, 120, 215, DOI 10.1007/s00214-007-0310-x",
    "basis_6_31g_d": "Hehre, Ditchfield, Pople, J. Chem. Phys. 1972, 56, 2257, DOI "
    "10.1063/1.1677527; Hariharan, Pople, Theor. Chim. Acta 1973, 28, 213, DOI "
    "10.1007/bf00533485",
    "density_fitting_basis": "Weigend, Phys. Chem. Chem. Phys. 2006, 8, 1057, DOI 10.1039/b515623h",
    "gfn2_xtb": "Bannwarth, Ehlert, Grimme, J. Chem. Theory Comput. 2019, 15, 1652, DOI "
    "10.1021/acs.jctc.8b01176",
    "uma": "Wood et al., Adv. Neural Inf. Process. Syst. 2025, 38, 143528, DOI "
    "10.52202/085713-4310",
}
"""The papers behind the numbers the record and the bundle's index show (R49, R67)."""


class RecordError(ValueError):
    """An input is missing, a gate failed, or two sources disagree."""


class Candidates:
    """The candidate files below one root, each read once and its sha256 kept."""

    def __init__(self, root: Path) -> None:
        """Hold no file yet.

        Raises:
            RecordError: ``root`` is not a directory.
        """
        if not root.is_dir():
            raise RecordError(f"no candidate root {root.name}")
        self.root = root
        self.inputs: dict[str, str] = {}

    def name(self, relative: str) -> str:
        """How the record names a source file."""
        return f"{CANDIDATE_PATH}/{relative}"

    def bytes(self, relative: str) -> bytes:
        """The file's bytes.

        Raises:
            RecordError: The file is missing.
        """
        path = self.root / relative
        if not path.is_file():
            raise RecordError(f"missing candidate file {relative}")
        raw = path.read_bytes()
        self.inputs[self.name(relative)] = hashlib.sha256(raw).hexdigest()
        return raw

    def json(self, relative: str) -> Any:
        """The file parsed as JSON.

        Raises:
            RecordError: Missing or not JSON.
        """
        try:
            return json.loads(self.bytes(relative))
        except json.JSONDecodeError as exc:
            raise RecordError(f"{relative} is not JSON") from exc

    def run(self, run: str) -> SchedulerRun:
        """The run's ``scheduler_run.json``.

        Raises:
            RecordError: Missing or not a ``SchedulerRun``.
        """
        relative = f"{run}/scheduler_run.json"
        try:
            return SchedulerRun.model_validate_json(self.bytes(relative))
        except ValueError as exc:
            raise RecordError(f"{relative} is not a scheduler run") from exc


def projection_sha256(record: SchedulerRun) -> str:
    """sha256 of the canonical ``result_projection`` (as slice 14 wrote it)."""
    return hashlib.sha256(canonical_json(result_projection(record))).hexdigest()


def run_stalls(record: SchedulerRun) -> Counter[str]:
    """Every timeout and stall code the record names (mission R57).

    Counted: each ensemble exclusion of a transition-state unit; each fallback attempt, taken
    from the node results and the units together and counted once per (node, template, code); and
    each species optimization the watchdog stopped (``geometry_opt`` stall records, which have
    neither an exclusion nor an attempt).
    """
    found: Counter[str] = Counter()
    for unit in record.ts_units:
        if unit.ensemble is not None:
            found.update(e.reason for e in unit.ensemble.excluded if e.reason in STALL_CODES)
    attempts = {
        (node_id, a.template_id, a.reason)
        for node_id, node in record.nodes.items()
        if node.fallback is not None
        for a in node.fallback.attempts
    }
    attempts |= {
        (u.node_id, a.template_id, a.reason) for u in record.ts_units for a in u.fallback.attempts
    }
    found.update(reason for _, _, reason in attempts if reason in STALL_CODES)
    found.update(
        s.code for s in record.stalls if s.stage_kind == "geometry_opt" and s.code in STALL_CODES
    )
    return found


def stall_block(records: Mapping[str, SchedulerRun]) -> dict[str, Any]:
    """``stall_count`` over ``records``, by code and by run."""
    by_run = {name: run_stalls(record) for name, record in sorted(records.items())}
    total: Counter[str] = Counter()
    for found in by_run.values():
        total.update(found)
    return {
        "stall_count": sum(total.values()),
        "by_code": {code: total[code] for code in STALL_CODES},
        "by_run": {name: dict(sorted(found.items())) for name, found in by_run.items() if found},
        "n_runs_counted": len(by_run),
    }


def energy_level(plan: Mapping[str, Any]) -> str:
    """The level the plan's energies, and so the ddG-dagger gap, are read at."""
    if plan.get("energy_level_id"):
        return str(plan["energy_level_id"])
    if plan.get("refine_levels"):
        return str(plan["refine_levels"][-1]["level_id"])
    return str(plan["opt_level_ids"][-1])


def _require_pass(what: str, status: object) -> None:
    if status != "pass":
        raise RecordError(f"{what}: status is {status!r}, not 'pass'")


def g9_block(files: Candidates) -> dict[str, Any]:
    """G9: every gated item of the DFT run, and the reported values.

    Raises:
        RecordError: A gate is missing or failed, or the report disagrees with the record.
    """
    gates = files.json(f"{DFT_RUN}/gates.json")
    report = files.json(f"{DFT_RUN}/report.json")
    plan = files.json(f"{DFT_RUN}/plan.json")
    record = files.run(DFT_RUN)
    _require_pass("G9", gates.get("status"))
    items = gates.get("items", {})
    if set(items) != set(G9_ITEMS):
        raise RecordError(f"G9 items differ: {sorted(set(items) ^ set(G9_ITEMS))}")
    failed = sorted(name for name, item in items.items() if item.get("passed_bool") is not True)
    if failed:
        raise RecordError(f"G9 items not passed: {failed}")
    level = energy_level(plan)
    stored = {k: v.g_hartree_by_level for k, v in record.nodes.items()}
    if report["g_hartree_by_level"] != stored:
        raise RecordError("G9: the report's free energies are not the record's")
    ts = stored["TS1a_n"][level]
    reactants = [stored[node][level] for node in sorted(report["reactants"])]
    barrier = (ts - math.fsum(reactants)) * HARTREE_KCAL_MOL
    value = report["barrier"]["dG_dagger_1M_kcal_mol"]
    if value is None or not math.isclose(barrier, value, abs_tol=1e-6):
        raise RecordError(f"G9: dG-dagger {value!r} differs from the record's {barrier!r}")
    low, high = report["window_dG_dagger_1M_kcal_mol"]
    if report["inside_window_bool"] is not (low <= value <= high):
        raise RecordError("G9: the window verdict disagrees with its own numbers")
    return {
        "gated": {
            "status": gates["status"],
            "items": items,
            "source": files.name(f"{DFT_RUN}/gates.json"),
        },
        "reported": {
            **{
                key: report[key]
                for key in (
                    "temperature_k",
                    "entropy_model",
                    "barrier",
                    "liu_barrier",
                    "barrier_minus_liu_kcal_mol",
                    "window_dG_dagger_1M_kcal_mol",
                    "inside_window_bool",
                    "abs_dE_vs_liu",
                    "lowest_uma_member",
                    "pm4",
                    "same_member_index_as_pm4_bool",
                    "projected_ensemble_cost",
                    "free_energy_citation",
                    "reference_citation",
                )
            },
            "step_walls_vs_pm4": gates.get("step_walls_vs_pm4"),
            "source": files.name(f"{DFT_RUN}/report.json"),
        },
    }


def g10_block(files: Candidates) -> dict[str, Any]:
    """G10: each Tier 4 run's comparison with its promoted v0.6.0 file.

    Raises:
        RecordError: A run failed, or its proof is not of its record.
    """
    runs = {}
    for name in T4_RUNS:
        proof = files.json(f"{name}/proof.json")
        record = files.run(name)
        if proof.get("result_projection_sha256") != projection_sha256(record):
            raise RecordError(f"G10 {name}: proof.json is not of this scheduler run")
        g10 = proof.get("g10") or {}
        _require_pass(f"G10 {name}", g10.get("status"))
        if g10.get("mismatches"):
            raise RecordError(f"G10 {name}: mismatches {g10['mismatches']}")
        runs[name] = {**g10, "source": files.name(f"{name}/proof.json")}
    return {"status": "pass", "runs": runs}


def g11_block(files: Candidates) -> dict[str, Any]:
    """G11: the 13 HF-13 commands under the cure, and the reported rate, time lost and gaps.

    A command counts as completed when it wrote its run record; each proof must be of that
    record and agree with it on the stalls.

    Raises:
        RecordError: A command is missing or failed, or its files disagree.
    """
    runs: dict[str, Any] = {}
    for name in HF13_RUNS:
        proof = files.json(f"{name}/proof.json")
        record = files.run(name)
        verdict = proof.get("hf13") or {}
        _require_pass(f"G11 {name}", verdict.get("status"))
        if proof.get("result_projection_sha256") != projection_sha256(record):
            raise RecordError(f"G11 {name}: proof.json is not of this scheduler run")
        if verdict["n_stalls"] != len(record.stalls):
            raise RecordError(
                f"G11 {name}: {verdict['n_stalls']} stalls in the proof, "
                f"{len(record.stalls)} in the record"
            )
        lost = math.fsum(s.wall_time_s or 0.0 for s in record.stalls)
        if not math.isclose(lost, verdict["time_lost_to_stalls_s"], abs_tol=1e-6):
            raise RecordError(f"G11 {name}: time lost differs between proof and record")
        runs[name] = {
            "status": verdict["status"],
            "n_stalls": verdict["n_stalls"],
            "time_lost_to_stalls_s": verdict["time_lost_to_stalls_s"],
            "max_completed_gap_s_by_budget_kind": verdict["max_think_gap_s_harness_measured"],
            "samples": verdict["samples"],
            "stalls": [
                {
                    k: s.get(k)
                    for k in ("sample_index", "code", "budget_kind", "budget_s", "last_gap_s")
                }
                for s in verdict["stalls"]
            ],
            "wall_time_s": proof.get("wall_time_s"),
            "source": files.name(f"{name}/proof.json"),
        }
    n_stalls = sum(r["n_stalls"] for r in runs.values())
    drawn = sum(s["n_drawn"] for r in runs.values() for s in r["samples"].values())
    with_stall = sum(1 for r in runs.values() if r["n_stalls"])
    gaps: dict[str, float] = {}
    for run in runs.values():
        for kind, gap in run["max_completed_gap_s_by_budget_kind"].items():
            gaps[kind] = max(gap, gaps.get(kind, 0.0))
    return {
        "status": "pass",
        "reported": {
            "n_commands": len(runs),
            "n_commands_completed": len(runs),
            "n_runs_with_a_stall": with_stall,
            "stall_rate_per_run": with_stall / len(runs),
            "n_stalls": n_stalls,
            "n_samples_drawn": drawn,
            "stall_rate_per_sample": n_stalls / drawn if drawn else None,
            "time_lost_to_stalls_s": math.fsum(r["time_lost_to_stalls_s"] for r in runs.values()),
            "max_completed_gap_s_by_budget_kind": gaps,
            "max_killed_gap_s": max(
                (s["last_gap_s"] for r in runs.values() for s in r["stalls"]), default=None
            ),
            "gap_source": "harness WorkerObserver, not a product record",
        },
        "runs": runs,
    }


def bundle_block(files: Candidates) -> dict[str, Any]:
    """The committed bundle: its root manifest's sha256, every listed file verified.

    Raises:
        RecordError: No bundle, a listed file that differs, or a run without a sub-bundle.
    """
    relative = f"{REVIEW}/MANIFEST.sha256"
    manifest = files.bytes(relative)
    lines = manifest.decode("utf-8").splitlines()
    listed = {name: digest for digest, name in (line.split("  ", 1) for line in lines)}
    total = len(manifest)
    for name, digest in listed.items():
        path = files.root / REVIEW / name
        if not path.is_file():
            raise RecordError(f"bundle file {name} is missing")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RecordError(f"bundle file {name} differs from the manifest")
        total += len(raw)
    missing = [run for run in RUNS if f"{run}/run_data.json" not in listed]
    if missing:
        raise RecordError(f"runs not in the bundle: {missing}")
    for run in RUNS:
        if files.bytes(f"{run}/run_data.json") != files.bytes(f"{REVIEW}/{run}/run_data.json"):
            raise RecordError(f"{run}: the bundled run data differs from the run's")
    return {
        "path": f"{CANDIDATE_PATH}/{REVIEW}/",
        "root_manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "files_listed": len(listed),
        "sub_bundles": len(RUNS),
        "total_bytes": total,
        "source": files.name(relative),
    }


def build_record(root: Path) -> dict[str, Any]:
    """The whole record from the candidate root.

    Raises:
        RecordError: A missing, failing or disagreeing input.
    """
    files = Candidates(root)
    try:
        record: dict[str, Any] = {
            "version": "0.8.0",
            "derived_by": "tests/e2e/acceptance_record_v080.py",
            "citations": CITATIONS,
            "g9": g9_block(files),
            "g10": g10_block(files),
            "g11": g11_block(files),
            "stalls": {
                **stall_block({run: files.run(run) for run in RUNS}),
                "sources": [files.name(f"{run}/scheduler_run.json") for run in RUNS],
                "not_counted": list(NOT_BUNDLED),
            },
            "bundle": bundle_block(files),
        }
    except (KeyError, TypeError, IndexError) as exc:
        raise RecordError(f"a candidate file lacks {exc}") from exc
    record["inputs"] = dict(sorted(files.inputs.items()))
    return record


def main(argv: list[str]) -> int:
    """Write the record; return 0, 1 on a refused record, or 2 on a usage error."""
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        record = build_record(Path(argv[0]))
    except RecordError as exc:
        print(f"error: RecordError: {exc}", file=sys.stderr)
        return 1
    target = Path(argv[1])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {target.name}; stall_count {record['stalls']['stall_count']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
