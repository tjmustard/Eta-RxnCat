"""Re-derive every RECORDED TS-ensemble merge offline with the wired pairing (slice 09, item 5(b)).

``run_data.json`` stores the final geometry of every optimised sample (frequency stage), the merged
ones included, and ``scheduler_run.json`` beside it records each merge as ``kept_index`` and
``merged_index``. So each recorded decision can be taken again: build the ``EnsemblePairing`` over
the unit's samples (guard, rotor set, reference graph) and compare the pair with the site's rule
(``rmsd < rmsd_dedup_angstrom``, displacement < D). ADR-0044's face equality is not decided by the
pairing and is unchanged, so the RMSD and displacement verdict is the whole change.

The reference graph is ``reference_graph(perceive_bonds(seed), forming_bonds)`` as the ensemble
builds it, with the forming bonds read from the plan beside the record (``plan.json``, the node's
chosen template). Where no plan sits beside the record the perceived bonds alone are used and the
row says so. The structures are every sample with a stored geometry, a superset of the candidates
the run's pairing was built over (the guard's spreads are taken over them).

This script only reads committed files and runs eta's own code. Run from the repository root:

    PYTHONPATH=src .venv/bin/python docs/prd/v0.10.4/dedup_regression/recorded_merges.py [out.json [path-filter]]
"""

import json
import sys
from pathlib import Path

import numpy as np

from eta_rxncat.conformers import pairing as P
from eta_rxncat.conformers.ts_sampler import reference_graph
from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds

ROOT = Path("tests/fixtures")
DEFAULT_THRESHOLD = 0.125


def forming_bonds(plan: dict, node_id: str, template_id: str) -> list[tuple[int, int]] | None:
    """Return the chosen template's forming bonds from the plan, or ``None`` when not found."""
    for ts in plan.get("ts") or []:
        if ts.get("node_id") != node_id:
            continue
        for template in ts.get("templates") or []:
            if template.get("template_id") == template_id:
                return [(int(a), int(b)) for a, b in template.get("forming_bonds") or []]
    return None


def main() -> None:
    rows: list[dict] = []
    splits: list[str] = []
    only = sys.argv[2] if len(sys.argv) > 2 else ""
    for path in sorted(ROOT.rglob("run_data.json")):
        if only not in str(path):
            continue
        sched = path.parent / "scheduler_run.json"
        if not sched.exists():
            continue
        data = json.loads(path.read_text())
        run = json.loads(sched.read_text())
        plan_path = path.parent / "plan.json"
        plan = json.loads(plan_path.read_text()) if plan_path.exists() else None
        species = {s["species_id"]: s for s in data.get("species") or []}
        freq = {
            f["stage_key"]: f for f in data.get("frequencies") or [] if f.get("coordinates_angstrom")
        }
        for unit in run.get("ts_units") or []:
            ens = unit.get("ensemble") or {}
            merges = ens.get("merges") or []
            if not merges:
                continue
            keys = {x["index"]: x.get("frequency_key") for x in unit.get("samples") or []}
            have = {i: freq[k] for i, k in keys.items() if k in freq}
            row = {
                "run_data": str(path.relative_to(ROOT.parent.parent)),
                "unit": f"{unit['node_id']} @ {unit['level_id']}",
                "samples": len(keys),
                "stored": len(have),
                "recorded": len(merges),
            }
            if len(have) < 2:
                rows.append({**row, "derived": 0, "same": 0, "split": 0, "graph": "-"})
                continue
            idx = sorted(have)
            spec = species[have[idx[0]]["species_id"]]
            symbols = [x.capitalize() for x in spec["symbols"]]
            xyz = {i: np.asarray(have[i]["coordinates_angstrom"], dtype=float) for i in idx}
            seed = MolecularState(
                symbols=symbols,
                coordinates=xyz[idx[0]].tolist(),
                charge=spec.get("charge", 0),
                spin_multiplicity=spec.get("spin_multiplicity", 1),
            )
            bonds = perceive_bonds(seed)
            forming = (
                forming_bonds(plan, unit["node_id"], unit["template_id"]) if plan else None
            )
            graph = bonds if forming is None else reference_graph(bonds, forming)
            threshold = float((ens.get("options") or {}).get("rmsd_dedup_angstrom", DEFAULT_THRESHOLD))
            pairing = P.EnsemblePairing.build(symbols, graph, [xyz[i] for i in idx])
            assert pairing is not None
            same = split = 0
            max_rmsd = max_disp = 0.0
            in_gap = 0
            for m in merges:
                a, b = m["kept_index"], m["merged_index"]
                result = pairing.compare(xyz[a], xyz[b], threshold, "lt")
                max_rmsd = max(max_rmsd, result.pair.rmsd)
                max_disp = max(max_disp, result.pair.max_displacement)
                in_gap += int(result.in_gap)
                if result.same:
                    same += 1
                else:
                    split += 1
                    splits.append(
                        f"{row['run_data']} {row['unit']} {a}<-{b}: recorded RMSD "
                        f"{m['rmsd_angstrom']:.4f}, now {result.pair.rmsd:.4f}, displacement "
                        f"{result.pair.max_displacement:.3f}, dG {m['dG_kcal_mol']:+.3f} kcal/mol"
                    )
            rows.append(
                {
                    **row,
                    "derived": same + split,
                    "same": same,
                    "split": split,
                    "max_rmsd": round(max_rmsd, 4),
                    "max_disp": round(max_disp, 3),
                    "in_gap": in_gap,
                    "graph": "perceived + forming" if forming is not None else "perceived only",
                    "uncertain": len(pairing.uncertain.atoms),
                    "rotor_h": len(pairing.rotors.hydrogens),
                }
            )
    print(
        "| run_data.json | TS @ level | samples (geometry stored) | recorded merges | re-derived "
        "| still merge | split | largest RMSD now (A) | largest displacement (A) | in_gap "
        "| reference graph |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(
            f"| {r['run_data']} | {r['unit']} | {r['samples']} ({r['stored']}) | {r['recorded']} "
            f"| {r['derived']} | {r['same']} | {r['split']} | {r.get('max_rmsd', '-')} "
            f"| {r.get('max_disp', '-')} | {r.get('in_gap', '-')} | {r['graph']} |"
        )
    total = sum(r["recorded"] for r in rows)
    derived = sum(r["derived"] for r in rows)
    same = sum(r["same"] for r in rows)
    files = len({r["run_data"] for r in rows})
    print(
        f"\nTOTAL: {total} recorded merges in {len(rows)} TS units of {files} run_data.json; "
        f"{derived} re-derived; {same} still merge; {derived - same} split; "
        f"{total - derived} not re-derivable."
    )
    print("SPLITS:", "none" if not splits else "")
    for line in splits:
        print("  " + line)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
