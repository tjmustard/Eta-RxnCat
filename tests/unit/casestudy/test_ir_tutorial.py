"""The Ir tutorial, offline (v0.10.6 slice 03).

The tutorial's blocks run the real ``eta-rxncat`` commands. The first, ``case check``, runs on the
case with its SI files (skipped without ``ETA_RXNCAT_SI_DIR``). The others run ``run`` on the fake
engine of ``test_scheduler`` through a shim, on a toy plan with the case's node ids; the toy is
neutral and opts out of the bond-motion check, because the fake engine has no charged chemistry. The
real charged run is the E2E. The case is Faiges, Borràs, Pastor, Pàmies, Besora and Diéguez, DOI
10.1021/acs.organomet.1c00450; every free energy reported is quasi-RRHO (Grimme 2012, DOI
10.1002/chem.201200497), and none is compared.
"""

import json
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

TESTS = Path(__file__).resolve().parents[2]
ROOT = TESTS.parent
sys.path.insert(0, str(TESTS / "unit"))
sys.path.insert(0, str(TESTS / "e2e"))
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

import tutorial_runner  # noqa: E402
from si_data import requires_ir  # noqa: E402
from test_scheduler import level, toy_plan, ts_start  # noqa: E402
from test_tutorial_runner import environment  # noqa: E402

from eta_rxncat.casestudy.si import read_manifest, resolve_case_file  # noqa: E402
from eta_rxncat.core import RunPlan  # noqa: E402

CASES = TESTS / "e2e" / "data" / "cases"
CASE_ID = "ir-ps-hydrogenation-faiges2021"
TUTORIAL = ROOT / "docs" / "tutorials" / "ir-ps-hydrogenation-faiges2021.md"
NODES = ("L2_S", "L2_R", "L1_S", "L1_R")
HARTREE_KCAL_MOL = 627.5094740631


def toy() -> RunPlan:
    """The case's four TS node ids on the fake engine, with the case's two levels."""
    data = toy_plan().model_dump(mode="json")
    data["graph"]["nodes"] = [
        {
            "id": node_id,
            "label": node_id,
            "kind": "transition_state",
            "priority": 1,
            "templates": [
                {
                    "id": "t1",
                    "rank": 1,
                    "components": [
                        {"state": ts_start(shift, tag).model_dump(mode="json"), "count": 1}
                    ],
                }
            ],
        }
        for node_id, tag, shift in zip(
            NODES, ("seed", "costly", "seed", "costly"), (0, 10, 20, 30), strict=True
        )
    ]
    data["graph"]["pathway_pruning_rules"] = []
    data["species"] = []
    binding = data["ts"][0]
    data["ts"] = [
        {
            **binding,
            "node_id": node_id,
            "templates": [{**binding["templates"][0], "template_id": "t1"}],
            "reactant_node_ids": [],
        }
        for node_id in NODES
    ]
    data["levels"] = [
        {**level("low"), "id": "uma"},
        {**level("mid"), "id": "gfn2_alpb_ch2cl2"},
    ]
    data["opt_level_ids"] = ["uma"]
    data["refine_levels"] = [{"level_id": "gfn2_alpb_ch2cl2", "kind": "single_point"}]
    data["ensemble_options"] = {"seeds_only_bool": True}
    data["topology_policy"] = "report"
    data["selectivity_kind"] = None
    return RunPlan.model_validate(data)


def case_copy(root: Path) -> Path:
    """A cases directory holding the case and its SI files, with the README ``case check`` reads."""
    cases = root / "tests" / "e2e" / "data" / "cases"
    case_dir = cases / CASE_ID
    shutil.copytree(CASES / CASE_ID, case_dir)
    # the copy is in-tree: the test rewrites the plan, so it holds the SI files itself
    for rel in read_manifest(case_dir):
        (case_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(resolve_case_file(CASES / CASE_ID / rel), case_dir / rel)
    (case_dir / "si.sha256").unlink()
    shutil.copy(ROOT / "README.md", root / "README.md")
    return cases


def toy_case(root: Path) -> Path:
    """``case_copy`` with the toy plan, and V1 unconfirmed in the test only.

    The toy energies are no measure of TJ's window, so V1 is reported, not gated.
    """
    cases = case_copy(root)
    case_dir = cases / CASE_ID
    _write_yaml(case_dir / "plans" / "uma.plan.yaml", toy().model_dump(mode="json"))
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    (row,) = [row for row in manifest["literature"] if row["id"] == "V1"]
    row["confirmation"] = {"status": "unconfirmed"}
    _write_yaml(case_dir / "case.yaml", manifest)
    return cases


def _write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def tutorial_blocks() -> list[str]:
    """The runnable blocks of the Ir tutorial."""
    return tutorial_runner.extract_blocks(TUTORIAL.read_text(encoding="utf-8"))


def run_in(tmp_path: Path, blocks: Sequence[str], cases: Path) -> list[Any]:
    """Run ``blocks`` in ``tmp_path/scratch`` against ``cases`` on the fake engine."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    return tutorial_runner.run_blocks(list(blocks), scratch, environment(tmp_path, cases))


def test_the_tutorial_has_the_five_blocks_in_order() -> None:
    """Check, run, summary, compare, bundle: ``case check`` comes before ``case compare``."""
    starts = [block.split()[:3] for block in tutorial_blocks()]
    assert len(starts) == 5
    assert [s[:2] for s in starts[:4]] == [
        ["eta-rxncat", "case"],
        ["eta-rxncat", "run"],
        ["eta-rxncat", "summary"],
        ["eta-rxncat", "case"],
    ]
    assert starts[0][2] == "check" and starts[3][2] == "compare"
    assert starts[4][0] == "python"


def test_the_setup_block_points_at_the_cases_from_the_repository_root() -> None:
    """From a source checkout, ``$ETA_CASES`` relative to the root."""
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


def test_the_tutorial_names_the_two_refusals() -> None:
    """The two codes a user of this plan may meet."""
    text = TUTORIAL.read_text(encoding="utf-8")
    for code in ("charged_ts_sampling_not_supported_v0105", "open_shell_run_not_supported_v0105"):
        assert f"`{code}`" in text, code


@requires_ir
def test_the_real_case_check_block_passes_with_the_si_files(tmp_path: Path) -> None:
    """The first block, on the case with its structures: exit 0."""
    (result,) = run_in(tmp_path, tutorial_blocks()[:1], case_copy(tmp_path / "repo"))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("OK ")


@requires_ir
def test_every_block_runs_and_v1_reads_the_node_energies(tmp_path: Path) -> None:
    """Blocks 2 to 5, verbatim: three rows, each reading ``energy: e`` of its nodes."""
    results = run_in(tmp_path, tutorial_blocks()[1:], toy_case(tmp_path / "repo"))
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    scratch = tmp_path / "scratch"

    summary = json.loads((scratch / "summary-uma" / "summary.json").read_bytes())
    (run,) = summary["runs"]
    energies = {(r["node_id"], r["level_id"]): r["e_hartree"] for r in run["node_energies"]}
    assert {node for node, _ in energies} == set(NODES)
    assert {level_id for _, level_id in energies} == {"uma", "gfn2_alpb_ch2cl2"}

    report = json.loads((scratch / "comparison" / "case_comparison.json").read_bytes())
    assert (
        tutorial_runner.comparison_problems(report, {"V1": False, "V2": False, "V3": False}) == []
    )
    expected = {
        "V1": (["L2_S"], ["L2_R"]),
        "V2": (["L1_S"], ["L1_R"]),
        "V3": (["L2_S", "L1_R"], ["L2_R", "L1_S"]),
    }
    rows = {row["id"]: row for row in report["rows"]}
    assert sorted(rows) == sorted(expected)
    assert rows["V1"]["code"] == "unconfirmed_not_gated"
    for row_id, (start, end) in expected.items():
        total = sum(energies[n, "uma"] for n in end) - sum(energies[n, "uma"] for n in start)
        assert abs(rows[row_id]["eta_value_kcal_mol"] - total * HARTREE_KCAL_MOL) < 1e-6

    document = json.loads((scratch / "bundle" / "run_data.json").read_bytes())
    nodes = {row["id"]: row["node_ids"] for row in document["case"]["rows"]}
    assert nodes == {row_id: [*start, *end] for row_id, (start, end) in expected.items()}
