"""iRMSD against pair_rmsd on the stored blocks (OPR.0.10.4.8, TJ Q-O1 B). Host line only.

Needs ``ETA_RXNCAT_IRMSD``: the ``irmsd`` entry point of the isolated venv outside every repo.
Only the program's result line is read; its stderr is discarded unread; a non-zero exit is
recorded as the exit code alone. Writes ``<scratch>/v0104-s08/irmsd_blocks.json``.

    irmsd_blocks.py [pairs_per_block]
"""

import json
import sys
import tempfile
import time
from pathlib import Path

from common import BLOCKS, SCRATCH, load

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests" / "oracle"))
from oracle_tools import binary_path, irmsd_value  # noqa: E402

from eta_rxncat.conformers import pairing as P  # noqa: E402

OUT = SCRATCH / "v0104-s08"


def main() -> None:
    per_block = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    binary = binary_path("ETA_RXNCAT_IRMSD")
    if binary is None:
        raise SystemExit("ETA_RXNCAT_IRMSD is not set to an executable")
    rows = []
    for name in BLOCKS:
        block = load(name)
        graph = P.PairingGraph.build(block.symbols, block.bonds)
        reference = block.coords[0]
        for k in range(1, min(per_block + 1, len(block.coords))):
            ours = P.pair_rmsd(graph, reference, block.coords[k])
            with tempfile.TemporaryDirectory(dir=SCRATCH) as tmp:
                t0 = time.perf_counter()
                value, code = irmsd_value(
                    binary, Path(tmp), block.symbols, reference, block.coords[k]
                )
                seconds = time.perf_counter() - t0
            rows.append(
                {
                    "block": name,
                    "member": k,
                    "atoms": len(block.symbols),
                    "eta_rmsd": ours.rmsd,
                    "eta_max_displacement": ours.max_displacement,
                    "irmsd": value,
                    "irmsd_exit": code,
                    "irmsd_seconds": seconds,
                }
            )
            print(rows[-1], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "irmsd_blocks.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
