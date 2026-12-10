"""The charged S_N2 tutorial, offline (v0.10.5 slice 03).

The tutorial's blocks run the real ``eta-rxncat`` commands. The first, ``case check``, runs on the
committed case. The others run ``run`` on the fake engine of ``test_scheduler`` through a shim, on a
toy plan with the case's node ids (``cpx`` and ``ts``); the toy is neutral and opts out of G-E,
because the fake engine has no charged chemistry. The real charged run is the E2E. The case is
Parthiban, de Oliveira and Martin, DOI 10.1021/jp0031000; every free energy reported is quasi-RRHO
(Grimme 2012, DOI 10.1002/chem.201200497), and none is compared.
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
from orchestrator_helpers import water_state  # noqa: E402
from test_scheduler import level, template, toy_plan, ts_start  # noqa: E402
from test_tutorial_runner import environment  # noqa: E402

from eta_rxncat.core import RunPlan  # noqa: E402

CASES = TESTS / "e2e" / "data" / "cases"
CASE_ID = "sn2-cl-identity-parthiban2001"
TUTORIAL = ROOT / "docs" / "tutorials" / "charged-sn2.md"
HARTREE_KCAL_MOL = 627.5094740631


def toy() -> RunPlan:
    """The case's node ids on the fake engine: one graph-identified minimum and one TS."""
    data = toy_plan().model_dump(mode="json")
    seed = water_state()
    minimum: dict[str, Any] = {
        "id": "cpx",
        "label": "cpx",
        "kind": "reactant",
        "priority": 1,
        "templates": [template("t1", seed)],
    }
    transition_state = {
        "id": "ts",
        "label": "ts",
        "kind": "transition_state",
        "priority": 1,
        "templates": [template("t1", ts_start(0, "seed"))],
    }
    data["graph"]["nodes"] = [minimum, transition_state]
    data["graph"]["pathway_pruning_rules"] = []
    data["species"] = [
        {
            "node_id": "cpx",
            "template_id": "t1",
            "component_index": 0,
            "identity": "perceived_graph",
            "conformer_options": {"seeds_only_bool": True},
            "seed_geometries": [seed.model_dump(mode="json")],
        }
    ]
    binding = data["ts"][0]
    data["ts"] = [
        {
            **binding,
            "node_id": "ts",
            "templates": [{**binding["templates"][0], "template_id": "t1"}],
            "reactant_node_ids": ["cpx"],
        }
    ]
    data["levels"] = [{**level("low"), "id": "uma"}]
    data["opt_level_ids"] = ["uma"]
    data["refine_levels"] = []
    data["ensemble_options"] = {"seeds_only_bool": True}
    data["topology_policy"] = "report"
    data["selectivity_kind"] = None
    return RunPlan.model_validate(data)


def case_copy(root: Path) -> Path:
    """A cases directory holding the committed case, with the README ``case check`` reads."""
    cases = root / "tests" / "e2e" / "data" / "cases"
    shutil.copytree(CASES / CASE_ID, cases / CASE_ID)
    shutil.copy(ROOT / "README.md", root / "README.md")
    return cases


def toy_case(root: Path) -> Path:
    """``case_copy`` with the toy plan, and L1 unconfirmed in the test only.

    The toy barrier is no measure of TJ's window, so K1 and K2 are reported, not gated.
    """
    cases = case_copy(root)
    case_dir = cases / CASE_ID
    _write_yaml(case_dir / "plans" / "uma.plan.yaml", toy().model_dump(mode="json"))
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    (row,) = manifest["literature"]
    row["confirmation"] = {"status": "unconfirmed"}
    _write_yaml(case_dir / "case.yaml", manifest)
    return cases


def _write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def tutorial_blocks() -> list[str]:
    """The runnable blocks of the S_N2 tutorial."""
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


def test_the_tutorial_names_every_charged_refusal_code() -> None:
    """Each closed code of ADR-0102 that the binder raises for charge is explained."""
    text = TUTORIAL.read_text(encoding="utf-8")
    for code in (
        "open_shell_run_not_supported_v0105",
        "charged_run_not_supported_v070",
        "level_engine_neutral_only",
        "charged_ts_sampling_not_supported_v0105",
        "charged_graph_sampling_not_supported_v0105",
        "graph_key_charge_conflict",
        "seed:no_anchor",
    ):
        assert f"`{code}`" in text, code


def test_the_real_case_check_block_passes_on_the_committed_files(tmp_path: Path) -> None:
    """The first block, on the committed case: L1 confirmed, exit 0."""
    (result,) = run_in(tmp_path, tutorial_blocks()[:1], case_copy(tmp_path / "repo"))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("OK ")


def test_every_block_runs_and_the_rows_read_node_energies(tmp_path: Path) -> None:
    """Blocks 2 to 5, verbatim: K1 and K2 read ``energy: e`` from cpx to ts; K1g is missing."""
    results = run_in(tmp_path, tutorial_blocks()[1:], toy_case(tmp_path / "repo"))
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    scratch = tmp_path / "scratch"

    summary = json.loads((scratch / "summary-uma" / "summary.json").read_bytes())
    (run,) = summary["runs"]
    energies = {(r["node_id"], r["level_id"]): r["e_hartree"] for r in run["node_energies"]}
    assert {node for node, _ in energies} == {"cpx", "ts"}

    report = json.loads((scratch / "comparison" / "case_comparison.json").read_bytes())
    gated = {"K1": False, "K2": False, "K1g": False}
    assert tutorial_runner.comparison_problems(report, gated) == []
    rows = {row["id"]: row for row in report["rows"]}
    delta = (energies["ts", "uma"] - energies["cpx", "uma"]) * HARTREE_KCAL_MOL
    for row_id in ("K1", "K2"):
        assert rows[row_id]["code"] == "unconfirmed_not_gated"
        assert abs(rows[row_id]["eta_value_kcal_mol"] - delta) < 1e-6
    assert rows["K1g"]["verdict"] == "missing"

    document = json.loads((scratch / "bundle" / "run_data.json").read_bytes())
    nodes = {row["id"]: row["node_ids"] for row in document["case"]["rows"]}
    assert nodes == {"K1": ["cpx", "ts"], "K2": ["cpx", "ts"], "K1g": []}
