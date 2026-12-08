"""Item (b) of the dedup regression inventory: would the pairing merge any kept members? (09)

    python3 inventory_b.py [fixtures-dir]       # run it through the host line

For every committed ``run_data.json`` and every species or TS node in it that has two or more
stored final geometries (``frequencies[].coordinates_angstrom``, one per optimised sample), the members
are put through the wired path: ``EnsemblePairing.build`` (guard, then the free-rotor set), the
reference graph being the perceived bonds of the first member, then a greedy first-kept pass with
``compare(..., 0.125, "lt")`` in stored order. A pair that would now merge is a decision that
changes: the dedup that produced the record kept both, the pairing keeps one. Each such merge is
printed with the two stage keys; ``G`` (hartree) is added from the matching ``scheduler_run.json``
member when its frequency key is found.

What this cannot see (item c): a member the old dedup DROPPED is not in the record, so whether the
pairing would have kept it instead is unknown; only a re-run answers that. The reference graph has
no template forming pairs (the run data does not hold them), so a TS whose forming bond is longer
than the perceiver's cutoff is compared on its perceived bonds alone. Nothing here is third-party.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np

from eta_rxncat.conformers import pairing as P
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds

ROOT = Path(__file__).resolve().parents[4]
THRESHOLD = 0.125


def groups_of(run_dir: Path, data: dict) -> list[tuple[str, list[tuple[str, float | None]]]]:  # type: ignore[type-arg]
    """The kept-member groups of one run: ``(label, [(frequency stage key, G hartree or None)])``.

    One group is one ensemble the dedup decided for: a TS ensemble (``ts_units``: node and level)
    or a species ensemble (``species_conformers``: node, level and component). ``run_data.json``
    lists a frequency for EVERY optimised sample, merged ones included, and gives a TS at two
    levels the same ``species_id``, so groups are read from ``scheduler_run.json`` when it sits
    beside ``run_data.json``, else from the candidates (``candidates[].members``, whose
    ``frequency_id`` embeds the stage key); a candidate is one pathway entry of one level.
    """
    out: list[tuple[str, list[tuple[str, float | None]]]] = []
    path = run_dir / "scheduler_run.json"
    if path.exists():
        run = json.loads(path.read_text(encoding="utf-8"))
        for unit in run.get("ts_units") or []:
            ens = unit.get("ensemble") or {}
            keys = {x["index"]: x.get("frequency_key") for x in unit.get("samples") or []}
            members = [
                (keys[m["index"]], m.get("G_hartree"))
                for m in ens.get("members") or []
                if keys.get(m.get("index"))
            ]
            out.append((f"TS {unit['node_id']} @ {unit['level_id']}", members))
        for ens in run.get("species_conformers") or []:
            members = [
                (m["frequency_key"], m.get("g_hartree"))
                for m in ens.get("members") or []
                if m.get("frequency_key")
            ]
            label = f"species {ens.get('node_id')} @ {ens.get('level_id')}"
            out.append((f"{label} #{ens.get('component_index')}", members))
        return out
    for cand in data.get("candidates") or []:
        members = [
            (m["frequency_id"].split(":")[2], m.get("gibbs_free_energy_hartree"))
            for m in cand.get("members") or []
        ]
        out.append((f"TS {cand.get('node_id')} ({cand.get('pathway')}) {cand.get('candidate_id', '')[:12]}", members))
    return out


def analyse(path: Path) -> tuple[str, list[str]]:
    """``(summary row, detail rows)`` for one ``run_data.json``."""
    data = json.loads(path.read_text(encoding="utf-8"))
    rel = path.relative_to(ROOT)
    species = {s["species_id"]: s for s in data.get("species") or []}
    freq = {
        f["stage_key"]: f
        for f in data.get("frequencies") or []
        if f.get("coordinates_angstrom")
    }
    groups = groups_of(path.parent, data)
    detail: list[str] = []
    changed = 0
    biggest = max((len(m) for _, m in groups), default=0)
    for label, members in groups:
        if len(members) < 2:
            continue
        found = [(k, g) for k, g in members if k in freq]
        if len(found) < 2:
            detail.append(f"| {rel} | {label} | {len(members)} | geometry not stored for the kept members | - |")
            continue
        spec = species[freq[found[0][0]]["species_id"]]
        symbols = [x.capitalize() for x in spec["symbols"]]
        xyz = [np.asarray(freq[k]["coordinates_angstrom"], dtype=float) for k, _ in found]
        state = MolecularState(
            symbols=symbols,
            coordinates=xyz[0].tolist(),
            charge=spec.get("charge", 0),
            spin_multiplicity=spec.get("spin_multiplicity", 1),
        )
        t0 = time.time()
        try:
            pairing = P.EnsemblePairing.build(symbols, perceive_bonds(state), xyz)
        except P.PairingError as exc:
            detail.append(f"| {rel} | {label} | {len(found)} | refused: {exc} | - |")
            continue
        assert pairing is not None
        kept: list[int] = []
        merged: list[str] = []
        for k, coords in enumerate(xyz):
            for other in kept:
                hit = pairing.compare(xyz[other], coords, THRESHOLD, "lt")
                if hit.same:
                    ga, gb = found[other][1], found[k][1]
                    dg = f"{(gb - ga) * 627.5094740631:+.3f} kcal/mol" if ga and gb else "G n/a"
                    merged.append(
                        f"{other}<-{k} rmsd {hit.pair.rmsd:.3f} disp {hit.pair.max_displacement:.3f} dG {dg}"
                    )
                    break
            else:
                kept.append(k)
        changed += len(merged)
        rec = pairing.record()
        detail.append(
            f"| {rel} | {label} | {len(found)} | {'; '.join(merged) or 'none (all kept apart)'} | "
            f"{len(rec.free_rotor_hydrogens)} rotor H, {len(rec.uncertain_atoms)} uncertain, "
            f"{rec.pairs_compared} pairs, {time.time() - t0:.1f} s |"
        )
    why = (
        "every group holds at most one kept member: count first, nothing to compare"
        if biggest < 2
        else f"{sum(1 for _, m in groups if len(m) > 1)} group(s) with 2 or more kept members"
    )
    summary = (
        f"| {rel} | {len(groups)} | {biggest} | {sum(len(m) for _, m in groups)} | {changed} | {why} |"
    )
    return summary, detail


def main() -> None:
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "fixtures"
    paths = sorted(base.rglob("run_data.json"))
    summaries: list[str] = []
    details: list[str] = []
    for path in paths:
        summary, detail = analyse(path)
        summaries.append(summary)
        details += detail
    print("| run_data.json | groups | most kept members in a group | kept members | merges now | why |")
    print("|---|---|---|---|---|---|")
    print("\n".join(summaries))
    print(f"\nscanned {len(paths)} run_data.json; shown {len(summaries)} rows above.\n")
    print("| run_data.json | group | kept members | merges the pairing would now make | cost |")
    print("|---|---|---|---|---|")
    print("\n".join(details))


if __name__ == "__main__":
    main()
