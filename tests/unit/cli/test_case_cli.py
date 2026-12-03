"""``eta-rxncat case check`` and ``case compare`` (v0.10.1 slice 02, requirement 6)."""

import json
import shutil
from pathlib import Path

import pytest
import yaml

from eta_rxncat import cli
from eta_rxncat.core import SchedulerRun
from eta_rxncat.orchestrator.reporting import RunPair, plan_digest, summarize, summary_text
from eta_rxncat.orchestrator.run_plan import load_run_plan

UNIT = Path(__file__).resolve().parents[1]
DATA = UNIT / "casestudy" / "data"
FIXTURE = UNIT.parent / "fixtures" / "v0.8.0" / "t4_pruned.uma" / "scheduler_run.json"


def real_summary(tmp_path: Path) -> Path:
    """The real-writer summary of the promoted record, re-addressed to the minimal case's plan."""
    plan = load_run_plan(DATA / "minimal" / "plans" / "gfn2.plan.json")
    run = SchedulerRun.model_validate_json(FIXTURE.read_bytes())
    nodes = {
        k: v.model_copy(update={"g_hartree_by_level": {"gfn2": -11.0 - i}})
        for i, (k, v) in enumerate(sorted(run.nodes.items()))
    }
    run = run.model_copy(update={"plan_sha256": plan_digest(plan), "nodes": nodes})
    path = tmp_path / "summary.json"
    path.write_text(summary_text(summarize([RunPair(run, plan, "ab" * 32)])), encoding="utf-8")
    return path


def case_copy(tmp_path: Path) -> Path:
    """A private copy of the synthetic data; returns the minimal case manifest."""
    shutil.copytree(DATA, tmp_path / "data")
    return tmp_path / "data" / "minimal" / "case.yaml"


def test_check_prints_ok(capsys: pytest.CaptureFixture[str]) -> None:
    """Exit 0 and one ``OK`` line."""
    case = DATA / "formulas" / "case.yaml"
    assert cli.main(["case", "check", str(case)]) == 0
    assert capsys.readouterr() == (f"OK {case}\n", "")


def test_check_prints_one_code_per_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Two defects give two sorted code lines on stdout, their subjects on stderr; exit 1."""
    case = case_copy(tmp_path)
    manifest = yaml.safe_load(case.read_text(encoding="utf-8"))
    manifest["structures"][0]["sha256"] = "0" * 64
    manifest["citations"][0]["doi"] = "10.1000/none"
    case.write_text(yaml.safe_dump(manifest, allow_unicode=True), encoding="utf-8")
    assert cli.main(["case", "check", str(case)]) == 1
    out, err = capsys.readouterr()
    assert out == "doi_not_in_readme\nsha256_mismatch\n"
    assert err == "doi_not_in_readme: grimme2012\nsha256_mismatch: H2\n"


@pytest.mark.parametrize("action", ["check", "compare"])
def test_an_unloadable_manifest_is_manifest_invalid(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    """The single closed code on stdout, the message on stderr, exit 1, nothing written."""
    case = case_copy(tmp_path)
    case.write_text("schema_version: 1\n", encoding="utf-8")
    extra = [str(real_summary(tmp_path)), "--out", str(tmp_path / "out")]
    assert cli.main(["case", action, str(case), *(extra if action == "compare" else [])]) == 1
    out, err = capsys.readouterr()
    assert out == "manifest_invalid\n" and err.startswith("manifest_invalid: ")
    assert not (tmp_path / "out").exists()


def test_compare_writes_both_files(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Exit 0 with no gated fail: ``case_comparison.json`` and ``comparison.csv``."""
    out = tmp_path / "out"
    case = DATA / "minimal" / "case.yaml"
    argv = ["case", "compare", str(case), str(real_summary(tmp_path)), "--out", str(out)]
    assert cli.main(argv) == 0
    assert capsys.readouterr() == (f"OK {out}\n", "")
    assert sorted(p.name for p in out.iterdir()) == ["case_comparison.json", "comparison.csv"]
    body = json.loads((out / "case_comparison.json").read_text(encoding="utf-8"))
    assert body["rows"][0]["verdict"] == "reported" and body["case_id"] == "synthetic-minimal"


def test_compare_exits_one_on_a_gated_fail_and_on_a_bad_summary(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A gated ``missing`` is a fail (files still written); a non-summary is one error code."""
    out = tmp_path / "out"
    case = DATA / "formulas" / "case.yaml"
    summary = real_summary(tmp_path)  # a run of another plan: every gated row is missing
    assert cli.main(["case", "compare", str(case), str(summary), "--out", str(out)]) == 1
    assert capsys.readouterr().err == "fail: K1\nfail: K2\n"
    assert (out / "case_comparison.json").is_file()
    bad = tmp_path / "bad.json"
    bad.write_text("{}")
    argv = ["case", "compare", str(case), str(bad), "--out", str(tmp_path / "o")]
    assert cli.main(argv) == 1
    assert capsys.readouterr() == ("", "error: invalid_summary\n")


def test_a_usage_error_exits_two(tmp_path: Path) -> None:
    """No action, no summary or no ``--out`` is a usage error."""
    case = str(DATA / "minimal" / "case.yaml")
    assert cli.main(["case"]) == 2
    assert cli.main(["case", "compare", case, "--out", str(tmp_path)]) == 2
    assert cli.main(["case", "compare", case, "summary.json"]) == 2
