"""The synthetic old-format files of v0.10.7 slice 06 (F6). Every coordinate here is invented.

The fixtures of v0.6.0 and v0.7.0 that proved eta still reads an old record held geometry from the
papers and left in slice 06. These few files stand in for them: a few records in the old shapes,
made by this script from three- and four-atom molecules whose coordinates are made up on the spot.
They say nothing about any reaction, and each says so in its name (``synthetic_``) and its content
(``invented`` in a label or a key).

    uv run --no-sync python tests/data/old_format/make_synthetic.py [<out directory>]

The default directory is the one beside this script (``v0.6.0/`` and ``v0.7.0/`` under it). A test
runs the script again into a temporary directory and compares every file byte for byte.
"""

import json
import sys
from pathlib import Path
from typing import Any

from eta_rxncat.core import (
    EngineIdentity,
    FallbackAttempt,
    FallbackRecord,
    MolecularState,
    PathwaySelectivity,
    SelectivityResult,
    TSEnsemble,
    TSEnsembleExclusion,
)
from eta_rxncat.review.run_data import (
    RecordCandidate,
    RecordSelectivity,
    RecordSpecies,
    RunRecord,
)

INVENTED = "invented by tests/data/old_format/make_synthetic.py; no paper, no reaction"


def toy_state(shift: float) -> MolecularState:
    """Four atoms with made-up coordinates (a bent chain), shifted along x by ``shift``."""
    return MolecularState(
        symbols=["C", "C", "H", "H"],
        coordinates=[
            [shift + 0.0, 0.0, 0.0],
            [shift + 1.5, 0.25, 0.0],
            [shift - 0.5, 1.0, 0.5],
            [shift + 2.0, -0.75, 0.5],
        ],
        charge=0,
        spin_multiplicity=1,
    )


def ensemble() -> TSEnsemble:
    """A failed ensemble (the shape of ``test_seed_check_models.ensemble``) with one exclusion."""
    return TSEnsemble.model_validate(
        {
            "pathway": "endo",
            "temperature_k": 298.15,
            "reactant_key": [["C=C", 1]],
            "recipe_identity": {"name": "xtb_subprocess", "version": "6.8.0"},
            "failed_reason": "seed:bond_changed:ts",
            "excluded": [
                TSEnsembleExclusion.model_validate(
                    {
                        "index": 1,
                        "source": "perturb:0",
                        "reason": "seed_clash",
                        "pre_relax_wall_time_s": 0.0,
                    }
                ).model_dump(mode="json")
            ],
        }
    )


def fallback() -> FallbackRecord:
    """One fallen-through attempt."""
    return FallbackRecord(
        node_id="invented_ts",
        attempts=[
            FallbackAttempt.model_validate(
                {"template_id": "t", "rank": 1, "outcome": "fell_through", "wall_time_s": 0.0}
            )
        ],
        stop_reason="invented",
    )


def run_record(shift: float, ratio: float) -> RunRecord:
    """A v0.7.0-shaped run record: two species, one candidate, one selectivity result."""
    engine = EngineIdentity(name="xtb_subprocess", version="6.8.0")
    gap = 1.0
    result = SelectivityResult(
        ddG_dagger_kcal_mol=gap,
        signed_ddG_dagger_kcal_mol={"exo_vs_endo": gap},
        ratio=ratio,
        selectivity_percent=100.0 * (ratio - 1.0) / (ratio + 1.0),
        kind="de",
        major_pathway="endo",
        temperature_k=298.15,
        per_pathway={
            "endo": PathwaySelectivity(
                G_pathway_hartree=-1.0, n_members=3, n_excluded=0, fraction=0.5
            ),
            "exo": PathwaySelectivity(
                G_pathway_hartree=-0.998, n_members=3, n_excluded=0, fraction=0.5
            ),
        },
    )
    return RunRecord(
        species=[
            RecordSpecies(species_id="a", label="invented species a", state=toy_state(shift)),
            RecordSpecies(species_id="b", label="invented species b", state=toy_state(shift + 5.0)),
        ],
        candidates=[RecordCandidate(candidate_id="invented", entry_ids_by_site={"s": "e"})],
        selectivity=[RecordSelectivity(candidate_id="invented", engine=engine, result=result)],
    )


def document(parts: dict[str, Any]) -> str:
    """The text of a non-run-record file: the writer of the v0.6.0 and v0.7.0 records."""
    return json.dumps({"invented": INVENTED, **parts}, indent=2, sort_keys=True) + "\n"


def files() -> dict[str, str]:
    """Relative path -> text of every synthetic file."""
    dumped = ensemble().model_dump(mode="json")
    return {
        "v0.6.0/synthetic_v060_ensemble.json": document({"ensemble": dumped}),
        "v0.7.0/synthetic_v070_ensemble_and_fallback.json": document(
            {"ensemble": dumped, "fallback": fallback().model_dump(mode="json")}
        ),
        # the v0.7.0 writer: ``RunRecord.model_dump_json(indent=1)``, one newline at the end
        "v0.7.0/synthetic_v070_a.runrecord.json": run_record(0.0, 2.5).model_dump_json(indent=1)
        + "\n",
        "v0.7.0/synthetic_v070_b.runrecord.json": run_record(3.0, 7.0).model_dump_json(indent=1)
        + "\n",
    }


def main(argv: list[str] | None = None) -> int:
    """Write the files."""
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).resolve().parent
    for name, text in files().items():
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    print(f"wrote {len(files())} files under {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
