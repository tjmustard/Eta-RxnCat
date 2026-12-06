"""TS topology records (v0.9.0 R4, R5, L-3): record only, equal to the TS gate's own bond sets.

The stub surface and scripts are ``test_ts_ensemble``'s. The audit adds a record per searched
sample; no exclusion, code or result moves.
"""

from pathlib import Path
from typing import Any

import pytest
from test_ts_ensemble import (  # noqa: F401  (fixtures and helpers)
    CORE,
    EXPECTED,
    FORMING,
    OPTIONS,
    REACTANTS,
    SCRIPT_REASONS,
    TagRelax,
    ensemble,
    gates,
    idle_host,
    reasons,
    recipe,
    seed_spec,
    tag_engine,
)

import eta_rxncat.orchestrator.ts_ensemble as module
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.orchestrator.ts_ensemble import run_ts_ensemble_detailed
from eta_rxncat.store import ArtifactStore


def test_every_searched_sample_is_audited_and_the_exclusions_are_unchanged(tmp_path: Path) -> None:
    """R5: the exclusion set is the existing suite's; each searched sample has an audit."""
    run, _ = ensemble(tmp_path / "s.sqlite", SCRIPT_REASONS)
    assert reasons(run.ensemble) == EXPECTED
    assert [m.index for m in run.ensemble.members] == [0, 13]
    audited = [a.index for a in run.topology_audits]
    assert audited == sorted(set(audited)) and 0 not in audited
    searched = {s.index for s in run.samples if s.ts_opt_key is not None and s.index > 0}
    assert set(audited) <= searched
    assert {7, 13} <= set(audited)
    assert all(a.audit.allowed_changes == sorted(FORMING) for a in run.topology_audits)
    assert all(a.source.startswith(("fragment_embed:", "perturb:")) for a in run.topology_audits)


def test_the_audit_sees_the_bonds_the_connectivity_gate_sees(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """R5: on every searched geometry the audit's changes are the seed graph's difference."""
    seen: list[tuple[list[tuple[int, int]], Any]] = []
    real = module.audit_structure

    def spy(reference: Any, end: Any, **kwargs: Any) -> Any:
        seen.append((sorted(reference), end))
        return real(reference, end, **kwargs)

    monkeypatch.setattr(module, "audit_structure", spy)
    run, _ = ensemble(tmp_path / "s.sqlite", SCRIPT_REASONS)
    assert len(seen) == len(run.topology_audits)
    excluded = reasons(run.ensemble)
    for (seed_bonds, end), sample in zip(seen, run.topology_audits, strict=True):
        gate_bonds = sorted(perceive_bonds(end))
        audit = sample.audit
        assert {c.atoms for c in audit.changes} == set(gate_bonds) ^ set(seed_bonds)
        assert audit.n_bonds_end == len(gate_bonds)
        assert audit.n_bonds_reference == len(seed_bonds)
        # the gate's own comparison: the perceived bonds differ from the seed's
        assert (gate_bonds != seed_bonds) == bool(audit.changes)
        if str(excluded.get(sample.index)).startswith("identity_changed:"):
            assert audit.changes and not audit.intact_bool
        if sample.index == 13:  # the valid distinct saddle
            assert audit.changes == [] and audit.intact_bool


def test_the_forming_bonds_are_allowed_and_a_start_is_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The record's allowed changes are the forming bonds, and it carries the start geometry."""
    calls: list[dict[str, Any]] = []
    real = module.audit_structure

    def spy(reference: Any, end: Any, **kwargs: Any) -> Any:
        calls.append(kwargs)
        return real(reference, end, **kwargs)

    monkeypatch.setattr(module, "audit_structure", spy)
    ensemble(tmp_path / "s.sqlite", SCRIPT_REASONS)
    assert calls
    assert all(sorted(c["allowed_changes"]) == sorted(FORMING) for c in calls)
    assert all(c["start"] is not None for c in calls)


def test_a_cached_rerun_records_the_same_audits(tmp_path: Path) -> None:
    """The audit reads stored geometries only: a second run repeats it."""
    path = tmp_path / "s.sqlite"
    first, _ = ensemble(path, SCRIPT_REASONS)
    second, _ = ensemble(path, SCRIPT_REASONS)
    assert second.topology_audits == first.topology_audits


def test_spectator_rings_are_passed_to_the_audit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``spectator_rings`` of the ensemble call reach ``audit_structure`` (R6)."""
    rings: list[Any] = []
    real = module.audit_structure

    def spy(reference: Any, end: Any, **kwargs: Any) -> Any:
        rings.append(kwargs["spectator_rings"])
        return real(reference, end, **kwargs)

    monkeypatch.setattr(module, "audit_structure", spy)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        run_ts_ensemble_detailed(
            seed_spec(),
            recipe(),
            store,
            optimizer=TagRelax(["B"]),
            core_indices=CORE,
            pathway="endo",
            reactant_key=REACTANTS,
            options=OPTIONS,
            member_gates=gates,
            spectator_rings=[[0, 1, 2]],
        )
    assert rings and all(list(r) == [[0, 1, 2]] for r in rings)
