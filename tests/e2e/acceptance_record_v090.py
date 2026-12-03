r"""Derive docs/prd/v0.9.0/ACCEPTANCE_RESULT.json from the v0.9.0 candidate files (slice 06).

Usage::

    uv run python tests/e2e/acceptance_record_v090.py <candidates_root> <out.json>
    uv run python tests/e2e/acceptance_record_v090.py verdict <record.json> <evidence_dir>

The second form adds the ``verdict`` block (tool checks, suite counts, skips, the run sha) from the
evidence of the verdict runs, which hold the default suite in both numpy forks
(``default_noextras``); it fails closed and writes nothing on a refusal.

``<candidates_root>`` is ``tests/candidate_outputs/v0.9.0``: ten ``<tier>.<engine>/`` directories
(the five-tier harness layout) and the ``review/`` bundle. Every value is read from a file below it
and each block names its source files; ``inputs`` holds their sha256. Nothing is typed by hand. It
fails closed (``RecordError``): a missing file, a gated row that is ``fail``, a row that is not one
of the four statuses, a command with no wall, or a bundle whose manifest does not verify. Row
outcomes follow ADR-0047: a GFN2 window miss on a UMA-scoped row is ``reported``, and a row that
cannot be computed is ``not_computable``, never a pass. Stalls are counted from every run record
(mission R57), not left to a gate.

Structures, windows and reference barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013,
135, 15642, DOI 10.1021/ja408437u; Tier 5: Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI
10.1021/ja0464746. Every free energy, and so every dG-dagger and ddG-dagger, is quasi-RRHO: Grimme,
Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import acceptance_record_v080 as v080
from acceptance_record_v080 import (
    CHECKS,
    STALL_CODES,
    SUITES,
    RecordError,
    run_stalls,
    stall_block,
    verdict_block,
)

CANDIDATE_PATH = "tests/candidate_outputs/v0.9.0"
"""How a source file is named in the record: this prefix and its path below the root."""

TIERS = ("t1", "t2", "t3", "t4", "t5")
ENGINES = ("gfn2", "uma")
STATUSES = ("pass", "fail", "reported", "not_computable")
REVIEW = "review"
"""The bundle's directory below the candidate root."""

CITATIONS = {
    "reference_structures_window_barriers": v080.CITATIONS["reference_structures_window_barriers"],
    "tier5_cycle": "Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI 10.1021/ja0464746",
    "free_energies_quasi_rrho": v080.CITATIONS["free_energies_quasi_rrho"],
    "gfn2_xtb": v080.CITATIONS["gfn2_xtb"],
    "uma": v080.CITATIONS["uma"],
}
"""The papers behind the numbers the record shows."""


class Candidates(v080.Candidates):
    """The v0.9.0 candidate files below one root (the v0.8.0 reader, named for this release)."""

    def name(self, relative: str) -> str:
        """How the record names a source file."""
        return f"{CANDIDATE_PATH}/{relative}"


def _walls(files: Candidates, key: str) -> dict[str, Any]:
    """One tier x engine's walls, every command with a wall; fails closed."""
    walls = files.json(f"{key}/walls.json")
    commands = walls.get("commands")
    if not commands:
        raise RecordError(f"{key}: no commands in walls.json")
    for command in commands:
        wall = command.get("wall_time_s")
        if not isinstance(wall, (int, float)) or wall <= 0:
            raise RecordError(f"{key}: command {command.get('label')!r} has no wall")
    return {
        "commands": [
            {"label": c["label"], "wall_time_s": round(c["wall_time_s"], 1)} for c in commands
        ],
        "total_wall_s": round(sum(c["wall_time_s"] for c in commands), 1),
        "source": files.name(f"{key}/walls.json"),
    }


def _run_labels(files: Candidates, key: str) -> list[str]:
    base = files.root / key / "runs"
    if not base.is_dir():
        raise RecordError(f"{key}: no runs directory")
    return sorted(p.name for p in base.iterdir() if p.is_dir())


def tier_block(files: Candidates, tier: str, engine: str) -> dict[str, Any]:
    """One tier x engine: its rows by status, the rows themselves, walls and stalls.

    Raises:
        RecordError: A missing file, an unknown status, a failed row, or no pass at all.
    """
    key = f"{tier}.{engine}"
    rows = files.json(f"{key}/assertions.json")
    if not isinstance(rows, list) or not rows:
        raise RecordError(f"{key}: no assertion rows")
    counts: Counter[str] = Counter()
    for row in rows:
        status = row.get("status")
        if status not in STATUSES:
            raise RecordError(f"{key}: row {row.get('id')!r} has status {status!r}")
        counts[status] += 1
        if row.get("engine") != engine:
            raise RecordError(f"{key}: row {row.get('id')!r} is for engine {row.get('engine')!r}")
    failed = sorted(r["id"] for r in rows if r["status"] == "fail")
    if failed:
        raise RecordError(f"{key}: rows failed: {failed}")
    if not counts["pass"]:
        raise RecordError(f"{key}: no row passed")
    files.json(f"{key}/summary/summary.json")
    runs = {label: files.run(f"{key}/runs/{label}") for label in _run_labels(files, key)}
    stalls = stall_block(runs)
    return {
        "status": "pass",
        "rows_by_status": {s: counts[s] for s in STATUSES},
        "rows": {
            r["id"]: {
                "status": r["status"],
                "value": r.get("value"),
                "unit": r.get("unit"),
                "kind": r.get("kind"),
                "note": r.get("note", ""),
            }
            for r in rows
        },
        "walls": _walls(files, key),
        "stalls": stalls,
        "source": files.name(f"{key}/assertions.json"),
    }


def bundle_block(files: Candidates) -> dict[str, Any]:
    """The committed bundle: its root manifest's sha256, every listed file verified.

    Raises:
        RecordError: No bundle, a listed file that differs, or a run without a sub-bundle.
    """
    relative = f"{REVIEW}/MANIFEST.sha256"
    manifest = files.bytes(relative)
    lines = manifest.decode("utf-8").splitlines()
    listed = {name: digest for digest, name in (line.split("  ", 1) for line in lines)}
    total = len(manifest)
    for name, digest in listed.items():
        path = files.root / REVIEW / name
        if not path.is_file():
            raise RecordError(f"bundle file {name} is missing")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RecordError(f"bundle file {name} differs from the manifest")
        total += len(raw)
    expected = [
        f"{tier}.{engine}__{label}"
        for tier in TIERS
        for engine in ENGINES
        for label in _run_labels(files, f"{tier}.{engine}")
    ]
    missing = [name for name in expected if f"{name}/run_data.json" not in listed]
    if missing:
        raise RecordError(f"runs not in the bundle: {missing}")
    return {
        "path": f"{CANDIDATE_PATH}/{REVIEW}/",
        "root_manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "files_listed": len(listed),
        "sub_bundles": len(expected),
        "total_bytes": total,
        "source": files.name(relative),
    }


def build_record(root: Path) -> dict[str, Any]:
    """The whole record from the candidate root.

    Raises:
        RecordError: A missing, failing or disagreeing input.
    """
    files = Candidates(root)
    try:
        tiers = {
            f"{tier}.{engine}": tier_block(files, tier, engine)
            for tier in TIERS
            for engine in ENGINES
        }
        by_run = {
            f"{key}/{label}": files.run(f"{key}/runs/{label}")
            for key in tiers
            for label in _run_labels(files, key)
        }
        record: dict[str, Any] = {
            "version": "0.9.0",
            "derived_by": "tests/e2e/acceptance_record_v090.py",
            "citations": CITATIONS,
            "tiers": tiers,
            "totals": {
                "rows": {s: sum(t["rows_by_status"][s] for t in tiers.values()) for s in STATUSES},
                "tier_engine_runs": len(tiers),
                "total_wall_s": round(sum(t["walls"]["total_wall_s"] for t in tiers.values()), 1),
            },
            "stalls": {
                **stall_block(by_run),
                "stall_codes": list(STALL_CODES),
                "sources": [
                    files.name(f"{key}/runs/{label}/scheduler_run.json")
                    for key, label in (name.split("/", 1) for name in sorted(by_run))
                ],
            },
            "bundle": bundle_block(files),
        }
    except (KeyError, TypeError, IndexError) as exc:
        raise RecordError(f"a candidate file lacks {exc}") from exc
    record["inputs"] = dict(sorted(files.inputs.items()))
    return record


NOEXTRAS_SUITE = "default_noextras"
"""The default suite run in the second ``uv.lock`` numpy fork (no extras, slice 11 R34)."""


def two_fork_verdict_block(evidence: Path) -> dict[str, Any]:
    """The v0.8.0 verdict block plus the no-extras default suite; fails closed like the rest.

    Raises:
        RecordError: Any refusal of ``verdict_block``, or of the same checks on the no-extras suite.
    """
    block = verdict_block(evidence)
    inputs = dict(block["inputs"])
    block["suites"][NOEXTRAS_SUITE] = v080._suite_block(evidence, NOEXTRAS_SUITE, inputs)
    block["inputs"] = dict(sorted(inputs.items()))
    return block


def write_verdict(record_path: Path, evidence: Path) -> dict[str, Any]:
    """Add the ``verdict`` block to the record at ``record_path`` and write it back.

    Raises:
        RecordError: The record is missing or not a v0.9.0 record, or the evidence is refused. The
            record is not written then.
    """
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecordError(f"cannot read the record {record_path.name}") from exc
    if not isinstance(record, dict) or record.get("version") != "0.9.0":
        raise RecordError("the record is not a v0.9.0 record")
    record["verdict"] = two_fork_verdict_block(evidence)
    record_path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    return record


def main(argv: list[str]) -> int:
    """Write the record or its verdict; return 0, 1 on a refusal, or 2 on a usage error."""
    try:
        if len(argv) == 3 and argv[0] == "verdict":
            record = write_verdict(Path(argv[1]), Path(argv[2]))
            suites = record["verdict"]["suites"]
            print(f"wrote verdict; default {suites['default']['passed']} passed, e2e skips 0")
            return 0
        if len(argv) != 2:
            print(__doc__, file=sys.stderr)
            return 2
        record = build_record(Path(argv[0]))
    except RecordError as exc:
        print(f"error: RecordError: {exc}", file=sys.stderr)
        return 1
    target = Path(argv[1])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {target.name}; stall_count {record['stalls']['stall_count']}")
    return 0


__all__ = ["CHECKS", "SUITES", "RecordError", "build_record", "main", "run_stalls"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
