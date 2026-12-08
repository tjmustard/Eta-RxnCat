"""The NHC tutorial and the case TS review, offline (v0.10.2 slice 01, R7 and R9).

The tutorial's blocks run the real ``eta-rxncat`` commands; ``run`` uses the fake engine of
``test_scheduler`` through a shim, on a toy plan with the case's node ids (two reactants, M4 and
R2). The case is Wang, Qu, Wei, Lan, DOI 10.1021/acs.joc.0c00769; every free energy compared is
quasi-RRHO (Grimme 2012, DOI 10.1002/chem.201200497).
"""

import contextlib
import json
import shutil
import sqlite3
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
import yaml

TESTS = Path(__file__).resolve().parents[2]
ROOT = TESTS.parent
sys.path.insert(0, str(TESTS / "unit"))
sys.path.insert(0, str(TESTS / "e2e"))
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

import case_ts_review  # noqa: E402
import tutorial_runner  # noqa: E402
from si_data import requires_nhc  # noqa: E402
from test_scheduler import SEED_STATE, level, template, toy_plan, ts_start  # noqa: E402
from test_tutorial_runner import environment  # noqa: E402

from eta_rxncat.casestudy.si import read_manifest, resolve_case_file  # noqa: E402
from eta_rxncat.core import MolecularState, RunPlan  # noqa: E402

CASES = TESTS / "e2e" / "data" / "cases"
CASE_ID = "nhc-michael-wang2020"
TUTORIAL = ROOT / "docs" / "tutorials" / "nhc-michael-wang2020.md"
PM_JSON = ROOT / "docs" / "prd" / "v0.10.2" / "measurements" / "PM.json"

TOY_FORMING = [[1, 2], [3, 5]]
TOY_ACTIVE = [1, 2, 3, 5, 8]
"""The toy surface's forming-bond atoms and one H (atom 8), numbered from 0."""


def methane() -> MolecularState:
    """Methane in SMILES ``C`` atom order (C, H, H, H, H)."""
    a = 0.629
    return MolecularState(
        symbols=["C", "H", "H", "H", "H"],
        coordinates=[[0.0, 0.0, 0.0], [a, a, a], [-a, -a, a], [-a, a, -a], [a, -a, -a]],
        charge=0,
        spin_multiplicity=1,
    )


def toy(*, ss_tag: str = "costly") -> RunPlan:
    """M4 + R2 and the two TS nodes of the case, on the fake engine, seeds only."""
    data = toy_plan().model_dump(mode="json")
    water = data["graph"]["nodes"][0]
    m4 = {**water, "id": "M4", "label": "M4"}
    r2 = {
        **water,
        "id": "R2",
        "label": "R2",
        "templates": [template("t1", methane())],
    }
    transition_states = []
    for node_id, pathway, tag, shift in (
        ("TS5RR", "rr", "seed", 0),
        ("TS5SS", "ss", ss_tag, 10),
    ):
        transition_states.append(
            {
                "id": node_id,
                "label": node_id,
                "kind": "transition_state",
                "priority": 1,
                "pathway": pathway,
                "templates": [template("t1", ts_start(shift, tag))],
            }
        )
    data["graph"]["nodes"] = [m4, r2, *transition_states]
    data["graph"]["pathway_pruning_rules"] = []
    species = data["species"][0]
    data["species"] = [
        {**species, "node_id": node_id, "smiles": smiles}
        for node_id, smiles in (("M4", "O"), ("R2", "C"))
    ]
    binding = data["ts"][0]
    data["ts"] = [
        {
            **binding,
            "node_id": node_id,
            "templates": [{**binding["templates"][0], "template_id": "t1"}],
            "reactant_node_ids": ["M4", "R2"],
        }
        for node_id in ("TS5RR", "TS5SS")
    ]
    data["levels"] = [
        {**level("low"), "id": "uma"},
        {**level("mid"), "id": "gfn2_alpb_toluene"},
    ]
    data["opt_level_ids"] = ["uma"]
    data["refine_levels"] = [{"level_id": "gfn2_alpb_toluene", "kind": "single_point"}]
    data["ensemble_options"] = {"seeds_only_bool": True}
    data["selectivity_kind"] = "ee"
    return RunPlan.model_validate(data)


def case_copy(root: Path) -> Path:
    """A cases directory holding the committed case with L2 and L4 confirmed, in the test only."""
    cases = root / "tests" / "e2e" / "data" / "cases"
    case_dir = cases / CASE_ID
    shutil.copytree(CASES / CASE_ID, case_dir)
    # the copy is in-tree: the test rewrites structures, so it holds the SI files itself
    for rel in read_manifest(case_dir):
        (case_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(resolve_case_file(CASES / CASE_ID / rel), case_dir / rel)
    (case_dir / "si.sha256").unlink()
    pm = root / "docs" / "prd" / "v0.10.2" / "measurements" / "PM.json"
    pm.parent.mkdir(parents=True)
    shutil.copy(PM_JSON, pm)
    shutil.copy(ROOT / "README.md", root / "README.md")  # ``case check`` reads its DOIs
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    for row in manifest["literature"]:
        if row["id"] in ("L2", "L4"):
            row["confirmation"] = {
                "status": "confirmed",
                "confirmed_on": "2026-12-05",
                "confirmation_ref": "test",
            }
    _write_yaml(case_dir / "case.yaml", manifest)
    return cases


def toy_case(root: Path, *, ss_tag: str = "costly") -> Path:
    """``case_copy`` with the toy plan, and the toy surface's atoms as the two TS structures."""
    cases = case_copy(root)
    case_dir = cases / CASE_ID
    _write_yaml(
        case_dir / "plans" / "uma.gate.plan.yaml", toy(ss_tag=ss_tag).model_dump(mode="json")
    )
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    lines = [str(len(SEED_STATE.symbols)), "toy"]
    lines += [
        f"{symbol} {x:.8f} {y:.8f} {z:.8f}"
        for symbol, (x, y, z) in zip(SEED_STATE.symbols, SEED_STATE.coordinates, strict=True)
    ]
    for structure in manifest["structures"]:
        if structure["role"] != "ts":
            continue
        (case_dir / structure["file"]).write_text("\n".join(lines) + "\n", encoding="utf-8")
        structure["active_atoms"] = TOY_ACTIVE
        structure["forming_bonds"] = TOY_FORMING
        structure["breaking_bonds"] = []
    _write_yaml(case_dir / "case.yaml", manifest)
    return cases


def _write_yaml(path: Path, data: Any) -> None:
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def tutorial_blocks() -> list[str]:
    """The runnable blocks of the NHC tutorial."""
    return tutorial_runner.extract_blocks(TUTORIAL.read_text(encoding="utf-8"))


def run_in(tmp_path: Path, blocks: Sequence[str], cases: Path) -> list[Any]:
    """Run ``blocks`` in ``tmp_path/scratch`` against ``cases`` on the fake engine."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    return tutorial_runner.run_blocks(list(blocks), scratch, environment(tmp_path, cases))


def review(
    scratch: Path, case_dir: Path, out: Path, store: Path | None = None
) -> dict[tuple[str, str], dict[str, Any]]:
    """``case_ts_review`` on the tutorial run's record and store, keyed by node and level."""
    case_ts_review.main(
        [
            str(case_dir / "case.yaml"),
            str(case_dir / "plans" / "uma.gate.plan.yaml"),
            str(scratch / "run-uma" / "scheduler_run.json"),
            str(store or scratch / "nhc.sqlite"),
            "--out",
            str(out),
        ]
    )
    rows = json.loads((out / "ts_review.json").read_bytes())
    keyed = {(row["node_id"], row["level_id"]): row for row in rows}
    assert len(keyed) == len(rows)
    return keyed


# --- The tutorial -----------------------------------------------------------------------------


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


@requires_nhc
def test_the_real_case_check_block_passes_once_l2_is_confirmed(tmp_path: Path) -> None:
    """The first block, on the committed files; L2's confirmation is the test's copy only."""
    (result,) = run_in(tmp_path, tutorial_blocks()[:1], case_copy(tmp_path / "repo"))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.startswith("OK ")


@requires_nhc
def test_every_block_runs_and_the_ts_review_reads_the_run(tmp_path: Path) -> None:
    """Blocks 2 to 5, verbatim, then ``case_ts_review`` on the run's record and store."""
    cases = toy_case(tmp_path / "repo")
    results = run_in(tmp_path, tutorial_blocks()[1:], cases)
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    scratch = tmp_path / "scratch"

    report = json.loads((scratch / "comparison" / "case_comparison.json").read_bytes())
    gated = {"K1": True, "K3": False, "K4": False, "K1g": False, "K3g": False}
    assert tutorial_runner.comparison_problems(report, gated) == []
    rows = {row["id"]: row for row in report["rows"]}
    assert rows["K1"]["verdict"] == "pass"
    for row_id in ("K1", "K3", "K4"):
        assert rows[row_id]["eta_value_kcal_mol"] is not None
    for row_id in ("K1g", "K3g"):
        assert rows[row_id]["verdict"] == "missing"

    document = json.loads((scratch / "bundle" / "run_data.json").read_bytes())
    nodes = {row["id"]: row["node_ids"] for row in document["case"]["rows"]}
    assert nodes["K3"] == ["M4", "R2", "TS5RR"]
    assert sorted(nodes["K1"]) == ["TS5RR", "TS5SS"]
    assert nodes["K1g"] == []

    reviewed = review(scratch, cases / CASE_ID, tmp_path / "review")
    # one row per TS unit: the refinement level has its own, on the same geometry
    expected = [(n, v) for n in ("TS5RR", "TS5SS") for v in ("gfn2_alpb_toluene", "uma")]
    assert sorted(reviewed) == expected
    pairs = ["C1-C2", "C3-C5"]
    for row in reviewed.values():
        assert (row["status"], row["tj_verdict"], row["tj_note"]) == ("ok", "", "")
        assert sorted(row["distances_angstrom"]["start"]) == pairs
        assert sorted(row["distances_angstrom"]["end"]) == pairs
        assert row["start_vs_end"]["intact_bool"] is True
        ((name, share),) = row["mode_h_kinetic_energy_share"].items()
        assert name == "H8" and 0.0 <= share <= 1.0

    bare = tmp_path / "no-hessian.sqlite"
    shutil.copy(scratch / "nhc.sqlite", bare)
    with contextlib.closing(sqlite3.connect(bare)) as connection, connection:
        connection.execute("DELETE FROM stage_artifacts WHERE stage_kind = 'frequency'")
    without = review(scratch, cases / CASE_ID, tmp_path / "review-bare", bare)
    assert sorted(without) == expected
    for row in without.values():
        assert row["status"] == "mode_unavailable"
        assert "end" not in row["distances_angstrom"]


@requires_nhc
def test_a_failed_ts_unit_has_a_row_with_its_reason(tmp_path: Path) -> None:
    """L-4: a TS that did not make it is listed, never left out."""
    cases = toy_case(tmp_path / "repo", ss_tag="fail")
    results = run_in(tmp_path, tutorial_blocks()[1:2], cases)
    assert [r.returncode for r in results] == [0], tutorial_runner.failure_text(results)
    reviewed = review(tmp_path / "scratch", cases / CASE_ID, tmp_path / "review")
    failed = reviewed[("TS5SS", "uma")]
    assert failed["status"] == "failed_unit"
    assert failed["failed_reason"]
    assert (failed["tj_verdict"], failed["tj_note"]) == ("", "")
    assert reviewed[("TS5RR", "uma")]["status"] == "ok"


@requires_nhc
def test_watched_pairs_are_the_bonds_and_each_hetero_proton_pair() -> None:
    """The NHC pairs come from ``case.yaml``: C3-C71, O69-H86 and N85-H86 (SI order, 0-based)."""
    case_dir = CASES / CASE_ID
    spec = case_ts_review.load_case(case_dir / "case.yaml")
    structure = case_ts_review.structure_of(spec, "TS5RR")
    state = case_ts_review.printed_state(case_dir, structure)
    pairs = case_ts_review.watched_pairs(structure, state.symbols)
    assert list(case_ts_review.distances(state, pairs)) == ["C3-C71", "O69-H86", "N85-H86"]
    assert case_ts_review.distances(state, pairs)["O69-H86"] == pytest.approx(1.0889, abs=1e-4)
    with pytest.raises(ValueError, match="no TS structure"):
        case_ts_review.structure_of(spec, "M4")
