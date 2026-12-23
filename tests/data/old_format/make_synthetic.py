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

The default directory is the one beside this script (``v0.6.0/`` and ``v0.7.0/`` under it). A test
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
from eta_rxncat.review.run_data import RunRecord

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
