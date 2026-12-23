"""The numbers of an old fixture, without its geometry (v0.10.7 slice 06, R23, R24).

The 97 fixtures of v0.3.0 to v0.9.0 held geometry from the papers (Liu 2013, Cheong 2004). A JSON
file among them becomes ``<name>.numbers.json`` beside it: the document as it was, with every
coordinate array and every XYZ text replaced by a marker that says how many rows it held, plus a
``numbers_of`` block with the original's name, sha256 and git blob id. The old name is not used
again. Nothing here reads a coordinate to print it.

    python3 tests/e2e/old_numbers.py make <file.json>...
        # writes <name>.numbers.json beside each
    python3 tests/e2e/old_numbers.py make --drop-frequency-lists <file.json>...
        # the 18 that scan as hits
    python3 tests/e2e/old_numbers.py check <file.numbers.json>...
        # exit 1 if one still holds geometry
"""

import hashlib
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

SCRIPT = "tests/e2e/old_numbers.py"
XYZ_ROW = re.compile(r"^\s*[A-Z][a-z]?\s+-?\d+\.\d+\s+-?\d+\.\d+\s+-?\d+\.\d+", re.MULTILINE)
MARKER = "<geometry removed: {rows} rows>"
FREQUENCY_LISTS = ("frequencies_cm1", "lowest_frequencies_cm1")
DROPPED_NOTE = "private scan: frequency triples match the fingerprint set"


def numbers_name(path: Path) -> Path:
    """``plan.json`` -> ``plan.numbers.json``; the old name stays unused."""
    return path.with_name(path.name.removesuffix(".json") + ".numbers.json")


def is_coordinate_rows(value: Any) -> bool:
    """At least three rows of three numbers, one of them a float (index triples stay)."""
    if not isinstance(value, list) or len(value) < 3:
        return False
    for row in value:
        if not (isinstance(row, list) and len(row) == 3):
            return False
        if not all(isinstance(x, int | float) and not isinstance(x, bool) for x in row):
            return False
    return any(isinstance(x, float) for row in value for x in row)


def strip(value: Any, path: str, removed: dict[str, int], drop_lists: bool = False) -> Any:
    """The value with geometry replaced by markers; ``removed`` counts the markers per path.

    With ``drop_lists`` the two frequency lists are dropped too (the private scan reads three
    consecutive numbers as a row, and eta's own old outputs are in its fingerprint set). What
    they proved stays as scalars that cannot form a triple: ``n_imaginary`` and
    ``lowest_frequency_cm1``, one value each, where the entry did not already carry them.
    """
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            if drop_lists and k in FREQUENCY_LISTS and isinstance(v, list) and v:
                out[f"{k}_dropped"] = DROPPED_NOTE
                removed[f"{path}/{k}"] = removed.get(f"{path}/{k}", 0) + 1
                out.setdefault("lowest_frequency_cm1", min(v))
                if k == "frequencies_cm1":
                    out.setdefault("n_imaginary", sum(1 for x in v if x < 0))
                continue
            out[k] = strip(v, f"{path}/{k}", removed, drop_lists)
        return out
    if is_coordinate_rows(value):
        removed[path] = removed.get(path, 0) + 1
        return MARKER.format(rows=len(value))
    if isinstance(value, list):
        return [strip(v, f"{path}[]", removed, drop_lists) for v in value]
    if isinstance(value, str):
        rows = len(XYZ_ROW.findall(value))
        if rows >= 3:
            removed[path] = removed.get(path, 0) + 1
            return MARKER.format(rows=rows)
    return value


def git_blob_id(data: bytes) -> str:
    """Git's blob id of ``data``."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def numbers_of(path: Path, drop_lists: bool = False) -> dict[str, Any]:
    """The numbers document of one JSON fixture (a dict at the top)."""
    raw = path.read_bytes()
    document = json.loads(raw)
    if not isinstance(document, dict):
        raise ValueError(f"{path.name}: the top of the document is not an object")
    if "numbers_of" in document:
        raise ValueError(f"{path.name}: already a numbers document")
    removed: dict[str, int] = {}
    body = strip(document, "", removed, drop_lists)
    body["numbers_of"] = {
        "original": path.name,
        "original_sha256": hashlib.sha256(raw).hexdigest(),
        "original_blob_id": git_blob_id(raw),
        "geometry_removed_at": dict(sorted(removed.items())),
        "script": SCRIPT,
    }
    if drop_lists:
        body["numbers_of"]["frequency_lists_dropped"] = DROPPED_NOTE
    return body


def render(document: dict[str, Any]) -> str:
    """The bytes the script writes."""
    return json.dumps(document, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def holds_geometry(value: Any) -> bool:
    """Whether a document still holds a coordinate array or an XYZ text."""
    if isinstance(value, dict):
        return any(holds_geometry(v) for v in value.values())
    if is_coordinate_rows(value):
        return True
    if isinstance(value, list):
        return any(holds_geometry(v) for v in value)
    return isinstance(value, str) and len(XYZ_ROW.findall(value)) >= 3


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``make`` or ``check``."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in ("make", "check"):
        print(__doc__)
        return 2
    mode = args[0]
    drop_lists = "--drop-frequency-lists" in args
    names = [Path(a) for a in args[1:] if a != "--drop-frequency-lists"]
    bad = 0
    for path in names:
        if mode == "make":
            numbers_name(path).write_text(render(numbers_of(path, drop_lists)), encoding="utf-8")
        else:
            document = json.loads(path.read_text(encoding="utf-8"))
            if holds_geometry(document) or "numbers_of" not in document:
                print(f"{path}: not a numbers document")
                bad += 1
    print(f"{mode}: {len(names)} files, {bad} refused")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
