r"""Derive docs/prd/v0.10.0/ACCEPTANCE_RESULT.json from the v0.10.0 run outputs (slices 05, 06).

Usage::

    uv run --no-sync python tests/e2e/acceptance_record_v0100.py <root> <out.json>
    uv run --no-sync python tests/e2e/acceptance_record_v0100.py verdict <record.json> <evidence>

The second form adds the ``verdict`` block (slice 07): the run sha, the tool checks and the suite
counts, read from the evidence of the verdict runs.

``<root>`` is laid out as ``tests/candidate_outputs/v0.10.0``: ``<tier>.<engine>/`` for Tiers 1-5
(the five-tier harness layout), ``cu_ts.<engine>/`` (one ``eta-rxncat run`` of the committed Cu TS
plan with its ``command.json`` and ``ts_review`` files) and ``cu_min.uma/`` (``cu_min.json`` and,
when the recipe passed, ``species/``). The builder runs it on its own scratch outputs, before the
candidates commit. Slice 05 wrote the Tier 5, proline_N and Cu rows; slice 06 adds the Tiers 1-4
rows, ``tier_delta`` for all five tiers and ``t1_scis_supplement`` (reported, never gated).
Slice 12 adds the three CREST rows from ``crest_t5.uma/``, ``crest_cu_ts.uma/`` and
``crest_loose_pucker.uma/`` (reported, never gated).

Every value is read from a file below ``<root>`` or from the v0.9.0 acceptance record, and
``inputs`` holds their sha256. It fails closed (``RecordError``): a missing file, a row that is
not one of the four statuses, a command with no wall, a TS ensemble whose members and
``ts_review`` rows disagree, a ``tier_delta`` that disagrees with its assertion rows or lacks a
promoted Tier 1-4 side, or openconf s-cis counts that differ between the two Tier 1 runs. A gated
row that is ``fail``, or a Cu check that did not pass, is recorded as it stands: it is a finding
for TJ (mission R16), never tuned away.

Structures, windows and reference barriers of Tiers 1-4: Liu, Paton, Kim, Liang, Houk, J. Am.
Chem. Soc. 2013, 135, 15642, DOI 10.1021/ja408437u; of Tier 5: Cheong, Houk, J. Am. Chem. Soc.
2004, 126, 13912, DOI 10.1021/ja0464746. Every free energy, and so every dG-dagger and
ddG-dagger, is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497. The
Cu structures are derived from openconf's Rowan example and cite no paper.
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
TIERS = ("t1", "t2", "t3", "t4", "t5")
UNPROMOTED_TIERS = ("t5",)
"""Tiers with no ``tests/fixtures/v0.9.0/`` set: their ``tier_delta`` has no v0.9.0 side."""
SCIS_FILE = "t1_scis_supplement.json"
SUPPLEMENTS = ("diene_v1", "none")
PROLINE_NODE = "TS_proline_N"
GAP_ROW = "t5.proline_gap_reported"
CITATIONS = {
    "tiers_1_4": v090.CITATIONS["reference_structures_window_barriers"],
    "tier5": v090.CITATIONS["tier5_cycle"],
    "free_energies_quasi_rrho": v080.CITATIONS["free_energies_quasi_rrho"],
    "gfn2_xtb": v080.CITATIONS["gfn2_xtb"],
    "uma": v080.CITATIONS["uma"],
}
"""The papers behind the numbers the record shows."""


CREST_RUNS = {"crest_t5_uma": "crest_t5.uma", "crest_cu_ts_uma": "crest_cu_ts.uma"}
"""Record row -> run directory of slice 12's CREST reruns (mission R30)."""
CREST_LOOSE = "crest_loose_pucker.uma"
CREST_CITATIONS = {
    "crest_binary": "Pracht et al., J. Chem. Phys. 2024, 160, 114110, DOI 10.1063/5.0197592",
    "crest_method": "Pracht, Bohle, Grimme, Phys. Chem. Chem. Phys. 2020, 22, 7169, "
    "DOI 10.1039/C9CP06869D",
    "free_energies_quasi_rrho": v080.CITATIONS["free_energies_quasi_rrho"],
}
"""Inside each CREST row, so the record's top-level ``citations`` stays as it was."""
CREST_FIELDS = (
    "n_crest_conformers",
    "crest_excluded_bond_changed",
    "crest_excluded_clash",
    "crest_cache_hit",
    "crest_wall_s",
    "crest_runtime",
    "crest_frozen_drift_max_angstrom",
    "crest_method",
    "crest_version",
    "crest_binary_sha256",
)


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


def tier_block(files: Candidates, key: str, before: dict[str, Any]) -> dict[str, Any]:
    """One tier x engine: rows, changes against v0.9.0, walls, stalls, units and TS review.

    A run with no TS unit (Tiers 1 and 2) has no ``ts_review`` file.

    Raises:
        RecordError: A missing file or an unknown status.
    """
    engine = key.split(".")[1]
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
            if record.ts_units
            for row in review_rows(files, f"{key}/runs/{label}", record)
        ],
        "source": files.name(f"{key}/assertions.json"),
    }


def tier_delta_block(files: Candidates, key: str, block: dict[str, Any]) -> dict[str, Any]:
    """The run's ``tier_delta.json``, checked against its tier block (mission R13).

    Raises:
        RecordError: A missing file, another tier x engine, rows that disagree with the
            assertion rows, or no v0.9.0 side where a promoted fixture exists.
    """
    tier, engine = key.split(".")
    delta = files.json(f"{key}/tier_delta.json")
    if (delta.get("tier"), delta.get("engine")) != (tier, engine):
        raise RecordError(f"{key}: tier_delta is for {delta.get('tier')}.{delta.get('engine')}")
    now = {r["id"]: r["v0.10.0"] for r in delta["rows"] if r["v0.10.0"] is not None}
    if now != block["rows"]:
        raise RecordError(f"{key}: tier_delta rows disagree with the assertion rows")
    promoted = tier not in UNPROMOTED_TIERS
    if promoted and (delta["v0.9.0"] is None or all(r["v0.9.0"] is None for r in delta["rows"])):
        raise RecordError(f"{key}: tier_delta has no v0.9.0 side")
    return {
        "compared_with": f"tests/fixtures/v0.9.0/{key}"
        if promoted
        else f"no promoted v0.9.0 fixture; see tiers.{key}.changed_from_v090 (v0.9.0 record)",
        "changed_row_ids": delta["changed_row_ids"],
        "rows": delta["rows"],
        "v0.9.0": delta["v0.9.0"],
        "v0.10.0": delta["v0.10.0"],
        "source": files.name(f"{key}/tier_delta.json"),
    }


def scis_block(files: Candidates) -> dict[str, Any]:
    """Tier 1's s-cis supplement row (mission R16b): reported, never gated.

    The openconf counts are a CPU step of the same species, seed and options on both engines, so
    they must agree; the engine-optimised members are per engine.

    Raises:
        RecordError: A missing file or count, no engine member, or the two openconf counts differ.
    """
    found = {e: files.json(f"t1.{e}/{SCIS_FILE}") for e in ENGINES}
    first, second = (found[e] for e in ENGINES)
    if any(first[k] != second[k] for k in ("smiles", "random_seed", "openconf")):
        raise RecordError("t1: the openconf s-cis counts differ between the engines' runs")
    openconf = {s: {k: first["openconf"][s][k] for k in ("s_cis", "total")} for s in SUPPLEMENTS}
    members = {e: found[e]["engine_members"] for e in ENGINES}
    for engine, rows in members.items():
        if not rows:
            raise RecordError(f"t1.{engine}: no engine-optimised member counts")
    return {
        "status": "reported",
        "criterion": "s-cis = |phi(0-1-2-3)| <= 90 deg",
        "smiles": first["smiles"],
        "random_seed": first["random_seed"],
        "openconf": openconf,
        "engine_members": members,
        "sources": [files.name(f"t1.{e}/{SCIS_FILE}") for e in ENGINES],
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


def crest_run_block(files: Candidates, run_dir: str) -> dict[str, Any]:
    """One CREST rerun: units, CREST counts, TS review and the openconf comparison. Reported.

    Raises:
        RecordError: A missing file, a command with no wall, or review rows that disagree.
    """
    record = files.run(run_dir)
    wall = files.json(f"{run_dir}/command.json").get("wall_time_s")
    if not isinstance(wall, (int, float)) or wall <= 0:
        raise RecordError(f"{run_dir}: no wall")
    compared = files.json(f"{run_dir}/crest_vs_openconf.json")
    crest = []
    for unit in record.ts_units:
        if unit.ensemble is None:
            continue
        dumped = unit.ensemble.model_dump(mode="json")
        crest.append(
            {
                "node_id": unit.node_id,
                "template_id": unit.template_id,
                "samples_searched": sum(s.source != "seed" for s in unit.samples),
                **{name: dumped.get(name) for name in CREST_FIELDS},
            }
        )
    return {
        "status": "reported",
        "citations": CREST_CITATIONS,
        "node_statuses": {k: v.status for k, v in sorted(record.nodes.items())},
        "wall_time_s": round(wall, 1),
        "stalls": stall_block({run_dir: record}),
        "units": unit_blocks(record),
        "crest": crest,
        "ts_review": review_rows(files, run_dir, record),
        "compared_with_openconf": {
            "templates": compared["templates"],
            "selectivity": compared["selectivity"],
        },
        "source": files.name(f"{run_dir}/scheduler_run.json"),
    }


def crest_loose_block(files: Candidates) -> dict[str, Any]:
    """R31's loose-pucker diagnostic: reported only, never in an ensemble or a gate.

    Raises:
        RecordError: No report, no outcome, or a located TS without its review row.
    """
    report = files.json(f"{CREST_LOOSE}/loose_pucker.json")
    block: dict[str, Any] = {
        "status": "reported",
        "citations": CREST_CITATIONS,
        "report": report,
        "source": files.name(f"{CREST_LOOSE}/loose_pucker.json"),
    }
    if report["outcome"] == "located":
        block["ts_review"] = files.json(f"{CREST_LOOSE}/ts_review.json")
    return block


def build_record(root: Path) -> dict[str, Any]:
    """The record of the v0.10.0 runs from the output root.

    Raises:
        RecordError: A missing or disagreeing input.
    """
    files = Candidates(root)
    raw = V090_RECORD.read_bytes()
    before = json.loads(raw)["tiers"]
    try:
        keys = [f"{t}.{e}" for t in TIERS for e in ENGINES]
        tiers = {key: tier_block(files, key, before) for key in keys}
        proline = {
            e: proline_block(
                files.run(f"t5.{e}/runs/{PROLINE_NODE}"),
                {**tiers[f"t5.{e}"]["rows"][GAP_ROW]},
            )
            for e in ENGINES
        }
        cu_ts = {e: cu_ts_block(files, e) for e in ENGINES}
        record: dict[str, Any] = {
            "version": "0.10.0",
            "derived_by": "tests/e2e/acceptance_record_v0100.py",
            "citations": CITATIONS,
            "tiers": tiers,
            "tier_delta": {key: tier_delta_block(files, key, tiers[key]) for key in keys},
            "t1_scis_supplement": scis_block(files),
            "proline_n_openconf": {
                "status": "handled" if proline["uma"]["b_distinct_members"] >= 1 else "not_handled",
                "criterion": "(b) >= 1 on UMA",
                "engines": proline,
            },
            "cu_ts": cu_ts,
            "cu_min": cu_min_block(files, cu_ts["uma"]["located_bool"]),
            **{row: crest_run_block(files, run_dir) for row, run_dir in CREST_RUNS.items()},
            "crest_loose_pucker_diagnostic": crest_loose_block(files),
        }
    except (KeyError, TypeError, IndexError) as exc:
        raise RecordError(f"a run output lacks {exc}") from exc
    record["inputs"] = {
        "docs/prd/v0.9.0/ACCEPTANCE_RESULT.json": hashlib.sha256(raw).hexdigest(),
        **dict(sorted(files.inputs.items())),
    }
    return record


VERDICT_CHECKS = (*v080.CHECKS, "publish_scrub")
"""The v0.10.0 verdict's tool checks: each needs ``<name>.exit`` and ``<name>.log`` (slice 07)."""

VERDICT_SUITES = ("default", "default_noextras", "tutorial_e2e")
"""Its pytest runs (``.exit``, ``.log``, ``.xml``): the default suite in both ``uv.lock`` numpy
forks and the tutorial E2E, which must report 0 skipped (mission G6)."""


def verdict_block(evidence: Path) -> dict[str, Any]:
    """The verdict from the evidence directory of the verdict runs, never typed by hand.

    The directory holds ``verdict_run_sha`` (``git rev-parse HEAD`` at the runs) and the files of
    ``VERDICT_CHECKS`` and ``VERDICT_SUITES``.

    Raises:
        RecordError: A file is missing or empty, any exit code is not 0, a suite has a failure, an
            error or no passing test, the tutorial E2E skipped, or a junit and its log disagree.
    """
    inputs: dict[str, str] = {}
    sha = v080._evidence_text(evidence, "verdict_run_sha", inputs).strip()
    if len(sha) != 40 or set(sha) - set("0123456789abcdef"):
        raise RecordError("verdict_run_sha is not a commit sha")
    checks: dict[str, Any] = {}
    for name in VERDICT_CHECKS:
        checks[name] = {"exit": v080._exit_code(evidence, name, inputs)}
        lines = v080._evidence_text(evidence, f"{name}.log", inputs).strip().splitlines()
        checks[name]["seen"] = lines[-1]
    suites = {name: v080._suite_block(evidence, name, inputs) for name in VERDICT_SUITES}
    if suites["tutorial_e2e"]["skipped"]:
        raise RecordError(f"tutorial_e2e: {suites['tutorial_e2e']['skipped']} skipped, not 0")
    return {
        "verdict_run_sha": sha,
        "checks": checks,
        "suites": suites,
        "status": "pass",
        "inputs": dict(sorted(inputs.items())),
    }


def write_verdict(record_path: Path, evidence: Path) -> dict[str, Any]:
    """Add the ``verdict`` block to the record at ``record_path`` and write it back.

    Raises:
        RecordError: The record is missing or not a v0.10.0 record, or the evidence is refused.
            The record is not written then.
    """
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RecordError(f"cannot read the record {record_path.name}") from exc
    if not isinstance(record, dict) or record.get("version") != "0.10.0":
        raise RecordError("the record is not a v0.10.0 record")
    record["verdict"] = verdict_block(evidence)
    record_path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    return record


def main(argv: list[str]) -> int:
    """Write the record or its verdict; return 0, 1 on a refusal, or 2 on a usage error."""
    if len(argv) == 3 and argv[0] == "verdict":
        try:
            suites = write_verdict(Path(argv[1]), Path(argv[2]))["verdict"]["suites"]
        except RecordError as exc:
            print(f"error: RecordError: {exc}", file=sys.stderr)
            return 1
        print(f"wrote verdict; default {suites['default']['passed']} passed")
        return 0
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


__all__ = [
    "RecordError",
    "build_record",
    "main",
    "proline_block",
    "scis_block",
    "tier_block",
    "tier_delta_block",
    "verdict_block",
    "write_verdict",
]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
