r"""The v0.9.0 review bundle over every five-tier E2E run (slice 06, mission R23-R25, M-7).

Usage::

    uv run python tests/e2e/review_v090.py build <root> <stores.json> <scratch> <report.json>
    uv run python tests/e2e/review_v090.py copy <scratch> <destination>

``<candidates_root>`` holds one ``<tier>.<engine>/`` directory per tier x engine (the five-tier
harness layout); each has ``runs/<label>/{plan.json,scheduler_run.json}``. ``<stores.json>`` maps
each ``<tier>.<engine>`` to the scratch store its runs wrote. ``build`` exports every run from its
record and store (``export_scheduler_run``), writes one sub-bundle per run (topology, conformer and
mode-table views live), a static root page and ``MANIFEST.sha256`` in ``<scratch>``, runs every gate
on the files and writes the report. ``copy`` copies the gated scratch tree byte for byte into a
fresh destination (``tests/candidate_outputs/v0.9.0/review``). Both roots must be absent or empty;
nothing is wiped.

The gates are v0.8.0's (``review_v080``, which wraps v0.7.0's): the CSP gate, the network and sink
scans with the vendored 3Dmol and Cytoscape files, manifests, sizes, the data gate (a trajectory has
frames, or its stall or failure is labelled), the dispositions check and the host-data gate, which
also runs the publish scrub with this release's path.

Structures, windows and reference barriers: Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013,
135, 15642, DOI 10.1021/ja408437u; Tier 5: Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI
10.1021/ja0464746. Quasi-RRHO free energies, and so every dG-dagger and ddG-dagger: Grimme, Chem.
Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.
"""

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import review_v070 as v070_review
import review_v080 as v080_review
from review_v070 import ReviewError

from eta_rxncat.core import RunPlan, SchedulerRun
from eta_rxncat.review import export_scheduler_run, write_review_bundle
from eta_rxncat.review.bundle import BUNDLE_BYTE_LIMIT
from eta_rxncat.store import ArtifactStore

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import publish_scrub  # noqa: E402

CANDIDATE_PATH = "tests/candidate_outputs/v0.9.0"
"""How a bundle file is named to the publish scrub."""

TIERS = ("t1", "t2", "t3", "t4", "t5")
ENGINES = ("gfn2", "uma")
TIER_TITLES = {
    "t1": "Tier 1: Diels-Alder, no catalyst",
    "t2": "Tier 2: cyclopropene + cyclopentadiene (gas, solvated)",
    "t3": "Tier 3: TS1a_n and TS1b_n barriers",
    "t4": "Tier 4: endo/exo selectivity, unmapped and pruned",
    "t5": "Tier 5: nitroso-aldol cycle, one run per TS node",
}
CITATIONS = {
    "liu_2013": "Liu, Paton, Kim, Liang, Houk, J. Am. Chem. Soc. 2013, 135, 15642, DOI "
    "10.1021/ja408437u",
    "cheong_houk_2004": "Cheong, Houk, J. Am. Chem. Soc. 2004, 126, 13912, DOI 10.1021/ja0464746",
    "grimme_2012": "Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497",
}
"""The papers behind the numbers the root page shows."""


def run_names(candidates: Path) -> list[tuple[str, str, str, str]]:
    """Every ``(sub-bundle name, tier, engine, run label)`` under the candidate root.

    Raises:
        ReviewError: A tier x engine directory is missing, or a run lacks its plan or record.
    """
    out = []
    for tier in TIERS:
        for engine in ENGINES:
            base = candidates / f"{tier}.{engine}" / "runs"
            if not base.is_dir():
                raise ReviewError(f"no runs directory for {tier}.{engine}")
            for run_dir in sorted(p for p in base.iterdir() if p.is_dir()):
                for need in ("plan.json", "scheduler_run.json"):
                    if not (run_dir / need).is_file():
                        raise ReviewError(f"{tier}.{engine}/{run_dir.name} lacks {need}")
                out.append((f"{tier}.{engine}__{run_dir.name}", tier, engine, run_dir.name))
    return out


def host_gate(files: Mapping[str, bytes], forbidden: Sequence[str]) -> None:
    """No host data, no timestamp or message key, and the publish scrub passes (v0.9.0 path).

    Raises:
        ReviewError: Naming the file and the kind of finding (never the value).
    """
    v070_review.host_data_gate(files, v070_review.host_strings(forbidden))
    problems: list[tuple[str, str]] = []
    for name, body in files.items():
        base = Path(name).name
        scrubbed = publish_scrub.scan(f"{CANDIDATE_PATH}/review/{name}", body)
        problems.extend((name, f"publish scrub {category}") for category in scrubbed)
        if base in (*v070_review.VENDORED, *v080_review.CYTOSCAPE):
            continue
        if v080_review.TIMESTAMP.search(body):
            problems.append((name, "timestamp"))
        if base == "run_data.json":
            keys = v080_review._keys(json.loads(body)) & v080_review.MESSAGE_KEYS
            if keys:
                problems.append((name, f"keys {sorted(keys)}"))
    if problems:
        raise ReviewError(f"host data in the bundle: {problems}")


def _table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    return v080_review._table(headers, rows)


def root_page(root: Path, names: Sequence[tuple[str, str, str, str]]) -> str:
    """The static root page: one row per run, no script, DOIs without links."""
    text = v070_review._text
    rows = []
    documents = []
    total = 0
    for name, tier, engine, label in names:
        data = json.loads((root / name / "run_data.json").read_bytes())
        documents.append(data)
        size = v070_review.bundle_bytes(root / name)
        total += size
        counts = v070_review.gate_counts(data)
        units = "".join(f"<p>{text(c['candidate_entry_id'])}</p>" for c in data["candidates"])
        nodes = (data.get("network") or {}).get("nodes", [])
        rows.append(
            [
                f'<a href="{text(name)}/index.html">{text(name)}</a>',
                text(TIER_TITLES[tier]),
                text(engine),
                text(label),
                f"{units}<p>{len(nodes)} network nodes</p>",
                f"GFN2 {v070_review._pair(counts['gated'])}; UMA/other "
                f"{v070_review._pair(counts['reported'])}; record "
                f"{v070_review._pair(counts['record'])}",
                v070_review._strides_cell(data),
                str(size),
            ]
        )
    citations = "".join(f"<li>{text(v)}</li>" for v in CITATIONS.values())
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"{v070_review.CSP_META}\n"
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>eta-rxncat v0.9.0 review</title>\n<style>"
        "body{font-family:system-ui,sans-serif;margin:1.5em;color:#111;background:#fff}"
        "table{border-collapse:collapse;margin:0.5em 0}"
        "th,td{border:1px solid #999;padding:0.25em 0.6em;text-align:left;vertical-align:top}"
        "</style>\n</head>\n<body>\n<h1>eta-rxncat v0.9.0 review bundle</h1>\n"
        "<p>One row per five-tier E2E run, both engines; open a link to review it. Each run page "
        "has the network view, static tables, and the trajectory, frequency and mode views. "
        f"{text(v070_review.decimation_statement(documents))}</p>\n"
        "<p>UMA gates are the gated rows for the windows scoped to UMA; GFN2 misses are reported "
        "(ADR-0047). Tier 5's proline pair is report-only on both engines.</p>\n<h2>Runs</h2>\n"
        + _table(
            ["Run", "Tier", "Engine", "Label", "Units", "Gates", "Trajectories", "Bytes"], rows
        )
        + f"\n<p>Total over {len(rows)} sub-bundles: {total} bytes.</p>\n"
        "<h2>References</h2>\n<p>Free energies, and so every ΔG‡ and "
        "ΔΔG‡ here and in the run pages, are quasi-RRHO (Grimme 2012).</p>\n"
        f"<ul>{citations}</ul>\n</body>\n</html>\n"
    )


def build(
    candidates: Path, stores: Mapping[str, Path], scratch: Path, *, require_frames: bool = True
) -> dict[str, Any]:
    """Write every sub-bundle, the root page and the manifest in ``scratch`` and gate them.

    Raises:
        ReviewError: A refused root, a missing store or a failed gate.
    """
    v070_review.require_fresh(scratch)
    names = run_names(candidates)
    scratch.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {"runs": {}}
    for name, tier, engine, label in names:
        store_path = stores.get(f"{tier}.{engine}")
        if store_path is None or not store_path.is_file():
            raise ReviewError(f"no store for {tier}.{engine}")
        run_dir = candidates / f"{tier}.{engine}" / "runs" / label
        run = SchedulerRun.model_validate_json((run_dir / "scheduler_run.json").read_text())
        plan = RunPlan.model_validate_json((run_dir / "plan.json").read_text())
        with ArtifactStore(store_path) as store:
            data = export_scheduler_run(run, plan, store)
        write_review_bundle(data, scratch / name)
        run_data = json.loads((scratch / name / "run_data.json").read_bytes())
        page = (scratch / name / "index.html").read_text(encoding="utf-8")
        found = v080_review.disposition_gate(
            run_data, run, json.loads((run_dir / "plan.json").read_text()), page
        )
        report["runs"][name] = {
            **found,
            "strides": v070_review.stride_table(run_data),
            "candidates": len(run_data["candidates"]),
            "trajectories": len(run_data["trajectories"]),
            "frequencies": len(run_data["frequencies"]),
            "network_nodes": len((run_data.get("network") or {}).get("nodes", [])),
        }
    page = root_page(scratch, names)
    (scratch / "index.html").write_bytes(page.encode("utf-8"))
    root_sha = v070_review.write_root_manifest(scratch)
    subs = [n[0] for n in names]
    listed = v080_review.file_count_gate(scratch, subs)
    listed["<root>"] = v070_review.manifest_gate(scratch)
    sizes = v070_review.size_gate(scratch, subs, BUNDLE_BYTE_LIMIT)
    data_counts = v080_review.data_gate(scratch, subs, require_frames=require_frames)
    statement = v070_review.intro_gate(scratch, subs)
    on_disk = {
        p.relative_to(scratch).as_posix(): p.read_bytes() for p in v070_review._files(scratch)
    }
    host_gate(on_disk, [str(candidates), str(scratch), *map(str, stores.values())])
    vendored = v080_review.network_gate(on_disk)
    v080_review.sink_gate(on_disk)
    pages = v070_review.csp_gate(on_disk)
    report.update(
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
        if len(argv) == 5 and argv[0] == "build":
            raw = json.loads(Path(argv[2]).read_text())
            stores = {k: Path(v) for k, v in raw.items()}
            report = build(Path(argv[1]), stores, Path(argv[3]))
            Path(argv[4]).write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
            print(
                f"built {len(report['runs'])} sub-bundles, {report['total_bytes']} bytes, "
                f"root manifest {report['root_manifest_sha256']}; all gates passed"
            )
            return 0
        if len(argv) == 3 and argv[0] == "copy":
            n = v070_review.copy_tree_checked(Path(argv[1]), Path(argv[2]))
            print(f"copied {n} files, each checked against the manifest")
            return 0
    except (ReviewError, ValueError, OSError) as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
