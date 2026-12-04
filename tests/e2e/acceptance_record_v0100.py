r"""Derive docs/prd/v0.10.0/ACCEPTANCE_RESULT.json from the v0.10.0 run outputs (slice 05).

Usage::

    uv run --no-sync python tests/e2e/acceptance_record_v0100.py <root> <out.json>

``<root>`` is laid out as ``tests/candidate_outputs/v0.10.0``: ``t5.<engine>/`` (the five-tier
harness layout), ``cu_ts.<engine>/`` (one ``eta-rxncat run`` of the committed Cu TS plan with its
``command.json`` and ``ts_review`` files) and ``cu_min.uma/`` (``cu_min.json`` and, when the
recipe passed, ``species/``). The builder runs it on its own scratch outputs, before the
candidates commit. This slice writes the Tier 5, proline_N and Cu rows; slice 06 extends it.

Every value is read from a file below ``<root>`` or from the v0.9.0 acceptance record, and
``inputs`` holds their sha256. It fails closed (``RecordError``): a missing file, a row that is
not one of the four statuses, a command with no wall, or a TS ensemble whose members and
``ts_review`` rows disagree. A gated row that is ``fail``, or a Cu check that did not pass, is
recorded as it stands: it is a finding for TJ (mission R16), never tuned away.

Structures, windows and reference barriers of Tier 5: Cheong, Houk, J. Am. Chem. Soc. 2004, 126,
13912, DOI 10.1021/ja0464746. Every free energy, and so every dG-dagger and ddG-dagger, is
quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497. The Cu structures
are derived from openconf's Rowan example and cite no paper.
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import acceptance_record_v080 as v080
import acceptance_record_v090 as v090
from acceptance_record_v080 import RecordError, stall_block

from eta_rxncat.core import SchedulerRun

CANDIDATE_PATH = "tests/candidate_outputs/v0.10.0"
"""How a source file is named in the record: this prefix and its path below the root."""

V090_RECORD = Path(__file__).resolve().parents[2] / "docs/prd/v0.9.0/ACCEPTANCE_RESULT.json"
ENGINES = ("gfn2", "uma")
PROLINE_NODE = "TS_proline_N"
GAP_ROW = "t5.proline_gap_reported"
CITATIONS = {
    "tier5": v090.CITATIONS["tier5_cycle"],
    "free_energies_quasi_rrho": v080.CITATIONS["free_energies_quasi_rrho"],
    "gfn2_xtb": v080.CITATIONS["gfn2_xtb"],
    "uma": v080.CITATIONS["uma"],
}
"""The papers behind the numbers the record shows."""


class Candidates(v080.Candidates):
    """The run outputs below one root (the v0.8.0 reader, named for this release)."""

    def name(self, relative: str) -> str:
        """How the record names a source file."""
        return f"{CANDIDATE_PATH}/{relative}"


def _is_openconf(source: str) -> bool:
    return source.startswith("openconf:")


def review_rows(files: Candidates, run_dir: str, record: SchedulerRun) -> list[dict[str, Any]]:
    """The run's ``ts_review`` rows, one per TS ensemble member.

    Raises:
        RecordError: No file, or the rows and the members disagree.
    """
    rows: list[dict[str, Any]] = files.json(f"{run_dir}/ts_review.json")
    members = sorted(
        f"{u.node_id}.{u.template_id}.{u.level_id}.m{m.index}"
        for u in record.ts_units
        if u.ensemble is not None
        for m in u.ensemble.members
    )
    if sorted(r["ts_id"] for r in rows) != members:
        raise RecordError(f"{run_dir}: ts_review rows do not match the ensemble members")
    return rows


def unit_blocks(record: SchedulerRun) -> list[dict[str, Any]]:
    """Each TS unit: its samples by origin, members, merges, exclusions and fallback attempts."""
    blocks = []
    for unit in record.ts_units:
        ensemble = unit.ensemble
        source = {s.index: s.source for s in unit.samples}
        block: dict[str, Any] = {
            "node_id": unit.node_id,
            "template_id": unit.template_id,
            "level_id": unit.level_id,
            "samples_by_origin": dict(
                sorted(Counter(s.split(":")[0] for s in source.values()).items())
            ),
            "openconf_searched": sum(_is_openconf(s) for s in source.values()),
            "frozen_atoms": None
            if unit.frozen_atoms is None
            else unit.frozen_atoms.model_dump(mode="json"),
            "fallback": None if unit.fallback is None else unit.fallback.model_dump(mode="json"),
        }
        if ensemble is not None:
            block |= {
                "failed_reason": ensemble.failed_reason,
                "sampler_used": ensemble.sampler_used,
                "sampler_fallback_reason": ensemble.sampler_fallback_reason,
                "openconf_generated_before_truncation": ensemble.generated_before_truncation,
                "truncated_by_ff_energy": ensemble.truncated_by_ff_energy,
                "seed_identity_rule": ensemble.seed_identity_rule,
                "members": [
                    {
                        "index": m.index,
                        "source": m.source,
                        "identity_rule": m.identity_rule,
                        "G_hartree": m.G_hartree,
                        "weight": m.weight,
                    }
                    for m in ensemble.members
                ],
                "merges": [m.model_dump(mode="json") for m in ensemble.merges],
                "excluded": [
                    {
                        "index": e.index,
                        "source": e.source,
                        "reason": e.reason,
                        "identity_reason": None if e.detail is None else e.detail.identity_reason,
                    }
                    for e in ensemble.excluded
                ],
            }
        blocks.append(block)
    return blocks


def proline_block(record: SchedulerRun, gap_row: dict[str, Any]) -> dict[str, Any]:
    """Mission R17 (a), (b), (b'), (c) and (e) for one engine's ``TS_proline_N`` run."""
    samples = 0
    distinct: Counter[str] = Counter()
    merged: Counter[str] = Counter()
    labelled = 0
    excluded = []
    for unit in record.ts_units:
        if unit.node_id != PROLINE_NODE:
            continue
        source = {s.index: s.source for s in unit.samples}
        samples += sum(_is_openconf(s) for s in source.values())
        ensemble = unit.ensemble
        if ensemble is None:
            continue
        # A member that absorbed the seed is the seed's own structure: a duplicate (b'),
        # whichever index the lowest-G merge kept.
        absorbed = {
            m.kept_index: m.identity_rule
            for m in ensemble.merges
            if source.get(m.merged_index) == "seed"
        }
        for member in ensemble.members:
            if not _is_openconf(member.source):
                continue
            labelled += 1
            if member.index in absorbed:
                merged[absorbed[member.index]] += 1
            else:
                distinct[member.identity_rule] += 1
        merged.update(
            m.identity_rule for m in ensemble.merges if _is_openconf(source.get(m.merged_index, ""))
        )
        excluded += [
            {
                "template_id": unit.template_id,
                "source": e.source,
                "reason": e.reason,
                "identity_reason": None if e.detail is None else e.detail.identity_reason,
            }
            for e in ensemble.excluded
            if _is_openconf(e.source)
        ]
    return {
        "a_openconf_samples": samples,
        "b_distinct_members": sum(distinct.values()),
        "b_merged": sum(merged.values()),
        "openconf_sourced_members": labelled,
        "c_gap_row": {"status": gap_row["status"], "value": gap_row["value"]},
        "e_distinct_by_identity_rule": {r: distinct[r] for r in ("exact", "h_relabel")},
        "e_merged_by_identity_rule": {r: merged[r] for r in ("exact", "h_relabel")},
        "e_exclusions": excluded,
    }


def tier5_block(files: Candidates, engine: str, before: dict[str, Any]) -> dict[str, Any]:
    """Tier 5 on one engine: rows, changes against v0.9.0, walls, stalls, units and TS review.

    Raises:
        RecordError: A missing file or an unknown status.
    """
    key = f"t5.{engine}"
    rows = files.json(f"{key}/assertions.json")
    if not isinstance(rows, list) or not rows:
        raise RecordError(f"{key}: no assertion rows")
    counts: Counter[str] = Counter()
    for row in rows:
        if row.get("status") not in v090.STATUSES or row.get("engine") != engine:
            raise RecordError(f"{key}: row {row.get('id')!r} is not a {engine} row")
        counts[row["status"]] += 1
    runs = {label: files.run(f"{key}/runs/{label}") for label in v090._run_labels(files, key)}
    failed = sorted(r["id"] for r in rows if r["status"] == "fail")
    changed = {}
    for row in rows:
        old = before[key]["rows"].get(row["id"])
        now = {"status": row["status"], "value": row["value"]}
        was = None if old is None else {"status": old["status"], "value": old["value"]}
        if was != now:
            changed[row["id"]] = {"v0.9.0": was, "v0.10.0": now}
    return {
        "status": "fail" if failed else "pass",
        "failed_rows": failed,
        "rows_by_status": {s: counts[s] for s in v090.STATUSES},
        "rows": {r["id"]: {"status": r["status"], "value": r.get("value")} for r in rows},
        "changed_from_v090": changed,
        "walls": v090._walls(files, key),
        "stalls": stall_block(runs),
        "units": {label: unit_blocks(record) for label, record in runs.items()},
        "ts_review": [
            row
            for label, record in runs.items()
            for row in review_rows(files, f"{key}/runs/{label}", record)
        ],
        "source": files.name(f"{key}/assertions.json"),
    }


def cu_ts_block(files: Candidates, engine: str) -> dict[str, Any]:
    """The Cu TS run on one engine.

    ``located_bool`` is the PM4b check: the node computed, a member passed the TS gates and
    every member's ``ts_review`` row has one imaginary mode.

    Raises:
        RecordError: A missing file or a command with no wall.
    """
    key = f"cu_ts.{engine}"
    record = files.run(key)
    command = files.json(f"{key}/command.json")
    wall = command.get("wall_time_s")
    if not isinstance(wall, (int, float)) or wall <= 0:
        raise RecordError(f"{key}: no wall")
    rows = review_rows(files, key, record)
    node = record.nodes["cu_ts"]
    located = (
        node.status == "computed" and bool(rows) and all(r.get("n_imaginary") == 1 for r in rows)
    )
    gate: dict[str, Any] | None = None
    if not located and any(
        u.ensemble is not None and u.ensemble.failed_reason == "seed:gate_failed:identity"
        for u in record.ts_units
    ):
        # The run names only the gate; the failed check is in the validator's own output.
        found = files.json(f"{key}/gate_diagnosis.json")["validation"]
        gate = {
            "reasons": found["reasons"],
            "n_imaginary": found["n_imaginary"],
            "imaginary_frequency_cm1": found["imaginary_frequency_cm1"],
            "active_core_ke_fraction": found["active_core_ke_fraction"],
            "forming_stretch_overlap": found["forming_stretch_overlap"],
            "forming_distances_angstrom": found["forming_distances_angstrom"],
        }
    return {
        "node_status": node.status,
        "located_bool": located,
        **({} if gate is None else {"failed_gate": gate}),
        "wall_time_s": round(wall, 1),
        "stalls": stall_block({key: record}),
        "units": unit_blocks(record),
        "ts_review": rows,
        "source": files.name(f"{key}/scheduler_run.json"),
    }


def cu_min_block(files: Candidates, located_bool: bool) -> dict[str, Any]:
    """The Cu minimum recipe (R14b) and its openconf species search.

    ``not_run`` is accepted only when the UMA Cu TS was not located and the recipe left no file
    (PM4b: stop and report).

    Raises:
        RecordError: A missing file.
    """
    if not located_bool and not (files.root / "cu_min.uma").exists():
        return {"status": "not_run", "reason": "cu_ts.uma was not located (PM4b)"}
    report = files.json("cu_min.uma/cu_min.json")
    passed = "stopped" not in report
    block: dict[str, Any] = {
        "recipe_passed_bool": passed,
        "stopped": report.get("stopped"),
        "ts_imaginary_cm1": report.get("ts_imaginary_cm1"),
        "minimum_imaginary_cm1": report.get("minimum_imaginary_cm1"),
        "bonds_lost": report.get("bonds_lost"),
        "bonds_gained": report.get("bonds_gained"),
        "h79_c81_angstrom": report.get("h79_c81_angstrom"),
        "source": files.name("cu_min.uma/cu_min.json"),
    }
    if passed:
        record = files.run("cu_min.uma/species")
        block["search"] = [
            {
                "node_id": s.node_id,
                "sampler_used": s.sampler_used,
                "members": len(s.members),
                "ensemble_gibbs_hartree": s.ensemble_gibbs_hartree,
            }
            for s in record.species_conformers
        ]
    return block


def build_record(root: Path) -> dict[str, Any]:
    """The record of this slice's runs from the output root.

    Raises:
        RecordError: A missing or disagreeing input.
    """
    files = Candidates(root)
    raw = V090_RECORD.read_bytes()
    before = json.loads(raw)["tiers"]
    try:
        tier5 = {f"t5.{e}": tier5_block(files, e, before) for e in ENGINES}
        proline = {
            e: proline_block(
                files.run(f"t5.{e}/runs/{PROLINE_NODE}"),
                {**tier5[f"t5.{e}"]["rows"][GAP_ROW]},
            )
            for e in ENGINES
        }
        cu_ts = {e: cu_ts_block(files, e) for e in ENGINES}
        record: dict[str, Any] = {
            "version": "0.10.0",
            "derived_by": "tests/e2e/acceptance_record_v0100.py",
            "citations": CITATIONS,
            "tiers": tier5,
            "proline_n_openconf": {
                "status": "handled" if proline["uma"]["b_distinct_members"] >= 1 else "not_handled",
                "criterion": "(b) >= 1 on UMA",
                "engines": proline,
            },
            "cu_ts": cu_ts,
            "cu_min": cu_min_block(files, cu_ts["uma"]["located_bool"]),
        }
    except (KeyError, TypeError, IndexError) as exc:
        raise RecordError(f"a run output lacks {exc}") from exc
    record["inputs"] = {
        "docs/prd/v0.9.0/ACCEPTANCE_RESULT.json": hashlib.sha256(raw).hexdigest(),
        **dict(sorted(files.inputs.items())),
    }
    return record


def main(argv: list[str]) -> int:
    """Write the record; return 0, 1 on a refusal, or 2 on a usage error."""
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        record = build_record(Path(argv[0]))
    except RecordError as exc:
        print(f"error: RecordError: {exc}", file=sys.stderr)
        return 1
    target = Path(argv[1])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {target.name}; proline_n_openconf {record['proline_n_openconf']['status']}")
    return 0


__all__ = ["RecordError", "build_record", "main", "proline_block"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
