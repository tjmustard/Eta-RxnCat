"""Summary reports (v0.9.0 slice 03, R9, R10; mission §Contracts, red team M-4, M-6).

Real records: the promoted v0.8.0 fixtures (``plan.json`` + ``scheduler_run.json``). Ranking is on
synthetic records, because no committed plan carries a candidate (M-4c). Offline.
"""

import csv
import hashlib
import io
import json
import math
from pathlib import Path
from typing import Any

import pytest

from eta_rxncat.core import EnumeratedCandidate, RunPlan, SchedulerRun
from eta_rxncat.core.run_plan_models import TopologyAudit, TopologyAuditRecord
from eta_rxncat.orchestrator import reporting
from eta_rxncat.orchestrator.report import report_text
from eta_rxncat.orchestrator.reporting import (
    CSV_COLUMNS,
    RunPair,
    RunSummary,
    SummaryError,
    SummaryReport,
    csv_text,
    load_pairs,
    pair_runs,
    plan_digest,
    summarize,
    summary_text,
    write_summary,
)
from eta_rxncat.orchestrator.run_plan import load_run_plan

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "v0.10.7"
# two real pairs of v0.10.7 (the pruned Tier 4 runs on UMA and GFN2), each with a selectivity result
PRUNED = ("t4.uma/runs/pruned", "t4.gfn2/runs/pruned")
EXPECTED_FILES = [
    "summary.json",
    "nodes.csv",
    "cycles.csv",
    "selectivity.csv",
    "topology.csv",
    "candidates.csv",
    "samplers.csv",
    "node_energies.csv",  # last; written because the v0.10.7 runs carry E
]


def real_paths(names: tuple[str, ...] = PRUNED) -> tuple[list[Path], list[Path]]:
    """The record paths and the plan paths of the named fixtures."""
    return (
        [FIXTURES / n / "scheduler_run.json" for n in names],
        [FIXTURES / n / "plan.json" for n in names],
    )


def real_pairs(names: tuple[str, ...] = PRUNED) -> list[RunPair]:
    """The paired runs of the named fixtures."""
    runs, plans = real_paths(names)
    return load_pairs(runs, plans)


def digests(directory: Path) -> dict[str, str]:
    """The sha256 of every file in a directory."""
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}


def synthetic(
    value: float | None, candidate_id: str, tag: str, *, ratio: float | None = None
) -> RunPair:
    """A run of the pruned UMA pair made to carry a candidate and the ΔΔG‡ ``value``."""
    base = real_pairs((PRUNED[0],))[0]
    selectivity = base.run.selectivity
    assert selectivity is not None
    update: dict[str, Any] = {"ddG_dagger_kcal_mol": value}
    if ratio is not None:
        update["ratio"] = ratio
    run = base.run.model_copy(
        update={
            "plan_sha256": hashlib.sha256(tag.encode()).hexdigest(),
            "selectivity": None if value is None else selectivity.model_copy(update=update),
        }
    )
    candidate = EnumeratedCandidate.model_construct(
        candidate_id=candidate_id, status="ok", entry_ids_by_site={}, records=[]
    )
    plan = base.plan.model_copy(update={"candidate": candidate})
    return RunPair(run, plan, hashlib.sha256(f"file-{tag}".encode()).hexdigest())


def test_the_files_and_the_contract_columns(tmp_path: Path) -> None:
    """Requirement 1: ``summary.json`` and six CSVs, with the contract's columns in order."""
    report = summarize(real_pairs())
    paths = write_summary(report, tmp_path / "out")
    assert [p.name for p in paths] == EXPECTED_FILES
    assert list(CSV_COLUMNS["nodes"]) == (
        "plan_sha256 node_id status template_id_used level_id g_hartree reason_code".split()
    )
    assert (
        list(CSV_COLUMNS["cycles"])
        == (
            "plan_sha256 cycle_id energy_level_id temperature_k delta_g_rxn_kcal_mol "
            "energetic_span_kcal_mol tdi_node_id tdts_node_id tdts_before_tdi_bool tof_span_per_s "
            "tof_sos_per_s refused_reason"
        ).split()
    )
    assert (
        list(CSV_COLUMNS["selectivity"])
        == (
            "plan_sha256 kind major_pathway ddG_dagger_kcal_mol signed_ddG_dagger_kcal_mol ratio "
            "selectivity_percent temperature_k"
        ).split()
    )
    assert (
        list(CSV_COLUMNS["topology"])
        == (
            "plan_sha256 node_id template_id component_index level_id stage_kind member_index "
            "check role intact_bool n_changes change_kinds disposition reason_code"
        ).split()
    )
    assert (
        list(CSV_COLUMNS["candidates"])
        == ("rank plan_sha256 candidate_id ranking_value_kcal_mol status").split()
    )
    for table, columns in CSV_COLUMNS.items():
        text = (tmp_path / "out" / f"{table}.csv").read_text(encoding="utf-8")
        assert "\r" not in text and text.endswith("\n")
        assert text.splitlines()[0] == ",".join(columns)
    body = json.loads((tmp_path / "out" / "summary.json").read_text(encoding="utf-8"))
    assert set(body) == {
        "schema_version",
        "eta_version",
        "ranking_key",
        "ranking_direction",
        "csv_columns",
        "references",
        "runs",
    }
    assert body["schema_version"] == reporting.SUMMARY_SCHEMA == 1
    contract = {t: list(c) for t, c in CSV_COLUMNS.items()}
    contract[reporting.ENERGY_TABLE] = list(reporting.ENERGY_COLUMNS)  # the v0.10.7 runs carry E
    assert body["csv_columns"] == contract
    assert body["ranking_key"] == "ddG_dagger_kcal_mol"
    assert body["ranking_direction"] == "descending"
    assert all(
        set(run)
        == {
            "plan_sha256",
            "run_file_sha256",
            "nodes",
            "cycles",
            "selectivity",
            "topology",
            "candidates",
            "samplers",  # the v0.10.7 runs carry samplers and E; v0.8.0 had neither
            reporting.ENERGY_TABLE,
        }
        for run in body["runs"]
    )
    assert text_ends_with_newline_once(tmp_path / "out" / "summary.json")


def without_samplers(pairs: list[RunPair]) -> list[RunPair]:
    """The same pairs as a run before v0.10.0 recorded them: no sampler on any conformer record.

    v0.8.0's pairs, which this stands in for, had no species conformer record and no TS ensemble
    that stated a sampler (v0.10.7 slice 06 replaced them by v0.10.7's pairs).
    """
    out: list[RunPair] = []
    for pair in pairs:
        units = [
            unit.model_copy(
                update={"ensemble": unit.ensemble.model_copy(update={"sampler_used": None})}
            )
            if unit.ensemble is not None
            else unit
            for unit in pair.run.ts_units
        ]
        run = pair.run.model_copy(update={"species_conformers": [], "ts_units": units})
        out.append(RunPair(run, pair.plan, pair.run_file_sha256))
    return out


def test_a_run_without_samplers_omits_the_table_and_keeps_the_file(tmp_path: Path) -> None:
    """An older run (the v0.10.7 pairs with the samplers removed): no ``samplers`` key per run."""
    pairs = without_samplers(real_pairs())
    assert all(not p.run.species_conformers for p in pairs)
    assert all(
        u.ensemble is None or u.ensemble.sampler_used is None for p in pairs for u in p.run.ts_units
    )
    report = summarize(pairs)
    assert all(not run.samplers for run in report.runs)
    body = json.loads(summary_text(report))
    assert all("samplers" not in run for run in body["runs"])
    assert "samplers" in body["csv_columns"]  # the contract still lists the table
    names = [p.name for p in write_summary(report, tmp_path)]
    assert "samplers.csv" in names  # an empty table is still a file: its header only
    assert (tmp_path / "samplers.csv").read_text(encoding="utf-8") == (
        ",".join(CSV_COLUMNS["samplers"]) + "\n"
    )
    full = summarize(real_pairs())
    assert any(run.samplers for run in full.runs)  # and the unchanged pairs do state them


def text_ends_with_newline_once(path: Path) -> bool:
    """One trailing newline, after the closing brace."""
    text = path.read_text(encoding="utf-8")
    return text.endswith("}\n") and not text.endswith("\n\n")


def test_real_records_fill_the_tables(tmp_path: Path) -> None:
    """Both pairs appear; selectivity has one row per run; every table has its contract columns."""
    report = summarize(real_pairs())
    assert len(report.runs) == 2
    selectivity = list(csv.reader(io.StringIO(csv_text(report, "selectivity"))))
    assert len(selectivity) == 3 and selectivity[0] == list(CSV_COLUMNS["selectivity"])
    row = dict(zip(selectivity[0], selectivity[1], strict=True))
    assert row["kind"] == "de" and row["major_pathway"] == "endo"
    assert float(row["ddG_dagger_kcal_mol"]) > 0.0
    assert row["signed_ddG_dagger_kcal_mol"].count("=") == 1  # ``<b>_vs_<a>=<value>``
    for table in ("topology", "candidates"):  # v0.10.7 runs fill them; they had none in v0.8.0
        rows = list(csv.reader(io.StringIO(csv_text(report, table))))
        assert rows[0] == list(CSV_COLUMNS[table])
        assert all(len(r) == len(CSV_COLUMNS[table]) for r in rows)
    nodes = list(csv.reader(io.StringIO(csv_text(report, "nodes"))))
    assert len(nodes) > 3 and all(len(r) == len(CSV_COLUMNS["nodes"]) for r in nodes)


def test_two_writes_and_both_argument_orders_are_byte_identical(tmp_path: Path) -> None:
    """Requirement 2 (G2): the sha256 of every file is the same, whatever the order."""
    runs, plans = real_paths()
    forward = summarize(load_pairs(runs, plans))
    backward = summarize(load_pairs(runs[::-1], plans))  # runs reversed, plans as before
    swapped = summarize(load_pairs(runs, plans[::-1]))  # plans reversed (never by position)
    for name, report in (("a", forward), ("b", forward), ("c", backward), ("d", swapped)):
        write_summary(report, tmp_path / name)
    reference = digests(tmp_path / "a")
    assert sorted(reference) == sorted(EXPECTED_FILES)
    assert all(digests(tmp_path / n) == reference for n in "bcd")


def test_runs_are_sorted_by_plan_version_and_file_digest() -> None:
    """M-4a: ``(plan_sha256, eta_version, run_file_sha256)``."""
    report = summarize(real_pairs())
    keys = [(r.plan_sha256, r.run_file_sha256) for r in report.runs]
    assert keys == sorted(keys)
    base = real_pairs((PRUNED[0],))[0]
    twin_a = RunPair(base.run.model_copy(update={"eta_version": "0.9.9"}), base.plan, "bb" * 32)
    twin_b = RunPair(base.run.model_copy(update={"eta_version": "0.1.0"}), base.plan, "cc" * 32)
    for order in ([twin_a, twin_b], [twin_b, twin_a]):
        assert [r.run_file_sha256 for r in summarize(order).runs] == ["cc" * 32, "bb" * 32]


def test_pairing_is_by_recomputed_digest_not_by_position() -> None:
    """Requirement 3: the digest a plan recomputes is the one its run recorded."""
    for name in PRUNED:
        assert plan_digest(load_run_plan(FIXTURES / name / "plan.json")) == (
            SchedulerRun.model_validate_json(
                (FIXTURES / name / "scheduler_run.json").read_bytes()
            ).plan_sha256
        )
    runs, plans = real_paths()
    pairs = load_pairs(runs, plans[::-1])
    assert [plan_digest(p.plan) for p in pairs] == [p.run.plan_sha256 for p in pairs]


def test_an_unmatched_run_or_plan_is_refused() -> None:
    """M-4b: the code names the digest; nothing is summarized."""
    runs, plans = real_paths()
    one = SchedulerRun.model_validate_json(runs[0].read_bytes())
    other_plan = plan_digest(load_run_plan(plans[1]))
    with pytest.raises(SummaryError) as run_error:
        load_pairs(runs, plans[:1])
    assert run_error.value.code == f"unmatched_run:{other_plan}"
    with pytest.raises(SummaryError) as plan_error:
        load_pairs(runs[:1], plans)
    assert plan_error.value.code == f"unmatched_plan:{other_plan}"
    assert one.plan_sha256 != other_plan


def test_a_duplicate_plan_or_record_is_refused() -> None:
    """M-4b: the same plan twice, or the same record file twice."""
    runs, plans = real_paths()
    with pytest.raises(SummaryError) as dup_plan:
        load_pairs(runs, [plans[0], plans[1], plans[0]])
    assert dup_plan.value.code == f"duplicate_plan:{plan_digest(load_run_plan(plans[0]))}"
    with pytest.raises(SummaryError) as dup_run:
        load_pairs([runs[0], runs[0], runs[1]], plans)
    assert dup_run.value.code == (
        f"duplicate_run:{hashlib.sha256(runs[0].read_bytes()).hexdigest()}"
    )


def test_ranking_is_by_ddg_descending_then_candidate_id() -> None:
    """Requirement 4 (R10, T11): on synthetic records, ties broken by candidate id."""
    pairs = [
        synthetic(1.5, "c1", "r1"),
        synthetic(3.25, "b", "r2"),
        synthetic(3.25, "a", "r3"),
        synthetic(None, "z", "r4"),
        synthetic(0.5, "c0", "r5"),
    ]
    forward = summarize(pairs)
    assert [r["candidate_id"] for r in reporting.table_rows(forward, "candidates")] == [
        "a",
        "b",
        "c1",
        "c0",
        "z",
    ]
    rows = reporting.table_rows(forward, "candidates")
    assert [r["rank"] for r in rows] == [1, 2, 3, 4, 5]
    assert [r["ranking_value_kcal_mol"] for r in rows] == [3.25, 3.25, 1.5, 0.5, None]
    assert all(r["status"] == "ok" for r in rows)
    assert summary_text(summarize(pairs[::-1])) == summary_text(forward)
    text = csv_text(forward, "candidates").splitlines()
    assert text[0] == "rank,plan_sha256,candidate_id,ranking_value_kcal_mol,status"
    assert text[1].endswith(",a,3.25,ok") and text[5].endswith(",z,,ok")
    assert forward.ranking_key == "ddG_dagger_kcal_mol"
    assert forward.ranking_direction == "descending"


def test_runs_without_a_candidate_contribute_no_row() -> None:
    """R10: the real plans carry no candidate."""
    report = summarize(real_pairs())
    assert reporting.table_rows(report, "candidates") == []
    assert all(run.candidates == [] for run in report.runs)


def test_nan_is_refused_and_nothing_is_written(tmp_path: Path) -> None:
    """Requirement 5: a NaN anywhere stops the writer before any file exists."""
    report = summarize(real_pairs((PRUNED[0],)))
    node = {**report.runs[0].nodes[0], "g_hartree": math.nan}
    bad_run = RunSummary(
        plan_sha256=report.runs[0].plan_sha256,
        run_file_sha256=report.runs[0].run_file_sha256,
        nodes=[node],
        cycles=[],
        selectivity=None,
        topology=[],
        candidates=[],
    )
    bad = SummaryReport(**{**dict(report), "runs": [bad_run]})
    out = tmp_path / "out"
    with pytest.raises(ValueError, match="non-finite"):
        write_summary(bad, out)
    assert not out.exists()
    with pytest.raises(ValueError, match="non-finite"):
        csv_text(bad, "nodes")


def test_an_infinite_ratio_is_written_as_the_scheduler_run_writes_it(tmp_path: Path) -> None:
    """Requirement 5 (M-4f): ``"Infinity"`` in JSON and CSV, like ``SchedulerRun``'s serializer."""
    pair = synthetic(2.0, "inf", "r-inf", ratio=math.inf)
    written = json.loads(pair.run.model_dump_json())
    assert written["selectivity"]["ratio"] == "Infinity"
    report = summarize([pair])
    assert report.runs[0].selectivity is not None
    assert report.runs[0].selectivity["ratio"] == "Infinity"
    write_summary(report, tmp_path)
    body = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert body["runs"][0]["selectivity"]["ratio"] == "Infinity"
    rows = list(csv.reader((tmp_path / "selectivity.csv").open(encoding="utf-8")))
    assert dict(zip(rows[0], rows[1], strict=True))["ratio"] == "Infinity"


def test_references_cite_grimme_2012() -> None:
    """Requirement 5 (M-6): a ΔG column is written, so the reference is there."""
    body = json.loads(summary_text(summarize(real_pairs())))
    assert [r["doi"] for r in body["references"]] == ["10.1002/chem.201200497"]
    assert (
        "Grimme" in body["references"][0]["citation"]
        and "2012" in body["references"][0]["citation"]
    )


def test_floats_follow_the_report_text_rule() -> None:
    """The residual risk: a CSV cell, a JSON number and ``report_text`` write a float alike."""
    report = summarize(real_pairs((PRUNED[0],)))
    row = report.runs[0].selectivity
    assert row is not None
    for column in ("ddG_dagger_kcal_mol", "selectivity_percent", "temperature_k", "ratio"):
        value = row[column]
        assert isinstance(value, float)
        cell = reporting._cell(value)
        assert cell == repr(value) == json.dumps(value)
        assert f'"x": {cell}' in report_text({"x": value})
        assert float(cell) == value  # shortest round trip
    in_csv = list(csv.DictReader(io.StringIO(csv_text(report, "selectivity"))))[0]
    assert in_csv["ddG_dagger_kcal_mol"] == repr(row["ddG_dagger_kcal_mol"])


def test_cell_rules() -> None:
    """Empty for None, ``true``/``false``, a list sorted and ``;``-joined, a mapping by key."""
    cell = reporting._cell
    assert cell(None) == "" and cell(True) == "true" and cell(False) == "false"
    assert cell(7) == "7" and cell("x") == "x"
    assert cell(["b", "a", "c"]) == "a;b;c"
    assert cell({"b": 1.5, "a": 2.0}) == "a=2.0;b=1.5"
    with pytest.raises(ValueError, match="non-finite"):
        cell(math.inf)


def test_topology_rows_come_from_the_record(tmp_path: Path) -> None:
    """The topology table reads ``topology_audits``; kinds sorted, unique, ``;``-joined."""
    base = real_pairs((PRUNED[0],))[0]
    node_id = sorted(base.run.nodes)[0]
    audit = TopologyAudit.model_validate(
        {
            "n_bonds_reference": 12,
            "n_bonds_end": 11,
            "changes": [
                {
                    "atoms": [0, 1],
                    "kind": "spectator_broken",
                    "distance_start_angstrom": 1.5,
                    "distance_end_angstrom": 2.6,
                },
                {
                    "atoms": [2, 3],
                    "kind": "active_formed",
                    "distance_start_angstrom": 2.9,
                    "distance_end_angstrom": 1.4,
                },
                {
                    "atoms": [4, 5],
                    "kind": "active_formed",
                    "distance_start_angstrom": 2.9,
                    "distance_end_angstrom": 1.4,
                },
            ],
            "allowed_changes": [],
            "fragments_reference": 1,
            "fragments_end": 2,
            "intact_bool": False,
        }
    )
    record = TopologyAuditRecord(
        node_id=node_id,
        template_id=None,
        component_index=0,
        level_id="L0",
        stage_kind="geometry_opt",
        member_index=3,
        check="after_optimize",
        role="species_member",
        start_matches_declared_bool=True,
        audit=audit,
        disposition="excluded",
        reason_code="topology_changed:spectator_broken",
    )
    pair = RunPair(base.run.model_copy(update={"topology_audits": [record]}), base.plan, "dd" * 32)
    report = summarize([pair])
    lines = list(csv.reader(io.StringIO(csv_text(report, "topology"))))
    assert lines[0] == list(CSV_COLUMNS["topology"])
    row = dict(zip(lines[0], lines[1], strict=True))
    assert row["node_id"] == node_id and row["template_id"] == "" and row["component_index"] == "0"
    assert row["member_index"] == "3" and row["check"] == "after_optimize"
    assert row["intact_bool"] == "false" and row["n_changes"] == "3"
    assert row["change_kinds"] == "active_formed;spectator_broken"
    assert row["disposition"] == "excluded"
    assert row["reason_code"] == "topology_changed:spectator_broken"
    assert len(lines) == 2


def test_pair_runs_orders_nothing_itself() -> None:
    """``pair_runs`` keeps the order of its runs; ``summarize`` is what sorts."""
    runs, plans = real_paths()
    loaded = [
        (
            SchedulerRun.model_validate_json(p.read_bytes()),
            hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in runs
    ]
    pairs = pair_runs(loaded[::-1], [load_run_plan(p) for p in plans])
    assert [p.run_file_sha256 for p in pairs] == [h for _, h in loaded[::-1]]
    assert isinstance(pairs[0].plan, RunPlan)
