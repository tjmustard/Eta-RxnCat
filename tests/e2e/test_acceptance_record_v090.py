"""The v0.9.0 acceptance record fails closed (slice 06).

A tier x engine directory is built by hand (rows, walls, summary; no scheduler runs), so the checks
read the generator's own refusals: a failed row, an unknown status, a missing wall, a row of the
wrong engine, a bundle whose file differs from its manifest. Unit-suffixed keys, order-free lists.
"""

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest

UNIT = Path(__file__).resolve().parents[1] / "unit"
sys.path.insert(0, str(UNIT / "orchestrator"))
sys.path.insert(0, str(UNIT / "mapping"))

import acceptance_record_v090 as module  # noqa: E402
from acceptance_record_v090 import (  # noqa: E402
    CANDIDATE_PATH,
    Candidates,
    RecordError,
    build_record,
    bundle_block,
    tier_block,
)
from test_acceptance_record_v080 import verdict_evidence  # noqa: E402
from test_scheduler import run, stubs, toy_plan  # noqa: E402, F401  (stubs: autouse)


def row(status: str = "pass", engine: str = "uma", **extra: Any) -> dict[str, Any]:
    """One assertion row."""
    return {
        "id": "t1.x",
        "engine": engine,
        "status": status,
        "unit": "bool",
        "kind": "physics",
    } | extra


def write(
    root: Path, key: str, rows: list[dict[str, Any]], commands: list[Any] | None = None
) -> None:
    """A tier x engine directory with rows, walls, a summary and an empty runs directory."""
    base = root / key
    (base / "runs").mkdir(parents=True)
    (base / "summary").mkdir()
    (base / "summary" / "summary.json").write_text("{}")
    (base / "assertions.json").write_text(json.dumps(rows))
    commands = [{"label": "main", "wall_time_s": 12.5}] if commands is None else commands
    (base / "walls.json").write_text(json.dumps({"commands": commands}))


def test_a_passing_tier_is_recorded_with_its_rows_and_walls(tmp_path: Path) -> None:
    """Pass, reported and not_computable rows are all kept; the wall is the commands' sum."""
    write(tmp_path, "t1.uma", [row(), row("reported", id="t1.y"), row("not_computable", id="t1.z")])
    block = tier_block(Candidates(tmp_path), "t1", "uma")
    assert block["rows_by_status"] == {"pass": 1, "fail": 0, "reported": 1, "not_computable": 1}
    assert block["walls"]["total_wall_s"] == 12.5
    assert block["stalls"]["stall_count"] == 0


def test_a_failed_row_is_refused(tmp_path: Path) -> None:
    """A gated row that failed is never recorded."""
    write(tmp_path, "t1.uma", [row(), row("fail", id="t1.bad")])
    with pytest.raises(RecordError, match="rows failed: \\['t1.bad'\\]"):
        tier_block(Candidates(tmp_path), "t1", "uma")


def test_an_unknown_status_is_refused(tmp_path: Path) -> None:
    """Only the four harness statuses are accepted."""
    write(tmp_path, "t1.uma", [row(), row("skipped", id="t1.s")])
    with pytest.raises(RecordError, match="status 'skipped'"):
        tier_block(Candidates(tmp_path), "t1", "uma")


def test_a_tier_with_no_passing_row_is_refused(tmp_path: Path) -> None:
    """All-reported is not a pass."""
    write(tmp_path, "t1.uma", [row("reported")])
    with pytest.raises(RecordError, match="no row passed"):
        tier_block(Candidates(tmp_path), "t1", "uma")


def test_a_row_of_the_other_engine_is_refused(tmp_path: Path) -> None:
    """The gfn2 directory holds gfn2 rows only."""
    write(tmp_path, "t1.gfn2", [row(engine="uma")])
    with pytest.raises(RecordError, match="engine 'uma'"):
        tier_block(Candidates(tmp_path), "t1", "gfn2")


@pytest.mark.parametrize("commands", [[], [{"label": "main", "wall_time_s": None}]])
def test_a_missing_wall_is_refused(tmp_path: Path, commands: list[Any]) -> None:
    """A command without a wall (or no command) refuses the record."""
    write(tmp_path, "t1.uma", [row()], commands)
    with pytest.raises(RecordError, match="no commands|has no wall"):
        tier_block(Candidates(tmp_path), "t1", "uma")


def bundle(root: Path, text: bytes = b"data") -> None:
    """A review directory with one listed file per expected run, and a manifest."""
    review = root / "review"
    lines = []
    for tier in module.TIERS:
        for engine in module.ENGINES:
            sub = review / f"{tier}.{engine}__main"
            sub.mkdir(parents=True)
            (sub / "run_data.json").write_bytes(text)
            digest = hashlib.sha256(text).hexdigest()
            lines.append(f"{digest}  {sub.name}/run_data.json")
            (root / f"{tier}.{engine}" / "runs" / "main").mkdir(parents=True, exist_ok=True)
    (review / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")


def test_the_bundle_block_verifies_the_manifest(tmp_path: Path) -> None:
    """Every listed file hashes to its entry and every run has a sub-bundle."""
    bundle(tmp_path)
    block = bundle_block(Candidates(tmp_path))
    assert block["sub_bundles"] == 10
    assert block["files_listed"] == 10


def test_a_bundle_file_that_differs_is_refused(tmp_path: Path) -> None:
    """A changed bundle file no longer matches its manifest line."""
    bundle(tmp_path)
    (tmp_path / "review" / "t1.uma__main" / "run_data.json").write_bytes(b"changed")
    with pytest.raises(RecordError, match="differs from the manifest"):
        bundle_block(Candidates(tmp_path))


def test_a_run_without_a_sub_bundle_is_refused(tmp_path: Path) -> None:
    """A run directory with no sub-bundle in the manifest is listed as missing."""
    bundle(tmp_path)
    (tmp_path / "t3.uma" / "runs" / "extra").mkdir(parents=True)
    with pytest.raises(RecordError, match="runs not in the bundle"):
        bundle_block(Candidates(tmp_path))


def test_the_verdict_is_refused_for_another_version(tmp_path: Path) -> None:
    """The verdict step only adds to a v0.9.0 record."""
    record = tmp_path / "r.json"
    record.write_text(json.dumps({"version": "0.8.0"}))
    with pytest.raises(RecordError, match="not a v0.9.0 record"):
        module.write_verdict(record, tmp_path)


def test_the_verdict_holds_both_numpy_forks_or_writes_nothing(tmp_path: Path) -> None:
    """The no-extras suite is required, counted and refused like the others (slice 07)."""
    record = tmp_path / "r.json"
    record.write_text(json.dumps({"version": "0.9.0"}))
    evidence = verdict_evidence(tmp_path / "e")
    before = record.read_text()
    with pytest.raises(RecordError, match="missing verdict evidence default_noextras"):
        module.write_verdict(record, evidence)
    assert record.read_text() == before
    for suffix in ("exit", "log", "xml"):
        (evidence / f"default_noextras.{suffix}").write_text(
            (evidence / f"default.{suffix}").read_text()
        )
    block = module.write_verdict(record, evidence)["verdict"]
    assert block["suites"]["default_noextras"]["passed"] == 3
    assert "verdict/default_noextras.xml" in block["inputs"]


def named_paths(value: Any) -> set[str]:
    """Every string in the record that names a candidate file."""
    if isinstance(value, str):
        return {value} if value.startswith(f"{CANDIDATE_PATH}/") else set()
    if isinstance(value, dict):
        keys = {k for k in value if isinstance(k, str) and k.startswith(f"{CANDIDATE_PATH}/")}
        return keys.union(*(named_paths(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(named_paths(v) for v in value))
    return set()


def test_every_candidate_file_the_record_names_exists(tmp_path: Path) -> None:
    """Slice 06 audit U1: the stall sources (and every other named input) are real files.

    A whole candidate tree is built (ten tier x engine directories, each with one real scheduler
    run, and a bundle); the record built from it is walked for every ``tests/candidate_outputs``
    path, and each must exist below the root. The 22 stall sources of the first record named
    ``<key>/<label>/scheduler_run.json`` instead of ``<key>/runs/<label>/scheduler_run.json``.
    """
    plan = toy_plan()
    store = tmp_path / "toy.sqlite"
    record = run(plan, store)
    root = tmp_path / "v0.9.0"
    for tier in module.TIERS:
        for engine in module.ENGINES:
            write(root, f"{tier}.{engine}", [row(engine=engine)])
            target = root / f"{tier}.{engine}" / "runs" / "main"
            target.mkdir(parents=True, exist_ok=True)
            (target / "scheduler_run.json").write_text(record.model_dump_json())
    bundle(root)
    result = build_record(root)
    named = named_paths(result)
    assert len(result["stalls"]["sources"]) == 10
    assert named >= set(result["stalls"]["sources"])
    missing = sorted(
        p
        for p in named
        for target in [root / p.removeprefix(f"{CANDIDATE_PATH}/")]
        if not (target.is_dir() if p.endswith("/") else target.is_file())
    )
    assert missing == []
