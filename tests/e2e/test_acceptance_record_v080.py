"""The v0.8.0 record writer and bundle gates on stub candidates in ``tmp_path`` (slice 16).

Runs come from the scheduler on the toy graph and fake engine of the unit tests; no engine, no
real candidate is read.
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
sys.path.append(str(UNIT / "review"))

from acceptance_record_v080 import (  # noqa: E402
    DFT_RUN,
    G9_ITEMS,
    HF13_RUNS,
    NOT_BUNDLED,
    REVIEW,
    RUNS,
    STALL_CODES,
    T4_RUNS,
    RecordError,
    build_record,
    main,
    projection_sha256,
    run_stalls,
    stall_block,
    verdict_block,
    write_verdict,
)
from review_v070 import ReviewError  # noqa: E402
from review_v080 import (  # noqa: E402
    build,
    data_gate,
    disposition_gate,
    host_gate,
    network_gate,
    sink_gate,
)
from test_scheduler import run, stubs, toy_plan  # noqa: E402, F401  (stubs: autouse)

from eta_rxncat.core import SchedulerRun  # noqa: E402
from eta_rxncat.engines import HARTREE_KCAL_MOL  # noqa: E402
from eta_rxncat.review import (  # noqa: E402
    canonical_run_data_json,
    export_scheduler_run,
)
from eta_rxncat.review.bundle import ASSETS_PATH, _cycle_table  # noqa: E402
from eta_rxncat.review.run_data import CycleResult  # noqa: E402
from eta_rxncat.store import ArtifactStore  # noqa: E402

STALL = "pre_relax_failed:OptimizerStallError"
GRAFT = "graft_pre_relax_stall"


@pytest.fixture
def toy(tmp_path: Path) -> tuple[SchedulerRun, bytes, dict[str, Any]]:
    """A real scheduler run on the fake engine: its record, run data bytes and plan."""
    plan = toy_plan()
    path = tmp_path / "toy.sqlite"
    record = run(plan, path)
    with ArtifactStore(path) as store:
        data = export_scheduler_run(record, plan, store)
    return record, canonical_run_data_json(data), plan.model_dump(mode="json")


def with_stalls(record: SchedulerRun, pre_relax: bool, graft: bool) -> SchedulerRun:
    """``record`` with a pre-relaxation stall exclusion and/or a graft-stall fallback attempt."""
    data = record.model_dump(mode="json")
    unit = data["ts_units"][0]
    if pre_relax:
        unit["ensemble"]["excluded"].append({"index": 99, "source": "perturb:9", "reason": STALL})
    if graft:
        node = data["ts_units"][1]
        node["fallback"]["attempts"].insert(
            0,
            {
                "template_id": "refused",
                "rank": 1,
                "outcome": "stopped",
                "reason": GRAFT,
                "wall_time_s": 0.0,
            },
        )
        for rank, attempt in enumerate(node["fallback"]["attempts"], start=1):
            attempt["rank"] = rank
    return SchedulerRun.model_validate(data)


def test_one_pre_relax_stall_and_one_graft_stall_count_two(toy: Any) -> None:
    """Mission R57: the exclusion and the attempt codes are both counted, by code and in total."""
    record = toy[0]
    stalled = with_stalls(record, pre_relax=True, graft=True)
    block = stall_block({"run": stalled})
    assert block["stall_count"] == 2
    assert block["by_code"][STALL] == 1
    assert block["by_code"][GRAFT] == 1
    assert set(block["by_code"]) == set(STALL_CODES)
    assert block["by_run"] == {"run": {GRAFT: 1, STALL: 1}}


def test_a_record_without_stalls_counts_zero(toy: Any) -> None:
    """A record without stalls counts zero."""
    block = stall_block({"run": toy[0]})
    assert block["stall_count"] == 0
    assert block["by_run"] == {}


def test_a_graft_attempt_in_node_and_unit_counts_once(toy: Any) -> None:
    """A graft attempt in node and unit counts once."""
    record = with_stalls(toy[0], pre_relax=False, graft=True)
    data = record.model_dump(mode="json")
    unit = data["ts_units"][1]
    data["nodes"][unit["node_id"]]["fallback"] = unit["fallback"]
    assert run_stalls(SchedulerRun.model_validate(data))[GRAFT] == 1


# --- The record --------------------------------------------------------------------------------


def put(root: Path, relative: str, value: Any) -> None:
    """Put."""
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())


def dft_record(record: SchedulerRun) -> SchedulerRun:
    """The toy record with the three DFT nodes added."""
    data = record.model_dump(mode="json")
    for node_id, g in (("TS1a_n", -3.0), ("cyclopentadiene", -2.0), ("cyclopropene", -1.01)):
        data["nodes"][node_id] = {
            "node_id": node_id,
            "status": "computed",
            "template_id_used": None,
            "fallback": None,
            "g_hartree_by_level": {"low": g},
            "reason_code": None,
        }
    return SchedulerRun.model_validate(data)


def candidates(root: Path, toy: Any) -> Path:
    """A passing stub candidate root: every run, its proofs and a small bundle."""
    record, run_data, plan = toy
    sha = projection_sha256(record)
    for name in RUNS:
        mine = dft_record(record) if name == DFT_RUN else record
        put(root, f"{name}/scheduler_run.json", mine.model_dump(mode="json"))
        put(root, f"{name}/run_data.json", run_data)
        put(root, f"{name}/plan.json", plan)
    for name in T4_RUNS:
        g10 = {"status": "pass", "mismatches": []}
        put(root, f"{name}/proof.json", {"result_projection_sha256": sha, "g10": g10})
    for name in HF13_RUNS:
        verdict = {
            "status": "pass",
            "n_stalls": 0,
            "time_lost_to_stalls_s": 0.0,
            "max_think_gap_s_harness_measured": {"inactivity": 4.0},
            "samples": {"ts": {"n_drawn": 11}},
            "stalls": [],
        }
        put(root, f"{name}/proof.json", {"result_projection_sha256": sha, "hf13": verdict})
    dft = dft_record(record)
    g = {k: v.g_hartree_by_level for k, v in dft.nodes.items()}
    value = (-3.0 - (-2.0 - 1.01)) * HARTREE_KCAL_MOL
    report = dict.fromkeys(
        (
            "temperature_k",
            "entropy_model",
            "liu_barrier",
            "barrier_minus_liu_kcal_mol",
            "abs_dE_vs_liu",
            "lowest_uma_member",
            "pm4",
            "same_member_index_as_pm4_bool",
            "projected_ensemble_cost",
            "free_energy_citation",
            "reference_citation",
        )
    )
    both = {"dG_dagger_1M_kcal_mol": value, "dG_dagger_1atm_kcal_mol": value + 1.9}
    report.update(
        g_hartree_by_level=g,
        reactants={"cyclopentadiene": {}, "cyclopropene": {}},
        barrier=both,
        liu_barrier=both,
        barrier_minus_liu_kcal_mol=dict.fromkeys(both, 0.5),
        lowest_uma_member={"index": 10, "source": "perturb:8", "n_members": 1},
        window_dG_dagger_1M_kcal_mol=[value - 1, value + 1],
        inside_window_bool=True,
    )
    items = {name: {"passed_bool": True} for name in G9_ITEMS}
    put(root, f"{DFT_RUN}/report.json", report)
    put(root, f"{DFT_RUN}/gates.json", {"status": "pass", "items": items})
    lines = []
    for name in RUNS:
        put(root, f"{REVIEW}/{name}/run_data.json", run_data)
        lines.append(f"{hashlib.sha256(run_data).hexdigest()}  {name}/run_data.json\n")
    put(root, f"{REVIEW}/MANIFEST.sha256", "".join(lines).encode())
    return root


def edit(root: Path, relative: str, change: Any) -> None:
    """Edit."""
    data = json.loads((root / relative).read_bytes())
    change(data)
    put(root, relative, data)


def test_the_record_is_derived_from_the_candidates(toy: Any, tmp_path: Path) -> None:
    """The record is derived from the candidates."""
    record = build_record(candidates(tmp_path / "c", toy))
    assert record["g9"]["gated"]["status"] == "pass"
    assert record["g10"]["status"] == record["g11"]["status"] == "pass"
    assert record["g11"]["reported"]["n_commands"] == 13
    assert record["g11"]["reported"]["n_samples_drawn"] == 143
    assert record["stalls"]["stall_count"] == 0
    assert record["stalls"]["n_runs_counted"] == len(RUNS)
    assert record["bundle"]["sub_bundles"] == len(RUNS)
    assert all(name.startswith("tests/candidate_outputs/v0.8.0/") for name in record["inputs"])


@pytest.mark.parametrize(
    ("relative", "change", "message"),
    [
        (f"{DFT_RUN}/gates.json", lambda d: d.update(status="fail"), "G9"),
        (f"{DFT_RUN}/gates.json", lambda d: d["items"].pop("all_hit_rerun"), "G9 items"),
        (
            f"{DFT_RUN}/gates.json",
            lambda d: d["items"]["ts_converged"].update(passed_bool=False),
            "not passed",
        ),
        (
            f"{DFT_RUN}/report.json",
            lambda d: d["barrier"].update(dG_dagger_1M_kcal_mol=1.0),
            "differs",
        ),
        (
            f"{DFT_RUN}/report.json",
            lambda d: d.update(inside_window_bool=False),
            "window",
        ),
        (f"{T4_RUNS[0]}/proof.json", lambda d: d["g10"].update(status="fail"), "G10"),
        (
            f"{T4_RUNS[1]}/proof.json",
            lambda d: d.update(result_projection_sha256="0" * 64),
            "not of this",
        ),
        (f"{HF13_RUNS[4]}/proof.json", lambda d: d["hf13"].update(status="fail"), "G11"),
        (f"{HF13_RUNS[5]}/proof.json", lambda d: d["hf13"].update(n_stalls=1), "stalls"),
        (f"{HF13_RUNS[6]}/proof.json", lambda d: d.pop("hf13"), "G11"),
    ],
)
def test_the_record_fails_closed(
    toy: Any, tmp_path: Path, relative: str, change: Any, message: str
) -> None:
    """The record fails closed."""
    root = candidates(tmp_path / "c", toy)
    edit(root, relative, change)
    with pytest.raises(RecordError, match=message):
        build_record(root)


def test_a_missing_run_or_changed_bundle_file_is_refused(toy: Any, tmp_path: Path) -> None:
    """A missing run or changed bundle file is refused."""
    root = candidates(tmp_path / "c", toy)
    put(root, f"{REVIEW}/{RUNS[0]}/run_data.json", b"{}")
    with pytest.raises(RecordError, match="differs from the manifest"):
        build_record(root)
    (root / HF13_RUNS[12] / "proof.json").unlink()
    with pytest.raises(RecordError, match="missing candidate file"):
        build_record(root)


def test_main_writes_the_record_or_refuses(
    toy: Any, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Main writes the record or refuses."""
    root = candidates(tmp_path / "c", toy)
    out = tmp_path / "out" / "r.json"
    assert main([str(root), str(out)]) == 0
    assert json.loads(out.read_text())["version"] == "0.8.0"
    assert main([str(tmp_path / "absent"), str(out)]) == 1
    assert main([]) == 2
    assert "error: RecordError" in capsys.readouterr().err


# --- The bundle gates --------------------------------------------------------------------------


def test_the_bundle_builds_over_every_run_and_passes_its_gates(toy: Any, tmp_path: Path) -> None:
    """The bundle builds over every run and passes its gates."""
    root = candidates(tmp_path / "c", toy)
    for name in NOT_BUNDLED:
        (root / name).mkdir()
    for name in ("kill_resume_mid_job.xtb", "kill_resume.xtb"):
        (root / name / "plan.json").unlink()
    for path in (root / REVIEW).rglob("*"):
        if path.is_file():
            path.unlink()
    with pytest.raises(ReviewError, match="no frames"):
        build(root, tmp_path / "strict")  # the fake engine stores no frames
    report = build(root, tmp_path / "scratch", require_frames=False)
    assert list(report["runs"]) == list(RUNS)
    assert set(report["manifest_files"].values()) == {7, 7 * len(RUNS) + len(RUNS) + 1}
    page = (tmp_path / "scratch" / "index.html").read_text()
    assert "10.1002/chem.201200497" in page and "https:" not in page
    with pytest.raises(ReviewError, match="non-empty"):
        build(root, tmp_path / "scratch", require_frames=False)


def test_an_unexpected_run_directory_is_refused(toy: Any, tmp_path: Path) -> None:
    """An unexpected run directory is refused."""
    root = candidates(tmp_path / "c", toy)
    (root / "another_run").mkdir()
    with pytest.raises(ReviewError, match="differ from the expected"):
        build(root, tmp_path / "scratch")


def test_cytoscape_is_vendored_but_pinned() -> None:
    """Cytoscape is vendored but pinned."""
    body = (ASSETS_PATH / "cytoscape.min.js").read_bytes()
    vendored = network_gate({"run/assets/cytoscape.min.js": body})
    assert vendored["run/assets/cytoscape.min.js"]
    sink_gate({"run/assets/cytoscape.min.js": body})
    with pytest.raises(ReviewError, match="packaged"):
        network_gate({"run/assets/cytoscape.min.js": body + b" "})
    with pytest.raises(ReviewError, match="sink"):
        sink_gate({"run/assets/eta-view.js": b"x.innerHTML = 1"})


@pytest.mark.parametrize(
    ("body", "match"),
    [
        (b"made 2026-12-01 10:00", "timestamp"),
        (b"at /ho" + b"me/someone/x", "host data"),
        (b"row qit" + b"em-20261201000000-ab", "publish scrub"),
    ],
)
def test_host_data_is_refused(body: bytes, match: str) -> None:
    """Host data is refused."""
    with pytest.raises(ReviewError, match=match):
        host_gate({"index.html": body}, [])


def test_a_message_key_is_refused() -> None:
    """A message key is refused."""
    with pytest.raises(ReviewError, match="message"):
        host_gate({"run/run_data.json": b'{"a": [{"message": "x"}]}'}, [])


def test_an_unlabelled_exclusion_or_a_gap_off_the_energy_level_is_refused(toy: Any) -> None:
    """An unlabelled exclusion or a gap off the energy level is refused."""
    record, raw, plan = toy
    data = json.loads(raw)
    page = raw.decode()
    found = disposition_gate(data, record, plan, page)
    assert found["levels"]
    candidate = data["candidates"][0]
    sample = candidate["sample_dispositions"][0]
    sample.update(kind="excluded", reason_code=None)
    with pytest.raises(ReviewError, match="without a label"):
        disposition_gate(data, record, plan, page)
    data = json.loads(raw)
    data["candidates"][0]["ddG_dagger_kcal_mol"] = 1.0
    with pytest.raises(ReviewError, match="shows a gap"):
        disposition_gate(data, record, {**plan, "energy_level_id": "other"}, page)
    data = json.loads(raw)
    data["candidates"].append(data["candidates"][0])
    with pytest.raises(ReviewError, match="are not the levels"):
        disposition_gate(data, record, plan, page)


def cycle_result(cycle_id: str, keys: list[str], refused: str | None = None) -> CycleResult:
    """A stub cycle: ``keys`` in order, a refusal when ``refused`` is given."""
    return CycleResult(
        cycle_id=cycle_id,
        energy_level_id="lvl",
        temperature_k=298.15,
        delta_g_rxn_kcal_mol=None if refused else -1.0,
        g_rel_kcal_mol_by_state={k: float(i) for i, k in enumerate(keys)},
        energetic_span_kcal_mol=None if refused else 2.0,
        tdi_node_id=None,
        tdts_node_id=None,
        tdts_before_tdi_bool=None,
        tof_span_per_s=None,
        tof_sos_per_s=None,
        x_tof_by_state={},
        refused_reason=refused,
        notes_codes=[],
        state_keys=keys,
    )


def cycle_page(cycles: list[CycleResult], page: str) -> str:
    """``page`` with the bundle's own cycle table appended under its heading."""
    return f"{page}<h2>Catalytic cycles</h2>{_cycle_table(cycles)}"


def test_the_cycle_check_passes_in_order_and_refuses_what_the_row_lacks(toy: Any) -> None:
    """A cycle row in ``state_keys`` order passes; a wrong order, a wrong row or no reason fails."""
    record, raw, plan = toy
    keys = ["a", "b", "c"]
    good = cycle_result("c1", keys)
    refused = cycle_result("c2", keys, refused="span_refused")
    data = json.loads(raw)
    data["cycles"] = [c.model_dump(mode="json") for c in (good, refused)]
    page = cycle_page([good, refused], raw.decode())
    found = disposition_gate(data, record, plan, page)
    assert [c["cycle_id"] for c in found["cycles"]] == ["c1", "c2"]
    assert found["cycles"][1]["refused_reason"] == "span_refused"

    swapped = cycle_result("c1", ["c", "a", "b"])
    with pytest.raises(ReviewError, match="not in state_keys order"):
        disposition_gate(data, record, plan, cycle_page([swapped, refused], raw.decode()))

    no_reason = cycle_result("c2", keys, refused="other_reason")
    with pytest.raises(ReviewError, match="the refusal is not shown"):
        disposition_gate(data, record, plan, cycle_page([good, no_reason], raw.decode()))

    with pytest.raises(ReviewError, match="0 rows in the table"):
        disposition_gate(data, record, plan, cycle_page([good], raw.decode()))

    data["cycles"][0].pop("state_keys")
    with pytest.raises(ReviewError, match="has no state_keys"):
        disposition_gate(data, record, plan, page)


def test_a_cycle_key_in_another_cycles_row_does_not_count(toy: Any) -> None:
    """The key search is scoped to the cycle's own row, not to what follows the heading."""
    record, raw, plan = toy
    first = cycle_result("c1", ["a", "b"])
    second = cycle_result("c2", ["b", "a"])
    data = json.loads(raw)
    data["cycles"] = [first.model_dump(mode="json")]
    # c1 shows only "a"; "b" appears after it, but in c2's row.
    short = cycle_result("c1", ["a"])
    page = cycle_page([short, second], raw.decode())
    with pytest.raises(ReviewError, match="not in state_keys order"):
        disposition_gate(data, record, plan, page)


def test_a_missing_trajectory_needs_a_stall_code(tmp_path: Path, toy: Any) -> None:
    """A missing trajectory needs a stall code."""
    raw = toy[1]
    data = json.loads(raw)
    entry = data["trajectories"][0]
    data["trajectories"][0] = {
        **{k: entry[k] for k in ("trajectory_id", "kind", "species_id", "label", "stage_key")},
        "status": "missing",
    }
    for reason, ok in ((None, False), (STALL, True)):
        if reason:
            data["trajectories"][0]["missing_reason"] = reason
        body = json.dumps(data).encode()
        put(tmp_path, "s/run_data.json", body)
        put(
            tmp_path,
            "s/index.html",
            b'<script type="application/json" id="run-data">' + body + b"</script>",
        )
        if ok:
            assert data_gate(tmp_path, ["s"], require_frames=False)["s"]["missing_stalled"] == 1
        else:
            with pytest.raises(ReviewError, match="stall code"):
                data_gate(tmp_path, ["s"], require_frames=False)


SHA = "0123456789abcdef0123456789abcdef01234567"


def verdict_evidence(
    root: Path, *, e2e_skipped: int = 0, default_exit: int = 0, junit_passed: int = 3
) -> Path:
    """A complete evidence directory for ``verdict_block`` under ``root``."""
    root.mkdir()
    (root / "verdict_run_sha").write_text(SHA + "\n", encoding="utf-8")
    for name, seen in (("ruff_check", "All checks passed!"), ("ruff_format", "9 files formatted")):
        (root / f"{name}.exit").write_text("0\n", encoding="utf-8")
        (root / f"{name}.log").write_text(seen + "\n", encoding="utf-8")
    (root / "mypy.exit").write_text("0\n", encoding="utf-8")
    (root / "mypy.log").write_text("Success: no issues found in 5 source files\n", encoding="utf-8")
    for name in ("default", "integration_x", "e2e_acceptance"):
        skipped = e2e_skipped if name == "e2e_acceptance" else 0
        total = 3 + skipped
        (root / f"{name}.exit").write_text(f"{default_exit if name == 'default' else 0}\n")
        (root / f"{name}.xml").write_text(
            f'<testsuites><testsuite tests="{total}" failures="0" errors="0" '
            f'skipped="{skipped}" time="1.5"><testcase classname="t" name="a"/></testsuite>'
            "</testsuites>",
            encoding="utf-8",
        )
        tail = f", {skipped} skipped" if skipped else ""
        passed = junit_passed if name == "default" else 3
        (root / f"{name}.log").write_text(
            f"{passed} passed{tail}, 2 deselected in 1.50s\n", encoding="utf-8"
        )
    return root


def test_verdict_block_reads_counts_from_the_evidence(tmp_path: Path) -> None:
    """Counts, exits and the run sha come from the evidence files; the skip count is 0."""
    block = verdict_block(verdict_evidence(tmp_path / "e"))
    assert block["status"] == "pass"
    assert block["verdict_run_sha"] == SHA
    assert block["suites"]["default"] == {
        "passed": 3,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "deselected": 2,
        "wall_s": 1.5,
        "exit": 0,
    }
    assert block["e2e_skips"] == 0
    assert block["checks"]["mypy"] == {
        "exit": 0,
        "seen": "Success: no issues found in 5 source files",
    }
    assert (
        block["inputs"]["verdict/default.xml"]
        == hashlib.sha256((tmp_path / "e" / "default.xml").read_bytes()).hexdigest()
    )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"e2e_skipped": 1}, "e2e_acceptance: 1 skipped, not 0"),
        ({"default_exit": 1}, "default exited 1, not 0"),
        ({"junit_passed": 4}, "default.log and default.xml disagree"),
    ],
)
def test_verdict_refuses_and_writes_nothing(
    tmp_path: Path, kwargs: dict[str, int], message: str
) -> None:
    """A skip in the E2E run, a non-zero exit or a junit/log mismatch refuses the verdict."""
    record = tmp_path / "record.json"
    record.write_text(json.dumps({"version": "0.8.0"}), encoding="utf-8")
    before = record.read_bytes()
    evidence = verdict_evidence(tmp_path / "e", **kwargs)
    with pytest.raises(RecordError, match=message):
        write_verdict(record, evidence)
    assert record.read_bytes() == before


def test_verdict_refuses_a_missing_file_and_a_foreign_record(tmp_path: Path) -> None:
    """A missing evidence file and a record of another version are refused."""
    evidence = verdict_evidence(tmp_path / "e")
    (evidence / "mypy.log").unlink()
    with pytest.raises(RecordError, match="missing verdict evidence mypy.log"):
        verdict_block(evidence)
    record = tmp_path / "record.json"
    record.write_text(json.dumps({"version": "0.7.1"}), encoding="utf-8")
    with pytest.raises(RecordError, match="not a v0.8.0 record"):
        write_verdict(record, evidence)


def test_verdict_main_writes_the_block(tmp_path: Path) -> None:
    """The ``verdict`` command adds the block, keeps the other keys, and exits 0."""
    record = tmp_path / "record.json"
    record.write_text(json.dumps({"version": "0.8.0", "g9": {"x": 1}}), encoding="utf-8")
    assert main(["verdict", str(record), str(verdict_evidence(tmp_path / "e"))]) == 0
    written = json.loads(record.read_text(encoding="utf-8"))
    assert written["g9"] == {"x": 1} and written["verdict"]["status"] == "pass"
    assert main(["verdict", str(record), str(tmp_path / "none")]) == 1
