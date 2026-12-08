"""Rebuild an external-SI case's graph from its committed skeleton and the user's SI xyz files.

Usage::

    uv run --no-sync python tests/e2e/build_case_graph.py <case dir>

A case with ``si.sha256`` keeps its coordinates outside the repository (``ETA_RXNCAT_SI_DIR``).
The graph file such a case lists, for example ``graph/nhc.graph.yaml``, holds coordinates, so it
is not committed either. What is committed is ``graph/<name>.skeleton.yaml``: the graph with every
``coordinates`` value replaced by ``si_source: {file, order}``, where ``order[i]`` is the row of
``file`` that template atom ``i`` takes. This step fills the skeleton from the SI xyz files (each
sha256-checked against ``si.sha256``) and writes ``$ETA_RXNCAT_SI_DIR/<case>/graph/<name>.yaml``.

It is a step the user runs once, not a test fixture: a fixture would write into the user's
directory without being asked. It writes nothing unless the output's sha256 equals the manifest's
line, and it leaves a matching file unchanged. Coordinates are rounded to 6 decimals, as the
graph has always carried them. It prints no coordinate.

Exit codes: 0 built or already built; 1 refused (the output would not match the manifest);
2 SI not supplied, a file missing, a wrong sha256, or a bad skeleton.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Any

import yaml

from eta_rxncat.casestudy.si import (
    MANIFEST,
    SIDataError,
    external_location,
    read_manifest,
    resolve_case_file,
)

_GRAPH_SUFFIX = ".graph.yaml"
_SKELETON_SUFFIX = ".skeleton.yaml"  # ``graph/nhc.graph.yaml`` -> ``graph/nhc.graph.skeleton.yaml``
_DECIMALS = 6


class _Dumper(yaml.SafeDumper):
    """Block mappings, flow sequences of scalars, as the case graphs have always been written."""


_Dumper.add_representer(
    dict, lambda d, v: d.represent_mapping("tag:yaml.org,2002:map", v, flow_style=False)
)


class BuildRefused(Exception):
    """The graph that would be written does not equal the manifest's pin."""


def _rows(case_dir: Path, name: str) -> tuple[list[str], list[list[float]]]:
    """Symbols and rows of an SI xyz file, read through the resolver (sha256-checked)."""
    path = resolve_case_file(case_dir / name)
    lines = path.read_text(encoding="utf-8").splitlines()[2:]
    split = [line.split() for line in lines]
    return (
        [row[0] for row in split],
        [[round(float(v), _DECIMALS) for v in row[1:4]] for row in split],
    )


def render(case_dir: Path, skeleton: Path) -> str:
    """The graph text: the skeleton's leading comments, then the filled graph.

    Raises:
        SIDataError: An SI file that is not supplied or not the pinned bytes.
        ValueError: A skeleton that does not describe a permutation of its file's rows.
    """
    text = skeleton.read_text(encoding="utf-8")
    header = "".join(line for line in text.splitlines(keepends=True) if line.startswith("#"))
    data: Any = yaml.safe_load(text)
    cache: dict[str, tuple[list[str], list[list[float]]]] = {}
    for node in data["nodes"]:
        for template in node["templates"]:
            for component in template["components"]:
                state = component["state"]
                source = state["si_source"]
                symbols, rows = cache.setdefault(source["file"], _rows(case_dir, source["file"]))
                order = source["order"]
                if sorted(order) != list(range(len(rows))) or len(order) != len(state["symbols"]):
                    raise ValueError(f"{node['id']}: si_source.order is not a permutation")
                if [symbols[j] for j in order] != state["symbols"]:
                    raise ValueError(f"{node['id']}: symbols differ from {source['file']}")
                component["state"] = {
                    ("coordinates" if key == "si_source" else key): (
                        [rows[j] for j in order] if key == "si_source" else value
                    )
                    for key, value in state.items()
                }
    body = yaml.dump(
        data,
        Dumper=_Dumper,
        sort_keys=False,
        width=100,
        allow_unicode=True,
        default_flow_style=None,
    )
    return header + body


def build(case_dir: Path) -> tuple[Path, str]:
    """Build every graph the case lists; return the last output path and a status word.

    Raises:
        SIDataError: An SI file that is not supplied or not the pinned bytes.
        BuildRefused: The output's sha256 is not the manifest's.
        FileNotFoundError: A listed graph without a committed skeleton.
    """
    pins = read_manifest(case_dir)
    graphs = [rel for rel in pins if rel.endswith(_GRAPH_SUFFIX)]
    if not graphs:
        raise FileNotFoundError(f"{case_dir / MANIFEST} lists no *{_GRAPH_SUFFIX} file")
    out = case_dir
    status = "unchanged"
    for rel in graphs:
        skeleton = case_dir / (rel[: -len(".yaml")] + _SKELETON_SUFFIX)
        if not skeleton.is_file():
            raise FileNotFoundError(f"{skeleton}: no committed skeleton for {rel}")
        out = external_location(case_dir, rel)
        if out.is_file() and hashlib.sha256(out.read_bytes()).hexdigest() == pins[rel]:
            continue
        text = render(case_dir, skeleton)
        found = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if found != pins[rel]:
            raise BuildRefused(
                f"{rel}: the rebuilt graph has sha256 {found}, si.sha256 pins {pins[rel]}; "
                "nothing written"
            )
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        status = "built"
    return out, status


def main(argv: list[str] | None = None) -> int:
    """Parse the arguments, build, and return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("case_dir", type=Path, help="the case directory (it holds si.sha256)")
    args = parser.parse_args(argv)
    case_dir = args.case_dir.resolve()
    try:
        out, status = build(case_dir)
    except BuildRefused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    except (SIDataError, FileNotFoundError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"{status}: {out.name} (sha256 matches {MANIFEST})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
