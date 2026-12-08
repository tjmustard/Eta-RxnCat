"""The ensemble records the pairing it deduplicated with (slice 09, ADR-0098; was slice 04, R12).

Slice 04 forced a heavy-only fallback through the ensemble's table builder and checked the record.
The table is gone, so the record is the pairing's: ``dedup_atoms: pairing`` with its
``DedupPairingRecord``, and nothing for an ensemble that compared nothing. The stub surface is
``test_ts_ensemble``'s (TS1a_n).
"""

from pathlib import Path

import test_ts_ensemble as surface
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

from eta_rxncat.conformers import pairing as P
from eta_rxncat.core import TSEnsemble

__all__ = ["idle_host", "surface", "tag_engine"]


def test_a_sampled_ensemble_records_the_pairing(tmp_path: Path) -> None:
    """The ensemble that merged samples says it used the pairing, with D, B and B_H."""
    run, _ = surface.ensemble(tmp_path / "f.sqlite", surface.SCRIPT_TWO_SADDLES)
    ensemble = run.ensemble
    assert ensemble.dedup_atoms == "pairing"
    record = ensemble.dedup_pairing
    assert record is not None
    assert record.displacement_max_angstrom == P.DISPLACEMENT_MAX_ANGSTROM
    assert record.guard_B_angstrom == P.GUARD_HEAVY_SPREAD_ANGSTROM
    assert record.guard_B_H_angstrom == P.GUARD_H_SPREAD_ANGSTROM
    assert record.pairs_compared > 0 and record.n_classes >= 1 and record.largest_class >= 1
    dump = ensemble.model_dump()
    assert dump["dedup_atoms"] == "pairing" and "dedup_pairing" in dump
    assert TSEnsemble.model_validate_json(ensemble.model_dump_json()) == ensemble


def test_a_seeds_only_ensemble_records_nothing(tmp_path: Path) -> None:
    """Nothing was compared, so no pairing was built and no field enters the dump."""
    options = surface.OPTIONS.model_copy(update={"seeds_only_bool": True})
    run, _ = surface.ensemble(tmp_path / "d.sqlite", options=options)
    ensemble = run.ensemble
    assert ensemble.dedup_atoms is None
    assert ensemble.dedup_pairing is None and ensemble.sampler_dedup is None
    dump = ensemble.model_dump()
    assert all(k not in dump for k in ("dedup_atoms", "dedup_pairing", "sampler_dedup"))
