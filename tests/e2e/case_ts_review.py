"""A case run's TS review table: ``five_tier.ts_review`` plus each TS's start-to-end record.

Usage (v0.10.2 slice 01, R7; offline, CPU only)::

    python3 tests/e2e/case_ts_review.py CASE_YAML PLAN SCHEDULER_RUN STORE --out DIR

``--out`` gets ``ts_review.json`` and each gated TS's xyz and mode files. Beside the rows of
``ts_review`` (one per TS ensemble member, ``tj_verdict`` and ``tj_note`` empty), this adds, for
every case:

- ``start_vs_end``: the member's final geometry audited against the bonds of the case's printed TS
  structure, with the case's active atoms and its forming and breaking bonds allowed to change;
- ``distances_angstrom``: at ``start`` (the printed structure) and ``end``, every forming and
  breaking bond and every active H against every active N, O or S;
- ``mode_h_kinetic_energy_share``: each active H's share of the imaginary mode's kinetic energy,
  where a Hessian is stored;
- one row per TS unit that has no member, and per planned TS with no unit at all, with its
  ``failed_reason``.

Atom indices are the case's SI order, 0-based (a TS node id is its case structure id). Every free
energy of a run is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import argparse
import json
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from five_tier import ts_review

from eta_rxncat.casestudy import CaseSpec, load_case
from eta_rxncat.casestudy.models import CaseStructure, read_xyz
from eta_rxncat.core import MolecularState, RunPlan, SchedulerRun
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.topology_audit import audit_structure
from eta_rxncat.review.export import _Rows
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo.masses import atomic_masses_amu

Pair = tuple[int, int]


def printed_state(case_dir: Path, structure: CaseStructure) -> MolecularState:
    """The case's printed geometry of ``structure``."""
    lines = (case_dir / structure.file).read_text(encoding="utf-8").splitlines()
    symbols = read_xyz(case_dir / structure.file).symbols
    return MolecularState(
        symbols=list(symbols),
        coordinates=[[float(v) for v in line.split()[1:4]] for line in lines[2:]],
        charge=structure.charge,
        spin_multiplicity=structure.multiplicity,
    )


def watched_pairs(structure: CaseStructure, symbols: Sequence[str]) -> list[Pair]:
    """The forming and breaking bonds, then every active N, O or S with every active H."""
    active = structure.active_atoms or []
    hetero = [i for i in active if symbols[i] in ("N", "O", "S")]
    hydrogens = [i for i in active if symbols[i] == "H"]
    pairs = [*(structure.forming_bonds or []), *(structure.breaking_bonds or [])]
    return pairs + [(i, h) for i in hetero for h in hydrogens]


def distances(state: MolecularState, pairs: Sequence[Pair]) -> dict[str, float]:
    """``{"O69-H86": angstrom, ...}``."""
    return {
        f"{state.symbols[i]}{i}-{state.symbols[j]}{j}": round(
            math.dist(state.coordinates[i], state.coordinates[j]), 4
        )
        for i, j in pairs
    }


def h_kinetic_shares(mode: Mapping[str, Any], hydrogens: Sequence[int]) -> dict[str, float]:
    """Each listed H's share of ``sum m |x|^2`` of the stored imaginary mode."""
    vector = np.asarray(mode["imaginary_mode_max_atom_normalised"], dtype=np.float64)
    energy = atomic_masses_amu(mode["symbols"]) * (vector**2).sum(axis=1)
    return {f"H{i}": round(float(energy[i] / energy.sum()), 4) for i in hydrogens}


def final_state(
    payload: Mapping[str, Any], moved: Sequence[tuple[int, int]], start: MolecularState
) -> MolecularState:
    """The stored geometry of a member, with its ``h_relabel`` pairs applied (as ``ts_review``)."""
    geometry = payload["geometry"]
    coordinates = [[float(v) for v in row] for row in geometry["coordinates"]]
    order = list(range(len(coordinates)))
    for label, found in moved:
        order[label] = found
    return start.model_copy(update={"coordinates": [coordinates[i] for i in order]})


def structure_of(spec: CaseSpec, node_id: str) -> CaseStructure:
    """The case's TS structure with the TS node's id."""
    found = [s for s in spec.structures if s.id == node_id and s.role == "ts"]
    if not found:
        raise ValueError(f"the case has no TS structure '{node_id}'")
    return found[0]


def failed_rows(plan: RunPlan, record: SchedulerRun) -> list[dict[str, Any]]:
    """One row per TS unit with no member, and per planned TS node with no unit (L-4)."""
    rows: list[dict[str, Any]] = []

    def row(
        node_id: str,
        template_id: str,
        level_id: str | None,
        reason: str,
        threshold: float | None = None,
    ) -> None:
        rows.append(
            {
                "ts_id": f"{node_id}.{template_id}.{level_id}.failed",
                "node_id": node_id,
                "template_id": template_id,
                "level_id": level_id,
                "status": "failed_unit",
                "failed_reason": reason,
                **({} if threshold is None else {"min_forming_stretch_overlap": threshold}),
                "tj_verdict": "",
                "tj_note": "",
            }
        )

    for unit in record.ts_units:
        ensemble = unit.ensemble
        if ensemble is not None and ensemble.members and ensemble.failed_reason is None:
            continue
        attempts = [
            a.reason
            for a in unit.fallback.attempts
            if a.template_id == unit.template_id and a.reason
        ]
        reason = (
            (ensemble.failed_reason if ensemble is not None else None)
            or next(iter(attempts), None)
            or unit.fallback.stop_reason
            or "no_member"
        )
        row(
            unit.node_id,
            unit.template_id,
            unit.level_id,
            reason,
            unit.min_forming_stretch_overlap,
        )
    with_unit = {unit.node_id for unit in record.ts_units}
    for binding in plan.ts:
        if binding.node_id in with_unit:
            continue
        node = record.nodes.get(binding.node_id)
        status = "not_in_record" if node is None else node.status
        reason = "" if node is None or not node.reason_code else f":{node.reason_code}"
        row(binding.node_id, binding.templates[0].template_id, None, f"not_run:{status}{reason}")
    return rows


def case_ts_review(
    case_yaml: Path, plan_path: Path, record_path: Path, store: Path, out: Path
) -> list[dict[str, Any]]:
    """Write ``<out>/ts_review.json`` for a case run and return its rows.

    Raises:
        ValueError: A TS node of the run that is no TS structure of the case, or whose atoms are
            not that structure's.
    """
    spec = load_case(case_yaml)
    plan = load_run_plan(plan_path)
    record = SchedulerRun.model_validate_json(record_path.read_bytes())
    entries = ts_review(out, plan, record, store)
    keys = {
        (u.node_id, u.template_id, u.level_id, sample.index): sample.frequency_key
        for u in record.ts_units
        for sample in u.samples
    }
    with ArtifactStore(store) as opened:
        rows = _Rows(opened)
        for entry in entries:
            structure = structure_of(spec, entry["node_id"])
            start = printed_state(case_yaml.parent, structure)
            pairs = watched_pairs(structure, start.symbols)
            entry["distances_angstrom"] = {"start": distances(start, pairs)}
            key = keys.get(
                (
                    entry["node_id"],
                    entry["template_id"],
                    entry["level_id"],
                    entry["member_index"],
                )
            )
            payload = rows.get("frequency", key) if key else None
            if payload is None:
                continue
            if list(payload["geometry"]["symbols"]) != list(start.symbols):
                raise ValueError(f"{entry['ts_id']}: the run's atoms are not the case's")
            end = final_state(payload, entry["h_relabel"], start)
            entry["distances_angstrom"]["end"] = distances(end, pairs)
            audit = audit_structure(
                perceive_bonds(start),
                end,
                active_atom_indices=structure.active_atoms or [],
                allowed_changes=[
                    *(structure.forming_bonds or []),
                    *(structure.breaking_bonds or []),
                ],
                start=start,
            )
            entry["start_vs_end"] = audit.model_dump(mode="json")
            if entry["status"] == "ok":
                mode = json.loads((out / entry["mode_file"]).read_bytes())
                hydrogens = [i for i in structure.active_atoms or [] if start.symbols[i] == "H"]
                entry["mode_h_kinetic_energy_share"] = h_kinetic_shares(mode, hydrogens)
    entries += failed_rows(plan, record)
    (out / "ts_review.json").write_text(
        json.dumps(entries, sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )
    return entries


def main(argv: Sequence[str] | None = None) -> None:
    """The command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_yaml", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("scheduler_run", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    entries = case_ts_review(args.case_yaml, args.plan, args.scheduler_run, args.store, args.out)
    for entry in entries:
        print(entry["ts_id"], entry["status"], entry.get("failed_reason", ""))


if __name__ == "__main__":
    main()
