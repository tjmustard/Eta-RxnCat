"""Pairing against the old table, pair by pair, on the toy no-embedding plan (OPR.0.10.4.9).

    python3 probe_pairs.py

Runs the plan ``test_no_embedding_plan`` pins (default variant) and, for every
``EnsemblePairing.compare`` it makes, prints the pairing's RMSD and displacement, the old table's
best permutation (``permutations_and_atoms`` on the same reference graph: an automorphism of it by
construction), that permutation's RMSD, the atoms it moves, and the guard's uncertain atoms. The
last line counts the pairs where the pairing's RMSD exceeds the table's and whether every such
permutation moves a guard-uncertain atom. On 12-08 it printed 73 pairs, 24 worse, 0 unexplained
(orch-lead ruled that intended ADR-0098 behaviour: the guard pins an uncertain atom as a singleton).
Nothing here is third-party code.
"""

import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "tests" / "unit" / "orchestrator"), str(ROOT / "tests")]

import test_no_embedding_plan as ne  # noqa: E402
import test_scheduler as ts  # noqa: E402

from eta_rxncat.conformers import pairing as P  # noqa: E402
from eta_rxncat.conformers._rmsd import permutations_and_atoms  # noqa: E402

SCRATCH = Path.home() / ".cache" / "eta-rxncat-tmp"
ARGS: dict[int, tuple[list[str], list[tuple[int, int]]]] = {}
TABLES: dict[int, tuple[Any, Any]] = {}
ROWS: list[tuple[float, float, bool, float, list[int], list[int]]] = []

_init = P.EnsemblePairing.__init__
_compare = P.EnsemblePairing.compare


def init(self: P.EnsemblePairing, symbols: Any, bonds: Any, *a: Any, **k: Any) -> None:
    ARGS[id(self)] = (list(symbols), [(int(i), int(j)) for i, j in bonds])
    _init(self, symbols, bonds, *a, **k)


def kabsch(a: Any, b: Any, idx: Any) -> float:
    """RMSD of ``b[idx]`` on ``a[idx]`` over the best proper rotation."""
    left = a[idx] - a[idx].mean(0)
    right = b[idx] - b[idx].mean(0)
    u, _, vt = np.linalg.svd(right.T @ left)
    rot = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
    return float(np.sqrt(((right @ rot - left) ** 2).sum() / len(idx)))


def compare(
    self: P.EnsemblePairing, ref: Any, other: Any, rmsd_max: float, operator: str
) -> P.Comparison:
    found = _compare(self, ref, other, rmsd_max, operator)
    symbols, bonds = ARGS[id(self)]
    if id(self) not in TABLES:
        TABLES[id(self)] = permutations_and_atoms(symbols, bonds, 100_000)
    perms, atoms = TABLES[id(self)]
    ref, other = np.asarray(ref), np.asarray(other)
    best = min(range(len(perms)), key=lambda k: kabsch(ref, other[perms[k]], atoms))
    moved = [i for i in range(len(perms[best])) if perms[best][i] != i]
    uncertain = sorted(int(i) for i in self.uncertain.atoms)
    row = (
        found.pair.rmsd,
        found.pair.max_displacement,
        found.same,
        kabsch(ref, other[perms[best]], atoms),
        moved,
        uncertain,
    )
    ROWS.append(row)
    print(
        "pair pairing %.4f/%.3f same=%s | table %.4f perm moves %s uncertain %s" % row
    )
    return found


def main() -> None:
    P.EnsemblePairing.__init__ = init  # type: ignore[method-assign]
    P.EnsemblePairing.compare = compare  # type: ignore[method-assign]
    mp = pytest.MonkeyPatch()
    ne.freeze_core_only(mp)
    mp.setattr(ts.module, "_ts_optimizer", lambda level: ts.TagTS())
    mp.setattr(ts.module, "_minimizer", lambda level: ts.HybridMinimizer())
    mp.setattr("os.getloadavg", lambda: (0.0, 0.0, 0.0))
    mp.setitem(ts.DE_KCAL, "costly", 4.0)  # the ``stubs`` autouse fixture of test_scheduler
    args, _, _ = ne.PINS["default"]
    tmp = Path(tempfile.mkdtemp(dir=SCRATCH))
    ne.run(ne.etkdg_plan(ne.toy_plan(**args)), tmp / "s.sqlite")
    worse = [r for r in ROWS if r[0] > r[3] + 1e-6]
    unexplained = [r for r in worse if not set(r[4]) & set(r[5])]
    print(f"pairs {len(ROWS)}, pairing>table {len(worse)}, perm moves no uncertain atom {len(unexplained)}")


if __name__ == "__main__":
    main()
