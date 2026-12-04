r"""Why a TS seed passed or failed its gate: re-judge its stored frequency row (CPU only).

Usage::

    uv run --no-sync python tests/e2e/gate_diagnosis.py --record <dir>/scheduler_run.json \
        --store <store.sqlite> --plan <plan.yaml> --node <ts node id> --out <gate_diagnosis.json>

For each template the run attempted on the node, the row judged is the one the run's member gate
judged first: the ``frequency`` row of the unit's seed sample (index 0, source ``seed``), named by
the record. It is never "the only row" of the store. The validator is re-run on that row's
geometry and Hessian with the plan's forming bonds, the plan's constrained core as active atoms
and the run's validation options (the defaults: no plan field sets them). Nothing is computed by
an engine; the output is labelled ``derived_offline``.

The output of a node with one attempted template holds ``validation``, ``member_gates`` and
``source`` at the top level; with more than one, they are listed under ``templates``.

Exit 0: written. Exit 1: the row cannot be named uniquely, or the record, plan and store do not
agree. Exit 2: usage.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from eta_rxncat.core import MolecularState, RunPlan, SchedulerRun, TSUnitRecord
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.orchestrator.scheduler import canonical_json, member_gates_for
from eta_rxncat.store import ArtifactStore, StageKey
from eta_rxncat.store.keys import KEY_SCHEMA
from eta_rxncat.thermo.ts import validate_transition_state

DERIVED = "validate_transition_state on the seed's stored frequency row"
ENGINES = ("xtb_subprocess", "uma_direct")
"""The two member-gate sets: the GFN2 core set, and the full identity set."""


class DiagnosisError(Exception):
    """The row the gate judged cannot be named, or the inputs disagree."""


def _frequency_row(store: ArtifactStore, key: str) -> dict[str, Any]:
    found = store.get(
        StageKey(
            key_schema=KEY_SCHEMA,
            geometry_hash="",
            stage_hash="",
            key=key,
            stage_kind="frequency",
            engine="",
            engine_version="",
        )
    )
    if found is None or "hessian_hartree_per_bohr2" not in found:
        raise DiagnosisError(f"no completed frequency row {key} in the store")
    return found


def _gate_key(unit: TSUnitRecord) -> tuple[str, str | None]:
    """The ``frequency`` and ``ts_opt`` keys of the row the unit's seed gate judged."""
    seeds = [s for s in unit.samples if s.index == 0 or s.source == "seed"]
    where = f"template '{unit.template_id}' at level '{unit.level_id}'"
    if len(seeds) != 1 or seeds[0].index != 0 or seeds[0].source != "seed":
        raise DiagnosisError(f"{where}: the record does not name exactly one seed sample")
    if seeds[0].frequency_key is None:
        raise DiagnosisError(f"{where}: the seed sample has no frequency row")
    return seeds[0].frequency_key, seeds[0].ts_opt_key


def _member_gates(validation: Any) -> dict[str, dict[str, Any]]:
    """Each engine's ``member_gates_for`` set applied to ``validation``."""
    result = SimpleNamespace(validation=validation)
    found: dict[str, dict[str, Any]] = {}
    for engine in ENGINES:
        level = SimpleNamespace(engine_stage=SimpleNamespace(engine=engine))
        checks = member_gates_for(level)(result)  # type: ignore[arg-type]
        found[engine] = {"checks": checks, "passed_bool": all(checks.values())}
    return found


def diagnose(record_path: Path, store_path: Path, plan: RunPlan, node_id: str) -> dict[str, Any]:
    """The diagnosis of every template the record attempted on ``node_id``.

    Raises:
        DiagnosisError: The record is of another plan; no unit or two units for one template and
            level; no unique seed row; or the row is not in the store.
    """
    raw = record_path.read_bytes()
    record = SchedulerRun.model_validate_json(raw)
    plan_sha = hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()
    if record.plan_sha256 != plan_sha:
        raise DiagnosisError(
            f"the record's plan_sha256 {record.plan_sha256[:16]} is not the plan's {plan_sha[:16]}"
        )
    bindings = {t.template_id: t for ts in plan.ts if ts.node_id == node_id for t in ts.templates}
    units = [u for u in record.ts_units if u.node_id == node_id]
    if not units:
        raise DiagnosisError(f"the record has no TS unit for node '{node_id}'")
    names = [(u.template_id, u.level_id) for u in units]
    if len(set(names)) != len(names):
        raise DiagnosisError(f"two TS units share a template and level: {names}")
    if not store_path.is_file():
        raise DiagnosisError(f"no store at {store_path}")
    found: list[dict[str, Any]] = []
    with ArtifactStore(store_path) as store:
        for unit in units:
            binding = bindings.get(unit.template_id)
            if binding is None:
                raise DiagnosisError(f"the plan binds no template '{unit.template_id}'")
            frequency_key, ts_opt_key = _gate_key(unit)
            row = _frequency_row(store, frequency_key)
            geometry = row["geometry"]
            state = MolecularState(
                symbols=list(geometry["symbols"]),
                # the row stores its coordinates as fixed-point strings on the key grid
                coordinates=[[float(x) for x in xyz] for xyz in geometry["coordinates"]],
                charge=geometry["charge"],
                spin_multiplicity=geometry["spin_multiplicity"],
                active_atom_indices=list(binding.constrained_core),
            )
            validation = validate_transition_state(
                state, row["hessian_hartree_per_bohr2"], forming_bonds=binding.forming_bonds
            )
            found.append(
                {
                    "template_id": unit.template_id,
                    "level_id": unit.level_id,
                    "validation": validation.model_dump(mode="json"),
                    "member_gates": _member_gates(validation),
                    "source": {
                        "stage_kind": "frequency",
                        "frequency_key": frequency_key,
                        "ts_opt_key": ts_opt_key,
                        "scheduler_run_sha256": hashlib.sha256(raw).hexdigest(),
                        "plan_sha256": plan_sha,
                    },
                }
            )
    head: dict[str, Any] = {"derived_offline": DERIVED, "node_id": node_id}
    return {**head, **found[0]} if len(found) == 1 else {**head, "templates": found}


def main(argv: list[str] | None = None) -> int:
    """Write the diagnosis; return 0, or 1 on a refusal (usage errors exit 2)."""
    parser = argparse.ArgumentParser(description="Re-judge a TS seed's stored frequency row.")
    for name in ("record", "store", "plan", "out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--node", required=True)
    args = parser.parse_args(argv)
    try:
        found = diagnose(args.record, args.store, load_run_plan(args.plan), args.node)
    except (DiagnosisError, OSError, ValueError, KeyError) as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(found, sort_keys=True, indent=1, allow_nan=False) + "\n", encoding="utf-8"
    )
    for entry in found.get("templates", [found]):
        verdict = entry["validation"]
        gates = {e: g["passed_bool"] for e, g in entry["member_gates"].items()}
        print(
            f"{entry['template_id']}.{entry['level_id']}: passed {verdict['passed_bool']} "
            f"reasons {verdict['reasons']} member gates {gates}"
        )
    return 0


__all__ = ["DiagnosisError", "diagnose", "main"]

if __name__ == "__main__":
    sys.exit(main())
