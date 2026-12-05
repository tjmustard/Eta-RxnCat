"""The Ru tutorial, offline (v0.10.3 slice 03, R12).

The tutorial's blocks run the real ``eta-rxncat`` commands; ``run`` uses the fake engine of
``test_scheduler`` through a shim, on a toy plan with the case's node ids: a ``perceived_graph``
minimum (water) and the two TS nodes. The case is Martinez and Trzaskowski, DOI
10.1021/acs.jpca.1c09336; every free energy compared is quasi-RRHO (Grimme 2012, DOI
10.1002/chem.201200497).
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
CASE_ID = "ru-metathesis-martinez2022"
TUTORIAL = ROOT / "docs" / "tutorials" / "ru-metathesis-martinez2022.md"
PM_JSON = ROOT / "docs" / "prd" / "v0.10.3" / "measurements" / "PM.json"


def toy() -> RunPlan:
    """The case's node ids on the fake engine: one graph-identified minimum, two TSs."""
    data = toy_plan().model_dump(mode="json")
    seed = water_state()
    minimum: dict[str, Any] = {
        "id": "int4atrans",
        "label": "int4atrans",
        "kind": "reactant",
        "priority": 1,
        "templates": [template("t1", seed)],
    }
    transition_states = [
        {
            "id": node_id,
            "label": node_id,
            "kind": "transition_state",
            "priority": 1,
            "templates": [template("t1", ts_start(shift, tag))],
        }
        for node_id, tag, shift in (("TS_trans", "seed", 0), ("TS_cis", "costly", 10))
    ]
    data["graph"]["nodes"] = [minimum, *transition_states]
    data["graph"]["pathway_pruning_rules"] = []
    data["species"] = [
        {
            "node_id": "int4atrans",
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
            "node_id": node_id,
            "templates": [{**binding["templates"][0], "template_id": "t1"}],
            "reactant_node_ids": ["int4atrans"],
        }
        for node_id in ("TS_trans", "TS_cis")
    ]
    data["levels"] = [
        {**level("low"), "id": "uma"},
        {**level("mid"), "id": "gfn2_alpb_toluene"},
    ]
    data["opt_level_ids"] = ["uma"]
    data["refine_levels"] = [{"level_id": "gfn2_alpb_toluene", "kind": "single_point"}]
    data["ensemble_options"] = {"seeds_only_bool": True}
    data["topology_policy"] = "report"
    data["selectivity_kind"] = None
    return RunPlan.model_validate(data)


def case_copy(root: Path) -> Path:
    """A cases directory holding the committed case, with the files its relative paths name."""
    cases = root / "tests" / "e2e" / "data" / "cases"
    shutil.copytree(CASES / CASE_ID, cases / CASE_ID)
    pm = root / "docs" / "prd" / "v0.10.3" / "measurements" / "PM.json"
    pm.parent.mkdir(parents=True)
    shutil.copy(PM_JSON, pm)
    shutil.copy(ROOT / "README.md", root / "README.md")  # ``case check`` reads its DOIs
    return cases


def toy_case(root: Path) -> Path:
    """``case_copy`` with the toy plan, and L1 and L2 confirmed, in the test only.

    L3d stays unconfirmed: the toy barrier is no measure of K2's window.
    """
    cases = case_copy(root)
    case_dir = cases / CASE_ID
    _write_yaml(case_dir / "plans" / "uma.plan.yaml", toy().model_dump(mode="json"))
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    for row in manifest["literature"]:
        if row["id"] in ("L1", "L2"):
            row["confirmation"] = {
                "status": "confirmed",
                "confirmed_on": "2026-12-05",
                "confirmation_ref": "test",
            }
        elif row["id"] == "L3d":
            row["confirmation"] = {"status": "unconfirmed"}
    _write_yaml(case_dir / "case.yaml", manifest)
    return cases


def _write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def tutorial_blocks() -> list[str]:
    """The runnable blocks of the Ru tutorial."""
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


def test_the_real_case_check_block_passes_on_the_committed_files(tmp_path: Path) -> None:
    """The first block, on the committed case: every row confirmed, exit 0."""
    (result,) = run_in(tmp_path, tutorial_blocks()[:1], case_copy(tmp_path / "repo"))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("OK ")


def test_every_block_runs_and_node_energies_reach_k5(tmp_path: Path) -> None:
    """Blocks 2 to 5, verbatim: a graph-identified minimum, ``node_energies`` and ``energy: e``."""
    results = run_in(tmp_path, tutorial_blocks()[1:], toy_case(tmp_path / "repo"))
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    scratch = tmp_path / "scratch"

    summary = json.loads((scratch / "summary-uma" / "summary.json").read_bytes())
    (run,) = summary["runs"]
    energies = {(r["node_id"], r["level_id"]): r["e_hartree"] for r in run["node_energies"]}
    assert {node for node, _ in energies} == {"int4atrans", "TS_trans", "TS_cis"}

    report = json.loads((scratch / "comparison" / "case_comparison.json").read_bytes())
    gated = {
        "K1": True,
        "K2": True,
        "K5": True,
        "K3": False,
        "K4": False,
        "K6": False,
        "K1g": False,
    }
    assert tutorial_runner.comparison_problems(report, gated) == []
    rows = {row["id"]: row for row in report["rows"]}
    assert (rows["K1"]["verdict"], rows["K5"]["verdict"]) == ("pass", "pass")
    assert rows["K2"]["code"] == "unconfirmed_not_gated"
    delta = (energies["TS_cis", "uma"] - energies["TS_trans", "uma"]) * 627.5094740631
    assert abs(rows["K5"]["eta_value_kcal_mol"] - delta) < 1e-6
    for row_id in ("K2", "K3", "K4", "K6"):
        assert rows[row_id]["eta_value_kcal_mol"] is not None
    assert rows["K1g"]["verdict"] == "missing"

    document = json.loads((scratch / "bundle" / "run_data.json").read_bytes())
    nodes = {row["id"]: row["node_ids"] for row in document["case"]["rows"]}
    assert nodes["K2"] == ["int4atrans", "TS_trans"]
    assert nodes["K5"] == ["TS_trans", "TS_cis"]
    assert nodes["K1g"] == []
