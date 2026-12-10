"""Summary reports of scheduler runs: ``summary.json`` and six CSVs (v0.9.0, R9, R10).

A run that carries node electronic energies (ADR-0093) adds a ``node_energies`` table and
``node_energies.csv``; without them neither is written, so an older summary keeps its bytes.

``samplers`` (v0.10.0, R4c) states, per species conformer record, which sampler made its pool and
why a fallback ran; a record written before v0.10.0 reads ``etkdg``.

The input is only what a run leaves behind: its ``scheduler_run.json`` and the plan it ran, never
the store (mission trade-off T6). A run and a plan are paired by the plan's recomputed
``plan_sha256``, formed the way ``scheduler.run_plan`` forms the digest it records, and never by
argument position; an unmatched run, an unmatched plan or a duplicate is refused (M-4b).

Determinism (T7, M-4): runs are sorted by ``(plan_sha256, eta_version, run_file_sha256)``, so the
order of the arguments never changes a byte; JSON is sorted-key and indented the way
``report.report_text`` writes it (NaN and infinity refused as floats; an infinite selectivity
``ratio`` is the string ``"Infinity"``, exactly as the ``SchedulerRun`` serializer writes it,
``core/run_plan_models.py``, ``SchedulerRun._infinite_ratio``); CSV is stdlib ``csv`` with
LF line ends, floats by ``repr`` (the shortest round-trip form ``report_text`` gives
them), a list or mapping in a cell sorted and ``;``-joined.

Ranking (R10, mission T11): ``candidates.csv`` ranks the candidates of the runs by the run's
``ddG_dagger_kcal_mol``, largest first, then by ``candidate_id``. A run that scored no selectivity
has no value and ranks after every run that has one. There is no second energy key and no
network-wide energy reference: relative energies are shown only as the records hold them.
"""

import csv
import hashlib
import io
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer

import eta_rxncat
from eta_rxncat.core import RunPlan, SchedulerRun, TSEnsemble
from eta_rxncat.core.models import CoreModel
from eta_rxncat.core.run_plan_models import SpeciesConformerRecord
from eta_rxncat.orchestrator.report import _check_floats
from eta_rxncat.orchestrator.run_plan import node_charge_state
from eta_rxncat.orchestrator.scheduler import canonical_json
from eta_rxncat.thermo.rrho import SIGMA_CAP_REASON

SUMMARY_SCHEMA = 1
"""The ``schema_version`` of ``summary.json``."""

RANKING_KEY = "ddG_dagger_kcal_mol"
"""The candidate ranking key (the run's ΔΔG‡ in kcal/mol)."""

RANKING_DIRECTION = "descending"
"""The key's order, with ``candidate_id`` ascending to break a tie."""

CSV_COLUMNS: dict[str, tuple[str, ...]] = {
    "nodes": (
        "plan_sha256",
        "node_id",
        "status",
        "template_id_used",
        "level_id",
        "g_hartree",
        "reason_code",
    ),
    "cycles": (
        "plan_sha256",
        "cycle_id",
        "energy_level_id",
        "temperature_k",
        "delta_g_rxn_kcal_mol",
        "energetic_span_kcal_mol",
        "tdi_node_id",
        "tdts_node_id",
        "tdts_before_tdi_bool",
        "tof_span_per_s",
        "tof_sos_per_s",
        "refused_reason",
    ),
    "selectivity": (
        "plan_sha256",
        "kind",
        "major_pathway",
        "ddG_dagger_kcal_mol",
        "signed_ddG_dagger_kcal_mol",
        "ratio",
        "selectivity_percent",
        "temperature_k",
    ),
    "topology": (
        "plan_sha256",
        "node_id",
        "template_id",
        "component_index",
        "level_id",
        "stage_kind",
        "member_index",
        "check",
        "role",
        "intact_bool",
        "n_changes",
        "change_kinds",
        "disposition",
        "reason_code",
    ),
    "candidates": (
        "rank",
        "plan_sha256",
        "candidate_id",
        "ranking_value_kcal_mol",
        "status",
    ),
    "samplers": (
        "plan_sha256",
        "node_id",
        "level_id",
        "kind",
        "sampler_used",
        "sampler_fallback_reason",
    ),
}
"""Each table's columns, in file order (mission §Contracts)."""

ENERGY_TABLE = "node_energies"
"""The optional table of node electronic energies (ADR-0093); not one of ``TABLES``."""

ENERGY_COLUMNS = ("plan_sha256", "node_id", "level_id", "e_hartree")
"""``ENERGY_TABLE``'s columns, in file order."""

IDENTITY_TABLE = "identity"
"""The optional table of structure identity records (v0.10.4); not one of ``TABLES``."""

IDENTITY_COLUMNS = (
    "plan_sha256",
    "node_id",
    "level_id",
    "member_index",
    "role",
    "verdict",
    "reason",
    "h_moved",
    "metal_contacts",
)
"""``IDENTITY_TABLE``'s columns, in file order."""

ENSEMBLE_TABLE = "ensemble"
"""The optional table of TS ensemble coverage and window records (v0.10.4, R17, R18); not one of
``TABLES``, and written only when a run carries one (the ADR-0093 pattern)."""

ENSEMBLE_COLUMNS = (
    "plan_sha256",
    "node_id",
    "level_id",
    "crest_conformers",
    "distinct_starts",
    "starts_searched",
    "max_research_reached_bool",
    "refused_starts",
    "excluded_samples",
    "members_kept",
    "members_in_window",
    "lowest_is_seed_bool",
    "automorphism_count",
    "dedup_basis",
    "pre_opt_window_kcal_mol",
    "pre_opt_window_basis_kcal_mol",
    "pre_opt_window_margin_kcal_mol",
    "sampling_level",
    "gated_level",
)
"""``ENSEMBLE_TABLE``'s columns, in file order."""

SIGMA_COLUMN = "sigma_provisional_reason"
"""Appended to a table's columns only when one of its rows rests on a provisional sigma
(v0.10.0, R12), so a table without one keeps its bytes."""

CHARGE_COLUMNS = ("charge", "spin_multiplicity")
"""Appended to ``nodes``' columns only when a node of some run is charged or open shell
(v0.10.5, C-7); the cells are empty on a neutral closed-shell row, so a neutral summary keeps its
bytes."""

_OPTIONAL_CELLS = frozenset({SIGMA_COLUMN, *CHARGE_COLUMNS})

_FREE_ENERGY_TABLES = ("nodes", "cycles", "selectivity", "candidates")

SUMMARY_FILE = "summary.json"
TABLES = tuple(CSV_COLUMNS)

REFERENCES: tuple[dict[str, str], ...] = (
    {
        "citation": (
            "Grimme, S. Supramolecular binding thermodynamics by dispersion-corrected density "
            "functional theory. Chem. Eur. J. 2012, 18, 9955-9964."
        ),
        "doi": "10.1002/chem.201200497",
    },
)
"""Cited whenever a ΔG column is written (SR-6, M-6): every summary writes them."""

Row = dict[str, Any]


class SummaryError(ValueError):
    """A run or plan that cannot be summarized.

    Attributes:
        code: ``unmatched_run:<plan_sha256>``, ``unmatched_plan:<plan_sha256>``,
            ``duplicate_plan:<plan_sha256>`` or ``duplicate_run:<run_file_sha256>``.
    """

    def __init__(self, code: str) -> None:
        """Keep ``code`` as the message and as an attribute."""
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class RunPair:
    """One run, the plan it ran and the digest of its record file.

    Attributes:
        run: The ``SchedulerRun``.
        plan: The plan whose recomputed digest is ``run.plan_sha256``.
        run_file_sha256: The sha256 of the ``scheduler_run.json`` bytes.
    """

    run: SchedulerRun
    plan: RunPlan
    run_file_sha256: str


class RunSummary(CoreModel):
    """One run's tables, as the CSV rows hold them (plus ``plan_sha256`` and ``run_file_sha256``).

    Attributes:
        plan_sha256: The run's plan digest.
        run_file_sha256: The sha256 of the run record file.
        nodes: One row per (node, level); a node without energies has one row with no level. A
            charged or open-shell node's rows carry ``charge`` and ``spin_multiplicity``
            (v0.10.5), which a neutral closed-shell row omits.
        cycles: One row per cycle, by cycle id.
        selectivity: The one selectivity row, or ``None`` when the run scored none.
        topology: One row per topology audit record, in record order.
        candidates: The run's candidate row (at most one), with its global ``rank``.
        samplers: One row per species conformer record, then one per sampled TS ensemble, in
            record order (v0.10.0); omitted from the dump while empty, so a v0.9.0
            ``summary.json`` keeps its bytes.
        node_energies: One row per (node, level) with an electronic energy: that of the
            level's lowest-G member (ADR-0093), unlike ``nodes``' ensemble G. Omitted from the
            dump while empty.
        identity: One row per audited structure that carries an identity record (a reason, a
            moved H or a metal contact; v0.10.4). Omitted from the dump while empty.
        ensemble: One row per TS ensemble that wrote a coverage or window record (v0.10.4);
            omitted from the dump while empty.
    """

    plan_sha256: str
    run_file_sha256: str
    nodes: list[Row]
    cycles: list[Row]
    selectivity: Row | None
    topology: list[Row]
    candidates: list[Row]
    samplers: list[Row] = Field(default_factory=list)
    node_energies: list[Row] = Field(default_factory=list)
    identity: list[Row] = Field(default_factory=list)
    ensemble: list[Row] = Field(default_factory=list)

    @model_serializer(mode="wrap")
    def _omit_empty_tables(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for table in ("samplers", ENERGY_TABLE, IDENTITY_TABLE, ENSEMBLE_TABLE):
            if not getattr(self, table):
                data.pop(table, None)
        return data


class Reference(CoreModel):
    """A cited paper: ``citation`` and its verified ``doi``."""

    citation: str
    doi: str


class SummaryReport(CoreModel):
    """The summary of one or more runs (``summary.json``).

    Attributes:
        schema_version: ``SUMMARY_SCHEMA``.
        eta_version: The eta-rxncat version that wrote the report.
        ranking_key: The candidate ranking key.
        ranking_direction: ``descending``.
        csv_columns: Each table's columns, in file order.
        references: The papers the report's ΔG columns rest on.
        runs: The runs, sorted by ``(plan_sha256, eta_version, run_file_sha256)``.
    """

    schema_version: Literal[1]
    eta_version: str
    ranking_key: str
    ranking_direction: str
    csv_columns: dict[str, list[str]]
    references: list[Reference]
    runs: list[RunSummary]


def plan_digest(plan: RunPlan) -> str:
    """The plan's sha256 as ``scheduler.run_plan`` records it (``SchedulerRun.plan_sha256``)."""
    return hashlib.sha256(canonical_json(plan.model_dump(mode="json"))).hexdigest()


def pair_runs(runs: Sequence[tuple[SchedulerRun, str]], plans: Sequence[RunPlan]) -> list[RunPair]:
    """Pair each run with its plan by the plan's recomputed digest (M-4b).

    Two distinct records of one plan (another eta version, or another run) are allowed and both
    pair with it; the same plan twice, or the same record file twice, is refused.

    Args:
        runs: Each run with the sha256 of its record file.
        plans: The plans.

    Returns:
        The pairs, in the order of ``runs``.

    Raises:
        SummaryError: ``duplicate_plan``, ``duplicate_run``, ``unmatched_run`` or
            ``unmatched_plan`` (checked in that order, each by sorted digest).
    """
    by_digest: dict[str, RunPlan] = {}
    for plan in plans:
        digest = plan_digest(plan)
        if digest in by_digest:
            raise SummaryError(f"duplicate_plan:{digest}")
        by_digest[digest] = plan
    seen_files: set[str] = set()
    for _run, file_sha in runs:
        if file_sha in seen_files:
            raise SummaryError(f"duplicate_run:{file_sha}")
        seen_files.add(file_sha)
    unmatched = sorted({run.plan_sha256 for run, _ in runs} - set(by_digest))
    if unmatched:
        raise SummaryError(f"unmatched_run:{unmatched[0]}")
    unused = sorted(set(by_digest) - {run.plan_sha256 for run, _ in runs})
    if unused:
        raise SummaryError(f"unmatched_plan:{unused[0]}")
    return [RunPair(run, by_digest[run.plan_sha256], file_sha) for run, file_sha in runs]


def load_pairs(run_paths: Sequence[Path], plan_paths: Sequence[Path]) -> list[RunPair]:
    """Read the record and plan files and pair them (never by position).

    Raises:
        SummaryError: As ``pair_runs``.
        pydantic.ValidationError: A record or plan that does not validate.
        eta_rxncat.orchestrator.run_plan.PlanBindingError: A plan that cannot be bound.
        OSError: A file that cannot be read.
    """
    from eta_rxncat.orchestrator.run_plan import load_run_plan

    runs: list[tuple[SchedulerRun, str]] = []
    for path in run_paths:
        data = Path(path).read_bytes()
        runs.append((SchedulerRun.model_validate_json(data), hashlib.sha256(data).hexdigest()))
    return pair_runs(runs, [load_run_plan(p) for p in plan_paths])


def _charge_cells(plan: RunPlan) -> dict[str, Row]:
    """Each node's charge cells: none at charge 0 and multiplicity 1 (v0.10.5, C-7)."""
    cells: dict[str, Row] = {}
    for node in plan.graph.nodes:
        charge, multiplicity = node_charge_state(node)
        if (charge, multiplicity) != (0, 1):
            cells[node.id] = {"charge": charge, "spin_multiplicity": multiplicity}
    return cells


def _node_rows(plan_sha256: str, record: Mapping[str, Any], plan: RunPlan) -> list[Row]:
    charges = _charge_cells(plan)
    rows: list[Row] = []
    for node_id in sorted(record["nodes"]):
        node = record["nodes"][node_id]
        base = {
            "plan_sha256": plan_sha256,
            "node_id": node["node_id"],
            "status": node["status"],
            "template_id_used": node["template_id_used"],
            "reason_code": node["reason_code"],
            **_sigma(node.get(SIGMA_COLUMN)),
            **charges.get(node_id, {}),
        }
        energies = node["g_hartree_by_level"]
        if not energies:
            rows.append({**base, "level_id": None, "g_hartree": None})
        for level_id in sorted(energies):
            rows.append({**base, "level_id": level_id, "g_hartree": energies[level_id]})
    return rows


def _energy_rows(plan_sha256: str, record: Mapping[str, Any]) -> list[Row]:
    return [
        {"plan_sha256": plan_sha256, "node_id": node_id, "level_id": level_id, "e_hartree": e}
        for node_id in sorted(record["nodes"])
        for level_id, e in sorted(
            record["nodes"][node_id].get("e_hartree_by_level", {}).items()  # omitted when empty
        )
    ]


def _sigma(reason: str | None) -> Row:
    """The provisional-sigma cell of a free-energy row; nothing for a firm one."""
    return {} if reason is None else {SIGMA_COLUMN: reason}


def _cycle_rows(plan_sha256: str, record: Mapping[str, Any]) -> list[Row]:
    columns = CSV_COLUMNS["cycles"][1:]
    rows: list[Row] = []
    for cycle_id in sorted(record["cycles"]):
        cycle = record["cycles"][cycle_id]
        noted = any(n.startswith("sigma_provisional:") for n in cycle["notes_codes"])
        rows.append(
            {
                "plan_sha256": plan_sha256,
                **{c: cycle[c] for c in columns},
                **_sigma(SIGMA_CAP_REASON if noted else None),
            }
        )
    return rows


def _selectivity_row(plan_sha256: str, record: Mapping[str, Any]) -> Row | None:
    sel = record["selectivity"]
    if sel is None:
        return None
    columns = CSV_COLUMNS["selectivity"][1:]
    return {
        "plan_sha256": plan_sha256,
        **{c: sel[c] for c in columns},
        **_sigma(sel.get(SIGMA_COLUMN)),
    }


def _identity_rows(plan_sha256: str, record: Mapping[str, Any]) -> list[Row]:
    """One row per audit record that carries identity fields; none when no record does."""
    rows: list[Row] = []
    for item in record.get("topology_audits", []):
        reason = item.get("identity_reason")
        moved = item.get("h_moved", [])
        formed = item.get("metal_contacts_formed", [])
        lost = item.get("metal_contacts_lost", [])
        if reason is None and not (moved or formed or lost):
            continue
        rows.append(
            {
                "plan_sha256": plan_sha256,
                "node_id": item["node_id"],
                "level_id": item["level_id"],
                "member_index": item["member_index"],
                "role": item["role"],
                "verdict": "pass" if reason is None else "fail",
                "reason": reason,
                "h_moved": [f"H{h}:{then}>{now}" for h, then, now in moved],
                "metal_contacts": [
                    *(f"formed:{i}-{j}:{ref:.3f}>{now:.3f}" for i, j, ref, now in formed),
                    *(f"lost:{i}-{j}:{ref:.3f}>{now:.3f}" for i, j, ref, now in lost),
                ],
            }
        )
    return rows


def _topology_rows(plan_sha256: str, record: Mapping[str, Any]) -> list[Row]:
    rows: list[Row] = []
    for item in record.get("topology_audits", []):  # omitted when empty (M-3)
        audit = item["audit"]
        rows.append(
            {
                "plan_sha256": plan_sha256,
                **{
                    c: item[c]
                    for c in (
                        "node_id",
                        "template_id",
                        "component_index",
                        "level_id",
                        "stage_kind",
                        "member_index",
                        "check",
                        "role",
                    )
                },
                "intact_bool": audit["intact_bool"],
                "n_changes": len(audit["changes"]),
                "change_kinds": sorted({change["kind"] for change in audit["changes"]}),
                "disposition": item["disposition"],
                "reason_code": item["reason_code"],
            }
        )
    return rows


def _sampler_rows(run: SchedulerRun) -> list[Row]:
    """Species conformer records, then TS ensembles that state a sampler (v0.10.0, US-7).

    A TS ensemble that failed before sampling states none, and neither does one written before
    v0.10.0, so an older run's table is unchanged.
    """
    found: list[tuple[str, str, str, SpeciesConformerRecord | TSEnsemble]] = [
        (r.node_id, r.level_id, "species", r) for r in run.species_conformers
    ]
    found.extend(
        (unit.node_id, unit.level_id, "ts", unit.ensemble)
        for unit in run.ts_units
        if unit.ensemble is not None and unit.ensemble.sampler_used is not None
    )
    return [
        {
            "plan_sha256": run.plan_sha256,
            "node_id": node_id,
            "level_id": level_id,
            "kind": kind,
            "sampler_used": record.sampler,
            "sampler_fallback_reason": record.sampler_fallback_reason,
        }
        for node_id, level_id, kind, record in found
    ]


def _ensemble_rows(run: SchedulerRun) -> list[Row]:
    """One row per TS ensemble with a coverage or window record (v0.10.4); none for an older run."""
    rows: list[Row] = []
    for unit in run.ts_units:
        ensemble = unit.ensemble
        if ensemble is None or (ensemble.coverage is None and ensemble.window is None):
            continue
        coverage, window = ensemble.coverage, ensemble.window
        rows.append(
            {
                "plan_sha256": run.plan_sha256,
                "node_id": unit.node_id,
                "level_id": unit.level_id,
                "crest_conformers": None if coverage is None else coverage.crest_conformers,
                "distinct_starts": None if coverage is None else coverage.distinct_starts,
                "starts_searched": None if coverage is None else coverage.starts_searched,
                "max_research_reached_bool": (
                    None if coverage is None else coverage.max_research_reached_bool
                ),
                "refused_starts": None if coverage is None else coverage.refused_starts_by_reason,
                "excluded_samples": None if coverage is None else coverage.excluded_by_reason,
                "members_kept": None if coverage is None else coverage.members_kept,
                "members_in_window": None if coverage is None else coverage.members_in_window,
                "lowest_is_seed_bool": None if coverage is None else coverage.lowest_is_seed_bool,
                "automorphism_count": None if coverage is None else coverage.automorphism_count,
                "dedup_basis": None if coverage is None else coverage.dedup_basis,
                "pre_opt_window_kcal_mol": (
                    None if window is None else window.pre_opt_window_kcal_mol
                ),
                "pre_opt_window_basis_kcal_mol": (
                    None if window is None else window.pre_opt_window_basis_kcal_mol
                ),
                "pre_opt_window_margin_kcal_mol": (
                    None if window is None else window.pre_opt_window_margin_kcal_mol
                ),
                "sampling_level": None if window is None else window.sampling_level,
                "gated_level": None if window is None else window.gated_level,
            }
        )
    return rows


def summarize(pairs: Sequence[RunPair]) -> SummaryReport:
    """Summarize paired runs (R9), sorted so that the order of ``pairs`` never matters (M-4a).

    A candidate (``plan.candidate``) is ranked across all runs by ``ddG_dagger_kcal_mol``
    descending, then ``candidate_id``; ties on both fall to ``plan_sha256`` and the record file's
    digest, so the order is total. A run that scored no selectivity ranks last (R10, T11).

    Args:
        pairs: The paired runs; an empty sequence gives a report without runs.

    Returns:
        The report.
    """
    ordered = sorted(pairs, key=lambda p: (p.run.plan_sha256, p.run.eta_version, p.run_file_sha256))
    dumped = [p.run.model_dump(mode="json") for p in ordered]  # writes an infinite ratio as text
    candidate_rows: list[tuple[tuple[Any, ...], Row]] = []
    for pair, record in zip(ordered, dumped, strict=True):
        candidate = pair.plan.candidate
        if candidate is None:
            continue
        sel = record["selectivity"]
        value: float | None = None if sel is None else sel[RANKING_KEY]
        row: Row = {
            "rank": 0,
            "plan_sha256": pair.run.plan_sha256,
            "candidate_id": candidate.candidate_id,
            "ranking_value_kcal_mol": value,
            "status": candidate.status,
            **_sigma(None if sel is None else sel.get(SIGMA_COLUMN)),
        }
        key = (
            value is None,
            0.0 if value is None else -value,
            candidate.candidate_id,
            pair.run.plan_sha256,
            pair.run_file_sha256,
        )
        candidate_rows.append((key, row))
    candidate_rows.sort(key=lambda item: item[0])
    ranked: dict[str, list[Row]] = {}
    for rank, (key, row) in enumerate(candidate_rows, start=1):
        row["rank"] = rank
        ranked.setdefault(key[-1], []).append(row)
    runs = []
    for pair, record in zip(ordered, dumped, strict=True):
        sha = pair.run.plan_sha256
        runs.append(
            RunSummary(
                plan_sha256=sha,
                run_file_sha256=pair.run_file_sha256,
                nodes=_node_rows(sha, record, pair.plan),
                cycles=_cycle_rows(sha, record),
                selectivity=_selectivity_row(sha, record),
                topology=_topology_rows(sha, record),
                candidates=ranked.get(pair.run_file_sha256, []),
                samplers=_sampler_rows(pair.run),
                node_energies=_energy_rows(sha, record),
                identity=_identity_rows(sha, record),
                ensemble=_ensemble_rows(pair.run),
            )
        )
    columns = {table: list(names) for table, names in CSV_COLUMNS.items()}
    if any(run.node_energies for run in runs):
        columns[ENERGY_TABLE] = list(ENERGY_COLUMNS)
    if any(run.identity for run in runs):
        columns[IDENTITY_TABLE] = list(IDENTITY_COLUMNS)
    if any(run.ensemble for run in runs):
        columns[ENSEMBLE_TABLE] = list(ENSEMBLE_COLUMNS)
    for table in _FREE_ENERGY_TABLES:
        parts = [getattr(run, table) for run in runs]
        rows = [r for p in parts if p is not None for r in ([p] if isinstance(p, dict) else p)]
        if any(SIGMA_COLUMN in row for row in rows):
            columns[table].append(SIGMA_COLUMN)
    if any(CHARGE_COLUMNS[0] in row for run in runs for row in run.nodes):
        columns["nodes"].extend(CHARGE_COLUMNS)
    return SummaryReport(
        schema_version=SUMMARY_SCHEMA,
        eta_version=eta_rxncat.__version__,
        ranking_key=RANKING_KEY,
        ranking_direction=RANKING_DIRECTION,
        csv_columns=columns,
        references=[Reference(**ref) for ref in REFERENCES],
        runs=runs,
    )


def table_rows(report: SummaryReport, table: str) -> list[Row]:
    """The rows of one table over all runs: run order, except ``candidates``, which is by rank."""
    rows: list[Row] = []
    for run in report.runs:
        part = getattr(run, table)
        if part is None:
            continue
        rows.extend([part] if isinstance(part, dict) else part)
    if table == "candidates":
        rows.sort(key=lambda r: r["rank"])
    return rows


def summary_text(report: SummaryReport) -> str:
    """``summary.json``: sorted keys, indent 2, ASCII, one trailing newline (as ``report_text``).

    Raises:
        ValueError: A NaN or infinite float anywhere (an infinite ratio is already text).
    """
    payload = report.model_dump(mode="json")
    _check_floats(payload)
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n"


def _cell(value: Any) -> str:
    """One CSV cell: empty for ``None``, ``true``/``false``, floats by ``repr``, lists sorted."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("non-finite float in a CSV cell")
        return repr(value)
    if isinstance(value, list):
        return ";".join(sorted(_cell(item) for item in value))
    if isinstance(value, dict):
        return ";".join(f"{key}={_cell(value[key])}" for key in sorted(value))
    return str(value)


def csv_text(report: SummaryReport, table: str) -> str:
    """One table as CSV text: a header, then a row per record, LF line ends, fixed columns."""
    columns = report.csv_columns[table]
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    for row in table_rows(report, table):
        writer.writerow([_cell(row.get(c) if c in _OPTIONAL_CELLS else row[c]) for c in columns])
    return buffer.getvalue()


def write_summary(report: SummaryReport, out_dir: Path) -> list[Path]:
    """Write ``summary.json`` and the CSVs into ``out_dir`` (created if absent).

    Returns:
        The written paths: ``summary.json``, then ``nodes``, ``cycles``, ``selectivity``,
        ``topology``, ``candidates`` and ``samplers`` ``.csv``, then ``node_energies.csv``
        when the report has node energies.

    Raises:
        ValueError: A non-finite float (nothing is written then).
        OSError: A directory or file that cannot be written.
    """
    texts = {SUMMARY_FILE: summary_text(report)}
    tables = [
        *TABLES,
        *(t for t in (ENERGY_TABLE, IDENTITY_TABLE, ENSEMBLE_TABLE) if t in report.csv_columns),
    ]
    texts.update({f"{table}.csv": csv_text(report, table) for table in tables})
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, text in texts.items():
        path = out / name
        path.write_bytes(text.encode("utf-8"))
        paths.append(path)
    return paths


__all__ = [
    "CSV_COLUMNS",
    "ENERGY_COLUMNS",
    "ENERGY_TABLE",
    "ENSEMBLE_COLUMNS",
    "ENSEMBLE_TABLE",
    "RANKING_DIRECTION",
    "RANKING_KEY",
    "REFERENCES",
    "SUMMARY_SCHEMA",
    "RunPair",
    "RunSummary",
    "SummaryError",
    "SummaryReport",
    "csv_text",
    "load_pairs",
    "pair_runs",
    "plan_digest",
    "summarize",
    "summary_text",
    "table_rows",
    "write_summary",
]
