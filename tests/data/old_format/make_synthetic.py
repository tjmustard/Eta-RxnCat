"""The synthetic old-format files of v0.10.7 slice 06 (F6). Every value here is invented.

The fixtures of v0.6.0 and v0.7.0 that proved eta still reads an old record held geometry from the
papers and left in slice 06. These files stand in for them. Each is built as a plain dictionary
in the old layout (the key names of the old records): an ensemble with ``members[]``,
``merges[]``, ``excluded[]`` and ``options``; a run record with ``species[]``,
``candidates[].records[]``, ``gates[]``, ``runs[]`` (``samples[]``, ``endpoints[]``, ``fallback``,
``ensemble``) and ``selectivity[]``. None of the optional fields that came later is present
(``bond_motion`` on a member, ``bond_motion_by_template`` on a run, the overlap fields, and so
on), which is what makes the files old: a loader that wrote one of them back with ``null`` or
``{}`` would change the bytes.

The molecules are four-atom toys with made-up coordinates and made-up numbers. They say nothing
about any reaction, and each file says so in its name (``synthetic_``) and its content
(``invented``).

    uv run --no-sync python tests/data/old_format/make_synthetic.py [<out directory>]

The default directory is the one beside this script (``v0.6.0/``, ``v0.7.0/`` and ``v0.9.0/`` under
it). The v0.9.0 file (v0.10.7 slice 10) is a ``run_data.json`` in the v0.9.0 layout. A test
runs the script again into a temporary directory and compares every file byte for byte. The script
refuses to write a file whose plain dictionary the model would change: a file here is exactly what
the model writes back.
"""

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from eta_rxncat.core import FallbackRecord, TSEnsemble, TSEnsembleExclusion
from eta_rxncat.review.export import canonical_run_data_json
from eta_rxncat.review.run_data import RunData, RunRecord

INVENTED = "invented by tests/data/old_format/make_synthetic.py; no paper, no reaction"
ENGINE = {"name": "xtb_subprocess", "model": "invented-model", "version": "6.8.0"}
OPTIONS = {
    "n_embed": 4,
    "n_perturb": 4,
    "perturb_sigma_angstrom": 0.1,
    "rmsd_dedup_angstrom": 0.25,
    "pre_dedup_rmsd_angstrom": 0.05,
    "energy_window_kcal_mol": 3.0,
    "flag_dG_kcal_mol": 0.5,
    "max_automorphisms": 1000,
    "max_research": 2,
    "random_seed": 7,
}


def sha(label: str) -> str:
    """A made-up digest: the sha256 of an invented label."""
    return hashlib.sha256(f"invented:{label}".encode()).hexdigest()


def member(index: int, source: str, g: float, weight: float, shift: float) -> dict[str, Any]:
    """A member in the old layout: no overlap fields, no ``initial_mode``, no ``bond_motion``."""
    return {
        "index": index,
        "source": source,
        "start_sha256": sha(f"member{index}"),
        "G_hartree": g,
        "degeneracy": 1 + index % 2,
        "rmsd_to_seed_angstrom": round(0.05 * index + shift, 3),
        "face": [1, -1],
        "validation_passed_bool": True,
        "weight": weight,
        "pre_relax_wall_time_s": None if index == 0 else 0.5 * index,
    }


def ensemble_plain(pathway: str, failed: bool = False) -> dict[str, Any]:
    """An ensemble in the old layout: three members, one merge, one exclusion."""
    members = (
        []
        if failed
        else [
            member(0, "seed", -10.001, 0.5, 0.0),
            member(1, "perturb:0", -10.0008, 0.3, 0.01),
            member(2, "fragment_embed:0", -10.0006, 0.2, 0.02),
        ]
    )
    return {
        "pathway": pathway,
        "temperature_k": 298.15,
        "reactant_key": [["C=C", 1], ["C=CC=C", 1]],
        "recipe_identity": dict(ENGINE),
        "members": members,
        "excluded": [
            {
                "index": 3,
                "source": "perturb:1",
                "reason": "seed_clash",
                "pre_relax_wall_time_s": None,
            }
        ],
        "merges": []
        if failed
        else [{"kept_index": 0, "merged_index": 4, "rmsd_angstrom": 0.04, "dG_kcal_mol": 0.2}],
        "flagged_merges": [],
        "options": dict(OPTIONS),
        "G_pathway_hartree": None if failed else -10.0009,
        "failed_reason": "seed:bond_changed:ts" if failed else None,
    }


def fallback_plain() -> dict[str, Any]:
    """A fallback record: two attempts, the second chosen."""
    return {
        "node_id": "invented_ts",
        "attempts": [
            {
                "template_id": "t1",
                "rank": 1,
                "outcome": "fell_through",
                "reason": "invented",
                "wall_time_s": 0.0,
            },
            {
                "template_id": "t2",
                "rank": 2,
                "outcome": "chosen",
                "reason": None,
                "wall_time_s": 1.5,
            },
        ],
        "chosen_template_id": "t2",
        "stop_reason": None,
    }


def state_plain(shift: float) -> dict[str, Any]:
    """Four atoms with made-up coordinates (a bent chain), shifted along x by ``shift``."""
    return {
        "symbols": ["C", "C", "H", "H"],
        "coordinates": [
            [shift + 0.0, 0.0, 0.0],
            [shift + 1.5, 0.25, 0.0],
            [shift - 0.5, 1.0, 0.5],
            [shift + 2.0, -0.75, 0.5],
        ],
        "charge": 0,
        "spin_multiplicity": 1,
        "active_atom_indices": [],
        "metadata": {},
    }


def run_plain(candidate: str, pathway: str, species: str, shift: float) -> dict[str, Any]:
    """One candidate x pathway x engine unit in the old layout (no ``bond_motion_by_template``)."""
    return {
        "candidate_id": candidate,
        "pathway": pathway,
        "engine": dict(ENGINE),
        "optimizers": [{"name": "geometric", "version": "1.0"}],
        "species_id": species,
        "analysis": {
            "imag_tol_cm1": 50.0,
            "sym_tol_angstrom": 0.1,
            "linear_tol_angstrom": 0.01,
            "max_automorphisms": 1000,
        },
        "fallback": fallback_plain(),
        "ensemble": ensemble_plain(pathway),
        "stall_cap_reached_bool": False,
        "dG_dagger_kcal_mol": 20.0 + shift,
        "samples": [
            {
                "sample_index": i,
                "source": ("seed" if i == 0 else f"perturb:{i - 1}"),
                "species_id": species,
                "template_id": "t2",
                "pre_relax_key": None if i == 0 else sha(f"pre{i}"),
                "ts_opt_key": sha(f"ts{i}"),
                "frequency_key": sha(f"freq{i}"),
            }
            for i in range(3)
        ],
        "endpoints": [
            {
                "species_id": "a",
                "opt_keys": [sha("opt-a")],
                "frequency_keys": [sha("freq-a")],
                "frequency_dispositions": [
                    {
                        "frequency_key": sha("freq-a"),
                        "kind": "kept",
                        "reason": None,
                        "superseded_by_key": None,
                    }
                ],
            }
        ],
        "validation": {
            "imag_tol_cm1": 50.0,
            "cutoff_cm1": -300.0,
            "forming_distance_min_angstrom": 1.5,
            "forming_distance_max_angstrom": 3.0,
            "min_forming_stretch_overlap": 0.5,
            "min_active_core_ke_fraction": 0.6,
        },
    }


def run_record_plain(shift: float, ratio: float) -> dict[str, Any]:
    """A v0.7.0-shaped run record: two species, one candidate, two runs, gates, one result."""
    species = [
        {"species_id": "a", "label": "invented species a", "state": state_plain(shift)},
        {"species_id": "b", "label": "invented species b", "state": state_plain(shift + 5.0)},
    ]
    per_pathway = {
        name: {"G_pathway_hartree": g, "n_members": 3, "n_excluded": 0, "fraction": 0.5}
        for name, g in (("endo", -1.0), ("exo", -0.998))
    }
    return {
        "record_version": 1,
        "species": species,
        "candidates": [
            {
                "candidate_id": "invented",
                "entry_ids_by_site": {"s": "e"},
                "records": [
                    {
                        "node_id": "invented_ts",
                        "entry_id": "e",
                        "site_id": "s",
                        "template_id": "t2",
                        "status": "ok",
                        "reason": None,
                        "chosen_order_index": 0,
                        "alignment_rmsd_angstrom": 0.1,
                        "close_contact_count": 0,
                        "min_interatomic_distance_angstrom": 1.1,
                        "order_rmsds_angstrom": [0.1, 0.2],
                        "product_charge": 0,
                        "product_multiplicity": 1,
                        "whole_input_charge_sum_holds_bool": True,
                        "mapped_forming_bonds": [[0, 1]],
                        "constrained_core_product_indices": [0, 1],
                        "index_map": [["template", 0], ["fragment", 1]],
                    }
                ],
            }
        ],
        "runs": [
            run_plain("invented", "endo", "a", shift),
            run_plain("invented", "exo", "b", shift + 1.0),
        ],
        "selectivity": [
            {
                "candidate_id": "invented",
                "engine": dict(ENGINE),
                "result": {
                    "ddG_dagger_kcal_mol": 1.0,
                    "signed_ddG_dagger_kcal_mol": {"exo_vs_endo": 1.0},
                    "ratio": ratio,
                    "selectivity_percent": 100.0 * (ratio - 1.0) / (ratio + 1.0),
                    "kind": "de",
                    "major_pathway": "endo",
                    "temperature_k": 298.15,
                    "pruning": None,
                    "per_pathway": per_pathway,
                },
            }
        ],
        "gates": [
            {
                "gate_id": "invented_gate",
                "unit_ref": {
                    "candidate_id": "invented",
                    "pathway": "endo",
                    "engine": dict(ENGINE),
                },
                "pass_bool": True,
                "value": None,
                "unit": None,
                "threshold": None,
                "detail_code": None,
            }
        ],
    }


RD_ENGINE = "xtb_subprocess|invented-1|none"
RD_THERMO = "thermo:20.0:0.05:0.001:1000"


def rd_frequency(species: str) -> str:
    """The id of a species' frequency entry in the synthetic v0.9.0 document."""
    return f"frequency:{species}:{sha('freq-' + species)}"


def rd_trajectory(species: str, kind: str) -> str:
    """The id of a species' trajectory entry in the synthetic v0.9.0 document."""
    return f"{kind}:{species}:{sha('traj-' + species + kind)}"


def rd_modes(species: str, shift: float, imaginary: bool) -> dict[str, Any]:
    """A completed frequency entry: six made-up modes for the four atoms, one imaginary or none."""
    freqs = [150.0, 400.0, 900.0, 1500.0, 3000.0, 3100.0]
    modes = []
    if imaginary:
        freqs[0] = -250.0
        modes = [
            {
                "frequency_cm1": -250.0,
                "displacements_angstrom": [
                    [0.0, 0.0, 0.5],
                    [0.0, 0.0, -0.5],
                    [0.25, 0.0, 0.0],
                    [-0.25, 0.0, 0.0],
                ],
            }
        ]
    return {
        "status": "completed",
        "frequency_id": rd_frequency(species),
        "species_id": species,
        "stage_key": sha("freq-stage-" + species),
        "coordinates_angstrom": state_plain(shift)["coordinates"],
        "frequencies_cm1": freqs,
        "n_imaginary": 1 if imaginary else 0,
        "imag_tol_cm1": 20.0,
        "imaginary_modes": modes,
    }


def rd_trajectory_entry(species: str, kind: str, label: str, shift: float) -> dict[str, Any]:
    """A stored trajectory of two frames with made-up energies."""
    coordinates = state_plain(shift)["coordinates"]
    return {
        "status": "stored",
        "trajectory_id": rd_trajectory(species, kind),
        "kind": kind,
        "species_id": species,
        "label": label,
        "stage_key": sha("traj-stage-" + species + kind),
        "frames": [
            {
                "coordinates_angstrom": coordinates,
                "energy_hartree": -1.0 - 0.001 * i,
                "max_gradient_hartree_per_bohr": 0.01 / (i + 1),
                "accepted_bool": True,
                "ladder_step": "tric",
            }
            for i in range(2)
        ],
        "n_frames_total": 2,
        "decimation_stride": 1,
        "convergence": {
            "converged_bool": True,
            "failed_code": None,
            "n_steps": 2,
            "n_engine_calls": 3,
            "final_energy_hartree": -1.001,
            "final_max_gradient_hartree_per_bohr": 0.005,
            "recovery_steps": [],
        },
    }


def run_data_plain() -> dict[str, Any]:
    """A v0.9.0-shaped ``run_data.json``: four-atom toys, made-up numbers, no later field.

    It has the twelve top-level keys of a v0.9.0 document and none of the sections that came after
    (``case``). Every optional field that came later is absent, so the writer must leave it out.
    """
    shifts = {"R": 0.0, "TSn": 3.0, "P": 6.0}
    ts_freq, ts_traj = rd_frequency("TSn"), rd_trajectory("TSn", "ts_search")
    return {
        "schema_version": 1,
        "provenance": {
            "eta_version": "0.9.0",
            "store_file_name": "invented.sqlite",
            "engines": [
                {
                    "engine_id": RD_ENGINE,
                    "name": "xtb_subprocess",
                    "version": "invented-1",
                    "model": None,
                }
            ],
            "optimizers": [{"name": "geometric", "version": "1.0"}],
            "thermo_options": [
                {
                    "thermo_options_id": RD_THERMO,
                    "imag_tol_cm1": 20.0,
                    "sym_tol_angstrom": 0.05,
                    "linear_tol_angstrom": 0.001,
                    "max_automorphisms": 1000,
                }
            ],
            "stage_keys": [
                {"stage_kind": kind, "stage_key": sha("stage-" + kind)}
                for kind in ("constrained_preopt", "ts_opt", "frequency", "geometry_opt")
            ],
        },
        "species": [
            {
                "species_id": name,
                "label": f"invented species {name}",
                "symbols": ["C", "C", "H", "H"],
                "coordinates_angstrom": state_plain(shift)["coordinates"],
                "charge": 0,
                "spin_multiplicity": 1,
                "active_atom_indices": [],
            }
            for name, shift in shifts.items()
        ],
        "frequencies": [
            rd_modes(name, shift, imaginary=name == "TSn") for name, shift in shifts.items()
        ],
        "trajectories": [
            rd_trajectory_entry("R", "endpoint_opt", "R", 0.0),
            rd_trajectory_entry("TSn", "ts_search", "TSn", 3.0),
        ],
        "candidates": [
            {
                "candidate_entry_id": f"invented|endo|{RD_ENGINE}",
                "candidate_id": "invented",
                "entry_ids_by_site": {},
                "pathway": "endo",
                "node_id": "TSn",
                "engine_id": RD_ENGINE,
                "thermo_options_id": RD_THERMO,
                "species_id": "TSn",
                "charge": 0,
                "spin_multiplicity": 1,
                "template_rank_used": 2,
                "chosen_template_id": "t2",
                "stop_reason_code": None,
                "fallback_attempts": [
                    {
                        "template_id": "t1",
                        "rank": 1,
                        "outcome": "fell_through",
                        "reason_code": "seed:ts_validation_failed",
                    },
                    {"template_id": "t2", "rank": 2, "outcome": "chosen", "reason_code": None},
                ],
                "graft_refusals": [],
                "dG_dagger_kcal_mol": 20.5,
                "ddG_dagger_kcal_mol": 1.0,
                "graft_rmsd_angstrom": None,
                "stall_cap_reached_bool": False,
                "members": [
                    {
                        "member_index": 0,
                        "source": "seed",
                        "weight_fraction": 1.0,
                        "gibbs_free_energy_hartree": -1.0,
                        "degeneracy": 1,
                        "rmsd_to_seed_angstrom": 0.0,
                        "frequency_id": ts_freq,
                        "trajectory_ids": [ts_traj],
                    }
                ],
                "frequency_ids": [ts_freq],
                "trajectory_ids": [ts_traj],
                "endpoint_frequency_ids": [rd_frequency("R")],
                "endpoint_trajectory_ids": [rd_trajectory("R", "endpoint_opt")],
                "sample_dispositions": [
                    {
                        "template_id": "t2",
                        "sample_index": 0,
                        "source": "seed",
                        "frequency_id": ts_freq,
                        "kind": "member",
                        "reason_code": None,
                        "merged_into_index": None,
                        "weight_fraction": 1.0,
                        "clash": None,
                        "bonds_formed": None,
                        "bonds_broken": None,
                        "identity": {
                            "n_imaginary": 1,
                            "imaginary_frequency_cm1": -250.0,
                            "forming_overlap": 0.75,
                            "active_core_ke_fraction": 0.8,
                            "forming_distances": [{"i": 0, "j": 1, "distance_angstrom": 2.0}],
                            "in_phase_bool": True,
                            "passed_bool": True,
                            "reason_codes": [],
                        },
                    },
                    {
                        "template_id": "t1",
                        "sample_index": 0,
                        "source": "seed",
                        "frequency_id": None,
                        "kind": "fell_through",
                        "reason_code": "seed:ts_validation_failed",
                        "merged_into_index": None,
                        "weight_fraction": None,
                        "clash": None,
                        "bonds_formed": None,
                        "bonds_broken": None,
                        "identity": None,
                    },
                ],
                "endpoint_dispositions": [
                    {
                        "frequency_id": rd_frequency("R"),
                        "kind": "kept",
                        "reason_code": None,
                        "superseded_by_frequency_id": None,
                    }
                ],
            }
        ],
        "gates": [],
        "network": {
            "nodes": [
                {
                    "id": name,
                    "kind": kind,
                    "tier": tier,
                    "pathway": None if kind == "reactant" else "endo",
                    "status": "computed",
                    "template_id_used": "t2" if kind == "transition_state" else None,
                    "g_hartree_by_level": {"low": -1.0 - 0.01 * tier},
                }
                for tier, (name, kind) in enumerate(
                    [("R", "reactant"), ("TSn", "transition_state"), ("P", "product")], start=1
                )
            ],
            "edges": [{"source": "R", "target": "TSn"}, {"source": "TSn", "target": "P"}],
            "tiers": [{"tier": 1, "node_ids": ["R", "TSn"]}, {"tier": 2, "node_ids": ["P"]}],
            "pruning": [
                {
                    "rule_id": "gap",
                    "pathways": ["endo", "exo"],
                    "ddG_dagger_kcal_mol": 1.0,
                    "signed_ddG_dagger_kcal_mol": {"exo_vs_endo": 1.0},
                    "threshold_kcal_mol": 3.0,
                    "pruned_node_ids": [],
                    "reason_code": "ddG_dagger_not_above_threshold",
                }
            ],
        },
        "cycles": [],
        "run_summary": {
            "task_counts": {"computed": 5, "cached": 1},
            "rows_created": 5,
            "cache_hits": 1,
            "engine_calls": 9,
            "inert_pruning_rule_ids": [],
            "stalls": [],
        },
        "topology": [
            {
                "node_id": "R",
                "template_id": None,
                "component_index": 0,
                "level_id": "low",
                "stage_kind": "geometry_opt",
                "member_index": 0,
                "check": "after_optimize",
                "role": "species_member",
                "start_matches_declared_bool": True,
                "intact_bool": True,
                "n_bonds_reference": 3,
                "n_bonds_end": 3,
                "fragments_reference": 1,
                "fragments_end": 1,
                "changes": [],
                "allowed_changes": [],
                "disposition": "kept",
                "reason_code": None,
            }
        ],
        "conformers": [
            {
                "species_id": "R",
                "level_id": "low",
                "temperature_k": 298.15,
                "weights_recorded_bool": True,
                "members": [
                    {
                        "member_index": 0,
                        "g_rel_kcal_mol": 0.0,
                        "boltzmann_weight": 1.0,
                        "disposition": "kept",
                        "frequency_id": rd_frequency("R"),
                    }
                ],
            }
        ],
    }


def run_data_text(plain: dict[str, Any]) -> str:
    """A run-data document's text as the exporter writes it: its canonical bytes, then a newline."""
    checked(plain, RunData)
    return canonical_run_data_json(RunData.model_validate(plain)).decode("utf-8") + "\n"


def checked(plain: dict[str, Any], model: Any) -> dict[str, Any]:
    """``plain`` in the model's key order; refuses a dictionary the model would change."""
    written = json.loads(model.model_validate(plain).model_dump_json())
    if written != plain:
        raise ValueError(
            f"the model changes the plain dictionary: {sorted(set(written) ^ set(plain))}"
        )
    return written


def document(parts: dict[str, Any]) -> str:
    """The text of a non-run-record file, written as the old fixtures were."""
    return json.dumps({"invented": INVENTED, **parts}, indent=2, sort_keys=True) + "\n"


def run_text(plain: dict[str, Any]) -> str:
    """A run record's text as its writer makes it: ``model_dump_json(indent=1)`` and a newline."""
    checked(plain, RunRecord)
    return RunRecord.model_validate(plain).model_dump_json(indent=1) + "\n"


def files() -> dict[str, str]:
    """Relative path -> text of every synthetic file."""
    endo = checked(ensemble_plain("endo"), TSEnsemble)
    exo_failed = checked(ensemble_plain("exo", failed=True), TSEnsemble)
    exclusion = checked(ensemble_plain("endo")["excluded"][0], TSEnsembleExclusion)
    fallback = checked(fallback_plain(), FallbackRecord)
    return {
        "v0.6.0/synthetic_v060_ensemble.json": document(
            {"ensembles": {"endo": endo, "exo": exo_failed}, "exclusion": exclusion}
        ),
        "v0.7.0/synthetic_v070_ensemble_and_fallback.json": document(
            {"ensemble": endo, "fallback": fallback}
        ),
        "v0.7.0/synthetic_v070_a.runrecord.json": run_text(run_record_plain(0.0, 2.5)),
        "v0.7.0/synthetic_v070_b.runrecord.json": run_text(run_record_plain(3.0, 7.0)),
        "v0.9.0/synthetic_v090_run_data.json": run_data_text(run_data_plain()),
    }


def main(argv: list[str] | None = None) -> int:
    """Write the files."""
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).resolve().parent
    texts = files()
    for name, text in texts.items():
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    print(f"wrote {len(texts)} files under {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
