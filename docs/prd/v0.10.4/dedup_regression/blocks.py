"""Slice 08's four stored blocks through the WIRED pairing path (OPR.0.10.4.9, inventory item d).

    python3 blocks.py <block name>        e.g. "NHC TS5RR"; run it through the host line

Each block is deduplicated the way a TS site now does it: ``EnsemblePairing.build`` over the saddle
and every member (guard B and B_H, then the free-rotor set), and a greedy first-kept pass with
``EnsemblePairing.compare(kept, member, 0.125, "lt")``. The kept count must be slice 11's page:
NHC 51, CPA 17, Ru TS_cis 24, Ru TS_trans 13; a difference exits 2 with the numbers. The result
fields (not file bytes: the timing fields differ run to run) go to
``<scratch>/v0104-s09/blocks_<slug>.json``. Nothing here is third-party code.
"""

import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "docs" / "prd" / "v0.10.4" / "pairing_measure"))

from common import BLOCKS, SCRATCH, load  # noqa: E402

from eta_rxncat.conformers import pairing as P  # noqa: E402

EXPECTED = {"NHC TS5RR": 51, "CPA TS-1-major": 17, "Ru TS_cis": 24, "Ru TS_trans": 13}
THRESHOLD = 0.125
OUT = SCRATCH / "v0104-s09"


def main(name: str) -> int:
    block = load(name)
    t0 = time.time()
    pairing = P.EnsemblePairing.build(block.symbols, block.bonds, [block.saddle, *block.coords])
    assert pairing is not None
    kept: list[int] = []
    merges: list[list[object]] = []
    for member, coords in enumerate(block.coords):
        for other in kept:
            found = pairing.compare(block.coords[other], coords, THRESHOLD, "lt")
            if found.same:
                merges.append([other, member, found.pair.rmsd, found.pair.max_displacement])
                break
        else:
            kept.append(member)
    wall = time.time() - t0
    record = pairing.record().model_dump()
    result = {
        "block": name,
        "block_sha256": block.sha256,
        "members": len(block.coords),
        "kept": len(kept),
        "expected": EXPECTED[name],
        "kept_indices": kept,
        "merges": merges,
        "pairing": record,
        "wall_s": wall,
        "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    slug = name.replace(" ", "_")
    (OUT / f"blocks_{slug}.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    refused = [r["reason"] for r in record["refused_rotors"]]
    print(
        f"{name}: kept {len(kept)} of {len(block.coords)} (expected {EXPECTED[name]}), "
        f"free-rotor H {len(record['free_rotor_hydrogens'])}, refused {refused}, "
        f"pairs {record['pairs_compared']}, capped {record['pairs_capped']}, "
        f"{wall:.1f} s, rss {result['peak_rss_mib']} MiB"
    )
    return 0 if len(kept) == EXPECTED[name] and "contact" not in refused else 2


if __name__ == "__main__":
    if sys.argv[1] not in BLOCKS:
        raise SystemExit(f"unknown block {sys.argv[1]!r}; one of {sorted(BLOCKS)}")
    raise SystemExit(main(sys.argv[1]))
