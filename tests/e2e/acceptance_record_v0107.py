r"""Derive docs/prd/v0.10.7/ACCEPTANCE_RESULT.json from committed files only (slice 11).

Usage::

    uv run --no-sync python tests/e2e/acceptance_record_v0107.py <repo> <out.json>

``<repo>`` is the root of a tree laid out like this repository. The script reads only the files
named below (nothing is globbed to find an input; a glob only looks for extras and refuses them),
and ``inputs`` holds the sha256 of every file it read, including the ones ``changed_rows`` and
``review_rows`` open themselves.

* the ten ``tests/fixtures/v0.10.7/t{1..5}.{gfn2,uma}/assertions.json`` and the ten of
  ``tests/fixtures/v0.10.0/`` that ``own_plans.changed_rows`` compares them with;
* the 15 ``ts_review.json`` files under ``tests/fixtures/v0.10.7/`` and the ``scheduler_run.json``
  each one's ``review_rows`` call reads;
* the 26 files of ``docs/prd/v0.10.7/structures/``: 12 TS records, 11 molecule records, the two
  graft records and ``O_Anti_10.try2_link.json``.

It fails closed (``RecordError``): a named input missing or an extra one, a row whose status is not
one of the four, a v0.10.7 row that reads ``fail`` without being a pre-ruled pair, a pre-ruled pair
that does not read ``fail``, a ``changed_rows`` class outside the four allowed ones. The record
holds no commit id, date, wall or other time field: the structure records, ``scheduler_run.json``
and ``command.json`` do hold some, and they are left out by selection.

The record's ``structures`` block is eta's own set of 12 TS and 11 molecule structures (ADR-0112);
the energy comparison is against the old results, with each quantity named. The printed energies,
barrier references and selectivities are those of Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc.
2013, 135, 15642, DOI 10.1021/ja408437u (Tiers 1-4) and Cheong, Houk, J. Am. Chem. Soc. 2004, 126,
13912, DOI 10.1021/ja0464746 (Tier 5). Every free energy, and so every dG-dagger and ddG-dagger, is
quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import own_plans
from acceptance_record_v0100 import review_rows
from acceptance_record_v080 import Candidates, RecordError
from five_tier import NO_O13_ROWS

from eta_rxncat.core import SchedulerRun

NEW = "tests/fixtures/v0.10.7"
OLD = "tests/fixtures/v0.10.0"
STRUCTURES = "docs/prd/v0.10.7/structures"
LINK_FILE = "O_Anti_10.try2_link.json"
TIERS = ("t1", "t2", "t3", "t4", "t5")
ENGINES = ("gfn2", "uma")
STATUSES = ("pass", "fail", "reported", "not_computable")
ROW_FIELDS = ("id", "kind", "status", "value", "bound", "unit", "note")
CLASSES = ("same", "value_changed", "status_changed", "pre_ruled")
LABELLED = "printed energies, barrier references and selectivities"

CITATIONS = {
    "liu_2013": f"{LABELLED}: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, "
    "DOI 10.1021/ja408437u",
    "cheong_2004": f"{LABELLED}: Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, "
    "DOI 10.1021/ja0464746",
    "free_energies_quasi_rrho": "Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497",
    "gfn2_xtb": "Bannwarth, Ehlert, Grimme, J. Chem. Theory Comput. 2019, 15, 1652, DOI "
    "10.1021/acs.jctc.8b01176",
    "uma": "Wood et al., Adv. Neural Inf. Process. Syst. 2025, 38, 143528, DOI "
    "10.52202/085713-4310",
}
"""Five works. The last two are the entries v0.10.0's record uses for GFN2-xTB and UMA."""

TS_NAMES = (
    "N_14",
    "N_14_prime",
    "N_Anti_12",
    "O_13",
    "O_Anti_10",
    "O_Syn_11",
    "TS1a_n",
    "TS1a_x",
    "TS1b_n",
    "TS1b_x",
    "TS3a",
    "TS4a",
)
MOLECULE_NAMES = (
    "P1a_n",
    "P1b_x",
    "bis_cf3_tetrazine",
    "cyclobutene",
    "cyclopentadiene",
    "cyclopropene",
    "dimethoxybutadiene",
    "dimethylamine_enamine",
    "dimethyltetrazine",
    "nitrosobenzene",
    "proline_enamine",
)
GRAFT_NAMES = ("graft_ts1b_n.gfn2", "graft_ts1b_n.uma")
TS_REVIEW_RUNS = (
    "crest_t5.uma",
    *(f"t3.{e}/runs/main" for e in ENGINES),
    *(f"t4.{e}/runs/{r}" for e in ENGINES for r in ("pruned", "unmapped")),
    *(
        f"t5.{e}/runs/{r}"
        for e in ENGINES
        for r in ("TS_dma_N14", "TS_dma_N", "TS_proline_N", "TS_proline_O")
    ),
)
"""The 15 runs whose ``ts_review.json`` the record reads, relative to ``tests/fixtures/v0.10.7``."""

PRE_RULED = tuple(
    sorted(
        (engine, row_id)
        for row_id, by in NO_O13_ROWS.items()
        for engine, s in by.items()
        if s == "fail"
    )
)
"""The ``(engine, id)`` pairs ``NO_O13_ROWS`` gives as ``fail``."""


class Repo(Candidates):
    """The committed files below one repository root, named by their repository path."""

    def name(self, relative: str) -> str:
        """A source file is named by its path below the root."""
        return relative


def _tier_files() -> list[str]:
    return [f"{t}.{e}/assertions.json" for t in TIERS for e in ENGINES]


def _expected_inputs() -> list[str]:
    """Every repository path the record needs to exist, relative to the repo root."""
    paths = [f"{NEW}/{p}" for p in _tier_files()] + [f"{OLD}/{p}" for p in _tier_files()]
    for run in TS_REVIEW_RUNS:
        paths += [f"{NEW}/{run}/ts_review.json", f"{NEW}/{run}/scheduler_run.json"]
    paths += [f"{STRUCTURES}/{n}.json" for n in (*TS_NAMES, *MOLECULE_NAMES, *GRAFT_NAMES)]
    paths.append(f"{STRUCTURES}/{LINK_FILE}")
    return paths


def check_inputs(repo: Path) -> None:
    """Refuse a named input that is missing and an extra structure record or ``ts_review.json``.

    Raises:
        RecordError: A named file is missing, or an extra one is present.
    """
    for relative in _expected_inputs():
        if not (repo / relative).is_file():
            raise RecordError(f"missing input {relative}")
    named = {f"{STRUCTURES}/{n}.json" for n in (*TS_NAMES, *MOLECULE_NAMES, *GRAFT_NAMES)}
    named.add(f"{STRUCTURES}/{LINK_FILE}")
    found = {p.relative_to(repo).as_posix() for p in (repo / STRUCTURES).iterdir() if p.is_file()}
    if found != named:
        raise RecordError(f"{STRUCTURES}: extra files {sorted(found - named)}")
    reviews = {p.relative_to(repo).as_posix() for p in (repo / NEW).rglob("ts_review.json")}
    expected = {f"{NEW}/{run}/ts_review.json" for run in TS_REVIEW_RUNS}
    if reviews != expected:
        raise RecordError(f"{NEW}: extra ts_review.json {sorted(reviews - expected)}")


def tiers_block(files: Candidates) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """Every row of the ten ``assertions.json`` files as it stands, and the rows by pair.

    Raises:
        RecordError: A status outside the four, a row of another engine, a ``fail`` row that is
            not a pre-ruled pair, or a pre-ruled pair that does not read ``fail``.
    """
    tiers: dict[str, dict[str, Any]] = {}
    by_pair: dict[str, dict[str, Any]] = {}
    for tier in TIERS:
        tiers[tier] = {}
        for engine in ENGINES:
            key = f"{tier}.{engine}"
            rows = files.json(f"{NEW}/{key}/assertions.json")
            if not isinstance(rows, list) or not rows:
                raise RecordError(f"{key}: no assertion rows")
            counts: Counter[str] = Counter()
            kept = []
            for row in rows:
                if row.get("status") not in STATUSES:
                    raise RecordError(
                        f"{key}: row {row.get('id')!r} has status {row.get('status')!r}"
                    )
                if row.get("engine") != engine:
                    raise RecordError(f"{key}: row {row.get('id')!r} is not a {engine} row")
                if row["status"] == "fail" and (engine, row["id"]) not in PRE_RULED:
                    raise RecordError(f"{key}: row {row['id']} reads fail and is not pre-ruled")
                counts[row["status"]] += 1
                kept.append({f: row.get(f) for f in ROW_FIELDS})
                by_pair[f"{engine} {row['id']}"] = row
            tiers[tier][engine] = {"counts": {s: counts[s] for s in STATUSES}, "rows": kept}
    for engine, row_id in PRE_RULED:
        row = by_pair.get(f"{engine} {row_id}")
        if row is None or row["status"] != "fail":
            raise RecordError(f"pre-ruled pair {engine} {row_id} does not read fail")
    return tiers, by_pair


def pre_ruled_block(by_pair: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The pre-ruled pairs with their v0.10.7 status, value and note."""
    block = []
    for engine, row_id in PRE_RULED:
        row = by_pair[f"{engine} {row_id}"]
        block.append(
            {
                "engine": engine,
                "id": row_id,
                "status": row["status"],
                "value": row.get("value"),
                "note": row.get("note"),
            }
        )
    return block


def changed_block(repo: Path, inputs: dict[str, str]) -> dict[str, Any]:
    """``own_plans.changed_rows`` on this tree's two fixture roots, and the sha256 of what it read.

    Raises:
        RecordError: A class outside the four allowed ones, a stop row or a missing row.
    """
    for label in own_plans.TIER_ENGINES:
        for root in (OLD, NEW):
            relative = f"{root}/{label}/assertions.json"
            inputs[relative] = hashlib.sha256((repo / relative).read_bytes()).hexdigest()
    found = own_plans.changed_rows(repo / OLD, repo / NEW)
    if found["stop"]:
        raise RecordError(f"changed_rows: {len(found['stop'])} stop row(s)")
    odd = sorted({r["class"] for r in found["rows"]} - set(CLASSES))
    if odd:
        raise RecordError(f"changed_rows: class {odd}")
    counts = Counter(r["class"] for r in found["rows"])
    return {"rows": found["rows"], "counts": {c: counts[c] for c in CLASSES if counts[c]}}


def review_block(files: Candidates) -> dict[str, Any]:
    """Per run: the member count and the review rows (``review_rows`` checks them against the run).

    Raises:
        RecordError: A missing file, or rows and ensemble members that disagree.
    """
    block = {}
    for run in TS_REVIEW_RUNS:
        run_dir = f"{NEW}/{run}"
        record: SchedulerRun = files.run(run_dir)
        rows = review_rows(files, run_dir, record)
        block[run] = {"members": len(rows), "rows": rows}
    return block


def _structure(files: Candidates, name: str, kind: str) -> dict[str, Any]:
    record = files.json(f"{STRUCTURES}/{name}.json")
    if not isinstance(record, dict) or record.get("name") != name or record.get("kind") != kind:
        raise RecordError(f"{name}: not a {kind} record")
    return record


def structures_block(files: Candidates) -> dict[str, Any]:
    """The 12 TS records, the 11 molecule records, the two graft records and the O_Anti_10 link.

    A TS record's ``source`` is left out: it names a file that is a numbers file now.

    Raises:
        RecordError: A record of another kind or name, or a field of the wrong type.
    """
    ts: dict[str, Any] = {}
    for name in TS_NAMES:
        record = _structure(files, name, "ts")
        entry: dict[str, Any] = {"outcome": record["outcome"]}
        compared = record.get("energy_vs_old_result")
        if compared is not None:
            if compared["compared"]:
                entry |= {
                    k: compared[k]
                    for k in (
                        "compared",
                        "quantity",
                        "ours",
                        "old",
                        "difference_kcal_mol",
                        "marked",
                    )
                }
            else:
                entry |= {"compared": False, "reason": compared["reason"]}
        ts[name] = entry
    molecules: dict[str, Any] = {}
    for name in MOLECULE_NAMES:
        record = _structure(files, name, "molecule")
        if not isinstance(record["counts"], bool):
            raise RecordError(f"{name}: counts is not a boolean")
        molecules[name] = {"outcome": record["outcome"], "counts": record["counts"]}
    grafts: dict[str, Any] = {}
    for name in GRAFT_NAMES:
        record = _structure(files, name, "graft")
        if not isinstance(record["converged"], bool):
            raise RecordError(f"{name}: converged is not a boolean")
        grafts[name] = {"converged": record["converged"]}
    link = files.json(f"{STRUCTURES}/{LINK_FILE}")
    if link.get("name") != "O_Anti_10" or not isinstance(link.get("recovered"), bool):
        raise RecordError(f"{LINK_FILE}: no boolean recovered for O_Anti_10")
    return {
        "ts": ts,
        "molecules": molecules,
        "grafts": grafts,
        "recovered": {"O_Anti_10": link["recovered"]},
    }


def build_record(repo: Path) -> dict[str, Any]:
    """The release record from the committed files below ``repo``.

    Raises:
        RecordError: A missing or extra input, or a row, a class or a record that is refused.
    """
    check_inputs(repo)
    files = Repo(repo)
    try:
        tiers, by_pair = tiers_block(files)
        record: dict[str, Any] = {
            "version": "0.10.7",
            "citations": CITATIONS,
            "tiers": tiers,
            "pre_ruled": pre_ruled_block(by_pair),
            "ts_review": review_block(files),
            "structures": structures_block(files),
        }
    except (KeyError, TypeError, IndexError) as exc:
        raise RecordError(f"an input lacks {exc}") from exc
    inputs = dict(files.inputs)
    record["changed_rows"] = changed_block(repo, inputs)
    record["inputs"] = dict(sorted(inputs.items()))
    return record


def dumps(record: dict[str, Any]) -> str:
    """Sorted-key JSON with a final newline."""
    return json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"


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
    target.write_text(dumps(record), encoding="utf-8")
    print(f"wrote {target.name}; {len(record['inputs'])} inputs")
    return 0


__all__ = ["RecordError", "build_record", "dumps", "main"]

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
