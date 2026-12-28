"""The Cu minimum recipe (v0.10.0 R14b, TJ Q-R1 B; reactant side per mission T15).

From the located Cu TS's imaginary mode on UMA: displace 0.10 A (largest atom) to the reactant
side, which is the end at which H79-C81 is longer (the hydride stays on Cu); minimise without
constraints; require no imaginary mode and the perceived graph of the displaced start. The minimum
seeds an ``identity: perceived_graph`` species, searched by openconf on UMA, in a plan written
here at run time. A failed check stops and reports; nothing is retried or relaxed.

Run, after ``eta-rxncat run cu_ts.uma.plan.yaml``, inside the host queue::

    python tests/e2e/cu_minimum.py --record <dir>/scheduler_run.json --store <store> --out <dir>

It writes ``<dir>/cu_min.json`` and ``data/openconf_cu/cu_min.uma.plan.yaml`` (exit 3 on a
stop-and-report); ``eta-rxncat run`` on that plan is the openconf species search.

Provenance: derived from openconf's Rowan example; no paper (``data/openconf_cu/SOURCES.md``).
Slice 05 runs it on UMA; ``tests/unit/orchestrator/test_cu_minimum.py`` proves it offline.
"""

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from five_tier import _stored_state, labelled_mode

from eta_rxncat.core import (
    LevelOfTheory,
    MolecularState,
    RunPlan,
    SchedulerRun,
    ThermoAnalysisOptions,
)
from eta_rxncat.engines import Engine
from eta_rxncat.mapping.report import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer, Optimizer
from eta_rxncat.orchestrator import build_engine
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.review.export import _Rows
from eta_rxncat.store import ArtifactStore
from eta_rxncat.thermo.modes import normal_modes
from eta_rxncat.thermo.near_tie import pick

STEP_ANGSTROM = 0.10
HC_PAIR = (79, 81)
"""The hydride's forming bond: the reactant side is where it is longer."""
DATA_DIR = Path(__file__).resolve().parent / "data" / "openconf_cu"
PLAN_FILE = "cu_min.uma.plan.yaml"
RECORD_FILE = "cu_min.json"
PROVENANCE = "derived from openconf's Rowan example; no paper"


class StopAndReport(Exception):
    """A check of the recipe failed: report it; nothing else runs."""


def _distance(xyz: np.ndarray, pair: tuple[int, int]) -> float:
    return float(np.linalg.norm(xyz[pair[0]] - xyz[pair[1]]))


def reactant_side(state: MolecularState, vector: np.ndarray) -> tuple[MolecularState, int]:
    """Return ``state`` displaced 0.10 A to the reactant side, and the mode's sign taken."""
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    step = STEP_ANGSTROM * vector / np.linalg.norm(vector, axis=1).max()
    plus, minus = xyz + step, xyz - step
    d_plus, d_minus = _distance(plus, HC_PAIR), _distance(minus, HC_PAIR)
    if d_plus == d_minus:
        raise StopAndReport("the mode does not move H79 relative to C81")
    sign = 1 if d_plus > d_minus else -1
    chosen = plus if sign == 1 else minus
    return state.model_copy(update={"coordinates": chosen.tolist()}), sign


def located_ts(
    record: SchedulerRun, store: Path, node_id: str = "cu_ts"
) -> tuple[Mapping[str, Any], list[tuple[int, int]]]:
    """The frequency row and relabel pairs of the lowest-G member of the node's TS ensemble.

    The last unit with members wins, so a refined level supersedes the one it refined.
    """
    units = [
        u
        for u in record.ts_units
        if u.node_id == node_id and u.ensemble is not None and u.ensemble.members
    ]
    if not units:
        raise StopAndReport(f"no located TS on node {node_id}")
    unit = units[-1]
    assert unit.ensemble is not None
    member = pick(unit.ensemble.members, g=lambda m: m.G_hartree, index=lambda m: m.index)
    key = next((s.frequency_key for s in unit.samples if s.index == member.index), None)
    with ArtifactStore(store) as opened:
        payload = _Rows(opened).get("frequency", key) if key else None
    if payload is None or "hessian_hartree_per_bohr2" not in payload:
        raise StopAndReport("the located TS has no stored Hessian")
    return payload, list(member.h_relabel)


def minimum_plan(state: MolecularState, levels: Sequence[LevelOfTheory]) -> RunPlan:
    """The species plan of the minimum: its own perceived graph, seeded with it."""
    dumped = state.model_dump(mode="json")
    return RunPlan.model_validate(
        {
            "schema_version": 1,
            "graph": {
                "schema_version": 1,
                "name": "openconf_cu_min",
                "nodes": [
                    {
                        "id": "cu_min",
                        "label": "Cu hydride, reactant side",
                        "kind": "reactant",
                        "priority": 1,
                        "templates": [
                            {
                                "id": "cu_min",
                                "rank": 1,
                                "components": [{"state": dumped, "count": 1}],
                            }
                        ],
                    }
                ],
            },
            "levels": [level.model_dump(mode="json") for level in levels],
            "opt_level_ids": [levels[0].id],
            "species": [
                {
                    "node_id": "cu_min",
                    "template_id": "cu_min",
                    "component_index": 0,
                    "identity": "perceived_graph",
                    "seed_geometries": [dumped],
                }
            ],
            "ts": [],
            "ensemble_options": {},
            "topology_policy": "report",
        }
    )


def cu_minimum(
    payload: Mapping[str, Any],
    moved: Sequence[tuple[int, int]],
    out: Path,
    *,
    engine: Engine,
    optimizer: Optimizer,
    levels: Sequence[LevelOfTheory],
    plan_dir: Path | None = None,
) -> Path:
    """Run the recipe from a located TS's frequency row; return the written plan's path.

    Args:
        payload: The TS's stored frequency row (geometry and Hessian).
        moved: The member's ``h_relabel`` pairs.
        out: Where ``cu_min.json`` goes.
        engine: The UMA engine (unconstrained optimization and frequency).
        optimizer: The minimizer.
        levels: The UMA plan's levels, copied into the species plan.
        plan_dir: Where ``cu_min.uma.plan.yaml`` is written; the data directory if None.

    Raises:
        StopAndReport: Not exactly one imaginary mode at the TS; an imaginary mode at the
            minimum; or a minimum whose graph is not the displaced start's. ``cu_min.json``
            holds what was found.
    """
    out.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {"provenance": PROVENANCE, "step_angstrom": STEP_ANGSTROM}

    def write() -> None:
        text = json.dumps(report, sort_keys=True, indent=1) + "\n"
        (out / RECORD_FILE).write_text(text, encoding="utf-8")

    def stop(reason: str) -> StopAndReport:
        report["stopped"] = reason
        write()
        return StopAndReport(reason)

    state, frequencies, imaginary, vector = labelled_mode(payload, moved)
    state = _stored_state(state.model_dump())
    report["ts_imaginary_cm1"] = [frequencies[k] for k in imaginary]
    if len(imaginary) != 1:
        raise stop(f"the TS has {len(imaginary)} imaginary modes, not 1")
    displaced, sign = reactant_side(state, vector)
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    report["mode_sign"] = sign
    report["h79_c81_angstrom"] = {
        "ts": _distance(xyz, HC_PAIR),
        "displaced": _distance(np.asarray(displaced.coordinates), HC_PAIR),
    }
    found = optimizer.minimize(displaced, engine).final_state
    hessian = engine.evaluate(found, forces=False, hessian=True).hessian_hartree_per_bohr2
    assert hessian is not None  # evaluate(hessian=True) guarantees it
    analysis = ThermoAnalysisOptions()
    modes = normal_modes(found.symbols, found.coordinates, hessian, analysis=analysis)
    negative = [float(f) for f in modes.frequencies_cm1 if f < -analysis.imag_tol_cm1]
    before = {tuple(sorted(p)) for p in perceive_bonds(displaced)}
    after = {tuple(sorted(p)) for p in perceive_bonds(found)}
    report.update(
        minimum=found.model_dump(mode="json"),
        minimum_imaginary_cm1=negative,
        bonds_lost=sorted(before - after),
        bonds_gained=sorted(after - before),
    )
    report["h79_c81_angstrom"]["minimum"] = _distance(np.asarray(found.coordinates), HC_PAIR)
    if negative:
        raise stop(f"the minimum has {len(negative)} imaginary modes")
    if before != after:
        raise stop("the minimum's graph is not the reactant-side displaced graph")
    write()
    seed = _stored_state(found.model_dump())
    plan = minimum_plan(seed, levels)
    path = (plan_dir or DATA_DIR) / PLAN_FILE
    header = f"# {PLAN_FILE}: written by tests/e2e/cu_minimum.py at run time; {PROVENANCE}.\n"
    body = yaml.safe_dump(plan.model_dump(mode="json"), sort_keys=False, width=100)
    path.write_text(header + body, encoding="utf-8")
    bind_plan(load_run_plan(path))
    return path


def main(argv: Sequence[str] | None = None) -> int:
    """Run the recipe on a Cu TS run's record and store (0, or 3 on a stop-and-report)."""
    parser = argparse.ArgumentParser(description="The Cu minimum recipe (v0.10.0 R14b).")
    parser.add_argument("--record", type=Path, required=True, help="the run's scheduler_run.json")
    parser.add_argument("--store", type=Path, required=True, help="the run's artifact store")
    parser.add_argument("--out", type=Path, required=True, help="where cu_min.json goes")
    parser.add_argument("--plan", type=Path, default=DATA_DIR / "cu_ts.uma.plan.yaml")
    args = parser.parse_args(argv)
    levels = load_run_plan(args.plan).levels
    record = SchedulerRun.model_validate_json(args.record.read_bytes())
    try:
        payload, moved = located_ts(record, args.store)
        path = cu_minimum(
            payload,
            moved,
            args.out,
            engine=build_engine(levels[0].engine_stage, levels[0].engine_runtime),
            optimizer=GeometricOptimizer(),
            levels=levels,
        )
    except StopAndReport as failure:
        print(f"STOP: {failure}")
        return 3
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
