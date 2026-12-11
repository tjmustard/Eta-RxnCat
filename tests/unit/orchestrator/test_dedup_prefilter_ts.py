"""The TS ensemble's seed RMSD is never pre-filtered (OPR.0.10.5.6, ADR-0106).

``rmsd_to_seed`` is a recorded value, not a merge verdict: every candidate is paired with the
seed through ``EnsemblePairing.measure``, so a candidate whose moments differ from the seed's
beyond the tolerance still carries the pairing's RMSD. Mutation: the seed RMSD routed through
``compare`` (the filter) -> ``test_an_over_tolerance_member_keeps_its_rmsd_to_seed``.
"""

from pathlib import Path
from typing import Any

import pytest
import test_ts_ensemble as surface
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

from eta_rxncat.conformers import pairing as P

__all__ = ["idle_host", "surface", "tag_engine"]


def test_an_over_tolerance_member_keeps_its_rmsd_to_seed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A member the filter would call different from the seed carries the pairing's RMSD.

    The toy ensemble is too small for the exact small-moment floor to count any moment (fix round
    2), so the floor is set to 0 here: every component counts and the toy has a member over the
    tolerance. This test is about the seed-RMSD site's route, not the floor.
    """
    monkeypatch.setattr(P, "prefilter_moment_floor", lambda masses, rmsd_max: 0.0)
    measured: list[tuple[float, bool, str]] = []
    real = P.EnsemblePairing.measure

    def measure(self: P.EnsemblePairing, ref: Any, other: Any, *a: Any) -> P.Comparison:
        found = real(self, ref, other, *a)
        measured.append((found.pair.rmsd, self._skips(ref, other, a[0]), found.pair.start))
        return found

    monkeypatch.setattr(P.EnsemblePairing, "measure", measure)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    members = [m for m in run.ensemble.members if m.index != 0]
    assert members
    over = {rmsd for rmsd, skips, _ in measured if skips}
    assert over, "the toy ensemble has a candidate beyond the tolerance from the seed"
    assert all(start not in ("prefiltered", "refused") for _, _, start in measured)
    assert {m.rmsd_to_seed_angstrom for m in members} <= {rmsd for rmsd, _, _ in measured}
    assert {m.rmsd_to_seed_angstrom for m in members} & over
