"""``v070`` stall-aware record helpers and ``checked_record_text`` (v0.8.0 slice 13, R57, R38).

Offline: the ensemble run is synthetic, only the seed's pre-relax row is planted, and a registered
stub engine only supplies the identity that key is built with.
"""

import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from e2e_env import REPO, engine_for
from t3 import ts_recipe
from t4 import member_gates
from test_v070_samples import StubEngine
from v070 import (
    STALL_REASONS,
    TIMEOUT_REASONS,
    checked_record_text,
    derive_samples,
    enumerate_one,
    pathway_spec,
    reported_unit,
)

from eta_rxncat.conformers import sample_ts_conformers
from eta_rxncat.core import (
    FallbackAttempt,
    FallbackRecord,
    SelectivityResult,
    TSEnsemble,
    TSEnsembleExclusion,
    TSEnsembleMember,
    TSEnsembleOptions,
)
from eta_rxncat.mapping import perceive_bonds
from eta_rxncat.optimize import GeometricOptimizer
from eta_rxncat.orchestrator import (
    ENGINE_CLASSES,
    Recipe,
    SampleKeys,
    TSEnsembleRun,
    enumerated_pathway_inputs,
)
from eta_rxncat.orchestrator.ts_ensemble import PreRelaxStall, _PreRelax
from eta_rxncat.review.run_data import RecordSelectivity, RunRecord
from eta_rxncat.store import ArtifactStatus, ArtifactStore, build_stage_key

V070 = REPO / "tests" / "fixtures" / "v0.7.0"
SYNTHETIC_V070 = REPO / "tests" / "data" / "old_format" / "v0.7.0"  # invented coordinates
STALL = PreRelaxStall(
    index=1, budget_kind="inactivity", budget_s=90.0, last_gap_s=91.5, wall_time_s=97.25
)


def test_stall_codes_are_the_four_of_r57() -> None:
    """The stall tuple holds exactly R57's codes, apart from the timeout codes."""
    assert STALL_REASONS == (
        "pre_relax_failed:OptimizerStallError",
        "graft_pre_relax_stall",
        "optimizer_worker_died",
        "optimizer_stall",
    )
    assert not set(STALL_REASONS) & set(TIMEOUT_REASONS)


def _derive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stalls: tuple[PreRelaxStall, ...]
) -> tuple[list[Any], list[dict[str, Any]]]:
    """``derive_samples`` on a seed with a planted row and sample 1 without one."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", StubEngine)
    inputs, candidate = enumerate_one("ethyl")
    spec = pathway_spec(inputs, "endo")
    assert candidate.graph is not None
    (node,) = [n for n in candidate.graph.nodes if n.id == spec.node_id]
    (template,) = node.templates
    stage, runtime = engine_for("xtb")
    recipe = Recipe("xtb", stage, GeometricOptimizer(), engine_runtime=runtime)
    ensemble_inputs = enumerated_pathway_inputs(
        candidate, spec.node_id, template.id, ts_recipe(recipe), member_gates("xtb")
    )
    seed = ensemble_inputs.seed.start
    pairs = sorted((min(i, j), max(i, j)) for i, j in ensemble_inputs.seed.forming_bonds)
    drawn = sample_ts_conformers(
        seed, ensemble_inputs.core_indices, pairs, perceive_bonds(seed), TSEnsembleOptions()
    )[0]

    with ArtifactStore(tmp_path / "s.sqlite") as store:
        pre = _PreRelax(
            ts_recipe(recipe), store, GeometricOptimizer(), ensemble_inputs.core_indices
        )
        key = build_stage_key(seed, pre.stage(), pre.engine.identity)
        store.put(key, ArtifactStatus.COMPLETED, {"failed_reason": "engine_error"})
        missing = build_stage_key(drawn.state, pre.stage(), pre.engine.identity).key
        member = TSEnsembleMember(
            index=0,
            source="seed",
            start_sha256="0" * 64,
            G_hartree=-1.0,
            degeneracy=1,
            rmsd_to_seed_angstrom=0.0,
            face=list(spec.expected_face),
            validation_passed_bool=True,
            weight=1.0,
        )
        ensemble = TSEnsemble(
            pathway="endo",
            temperature_k=298.15,
            reactant_key=ensemble_inputs.reactant_key,
            recipe_identity=pre.engine.identity,
            members=[member],
            excluded=[TSEnsembleExclusion(index=1, source=drawn.source, reason=STALL_REASONS[0])],
            G_pathway_hartree=-1.0,
        )
        run = TSEnsembleRun(
            ensemble,
            {},
            SimpleNamespace(record=SimpleNamespace(state=seed), keys={}),  # type: ignore[arg-type]
            samples=(
                SampleKeys(0, "seed", key.key, None, None),
                SampleKeys(1, drawn.source, missing, None, None),
            ),
            stalls=stalls,
        )
        return derive_samples(candidate, spec, run, template.id, recipe, "xtb", store)


def test_a_stalled_sample_without_a_row_is_counted_from_its_stall(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Sample 1 has no row, ``run.stalls`` names it: no raise, and its entry is the stall's."""
    samples, timeouts = _derive(tmp_path, monkeypatch, (STALL,))
    assert [s.sample_index for s in samples] == [0, 1]
    assert samples[1].pre_relax_key is not None
    assert timeouts == [
        {
            "sample_index": 1,
            "wall_time_s": 97.25,
            "budget_s": 90.0,
            "last_gap_s": 91.5,
            "budget_kind": "inactivity",
        }
    ]


@pytest.mark.parametrize(
    "stalls",
    [(), (PreRelaxStall(2, "startup", 60.0, 61.0, 61.0),)],
    ids=["no_stall", "another_samples_stall"],
)
def test_a_missing_row_without_a_stall_still_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stalls: tuple[PreRelaxStall, ...]
) -> None:
    """Only the sample ``run.stalls`` names may lack a row."""
    with pytest.raises(AssertionError, match="no pre-relax row for sample 1"):
        _derive(tmp_path, monkeypatch, stalls)


@pytest.mark.parametrize("reason", [*TIMEOUT_REASONS, *STALL_REASONS])
def test_a_timeout_or_stall_attempt_is_counted(reason: str) -> None:
    """``reported_unit`` counts a graft attempt stopped by either tuple's codes."""
    attempts = [
        FallbackAttempt(
            template_id="t", rank=1, outcome="fell_through", reason=reason, wall_time_s=2.0
        ),
        FallbackAttempt(
            template_id="u", rank=2, outcome="fell_through", reason="engine_error", wall_time_s=1.0
        ),
    ]
    record = FallbackRecord(node_id="n", attempts=attempts, stop_reason="all_templates_failed")
    one = SimpleNamespace(
        record=record, run=None, reactants={}, wall_time_s=1.0, engine_calls=0, new_rows=0
    )
    unit = SimpleNamespace(
        first=one,
        second=one,
        barrier=None,
        barrier_error=None,
        timeouts=[{"sample_index": 1, "wall_time_s": 97.25}],
        samples=[],
        derivation_new_rows=0,
        derivation_engine_calls=0,
        resources={},
    )
    block = reported_unit(unit)  # type: ignore[arg-type]
    assert block["graft_pre_relax_timeouts"] == 1
    assert block["stall_count"] == 1
    assert block["time_lost_to_stalls_s"] == 97.25


# --- checked_record_text ------------------------------------------------------------------------


def _scored() -> RunRecord:
    """A synthetic v0.7.0-shaped selectivity record (read in place, never written)."""
    text = (SYNTHETIC_V070 / "synthetic_v070_a.runrecord.json").read_text(encoding="utf-8")
    record = RunRecord.model_validate_json(text)
    assert record.selectivity
    return record


def _with_ratio(record: RunRecord, ratio: float) -> RunRecord:
    """``record`` with its first selectivity result's ratio replaced (unvalidated, so NaN fits)."""
    first: RecordSelectivity = record.selectivity[0]
    result: SelectivityResult = first.result.model_copy(update={"ratio": ratio})
    changed = first.model_copy(update={"result": result})
    return record.model_copy(update={"selectivity": [changed, *record.selectivity[1:]]})


def test_an_infinite_ratio_is_written_as_infinity_and_reads_back() -> None:
    """R38: ``inf`` is written as ``"Infinity"`` and the record round-trips."""
    record = _with_ratio(_scored(), math.inf)
    text = checked_record_text(record)
    assert '"ratio": "Infinity"' in text
    back = RunRecord.model_validate_json(text)
    assert back == record
    assert back.selectivity[0].result.ratio == math.inf


def test_a_nan_ratio_is_refused() -> None:
    """A NaN ratio stops the run."""
    with pytest.raises(ValueError, match="STOP AND REPORT"):
        checked_record_text(_with_ratio(_scored(), math.nan))


def test_the_finite_v070_records_reserialise_byte_identically() -> None:
    """Every v0.7.0-shaped record (all finite, no stall) writes back to its own bytes.

    The last real record left in v0.10.7 (slice 07, R30: the count was 3, one real and two
    synthetic); two synthetic ones stand for the 15 that left.
    """
    paths = sorted([*V070.glob("*.runrecord.json"), *SYNTHETIC_V070.glob("*.runrecord.json")])
    assert len(paths) == 2
    for path in paths:
        data = path.read_bytes()
        record = RunRecord.model_validate_json(data)
        assert checked_record_text(record).encode("utf-8") == data, path.name
        print(f"{path.name}: byte-identical ({len(data)} bytes)")
