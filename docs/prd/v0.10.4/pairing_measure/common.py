"""Stored-block loaders for slice 08's measurements (OPR.0.10.4.8).

The four stored CREST blocks are resolve's (12-06, NOTES "measurement" entry; sha256 in the
``BLOCKS`` table below). Each is compared on its reference graph: the promoted UMA saddle's
perceived bonds united with the template's forming pairs (ADR-0098, decision 1). Scratch inputs
are read from ``ETA_RXNCAT_TMPDIR`` (default ``<cache>/eta-rxncat-tmp``).
"""

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from eta_rxncat.core import MolecularState
from eta_rxncat.mapping import perceive_bonds

ROOT = Path(__file__).resolve().parents[4]
FIX = ROOT / "tests" / "fixtures"
SCRATCH = Path(os.environ.get("ETA_RXNCAT_TMPDIR", Path.home() / ".cache" / "eta-rxncat-tmp"))
RESOLVE = SCRATCH / "v0104-resolve"

# name -> (kind, stored block, sha256 prefix recorded in the mission NOTES, forming pairs)
BLOCKS = {
    "NHC TS5RR": ("nhc", "m6_block_TS5RR.json", "c95651da778e9223", [(3, 71)]),
    "CPA TS-1-major": ("cpa", "m6_block_TS-1-major.json", "46aabc98c6327852", [(5, 10)]),
    "Ru TS_cis": ("ru", "m1_starts_TS_cis.json", "7ea43e6fda24038f", [(1, 95)]),
    "Ru TS_trans": ("ru", "m1_starts_TS_trans.json", "ce1e7c724a974fad", [(1, 94)]),
}

Array = NDArray[np.float64]


@dataclass(frozen=True)
class Block:
    name: str
    symbols: list[str]
    bonds: list[tuple[int, int]]
    forming: list[tuple[int, int]]
    saddle: Array
    coords: list[Array]
    sha256: str


def read_xyz(path: Path) -> tuple[list[str], Array]:
    lines = path.read_text(encoding="utf-8").splitlines()
    n = int(lines[0])
    rows = [line.split() for line in lines[2 : 2 + n]]
    return [r[0].capitalize() for r in rows], np.asarray([[float(v) for v in r[1:4]] for r in rows])


def saddle(kind: str, node: str) -> tuple[list[str], Array]:
    if kind == "ru":
        return read_xyz(FIX / f"v0.10.3/ru-metathesis-martinez2022.uma/ts_review/{node}.t1.uma.m0.xyz")
    if kind == "nhc":
        return read_xyz(FIX / f"v0.10.2/nhc-michael-wang2020.uma/ts_review/{node}.t1.uma.m0.xyz")
    data = json.loads((FIX / "v0.10.1/review/run_data.json").read_text(encoding="utf-8"))
    sid = f"t1@{node}"
    freq = next(f for f in data["frequencies"] if f["species_id"] == sid)
    spec = next(s for s in data["species"] if s["species_id"] == sid)
    return [s.capitalize() for s in spec["symbols"]], np.asarray(freq["coordinates_angstrom"])


def reference_bonds(
    symbols: list[str], xyz: Array, forming: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """The perceived bonds of ``xyz`` united with the forming pairs."""
    state = MolecularState(
        symbols=symbols, coordinates=np.asarray(xyz).tolist(), charge=0, spin_multiplicity=1
    )
    bonds = {tuple(sorted(b)) for b in perceive_bonds(state)}
    bonds |= {tuple(sorted(p)) for p in forming}
    return sorted(bonds)  # type: ignore[arg-type]


def load(name: str) -> Block:
    kind, file, prefix, forming = BLOCKS[name]
    path = RESOLVE / file
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not digest.startswith(prefix):
        raise SystemExit(f"{file}: sha256 {digest[:16]} != the NOTES value {prefix}")
    data = json.loads(raw)
    node = name.split()[-1]
    sym, xyz = saddle(kind, node)
    if "starts" in data:  # Ru: keyed starts
        coords = [np.asarray(v, dtype=np.float64) for v in data["starts"].values()]
        if data["symbols"] != [s.upper() if len(s) == 1 else s for s in data["symbols"]]:
            pass
    else:
        coords = [np.asarray(c, dtype=np.float64) for c in data["coordinates"]]
    return Block(name, sym, reference_bonds(sym, xyz, forming), forming, xyz, coords, digest)
