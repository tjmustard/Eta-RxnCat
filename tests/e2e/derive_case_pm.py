"""Derive a case's ``PM.json`` from the precompute ``result.json`` files (v0.10.1 slice 04, R10).

Usage::

    python3 tests/e2e/derive_case_pm.py CASE_ID RESULT_JSON... --out PM.json

Each ``RESULT_JSON`` is ``<job>/part<N>/result.json``; its ``<job>/MANIFEST.json`` gives the case id
and the eta commit that ran. Every source's sha256 is recorded, and home paths are written as
``<home>``. Standard library only; no engine is run.

Index convention: the runner labels atoms 1-based (``N8-H14``); this record writes the case's
SI 0-based indices (``N7-H13``).

Gated values (mission T11): per comparison, ``basis`` is the PM1 projection at the SI geometries and
the full-pipeline value from the PM2/PM2b optimisations, and the window is
``[min - 1.5, max + 1.5]`` kcal/mol rounded outward to 0.1.
"""

import argparse
import hashlib
import json
import math
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

HARTREE_KCAL_MOL = 627.5094740631
"""One Hartree in kcal/mol, equal to ``eta_rxncat.engines.units.HARTREE_KCAL_MOL``."""

ETA_SHA_PREFIX = "e946532"
"""The eta commit the precompute ran (mission §5 Measurements)."""

MARGIN_KCAL_MOL = 1.5
"""The window margin of mission T11."""

PM1_LEVEL = "uma"
STRUCTURES = ("A-1", "TS-1-major", "TS-1-minor", "B-1")
_LABEL = re.compile(r"^([A-Z][a-z]?)(\d+)-([A-Z][a-z]?)(\d+)$")


def si_label(label: str) -> str:
    """A 1-based runner pair label such as ``N8-H14`` as SI 0-based ``N7-H13``."""
    found = _LABEL.match(label)
    if found is None:
        raise ValueError(f"not an atom-pair label: {label!r}")
    first, i, second, j = found.groups()
    return f"{first}{int(i) - 1}-{second}{int(j) - 1}"


def _distances(values: dict[str, Any]) -> dict[str, float]:
    """The numeric entries of a runner distance map, re-labelled SI 0-based."""
    return {si_label(k): v for k, v in values.items() if isinstance(v, int | float)}


def window(values: Sequence[float]) -> list[float]:
    """Mission T11: ``[min - 1.5, max + 1.5]`` rounded outward to 0.1 kcal/mol."""
    low = math.floor((min(values) - MARGIN_KCAL_MOL) * 10.0) / 10.0
    high = math.ceil((max(values) + MARGIN_KCAL_MOL) * 10.0) / 10.0
    return [round(low, 1), round(high, 1)]


def _kcal(hartree: float) -> float:
    return round(hartree * HARTREE_KCAL_MOL, 4)


def read_sources(case_id: str, paths: Sequence[Path]) -> tuple[list[dict[str, Any]], str]:
    """Load every result file with its manifest.

    Returns:
        The sources, sorted by (job id, part), and the one eta commit they ran.

    Raises:
        ValueError: Another case, another eta commit or a job given twice.
    """
    home = str(Path.home())
    sources: list[dict[str, Any]] = []
    commits: set[str] = set()
    for path in paths:
        data = path.read_bytes()
        result = json.loads(data)
        manifest = json.loads((path.parent.parent / "MANIFEST.json").read_bytes())
        if manifest["case"] != case_id:
            raise ValueError(f"{result['job_id']}: case {manifest['case']!r}, not {case_id!r}")
        commits.add(manifest["eta_git_sha"])
        sources.append(
            {
                "job_id": result["job_id"],
                "part": result["part"],
                "task": result["task"],
                "path": str(path).replace(home, "<home>"),
                "sha256": hashlib.sha256(data).hexdigest(),
                "result": result,
            }
        )
    if len(commits) != 1 or not next(iter(commits), "").startswith(ETA_SHA_PREFIX):
        raise ValueError(f"the results do not come from eta {ETA_SHA_PREFIX}: {sorted(commits)}")
    sources.sort(key=lambda s: (s["job_id"], s["part"]))
    if len({(s["job_id"], s["part"]) for s in sources}) != len(sources):
        raise ValueError("a job part is given twice")
    return sources, commits.pop()


def _level(job_id: str) -> str:
    return "gfn2" if "-gfn2-" in job_id else "uma"


def _frequency_record(block: dict[str, Any]) -> dict[str, Any]:
    keys = ("G_qrrho_1M_hartree", "G_rrho_1M_hartree", "E_hartree", "n_below_minus50_cm1")
    record = {k: block[k] for k in keys}
    record["lowest_cm1"] = block["lowest_cm1"][0]
    record["max_force_hartree_per_bohr"] = block["max_force"]
    return record


def _single_point(source: dict[str, Any]) -> dict[str, Any]:
    """PM1: energies and frequencies at the SI geometry."""
    return {
        name: _frequency_record(block["mult1"])
        for name, block in source["result"]["structures"].items()
    }


def _search(source: dict[str, Any]) -> dict[str, Any]:
    """PM2/PM2b: one optimisation or P-RFO part."""
    ((name, block),) = source["result"]["structures"].items()
    record: dict[str, Any] = {
        "structure": name,
        "outcome": block["outcome"],
        "search_wall_s": block["search_wall_s"],
        "part_wall_s": source["result"]["wall_s"],
        "peak_vram_bytes": source["result"]["peak_vram_bytes"],
    }
    run = block.get("optimization") or block.get("search") or {}
    for key in ("n_steps", "n_gradient_calls", "n_hessian_calls", "n_hessian_refreshes"):
        if key in run:
            record[key] = run[key]
    if "n_steps" in block:
        record["n_steps"] = block["n_steps"]
    if "continuation_seed" in block:
        record["smallest_max_gradient_hartree_per_bohr"] = block["continuation_seed"][
            "max_gradient"
        ]
    for key in ("bonds_formed", "bonds_broken"):
        if key in block:
            record[key] = block[key]
    for key in ("named_distances_input", "named_distances_final"):
        distances = _distances(block.get(key, {}))
        if distances:
            record[key.replace("named_", "").replace("_", "_si0_", 1)] = distances
    if "forming_distances_final" in block:
        record["forming_distances_final_angstrom"] = block["forming_distances_final"]
    if "final_hessian" in block:
        record["final"] = _frequency_record(block["final_hessian"])
    return record


def _solvation(source: dict[str, Any]) -> dict[str, Any]:
    """PM3: GFN2 gas and ALPB single points at the SI geometries."""
    return {name: dict(block) for name, block in source["result"]["structures"].items()}


def derive(case_id: str, paths: Sequence[Path]) -> dict[str, Any]:
    """The ``PM.json`` record of ``case_id`` from the given result files."""
    sources, commit = read_sources(case_id, paths)
    pm1: dict[str, Any] = {}
    searches: dict[str, list[dict[str, Any]]] = {}
    pm3: dict[str, Any] = {}
    for source in sources:
        task, job = source["task"], source["job_id"]
        if task == "sp+fd_hessian":
            pm1.update(_single_point(source))
        elif task in ("opt_min", "prfo_ts"):
            searches.setdefault(job, []).append(_search(source))
        elif task == "sp_gas+alpb":
            pm3 = _solvation(source)
        else:
            raise ValueError(f"{job}: unknown task {task!r}")
    missing = [name for name in STRUCTURES if name not in pm1]
    if missing:
        raise ValueError(f"PM1 is missing {missing}")

    def optimised(structure: str) -> float:
        """The full-pipeline UMA free energy of ``structure`` (a converged PM2/PM2b job)."""
        found = [
            part["final"]["G_qrrho_1M_hartree"]
            for job, parts in searches.items()
            if _level(job) == PM1_LEVEL
            for part in parts
            if part["structure"] == structure and part["outcome"] == "converged"
        ]
        if len(found) != 1:
            raise ValueError(f"need exactly one converged UMA optimisation of {structure}")
        return float(found[0])

    def g(name: str) -> float:
        return float(pm1[name]["G_qrrho_1M_hartree"])

    def e(name: str) -> float:
        return float(pm1[name]["E_hartree"])

    def rrho(name: str) -> float:
        return float(pm1[name]["G_rrho_1M_hartree"])

    projection = {
        "dE_dagger_kcal_mol": _kcal(e("TS-1-major") - e("A-1")),
        "dG_dagger_qrrho_kcal_mol": _kcal(g("TS-1-major") - g("A-1")),
        "dG_dagger_rrho_kcal_mol": _kcal(rrho("TS-1-major") - rrho("A-1")),
        "ddE_minor_vs_major_kcal_mol": _kcal(e("TS-1-minor") - e("TS-1-major")),
        "ddG_minor_vs_major_qrrho_kcal_mol": _kcal(g("TS-1-minor") - g("TS-1-major")),
        "ddG_minor_vs_major_rrho_kcal_mol": _kcal(rrho("TS-1-minor") - rrho("TS-1-major")),
        "dE_r_kcal_mol": _kcal(e("B-1") - e("A-1")),
        "dG_r_qrrho_kcal_mol": _kcal(g("B-1") - g("A-1")),
        "dG_r_rrho_kcal_mol": _kcal(rrho("B-1") - rrho("A-1")),
    }
    full = {
        "K1": _kcal(optimised("TS-1-major") - optimised("A-1")),
        "K2": _kcal(optimised("B-1") - optimised("A-1")),
    }
    basis = {
        "K1": [projection["dG_dagger_qrrho_kcal_mol"], full["K1"]],
        "K2": [projection["dG_r_qrrho_kcal_mol"], full["K2"]],
    }
    record: dict[str, Any] = {
        "schema_version": 1,
        "case_id": case_id,
        "eta_git_sha": commit,
        "index_convention": "SI 0-based (the runner's labels are 1-based)",
        "sources": [{k: v for k, v in s.items() if k != "result"} for s in sources],
        "pm1_at_si_geometries": {"structures": pm1, "projection": projection},
        "pm2_and_pm2b": {job: searches[job] for job in sorted(searches)},
        "full_pipeline_kcal_mol": full,
        "values_kcal_mol": basis,
        "windows_kcal_mol": {key: window(values) for key, values in basis.items()},
    }
    if pm3:
        ddg = "E_gas_hartree", "E_alpb_toluene_hartree"
        record["pm3_gfn2_alpb_toluene_at_si_geometries"] = {
            "structures": pm3,
            "ddE_minor_vs_major_kcal_mol": {
                key.removesuffix("_hartree").removeprefix("E_"): _kcal(
                    pm3["TS-1-minor"][key] - pm3["TS-1-major"][key]
                )
                for key in ddg
            },
        }
    return record


def main(argv: Sequence[str] | None = None) -> None:
    """Write ``PM.json`` from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    parser.add_argument("results", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    record = derive(args.case_id, args.results)
    args.out.write_text(
        json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
