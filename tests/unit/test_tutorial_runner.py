"""The tutorial runner and the CPA tutorial, offline (v0.10.1, R14, R15).

The tutorials here run the real ``eta-rxncat`` commands; ``run`` uses the fake engine of
``test_scheduler``, through a shim named ``eta-rxncat`` first on ``PATH``. The case is Falcone and
Grayson, DOI 10.1039/d0ob02458a; every free energy compared is quasi-RRHO (Grimme 2012, DOI
10.1002/chem.201200497).
"""

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
import yaml
from si_data import requires_cpa

TESTS = Path(__file__).resolve().parents[1]
ROOT = TESTS.parent
sys.path.insert(0, str(TESTS / "e2e"))
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

import build_case_graph  # noqa: E402
import tutorial_runner  # noqa: E402
from test_scheduler import toy_plan  # noqa: E402

from eta_rxncat.casestudy import CaseSpec  # noqa: E402

CASES = TESTS / "e2e" / "data" / "cases"
CASE_ID = "cpa-aza-cope-falcone2021"
TUTORIAL = ROOT / "docs" / "tutorials" / "cpa-aza-cope.md"

SHIM = """#!{python}
import sys

sys.path[:0] = {paths!r}

import os

import test_scheduler as toy

import eta_rxncat.orchestrator.scheduler as scheduler
from eta_rxncat import cli

scheduler._ts_optimizer = lambda level: toy.TagTS()
scheduler._minimizer = lambda level: toy.HybridMinimizer()
os.getloadavg = lambda: (0.0, 0.0, 0.0)
toy.DE_KCAL["costly"] = 4.0
sys.exit(cli.main(sys.argv[1:], _engine_factory=toy.factory))
"""


def environment(tmp_path: Path, cases: Path) -> dict[str, str]:
    """``eta-rxncat`` on the fake engine and ``python`` from this environment, first on PATH."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    paths = [str(TESTS / "unit" / "orchestrator"), str(TESTS / "unit" / "mapping")]
    shim = bin_dir / "eta-rxncat"
    shim.write_text(SHIM.format(python=sys.executable, paths=paths), encoding="utf-8")
    shim.chmod(0o755)
    path = os.pathsep.join([str(bin_dir), str(Path(sys.executable).parent), os.environ["PATH"]])
    return {**os.environ, "ETA_CASES": str(cases), "PATH": path}


def write_invented_structures(case_dir: Path, manifest: dict[str, Any]) -> None:
    """The case's four structures and graph, at invented points: the SI isn't in git.

    Each file holds the case's elements in the SI's row order, row ``i`` at ``(2 i, 0, 0)``. The
    manifest's sha256s follow, and the graph is built from the skeleton. The toy plan never reads
    them; ``load_case`` and the compare block do.
    """
    skeleton = case_dir / "graph" / "cpa.graph.skeleton.yaml"
    symbols: dict[str, list[str]] = {}
    for node in yaml.safe_load(skeleton.read_text(encoding="utf-8"))["nodes"]:
        state = node["templates"][0]["components"][0]["state"]
        by_row = dict(zip(state["si_source"]["order"], state["symbols"], strict=True))
        symbols[node["id"]] = [by_row[i] for i in range(len(by_row))]
    (case_dir / "xyz").mkdir()
    for row in manifest["structures"]:
        atoms = symbols[row["id"]]
        lines = [f"{s} {2.0 * i:.1f} 0.0 0.0" for i, s in enumerate(atoms)]
        body = "\n".join([str(len(atoms)), "invented points", *lines]) + "\n"
        (case_dir / row["file"]).write_text(body, encoding="utf-8")
        row["sha256"] = hashlib.sha256(body.encode()).hexdigest()
    (case_dir / "graph" / "cpa.graph.yaml").write_text(
        build_case_graph.render(case_dir, skeleton), encoding="utf-8"
    )


def toy_case(tmp_path: Path, *, window: tuple[float, float] | None = None) -> Path:
    """A cases directory whose CPA case runs the toy plan and compares one of its differences.

    The manifest is the real one; the structures are invented; the tutorial plan is the toy
    plan and the one comparison reads it, ungated, or gated by ``window``.
    """
    cases = tmp_path / "cases"
    case_dir = cases / CASE_ID
    shutil.copytree(CASES / CASE_ID, case_dir)
    (case_dir / "si.sha256").unlink()
    plan = toy_plan().model_dump(mode="json")
    (case_dir / "plans" / "uma.plan.yaml").write_text(yaml.safe_dump(plan), encoding="utf-8")
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    write_invented_structures(case_dir, manifest)
    row = copy.deepcopy(next(c for c in manifest["comparisons"] if c["id"] == "K1"))
    row["selector"] = {
        "kind": "node_difference",
        "level_id": "low",
        "from_node_ids": ["R"],
        "to_node_ids": ["TSn"],
    }
    row["gate"] = None
    if window is not None:
        row["gate"] = {
            "kind": "window",
            "window_kcal_mol": list(window),
            "margin_kcal_mol": 1.0,
            "basis": {"path": "basis.json", "sha256": "0" * 64},
        }
        confirmed = next(r for r in manifest["literature"] if r["id"] == "L3p")
        confirmed["confirmation"] = {
            "status": "confirmed",
            "confirmed_on": "2026-12-03",
            "confirmation_ref": "test",
        }
    manifest["comparisons"] = [row]
    (case_dir / "case.yaml").write_text(
        yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    return cases


def tutorial_blocks() -> list[str]:
    """The runnable blocks of the CPA tutorial."""
    return tutorial_runner.extract_blocks(TUTORIAL.read_text(encoding="utf-8"))


def run_in(tmp_path: Path, blocks: list[str], cases: Path) -> list[Any]:
    """Run ``blocks`` in ``tmp_path/scratch`` against ``cases`` on the fake engine."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    return tutorial_runner.run_blocks(blocks, scratch, environment(tmp_path, cases))


# --- Extraction -------------------------------------------------------------------------------


def test_blocks_are_extracted_in_order_and_other_fences_are_not() -> None:
    """A fence quoted inside a longer one is text."""
    text = (
        "```sh\nplain\n```\n```sh eta-run\none\n```\ntext\n"
        "````markdown\n```sh eta-run\nquoted\n```\n````\n```sh eta-run\ntwo\nthree\n```\n"
    )
    assert tutorial_runner.extract_blocks(text) == ["one\n", "two\nthree\n"]


@pytest.mark.parametrize(
    "opening",
    ["```bash eta-run", "```sh  eta-run", "```sh eta-run x", "````sh eta-run", "  ```sh eta-run"],
)
def test_another_form_of_the_fence_is_refused(opening: str) -> None:
    """A block meant to run is never skipped in silence."""
    with pytest.raises(tutorial_runner.TutorialError, match="not a"):
        tutorial_runner.extract_blocks(f"{opening}\ntrue\n````\n")


@pytest.mark.parametrize("text", ["```sh eta-run\ntrue\n", "```sh\ntrue\n"])
def test_an_unterminated_fence_is_refused(text: str) -> None:
    """Either kind of fence left open."""
    with pytest.raises(tutorial_runner.TutorialError, match="never closed"):
        tutorial_runner.extract_blocks(text)


# --- Running ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "block",
    [
        "cd ..\n",
        "cd /\n",
        "cd\n",
        "cd -\n",
        "cd ~/x\n",
        'cd "$HOME"\n',
        "mkdir -p a && cd a/../..\n",
        "true; pushd ..\n",
        "(cd ../elsewhere && true)\n",
        "cd a\ncd ../..\n",
    ],
)
def test_a_block_that_leaves_the_scratch_directory_is_refused_before_any_runs(
    tmp_path: Path, block: str
) -> None:
    """Requirement 2: every way out, including a target the shell would compute."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    with pytest.raises(tutorial_runner.TutorialError, match="cd"):
        tutorial_runner.run_blocks(["touch ran\n", block], scratch, dict(os.environ))
    assert not (scratch / "ran").exists()


def test_a_cd_inside_the_scratch_directory_runs(tmp_path: Path) -> None:
    """Down and back up, never out."""
    (result,) = tutorial_runner.run_blocks(
        ["mkdir -p a/b && cd a && cd b\ncd ..\ntouch here\n"], tmp_path, dict(os.environ)
    )
    assert result.returncode == 0
    assert (tmp_path / "a" / "here").exists()


@pytest.mark.parametrize("failing", ["false\n", "false | true\n", 'echo "$UNSET_NAME"\n'])
def test_a_non_zero_exit_stops_the_run_and_is_recorded(tmp_path: Path, failing: str) -> None:
    """Requirement 4: a failed command, pipe or unset name fails the tutorial."""
    results = tutorial_runner.run_blocks(
        ["true\n", failing, "touch after\n"], tmp_path, dict(os.environ)
    )
    assert [r.returncode == 0 for r in results] == [True, False]
    assert "exit" in tutorial_runner.failure_text(results)
    assert not (tmp_path / "after").exists()


# --- The comparison's assertions --------------------------------------------------------------


def comparison_row(row_id: str, verdict: str, code: str | None = None) -> dict[str, Any]:
    """The keys of a ``case_comparison.json`` row the assertions read."""
    return {"id": row_id, "verdict": verdict, "code": code}


@pytest.mark.parametrize(
    ("row", "problem"),
    [
        (comparison_row("K1", "fail"), True),
        (comparison_row("K1", "fail", "quantity_missing"), True),
        (comparison_row("K1", "pass"), False),
        (comparison_row("K1", "reported", "unconfirmed_not_gated"), False),
    ],
)
def test_only_a_gated_row_must_pass(row: dict[str, Any], problem: bool) -> None:
    """A downgraded (unconfirmed) row is reported; a reported row only has to be there."""
    report = {"rows": [row, comparison_row("K3", "missing", "plan_run_missing")]}
    found = tutorial_runner.comparison_problems(report, {"K1": True, "K3": False})
    assert bool(found) is problem


def test_a_missing_row_is_a_problem() -> None:
    """Every comparison of the case has a row."""
    problems = tutorial_runner.comparison_problems({"rows": []}, {"K3": False})
    assert problems == ["K3: no row"]


# --- The CPA tutorial -------------------------------------------------------------------------


def test_the_tutorial_has_the_five_blocks_in_order() -> None:
    """Check, run, summary, compare, bundle: ``case check`` comes before ``case compare``."""
    blocks = tutorial_blocks()
    starts = [block.split()[:3] for block in blocks]
    assert [s[:2] for s in starts[:4]] == [
        ["eta-rxncat", "case"],
        ["eta-rxncat", "run"],
        ["eta-rxncat", "summary"],
        ["eta-rxncat", "case"],
    ]
    assert starts[0][2] == "check" and starts[3][2] == "compare"
    assert starts[4][0] == "python" and "write_review_bundle" in blocks[4]
    assert len(blocks) == 5


def test_the_setup_block_points_at_the_cases_from_the_repository_root() -> None:
    """M-6: from a source checkout, ``$ETA_CASES`` relative to the root."""
    text = TUTORIAL.read_text(encoding="utf-8")
    assert "from a source checkout" in text
    (export,) = [line for line in text.splitlines() if line.startswith("export ETA_CASES=")]
    shown = subprocess.run(
        ["bash", "-euc", f'{export}\nprintf %s "$ETA_CASES"'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert Path(shown) == CASES


def test_the_tutorial_cites_every_paper() -> None:
    """Requirement 1: the case's DOI, the method papers and Grimme 2012."""
    text = TUTORIAL.read_text(encoding="utf-8")
    manifest = yaml.safe_load((CASES / CASE_ID / "case.yaml").read_text(encoding="utf-8"))
    spec = CaseSpec.model_validate(manifest)
    for doi in [
        *(c.doi for c in spec.citations),
        "10.52202/085713-4310",  # UMA
        "10.1021/acs.jctc.8b01176",  # GFN2-xTB
        "10.1021/acs.jctc.1c00471",  # ALPB
        "10.1002/chem.201200497",  # Grimme 2012
    ]:
        assert doi in text, doi
    assert "arXiv.org/abs/2505.08762".lower() in text.lower()  # OMol25
    assert (CASES / CASE_ID / spec.tutorial).resolve() == TUTORIAL


@requires_cpa
def test_the_real_case_check_block_passes_offline(tmp_path: Path) -> None:
    """The first block, on the committed case."""
    (result,) = run_in(tmp_path, tutorial_blocks()[:1], CASES)
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("OK ")


def test_every_tutorial_block_runs_on_the_fake_engine(tmp_path: Path) -> None:
    """Blocks 2 to 5, verbatim: run, summary, compare and the bundle with the case section."""
    cases = toy_case(tmp_path)
    results = run_in(tmp_path, tutorial_blocks()[1:], cases)
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    scratch = tmp_path / "scratch"
    report = json.loads((scratch / "comparison" / "case_comparison.json").read_bytes())
    assert tutorial_runner.comparison_problems(report, {"K1": False}) == []
    assert report["rows"][0]["eta_value_kcal_mol"] is not None
    document = json.loads((scratch / "bundle" / "run_data.json").read_bytes())
    (row,) = document["case"]["rows"]
    assert row["node_ids"] == ["R", "TSn"] and row["class"] == "derived"
    assert "Case study" in (scratch / "bundle" / "index.html").read_text(encoding="utf-8")


def test_a_changed_command_fails(tmp_path: Path) -> None:
    """Requirement 4: the tutorial's own command, misspelt."""
    blocks = tutorial_blocks()
    changed = blocks[0].replace("case check", "case chekc")
    assert changed != blocks[0]
    (result,) = run_in(tmp_path, [changed], CASES)
    assert result.returncode != 0


def test_a_gated_fail_fails(tmp_path: Path) -> None:
    """The compare block exits 1 on a gated fail, and the assertions name the row."""
    cases = toy_case(tmp_path, window=(900.0, 910.0))
    results = run_in(tmp_path, tutorial_blocks()[1:4], cases)
    assert [r.returncode for r in results] == [0, 0, 1]
    assert "fail: K1" in tutorial_runner.failure_text(results)
    report = json.loads((tmp_path / "scratch" / "comparison" / "case_comparison.json").read_bytes())
    assert tutorial_runner.comparison_problems(report, {"K1": True}) == [
        "K1: gated and fail [None]"
    ]


def block(code: int) -> tutorial_runner.BlockResult:
    """A fake block result that exited ``code``."""
    return tutorial_runner.BlockResult(f"cmd{code}\n", code, "out\n", f"err{code}\n", 0.0)


def test_the_ensemble_blocks_are_judged_by_their_own_exit() -> None:
    """Slice 12: a failed block is reported with its own text; ``compare`` at 1 is a verdict."""
    ok, bad = block(0), block(2)
    assert tutorial_runner.ensemble_problems([ok, ok, ok]) == ""
    assert tutorial_runner.ensemble_problems([ok, ok, block(1)]) == ""
    failed_run = tutorial_runner.ensemble_problems([block(1)])
    assert "exit 1 from block" in failed_run and "err1" in failed_run
    failed_summary = tutorial_runner.ensemble_problems([ok, bad])
    assert "exit 2 from block" in failed_summary and "err2" in failed_summary
    failed_compare = tutorial_runner.ensemble_problems([ok, ok, bad])
    assert "exit 2 from block" in failed_compare and "err2" in failed_compare
    assert "blocks ran" in tutorial_runner.ensemble_problems([ok, ok])
