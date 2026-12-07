"""Minima coverage on a species conformer record (slice 05, R17; outside touches of the lead).

The record's ``pool_size``, ``pre_dedup_survivors`` and ``lowest_is_seed_bool`` appear only for a
plan whose ``ensemble_options`` ask for the v0.10.4 records (``ensemble_records_bool``: a drift
ceiling or a CREST window). Any other plan keeps its record's bytes.

* (a) no signal: the fields are absent from the dump, through ``run_plan``;
* (b) the signal on: the three fields are populated, through the scheduler's call site and
  ``_conformer_record``;
* (c) mutation "gate removed" (``coverage_bool`` ignored in ``_conformer_record``) fails (a);
  mutation "wiring dropped" (the call site not passing ``coverage_bool``) fails (b).
"""

from pathlib import Path

import pytest
from test_scheduler import run, stubs, toy_plan  # noqa: F401  (stubs is an autouse fixture)

from eta_rxncat.core import SchedulerRun, TSEnsembleOptions

FIELDS = ("pool_size", "pre_dedup_survivors", "lowest_is_seed_bool")


def species_dumps(record: SchedulerRun) -> list[dict[str, object]]:
    """The dumped conformer record of every species unit."""
    assert record.species_conformers
    return [c.model_dump(mode="json") for c in record.species_conformers]


def test_a_plan_without_the_signal_keeps_the_record_bytes(tmp_path: Path) -> None:
    """(a): no field of the three is in any species record."""
    for dumped in species_dumps(run(toy_plan(), tmp_path / "a.sqlite")):
        assert not set(FIELDS) & set(dumped)


def test_a_plan_with_the_signal_populates_the_three_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """(b): the scheduler call site passes the plan's signal into ``_conformer_record``.

    The toy plan has no CREST binary, so the signal is forced on the options class; the call
    site reads it from the plan, which is what this test pins.
    """
    monkeypatch.setattr(TSEnsembleOptions, "ensemble_records_bool", property(lambda self: True))
    for dumped in species_dumps(run(toy_plan(), tmp_path / "b.sqlite")):
        assert set(FIELDS) <= set(dumped)
        assert isinstance(dumped["pool_size"], int) and dumped["pool_size"] >= 1
        pre = dumped["pre_dedup_survivors"]
        assert isinstance(pre, int) and 1 <= pre <= dumped["pool_size"]  # type: ignore[operator]
        assert isinstance(dumped["lowest_is_seed_bool"], bool)
