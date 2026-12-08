"""Every path the shipped toy-plan pins move by under the wired pairing (OPR.0.10.4.9).

    python3 pin_diff.py            # prints one line per moved path: part, path, old, new, cause

The five pins are the byte-equality snapshots of ``tests/unit/orchestrator``:
``test_no_embedding_plan`` (default, fallback: record and projection) and ``test_plan_compat_v090``
(default, fall_through, two_levels: projection). Each is run exactly as its test runs it, then
every leaf that differs from the snapshot is listed, with its cause in the last column. The causes,
as ruled by orch-lead 12-08 (cause 3 extended 12-08 ~05:50Z):

* ``1`` the species ``conformer_search`` stage key gains ``dedup.rule: 2`` (a pool of two or more);
* ``2`` the TS ensemble keeps more members: the ensemble guard pins an uncertain atom the table
  swapped, so a start the table merged is now kept (``probe_pairs.py`` prints the evidence), and
  every key that depends on a start;
* ``3`` an additive ADR-0098 dedup field, absent in the snapshot, on an ensemble (``dedup_atoms``,
  ``dedup_pairing``, ``sampler_dedup``, a merge's displacement fields) or on a species that compared
  (``pool_dedup``, ``dedup_run``, ``dedup_after_push_run``).

Anything else is printed as ``?`` and is a stop. The last line counts the paths by cause. Nothing
here is third-party code.
"""

import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "tests" / "unit" / "orchestrator"), str(ROOT / "tests")]

import test_no_embedding_plan as ne  # noqa: E402
import test_plan_compat_v090 as pc  # noqa: E402
import test_scheduler as ts  # noqa: E402
from json_close import assert_json_close  # noqa: E402,F401

SCRATCH = Path.home() / ".cache" / "eta-rxncat-tmp"


def apply_stubs(mp: pytest.MonkeyPatch) -> None:
    """The ``stubs`` autouse fixture of ``test_scheduler``, which the pin tests run under."""
    mp.setattr(ts.module, "_ts_optimizer", lambda level: ts.TagTS())
    mp.setattr(ts.module, "_minimizer", lambda level: ts.HybridMinimizer())
    mp.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    mp.setitem(ts.DE_KCAL, "costly", 4.0)
    mp.setattr(ts.SurfaceEngine, "built", 0)
    mp.setattr(ts.SurfaceEngine, "evaluations", 0)
    mp.setattr(ts.SurfaceEngine, "alive", [])


def leaves(node: Any, path: str = "$") -> dict[str, Any]:
    """Every leaf of a JSON value, keyed by its path (a list or dict that is empty is a leaf)."""
    if isinstance(node, dict) and node:
        out: dict[str, Any] = {}
        for key, value in node.items():
            out.update(leaves(value, f"{path}.{key}"))
        return out
    if isinstance(node, list) and node:
        out = {}
        for index, value in enumerate(node):
            out.update(leaves(value, f"{path}[{index}]"))
        return out
    return {path: node}


def moved(live: Any, old: Any) -> list[tuple[str, Any, Any]]:
    """The paths whose leaf differs (a missing path shows as ``<absent>``); floats at 1e-12."""
    a, b = leaves(live), leaves(old)
    rows = []
    for path in sorted(set(a) | set(b)):
        x, y = a.get(path, "<absent>"), b.get(path, "<absent>")
        if isinstance(x, float) and isinstance(y, float):
            if abs(x - y) <= 1e-12 * max(1.0, abs(y)):
                continue
        elif x == y:
            continue
        rows.append((path, y, x))
    return rows


ADDITIVE = (
    ".dedup_atoms",
    ".dedup_pairing",
    ".sampler_dedup",
    ".max_displacement_angstrom",
    ".moved_atom",
    ".displacement_margin_angstrom",
    ".in_gap_bool",
    ".pool_dedup",
    ".dedup_run",
    ".dedup_after_push_run",
)
"""Fields ADR-0098 adds to a record; omitted from a dump that compared nothing."""

ABSENT = "<absent>"


def cause(path: str, old: Any = ABSENT) -> str:
    """The ruled cause of a moved path (``1``, ``2``, ``3``), or ``?``, which is a stop."""
    if old == ABSENT and any(tag in path for tag in ADDITIVE):
        return "3"
    if re.search(r"species_units\[\d+\]\.stage_keys\.conformer_search\[0\]$", path):
        return "1"
    if re.search(r"tasks\[\d+\]\.stage_keys\[0\]$", path):
        return "1"
    if re.search(r"\.samples\[\d+\]\.(source|pre_relax_key|ts_opt_key)$", path):
        return "2"
    if re.search(r"tasks\[\d+\]\.stage_keys\[[1-9]\]$", path):
        return "2"
    if re.search(r"\.merges\[\d+\]\.rmsd_angstrom$", path):
        return "2"
    return "?"


def pairs(name: str, which: str) -> list[tuple[str, Path, Any, Any]]:
    """``(part, snapshot file, live value, snapshot value)`` of one pin, each run as its test runs."""
    mp = pytest.MonkeyPatch()
    try:
        apply_stubs(mp)
        tmp = Path(tempfile.mkdtemp(dir=SCRATCH))
        if which == "ne":
            ne.freeze_core_only(mp)
            args, record_sha, projection_sha = ne.PINS[name]
            plan = ne.etkdg_plan(ne.toy_plan(**args))
            record = ne.run(plan, tmp / "s.sqlite")
            dumped = record.model_dump(mode="json")
            dumped["plan_sha256"] = ne.plan_digest(ne.toy_plan(**args))
            for conformers in dumped["species_conformers"]:
                conformers.pop("sampler_used")
            for unit in dumped["ts_units"]:
                unit.pop("frozen_atoms")
            ne._pop_ts_sampler(dumped)
            ne.pop_node_energies(dumped["nodes"])
            live = ne.zero_walls(dumped)
            file = ne.DATA / f"no_embedding_{name}_record.json"
            old = json.loads(ne.snapshot_bytes(file, record_sha))
            old["eta_version"] = live["eta_version"]  # a release bump is the one allowed difference
            projection = ne.result_projection(record)
            ne.pop_node_energies(projection["nodes"])
            pfile = ne.DATA / f"no_embedding_{name}_projection.json"
            snap = json.loads(ne.snapshot_bytes(pfile, projection_sha))
            return [("record", file, live, old), ("projection", pfile, projection, snap)]
        pc.freeze_core_only(mp)
        file = pc.DATA / f"plan_compat_v090_{name}.json"
        snapshot = json.loads(pc.snapshot_bytes(file, pc.PROJECTION_SHA256[name]))
        record = pc.run(pc.etkdg_plan(pc.variants()[name]), tmp / "s.sqlite")
        projection = pc.result_projection(record)
        pc.pop_node_energies(projection["nodes"])
        return [("projection", file, projection, snapshot)]
    finally:
        mp.undo()


def run_pin(name: str, which: str) -> list[tuple[str, Any, Any]]:
    """The moved paths of one pin."""
    return [(part, *row) for part, _, live, old in pairs(name, which) for row in moved(live, old)]


def main() -> None:
    totals: dict[str, int] = {}
    for which, names in (("ne", sorted(ne.PINS)), ("pc", sorted(pc.PROJECTION_SHA256))):
        for name in names:
            rows = run_pin(name, which)
            print(f"== {which}:{name}: {len(rows)} moved paths")
            for part, path, old, new in rows:
                why = cause(path, old)
                totals[why] = totals.get(why, 0) + 1
                print(f"{part}\t{path}\t{str(old)[:44]}\t{str(new)[:44]}\t{why}")
    print("== by cause: " + ", ".join(f"{k}: {v}" for k, v in sorted(totals.items())))
    print("== unexplained (cause ?): " + str(totals.get("?", 0)))


if __name__ == "__main__":
    main()
