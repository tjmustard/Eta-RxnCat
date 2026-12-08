"""Re-pin the five toy-plan snapshots to exactly the ``pin_diff.py`` diff (OPR.0.10.4.9).

    python3 repin.py            # writes the snapshot files and the sha constants, prints old -> new

A snapshot keeps every byte it has except the leaves ``pin_diff.py`` lists as moved: where a live
float is within 1e-12 (relative) of the snapshot's, the snapshot's float stays. Files are canonical
JSON (sorted keys, compact separators), as they are today. orch-lead approved this re-pin on 12-08
03:28 for causes 1 to 3 of ``pin_diff.tsv``. Run ``pin_diff.py`` again afterwards: no path moves.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pin_diff as D

ORCH = D.ROOT / "tests" / "unit" / "orchestrator"
KEEP = {"eta_version"}  # a record names the eta that wrote it; the test sets it, the file keeps its own


def adopt(live: Any, old: Any) -> Any:
    """``live``, with the snapshot's own value wherever it is the same leaf within 1e-12."""
    if isinstance(live, dict) and isinstance(old, dict):
        return {
            k: (old[k] if k in KEEP and k in old else adopt(v, old.get(k, None)) if k in old else v)
            for k, v in live.items()
        }
    if isinstance(live, list) and isinstance(old, list) and len(live) == len(old):
        return [adopt(a, b) for a, b in zip(live, old, strict=True)]
    if isinstance(live, float) and isinstance(old, float):
        return old if abs(live - old) <= 1e-12 * max(1.0, abs(old)) else live
    return live


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def main() -> None:
    plans: list[tuple[str, str, str, Path, bytes]] = []
    for which, names in (("ne", sorted(D.ne.PINS)), ("pc", sorted(D.pc.PROJECTION_SHA256))):
        for name in names:
            for part, file, live, old in D.pairs(name, which):
                before = hashlib.sha256(file.read_bytes()).hexdigest()
                merged = adopt(live, old)
                if "eta_version" in merged:  # the file keeps the version it was taken at
                    merged["eta_version"] = json.loads(file.read_bytes())["eta_version"]
                plans.append((which, name, part, file, canonical(merged), before))  # type: ignore[arg-type]
    for which, name, part, file, data, before in plans:  # type: ignore[misc]
        after = hashlib.sha256(data).hexdigest()
        file.write_bytes(data)
        test = ORCH / ("test_no_embedding_plan.py" if which == "ne" else "test_plan_compat_v090.py")
        text = test.read_text()
        assert text.count(before) == 1, (file.name, before)
        test.write_text(text.replace(before, after))
        print(f"{file.name}\t{before}\t{after}")


if __name__ == "__main__":
    main()
