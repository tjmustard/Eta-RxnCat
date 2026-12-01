r"""The v0.8.0 review bundle over every v0.8.0 E2E run (mission G14, R40, R57, R66).

Usage::

    uv run python tests/e2e/review_v080.py build <candidates_root> <scratch_dir> <report.json>
    uv run python tests/e2e/review_v080.py copy <scratch_dir> <destination>

``build`` writes one sub-bundle per run, from the ``run_data.json`` the run wrote (read as written,
never re-exported), a static root page and ``MANIFEST.sha256``, runs every gate on the files, and
writes the report. ``copy`` copies the gated scratch tree byte for byte into a fresh destination
(``tests/candidate_outputs/v0.8.0/review``). Both roots must be absent or empty; nothing is wiped.
No engine or store is used. Slice 16 alone reads these candidates, its own release's.

The gates are v0.7.0's (``review_v070``, unchanged), wrapped for this release: both Cytoscape files
are vendored like 3Dmol (bytes equal to the packaged ones, literal network strings counted, the
sink scan skipping them; R66); a sub-bundle holds 7 files plus its manifest with a network, 5
without; a stalled sample may read ``missing`` with its stall code (R57); and the committed
publish scrub gate is also run on every file.

Structures, windows and reference barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013,
135, 15642, DOI 10.1021/ja408437u. Quasi-RRHO free energies, and so every dG-dagger and
ddG-dagger: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import json
import re
import sys
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import review_v070 as v070_review
from acceptance_record_v080 import (
    CITATIONS,
    DFT_RUN,
    HF13_RUNS,
    KILL_RUNS,
    NOT_BUNDLED,
    REVIEW,
    RUNS,
    STALL_CODES,
    T4_RUNS,
    Candidates,
    energy_level,
    g9_block,
    g11_block,
    stall_block,
)
from review_v070 import ReviewError

from eta_rxncat.core import SchedulerRun
from eta_rxncat.review import RunData, write_review_bundle
from eta_rxncat.review.bundle import ASSETS_PATH, BUNDLE_BYTE_LIMIT, NETWORK_ASSETS

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import publish_scrub  # noqa: E402

CYTOSCAPE = NETWORK_ASSETS
"""``cytoscape.min.js`` and its licence: vendored, like 3Dmol (R66)."""

FILES_WITH_NETWORK = 7
FILES_WITHOUT_NETWORK = 5
"""Files per sub-bundle besides its ``MANIFEST.sha256``."""

TIMESTAMP = re.compile(rb"\b(19|20)\d\d-\d\d-\d\d[T ]\d\d:\d\d")
MESSAGE_KEYS = frozenset({"message", "error_message", "traceback", "timestamp", "created_at"})

GROUPS: dict[str, tuple[str, str]] = {
    **{run: ("Tier 4 (G10)", "") for run in T4_RUNS},
    KILL_RUNS[0]: ("Kill and resume (G4)", "the resumed run, the run of record"),
    KILL_RUNS[1]: (
        "Kill and resume (G4)",
        "superseded: the kill hit the job's first evaluation; not the run of record",
    ),
    **{run: ("HF-13 (G11)", "") for run in HF13_RUNS},
    DFT_RUN: ("DFT TS refinement (G9)", ""),
}


# --- Dispositions -----------------------------------------------------------------------------


def levels_by_entry(data: Mapping[str, Any], record: SchedulerRun) -> dict[str, str]:
    """Each candidate entry's level id.

    A node with units at one level only has that level; otherwise the entry id ends in
    ``|<level_id>`` (R63).

    Raises:
        ReviewError: A node appears twice at one level, or a level cannot be told.
    """
    levels: dict[str, set[str]] = {}
    for unit in record.ts_units:
        levels.setdefault(unit.node_id, set()).add(unit.level_id)
    wanted = Counter({node: len(found) for node, found in levels.items()})
    seen = Counter(c["node_id"] for c in data["candidates"])
    if seen != wanted:
        raise ReviewError(f"candidates per TS node {dict(seen)} are not the levels {dict(wanted)}")
    out: dict[str, str] = {}
    for candidate in data["candidates"]:
        entry = candidate["candidate_entry_id"]
        found = levels[candidate["node_id"]]
        if len(found) == 1:
            (out[entry],) = found
            continue
        matches = [level for level in found if entry.endswith(f"|{level}")]
        if len(matches) != 1:
            raise ReviewError(f"no single level for {entry}")
        out[entry] = matches[0]
    if len({(c["node_id"], out[c["candidate_entry_id"]]) for c in data["candidates"]}) != len(out):
        raise ReviewError("a TS node appears twice at one level")
    return out


def non_kept(data: Mapping[str, Any], record: SchedulerRun) -> Counter[str]:
    """Every excluded, pruned, stopped, failed, missing or superseded item, as labelled codes.

    Raises:
        ReviewError: An item without a code, or a row with no recorded disposition.
    """
    found: Counter[str] = Counter()
    unlabelled: list[str] = []

    def coded(prefix: str, code: object, what: str) -> None:
        if code:
            found[f"{prefix}: {code}"] += 1
        else:
            unlabelled.append(f"{what} ({prefix})")

    stopped_by_node: dict[str, str] = {}
    for c in data["candidates"]:
        entry = c["candidate_entry_id"]
        named = set()
        for d in c.get("sample_dispositions", []):
            named.add(d.get("frequency_id"))
            what = f"{entry} sample {d['template_id']}:{d['sample_index']}"
            if d["kind"] == "merged":
                coded(
                    "sample merged into",
                    None if d.get("merged_into_index") is None else "another sample",
                    what,
                )
            elif d["kind"] != "member":
                coded(f"sample {d['kind']}", d.get("reason_code"), what)
        unrecorded = [f for f in c["frequency_ids"] if f not in named]
        if unrecorded:
            unlabelled.append(f"{entry}: {len(unrecorded)} TS rows with no disposition")
        ends = set()
        for d in c.get("endpoint_dispositions", []):
            ends.add(d["frequency_id"])
            what = f"{entry} minimum {d['frequency_id']}"
            if d["kind"] == "dropped":
                coded("minimum dropped", d.get("reason_code"), what)
            elif d["kind"] == "superseded_by_push":
                coded(
                    "minimum",
                    "superseded_by_push" if d.get("superseded_by_frequency_id") else None,
                    what,
                )
            elif d["kind"] == "not_recorded":
                unlabelled.append(f"{what}: not recorded")
        if [f for f in c["endpoint_frequency_ids"] if f not in ends]:
            unlabelled.append(f"{entry}: minimum rows with no disposition")
        for attempt in c["fallback_attempts"]:
            if attempt["outcome"] != "chosen":
                coded(f"template {attempt['outcome']}", attempt["reason_code"], entry)
        for refusal in c["graft_refusals"]:
            coded("graft refused", refusal["reason_code"], entry)
        if c["stop_reason_code"]:
            stopped_by_node[c["node_id"]] = c["stop_reason_code"]
            found[f"unit stopped: {c['stop_reason_code']}"] += 1
        elif not c["frequency_ids"] and not c.get("sample_dispositions"):
            unlabelled.append(f"{entry}: no TS rows and no stop reason")
    network = data.get("network")
    pruned: dict[str, str] = {}
    for decision in (network or {}).get("pruning", []):
        for node_id in decision["pruned_node_ids"]:
            pruned[node_id] = f"{decision['rule_id']} {decision['reason_code']}"
        if not decision["pruned_node_ids"]:
            found[
                f"pruning rule {decision['rule_id']} pruned nothing: {decision['reason_code']}"
            ] += 1
    for node in (network or {}).get("nodes", []):
        status = node["status"]
        if status == "computed":
            continue
        result = record.nodes.get(node["id"])
        code = (
            pruned.get(node["id"])
            if status == "pruned"
            else stopped_by_node.get(node["id"]) or (None if result is None else result.reason_code)
        )
        coded(f"node {node['id']} {status}", code, f"node {node['id']}")
    for t in data["trajectories"]:
        if t["status"] == "missing":
            coded("trajectory missing", t.get("missing_reason"), t["trajectory_id"])
        elif t["convergence"]["failed_code"]:
            found[f"optimization failed: {t['convergence']['failed_code']}"] += 1
    for f in data["frequencies"]:
        if f["status"] == "failed":
            coded("frequencies failed", f.get("failed_code"), f["frequency_id"])
    for stall in (data.get("run_summary") or {}).get("stalls", []):
        coded("stall", stall.get("code"), f"stall at {stall['node_id']}")
    if unlabelled:
        raise ReviewError(f"items without a label: {unlabelled}")
    return found


def disposition_gate(
    data: Mapping[str, Any], record: SchedulerRun, plan: Mapping[str, Any], page: str
) -> dict[str, Any]:
    """The dispositions check of one run (slice 16): labels, levels, gaps, stalls and cycles.

    Each cycle's own table row must list its ``state_keys`` in order and show its refusal. The
    cycle ring is drawn by ``eta-view.js`` in the browser; this check does not read it, and
    nothing else compares the ring with ``state_keys``.

    Returns:
        The run's non-kept items by label, its candidates' levels and gaps, and its cycles.

    Raises:
        ReviewError: A rule is broken.
    """
    levels = levels_by_entry(data, record)
    energy = energy_level(plan)
    gaps = {}
    for c in data["candidates"]:
        entry = c["candidate_entry_id"]
        if levels[entry] != energy and c["ddG_dagger_kcal_mol"] is not None:
            raise ReviewError(f"{entry} is at {levels[entry]}, not {energy}, and shows a gap")
        gaps[entry] = c["ddG_dagger_kcal_mol"]
    labels = non_kept(data, record)
    missing = Counter(
        t["missing_reason"]
        for t in data["trajectories"]
        if t["status"] == "missing" and t.get("missing_reason")
    )
    for stall in (data.get("run_summary") or {}).get("stalls", []):
        if stall["sample_index"] is not None and stall["stage_kind"] == "constrained_preopt":
            if not missing[stall["code"]]:
                raise ReviewError(f"stalled sample {stall} has no missing trajectory")
            missing[stall["code"]] -= 1
    for label in labels:
        reason = label.rsplit(": ", 1)[-1].split(" ")[-1]
        if label.startswith(("sample excluded", "sample fell")) and reason not in page:
            raise ReviewError(f"the page does not show {label!r}")
    cycles = []
    for cycle in data.get("cycles") or []:
        keys = cycle.get("state_keys")
        if keys is None:
            raise ReviewError(f"cycle {cycle['cycle_id']} has no state_keys")
        table = page.split("<h2>Catalytic cycles</h2>", 1)[1].split("</table>", 1)[0]
        rows = [r for r in table.split("<tr>") if f"<td>{cycle['cycle_id']} (" in r]
        if len(rows) != 1:
            raise ReviewError(f"cycle {cycle['cycle_id']}: {len(rows)} rows in the table, not 1")
        row = rows[0]
        if cycle["refused_reason"] and cycle["refused_reason"] not in row:
            raise ReviewError(f"cycle {cycle['cycle_id']}: the refusal is not shown")
        at = [row.find(f"{key} ") for key in keys]
        if -1 in at or at != sorted(at):
            raise ReviewError(f"cycle {cycle['cycle_id']}: the table is not in state_keys order")
        cycles.append(
            {
                "cycle_id": cycle["cycle_id"],
                "state_keys": keys,
                "refused_reason": cycle["refused_reason"],
            }
        )
    return {
        "non_kept": dict(sorted(labels.items())),
        "levels": levels,
        "energy_level_id": energy,
        "ddG_dagger_kcal_mol": gaps,
        "cycles": cycles,
    }


def data_gate(
    root: Path, names: Sequence[str], *, require_frames: bool = True
) -> dict[str, dict[str, int]]:
    """Frames or a stall label on every trajectory, no missing frequency, embedded bytes equal.

    ``require_frames=False`` is for stub documents whose fake engine stores no frames; a real
    bundle always uses the default.

    Returns:
        Per sub-bundle: stored, labelled-missing and failed-without-frames trajectory counts.

    Raises:
        ReviewError: Naming the sub-bundle and the entry.
    """
    problems = []
    counts: dict[str, dict[str, int]] = {}
    for name in names:
        raw = (root / name / "run_data.json").read_bytes()
        data = json.loads(raw)
        tally = Counter()
        for t in data["trajectories"]:
            if t["status"] == "missing":
                tally["missing_stalled"] += 1
                if t.get("missing_reason") not in STALL_CODES:
                    problems.append((name, t["trajectory_id"], "missing without a stall code"))
            elif not t["frames"]:
                tally["stored_without_frames"] += 1
                if require_frames and not t["convergence"]["failed_code"]:
                    problems.append((name, t["trajectory_id"], "no frames"))
            else:
                tally["stored"] += 1
        for f in data["frequencies"]:
            if f["status"] == "missing":
                problems.append((name, f["frequency_id"], "missing frequency"))
        species = {s["species_id"] for s in data["species"]}
        for entry in [*data["trajectories"], *data["frequencies"]]:
            if entry["species_id"] not in species:
                problems.append((name, entry["species_id"], "missing species"))
        page = (root / name / "index.html").read_bytes()
        match = re.search(
            rb'<script type="application/json" id="run-data">(.*?)</script>', page, re.DOTALL
        )
        if match is None or match.group(1) != raw:
            problems.append((name, "embedded run-data differs from run_data.json"))
        counts[name] = dict(sorted(tally.items()))
    if problems:
        raise ReviewError(f"data gate: {problems}")
    return counts


# --- File gates -------------------------------------------------------------------------------


def network_gate(files: Mapping[str, bytes]) -> dict[str, dict[str, int]]:
    """v0.7.0's network gate, with the Cytoscape files vendored too (R66).

    Raises:
        ReviewError: A Cytoscape file that differs from the packaged one or holds a network
            ``src``/``href``, or v0.7.0's gate on every other file.
    """
    vendored: dict[str, dict[str, int]] = {}
    rest = {}
    problems = []
    for name, body in files.items():
        base = Path(name).name
        if base not in CYTOSCAPE:
            rest[name] = body
            continue
        if v070_review.NETWORK_REFERENCE.search(body):
            problems.append((name, "src/href"))
        if body != (ASSETS_PATH / base).read_bytes():
            problems.append((name, "differs from the packaged asset"))
        vendored[name] = v070_review.network_hits(body)
    if problems:
        raise ReviewError(f"network reference in the bundle: {problems}")
    return {**vendored, **v070_review.network_gate(rest)}


def sink_gate(files: Mapping[str, bytes]) -> None:
    """v0.7.0's sink scan, skipping the Cytoscape files as it skips 3Dmol (R66).

    Raises:
        ReviewError: As v0.7.0's gate.
    """
    v070_review.sink_gate({n: b for n, b in files.items() if Path(n).name not in CYTOSCAPE})


def host_gate(files: Mapping[str, bytes], forbidden: Sequence[str]) -> None:
    """No host data (v0.7.0), no timestamp or message key, and the publish scrub passes.

    Raises:
        ReviewError: Naming the file and the kind of finding (never the value).
    """
    v070_review.host_data_gate(files, v070_review.host_strings(forbidden))
    problems: list[tuple[str, str]] = []
    for name, body in files.items():
        base = Path(name).name
        scrubbed = publish_scrub.scan(f"tests/candidate_outputs/v0.8.0/{REVIEW}/{name}", body)
        problems.extend((name, f"publish scrub {category}") for category in scrubbed)
        if base in (*v070_review.VENDORED, *CYTOSCAPE):
            continue
        if TIMESTAMP.search(body):
            problems.append((name, "timestamp"))
        if base == "run_data.json" and (keys := _keys(json.loads(body)) & MESSAGE_KEYS):
            problems.append((name, f"keys {sorted(keys)}"))
    if problems:
        raise ReviewError(f"host data in the bundle: {problems}")


def _keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value).union(*(_keys(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(_keys(v) for v in value))
    return set()


def file_count_gate(root: Path, names: Sequence[str]) -> dict[str, int]:
    """Each sub-bundle's manifest verifies and lists 7 files with a network, 5 without (R66).

    Raises:
        ReviewError: A manifest mismatch or another count.
    """
    counts = {}
    for name in names:
        counts[name] = v070_review.manifest_gate(root / name)
        data = json.loads((root / name / "run_data.json").read_bytes())
        wanted = FILES_WITH_NETWORK if data.get("network") else FILES_WITHOUT_NETWORK
        if counts[name] != wanted:
            raise ReviewError(f"{name} holds {counts[name]} files, expected {wanted}")
    return counts


# --- The root page ----------------------------------------------------------------------------


def _text(value: object) -> str:
    return v070_review._text(value)


def _table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    head = "".join(f"<th>{_text(h)}</th>" for h in headers)
    body = "".join(f"<tr>{''.join(f'<td>{c}</td>' for c in row)}</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _dft_section(g9: Mapping[str, Any]) -> str:
    reported = g9["reported"]
    barrier, liu = reported["barrier"], reported["liu_barrier"]
    minus = reported["barrier_minus_liu_kcal_mol"]
    low, high = reported["window_dG_dagger_1M_kcal_mol"]
    rows = [
        [
            _text(label),
            f"{barrier[key]:.3f}",
            f"{liu[key]:.3f}",
            f"{minus[key]:+.3f}",
        ]
        for key, label in (
            ("dG_dagger_1M_kcal_mol", "\u0394G\u2021 (1 M), kcal/mol"),
            ("dG_dagger_1atm_kcal_mol", "\u0394G\u2021 (1 atm), kcal/mol"),
        )
    ]
    member = reported["lowest_uma_member"]
    return (
        "<h2>DFT refinement of TS1a_n (M06-2X/6-31G(d), Cartesian d)</h2>"
        f"{_table(['Quantity', 'eta', 'Liu 2013', 'eta - Liu'], rows)}"
        f"<p>Window [{low}, {high}] kcal/mol (1 M): "
        f"{'inside' if reported['inside_window_bool'] else 'OUTSIDE'} (reported, not gated). "
        f"G9 gates: {_text(g9['gated']['status'])}. Lowest UMA member index "
        f"{member['index']} ({_text(member['source'])}) of {member['n_members']}; PM4 refined "
        "index 0 (reported, not gated).</p>"
    )


def _hf13_section(g11: Mapping[str, Any]) -> str:
    r = g11["reported"]
    rows = [
        [
            _text(name),
            str(run["n_stalls"]),
            f"{run['time_lost_to_stalls_s']:.1f}",
            _text(
                ", ".join(
                    f"{kind} {gap:.2f}"
                    for kind, gap in sorted(run["max_completed_gap_s_by_budget_kind"].items())
                )
            ),
        ]
        for name, run in g11["runs"].items()
    ]
    return (
        "<h2>HF-13 stall cure (UMA, TS1b_x graft)</h2>"
        f"<p>{r['n_commands_completed']} of {r['n_commands']} commands completed; "
        f"{r['n_runs_with_a_stall']} with a stall ({r['n_stalls']} stalls over "
        f"{r['n_samples_drawn']} samples drawn); {r['time_lost_to_stalls_s']:.1f} s lost; "
        f"G11 gates: {_text(g11['status'])}. Gaps are harness-measured, not from the records."
        "</p>"
        f"{_table(['Run', 'Stalls', 'Time lost / s', 'Max completed gap / s'], rows)}"
    )


def root_page(
    root: Path,
    runs: Sequence[str],
    labels: Mapping[str, Mapping[str, int]],
    g9: Mapping[str, Any],
    g11: Mapping[str, Any],
    stalls: Mapping[str, Any],
) -> str:
    """The static root page: one row per run, no script, DOIs without links."""
    rows = []
    total = 0
    documents = []
    for run in runs:
        data = json.loads((root / run / "run_data.json").read_bytes())
        documents.append(data)
        group, note = GROUPS[run]
        counts = v070_review.gate_counts(data)
        size = v070_review.bundle_bytes(root / run)
        total += size
        nodes = (data.get("network") or {}).get("nodes", [])
        units = "".join(f"<p>{_text(c['candidate_entry_id'])}</p>" for c in data["candidates"])
        items = "".join(
            f"<p>{count} \u00d7 {_text(label)}</p>" for label, count in labels[run].items()
        )
        rows.append(
            [
                f'<a href="{_text(run)}/index.html">{_text(run)}</a>',
                _text(group) + (f"<p>{_text(note)}</p>" if note else ""),
                f"{units}<p>{len(nodes)} network nodes</p>",
                f"GFN2 {v070_review._pair(counts['gated'])}; UMA/other "
                f"{v070_review._pair(counts['reported'])}; record "
                f"{v070_review._pair(counts['record'])}",
                items or "none",
                v070_review._strides_cell(data),
                str(size),
            ]
        )
    citations = "".join(f"<li>{_text(v)}</li>" for v in CITATIONS.values())
    codes = ", ".join(f"{code} {n}" for code, n in stalls["by_code"].items() if n) or "none"
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"{v070_review.CSP_META}\n"
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>eta-rxncat v0.8.0 review</title>\n<style>"
        "body{font-family:system-ui,sans-serif;margin:1.5em;color:#111;background:#fff}"
        "table{border-collapse:collapse;margin:0.5em 0}"
        "th,td{border:1px solid #999;padding:0.25em 0.6em;text-align:left;vertical-align:top}"
        "</style>\n</head>\n<body>\n<h1>eta-rxncat v0.8.0 review bundle</h1>\n"
        "<p>One row per E2E run; open a link to review it. Each run page has the network view, "
        "static tables, and the trajectory and frequency views. "
        f"{_text(v070_review.decimation_statement(documents))}</p>\n"
        "<p>Not bundled: " + _text(", ".join(NOT_BUNDLED)) + " (one graft relaxation each, no "
        "scheduler run). No run here declares a catalytic cycle. UMA gates are reported, never "
        f"gated. Stall count over {stalls['n_runs_counted']} runs: {stalls['stall_count']} "
        f"({_text(codes)}).</p>\n"
        f"{_dft_section(g9)}\n{_hf13_section(g11)}\n<h2>Runs</h2>\n"
        + _table(
            [
                "Run",
                "Group",
                "Units",
                "Gates",
                "Not kept (labelled)",
                "Trajectories",
                "Bytes",
            ],
            rows,
        )
        + f"\n<p>Total over {len(rows)} sub-bundles: {total} bytes.</p>\n"
        "<h2>References</h2>\n<p>Free energies, and so every \u0394G\u2021 and "
        "\u0394\u0394G\u2021 here and in the run pages, are quasi-RRHO (Grimme 2012).</p>\n"
        f"<ul>{citations}</ul>\n</body>\n</html>\n"
    )


# --- Build and copy ---------------------------------------------------------------------------


def build(candidates: Path, scratch: Path, *, require_frames: bool = True) -> dict[str, Any]:
    """Write every sub-bundle, the root page and the manifest in ``scratch`` and gate them.

    Raises:
        ReviewError: A refused root or a failed gate.
    """
    v070_review.require_fresh(scratch)
    files = Candidates(candidates)
    present = {p.name for p in candidates.iterdir() if p.is_dir()} - {REVIEW}
    expected = {*RUNS, *NOT_BUNDLED}
    if present != expected:
        raise ReviewError(f"runs on disk differ from the expected: {sorted(present ^ expected)}")
    scratch.mkdir(parents=True, exist_ok=True)
    records: dict[str, SchedulerRun] = {}
    report: dict[str, Any] = {"runs": {}}
    labels: dict[str, dict[str, int]] = {}
    for run in RUNS:
        raw = files.bytes(f"{run}/run_data.json")
        records[run] = files.run(run)
        plan_run = "t4_unmapped.xtb" if run in KILL_RUNS else run
        plan = files.json(f"{plan_run}/plan.json")
        write_review_bundle(RunData.model_validate_json(raw), scratch / run)
        if (scratch / run / "run_data.json").read_bytes() != raw:
            raise ReviewError(f"{run}: the bundled run_data.json is not the run's bytes")
        data = json.loads(raw)
        page = (scratch / run / "index.html").read_text(encoding="utf-8")
        found = disposition_gate(data, records[run], plan, page)
        labels[run] = found["non_kept"]
        report["runs"][run] = {
            **found,
            "strides": v070_review.stride_table(data),
            "candidates": len(data["candidates"]),
            "trajectories": len(data["trajectories"]),
            "frequencies": len(data["frequencies"]),
            "network_nodes": len((data.get("network") or {}).get("nodes", [])),
        }
    stalls = stall_block(records)
    page = root_page(scratch, RUNS, labels, g9_block(files), g11_block(files), stalls)
    (scratch / "index.html").write_bytes(page.encode("utf-8"))
    root_sha = v070_review.write_root_manifest(scratch)
    names = list(RUNS)
    listed = file_count_gate(scratch, names)
    listed["<root>"] = v070_review.manifest_gate(scratch)
    sizes = v070_review.size_gate(scratch, names, BUNDLE_BYTE_LIMIT)
    data_counts = data_gate(scratch, names, require_frames=require_frames)
    statement = v070_review.intro_gate(scratch, names)
    on_disk = {
        p.relative_to(scratch).as_posix(): p.read_bytes() for p in v070_review._files(scratch)
    }
    host_gate(on_disk, [str(candidates), str(scratch)])
    vendored = network_gate(on_disk)
    sink_gate(on_disk)
    pages = v070_review.csp_gate(on_disk)
    report.update(
        stalls=stalls,
        manifest_files=listed,
        sub_bundle_bytes=sizes,
        total_bytes=v070_review.bundle_bytes(scratch),
        limit_bytes=BUNDLE_BYTE_LIMIT,
        data_counts=data_counts,
        decimation_statement=statement,
        files_scanned=len(on_disk),
        vendored_network_literals=vendored,
        html_pages_with_csp=pages,
        root_manifest_sha256=root_sha,
    )
    return report


def main(argv: list[str]) -> int:
    """``build`` or ``copy``; return 0, 1 on a refusal, or 2 on a usage error."""
    try:
        if len(argv) == 4 and argv[0] == "build":
            report = build(Path(argv[1]), Path(argv[2]))
            Path(argv[3]).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
            print(
                f"built {len(report['runs'])} sub-bundles, {report['total_bytes']} bytes, "
                f"root manifest {report['root_manifest_sha256']}; all gates passed"
            )
            return 0
        if len(argv) == 3 and argv[0] == "copy":
            n = v070_review.copy_tree_checked(Path(argv[1]), Path(argv[2]))
            print(f"copied {n} files, each checked against the manifest")
            return 0
    except (ReviewError, ValueError) as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
