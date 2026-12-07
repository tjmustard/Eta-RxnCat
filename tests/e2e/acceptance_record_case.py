r"""Derive a case study's ACCEPTANCE_RESULT.json from its candidate files (v0.10.1, R19, H-5).

Usage::

    uv run --no-sync python tests/e2e/acceptance_record_case.py --case <id> --version <v> \
        <candidates_root> <out.json>

Family-specific facts come from the case manifest alone. Below ``<candidates_root>``
(``tests/candidate_outputs/v<v>``) it reads, for each plan of the case, the directory
``<case>.<engine>/``: ``scheduler_run.json``, ``summary/summary.json`` (and its CSVs),
``case_comparison.json`` and ``comparison.csv``; the walls are ``tutorial_blocks.json`` plus
``junit.xml`` for the tutorial plan and ``walls.json`` for a harness plan. A tutorial plan's
comparison reads its own summary; a harness plan's comparison reads both its own and the
tutorial's, so the tutorial plan's gated rows are filled in it. ``review/`` is the bundle.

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


def comparison_rows(
    files: Candidates, key: str, spec: CaseSpec, case_sha256: str, summaries: Sequence[str]
) -> dict[str, dict[str, Any]]:
    """One ``case_comparison.json``, checked against the manifest and the summaries it names.

    Raises:
        RecordError: Another case or other summaries, a row absent or unknown, a verdict outside
            the four, any ``fail``, or a gated row that is not ``pass``.
    """
    report = files.json(f"{key}/case_comparison.json")
    files.bytes(f"{key}/comparison.csv")
    if report["case_id"] != spec.case_id or report["case_sha256"] != case_sha256:
        raise RecordError(f"{key}: the comparison is of another case manifest")
    expected = sorted(files.sha256(f"{name}/summary/summary.json") for name in summaries)
    if sorted(report["summary_sha256s"]) != expected:
        raise RecordError(f"{key}: the comparison did not read the summaries of {list(summaries)}")
    rows = {row["id"]: row for row in report["rows"]}
    unrun = unrun_plan_ids(spec)  # v0.10.4: a superseded or ensemble plan's rows are not run
    gated = {c.id: c.gate is not None for c in spec.comparisons if c.plan not in unrun}
    if len(rows) != len(report["rows"]) or set(rows) != set(gated):
        raise RecordError(f"{key}: comparison rows differ: {sorted(set(rows) ^ set(gated))}")
    for row_id, row in sorted(rows.items()):
        verdict = row["verdict"]
        if verdict not in VERDICTS:
            raise RecordError(f"{key}: row {row_id} has verdict {verdict!r}")
        if verdict == "fail" or (gated[row_id] and verdict != "pass"):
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
    files: Candidates, case_id: str, rows: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    """The review bundle: manifest verified, nothing unlisted, the case section as compared.

    Raises:
        RecordError: A listed file missing or different, an unlisted file, or a run data whose
            case section is not the tutorial plan's comparison.
    """
    relative = f"{REVIEW}/MANIFEST.sha256"
    manifest = files.bytes(relative)
    listed: dict[str, str] = {}
    for line in manifest.decode("utf-8").splitlines():
        digest, _, name = line.partition("  ")
        listed[name] = digest
    review = files.root / REVIEW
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
    case = files.json(f"{REVIEW}/run_data.json").get("case")
    if not case or case["case_id"] != case_id:
        raise RecordError("the bundle has no case section of this case")
    shown = {row["id"]: row for row in case["rows"]}
    if set(shown) != set(rows) or not all(_same_row(shown[k], rows[k]) for k in rows):
        raise RecordError("the bundle's case rows are not the tutorial plan's comparison")
    return {
        "path": files.name(f"{REVIEW}/"),
        "root_manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "files_listed": len(listed),
        "source": files.name(relative),
    }


def build_record(root: Path, case_id: str, version: str, cases: Path = CASES) -> dict[str, Any]:
    """The whole record of one case from its candidate root.

    Raises:
        RecordError: A missing, failing or disagreeing input.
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
        tutorial_key = f"{case_id}.{tutorial.engine}"
        engines: dict[str, Any] = {}
        records: dict[str, Any] = {}
        comparisons: dict[str, dict[str, dict[str, Any]]] = {}
        run_plans = [p for p in spec.plans if p.id not in unrun_plan_ids(spec)]
        for plan in sorted(run_plans, key=lambda p: p.role != "tutorial"):
            key = f"{case_id}.{plan.engine}"
            if key in records:
                raise RecordError(f"two plans of the case use the engine {plan.engine}")
            is_tutorial = plan.id == tutorial.id
            records[key], block = run_block(files, key, digests[plan.id])
            walls = tutorial_walls(files, key) if is_tutorial else harness_walls(files, key)
            summaries = [key] if is_tutorial else [tutorial_key, key]
            comparisons[key] = comparison_rows(files, key, spec, case_sha256, summaries)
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
            "bundle": bundle_block(files, case_id, shown),
        }
    except CaseError as exc:
        raise RecordError(f"the case cannot be loaded: {exc.code}") from exc
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise RecordError(f"a candidate file lacks {exc}") from exc
    record["inputs"] = dict(sorted(files.inputs.items()))
    return record


def main(argv: list[str]) -> int:
    """Write the record; return 0, or 1 on a refusal (argparse exits 2 on a usage error)."""
    parser = argparse.ArgumentParser(prog="acceptance_record_case.py")
    parser.add_argument("--case", required=True, help="the case id")
    parser.add_argument("--version", required=True, help="the release, without a leading v")
    parser.add_argument("candidates_root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    try:
        record = build_record(args.candidates_root, args.case, args.version)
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
