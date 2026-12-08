"""CREST through the ensemble runner, the scheduler, the records and the review step (v0.10.0).

Slice 11, mission R27-R29, T23, T27: the TS1a_n stub surface of ``test_ts_ensemble`` and the toy
plan of ``test_scheduler``, with the fake CREST binary. No engine and no real CREST.
"""

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray
from pydantic import ValidationError
from test_scheduler import run, stubs, toy_plan  # noqa: F401  (stubs is an autouse fixture)
from test_ts_ensemble import (
    CORE,
    ENGINE_CLASSES,
    SEED_STATE,
    SEED_XYZ,
    TagEngine,
    ensemble,
    saddle_coordinates,
)

import eta_rxncat.conformers.ts_sampler as sampler
from eta_rxncat.conformers import crest_sampler
from eta_rxncat.core import RunPlan, SchedulerRun, TSEnsembleOptions
from eta_rxncat.engines import EngineUnavailableError
from eta_rxncat.engines.errors import CrestUnavailableError
from eta_rxncat.orchestrator.reporting import RunPair, plan_digest, summarize
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.orchestrator.ts_fallback import falls_through
from eta_rxncat.review import export_scheduler_run, write_review_bundle
from eta_rxncat.review.run_data import CrestSampling
from eta_rxncat.store import ArtifactStore

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))

import five_tier as ft  # noqa: E402

FAKE = Path(__file__).resolve().parents[1] / "conformers" / "fake_crest.py"
OPTIONS = TSEnsembleOptions(sampler="crest", max_research=4)
MOUNTS = "dev / ext4 rw 0 0\n"


def frame(coords: NDArray[np.float64], energy: float) -> str:
    """One xyz frame in CREST's layout, rotated and translated as CREST's frame may be."""
    turn = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    moved = coords @ turn + np.array([2.0, -1.0, 0.5])
    rows = [
        f"{s} {x:.10f} {y:.10f} {z:.10f}"
        for s, (x, y, z) in zip(SEED_STATE.symbols, moved, strict=True)
    ]
    return "\n".join([str(len(rows)), f"  {energy}", *rows]) + "\n"


def calls(binary: Path) -> int:
    """How many searches the stand-in ran."""
    log = Path(f"{binary}.calls")
    return len(log.read_text().splitlines()) if log.exists() else 0


@pytest.fixture
def crest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The stand-in on ``$ETA_RXNCAT_CREST``: another saddle, the seed's own, a broken one."""
    directory = tmp_path / "crest"
    directory.mkdir()
    binary = directory / "crest"
    binary.write_text(f"#!{sys.executable}\n{FAKE.read_text()}")
    binary.chmod(0o755)
    output = directory / "output.xyz"
    output.write_text(
        frame(saddle_coordinates("B"), -3.0)
        + frame(SEED_XYZ, -2.0)
        + frame(saddle_coordinates("conn"), -1.0)
    )
    for name in ("ETA_RXNCAT_CREST_THREADS", "ETA_RXNCAT_CREST_TIMEOUT_S", "FAKE_CREST_MODE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("ETA_RXNCAT_CREST_MEMORY_MAX_MB", raising=False)
    monkeypatch.delenv("FAKE_CREST_VERSION", raising=False)
    monkeypatch.setenv("ETA_RXNCAT_CREST", str(binary))
    monkeypatch.setenv("FAKE_CREST_OUTPUT", str(output))
    monkeypatch.setenv("TMPDIR", str(directory))
    monkeypatch.setattr(crest_sampler, "read_mounts", lambda: MOUNTS)
    monkeypatch.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    return binary


@pytest.fixture
def tags(monkeypatch: pytest.MonkeyPatch) -> None:
    """Route the runner tests' engine to the tag engine."""
    monkeypatch.setitem(ENGINE_CLASSES, "xtb_subprocess", TagEngine)
    monkeypatch.setattr(TagEngine, "calls", 0)
    monkeypatch.setattr(TagEngine, "scf_failure", False)


@pytest.fixture
def only_crest(monkeypatch: pytest.MonkeyPatch) -> None:
    """Any openconf or ETKDG TS candidate fails the test (no fallback, M-3)."""

    def never(*args: object, **kwargs: object) -> object:
        raise AssertionError("another sampler was called under sampler 'crest'")

    for other in ("_etkdg_candidates", "search_from_pose", "build_openconf_mol"):
        monkeypatch.setattr(sampler, other, never)


def kinds(store: Path) -> list[str]:
    """The stage kinds of the store's rows."""
    import sqlite3

    with sqlite3.connect(store) as conn:
        return [r[0] for r in conn.execute("SELECT stage_kind FROM stage_artifacts")]


# --- The ensemble runner -------------------------------------------------------------------------


def test_a_crest_ensemble_records_what_ran_and_reruns_from_the_cache(
    tmp_path: Path, crest: Path, tags: None, only_crest: None
) -> None:
    """R29, US-10: ``crest:<k>`` samples, the record fields, a byte-equal cache-hit rerun."""
    path = tmp_path / "s.sqlite"
    first, relax = ensemble(path, ["B"], options=OPTIONS)
    result = first.ensemble
    assert result.failed_reason is None
    assert [s.source for s in first.samples] == ["seed", "crest:0"]
    assert [m.source for m in result.members] == ["seed", "crest:0"]
    assert relax.calls == 1 and relax.frozen_seen == [tuple(CORE)]
    assert result.sampler_used == "crest" and result.sampler_fallback_reason is None
    assert result.crest_version == "3.0.2" and result.crest_method == "gfnff"
    assert result.crest_binary_sha256 is not None
    assert result.crest_block_key is not None and len(result.crest_block_key) == 64
    assert result.n_crest_conformers == 3
    assert result.crest_cache_hit is False and result.crest_wall_s is not None
    assert result.crest_excluded_identity_changed == 1 and result.crest_excluded_clash == 0
    assert result.crest_frozen_drift_max_angstrom == pytest.approx(0.0, abs=1e-8)
    assert result.crest_translation_only_fit is None
    assert result.crest_runtime is not None
    assert result.crest_runtime.model_dump() == {
        "threads": 8,
        "timeout_s": 1800.0,
        "memory_max_mb": None,
    }
    assert calls(crest) == 1 and kinds(path).count("ts_conformer_search") == 1

    second, _ = ensemble(path, ["B"], options=OPTIONS)
    assert second.ensemble.crest_cache_hit is True and calls(crest) == 1
    assert second.ensemble.crest_wall_s == result.crest_wall_s
    skip = {"crest_cache_hit"}
    assert canonical_json(second.ensemble.model_dump(mode="json", exclude=skip)) == canonical_json(
        result.model_dump(mode="json", exclude=skip)
    )
    assert [s.source for s in second.samples] == [s.source for s in first.samples]


def test_max_research_cuts_after_the_check(tmp_path: Path, crest: Path, tags: None) -> None:
    """A refused start spends nothing of ``max_research`` (T32)."""
    output = crest.parent / "output.xyz"
    output.write_text(
        frame(saddle_coordinates("conn"), -2.0) + frame(saddle_coordinates("B"), -1.0)
    )
    options = TSEnsembleOptions(sampler="crest", max_research=1)
    run_, relax = ensemble(tmp_path / "s.sqlite", ["B"], options=options)
    assert [s.source for s in run_.samples] == ["seed", "crest:1"] and relax.calls == 1


@pytest.mark.parametrize(
    "mode, code",
    [
        ("exit", "exit_3"),
        ("sleep", "timeout"),
        ("silent", "no_output"),
        ("garbage", "parse"),
        ("order", "atom_order_changed"),
    ],
)
def test_a_failed_search_stops_with_its_code_and_never_falls_back(
    tmp_path: Path,
    crest: Path,
    tags: None,
    only_crest: None,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    code: str,
) -> None:
    """T27: ``seed:crest_failed:<code>``, not on the allow-list, nothing sampled or stored."""
    monkeypatch.setenv("FAKE_CREST_MODE", mode)
    if mode == "order":  # the stand-in writes the seed's atoms reversed
        monkeypatch.delenv("FAKE_CREST_OUTPUT")
    if mode == "sleep":
        monkeypatch.setenv("ETA_RXNCAT_CREST_TIMEOUT_S", "1")
    path = tmp_path / "s.sqlite"
    run_, relax = ensemble(path, options=OPTIONS)
    reason = f"seed:crest_failed:{code}"
    assert run_.ensemble.failed_reason == reason and run_.ensemble.members == []
    assert run_.ensemble.sampler_used is None and run_.ensemble.crest_version is None
    assert not falls_through(reason)
    assert relax.calls == 0 and "ts_conformer_search" not in kinds(path)


def test_a_binary_missing_at_run_time_propagates(
    tmp_path: Path, crest: Path, tags: None, only_crest: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As xtb's missing binary does (ADR-0045, ADR-0050): an engine error, never a record."""
    monkeypatch.setenv("ETA_RXNCAT_CREST", str(tmp_path / "gone"))
    monkeypatch.setattr("shutil.which", lambda name: None)
    with pytest.raises(CrestUnavailableError) as caught:
        ensemble(tmp_path / "s.sqlite", options=OPTIONS)
    assert caught.value.code == "crest_binary_unavailable"
    assert isinstance(caught.value, EngineUnavailableError)


# --- The scheduler -------------------------------------------------------------------------------


def crest_plan(**overrides: Any) -> RunPlan:
    """The toy plan sampled by CREST."""
    return toy_plan(ensemble_options={"sampler": "crest", "max_research": 2}, **overrides)


@pytest.mark.parametrize(
    "code", ["crest_binary_unavailable", "crest_version_mismatch", "crest_tmpdir_on_tmpfs"]
)
def test_a_plan_this_host_cannot_run_is_refused_before_the_lock(
    tmp_path: Path, crest: Path, monkeypatch: pytest.MonkeyPatch, code: str
) -> None:
    """US-9: no store, no lock, no stage row."""
    if code == "crest_binary_unavailable":
        monkeypatch.setenv("ETA_RXNCAT_CREST", str(tmp_path / "gone"))
        monkeypatch.setattr("shutil.which", lambda name: None)
    elif code == "crest_version_mismatch":
        monkeypatch.setenv("FAKE_CREST_VERSION", "2.12.0")
    else:
        monkeypatch.setattr(crest_sampler, "read_mounts", lambda: "t / tmpfs rw 0 0\n")
    stores = tmp_path / "stores"
    stores.mkdir()
    with pytest.raises(CrestUnavailableError) as caught:
        run(crest_plan(), stores / "s.sqlite")
    assert caught.value.code == code
    assert list(stores.iterdir()) == []
    assert calls(crest) == 0


def test_a_plan_without_crest_needs_no_binary(
    tmp_path: Path, crest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check reads the effective sampler."""
    monkeypatch.setenv("ETA_RXNCAT_CREST", str(tmp_path / "gone"))
    monkeypatch.setattr("shutil.which", lambda name: None)
    record = run(toy_plan(), tmp_path / "s.sqlite")
    assert record.nodes["TSn"].status == "computed" and calls(crest) == 0


def test_a_failed_search_stops_the_node_without_trying_the_next_template(
    tmp_path: Path, crest: Path, only_crest: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """US-14, under ``ts_fallback_bool``."""
    monkeypatch.setenv("FAKE_CREST_MODE", "exit")
    plan = crest_plan(endo=("seed", "seed"), ts_fallback_bool=True)
    record = run(plan, tmp_path / "s.sqlite")
    node = record.nodes["TSn"]
    assert node.status == "stopped"
    assert node.reason_code == "stopped:seed:crest_failed:exit_3"
    assert node.fallback is not None
    assert [(a.template_id, a.outcome) for a in node.fallback.attempts] == [("TSn1", "stopped")]
    assert [u.template_id for u in record.ts_units if u.node_id == "TSn"] == ["TSn1"]
    assert all(s.source == "seed" for u in record.ts_units for s in u.samples)


def test_the_records_the_bundle_and_the_summary_carry_crest(
    tmp_path: Path, crest: Path, only_crest: None
) -> None:
    """R29: scheduler record, RunData v1, the bundle's TS table and the ``samplers`` table."""
    plan, path = crest_plan(), tmp_path / "s.sqlite"
    record = run(plan, path)
    units = {u.node_id: u for u in record.ts_units}
    ts = units["TSn"].ensemble
    assert ts is not None and ts.sampler_used == "crest" and ts.n_crest_conformers == 3
    assert [s.source for s in units["TSn"].samples][0] == "seed"
    assert {s.source.split(":")[0] for s in units["TSn"].samples[1:]} == {"crest"}
    assert any(t.stage_kind == "ts_conformer_search" for t in record.tasks)
    assert SchedulerRun.model_validate_json(record.model_dump_json()) == record
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    candidate = next(c for c in data.candidates if c.node_id == "TSn")
    assert candidate.sampler_used == "crest" and candidate.crest is not None
    assert candidate.crest.n_crest_conformers == 3
    assert candidate.crest.crest_excluded_identity_changed == 1
    written = write_review_bundle(data, tmp_path / "bundle")
    page = "".join(p.read_text() for p in Path(tmp_path / "bundle").rglob("*.html"))
    assert written is not None and "crest:0" in page and "CREST binary sha256" in page
    report = summarize([RunPair(record, plan, plan_digest(plan))])
    rows = report.runs[0].samplers
    used = {(r["node_id"], r["sampler_used"]) for r in rows if r["kind"] == "ts"}
    assert ("TSn", "crest") in used


OPT_LEVEL = "low"
REFINE = [{"level_id": "high", "kind": "single_point"}]
CREST_FIELDS = sorted(CrestSampling.model_fields)


def refined_crest_run(tmp_path: Path) -> tuple[RunPlan, SchedulerRun, Path]:
    """The toy CREST plan with a ``single_point`` refine level, run by the scheduler."""
    plan, path = crest_plan(refine_levels=REFINE), tmp_path / "s.sqlite"
    return plan, run(plan, path), path


def test_a_refined_crest_ensemble_exports_without_a_crest_block(
    tmp_path: Path, crest: Path, only_crest: None
) -> None:
    """Slice 12: the refine level re-sums the opt level's members and ran no CREST itself.

    The record says ``sampler_used: crest`` and carries no ``crest_*`` field (it is truthful), so
    the export gives the refine level's candidate no CREST block; the opt level's candidate keeps
    its own.
    """
    plan, record, path = refined_crest_run(tmp_path)
    by_level = {(u.node_id, u.level_id): u for u in record.ts_units}
    opt, refined = by_level["TSn", OPT_LEVEL], by_level["TSn", "high"]
    assert opt.ensemble is not None and refined.ensemble is not None
    assert refined.ensemble.sampler_used == "crest"
    assert all(getattr(refined.ensemble, name) is None for name in CREST_FIELDS)
    assert opt.ensemble.crest_block_key is not None
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    candidates = {(c.node_id, c.candidate_entry_id.rsplit("|", 1)[-1]): c for c in data.candidates}
    assert candidates["TSn", OPT_LEVEL].crest is not None
    assert candidates["TSn", "high"].sampler_used == "crest"
    assert candidates["TSn", "high"].crest is None
    assert write_review_bundle(data, tmp_path / "bundle") is not None
    report = summarize([RunPair(record, plan, plan_digest(plan))])
    assert report.runs[0].samplers


def with_block(record: SchedulerRun, level: str, **fields: Any) -> SchedulerRun:
    """``record`` with every ``level`` ensemble's CREST block cleared, then ``fields`` set."""
    update = {name: None for name in CREST_FIELDS} | fields
    units = [
        u.model_copy(update={"ensemble": u.ensemble.model_copy(update=update)})
        if u.level_id == level and u.ensemble is not None
        else u
        for u in record.ts_units
    ]
    return record.model_copy(update={"ts_units": units})


def test_an_opt_level_crest_ensemble_without_its_block_still_fails_closed(
    tmp_path: Path, crest: Path, only_crest: None
) -> None:
    """Only a refine level may lack the block: the opt level's missing one is a bad record."""
    plan, record, path = refined_crest_run(tmp_path)
    assert {u.level_id for u in record.ts_units} == {OPT_LEVEL, "high"}
    with ArtifactStore(path) as store, pytest.raises(ValidationError, match="CrestSampling"):
        export_scheduler_run(with_block(record, OPT_LEVEL), plan, store)


def test_a_refined_ensemble_with_a_partial_block_still_fails_closed(
    tmp_path: Path, crest: Path, only_crest: None
) -> None:
    """A refine level with one required field set is neither no block nor a whole one."""
    plan, record, path = refined_crest_run(tmp_path)
    partial = with_block(record, "high", crest_version="3.0.2")
    with ArtifactStore(path) as store, pytest.raises(ValidationError, match="CrestSampling"):
        export_scheduler_run(partial, plan, store)


def test_every_committed_scheduler_record_still_loads_unchanged() -> None:
    """The new fields are omitted at ``None``: committed records round-trip with no crest key."""
    root = Path(__file__).resolve().parents[2] / "fixtures"
    found = sorted(root.rglob("scheduler_run.json"))
    assert found
    for path in found:
        raw = json.loads(path.read_bytes())
        record = SchedulerRun.model_validate_json(path.read_bytes())
        assert record.model_dump(mode="json") == raw, path


# --- crest_vs_openconf ---------------------------------------------------------------------------


def compared(plan: RunPlan, path: Path) -> ft.ComparedRun:
    """One side of the comparison, run on the fake engine."""
    return ft.ComparedRun(plan, run(plan, path), path)


def test_crest_vs_openconf_writes_a_row_per_template(tmp_path: Path, crest: Path) -> None:
    """R29: members by origin, dG-dagger, heavy-atom RMSD, selectivity and its change."""
    old = compared(toy_plan(), tmp_path / "old.sqlite")
    new = compared(crest_plan(), tmp_path / "new.sqlite")
    searched = calls(crest)
    payload = json.loads(ft.crest_vs_openconf(tmp_path / "out", old, new).read_text())
    assert calls(crest) == searched  # reads records and stores only
    assert "10.1002/chem.201200497" in payload["citation"]
    rows = {r["node_id"]: r for r in payload["templates"]}
    assert sorted(rows) == ["TSn", "TSx"]
    side = rows["TSn"]["crest"]
    assert side["status"] == "ok" and side["sampler_used"] == "crest"
    assert side["members_by_origin"]["seed"] == 1
    seed = side["members"][0]
    assert seed["heavy_rmsd_to_seed_angstrom"] == pytest.approx(0.0, abs=1e-8)
    assert seed["identity_rule"] == "exact"
    node, reactant = new.record.nodes["TSn"], new.record.nodes["R"]
    ensemble_ = new.record.ts_units[0].ensemble
    assert ensemble_ is not None
    expected = (
        ensemble_.members[0].G_hartree - reactant.g_hartree_by_level["low"]
    ) * ft.KCAL_PER_HARTREE
    assert seed["dg_dagger_kcal_mol"] == pytest.approx(expected)
    assert node.status == "computed"
    assert rows["TSn"]["openconf"]["status"] == "ok"
    change = payload["selectivity"]["change"]
    before, after = old.record.selectivity, new.record.selectivity
    assert change is not None and before is not None and after is not None
    assert change["signed_ddG_dagger_kcal_mol"] == pytest.approx(
        {
            key: after.signed_ddG_dagger_kcal_mol[key] - value
            for key, value in before.signed_ddG_dagger_kcal_mol.items()
        }
    )
    assert change["selectivity_percent"] == pytest.approx(
        after.selectivity_percent - before.selectivity_percent
    )
    assert change["major_pathway_changed_bool"] is False


def test_crest_vs_openconf_gives_no_barrier_without_reactants(tmp_path: Path, crest: Path) -> None:
    """A TS binding with no reactant (the Cu TS) has no dG-dagger, never G against zero."""
    old = compared(toy_plan(), tmp_path / "old.sqlite")
    new = compared(crest_plan(), tmp_path / "new.sqlite")
    alone = [
        ft.ComparedRun(
            side.plan.model_copy(
                update={
                    "ts": [b.model_copy(update={"reactant_node_ids": []}) for b in side.plan.ts]
                }
            ),
            side.record,
            side.store,
        )
        for side in (old, new)
    ]
    payload = json.loads(ft.crest_vs_openconf(tmp_path / "out", *alone).read_text())
    sides = [row[name] for row in payload["templates"] for name in ("openconf", "crest")]
    members = [m for side in sides if side["status"] == "ok" for m in side["members"]]
    assert members
    assert [m["dg_dagger_kcal_mol"] for m in members] == [None] * len(members)


def test_crest_vs_openconf_keeps_a_missing_or_stopped_template_as_a_row(
    tmp_path: Path, crest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Never dropped: the reason is the row."""
    old = compared(toy_plan(exo=("fail",)), tmp_path / "old.sqlite")
    monkeypatch.setenv("FAKE_CREST_MODE", "exit")
    new = compared(crest_plan(), tmp_path / "new.sqlite")
    other = ft.ComparedRun(
        toy_plan(endo=("seed", "seed")), old.record, old.store
    )  # a plan that binds one more template
    payload = json.loads(ft.crest_vs_openconf(tmp_path / "out", old, new).read_text())
    rows = {r["node_id"]: r for r in payload["templates"]}
    assert rows["TSn"]["crest"] == {"status": "stopped", "reason": "seed:crest_failed:exit_3"}
    assert rows["TSx"]["openconf"]["status"] == "stopped"
    assert rows["TSx"]["openconf"]["reason"] == "seed:ts_search_failed:max_steps"
    assert payload["selectivity"]["change"] is None
    payload = json.loads(ft.crest_vs_openconf(tmp_path / "two", old, other).read_text())
    by_template = {r["template_id"]: r for r in payload["templates"]}
    assert by_template["TSn2"]["openconf"] == {
        "status": "missing",
        "reason": "template_not_in_plan",
    }
    assert by_template["TSn2"]["crest"] == {"status": "missing", "reason": "template_not_attempted"}
