r"""Derive a case study's ACCEPTANCE_RESULT.json from its candidate files (v0.10.1, R19, H-5).

Usage::

    uv run --no-sync python tests/e2e/acceptance_record_case.py --case <id> --version <v> \
        <candidates_root> <out.json>

Family-specific facts come from the case manifest alone. Below ``<candidates_root>``
(``tests/candidate_outputs/v<v>``) it reads, for each plan of the case, the directory
``<case>.<plan id>/`` (v0.10.4; every plan shipped before has id == engine, so older trees read
unchanged): ``scheduler_run.json``, ``summary/summary.json`` (and its CSVs),
``case_comparison.json`` and ``comparison.csv``; ``--plans <id>[,<id>...]`` records only those
plans (the others are listed as ``plans_not_run``) and ``--bundle-plan <id>`` reads the bundle at
``<case>.<id>/review/``; a selected ensemble plan is recorded in its own ``ensemble`` block, where
a ``fail`` row is recorded and a ``missing`` row is refused (Q-I6 A); the walls are
``tutorial_blocks.json`` plus ``junit.xml`` for the tutorial plan and ``walls.json`` for a
harness plan. A tutorial plan's comparison reads its own summary; a harness plan's comparison
reads both its own and the tutorial's, so the tutorial plan's gated rows are filled in it.
``review/`` is the bundle. ``--rederived-from <committed root>`` (R20c) checks that each plan's
summary.json is the committed one and adds ``comparison_rederived``; without it the record is
unchanged.

It fails closed (``RecordError``, nothing written): a missing file, a gated row that is not
``pass``, any ``fail``, an unknown verdict, a command without a wall, a comparison row that is
absent, a record that does not match the summary, plan or manifest beside it, or a bundle that does
not verify against its manifest.

The case of v0.10.1 is Falcone and Grayson, Org. Biomol. Chem. 2021, 19, 3656, DOI
10.1039/d0ob02458a. Every free energy, and so every dG-dagger and ddG-dagger, is quasi-RRHO:
Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import argparse
import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import acceptance_record_v080 as v080
from acceptance_record_v080 import RecordError, stall_block

from eta_rxncat.casestudy import CaseError, CaseSpec, load_case
from eta_rxncat.casestudy.check import load_plan
from eta_rxncat.casestudy.models import CasePlan
from eta_rxncat.orchestrator.reporting import plan_digest

CASES = Path(__file__).resolve().parent / "data" / "cases"
VERDICTS = ("pass", "fail", "reported", "missing")
HARNESS_LABELS = ("run", "summary", "compare")
"""The commands of a harness plan, each with a wall in ``walls.json``."""
REVIEW = "review"
RUN_DATA_ROUNDING_KCAL_MOL = 5e-4
"""Half the last place of the run data's three decimals."""

CITATIONS = {
    "free_energies_quasi_rrho": v080.CITATIONS["free_energies_quasi_rrho"],
    "uma": v080.CITATIONS["uma"],
    "omol25": "Levine et al., The Open Molecules 2025 (OMol25) Dataset, arXiv:2505.08762 "
    "(preprint)",
    "gfn2_xtb": v080.CITATIONS["gfn2_xtb"],
    "alpb": "Ehlert, Stahn, Spicher, Grimme, J. Chem. Theory Comput. 2021, 17, 4250, DOI "
    "10.1021/acs.jctc.1c00471",
}
"""The method papers; the case's own papers are read from its manifest."""


class Candidates(v080.Candidates):
    """The candidate files of one release, named by its candidate path."""

    def __init__(self, root: Path, version: str) -> None:
        """Hold no file yet."""
        super().__init__(root)
        self.prefix = f"tests/candidate_outputs/v{version}"

    def name(self, relative: str) -> str:
        """How the record names a source file."""
        return f"{self.prefix}/{relative}"

    def sha256(self, relative: str) -> str:
        """The file's sha256 (the file is then one of the record's inputs)."""
        return hashlib.sha256(self.bytes(relative)).hexdigest()


def _wall(what: str, value: object) -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
        raise RecordError(f"{what} has no wall")
    return round(float(value), 1)


def tutorial_walls(files: Candidates, key: str) -> list[dict[str, Any]]:
    """The tutorial blocks, each exit 0 with a wall."""
    blocks = files.json(f"{key}/tutorial_blocks.json")
    if not blocks:
        raise RecordError(f"{key}: no tutorial block")
    walls = []
    for number, block in enumerate(blocks, start=1):
        label = f"block_{number}"
        if block.get("returncode") != 0:
            raise RecordError(f"{key}: {label} exited {block.get('returncode')!r}")
        walls.append({"label": label, "wall_time_s": _wall(f"{key}: {label}", block.get("wall_s"))})
    return walls


def harness_walls(files: Candidates, key: str) -> list[dict[str, Any]]:
    """The harness plan's commands, each exit 0 with a wall."""
    commands = files.json(f"{key}/walls.json").get("commands") or []
    by_label = {c.get("label"): c for c in commands}
    absent = [label for label in HARNESS_LABELS if label not in by_label]
    if absent:
        raise RecordError(f"{key}: commands without a wall: {absent}")
    walls = []
    for command in commands:
        label = command.get("label")
        if command.get("returncode") != 0:
            raise RecordError(f"{key}: command {label!r} exited {command.get('returncode')!r}")
        wall = _wall(f"{key}: command {label!r}", command.get("wall_time_s"))
        walls.append({"label": label, "wall_time_s": wall})
    return walls


def junit_block(files: Candidates, key: str, case_id: str) -> dict[str, Any]:
    """The E2E junit report: the case's test ran; no failure, error or skip."""
    try:
        root = ET.fromstring(files.bytes(f"{key}/junit.xml"))
    except ET.ParseError as exc:
        raise RecordError(f"{key}: junit.xml is not XML") from exc
    tests = list(root.iter("testcase"))
    if not any(case_id in (test.get("name") or "") for test in tests):
        raise RecordError(f"{key}: junit holds no test of {case_id}")
    bad = sorted(
        {child.tag for test in tests for child in test if child.tag in ("failure", "error")}
    )
    skipped = sum(1 for test in tests if test.find("skipped") is not None)
    if bad or skipped:
        raise RecordError(f"{key}: junit has {bad or 'no failures'} and {skipped} skips")
    return {"tests": len(tests), "skips": skipped, "source": files.name(f"{key}/junit.xml")}


def unrun_plan_ids(spec: CaseSpec) -> set[str]:
    """The case plans no E2E runs: ``superseded``, ``gate_rerun`` and ``ensemble`` (v0.10.4)."""
    return {p.id for p in spec.plans if p.role in ("superseded", "gate_rerun", "ensemble")}


def ignored_rows(spec: CaseSpec, ensemble: str | None) -> set[str]:
    """The comparison ids of the un-run plans other than ``ensemble`` (v0.10.4, R20a, R20c).

    A ``superseded``, ``gate_rerun`` or ``ensemble`` plan that is not the selected ensemble plan
    has no run in the candidates, so ``case compare`` lists its rows ``missing`` and the record
    skips them rather than refusing.
    """
    unrun = unrun_plan_ids(spec) - {ensemble}
    return {c.id for c in spec.comparisons if c.plan in unrun}


def comparison_rows(
    files: Candidates,
    key: str,
    spec: CaseSpec,
    case_sha256: str,
    summaries: Sequence[str],
    ensemble: str | None = None,
) -> dict[str, dict[str, Any]]:
    """One ``case_comparison.json``, checked against the manifest and the summaries it names.

    With ``ensemble`` (an ensemble plan's id, v0.10.4 R20a) the file may also hold the rows of the
    plans that are run; only the ensemble plan's own rows are judged, and a ``fail`` among them is
    recorded, never refused (Q-I6 A): ``missing`` and an unknown verdict still are.

    Raises:
        RecordError: Another case or other summaries, a row absent or unknown, a verdict outside
            the four, any ``fail`` (not for an ensemble plan's rows), or a gated row that is not
            ``pass`` (an ensemble plan's rows: ``missing``).
    """
    report = files.json(f"{key}/case_comparison.json")
    files.bytes(f"{key}/comparison.csv")
    if report["case_id"] != spec.case_id or report["case_sha256"] != case_sha256:
        raise RecordError(f"{key}: the comparison is of another case manifest")
    expected = sorted(files.sha256(f"{name}/summary/summary.json") for name in summaries)
    if sorted(report["summary_sha256s"]) != expected:
        raise RecordError(f"{key}: the comparison did not read the summaries of {list(summaries)}")
    rows = {row["id"]: row for row in report["rows"]}
    duplicated = len(rows) != len(report["rows"])
    # v0.10.4 (R20a): the rows of an ensemble plan that is not this record's are left out; ``case
    # compare`` lists them ``missing`` for a plan no tutorial or harness run covers
    ignored = ignored_rows(spec, ensemble)
    rows = {i: row for i, row in rows.items() if i not in ignored}
    unrun = unrun_plan_ids(spec)  # v0.10.4: a superseded or ensemble plan's rows are not run
    gated = {c.id: c.gate is not None for c in spec.comparisons if c.plan not in unrun}
    own = {c.id for c in spec.comparisons if ensemble is not None and c.plan == ensemble}
    wanted = gated.keys() | own
    if duplicated or not own <= set(rows) or not set(rows) <= wanted:
        raise RecordError(f"{key}: comparison rows differ: {sorted(set(rows) ^ set(wanted))}")
    if ensemble is None and set(rows) != set(gated):
        raise RecordError(f"{key}: comparison rows differ: {sorted(set(rows) ^ set(gated))}")
    for row_id, row in sorted(rows.items()):
        verdict = row["verdict"]
        if verdict not in VERDICTS:
            raise RecordError(f"{key}: row {row_id} has verdict {verdict!r}")
        if row_id in own:
            if verdict == "missing":  # an ensemble row must have a value; a fail is recorded
                raise RecordError(f"{key}: row {row_id} is {verdict} [{row.get('code')}]")
        elif ensemble is not None:
            continue  # another plan's row in an ensemble comparison: not this record's to judge
        elif verdict == "fail" or (gated[row_id] and verdict != "pass"):
            raise RecordError(f"{key}: row {row_id} is {verdict} [{row.get('code')}]")
    return rows


def run_block(files: Candidates, key: str, digest: str) -> tuple[Any, dict[str, Any]]:
    """The plan's run and its summary, which must be of that plan and of that record."""
    record = files.run(key)
    if record.plan_sha256 != digest:
        raise RecordError(f"{key}: the run is not of the case's plan")
    summary = files.json(f"{key}/summary/summary.json")
    csvs = sorted(p.name for p in (files.root / key / "summary").glob("*.csv"))
    if not csvs:
        raise RecordError(f"{key}: the summary holds no CSV")
    for name in csvs:
        files.bytes(f"{key}/summary/{name}")
    of_run = [r for r in summary["runs"] if r["plan_sha256"] == digest]
    run_sha256 = files.sha256(f"{key}/scheduler_run.json")
    if len(of_run) != 1 or of_run[0]["run_file_sha256"] != run_sha256:
        raise RecordError(f"{key}: the summary is not of this scheduler_run.json")
    block = {
        "plan_sha256": digest,
        "eta_version": record.eta_version,
        "nodes": {
            node_id: {"status": node.status, "reason_code": node.reason_code}
            for node_id, node in sorted(record.nodes.items())
        },
        "source": files.name(f"{key}/scheduler_run.json"),
    }
    return record, block


def _same_row(shown: dict[str, Any], row: dict[str, Any]) -> bool:
    """The same verdict and value; the run data rounds its floats to three decimals."""
    ours, theirs = row["eta_value_kcal_mol"], shown["eta_value_kcal_mol"]
    if ours is None or theirs is None:
        values_agree = ours is theirs
    else:
        values_agree = math.isclose(theirs, ours, rel_tol=0.0, abs_tol=RUN_DATA_ROUNDING_KCAL_MOL)
    return bool(shown["verdict"] == row["verdict"] and values_agree)


def bundle_block(
    files: Candidates,
    case_id: str,
    rows: dict[str, dict[str, Any]],
    review_dir: str = REVIEW,
    ignored: set[str] = frozenset(),  # type: ignore[assignment]
) -> dict[str, Any]:
    """The review bundle: manifest verified, nothing unlisted, the case section as compared.

    ``review_dir`` is the bundle's directory below the candidate root: ``review`` (one bundle for
    the case) or ``<case>.<plan id>/review`` (``--bundle-plan``, v0.10.4 R20a).

    Raises:
        RecordError: A listed file missing or different, an unlisted file, or a run data whose
            case section is not the tutorial plan's comparison.
    """
    relative = f"{review_dir}/MANIFEST.sha256"
    manifest = files.bytes(relative)
    listed: dict[str, str] = {}
    for line in manifest.decode("utf-8").splitlines():
        digest, _, name = line.partition("  ")
        listed[name] = digest
    review = files.root / review_dir
    present = {
        p.relative_to(review).as_posix()
        for p in review.rglob("*")
        if p.is_file() and p.name != "MANIFEST.sha256"
    }
    if present - set(listed):
        raise RecordError(f"bundle files not in the manifest: {sorted(present - set(listed))}")
    for name, digest in listed.items():
        if name not in present:
            raise RecordError(f"bundle file {name} is missing")
        if hashlib.sha256((review / name).read_bytes()).hexdigest() != digest:
            raise RecordError(f"bundle file {name} differs from the manifest")
    absent = [name for name in ("index.html", "run_data.json") if name not in listed]
    if absent:
        raise RecordError(f"the bundle lacks {absent}")
    case = files.json(f"{review_dir}/run_data.json").get("case")
    if not case or case["case_id"] != case_id:
        raise RecordError("the bundle has no case section of this case")
    shown = {row["id"]: row for row in case["rows"] if row["id"] not in ignored}
    if set(shown) != set(rows) or not all(_same_row(shown[k], rows[k]) for k in rows):
        raise RecordError("the bundle's case rows are not the tutorial plan's comparison")
    return {
        "path": files.name(f"{review_dir}/"),
        "root_manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "files_listed": len(listed),
        "source": files.name(relative),
    }


def select_plans(spec: CaseSpec, plans: Sequence[str] | None) -> list[CasePlan]:
    """The plans the record covers, the tutorial first (v0.10.4, R20a).

    Without ``plans`` it is every plan outside ``unrun_plan_ids``. With it, exactly those ids.

    Raises:
        RecordError: An unknown or repeated id, a ``superseded`` or ``gate_rerun`` plan (evidence,
            not acceptance), a harness plan without the tutorial (its comparison reads the
            tutorial's summary), or a non-ensemble plan on another selected plan's engine.
    """
    if plans is None:
        chosen = [p for p in spec.plans if p.id not in unrun_plan_ids(spec)]
    else:
        by_id = {p.id: p for p in spec.plans}
        if not plans or len(set(plans)) != len(plans):
            raise RecordError(f"the plan selection {list(plans)} is empty or repeats a plan")
        if unknown := [i for i in plans if i not in by_id]:
            raise RecordError(f"unknown plans {unknown}")
        chosen = [by_id[i] for i in plans]
        if evidence := [p.id for p in chosen if p.role in ("superseded", "gate_rerun")]:
            raise RecordError(f"plans {evidence} are evidence, not acceptance")
        if any(p.role == "harness" for p in chosen) and not any(
            p.role == "tutorial" for p in chosen
        ):
            raise RecordError("a harness plan is selected without the tutorial plan")
    chosen = sorted(chosen, key=lambda p: p.role != "tutorial")
    engines = [p.engine for p in chosen if p.role != "ensemble"]
    if len(set(engines)) != len(engines):
        raise RecordError(
            f"two plans of the case use the engine {Counter(engines).most_common(1)[0][0]}"
        )
    return chosen


def build_record(
    root: Path,
    case_id: str,
    version: str,
    cases: Path = CASES,
    *,
    plans: Sequence[str] | None = None,
    bundle_plan: str | None = None,
    rederived_from: Path | None = None,
) -> dict[str, Any]:
    """The whole record of one case from its candidate root.

    Each plan's files are in ``<case>.<plan id>/`` (equal to ``<case>.<engine>`` for every plan
    shipped before v0.10.4). ``plans`` limits the record to those plan ids, in that order with the
    tutorial first, and adds ``plans_not_run``; an ensemble plan is recorded in ``ensemble`` only
    when selected. ``bundle_plan`` reads the bundle at ``<case>.<id>/review/`` against that plan's
    comparison rows instead of ``review/`` against the tutorial's.

    ``rederived_from`` (v0.10.4, R20c) is a committed candidates root whose comparisons the
    current ones re-derive after a manifest change: each plan's current ``summary.json`` must be
    byte-equal (sha256) to the committed one, and the record gains ``comparison_rederived``.

    Raises:
        RecordError: A missing, failing or disagreeing input, or a plan selection that is refused.
    """
    files = Candidates(root, version)
    case_path = cases / case_id / "case.yaml"
    try:
        spec = load_case(case_path)
        if spec.case_id != case_id:
            raise RecordError(f"the manifest of {case_id} names {spec.case_id}")
        case_sha256 = hashlib.sha256(case_path.read_bytes()).hexdigest()
        digests = {p.id: plan_digest(load_plan(case_path.parent, p)) for p in spec.plans}
        (tutorial,) = [p for p in spec.plans if p.role == "tutorial"]
        engines: dict[str, Any] = {}
        ensembles: dict[str, Any] = {}
        summary_names: dict[str, list[str]] = {}
        records: dict[str, Any] = {}
        comparisons: dict[str, dict[str, dict[str, Any]]] = {}
        every_rows: dict[str, dict[str, dict[str, Any]]] = {}
        selected = select_plans(spec, plans)
        tutorial_key = f"{case_id}.{tutorial.id}"
        for plan in selected:
            key = f"{case_id}.{plan.id}"
            is_tutorial = plan.id == tutorial.id
            records[key], block = run_block(files, key, digests[plan.id])
            if plan.role == "ensemble":
                summary_names[key] = [key]
                every_rows[key] = comparison_rows(
                    files, key, spec, case_sha256, [key], ensemble=plan.id
                )
                own = {c.id for c in spec.comparisons if c.plan == plan.id}
                shown_own = {row_id: every_rows[key][row_id] for row_id in sorted(own)}
                counts = Counter(row["verdict"] for row in shown_own.values())
                ensembles[plan.id] = block | {
                    "rows_by_verdict": {v: counts[v] for v in VERDICTS},
                    "rows": shown_own,
                }
                continue
            walls = tutorial_walls(files, key) if is_tutorial else harness_walls(files, key)
            summaries = [key] if is_tutorial else [tutorial_key, key]
            summary_names[key] = summaries
            comparisons[key] = every_rows[key] = comparison_rows(
                files, key, spec, case_sha256, summaries
            )
            counts = Counter(row["verdict"] for row in comparisons[key].values())
            block |= {
                "rows_by_verdict": {v: counts[v] for v in VERDICTS},
                "rows": comparisons[key],
                "walls": {
                    "commands": walls,
                    "total_wall_s": round(sum(w["wall_time_s"] for w in walls), 1),
                },
            }
            if is_tutorial:
                block["junit"] = junit_block(files, key, case_id)
            engines[plan.engine] = block
        if tutorial_key in comparisons:  # these two checks need the tutorial's own rows
            shown = comparisons[tutorial_key]
            if not any(row["verdict"] == "pass" for row in shown.values()):
                raise RecordError("no row passed")
            for key, rows in comparisons.items():
                differing = sorted(
                    row_id
                    for row_id, row in shown.items()
                    if row["eta_value_kcal_mol"] is not None
                    and rows[row_id]["eta_value_kcal_mol"] != row["eta_value_kcal_mol"]
                )
                if differing:
                    raise RecordError(f"{key}: rows differ from the tutorial's: {differing}")
        if bundle_plan is None:
            if tutorial_key not in comparisons:
                raise RecordError(
                    "no tutorial plan is selected: name the bundle with --bundle-plan"
                )
            bundle = bundle_block(
                files, case_id, comparisons[tutorial_key], ignored=ignored_rows(spec, None)
            )
        else:
            bundle_key = f"{case_id}.{bundle_plan}"
            if bundle_key not in every_rows:
                raise RecordError(f"the bundle plan {bundle_plan!r} is not a selected plan")
            bundle = bundle_block(
                files,
                case_id,
                every_rows[bundle_key],
                f"{bundle_key}/{REVIEW}",
                ignored_rows(spec, bundle_plan),
            )
        record: dict[str, Any] = {
            "version": version,
            "derived_by": "tests/e2e/acceptance_record_case.py",
            "case_id": case_id,
            "case_sha256": case_sha256,
            "citations": {c.key: f"{c.text} DOI {c.doi}" for c in spec.citations} | CITATIONS,
            "gates": {
                c.id: c.gate.model_dump(mode="json") for c in spec.comparisons if c.gate is not None
            },
            "unconfirmed_literature_ids": sorted(
                r.id for r in spec.literature if r.confirmation.status != "confirmed"
            ),
            "engines": engines,
            "stalls": stall_block(records),
            "bundle": bundle,
        }
        if ensembles:
            record["ensemble"] = ensembles
        if rederived_from is not None:
            record["comparison_rederived"] = rederived_block(
                files, rederived_from, summary_names, case_sha256
            )
        if plans is not None:
            record["plans_not_run"] = [p.id for p in spec.plans if p not in selected]
    except CaseError as exc:
        raise RecordError(f"the case cannot be loaded: {exc.code}") from exc
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise RecordError(f"a candidate file lacks {exc}") from exc
    record["inputs"] = dict(sorted(files.inputs.items()))
    return record


REDERIVED_REASON = (
    "the case manifest changed after the committed comparison; the comparison was derived again "
    "from the same summary.json"
)


def rederived_block(
    files: Candidates,
    committed: Path,
    summary_names: dict[str, list[str]],
    case_sha256: str,
) -> dict[str, Any]:
    """What each plan's comparison was re-derived from (v0.10.4, R20c).

    Raises:
        RecordError: A committed file is absent, or a current ``summary.json`` is not the
            committed one (the re-compare read other summaries).
    """
    block: dict[str, Any] = {}
    for key, names in sorted(summary_names.items()):
        try:
            report_bytes = (committed / key / "case_comparison.json").read_bytes()
            old = [(committed / n / "summary" / "summary.json").read_bytes() for n in names]
        except OSError as exc:
            raise RecordError(f"{key}: the committed candidates lack {exc.filename}") from exc
        old_hashes = [hashlib.sha256(b).hexdigest() for b in old]
        new_hashes = [files.sha256(f"{n}/summary/summary.json") for n in names]
        if old_hashes != new_hashes:
            raise RecordError(f"{key}: the re-compare read other summaries than the committed ones")
        block[key] = {
            "committed_case_comparison_sha256": hashlib.sha256(report_bytes).hexdigest(),
            "committed_case_sha256": json.loads(report_bytes)["case_sha256"],
            "summary_sha256s": new_hashes,
            "case_sha256": case_sha256,
            "reason": REDERIVED_REASON,
        }
    return block


def main(argv: list[str]) -> int:
    """Write the record; return 0, or 1 on a refusal (argparse exits 2 on a usage error)."""
    parser = argparse.ArgumentParser(prog="acceptance_record_case.py")
    parser.add_argument("--case", required=True, help="the case id")
    parser.add_argument("--version", required=True, help="the release, without a leading v")
    parser.add_argument(
        "--plans", help="comma-separated plan ids to record (default: every plan that is run)"
    )
    parser.add_argument(
        "--bundle-plan", help="read the bundle at <case>.<id>/review/ against that plan's rows"
    )
    parser.add_argument(
        "--rederived-from",
        type=Path,
        help="a committed candidates root: check the same summaries and record the re-derivation",
    )
    parser.add_argument("candidates_root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    try:
        plans = None if args.plans is None else args.plans.split(",")
        record = build_record(
            args.candidates_root,
            args.case,
            args.version,
            plans=plans,
            bundle_plan=args.bundle_plan,
            rederived_from=args.rederived_from,
        )
    except RecordError as exc:
        print(f"error: RecordError: {exc}", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {args.out.name}; stall_count {record['stalls']['stall_count']}")
    return 0


__all__ = ["RecordError", "build_record", "main"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
