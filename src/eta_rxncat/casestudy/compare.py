"""``case compare``: eta's ``summary.json`` values beside the literature's (v0.10.1, R4, A1).

A run is the one whose ``plan_sha256`` equals the recomputed digest of the comparison's case
plan, never one picked by argument position. Output is deterministic: sorted rows, sorted-key
JSON, fixed CSV columns.
"""

import csv
import hashlib
import io
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

import eta_rxncat
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.casestudy.models import (
    CaseComparison,
    CaseSpec,
    CycleColumn,
    LiteratureValue,
    NodeDifference,
    load_case,
)
from eta_rxncat.core.models import CoreModel
from eta_rxncat.engines.units import HARTREE_KCAL_MOL
from eta_rxncat.orchestrator.reporting import (
    REFERENCES,
    Reference,
    RunSummary,
    SummaryReport,
    plan_digest,
)
from eta_rxncat.thermo.constants import CAL_J

CASE_COMPARISON_SCHEMA = 1
"""The ``schema_version`` of ``case_comparison.json``."""

JSON_FILE = "case_comparison.json"
CSV_FILE = "comparison.csv"

COMPARISON_COLUMNS: tuple[str, ...] = (
    "id",
    "quantity",
    "engine_scope",
    "eta_value_kcal_mol",
    "literature_value",
    "literature_unit",
    "delta_kcal_mol",
    "class",
    "locator",
    "gate_kind",
    "verdict",
    "code",
)
"""The columns of ``comparison.csv``, in file order."""

_FREE_ENERGIES = ("dG_dagger", "ddG_dagger", "dG_r")
Verdict = Literal["pass", "fail", "reported", "missing"]


class CompareError(ValueError):
    """Summaries that cannot be compared.

    Attributes:
        code: ``invalid_summary`` or ``duplicate_run:<plan_sha256>``.
    """

    def __init__(self, code: str) -> None:
        """Keep ``code`` as the message and as an attribute."""
        super().__init__(code)
        self.code = code


class ComparisonRow(CoreModel):
    """One comparison; ``value_class`` is written as ``class``."""

    id: str
    quantity: str
    engine_scope: str
    eta_value_kcal_mol: float | None
    literature_value: str
    literature_unit: str
    delta_kcal_mol: float | None
    value_class: str
    locator: str
    gate_kind: str | None
    window_kcal_mol: tuple[float, float] | None
    verdict: Verdict
    code: str | None

    def record(self) -> dict[str, object]:
        """The row under its contract names."""
        data = self.model_dump(mode="json")
        data["class"] = data.pop("value_class")
        return data


class CaseComparisonReport(CoreModel):
    """The content of ``case_comparison.json``."""

    schema_version: Literal[1]
    eta_version: str
    case_id: str
    case_sha256: str
    summary_sha256s: list[str]
    rows: list[ComparisonRow]
    references: list[Reference]

    @property
    def failed(self) -> bool:
        """Whether a gated row failed."""
        return any(row.verdict == "fail" for row in self.rows)


def _runs_by_digest(summary_paths: Sequence[Path]) -> tuple[dict[str, RunSummary], list[str]]:
    runs: dict[str, RunSummary] = {}
    digests: set[str] = set()
    for path in summary_paths:
        data = Path(path).read_bytes()
        digests.add(hashlib.sha256(data).hexdigest())
        try:
            report = SummaryReport.model_validate_json(data)
        except ValueError as exc:
            raise CompareError("invalid_summary") from exc
        for run in report.runs:
            seen = runs.setdefault(run.plan_sha256, run)
            if seen.run_file_sha256 != run.run_file_sha256:
                # Two different records of one plan: neither may be picked by argument order.
                raise CompareError(f"duplicate_run:{run.plan_sha256}")
    return runs, sorted(digests)


def _node_energy(
    run: RunSummary, node_id: str, level_id: str, energy: Literal["g", "e"]
) -> float | None:
    rows, column = (run.nodes, "g_hartree") if energy == "g" else (run.node_energies, "e_hartree")
    for row in rows:
        if row["node_id"] == node_id and row["level_id"] == level_id:
            value = row[column]
            return None if value is None else float(value)
    return None


def _eta_value(comparison: CaseComparison, run: RunSummary) -> float | None:
    """The selector's value in kcal/mol, or ``None`` when the summary does not hold it."""
    selector = comparison.selector
    if isinstance(selector, NodeDifference):
        totals = []
        for node_ids in (selector.to_node_ids, selector.from_node_ids):
            energies = [_node_energy(run, n, selector.level_id, selector.energy) for n in node_ids]
            present = [e for e in energies if e is not None]
            if len(present) != len(energies):
                return None
            totals.append(sum(present))
        return (totals[0] - totals[1]) * HARTREE_KCAL_MOL
    if isinstance(selector, CycleColumn):
        for row in run.cycles:
            if row["cycle_id"] == selector.cycle_id:
                value = row[selector.column]
                return None if value is None else float(value)
        return None
    if run.selectivity is None:
        return None
    value = run.selectivity[selector.column].get(selector.key)
    return None if value is None else float(value)


def _judge(
    comparison: CaseComparison,
    row: LiteratureValue,
    value: float | None,
    absent: str,
    *,
    ensemble_unrun_bool: bool = False,
) -> tuple[Verdict, str | None]:
    """The verdict and code of one row; a gated value that is missing is a fail.

    ``ensemble_unrun_bool`` (v0.10.4, R20): the row is on a plan of role ``ensemble`` that has no
    run in the compared summaries (the tutorials do not run it), so a gated row is ``missing``
    and reported, not a ``fail``. A gated row of any other plan keeps failing.
    """
    gate = comparison.gate
    gated = gate is not None and row.confirmation.status == "confirmed"
    if value is None:
        return ("fail" if gated and not ensemble_unrun_bool else "missing"), absent
    if gate is None:
        return "reported", None
    if not gated:
        return "reported", "unconfirmed_not_gated"
    if gate.kind == "sign":
        return ("pass" if value * float(row.value) > 0 else "fail"), None
    assert gate.window_kcal_mol is not None
    low, high = gate.window_kcal_mol
    return ("pass" if low <= value <= high else "fail"), None


def _references(spec: CaseSpec) -> list[Reference]:
    listed = [Reference(citation=c.text, doi=c.doi) for c in spec.citations]
    quantities = {spec.literature_row(c.literature_id).quantity for c in spec.comparisons}
    if quantities.intersection(_FREE_ENERGIES):
        known = {reference.doi.lower() for reference in listed}
        listed += [Reference(**r) for r in REFERENCES if r["doi"].lower() not in known]
    return listed


def compare_case(case_path: str | Path, summary_paths: Sequence[Path]) -> CaseComparisonReport:
    """Compare every row of the case with the summaries.

    Args:
        case_path: ``case.yaml``.
        summary_paths: ``summary.json`` files, in any order.

    Returns:
        The report.

    Raises:
        CaseError: The manifest, a structure file or a plan cannot be loaded.
        CompareError: A file that is no summary, or two different runs of one plan.
        OSError: A summary that cannot be read.
    """
    case_path = Path(case_path)
    spec = load_case(case_path)
    runs, summary_sha256s = _runs_by_digest(summary_paths)
    digests = {plan.id: plan_digest(load_plan(case_path.parent, plan)) for plan in spec.plans}
    rows: list[ComparisonRow] = []
    for comparison in sorted(spec.comparisons, key=lambda c: c.id):
        row = spec.literature_row(comparison.literature_id)
        run = runs.get(digests[comparison.plan])
        value = None if run is None else _eta_value(comparison, run)
        verdict, code = _judge(
            comparison,
            row,
            value,
            "plan_run_missing" if run is None else "quantity_missing",
            ensemble_unrun_bool=run is None and spec.plan(comparison.plan).role == "ensemble",
        )
        literature = float(row.value) / (CAL_J if row.unit == "kj_mol" else 1.0)
        gate = comparison.gate
        rows.append(
            ComparisonRow(
                id=comparison.id,
                quantity=row.quantity,
                engine_scope=spec.plan(comparison.plan).engine,
                eta_value_kcal_mol=value,
                literature_value=row.value,
                literature_unit=row.unit,
                delta_kcal_mol=None if value is None else value - literature,
                value_class=row.value_class,
                locator=row.source.locator,
                gate_kind=None if gate is None else gate.kind,
                window_kcal_mol=None if gate is None else gate.window_kcal_mol,
                verdict=verdict,
                code=code,
            )
        )
    return CaseComparisonReport(
        schema_version=CASE_COMPARISON_SCHEMA,
        eta_version=eta_rxncat.__version__,
        case_id=spec.case_id,
        case_sha256=hashlib.sha256(case_path.read_bytes()).hexdigest(),
        summary_sha256s=summary_sha256s,
        rows=rows,
        references=_references(spec),
    )


def comparison_text(report: CaseComparisonReport) -> str:
    """``case_comparison.json``: sorted keys, indent 2, ASCII, one trailing newline.

    Raises:
        ValueError: A NaN or infinite float.
    """
    payload = report.model_dump(mode="json")
    payload["rows"] = [row.record() for row in report.rows]
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n"


def comparison_csv(report: CaseComparisonReport) -> str:
    """``comparison.csv``: the fixed columns, LF line ends, floats by ``repr``."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COMPARISON_COLUMNS)
    for row in report.rows:
        record = row.record()
        cells = [record[column] for column in COMPARISON_COLUMNS]
        writer.writerow(
            ["" if c is None else repr(c) if isinstance(c, float) else str(c) for c in cells]
        )
    return buffer.getvalue()


def write_comparison(report: CaseComparisonReport, out_dir: Path) -> list[Path]:
    """Write ``case_comparison.json`` and ``comparison.csv`` into ``out_dir``.

    Raises:
        ValueError: A non-finite float (nothing is written then).
        OSError: A directory or file that cannot be written.
    """
    texts = {JSON_FILE: comparison_text(report), CSV_FILE: comparison_csv(report)}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, text in texts.items():
        path = out / name
        path.write_bytes(text.encode("utf-8"))
        paths.append(path)
    return paths


__all__ = [
    "CASE_COMPARISON_SCHEMA",
    "COMPARISON_COLUMNS",
    "CaseComparisonReport",
    "CompareError",
    "ComparisonRow",
    "compare_case",
    "comparison_csv",
    "comparison_text",
    "write_comparison",
]
