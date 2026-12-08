"""The measuring command behind ``MAX_TREE_NODES`` and ``MAX_ASSIGN_OPTIONS`` docstrings (09).

    python3 tree_range.py            # run it through the host line

For each of slice 08's four stored blocks, in the guarded graph (``g``: the ensemble guard's
uncertain atoms singleton) and the unguarded graph (``u``), it builds ``PairingGraph`` once and
runs ``pair_rmsd`` on every pair of members, recording the assignment tree's node count
(``graph.tree_size``) and, per ``assign`` call, the options evaluated (counted at ``_solve``'s
budget). It prints the smallest and largest of each over the eight (block, mode) rows, which the
``pairing.py`` docstrings quote ("17 to 109 nodes", "34 to 242 options"). No bound value changes.
Nothing here is third-party code.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "docs" / "prd" / "v0.10.4" / "pairing_measure"))

from common import BLOCKS, load  # noqa: E402

from eta_rxncat.conformers import pairing as P  # noqa: E402

USED: list[int] = []
_solve = P.PairingGraph._solve
_assign = P.PairingGraph.assign


def solve(self, node, dist, budget):  # type: ignore[no-untyped-def]
    out = _solve(self, node, dist, budget)
    LAST[0] = P.MAX_ASSIGN_OPTIONS - budget[0]
    return out


LAST = [0]


def assign(self, dist):  # type: ignore[no-untyped-def]
    LAST[0] = 0
    out = _assign(self, dist)
    USED.append(LAST[0])
    return out


def main() -> None:
    P.PairingGraph._solve = solve  # type: ignore[method-assign]
    P.PairingGraph.assign = assign  # type: ignore[method-assign]
    nodes: list[int] = []
    options: list[int] = []
    for name in BLOCKS:
        block = load(name)
        guard = P.ensemble_guard(
            block.symbols,
            [block.saddle, *block.coords],
            block.bonds,
            P.GUARD_HEAVY_SPREAD_ANGSTROM,
            P.GUARD_H_SPREAD_ANGSTROM,
        )
        for mode, atoms in (("g", guard.atoms), ("u", frozenset())):
            graph = P.PairingGraph.build(block.symbols, block.bonds, singletons=atoms)
            USED.clear()
            for i in range(len(block.coords)):
                for j in range(i + 1, len(block.coords)):
                    P.pair_rmsd(graph, block.coords[i], block.coords[j])
            nodes.append(graph.tree_size)
            options += USED
            print(f"{name} {mode}: tree nodes {graph.tree_size}, options {min(USED)}..{max(USED)}")
    print(f"tree nodes {min(nodes)} to {max(nodes)}; options per assign {min(options)} to {max(options)}")


if __name__ == "__main__":
    main()
