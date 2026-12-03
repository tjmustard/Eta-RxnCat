"""Shared helpers of the case-study tests: copy a synthetic case, mutate it, fake its runs."""

import copy
import hashlib
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from eta_rxncat.core import SchedulerRun
from eta_rxncat.core.run_plan_models import EnergeticSpanResult, GraphNodeResult
from eta_rxncat.orchestrator.reporting import (
    RunPair,
    plan_digest,
    summarize,
    summary_text,
)
from eta_rxncat.orchestrator.run_plan import load_run_plan

DATA = Path(__file__).resolve().parent / "data"
FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "v0.8.0"

Manifest = dict[str, Any]
Mutation = Callable[[Manifest], None]

ENERGIES: dict[str, dict[str, float]] = {
    "cyclobutene": {"uma": -155.0, "gfn2": -11.50},
    "cyclopentadiene": {"uma": -194.0, "gfn2": -13.60},
    "TS1b_n": {"uma": -348.955, "gfn2_x": -25.000},
    "TS1b_x": {"uma": -348.950, "gfn2_x": -24.998},
}
"""Fake free energies (Eh): TS1b_n sits 0.045 Eh above the two reactants at ``uma``."""


def copy_data(tmp_path: Path) -> Path:
    """A private copy of the synthetic data (with its README) under ``tmp_path``."""
    target = tmp_path / "data"
    shutil.copytree(DATA, target)
    return target


def mutated(tmp_path: Path, mutation: Mutation, case: str = "formulas") -> Path:
    """A copy of ``case`` with ``mutation`` applied to its manifest."""
    path = copy_data(tmp_path) / case / "case.yaml"
    manifest = yaml.safe_load(path.read_text(encoding="utf-8"))
    manifest = copy.deepcopy(manifest)
    mutation(manifest)
    path.write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return path


def entry(items: list[Manifest], item_id: str) -> Manifest:
    """The item of a manifest list with id ``item_id``."""
    return next(item for item in items if item["id"] == item_id)


def row(manifest: Manifest, row_id: str) -> Manifest:
    """A literature row."""
    return entry(manifest["literature"], row_id)


def comparison(manifest: Manifest, comparison_id: str) -> Manifest:
    """A comparison."""
    return entry(manifest["comparisons"], comparison_id)


def structure(manifest: Manifest, structure_id: str) -> Manifest:
    """A structure."""
    return entry(manifest["structures"], structure_id)


def fake_run(plan_path: Path, *, selectivity: float | None = 1.1) -> RunPair:
    """A ``SchedulerRun`` of the plan with fake energies, cycle and selectivity.

    The real fixture record supplies the shape; the energies, the digest, the cycle and the
    signed ΔΔG‡ are replaced. Nothing is written by hand: the summary comes from the real writer.
    """
    plan = load_run_plan(plan_path)
    levels = {level.id for level in plan.levels}
    base = SchedulerRun.model_validate_json(
        (FIXTURES / "t4_pruned.uma" / "scheduler_run.json").read_bytes()
    )
    nodes = {
        node_id: GraphNodeResult(
            node_id=node_id,
            status="computed",
            template_id_used=None,
            fallback=None,
            g_hartree_by_level={k: v for k, v in ENERGIES.get(node_id, {}).items() if k in levels},
            reason_code=None,
        )
        for node_id in base.nodes
    }
    assert base.selectivity is not None
    result = None
    if selectivity is not None:
        result = base.selectivity.model_copy(
            update={"signed_ddG_dagger_kcal_mol": {"minor_vs_major": selectivity}}
        )
    cycle = EnergeticSpanResult(
        cycle_id="c1",
        energy_level_id=sorted(levels)[0],
        temperature_k=298.15,
        delta_g_rxn_kcal_mol=-9.5,
        g_rel_kcal_mol_by_state={},
        energetic_span_kcal_mol=20.0,
        tdi_node_id=None,
        tdts_node_id=None,
        tdts_before_tdi_bool=None,
        tof_span_per_s=None,
        tof_sos_per_s=None,
        x_tof_by_state={},
        refused_reason=None,
        notes_codes=[],
    )
    run = base.model_copy(
        update={
            "plan_sha256": plan_digest(plan),
            "nodes": nodes,
            "selectivity": result,
            "cycles": {"c1": cycle},
        }
    )
    file_sha = hashlib.sha256(run.model_dump_json().encode()).hexdigest()
    return RunPair(run, plan, file_sha)


def write_summaries(out: Path, case_dir: Path, **kwargs: Any) -> list[Path]:
    """``uma.json`` and ``gfn2.json``: one real-writer summary per synthetic plan."""
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name in ("uma", "gfn2"):
        pair = fake_run(case_dir / "plans" / f"{name}.plan.json", **kwargs)
        path = out / f"{name}.json"
        path.write_text(summary_text(summarize([pair])), encoding="utf-8")
        paths.append(path)
    return paths
