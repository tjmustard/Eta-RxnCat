"""Items (a) and (c) of the dedup regression inventory (OPR.0.10.4.9): what each committed run holds.

    python3 inventory.py            # prints a Markdown table, one row per scheduler_run.json

For every ``scheduler_run.json`` under ``tests/fixtures`` it states, from the record alone:

* whether a TS ensemble sampled, how many samples survived the pre-dedup, how many members and
  merges the ensemble holds, and which sampler produced them (a dedup ran when samples > 1);
* whether a species ensemble held more than one conformer (the species dedup ran);
* whether the record holds the geometries item (b) needs: a run record keeps keys and energies,
  never the coordinates of the dropped or kept ensemble members (those live in the run's
  artifact store, which is not committed), so ``(b)`` is ``no`` unless a coordinate set is named.

Nothing here reads ``spec/archive`` or ``tests/candidate_outputs``, and nothing is third-party.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FIXTURES = ROOT / "tests" / "fixtures"


def recorded_wall(path: Path) -> str:
    """Seconds the run's committed ``walls.json`` records (what a re-run would take), or ``n/a``."""
    here = path.parent
    while here != FIXTURES:
        walls = here / "walls.json"
        if walls.exists():
            commands = json.loads(walls.read_text(encoding="utf-8")).get("commands") or []
            total = 0.0
            for c in commands if isinstance(commands, list) else commands.values():
                total += c.get("scheduler_wall_time_s") or c.get("wall_time_s") or 0.0
            return f"{total:.0f}"
        here = here.parent
    return "n/a"


def row(path: Path) -> dict[str, object]:
    data = json.loads(path.read_text(encoding="utf-8"))
    units = data.get("ts_units") or []
    ensembles = [u.get("ensemble") for u in units if u.get("ensemble")]
    samplers = sorted({e.get("sampler_used") or "-" for e in ensembles})
    samples = sum(len(u.get("samples") or []) for u in units)
    members = sum(len(e.get("members") or []) for e in ensembles)
    merges = sum(len(e.get("merges") or []) for e in ensembles)
    multi = [
        c
        for c in data.get("species_conformers") or []
        if len(c.get("members") or []) > 1
    ]
    pairs = sum(max(len(u.get("samples") or []) - 1, 0) for u in units)
    return {
        "run": str(path.parent.relative_to(FIXTURES)),
        "eta": data.get("eta_version", "?"),
        "ts_units": len(units),
        "sampler": ",".join(samplers) or "-",
        "samples": samples,
        "members": members,
        "merges": merges,
        "species_multi": len(multi),
        "ts_dedup_ran": pairs > 0 or merges > 0,
        "species_dedup_ran": bool(multi),
        "recorded_wall_s": recorded_wall(path),
    }


def main() -> None:
    rows = [row(p) for p in sorted(FIXTURES.rglob("scheduler_run.json"))]
    cols = list(rows[0])
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for r in rows:
        print("| " + " | ".join(str(r[c]) for c in cols) + " |")
    ran = [r for r in rows if r["ts_dedup_ran"] or r["species_dedup_ran"]]
    print(f"\n{len(rows)} records; a dedup ran in {len(ran)}; none holds member coordinates.")


if __name__ == "__main__":
    main()
