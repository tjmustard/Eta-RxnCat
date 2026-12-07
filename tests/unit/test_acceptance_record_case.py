"""The case acceptance record fails closed (v0.10.1 slice 06, R19).

The candidate tree is made by the real commands on the fake engine (the CPA tutorial's blocks on a
toy plan, then a second toy plan as the harness plan), so the checks read real file formats; the
junit report and the harness walls are written by hand. Each refusal changes one thing in a copy.
The case is Falcone and Grayson, DOI 10.1039/d0ob02458a; every free energy compared is
quasi-RRHO (Grimme 2012, DOI 10.1002/chem.201200497).
"""

import copy
import hashlib
import json
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

TESTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TESTS / "e2e"))
sys.path.insert(0, str(TESTS / "unit"))
sys.path.insert(0, str(TESTS / "unit" / "orchestrator"))
sys.path.insert(0, str(TESTS / "unit" / "mapping"))

import acceptance_record_case as module  # noqa: E402
import tutorial_runner  # noqa: E402
from test_scheduler import toy_plan  # noqa: E402
from test_tutorial_runner import CASE_ID, environment, toy_case, tutorial_blocks  # noqa: E402

HARNESS = (
    ("run", "run plans/gfn2.plan.yaml --store gfn2.sqlite --out run-gfn2"),
    ("summary", "summary run-gfn2/scheduler_run.json --plan plans/gfn2.plan.yaml --out s-gfn2"),
    ("compare", "case compare case.yaml summary-uma/summary.json s-gfn2/summary.json --out c-gfn2"),
)


def _two_plan_case(tmp_path: Path) -> Path:
    """``toy_case`` with K1 gated on the tutorial plan and K1g ungated on a second toy plan."""
    cases = toy_case(tmp_path, window=(-1e9, 1e9))
    case_dir = cases / CASE_ID
    plan = toy_plan(exo=("seed",)).model_dump(mode="json")
    (case_dir / "plans" / "gfn2.plan.yaml").write_text(yaml.safe_dump(plan), encoding="utf-8")
    manifest = yaml.safe_load((case_dir / "case.yaml").read_text(encoding="utf-8"))
    # v0.10.4 slice 05: the shipped case now has its own ``uma-ens`` plan and ``K..e`` rows; this
    # fixture is the v0.10.1 two-plan shape, and the ensemble tests add their own plan
    manifest["plans"] = [p for p in manifest["plans"] if p["role"] != "ensemble"]
    manifest["comparisons"] = [c for c in manifest["comparisons"] if not c["id"].endswith("e")]
    harness = copy.deepcopy(manifest["comparisons"][0]) | {"id": "K1g", "plan": "gfn2"}
    harness["gate"] = None
    manifest["comparisons"].append(harness)
    (case_dir / "case.yaml").write_text(
        yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    return cases


def _copy_outputs(source: Path, target: Path, run: str, summary: str, comparison: str) -> None:
    (target / "summary").mkdir(parents=True)
    shutil.copy(source / run / "scheduler_run.json", target)
    for path in (source / summary).iterdir():
        shutil.copy(path, target / "summary")
    for name in ("case_comparison.json", "comparison.csv"):
        shutil.copy(source / comparison / name, target)


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """One candidate tree and its cases directory."""
    tmp_path = tmp_path_factory.mktemp("case_record")
    cases = _two_plan_case(tmp_path)
    env = environment(tmp_path, cases)
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    results = tutorial_runner.run_blocks(tutorial_blocks()[1:], scratch, env)
    assert not tutorial_runner.failure_text(results), tutorial_runner.failure_text(results)
    case_dir = cases / CASE_ID
    for _, command in HARNESS:
        words = [
            str(case_dir / word) if word.startswith(("plans/", "case.yaml")) else word
            for word in command.split()
        ]
        subprocess.run(["eta-rxncat", *words], cwd=scratch, env=env, check=True)

    root = tmp_path / "candidates"
    uma, gfn2 = root / f"{CASE_ID}.uma", root / f"{CASE_ID}.gfn2"
    _copy_outputs(scratch, uma, "run-uma", "summary-uma", "comparison")
    _copy_outputs(scratch, gfn2, "run-gfn2", "s-gfn2", "c-gfn2")
    (uma / "tutorial_blocks.json").write_text(tutorial_runner.walls_text(results))
    (uma / "junit.xml").write_text(
        f'<testsuites><testsuite><testcase name="test_the_case_tutorial[{CASE_ID}]"/>'
        "</testsuite></testsuites>"
    )
    commands = [{"label": label, "returncode": 0, "wall_time_s": 2.0} for label, _ in HARNESS]
    (gfn2 / "walls.json").write_text(json.dumps({"commands": commands}))
    shutil.copytree(scratch / "bundle", root / "review")
    return root, cases


@pytest.fixture
def tree(made: tuple[Path, Path], tmp_path: Path) -> tuple[Path, Path]:
    """A private copy of the candidate tree."""
    shutil.copytree(made[0], tmp_path / "candidates")
    return tmp_path / "candidates", made[1]


def build(tree: tuple[Path, Path]) -> dict[str, Any]:
    """The record of one candidate tree against its cases directory."""
    root, cases = tree
    return module.build_record(root, CASE_ID, "0.10.1", cases)


def edit(path: Path, change: Callable[[Any], object]) -> None:
    """Rewrite one JSON file after ``change``."""
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")


def test_a_complete_tree_is_recorded(tree: tuple[Path, Path]) -> None:
    """Rows, walls, gates, bundle and the sha256 of every file read."""
    record = build(tree)
    assert sorted(record["engines"]) == ["gfn2", "uma"]
    uma, gfn2 = record["engines"]["uma"], record["engines"]["gfn2"]
    assert uma["rows"]["K1"]["verdict"] == "pass"
    assert uma["rows"]["K1g"]["verdict"] == "missing"
    assert gfn2["rows"]["K1"]["verdict"] == "pass"
    assert gfn2["rows"]["K1g"]["verdict"] == "reported"
    assert uma["junit"]["skips"] == 0
    assert gfn2["walls"]["total_wall_s"] == 6.0
    assert sorted(record["gates"]) == ["K1"]
    assert {"falcone2021", "free_energies_quasi_rrho"} <= set(record["citations"])
    root = tree[0]
    for name, digest in record["inputs"].items():
        path = root / name.removeprefix("tests/candidate_outputs/v0.10.1/")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name


@pytest.mark.parametrize("role", ["superseded", "ensemble", "gate_rerun"])
def test_a_plan_no_e2e_runs_and_its_rows_are_left_out(
    tree: tuple[Path, Path], tmp_path: Path, role: str
) -> None:
    """v0.10.4, RT-02: a third plan on the engine uma with its own row changes nothing recorded.

    Without the filter the record refuses with "two plans of the case use the engine uma" and
    reads the unrun plan's row, which no comparison file has.
    """
    expected = build(tree)
    cases = tmp_path / "own_cases"  # the module's cases directory is shared: edit a copy
    shutil.copytree(tree[1], cases)
    tree = (tree[0], cases)
    case_path = cases / CASE_ID / "case.yaml"
    manifest = yaml.safe_load(case_path.read_text(encoding="utf-8"))
    manifest["plans"].append(
        {"id": "old", "engine": "uma", "path": "plans/gfn2.plan.yaml", "role": role}
    )
    manifest["comparisons"].append(
        copy.deepcopy(manifest["comparisons"][0]) | {"id": "K9", "plan": "old", "gate": None}
    )
    case_path.write_text(
        yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    digest = hashlib.sha256(case_path.read_bytes()).hexdigest()
    for engine in ("uma", "gfn2"):  # the comparisons name the manifest they read
        edit(
            tree[0] / f"{CASE_ID}.{engine}" / "case_comparison.json",
            lambda report: report.update(case_sha256=digest),
        )
    record = build(tree)
    assert sorted(record["engines"]) == ["gfn2", "uma"]
    assert "K9" not in record["engines"]["uma"]["rows"]
    for engine in ("uma", "gfn2"):
        assert record["engines"][engine]["rows"] == expected["engines"][engine]["rows"]


def _row(root: Path, engine: str, row_id: str, **changes: Any) -> None:
    def change(report: Any) -> None:
        next(r for r in report["rows"] if r["id"] == row_id).update(changes)

    edit(root / f"{CASE_ID}.{engine}" / "case_comparison.json", change)


def _uma(root: Path) -> Path:
    return root / f"{CASE_ID}.uma"


def _gfn2(root: Path) -> Path:
    return root / f"{CASE_ID}.gfn2"


REFUSALS: list[tuple[str, Callable[[Path], object]]] = [
    ("missing candidate file", lambda r: (_uma(r) / "comparison.csv").unlink()),
    ("not a scheduler run", lambda r: (_gfn2(r) / "scheduler_run.json").unlink()),
    (
        "bundle's case rows",
        lambda r: _row(r, "uma", "K1g", verdict="reported"),
    ),
    ("missing candidate file", lambda r: (_uma(r) / "junit.xml").unlink()),
    ("row K1 is fail", lambda r: _row(r, "uma", "K1", verdict="fail")),
    (
        "row K1 is reported",
        lambda r: _row(r, "uma", "K1", verdict="reported", code="unconfirmed_not_gated"),
    ),
    ("row K1 is missing", lambda r: _row(r, "gfn2", "K1", verdict="missing")),
    ("row K1g is fail", lambda r: _row(r, "gfn2", "K1g", verdict="fail")),
    ("verdict 'skipped'", lambda r: _row(r, "uma", "K1g", verdict="skipped")),
    ("rows differ from the tutorial", lambda r: _row(r, "gfn2", "K1", eta_value_kcal_mol=1.0)),
    (
        "comparison rows differ",
        lambda r: edit(_uma(r) / "case_comparison.json", lambda d: d["rows"].pop()),
    ),
    (
        "another case manifest",
        lambda r: edit(_uma(r) / "case_comparison.json", lambda d: d.update(case_sha256="0" * 64)),
    ),
    (
        "did not read the summaries",
        lambda r: edit(_gfn2(r) / "case_comparison.json", lambda d: d["summary_sha256s"].pop()),
    ),
    (
        "the summary is not of this scheduler_run",
        lambda r: (_uma(r) / "scheduler_run.json").write_bytes(
            (_uma(r) / "scheduler_run.json").read_bytes() + b"\n"
        ),
    ),
    (
        "not of the case's plan",
        lambda r: shutil.copy(_uma(r) / "scheduler_run.json", _gfn2(r) / "scheduler_run.json"),
    ),
    (
        "block_1 has no wall",
        lambda r: edit(_uma(r) / "tutorial_blocks.json", lambda d: d[0].update(wall_s=0)),
    ),
    (
        "block_2 exited 1",
        lambda r: edit(_uma(r) / "tutorial_blocks.json", lambda d: d[1].update(returncode=1)),
    ),
    (
        "command 'run' has no wall",
        lambda r: edit(_gfn2(r) / "walls.json", lambda d: d["commands"][0].pop("wall_time_s")),
    ),
    (
        r"commands without a wall: \['compare'\]",
        lambda r: edit(_gfn2(r) / "walls.json", lambda d: d["commands"].pop()),
    ),
    (
        "1 skips",
        lambda r: (_uma(r) / "junit.xml").write_text(
            f'<testsuite><testcase name="t[{CASE_ID}]"><skipped/></testcase></testsuite>'
        ),
    ),
    (
        "failure",
        lambda r: (_uma(r) / "junit.xml").write_text(
            f'<testsuite><testcase name="t[{CASE_ID}]"><failure/></testcase></testsuite>'
        ),
    ),
    (
        "no test of",
        lambda r: (_uma(r) / "junit.xml").write_text("<testsuite/>"),
    ),
    (
        "differs from the manifest",
        lambda r: (r / "review" / "index.html").write_text("changed"),
    ),
    (
        "not in the manifest",
        lambda r: (r / "review" / "extra.txt").write_text("extra"),
    ),
    ("is missing", lambda r: (r / "review" / "index.html").unlink()),
]


@pytest.mark.parametrize(
    ("message", "break_it"), REFUSALS, ids=[f"{n}-{m[:30]}" for n, (m, _) in enumerate(REFUSALS)]
)
def test_a_broken_input_is_refused_and_nothing_is_written(
    tree: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    message: str,
    break_it: Callable[[Path], object],
) -> None:
    """The refusal names the fault, and the command exits 1 without writing."""
    root, cases = tree
    break_it(root)
    with pytest.raises(module.RecordError, match=message):
        build(tree)
    monkeypatch.setattr(module, "CASES", cases)
    monkeypatch.setattr(module.build_record, "__defaults__", (cases,))
    out = tmp_path / "out" / "ACCEPTANCE_RESULT.json"
    argv = ["--case", CASE_ID, "--version", "0.10.1", str(root), str(out)]
    assert module.main(argv) == 1
    assert "RecordError" in capsys.readouterr().err
    assert not out.parent.exists()


def test_the_command_writes_the_record(
    tree: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit 0 and the record on disk."""
    root, cases = tree
    monkeypatch.setattr(module.build_record, "__defaults__", (cases,))
    out = tmp_path / "out" / "ACCEPTANCE_RESULT.json"
    assert module.main(["--case", CASE_ID, "--version", "0.10.1", str(root), str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["case_id"] == CASE_ID


# --- v0.10.4, R20a: the recorder reads the plans actually run, in the per-case layout -------------


def _manifest_edit(
    tree: tuple[Path, Path], tmp_path: Path, change: Callable[[dict[str, Any]], object]
) -> tuple[Path, Path]:
    """The tree with its own copy of the cases directory, the manifest edited by ``change``.

    Every comparison file then names the new manifest's sha256 (the record checks it).
    """
    cases = tmp_path / "own_cases"  # the module's cases directory is shared: edit a copy
    shutil.copytree(tree[1], cases)
    case_path = cases / CASE_ID / "case.yaml"
    manifest = yaml.safe_load(case_path.read_text(encoding="utf-8"))
    change(manifest)
    case_path.write_text(
        yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    digest = hashlib.sha256(case_path.read_bytes()).hexdigest()
    for report in tree[0].glob("*/case_comparison.json"):
        edit(report, lambda data: data.update(case_sha256=digest))
    return tree[0], cases


def test_a_selected_plan_is_recorded_without_the_harness_dir(tree: tuple[Path, Path]) -> None:
    """R20a test 1: ``plans=[tutorial]`` records a tree with no harness dir, as ``plans_not_run``.

    Mutation (ignore ``plans``): the harness plan's files are required, so the record is refused.
    """
    full = build(tree)
    assert "plans_not_run" not in full  # the default record is the v0.10.1 shape
    assert "ensemble" not in full
    shutil.rmtree(_gfn2(tree[0]))
    with pytest.raises(module.RecordError):
        build(tree)
    record = module.build_record(tree[0], CASE_ID, "0.10.1", tree[1], plans=["uma"])
    assert sorted(record["engines"]) == ["uma"]
    assert record["plans_not_run"] == ["gfn2"]
    assert record["engines"]["uma"]["rows"] == full["engines"]["uma"]["rows"]


def test_the_run_dir_is_keyed_by_the_plan_id(tree: tuple[Path, Path], tmp_path: Path) -> None:
    """R20a test 2: an NHC-shaped tree (tutorial id ``uma-gate``, engine ``uma``) is recorded.

    Mutation (key the dir by engine): ``<case>.uma`` does not exist, so the record is refused.
    """
    expected = build(tree)

    def rename(manifest: dict[str, Any]) -> None:
        next(p for p in manifest["plans"] if p["id"] == "uma")["id"] = "uma-gate"
        for row in manifest["comparisons"]:
            row["plan"] = "uma-gate" if row["plan"] == "uma" else row["plan"]

    root, cases = _manifest_edit(tree, tmp_path, rename)
    _uma(root).rename(root / f"{CASE_ID}.uma-gate")
    record = module.build_record(root, CASE_ID, "0.10.1", cases)
    assert sorted(record["engines"]) == ["gfn2", "uma"]
    assert record["engines"]["uma"]["rows"] == expected["engines"]["uma"]["rows"]
    assert record["engines"]["uma"]["source"].endswith(f"{CASE_ID}.uma-gate/scheduler_run.json")


def test_a_per_case_bundle_is_verified_with_bundle_plan(tree: tuple[Path, Path]) -> None:
    """R20a test 3: the bundle at ``<case>.<id>/review/`` verifies with ``bundle_plan``.

    Mutation (read ``<root>/review/`` whatever ``bundle_plan`` says): the moved bundle is not
    there, so the record is refused.
    """
    root = tree[0]
    shutil.move(root / "review", _uma(root) / "review")
    with pytest.raises(module.RecordError):
        build(tree)
    record = module.build_record(root, CASE_ID, "0.10.1", tree[1], bundle_plan="uma")
    assert record["bundle"]["path"].endswith(f"{CASE_ID}.uma/review/")
    assert record["bundle"]["files_listed"] > 0


VALUE = ("eta_value_kcal_mol",)


def _ensemble_tree(tree: tuple[Path, Path], tmp_path: Path) -> tuple[Path, Path]:
    """The tree plus an ensemble plan ``uma-ens`` (engine uma, run as the gfn2 plan) and its row.

    The ensemble's files are the harness plan's, with the row ``K1e`` added to its comparison and
    to its own bundle's run data (the bundle manifest is rewritten).
    """

    def add(manifest: dict[str, Any]) -> None:
        manifest["plans"].append(
            {"id": "uma-ens", "engine": "uma", "path": "plans/gfn2.plan.yaml", "role": "ensemble"}
        )
        row = copy.deepcopy(manifest["comparisons"][0]) | {"id": "K1e", "plan": "uma-ens"}
        manifest["comparisons"].append(row | {"gate": None})

    root, cases = _manifest_edit(tree, tmp_path, add)
    ens = root / f"{CASE_ID}.uma-ens"
    shutil.copytree(_gfn2(root), ens)
    shutil.copytree(root / "review", ens / "review")
    summary = hashlib.sha256((ens / "summary" / "summary.json").read_bytes()).hexdigest()
    shown: dict[str, Any] = {}

    def comparison(report: Any) -> None:
        shown.update(copy.deepcopy(next(r for r in report["rows"] if r["id"] == "K1g")))
        shown["id"] = "K1e"
        report["rows"].append(shown)
        report["summary_sha256s"] = [summary]

    edit(ens / "case_comparison.json", comparison)
    rows = {r["id"]: r for r in json.loads((ens / "case_comparison.json").read_text())["rows"]}

    def bundle_rows(data: Any) -> None:  # the bundle shows the ensemble comparison's rows
        for row in data["case"]["rows"]:
            row.update(verdict=rows[row["id"]]["verdict"], **{k: rows[row["id"]][k] for k in VALUE})
        data["case"]["rows"].append(copy.deepcopy(shown))

    run_data = ens / "review" / "run_data.json"
    edit(run_data, bundle_rows)
    manifest_path = ens / "review" / "MANIFEST.sha256"
    lines = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        if name == "run_data.json":
            digest = hashlib.sha256(run_data.read_bytes()).hexdigest()
        lines.append(f"{digest}  {name}")
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root, cases


def _ensemble_verdict(root: Path, verdict: str) -> None:
    ens = root / f"{CASE_ID}.uma-ens"
    _row(root, "uma-ens", "K1e", verdict=verdict)
    run_data = ens / "review" / "run_data.json"
    edit(
        run_data,
        lambda d: next(r for r in d["case"]["rows"] if r["id"] == "K1e").update(verdict=verdict),
    )
    manifest_path = ens / "review" / "MANIFEST.sha256"
    text = manifest_path.read_text(encoding="utf-8").splitlines()
    digest = hashlib.sha256(run_data.read_bytes()).hexdigest()
    fixed = [
        f"{digest}  run_data.json" if line.endswith("  run_data.json") else line for line in text
    ]
    manifest_path.write_text("\n".join(fixed) + "\n", encoding="utf-8")


def test_an_ensemble_only_selection_records_a_fail_and_refuses_a_missing_row(
    tree: tuple[Path, Path], tmp_path: Path
) -> None:
    """R20a test 4: the ensemble block records ``fail`` without raising; ``missing`` raises.

    Mutation (treat ``fail`` as a refusal, as for a tutorial row): the ``fail`` record is refused.
    """
    root, cases = _ensemble_tree(tree, tmp_path)
    _ensemble_verdict(root, "fail")
    record = module.build_record(
        root, CASE_ID, "0.10.1", cases, plans=["uma-ens"], bundle_plan="uma-ens"
    )
    assert record["engines"] == {}
    assert record["plans_not_run"] == ["uma", "gfn2"]
    block = record["ensemble"]["uma-ens"]
    assert block["rows"]["K1e"]["verdict"] == "fail"
    assert block["rows_by_verdict"]["fail"] == 1
    assert record["bundle"]["path"].endswith(f"{CASE_ID}.uma-ens/review/")
    _ensemble_verdict(root, "missing")
    with pytest.raises(module.RecordError, match="row K1e is missing"):
        module.build_record(
            root, CASE_ID, "0.10.1", cases, plans=["uma-ens"], bundle_plan="uma-ens"
        )


def _old_plan(manifest: dict[str, Any]) -> None:
    manifest["plans"].append(
        {"id": "old", "engine": "uma", "path": "plans/gfn2.plan.yaml", "role": "superseded"}
    )
    manifest["plans"].append(
        {"id": "uma2", "engine": "uma", "path": "plans/gfn2.plan.yaml", "role": "harness"}
    )


@pytest.mark.parametrize(
    ("plans", "message"),
    [
        (["uma", "nope"], r"unknown plans \['nope'\]"),
        (["gfn2"], "harness plan is selected without the tutorial"),
        (["uma", "old"], r"plans \['old'\] are evidence, not acceptance"),
        (["uma", "uma2"], "two plans of the case use the engine uma"),
        (["uma", "uma"], "empty or repeats"),
    ],
)
def test_a_bad_plan_selection_is_refused_and_nothing_is_written(
    tree: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    plans: list[str],
    message: str,
) -> None:
    """R20a test 5: an unknown plan, a harness without its tutorial and a superseded plan."""
    root, cases = _manifest_edit(tree, tmp_path, _old_plan)
    with pytest.raises(module.RecordError, match=message):
        module.build_record(root, CASE_ID, "0.10.1", cases, plans=plans)
    monkeypatch.setattr(module.build_record, "__defaults__", (cases,))
    out = tmp_path / "out" / "ACCEPTANCE_RESULT.json"
    argv = [
        "--case",
        CASE_ID,
        "--version",
        "0.10.1",
        "--plans",
        ",".join(plans),
        str(root),
        str(out),
    ]
    assert module.main(argv) == 1
    assert "RecordError" in capsys.readouterr().err
    assert not out.parent.exists()


def _current_shape(
    tree: tuple[Path, Path], tmp_path: Path, role: str = "ensemble"
) -> tuple[Path, Path]:
    """The tree as the shipped cases now are: an unrun ensemble plan and its ``K1e`` row.

    ``case compare`` lists ``K1e`` as ``missing`` / ``plan_run_missing`` in the tutorial's and the
    harness's comparison and in the tutorial's bundle (v0.10.4, R20), though no run covers it.
    """

    def add(manifest: dict[str, Any]) -> None:
        manifest["plans"].append(
            {"id": "uma-ens", "engine": "uma", "path": "plans/gfn2.plan.yaml", "role": role}
        )
        row = copy.deepcopy(manifest["comparisons"][0]) | {"id": "K1e", "plan": "uma-ens"}
        manifest["comparisons"].append(row | {"gate": None})

    root, cases = _manifest_edit(tree, tmp_path, add)
    shown = copy.deepcopy(
        next(r for r in json.loads((_gfn2(root) / "case_comparison.json").read_text())["rows"])
    )
    shown.update(id="K1e", verdict="missing", code="plan_run_missing", eta_value_kcal_mol=None)
    shown.update(delta_kcal_mol=None)
    for engine in ("uma", "gfn2"):
        edit(
            root / f"{CASE_ID}.{engine}" / "case_comparison.json",
            lambda report: report["rows"].append(copy.deepcopy(shown)),
        )
    run_data = root / "review" / "run_data.json"
    edit(run_data, lambda d: d["case"]["rows"].append(copy.deepcopy(shown)))
    manifest_path = root / "review" / "MANIFEST.sha256"
    digest = hashlib.sha256(run_data.read_bytes()).hexdigest()
    fixed = [
        f"{digest}  run_data.json" if line.endswith("  run_data.json") else line
        for line in manifest_path.read_text(encoding="utf-8").splitlines()
    ]
    manifest_path.write_text("\n".join(fixed) + "\n", encoding="utf-8")
    return root, cases


def test_unrun_ensemble_rows_do_not_refuse_a_tutorial_record(
    tree: tuple[Path, Path], tmp_path: Path
) -> None:
    """Fix round 1, U1: a current-shape case records, by default and with ``plans``.

    Mutation (drop the ``ignored`` filter in ``comparison_rows``): ``comparison rows differ:
    ['K1e']`` is refused, as the auditor's probe found.
    """
    expected = build(tree)
    root, cases = _current_shape(tree, tmp_path)
    for plans in (None, ["uma", "gfn2"]):
        record = module.build_record(root, CASE_ID, "0.10.1", cases, plans=plans)
        assert sorted(record["engines"]) == ["gfn2", "uma"]
        assert "K1e" not in record["engines"]["uma"]["rows"]
        assert record["engines"]["uma"]["rows"] == expected["engines"]["uma"]["rows"]


@pytest.mark.parametrize("role", ["superseded", "gate_rerun"])
def test_the_rows_of_any_unrun_plan_are_skipped_too(
    tree: tuple[Path, Path], tmp_path: Path, role: str
) -> None:
    """R20c (1): a superseded or gate_rerun plan's ``missing`` row is skipped, not refused.

    Mutation (``ignored_rows`` back to ensemble plans only): the row is refused.
    """
    expected = build(tree)
    root, cases = _current_shape(tree, tmp_path, role)
    record = module.build_record(root, CASE_ID, "0.10.1", cases)
    assert record["engines"]["uma"]["rows"] == expected["engines"]["uma"]["rows"]


def test_a_rederived_record_names_what_it_was_derived_from(
    tree: tuple[Path, Path], tmp_path: Path
) -> None:
    """R20c (2): with the committed root, the same summaries give ``comparison_rederived``.

    Absent flag: the record has no such key and is byte-equal to today's. Mutation (drop the
    block): the key is missing.
    """
    committed = tree[0]
    plain = build(tree)
    assert "comparison_rederived" not in plain
    root = tmp_path / "current"
    shutil.copytree(committed, root)
    new_root, cases = _manifest_edit((root, tree[1]), tmp_path, lambda m: None)
    first = tmp_path / "own_cases" / CASE_ID / "case.yaml"
    record = module.build_record(new_root, CASE_ID, "0.10.1", cases, rederived_from=committed)
    block = record["comparison_rederived"]
    assert sorted(block) == [f"{CASE_ID}.gfn2", f"{CASE_ID}.uma"]
    uma = block[f"{CASE_ID}.uma"]
    assert uma["case_sha256"] == hashlib.sha256(first.read_bytes()).hexdigest()
    assert (
        uma["committed_case_sha256"]
        == json.loads((committed / f"{CASE_ID}.uma" / "case_comparison.json").read_text())[
            "case_sha256"
        ]
    )
    assert (
        uma["committed_case_comparison_sha256"]
        == hashlib.sha256(
            (committed / f"{CASE_ID}.uma" / "case_comparison.json").read_bytes()
        ).hexdigest()
    )
    assert uma["summary_sha256s"] == [
        hashlib.sha256(
            (committed / f"{CASE_ID}.uma" / "summary" / "summary.json").read_bytes()
        ).hexdigest()
    ]
    assert uma["reason"] == module.REDERIVED_REASON
    assert {k: v for k, v in record.items() if k != "comparison_rederived"}.keys() == plain.keys()


def test_a_rederived_record_refuses_other_summaries(
    tree: tuple[Path, Path], tmp_path: Path
) -> None:
    """R20c (2): a current summary that is not the committed one is refused.

    Mutation (skip the sha256 comparison): the record is written from other summaries.
    """
    committed = tmp_path / "committed"
    shutil.copytree(tree[0], committed)
    edit(
        committed / f"{CASE_ID}.uma" / "summary" / "summary.json",
        lambda data: data.update(altered=True),
    )
    with pytest.raises(module.RecordError, match="other summaries"):
        module.build_record(tree[0], CASE_ID, "0.10.1", tree[1], rederived_from=committed)
