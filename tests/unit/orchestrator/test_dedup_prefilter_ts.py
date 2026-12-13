"""The TS ensemble's seed RMSD is never pre-filtered (OPR.0.10.6.2, ADR-0108).

``rmsd_to_seed`` is a recorded value, not a merge verdict: every candidate is paired with the
seed through ``EnsemblePairing.measure``, so a candidate the filter would call different from the
seed still carries the pairing's RMSD. The toy's members all lie inside the RMSD bound, so
``_skips`` is forced true here: this test is about the seed-RMSD site's route, not the bound.
Mutation: the seed RMSD routed through ``compare`` (the filter) ->
``test_a_member_the_filter_would_skip_keeps_its_rmsd_to_seed``.
"""

from pathlib import Path
from typing import Any

import pytest
import test_ts_ensemble as surface
from test_ts_ensemble import idle_host, tag_engine  # noqa: F401  (autouse fixtures)

from eta_rxncat.conformers import pairing as P

__all__ = ["idle_host", "surface", "tag_engine"]


def test_a_member_the_filter_would_skip_keeps_its_rmsd_to_seed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With every pair skippable, each member still carries the pairing's RMSD to the seed."""
    monkeypatch.setattr(P.EnsemblePairing, "_skips", lambda self, ref, other, rmsd_max: True)
    measured: list[tuple[float, str]] = []
    real = P.EnsemblePairing.measure

    def measure(self: P.EnsemblePairing, ref: Any, other: Any, *a: Any) -> P.Comparison:
        found = real(self, ref, other, *a)
        measured.append((found.pair.rmsd, found.pair.start))
        return found

    monkeypatch.setattr(P.EnsemblePairing, "measure", measure)
    run, _ = surface.ensemble(tmp_path / "s.sqlite", surface.SCRIPT_TWO_SADDLES)
    members = [m for m in run.ensemble.members if m.index != 0]
    assert members and measured
    assert all(start not in ("prefiltered", "refused") for _, start in measured)
    assert {m.rmsd_to_seed_angstrom for m in members} <= {rmsd for rmsd, _ in measured}
