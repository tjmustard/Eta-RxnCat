"""``eta-rxncat summary`` on real records: the promoted pruned Tier 4 runs of v0.10.7 (G2).

v0.9.0 slice 03 used the v0.8.0 pairs; they left in v0.10.7 slice 06 with their geometry.
"""

import hashlib
import json
from pathlib import Path

import pytest

from eta_rxncat import cli
from eta_rxncat.orchestrator.reporting import TABLES, plan_digest
from eta_rxncat.orchestrator.run_plan import load_run_plan

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "v0.10.7"
PAIRS = ("t4.uma/runs/pruned", "t4.gfn2/runs/pruned")
FILES = ["summary.json", *[f"{t}.csv" for t in TABLES], "node_energies.csv"]  # the runs carry E


def argv(out: Path, *, runs: tuple[str, ...] = PAIRS, plans: tuple[str, ...] = PAIRS) -> list[str]:
    """The CLI arguments of a summary run over the named fixtures."""
    args = ["summary", *[str(FIXTURES / n / "scheduler_run.json") for n in runs]]
    for name in plans:
        args += ["--plan", str(FIXTURES / name / "plan.json")]
    return [*args, "--out", str(out)]


def digests(directory: Path) -> dict[str, str]:
    """The sha256 of every file in a directory."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}


def test_summary_writes_the_six_files(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Requirement 6: exit 0, ``OK <out>``, the JSON and the five CSVs."""
    out = tmp_path / "out"
    assert cli.main(argv(out)) == 0
    assert capsys.readouterr() == (f"OK {out}\n", "")
    assert sorted(p.name for p in out.iterdir()) == sorted(FILES)
    body = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    assert len(body["runs"]) == 2
    assert [r["plan_sha256"] for r in body["runs"]] == sorted(
        r["plan_sha256"] for r in body["runs"]
    )
    assert {r["plan_sha256"] for r in body["runs"]} == {
        plan_digest(load_run_plan(FIXTURES / n / "plan.json")) for n in PAIRS
    }
    assert (out / "selectivity.csv").read_text(encoding="utf-8").count("\n") == 3


def test_every_argument_order_and_a_second_write_give_the_same_bytes(tmp_path: Path) -> None:
    """G2: two writes, runs reversed, plans reversed, both reversed: the same sha256s."""
    reverse = PAIRS[::-1]
    variants = {
        "first": argv(tmp_path / "first"),
        "again": argv(tmp_path / "again"),
        "runs": argv(tmp_path / "runs", runs=reverse),
        "plans": argv(tmp_path / "plans", plans=reverse),
        "both": argv(tmp_path / "both", runs=reverse, plans=reverse),
    }
    for args in variants.values():
        assert cli.main(args) == 0
    reference = digests(tmp_path / "first")
    assert sorted(reference) == sorted(FILES)
    assert all(digests(tmp_path / name) == reference for name in variants)


def test_an_unmatched_pairing_is_one_code_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """M-4b: a run without its plan, then a plan without its run."""
    out = tmp_path / "out"
    assert cli.main(argv(out, plans=PAIRS[:1])) == 1
    missing = plan_digest(load_run_plan(FIXTURES / PAIRS[1] / "plan.json"))
    assert capsys.readouterr() == ("", f"error: unmatched_run:{missing}\n")
    assert cli.main(argv(out, runs=PAIRS[:1])) == 1
    assert capsys.readouterr() == ("", f"error: unmatched_plan:{missing}\n")
    assert not out.exists()


def test_a_duplicate_plan_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The same plan twice is one ``duplicate_plan`` code."""
    out = tmp_path / "out"
    assert cli.main(argv(out, plans=(*PAIRS, PAIRS[0]))) == 1
    code = f"duplicate_plan:{plan_digest(load_run_plan(FIXTURES / PAIRS[0] / 'plan.json'))}"
    assert capsys.readouterr() == ("", f"error: {code}\n")


def test_a_bad_file_is_a_code_not_a_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """An unreadable record, an invalid record and a missing plan each print one code."""
    bad = tmp_path / "run.json"
    bad.write_text("{}")
    plan = str(FIXTURES / PAIRS[0] / "plan.json")
    assert cli.main(["summary", str(bad), "--plan", plan, "--out", str(tmp_path / "o")]) == 1
    assert capsys.readouterr() == ("", "error: invalid_run_or_plan\n")
    missing = str(tmp_path / "absent.json")
    assert cli.main(["summary", missing, "--plan", plan, "--out", str(tmp_path / "o")]) == 1
    assert capsys.readouterr() == ("", "error: FileNotFoundError\n")


def test_a_usage_error_exits_two(tmp_path: Path) -> None:
    """No ``--plan``, no run, or no ``--out`` is a usage error."""
    record = str(FIXTURES / PAIRS[0] / "scheduler_run.json")
    assert cli.main(["summary", record, "--out", str(tmp_path)]) == 2
    assert cli.main(["summary", "--plan", "p.json", "--out", str(tmp_path)]) == 2
    assert cli.main(["summary", record, "--plan", "p.json"]) == 2
