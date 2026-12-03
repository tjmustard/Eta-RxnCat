"""The ``eta-rxncat`` command line: hardware-check, validate, review-bundle, run, summary.

Exit codes:

======================  =========  =============================================  =====  =======
Command                 0          1                                              2      3
======================  =========  =============================================  =====  =======
hardware-check          report     —                                              usage  —
hardware-check --smoke  pass       fail                                           usage  skipped
validate <path>         valid      invalid / unreadable / unsupported extension   usage  —
review-bundle           written    record, store or output directory refused      usage  —
run <plan>              completed  plan, store or engine refused                  usage  —
summary <run>...        written    run, plan or pairing refused                   usage  —
======================  =========  =============================================  =====  =======

Every ``validate`` failure is one ``error: <message>`` line on stderr, with no traceback; every
``review-bundle`` failure is one ``error: <ErrorType>: <message>`` line. A ``run`` failure holds
codes only, never a message or an input value: ``error: <code>``, and for an invalid plan one
``<location>: <type>`` line per error after ``error: invalid_plan``. The codes include
``engine_error:<Type>`` and ``optimizer_error:<Type>`` for an error the engine or optimizer
raised; no record is written then, and the store keeps every completed row, so a rerun resumes.
A ``summary`` failure is also one code: ``unmatched_run:<sha>``, ``unmatched_plan:<sha>``,
``duplicate_plan:<sha>``, ``duplicate_run:<sha>``, ``invalid_run_or_plan``, a plan binding code,
or the name of the error that stopped it; nothing is written for a refused pairing.
A run that completes exits 0 even when nodes were pruned, failed or stopped: that is the run's
record.
"""

import argparse
import sqlite3
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from eta_rxncat.core import GraphValidationError, load_reaction_graph

if TYPE_CHECKING:
    from eta_rxncat.orchestrator.scheduler import EngineFactory


def _build_parser() -> argparse.ArgumentParser:
    """Return the argument parser with its subcommands."""
    parser = argparse.ArgumentParser(
        prog="eta-rxncat", description="Eta-RxnCat reaction-graph and hardware tools."
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    hardware = commands.add_parser(
        "hardware-check", help="print the hardware report as JSON (exit 0)"
    )
    hardware.add_argument(
        "--smoke",
        action="store_true",
        help="run the GPU smoke test instead (exit 0 pass, 1 fail, 3 skipped)",
    )
    validate = commands.add_parser("validate", help="validate a reaction-graph YAML or JSON file")
    validate.add_argument("path", type=Path, help="graph file (.yaml, .yml or .json)")
    bundle = commands.add_parser(
        "review-bundle", help="write the offline HTML review bundle of a run from its store"
    )
    bundle.add_argument("--record", type=Path, required=True, help="run record JSON (RunRecord)")
    bundle.add_argument("--store", type=Path, required=True, help="the run's artifact store")
    bundle.add_argument("--out", type=Path, required=True, help="new or empty output directory")
    run = commands.add_parser("run", help="run a run plan into a store")
    run.add_argument("plan", type=Path, help="run plan file (.yaml, .yml or .json)")
    run.add_argument("--store", type=Path, required=True, help="the artifact store (resumable)")
    run.add_argument(
        "--out",
        type=Path,
        help="directory for scheduler_run.json and run_data.json (default: scheduler_run.json "
        "beside the store)",
    )
    summary = commands.add_parser(
        "summary",
        help="write summary.json and fixed-column CSVs from scheduler_run.json files and plans",
    )
    summary.add_argument(
        "runs", type=Path, nargs="+", metavar="RUN_JSON", help="scheduler_run.json"
    )
    summary.add_argument(
        "--plan",
        type=Path,
        action="append",
        required=True,
        help="the plan of a run (repeat once per plan); paired by the plan's recomputed digest",
    )
    summary.add_argument("--out", type=Path, required=True, help="output directory (created)")
    case = commands.add_parser("case", help="check a case study, or compare runs with it")
    actions = case.add_subparsers(dest="case_command", required=True, metavar="action")
    check = actions.add_parser("check", help="check a case manifest offline")
    check.add_argument("case", type=Path, metavar="CASE", help="case.yaml")
    compare = actions.add_parser(
        "compare", help="compare summary.json files with the case's literature values"
    )
    compare.add_argument("case", type=Path, metavar="CASE", help="case.yaml")
    compare.add_argument(
        "summaries", type=Path, nargs="+", metavar="SUMMARY_JSON", help="summary.json"
    )
    compare.add_argument("--out", type=Path, required=True, help="output directory (created)")
    return parser


def _hardware_check(smoke: bool) -> int:
    """Print the hardware report, or the smoke result, as JSON and return the exit code."""
    from eta_rxncat.utils.hw_probe import probe_hardware, run_smoke, smoke_exit_code

    if smoke:
        result = run_smoke()
        print(result.model_dump_json(indent=2))
        return smoke_exit_code(result)
    print(probe_hardware().model_dump_json(indent=2))
    return 0


def _validate(path: Path) -> int:
    """Validate the graph at ``path``; print a four-line summary (0) or one error line (1)."""
    try:
        graph = load_reaction_graph(path)
    except GraphValidationError as exc:
        message = " ".join(str(exc).split())  # keep the error on one line
        print(f"error: {message}", file=sys.stderr)
        return 1
    print(f"OK {path}")
    print(f"nodes: {len(graph.nodes)}")
    print(f"edges: {len(graph.edges)}")
    print(f"priority_order: {','.join(graph.priority_order())}")
    return 0


def _review_bundle(record_path: Path, store_path: Path, out: Path) -> int:
    """Export the record's run from the store and write its bundle (0), or print one error (1)."""
    from eta_rxncat.review import (
        TRAJECTORY_BYTE_BUDGET,
        RunRecord,
        export_run_data,
        write_review_bundle,
    )
    from eta_rxncat.store import ArtifactStore, StoreBusyError, StoreSchemaError

    try:
        record = RunRecord.model_validate_json(record_path.read_bytes())
        if not store_path.is_file():  # opening a missing path would create an empty store
            raise FileNotFoundError(f"no store file at {store_path}")
        with ArtifactStore(store_path) as store:
            run_data = export_run_data(record, store, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET)
        write_review_bundle(run_data, out)
    except (OSError, ValueError, StoreBusyError, StoreSchemaError, sqlite3.Error) as exc:
        message = " ".join(str(exc).split())  # keep the error on one line
        print(f"error: {type(exc).__name__}: {message}", file=sys.stderr)
        return 1
    print(f"OK {out}")
    return 0


def _run(
    plan_path: Path, store_path: Path, out: Path | None, factory: "EngineFactory | None"
) -> int:
    """Run the plan and write its record, and with ``out`` its run data (0), or print codes (1)."""
    from pydantic import ValidationError

    from eta_rxncat.engines import EngineError
    from eta_rxncat.optimize import OptimizerError
    from eta_rxncat.orchestrator._runlock import StoreInUseError, UnsupportedStoreFilesystemError
    from eta_rxncat.orchestrator.run_plan import PlanBindingError, load_run_plan
    from eta_rxncat.orchestrator.scheduler import canonical_json, run_plan
    from eta_rxncat.review import (
        TRAJECTORY_BYTE_BUDGET,
        canonical_run_data_json,
        export_scheduler_run,
    )
    from eta_rxncat.store import ArtifactStore, StoreBusyError, StoreSchemaError

    try:
        try:
            plan = load_run_plan(plan_path)
        except ValidationError as exc:
            print("error: invalid_plan", file=sys.stderr)
            for item in exc.errors(include_url=False, include_input=False, include_context=False):
                location = ".".join(str(part) for part in item["loc"]) or "plan"
                print(f"{location}: {item['type']}", file=sys.stderr)
            return 1
        target = out if out is not None else store_path.parent
        target.mkdir(parents=True, exist_ok=True)  # before the run, so a bad directory costs none
        record = run_plan(plan, store_path, _engine_factory=factory)
        (target / "scheduler_run.json").write_bytes(canonical_json(record.model_dump(mode="json")))
        if out is not None:
            with ArtifactStore(store_path) as store:
                data = export_scheduler_run(
                    record, plan, store, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET
                )
            (out / "run_data.json").write_bytes(canonical_run_data_json(data))
    except PlanBindingError as exc:
        return _fail(exc.code)
    except StoreInUseError:
        return _fail("store_in_use")
    except UnsupportedStoreFilesystemError:
        return _fail("unsupported_store_filesystem")
    except EngineError as exc:
        return _fail(f"engine_error:{type(exc).__name__}")
    except OptimizerError as exc:
        return _fail(f"optimizer_error:{type(exc).__name__}")
    except (OSError, ValueError, StoreBusyError, StoreSchemaError, sqlite3.Error) as exc:
        return _fail(type(exc).__name__)
    print(f"OK {target}")
    return 0


def _summary(run_paths: list[Path], plan_paths: list[Path], out: Path) -> int:
    """Write the summary of the runs (0), or print one code (1); never reads a store."""
    from pydantic import ValidationError

    from eta_rxncat.orchestrator.reporting import (
        SummaryError,
        load_pairs,
        summarize,
        write_summary,
    )
    from eta_rxncat.orchestrator.run_plan import PlanBindingError

    try:
        write_summary(summarize(load_pairs(run_paths, plan_paths)), out)
    except SummaryError as exc:
        return _fail(exc.code)
    except PlanBindingError as exc:
        return _fail(exc.code)
    except ValidationError:
        return _fail("invalid_run_or_plan")
    except (OSError, ValueError) as exc:
        return _fail(type(exc).__name__)
    print(f"OK {out}")
    return 0


def _case_check(case: Path) -> int:
    """Print ``OK <case>`` (0), or one closed code per line with its subjects on stderr (1)."""
    from eta_rxncat.casestudy import CaseError, check_case

    try:
        findings = check_case(case)
    except CaseError as exc:
        print(f"{exc.code}: {exc}", file=sys.stderr)
        print(exc.code)
        return 1
    if not findings:
        print(f"OK {case}")
        return 0
    for finding in findings:
        print(f"{finding.code}: {finding.subject}", file=sys.stderr)
    for code in sorted({finding.code for finding in findings}):
        print(code)
    return 1


def _case_compare(case: Path, summaries: list[Path], out: Path) -> int:
    """Write the comparison; 0 when no gated row fails, 1 on a fail or an error."""
    from eta_rxncat.casestudy import CaseError, CompareError, compare_case, write_comparison

    try:
        report = compare_case(case, summaries)
        write_comparison(report, out)
    except CaseError as exc:
        print(f"{exc.code}: {exc}", file=sys.stderr)
        print(exc.code)
        return 1
    except CompareError as exc:
        return _fail(exc.code)
    except (OSError, ValueError) as exc:
        return _fail(type(exc).__name__)
    if report.failed:
        for row in report.rows:
            if row.verdict == "fail":
                print(f"fail: {row.id}", file=sys.stderr)
        return 1
    print(f"OK {out}")
    return 0


def _fail(code: str) -> int:
    print(f"error: {code}", file=sys.stderr)
    return 1


def main(
    argv: Sequence[str] | None = None, *, _engine_factory: "EngineFactory | None" = None
) -> int:
    """Run the CLI and return its exit code (2 for a usage error).

    Args:
        argv: Arguments without the program name; ``None`` means ``sys.argv[1:]``.
        _engine_factory: **Test only**: the engine seam of ``run_plan``, for ``run``.
    """
    parser = _build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse has printed usage/help; turn its exit into a return
        return exc.code if isinstance(exc.code, int) else 2
    if args.command == "hardware-check":
        return _hardware_check(args.smoke)
    if args.command == "review-bundle":
        return _review_bundle(args.record, args.store, args.out)
    if args.command == "run":
        return _run(args.plan, args.store, args.out, _engine_factory)
    if args.command == "summary":
        return _summary(args.runs, args.plan, args.out)
    if args.command == "case":
        if args.case_command == "check":
            return _case_check(args.case)
        return _case_compare(args.case, args.summaries, args.out)
    return _validate(args.path)
