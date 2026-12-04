"""The v0.10.0 acceptance record fails closed and is byte-stable (slice 06).

A whole run-output root is built by the five-tier harness's own golden records (no scheduler runs,
no engine): the harness writes the runs, assertion rows and ``tier_delta.json``; the ``ts_review``
rows, the Tier 1 supplement and the Cu files are written here. Order-free lists.
"""

import json
import sys
from pathlib import Path
from typing import Any

import pytest

UNIT = Path(__file__).resolve().parents[1] / "unit"
sys.path.insert(0, str(UNIT))

import acceptance_record_v0100 as module  # noqa: E402
import five_tier as ft  # noqa: E402
import test_five_tier_harness as golden  # noqa: E402
from acceptance_record_v0100 import RecordError, build_record, main  # noqa: E402

from eta_rxncat.core import SchedulerRun  # noqa: E402
from eta_rxncat.orchestrator.run_plan import load_run_plan  # noqa: E402

CU_PLAN = Path(__file__).resolve().parent / "data" / "openconf_cu" / "cu_ts.uma.plan.yaml"
SCIS = {
    "smiles": "C=C(/C=C/OC)OC",
    "random_seed": 42,
    "openconf": {"diene_v1": {"s_cis": 2, "total": 3}, "none": {"s_cis": 0, "total": 3}},
    "engine_members": [{"label": "main", "s_cis": 1, "total": 3, "without_geometry": 0}],
}


def write_json(path: Path, value: Any) -> None:
    """One JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def reviews(run_dir: Path) -> None:
    """A ``ts_review.json`` with one row per TS ensemble member of the run, if it has TS units."""
    record = SchedulerRun.model_validate_json((run_dir / "scheduler_run.json").read_bytes())
    if not record.ts_units:
        return
    rows = [
        {
            "ts_id": f"{u.node_id}.{u.template_id}.{u.level_id}.m{m.index}",
            "n_imaginary": 1,
        }
        for u in record.ts_units
        if u.ensemble is not None
        for m in u.ensemble.members
    ]
    write_json(run_dir / "ts_review.json", rows)


def tier_outputs(root: Path, tier: str, engine: str) -> None:
    """A tier x engine's golden runs, rows and delta, written by the harness itself."""
    out = root / f"{tier}.{engine}"
    exo = golden.fake_relaxed_exo() if tier == "t4" else None
    if tier == "t5":
        commands = [(n, ft.t5_node_plan(engine, n)) for n in ft.T5_TS_NODES]
    else:
        commands = ft.tier_commands(tier, engine, exo_start=exo)
    for order, (label, plan) in enumerate(commands):
        first = tier == "t2" and label == "gas"
        record = golden.golden_record(plan, engine, label, golden.Tweaks(), first_run=first)
        reviews(ft.write_run(out, label, order, plan, record, 10.0 + order))
    if tier == "t1":
        write_json(out / ft.SCIS_FILE, SCIS)
    results = ft.evaluate(ft.case_for(tier), ft.assemble(out, tier, engine))
    ft.write_assertions(out, results)
    # the promoted v0.9.0 fixtures of Tiers 1-4 are the real ones; Tier 5 has none
    ft.write_tier_delta(out, tier, engine, results)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The whole root: five tiers x two engines, the two Cu TS runs and a stopped Cu minimum."""
    root = tmp_path_factory.mktemp("record") / "v0.10.0"
    for tier in ft.TIERS:
        for engine in ft.ENGINES:
            tier_outputs(root, tier, engine)
    plan = load_run_plan(CU_PLAN)
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(golden.BARRIERS, "cu_ts", 10.0)
        for engine in ft.ENGINES:
            record = golden.golden_record(plan, engine, "main", golden.Tweaks())
            run_dir = root / f"cu_ts.{engine}"
            write_json(run_dir / "scheduler_run.json", record.model_dump(mode="json"))
            write_json(run_dir / "command.json", {"wall_time_s": 42.0})
            reviews(run_dir)
    write_json(root / "cu_min.uma" / "cu_min.json", {"stopped": "not run here"})
    for run_dir in module.CREST_RUNS.values():
        source = root / "cu_ts.uma"
        for name in ("scheduler_run.json", "command.json", "ts_review.json"):
            write_json(root / run_dir / name, json.loads((source / name).read_text("utf-8")))
        write_json(root / run_dir / "crest_vs_openconf.json", {"templates": [], "selectivity": {}})
    write_json(root / module.CREST_LOOSE / "loose_pucker.json", {"outcome": "not_reproduced"})
    return root


@pytest.fixture
def root(built: Path, tmp_path: Path) -> Path:
    """A private copy of the built root, so a test may break it."""
    copy = tmp_path / "v0.10.0"
    for path in built.rglob("*"):
        if path.is_file():
            target = copy / path.relative_to(built)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
    return copy


def test_the_record_is_byte_stable_and_holds_five_tiers_on_two_engines(
    root: Path, tmp_path: Path
) -> None:
    """Two generations write the same bytes; the G5 keys are all there."""
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    assert main([str(root), str(first)]) == 0
    assert main([str(root), str(second)]) == 0
    assert first.read_bytes() == second.read_bytes()
    record = json.loads(first.read_text(encoding="utf-8"))
    keys = {f"{t}.{e}" for t in ft.TIERS for e in ft.ENGINES}
    assert set(record["tiers"]) == keys == set(record["tier_delta"])
    assert record["t1_scis_supplement"]["status"] == "reported"
    assert record["t1_scis_supplement"]["openconf"] == SCIS["openconf"]
    assert record["tier_delta"]["t1.uma"]["v0.9.0"] is not None
    assert record["tier_delta"]["t5.uma"]["v0.9.0"] is None
    assert record["tiers"]["t1.gfn2"]["ts_review"] == []
    assert record["tiers"]["t3.gfn2"]["ts_review"]


@pytest.mark.parametrize(
    "missing",
    [
        "t1.gfn2/assertions.json",
        "t1.uma/t1_scis_supplement.json",
        "t2.uma/tier_delta.json",
        "t3.gfn2/walls.json",
        "t3.uma/runs/main/ts_review.json",
        "t4.gfn2/runs/pruned/scheduler_run.json",
        "t5.uma/tier_delta.json",
        "cu_ts.gfn2/command.json",
        "cu_min.uma/cu_min.json",
        "crest_t5.uma/crest_vs_openconf.json",
        "crest_cu_ts.uma/ts_review.json",
        "crest_loose_pucker.uma/loose_pucker.json",
    ],
)
def test_a_missing_input_is_refused_and_nothing_is_written(
    root: Path, tmp_path: Path, missing: str
) -> None:
    """Every missing file refuses the record."""
    (root / missing).unlink()
    with pytest.raises(RecordError):
        build_record(root)
    out = tmp_path / "out.json"
    assert main([str(root), str(out)]) == 1
    assert not out.exists()


def edit(path: Path, change: Any) -> None:
    """Rewrite one JSON file through ``change``."""
    value = json.loads(path.read_text(encoding="utf-8"))
    change(value)
    path.write_text(json.dumps(value), encoding="utf-8")


def test_a_delta_that_disagrees_with_the_rows_is_refused(root: Path) -> None:
    """The delta's v0.10.0 side must be the assertion rows."""
    edit(root / "t2.gfn2" / "tier_delta.json", lambda d: d["rows"][0].update({"v0.10.0": None}))
    with pytest.raises(RecordError, match="disagree"):
        build_record(root)


def test_a_promoted_tier_without_a_v090_side_is_refused(root: Path) -> None:
    """Only Tier 5 may have an empty v0.9.0 side."""
    edit(root / "t3.uma" / "tier_delta.json", lambda d: d.update({"v0.9.0": None}))
    with pytest.raises(RecordError, match="no v0.9.0 side"):
        build_record(root)


def test_openconf_counts_that_differ_between_the_engines_are_refused(root: Path) -> None:
    """The CPU counts are engine-independent."""
    edit(
        root / "t1.uma" / module.SCIS_FILE,
        lambda d: d["openconf"]["none"].update({"s_cis": 1}),
    )
    with pytest.raises(RecordError, match="differ"):
        build_record(root)


def test_a_failed_gated_row_is_recorded_as_it_stands(root: Path) -> None:
    """A pass that became a fail is a finding for TJ, never refused or tuned."""
    row_id = "t1.conformers"

    def fail_rows(rows: list[dict[str, Any]]) -> None:
        next(r for r in rows if r["id"] == row_id)["status"] = "fail"

    def fail_delta(delta: dict[str, Any]) -> None:
        next(r for r in delta["rows"] if r["id"] == row_id)["v0.10.0"]["status"] = "fail"

    edit(root / "t1.uma" / "assertions.json", fail_rows)
    edit(root / "t1.uma" / "tier_delta.json", fail_delta)
    block = build_record(root)["tiers"]["t1.uma"]
    assert block["status"] == "fail"
    assert block["failed_rows"] == [row_id]


def verdict_evidence(root: Path, *, skipped: int = 0, scrub_exit: int = 0) -> Path:
    """A complete evidence directory for the verdict; ``skipped`` is the tutorial E2E's count."""
    root.mkdir()
    (root / "verdict_run_sha").write_text("a" * 40 + "\n", encoding="utf-8")
    for name in module.VERDICT_CHECKS:
        code = scrub_exit if name == "publish_scrub" else 0
        (root / f"{name}.exit").write_text(f"{code}\n", encoding="utf-8")
        (root / f"{name}.log").write_text("clean\n", encoding="utf-8")
    for name in module.VERDICT_SUITES:
        skips = skipped if name == "tutorial_e2e" else 0
        (root / f"{name}.exit").write_text("0\n", encoding="utf-8")
        (root / f"{name}.xml").write_text(
            f'<testsuites><testsuite tests="{3 + skips}" failures="0" errors="0" '
            f'skipped="{skips}" time="1.5"/></testsuites>',
            encoding="utf-8",
        )
        tail = f", {skips} skipped" if skips else ""
        (root / f"{name}.log").write_text(f"3 passed{tail} in 1.50s\n", encoding="utf-8")
    return root


def test_the_verdict_is_read_from_the_evidence(tmp_path: Path) -> None:
    """Sha, checks and both forks' counts come from the files, and the record keeps its rows."""
    record = tmp_path / "r.json"
    record.write_text(json.dumps({"version": "0.10.0", "tiers": {}}), encoding="utf-8")
    assert main(["verdict", str(record), str(verdict_evidence(tmp_path / "e"))]) == 0
    written = json.loads(record.read_text(encoding="utf-8"))
    assert written["tiers"] == {}
    assert written["verdict"]["status"] == "pass"
    assert written["verdict"]["verdict_run_sha"] == "a" * 40
    assert written["verdict"]["checks"]["publish_scrub"] == {"exit": 0, "seen": "clean"}
    assert written["verdict"]["suites"]["default_noextras"]["passed"] == 3
    assert "verdict/tutorial_e2e.xml" in written["verdict"]["inputs"]


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [({"skipped": 1}, "tutorial_e2e: 1 skipped"), ({"scrub_exit": 1}, "publish_scrub exited 1")],
)
def test_a_refused_verdict_writes_nothing(
    tmp_path: Path, kwargs: dict[str, int], message: str
) -> None:
    """A skipped tutorial E2E or a red check refuses; the record stays byte-equal."""
    record = tmp_path / "r.json"
    record.write_text(json.dumps({"version": "0.10.0"}), encoding="utf-8")
    before = record.read_bytes()
    with pytest.raises(RecordError, match=message):
        module.write_verdict(record, verdict_evidence(tmp_path / "e", **kwargs))
    assert record.read_bytes() == before


def test_the_verdict_is_refused_for_another_version(tmp_path: Path) -> None:
    """The verdict step only adds to a v0.10.0 record."""
    record = tmp_path / "r.json"
    record.write_text(json.dumps({"version": "0.9.0"}), encoding="utf-8")
    with pytest.raises(RecordError, match="not a v0.10.0 record"):
        module.write_verdict(record, verdict_evidence(tmp_path / "e"))
