"""The refined-TS topology record (v0.9.0 R4, L-3): one audit per refined member, no gate.

``refine_ts_ensemble`` runs on the TS1a_n stub surface of ``test_ts_ensemble`` as in
``test_refine_kinds``.
"""

from pathlib import Path
from typing import Any

import pytest
from test_refine_kinds import job, previous_level
from test_ts_ensemble import (
    FORMING,
    tag_engine,  # noqa: F401 - autouse: xtb_subprocess is the tag engine
)

import eta_rxncat.orchestrator.refine as refine_module
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.refine import refine_ts_ensemble
from eta_rxncat.store import ArtifactStore


def test_each_refined_member_is_audited_against_the_seed_graph(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The record holds the member's changes against the earlier level's graph, forming allowed."""
    seen: list[tuple[list[tuple[int, int]], Any]] = []
    real = refine_module.audit_structure

    def spy(reference: Any, end: Any, **kwargs: Any) -> Any:
        seen.append((sorted(reference), end))
        return real(reference, end, **kwargs)

    monkeypatch.setattr(refine_module, "audit_structure", spy)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B", "far"])
        assert previous.ensemble is not None
        outcome = refine_ts_ensemble(previous, job(), store, only_lowest_bool=False)
    assert outcome.failed_reason is None and outcome.ensemble is not None
    assert [a.index for a in outcome.topology_audits] == [s.index for s in outcome.samples]
    assert len(seen) == len(outcome.topology_audits) > 0
    for (seed_bonds, end), record in zip(seen, outcome.topology_audits, strict=True):
        gate_bonds = sorted(perceive_bonds(end))
        assert {c.atoms for c in record.audit.changes} == set(gate_bonds) ^ set(seed_bonds)
        assert record.audit.allowed_changes == sorted(FORMING)
        assert record.audit.intact_bool == (gate_bonds == seed_bonds)


def test_a_member_that_fails_a_gate_still_leaves_its_audit(tmp_path: Path) -> None:
    """The record is taken before the gates, and the failure is the existing one."""

    def failing(result: Any) -> dict[str, bool]:
        return {"mode_count": False}

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        previous = previous_level(store, ["B"])
        outcome = refine_ts_ensemble(previous, job(gate=failing), store, only_lowest_bool=False)
    assert outcome.failed_reason == "gate_failed:mode_count"
    assert [a.index for a in outcome.topology_audits] == [outcome.samples[0].index]
