"""v0.10.1 on v0.10.0: a seeds-only run records and exports ``sampler_used: seeds_only``.

Without a value of its own the field is ``None``, which v0.10.0 reads as a legacy ETKDG run.
Stored rows written without the field still read as ETKDG.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orchestrator"))

import test_scheduler as sch  # noqa: E402
from test_scheduler import stubs  # noqa: E402, F401  (an autouse fixture)
from test_seeds_only_window import seeded_toy  # noqa: E402

from eta_rxncat.core import TSEnsembleOptions  # noqa: E402
from eta_rxncat.review import canonical_run_data_json, export_scheduler_run  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402


def test_a_seeds_only_run_says_so_in_its_records_and_export(tmp_path: Path) -> None:
    """Species records, TS ensembles and the review document all say ``seeds_only``."""
    base = seeded_toy(seeded=True)
    options = base.ensemble_options.model_dump() | {"seeds_only_bool": True}
    plan = base.model_copy(update={"ensemble_options": TSEnsembleOptions.model_validate(options)})
    run = sch.run(plan, tmp_path / "s.sqlite")

    records = run.species_conformers
    assert records and {r.sampler_used for r in records} == {"seeds_only"}
    units = [u for u in run.ts_units if u.ensemble is not None]
    assert units and {u.ensemble.sampler_used for u in units} == {"seeds_only"}

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        data = export_scheduler_run(run, plan, store)
    assert data.conformers is not None
    assert {s.sampler_used for s in data.conformers} == {"seeds_only"}
    assert data.candidates and {c.sampler_used for c in data.candidates} == {"seeds_only"}
    assert b"etkdg" not in canonical_run_data_json(data)


def test_a_record_without_the_field_still_reads_as_etkdg(tmp_path: Path) -> None:
    """Rows stored before the field existed keep their reading and their bytes."""
    run = sch.run(seeded_toy(seeded=True), tmp_path / "s.sqlite")
    record = run.species_conformers[0]
    legacy = type(record).model_validate(record.model_dump(exclude={"sampler_used"}))
    assert legacy.sampler_used is None and legacy.sampler == "etkdg"
    assert "sampler_used" not in legacy.model_dump()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__]))
