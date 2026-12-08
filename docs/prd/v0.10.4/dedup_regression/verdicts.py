"""The verdict of every committed run record, and the re-run each "needs a re-run" would take (09).

    PYTHONPATH=src .venv/bin/python docs/prd/v0.10.4/dedup_regression/recorded_merges.py out.json
    python3 docs/prd/v0.10.4/dedup_regression/verdicts.py out.json

For every ``scheduler_run.json`` under ``tests/fixtures`` (the same 82 as ``inventory.py``) it joins
what the record holds with ``recorded_merges.py``'s result (the recorded TS-ensemble merges that
were taken again with the wired pairing) and states one verdict:

* **cannot move**: no dedup compared two structures (a seeds-only run, one state, no sampler);
* **unchanged**: a recorded TS-ensemble merge whose two samples' geometry is stored, taken again
  with the wired pairing and still a merge;
* **needs a re-run**: only what the record does not store, named per item:
  - the starts the sampler dropped before optimisation (no geometry kept);
  - recorded merges in a record with no ``run_data.json`` holding the samples' geometry;
  - the conformers a species dedup dropped (no geometry kept).

A re-run is ``eta-rxncat run PLAN --store STORE --out DIR`` on the plan stored beside the record
(``plan.json``), through the host line with the engine's ``--ram-mb`` (UMA 7168, GFN2 4096, DFT
6144 inside its capped scope). The projected wall time is the ``timings.wall_time_s`` the run that
made the record recorded: a lower bound, because the pairing can keep a start the table dropped
and each further start adds one relaxation. Nothing is re-run by this script.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FIXTURES = ROOT / "tests" / "fixtures"


def ancestor_with(path: Path, name: str) -> Path | None:
    """The nearest directory from ``path`` up to the fixtures root that holds ``name``."""
    here = path
    while True:
        if (here / name).exists():
            return here / name
        if here == FIXTURES:
            return None
        here = here.parent


def engine_of(run: str) -> tuple[str, int]:
    """The engine class a re-run uses and its ``--ram-mb`` (the host line's values)."""
    name = run.lower()
    if "dft" in name:
        return "DFT (capped scope)", 6144
    if "uma" in name:
        return "UMA", 7168
    return "GFN2", 4096


def main() -> None:
    merges_path = Path(sys.argv[1])
    derived: dict[str, tuple[int, int]] = {}
    for r in json.loads(merges_path.read_text(encoding="utf-8")):
        key = str(Path(r["run_data"]).parent.relative_to("tests/fixtures"))
        recorded, same = derived.get(key, (0, 0))
        derived[key] = (recorded + r["recorded"], same + r["same"])

    print(
        "| record | recorded TS merges | taken again with the pairing | not stored: needs a re-run "
        "| re-run plan | engine, --ram-mb | projected wall (s) |"
    )
    print("|---|---|---|---|---|---|---|")
    stand_in = {
        "v0.10.0/cu_min.uma/species": "tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml "
        "(written by tests/e2e/cu_minimum.py at run time)",
        "v0.8.0/kill_resume_mid_job.xtb": "no stand-alone plan: tests/e2e/test_v080_tier4.py "
        "`test_kill_resume` builds it",
    }
    reruns: list[tuple[str, str, str, int, object]] = []
    counts = {
        "cannot move": 0,
        "recorded merges unchanged": 0,
        "recorded merges not stored": 0,
        "records needing a re-run": 0,
    }
    for path in sorted(FIXTURES.rglob("scheduler_run.json")):
        run = json.loads(path.read_text(encoding="utf-8"))
        rel = str(path.parent.relative_to(FIXTURES))
        units = run.get("ts_units") or []
        ensembles = [u.get("ensemble") for u in units if u.get("ensemble")]
        merges = sum(len(e.get("merges") or []) for e in ensembles)
        sampled = sum(max(len(u.get("samples") or []) - 1, 0) for u in units)
        multi = [c for c in run.get("species_conformers") or [] if len(c.get("members") or []) > 1]
        if not (sampled or merges or multi):
            counts["cannot move"] += 1
            print(f"| {rel} | - | cannot move (count first: nothing compared) | - | - | - | - |")
            continue
        needs: list[str] = []
        key = next((k for k in derived if rel == k or rel.startswith(k + "/")), None)
        if not merges:
            taken = "-"
        elif key is not None and derived[key][0] >= merges and derived[key][1] == derived[key][0]:
            taken = f"unchanged: {merges} of {merges} re-derived, all still merge"
            counts["recorded merges unchanged"] += 1
        else:
            taken = "not stored"
            needs.append(f"the {merges} recorded merges (no geometry beside the record)")
            counts["recorded merges not stored"] += 1
        if sampled:
            needs.append(f"sampler pre-dedup drops ({sampled} kept starts)")
        if multi:
            needs.append(f"species dedup drops ({len(multi)} ensembles)")
        counts["records needing a re-run"] += 1
        walls = ancestor_with(path.parent, "walls.json")
        wall = (run.get("timings") or {}).get("wall_time_s")
        if wall is None and walls is not None:
            commands = json.loads(walls.read_text(encoding="utf-8")).get("commands") or []
            wall = sum(c.get("scheduler_wall_time_s") or c.get("wall_time_s") or 0 for c in commands)
        plan = ancestor_with(path.parent, "plan.json")
        plan_text = stand_in.get(rel) or (
            str(plan.relative_to(ROOT)) if plan is not None else "none beside the record"
        )
        engine, ram = engine_of(rel)
        wall_text = f"{wall:.0f}" if isinstance(wall, (int, float)) and wall else "not recorded"
        print(
            f"| {rel} | {merges or '-'} | {taken} | {'; '.join(needs)} "
            f"| {plan_text} | {engine}, {ram} | {wall_text} |"
        )
        if "/runs/" not in rel:  # a runs/<x> record is a copy of the command its parent holds
            command_wall = None
            if walls is not None:
                spent = json.loads(walls.read_text(encoding="utf-8")).get("commands") or []
                command_wall = sum(
                    c.get("scheduler_wall_time_s") or c.get("wall_time_s") or 0
                    for c in (spent if isinstance(spent, list) else spent.values())
                )
            reruns.append((rel, plan_text, engine, ram, command_wall or wall))
    total = sum(1 for _ in FIXTURES.rglob("scheduler_run.json"))
    print(f"\n{total} records: {counts}")
    print("\nDistinct re-runs (one command per record directory; a `runs/<x>` row is a copy):\n")
    print("| record | plan | engine, --ram-mb | projected wall (s) |")
    print("|---|---|---|---|")
    by_engine: dict[str, float] = {}
    for rel, plan_text, engine, ram, wall in reruns:
        seconds = float(wall) if isinstance(wall, (int, float)) else 0.0
        by_engine[engine] = by_engine.get(engine, 0.0) + seconds
        shown = f"{seconds:.0f}" if seconds else "not recorded"
        print(f"| {rel} | {plan_text} | {engine}, {ram} | {shown} |")
    summed = "; ".join(f"{e} {s:.0f} s" for e, s in sorted(by_engine.items()))
    print(f"\n{len(reruns)} distinct re-runs; recorded wall time summed by engine: {summed}.")


if __name__ == "__main__":
    main()
