r"""The loose-pucker diagnostic on proline_N (v0.10.0 R31, TJ CREST Q2 A; reported only).

Usage::

    uv run --no-sync python tests/e2e/loose_pucker_diagnostic.py --record <dir>/scheduler_run.json \
        --store <store.sqlite> --plan t5.crest.uma.plan.yaml --out <dir>

``<record>`` and ``<store>`` are the Tier 5 CREST run's: its located ``N_Anti_12`` UMA seed is
read from the store (a recomputed seed stops the diagnostic). CREST searches with only the
forming-bond atoms and the face closure frozen (R2 without the constrained core), cached under
that frozen set's own key. The starts go through the ``crest`` branch of ``search_ts_samples``
(``place_and_reset``, the post-reset check, the pre-dedup). Among the starts whose pyrrolidine has
the other pucker, the one furthest from the seed is pre-relaxed with the loose set frozen and
searched with the plan's P-RFO and TS gates.

The result never enters the Tier 5 ensemble, the selectivity or any gate. No start of the other
pucker is a reported outcome ("not_reproduced"), not a failure. Writes ``loose_pucker.json`` and,
for a TS that passes the gates, ``ts_review.json`` with its xyz and mode files.

Exit 0: reported. Exit 3: CREST failed or the seed was not in the store (stop and report).

Structures of Tier 5: Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI 10.1021/ja0464746.
Quasi-RRHO free energies: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
CREST: Pracht, P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.;
Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller, F.
J. Chem. Phys. 2024, 160, 114110, DOI 10.1063/5.0197592; its search method: Pracht, P.; Bohle,
F.; Grimme, S. Phys. Chem. Chem. Phys. 2020, 22, 7169-7192, DOI 10.1039/C9CP06869D.
"""

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from eta_rxncat.conformers import FaceDescriptorError, forming_bond_configuration, search_ts_samples
from eta_rxncat.conformers._rmsd import min_rmsds, permutations_and_atoms
from eta_rxncat.conformers.crest_sampler import CrestRunError
from eta_rxncat.conformers.ts_sampler import TSSample, frozen_atoms
from eta_rxncat.core import MolecularState, SchedulerRun
from eta_rxncat.engines import HARTREE_KCAL_MOL
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer, PRFOOptimizer
from eta_rxncat.orchestrator import TSRecipe
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan
from eta_rxncat.orchestrator.scheduler import member_gates_for
from eta_rxncat.orchestrator.species import LazyEngineGroup
from eta_rxncat.orchestrator.topology_audit import relabelled
from eta_rxncat.orchestrator.ts import TSSpec, run_transition_state
from eta_rxncat.orchestrator.ts_ensemble import (
    _crest_start_check,
    _CrestSearch,
    _PreRelax,
    chemistry_check,
    ts_crest_settings,
)
from eta_rxncat.store import ArtifactStore

NODE, TEMPLATE, LEVEL = "TS_proline_N", "N_Anti_12", "uma"
RECORD_FILE = "loose_pucker.json"
RING_TORSIONS = ((0, 6, 23, 26), (6, 23, 26, 29), (23, 26, 29, 0))
"""The three pyrrolidine torsions of the probe (seed +2, +23, -39 deg; 0-based)."""
H_BOND = (4, 11)
"""The acid H4 and O11 of the seed's hydrogen bond."""
GRIMME_2012 = "Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497"


class StopAndReport(Exception):
    """The diagnostic cannot be run; the lead is told."""


def torsion(xyz: Any, atoms: Sequence[int]) -> float:
    """The dihedral angle of four atoms, in degrees (IUPAC sign)."""
    p = np.asarray(xyz, dtype=np.float64)
    i, j, k, m = atoms
    b0, b1, b2 = p[i] - p[j], p[k] - p[j], p[m] - p[k]
    b1 = b1 / np.linalg.norm(b1)
    v = b0 - np.dot(b0, b1) * b1
    w = b2 - np.dot(b2, b1) * b1
    return float(np.degrees(np.arctan2(np.dot(np.cross(b1, v), w), np.dot(v, w))))


def other_pucker(seed: Any, coords: Any) -> bool:
    """Whether the 2nd and 3rd ring torsions both have the sign opposite to the seed's.

    The first torsion is near zero on the seed and is not used.
    """
    return all(torsion(coords, q) * torsion(seed, q) < 0 for q in RING_TORSIONS[1:])


def heavy_rmsd(
    seed: MolecularState,
    coords: Any,
    bonds: Sequence[tuple[int, int]],
    max_automorphisms: int,
) -> float:
    """Proper-rotation heavy-atom RMSD to the seed over the automorphisms of ``bonds``."""
    perms, atoms = permutations_and_atoms(seed.symbols, bonds, max_automorphisms)
    heavy = np.asarray([a for a in atoms if seed.symbols[a] != "H"], dtype=np.intp)
    reference = np.asarray(seed.coordinates, dtype=np.float64)
    found = min_rmsds(reference, [np.asarray(coords, dtype=np.float64)], perms, heavy)
    return float(found[0])


@dataclass(frozen=True)
class Selection:
    """The distinct starts as reported and the index of the one searched, if any."""

    rows: list[dict[str, Any]]
    chosen: int | None


def select_loose_start(
    seed: MolecularState,
    samples: Sequence[TSSample],
    bonds: Sequence[tuple[int, int]],
    max_automorphisms: int,
) -> Selection:
    """The other-pucker start with the largest heavy-atom RMSD to the seed (R31 step 4)."""
    rows: list[dict[str, Any]] = []
    for sample in samples:
        coords = sample.state.coordinates
        rows.append(
            {
                "source": sample.source,
                "ring_torsions_deg": [round(torsion(coords, q), 1) for q in RING_TORSIONS],
                "other_pucker_bool": other_pucker(seed.coordinates, coords),
                "heavy_rmsd_to_seed_angstrom": heavy_rmsd(seed, coords, bonds, max_automorphisms),
            }
        )
    others = [k for k, row in enumerate(rows) if row["other_pucker_bool"]]
    chosen = max(others, key=lambda k: rows[k]["heavy_rmsd_to_seed_angstrom"], default=None)
    return Selection(rows, chosen)


def loose_frozen(
    n_atoms: int, forming: Sequence[tuple[int, int]], bonds: Sequence[tuple[int, int]]
) -> list[int]:
    """The forming-bond atoms and the face closure only (R2 without core and selectivity)."""
    return list(frozen_atoms(n_atoms, forming, [], [], bonds).indices)


def _geometry(xyz: Any) -> dict[str, Any]:
    p = np.asarray(xyz, dtype=np.float64)
    return {
        "ring_torsions_deg": [round(torsion(p, q), 1) for q in RING_TORSIONS],
        "h4_o11_angstrom": float(np.linalg.norm(p[H_BOND[0]] - p[H_BOND[1]])),
    }


def diagnose(record_path: Path, store_path: Path, plan_path: Path, out: Path) -> dict[str, Any]:
    """Run the diagnostic and write ``<out>/loose_pucker.json`` (the engine runs here)."""
    plan = load_run_plan(plan_path)
    bound = bind_plan(plan)
    level = bound.levels[LEVEL]
    template = next(t for t in bound.ts[NODE].templates if t.template_id == TEMPLATE)
    options = plan.ensemble_options
    if options.sampler != "crest":
        raise StopAndReport("the plan's sampler is not 'crest'")
    record = SchedulerRun.model_validate_json(record_path.read_bytes())
    unit = next(
        u
        for u in record.ts_units
        if (u.node_id, u.template_id, u.level_id) == (NODE, TEMPLATE, LEVEL)
    )
    keys = next(s for s in unit.samples if s.index == 0)
    recipe = TSRecipe(
        name=level.level_id,
        engine_stage=level.engine_stage,
        ts_optimizer=PRFOOptimizer(),
        ts_options={},
        thermo_config=plan.graph.thermo,
        engine_runtime=dict(level.engine_runtime),
    )
    pairs = sorted((min(p), max(p)) for p in template.spec.forming_bonds)
    protected = {a for p in pairs for a in p} | set(template.spec.start.active_atom_indices)
    out.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "citation": f"quasi-RRHO free energies: {GRIMME_2012}",
        "node_id": NODE,
        "template_id": TEMPLATE,
        "level_id": LEVEL,
        "reported_only_bool": True,
    }

    def write() -> dict[str, Any]:
        text = json.dumps(report, sort_keys=True, indent=1) + "\n"
        (out / RECORD_FILE).write_text(text, encoding="utf-8")
        return report

    optimizer = GeometricOptimizer()
    group = LazyEngineGroup()
    try:
        with group.scope(), ArtifactStore(store_path) as store:
            seed_run = run_transition_state(template.spec, recipe, store)
            if seed_run.record is None or seed_run.keys.get("frequency") != keys.frequency_key:
                raise StopAndReport("the seed in the store is not the record's located seed")
            if any(seed_run.metrics[kind].rows_created for kind in ("ts_opt", "frequency")):
                raise StopAndReport("the seed was recomputed: this is not the run's store")
            seed = seed_run.record.state
            seed_bonds = [b for b in perceive_bonds(seed) if (min(b), max(b)) not in set(pairs)]
            frozen = loose_frozen(len(seed.symbols), pairs, seed_bonds)
            searcher = _CrestSearch(recipe, store, method=ts_crest_settings(options, False))
            try:
                block = searcher.run(seed, frozen)
            except CrestRunError as exc:
                raise StopAndReport(f"seed:crest_failed:{exc.code}") from exc
            sampling = search_ts_samples(
                seed,
                frozen,
                pairs,
                seed_bonds,
                options,
                crest_block=block.coordinates,
                crest_check=_crest_start_check(seed, seed_bonds, pairs, protected),
            )
            selection = select_loose_start(
                seed, sampling.samples, seed_bonds, options.max_automorphisms
            )
            report.update(
                frozen_atoms=frozen,
                crest={
                    "key": block.key,
                    "cache_hit": block.cache_hit,
                    "wall_time_s": block.wall_time_s,
                    "raw": block.n_crest_conformers,
                    "excluded_bond_changed": sampling.crest_excluded_bond_changed,
                    "excluded_clash": sampling.crest_excluded_clash,
                    "distinct": len(sampling.samples),
                    "frozen_drift_max_angstrom": sampling.crest_frozen_drift_max_angstrom,
                },
                seed=_geometry(seed.coordinates),
                starts=selection.rows,
            )
            if selection.chosen is None:
                report["outcome"] = "not_reproduced"
                return write()
            sample = sampling.samples[selection.chosen]
            report["chosen_source"] = sample.source
            pre_relax = _PreRelax(recipe, store, optimizer, frozen)
            relaxed, reason, wall = pre_relax.run(sample.state)
            report["pre_relax_wall_time_s"] = wall
            if relaxed is None:
                report.update(outcome="not_located", reason=str(reason))
                return write()
            result = run_transition_state(
                TSSpec(
                    ts_id=f"{template.spec.ts_id}:loose",
                    start=relaxed,
                    forming_bonds=template.spec.forming_bonds,
                ),
                recipe,
                store,
            )
            report["keys"] = {
                "constrained_preopt": pre_relax.last_key,
                "ts_opt": result.keys.get("ts_opt"),
                "frequency": result.keys.get("frequency"),
            }
            if result.record is None:
                report.update(outcome="not_located", reason=str(result.failed_reason))
                return write()
            gates = member_gates_for(level)(result)
            final = result.record.state
            found, changed = chemistry_check(final, seed_bonds, pairs, protected)
            if changed is None and found.rule == "h_relabel":
                final = relabelled(final, found.perm)
            try:
                face = forming_bond_configuration(final, pairs, seed_bonds)
            except FaceDescriptorError:
                face = None
            seed_face = forming_bond_configuration(seed, pairs, seed_bonds)
            passed = all(gates.values())
            report.update(
                outcome="located" if passed else "not_located",
                reason=None if passed else "gate_failed",
                gates=gates,
                same_chemistry_bool=changed is None,
                identity_rule=None if changed is not None else found.rule,
                face_equal_bool=face == seed_face,
                heavy_rmsd_to_seed_ts_angstrom=heavy_rmsd(
                    seed, final.coordinates, seed_bonds, options.max_automorphisms
                ),
                ts=_geometry(final.coordinates),
                dg_dagger_minus_seed_kcal_mol=(
                    result.record.thermo.gibbs_free_energy_hartree
                    - seed_run.record.thermo.gibbs_free_energy_hartree
                )
                * HARTREE_KCAL_MOL,
            )
            write()
            if passed:
                moved = [] if changed is not None else list(found.moved)
                _write_review(out, store, result.keys["frequency"], moved, pairs, sample.source)
    finally:
        optimizer.close()
    return report


def _write_review(
    out: Path,
    store: ArtifactStore,
    key: str,
    moved: Sequence[tuple[int, int]],
    forming: Sequence[tuple[int, int]],
    source: str,
) -> None:
    """The gated TS's ``ts_review.json`` row with its xyz and mode files (verdict left to TJ)."""
    import five_tier

    ts_id = f"{NODE}.{TEMPLATE}.{LEVEL}.loose"
    entry: dict[str, Any] = {
        "ts_id": ts_id,
        "node_id": NODE,
        "template_id": TEMPLATE,
        "level_id": LEVEL,
        "source": source,
        "reported_only_bool": True,
        "tj_verdict": "",
        "tj_note": "",
    }
    payload = five_tier._Rows(store).get("frequency", key)
    if payload is None or "hessian_hartree_per_bohr2" not in payload:
        entry["status"] = "mode_unavailable"
    else:
        entry.update(five_tier._review_mode(out, ts_id, payload, moved, forming))
    (out / "ts_review.json").write_text(
        json.dumps([entry], sort_keys=True, indent=1) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Run the diagnostic (0 reported, 3 stop-and-report)."""
    parser = argparse.ArgumentParser(description="The loose-pucker diagnostic (v0.10.0 R31).")
    parser.add_argument("--record", type=Path, required=True, help="the CREST run's record")
    parser.add_argument("--store", type=Path, required=True, help="the CREST run's store")
    parser.add_argument("--plan", type=Path, required=True, help="the Tier 5 CREST plan")
    parser.add_argument("--out", type=Path, required=True, help="where loose_pucker.json goes")
    args = parser.parse_args(argv)
    try:
        report = diagnose(
            args.record.resolve(), args.store.resolve(), args.plan.resolve(), args.out.resolve()
        )
    except StopAndReport as failure:
        print(f"STOP: {failure}")
        return 3
    print(json.dumps(report, sort_keys=True, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
