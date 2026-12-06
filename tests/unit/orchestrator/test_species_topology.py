"""The species topology gate (v0.9.0 R3, H-4): audit after optimize and after each push.

Butane on rdkit_ff/uff gives an anti and a gauche conformer. A patched optimizer step or push
returns a stretched geometry (atom 0 pulled 1.6 A off the chain), so the perceived graph differs
from the SMILES graph.
"""

from pathlib import Path
from typing import Any

import numpy as np
import pytest
from orchestrator_helpers import ImaginaryUFF, butane, uff_recipe

import eta_rxncat.orchestrator.species as species
from eta_rxncat.conformers import ConformerOptions
from eta_rxncat.core import MolecularState, OptimizationResult
from eta_rxncat.orchestrator import ENGINE_CLASSES, SpeciesResult, run_species
from eta_rxncat.orchestrator.scheduler import SPECIES_REASONS, _classify
from eta_rxncat.orchestrator.species import SpeciesEnsembleEmptyError, SpeciesSpec
from eta_rxncat.store import ArtifactStore

CODE = "topology_changed:spectator_broken"


def stretched(state: MolecularState) -> MolecularState:
    """``state`` with atom 0 (a methyl carbon) pulled 1.6 A away from atom 1."""
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    axis = xyz[0] - xyz[1]
    xyz[0] += 1.6 * axis / np.linalg.norm(axis)
    return state.model_copy(update={"coordinates": xyz.tolist()})


def stretched_methyl(state: MolecularState) -> MolecularState:
    """``state`` with atom 0 and its H pulled 1.6 A off the chain: a heavy-heavy change only."""
    xyz = np.asarray(state.coordinates, dtype=np.float64)
    axis = xyz[0] - xyz[1]
    axis /= np.linalg.norm(axis)
    group = [0] + [
        i
        for i, symbol in enumerate(state.symbols)
        if symbol == "H" and np.linalg.norm(xyz[i] - xyz[0]) < 1.3
    ]
    xyz[group] += 1.6 * axis
    return state.model_copy(update={"coordinates": xyz.tolist()})


def classify(state: MolecularState) -> str:
    """Anti if the heavy-atom dihedral is past 120 degrees, else gauche."""
    from eta_rxncat.conformers import dihedral_deg

    return "anti" if abs(dihedral_deg(state, 0, 1, 2, 3)) > 120.0 else "gauche"


def break_optimizations(
    monkeypatch: pytest.MonkeyPatch,
    *,
    calls: frozenset[int] | None,
    energy_shift: float = 0.0,
    heavy_only: bool = False,
) -> None:
    """Make the numbered ``_Runner.optimize`` calls (1-based; ``None`` = all) return a stretch.

    ``heavy_only`` pulls the whole methyl group off, so only a heavy-heavy bond changes (the
    default stretch also orphans the methyl H: an X-H change, which always gates, v0.10.4).
    """
    original = species._Runner.optimize
    seen = {"n": 0}

    def patched(self: Any, state: MolecularState, **kwargs: Any) -> Any:
        out = original(self, state, **kwargs)
        seen["n"] += 1
        result = out[0]
        if result is not None and (calls is None or seen["n"] in calls):
            result = result.model_copy(
                update={
                    "final_state": (stretched_methyl if heavy_only else stretched)(
                        result.final_state
                    ),
                    "final_energy_hartree": result.final_energy_hartree + energy_shift,
                }
            )
        return (result, *out[1:])

    monkeypatch.setattr(species._Runner, "optimize", patched)


def with_policy(spec: SpeciesSpec, policy: str) -> SpeciesSpec:
    """``spec`` under a topology policy."""
    return SpeciesSpec(
        spec.species_id,
        spec.smiles,
        spec.charge,
        spec.spin_multiplicity,
        spec.conformer_options,
        topology_policy=policy,  # type: ignore[arg-type]
    )


@pytest.fixture(scope="module")
def baseline(tmp_path_factory: pytest.TempPathFactory) -> SpeciesResult:
    """An unpatched butane run: nothing changes topology."""
    path = tmp_path_factory.mktemp("baseline") / "s.sqlite"
    with ArtifactStore(path) as store:
        return run_species(butane(), uff_recipe(), store)


def test_an_ordinary_run_audits_every_optimized_member_and_changes_nothing(
    baseline: SpeciesResult,
) -> None:
    """Every audit is intact and kept; the starts match the SMILES graph; nothing is dropped."""
    assert baseline.topology_audits
    assert {a.check for a in baseline.topology_audits} == {"after_optimize"}
    assert all(a.audit.intact_bool and a.audit.changes == [] for a in baseline.topology_audits)
    assert all(a.disposition == "kept" and a.reason_code is None for a in baseline.topology_audits)
    assert all(a.start_matches_declared_bool for a in baseline.topology_audits)
    assert all(not reason.startswith("topology_changed") for _, reason in baseline.dropped)
    assert sorted(classify(r.state) for r in baseline.ensemble.records) == ["anti", "gauche"]
    assert all(
        a.audit.fragments_end == 1 == a.audit.fragments_reference for a in baseline.topology_audits
    )


def test_a_changed_member_is_dropped_with_its_code_and_audited(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, baseline: SpeciesResult
) -> None:
    """Gate: the changed member is dropped as ``topology_changed:<kind>``; the rest is as before."""
    break_optimizations(monkeypatch, calls=frozenset({1}))
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(butane(), uff_recipe(), store)
    excluded = [a for a in result.topology_audits if a.disposition == "excluded"]
    assert len(excluded) == 1
    (audit,) = excluded
    assert audit.check == "after_optimize" and audit.reason_code == CODE
    assert audit.audit.changes[0].kind == "spectator_broken" and not audit.audit.intact_bool
    assert (audit.member_index, CODE) in result.dropped
    assert [reason for sid, reason in result.dropped if sid == audit.member_index] == [CODE]
    assert sorted(classify(r.state) for r in result.ensemble.records) == ["anti", "gauche"]
    assert audit.member_index not in [i for r in result.ensemble.records for i in r.source_ids]


def test_the_gate_runs_before_dedup_and_the_energy_window(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A changed member 5 Eh below the rest cannot become the window's reference (H-4)."""
    break_optimizations(monkeypatch, calls=frozenset({1}), energy_shift=-5.0)
    with ArtifactStore(tmp_path / "gate.sqlite") as store:
        gated = run_species(butane(), uff_recipe(), store)
    assert sorted(classify(r.state) for r in gated.ensemble.records) == ["anti", "gauche"]
    assert "energy_window" not in [reason for _, reason in gated.dropped]

    monkeypatch.undo()
    break_optimizations(monkeypatch, calls=frozenset({1}), energy_shift=-5.0, heavy_only=True)
    with ArtifactStore(tmp_path / "report.sqlite") as store:
        try:
            reported = run_species(with_policy(butane(), "report"), uff_recipe(), store)
            dropped = reported.dropped
        except SpeciesEnsembleEmptyError as exc:
            dropped = tuple(exc.reasons)
    # the kept, lowest member now sets the window, which evicts the legitimate conformers
    assert "energy_window" in [reason for _, reason in dropped]
    assert not any(reason.startswith("topology_changed") for _, reason in dropped)


def test_report_keeps_the_changed_member_and_records_the_change(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report: the audit says what changed, the member is not excluded for a heavy-bond change."""
    break_optimizations(monkeypatch, calls=frozenset({1}), heavy_only=True)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        try:
            audits = run_species(
                with_policy(butane(), "report"), uff_recipe(), store
            ).topology_audits
        except SpeciesEnsembleEmptyError as exc:
            audits = exc.topology_audits
    changed = [a for a in audits if a.reason_code is not None]
    first = [a for a in changed if a.check == "after_optimize"]
    assert len(first) == 1  # the one member the patch stretched
    assert all(a.disposition == "kept" and not a.audit.intact_bool for a in changed)
    assert all(a.reason_code == CODE for a in changed)


def test_an_x_h_change_is_gated_even_under_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """v0.10.4, R2: an orphaned H is excluded ``identity_changed:h_not_single_parent`` in report."""
    break_optimizations(monkeypatch, calls=frozenset({1}))
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(with_policy(butane(), "report"), uff_recipe(), store)
    reasons = [reason for _, reason in result.dropped]
    assert reasons == ["identity_changed:h_not_single_parent"]
    assert sorted(classify(r.state) for r in result.ensemble.records) == ["anti", "gauche"]


def test_no_intact_member_raises_the_existing_error_with_the_codes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every member changed: ``SpeciesEnsembleEmptyError`` with the codes and the audits."""
    break_optimizations(monkeypatch, calls=None)
    with (
        ArtifactStore(tmp_path / "s.sqlite") as store,
        pytest.raises(SpeciesEnsembleEmptyError) as raised,
    ):
        run_species(butane(), uff_recipe(), store)
    exc = raised.value
    assert exc.reasons and all(reason == CODE for _, reason in exc.reasons)
    assert exc.topology_audits and all(a.disposition == "excluded" for a in exc.topology_audits)
    assert {sid for sid, _ in exc.reasons} == {a.member_index for a in exc.topology_audits}
    # an unlisted reason counts as a host fault: the node stops, it does not fall through
    assert CODE not in SPECIES_REASONS
    assert _classify(exc.reasons) == (CODE, False)


def test_a_push_that_changes_the_topology_is_dropped_before_the_second_dedup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After the imaginary-mode push the result is audited; gate drops it, the other is kept."""
    ImaginaryUFF.hessian_calls = 0
    ImaginaryUFF.imaginary_calls = frozenset({2})
    monkeypatch.setitem(ENGINE_CLASSES, "rdkit_ff", ImaginaryUFF)
    original = species._push

    def broken_push(*args: Any) -> Any:
        pushed = original(*args)
        if isinstance(pushed, OptimizationResult):
            return pushed.model_copy(update={"final_state": stretched(pushed.final_state)})
        return pushed

    monkeypatch.setattr(species, "_push", broken_push)
    with ArtifactStore(tmp_path / "s.sqlite") as store:
        result = run_species(butane(), uff_recipe(), store)
    pushed = [a for a in result.topology_audits if a.check == "after_push"]
    assert len(pushed) == 1
    assert pushed[0].disposition == "excluded" and pushed[0].reason_code == CODE
    assert (pushed[0].member_index, CODE) in result.dropped
    assert [classify(r.state) for r in result.ensemble.records] == ["anti"]
    dropped_rows = [d for d in result.frequency_dispositions if d.kind == "dropped"]
    assert [d.reason for d in dropped_rows] == [CODE]


def test_audits_add_no_rows_and_a_cached_rerun_audits_the_same(tmp_path: Path) -> None:
    """The audit is computed from stored geometries: a rerun makes no call, adds no row."""
    path = tmp_path / "s.sqlite"
    with ArtifactStore(path) as store:
        first = run_species(butane(), uff_recipe(), store)
    with ArtifactStore(path) as store:
        again = run_species(butane(), uff_recipe(), store)
    assert again.metrics.engine_calls == 0
    assert sum(m.rows_created for m in again.metrics.stages.values()) == 0
    assert again.topology_audits == first.topology_audits


def test_spectator_rings_reach_the_audit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A declared ring of the spec is checked: opening cyclopentane's ring is spectator_broken."""
    spec = SpeciesSpec(
        "cyclopentane",
        "C1CCCC1",
        0,
        1,
        ConformerOptions(n_embed=2),
        spectator_rings=((0, 1, 2, 3, 4),),
    )

    def open_ring(state: MolecularState) -> MolecularState:
        xyz = np.asarray(state.coordinates, dtype=np.float64)
        axis = xyz[0] - xyz[1]
        xyz[0] += 2.0 * axis / np.linalg.norm(axis)
        return state.model_copy(update={"coordinates": xyz.tolist()})

    original = species._Runner.optimize

    def patched(self: Any, state: MolecularState, **kwargs: Any) -> Any:
        out = original(self, state, **kwargs)
        result = out[0]
        if result is not None:
            result = result.model_copy(update={"final_state": open_ring(result.final_state)})
        return (result, *out[1:])

    monkeypatch.setattr(species._Runner, "optimize", patched)
    with (
        ArtifactStore(tmp_path / "s.sqlite") as store,
        pytest.raises(SpeciesEnsembleEmptyError) as raised,
    ):
        run_species(spec, uff_recipe(), store)
    kinds = {c.kind for a in raised.value.topology_audits for c in a.audit.changes}
    assert "spectator_broken" in kinds
