"""Time pair_rmsd on a few pairs of one stored block (a small, bounded probe; run via the line)."""

import resource
import sys
import time

import numpy as np
from common import load

from eta_rxncat.conformers import pairing as P

name, n_pairs = sys.argv[1], int(sys.argv[2])
block = load(name)
t0 = time.time()
graph = P.PairingGraph.build(block.symbols, block.bonds)
t_build = time.time() - t0
print(f"{name}: {len(block.symbols)} atoms, {len(block.coords)} members, classes {graph.class_count}, "
      f"largest {graph.largest_class}, build {t_build:.3f}s")
rng = np.random.default_rng(1)
n = len(block.coords)
pairs = [tuple(sorted(rng.choice(n, 2, replace=False))) for _ in range(n_pairs)]
tot = 0.0
for i, j in pairs:
    t = time.time()
    r = P.pair_rmsd(graph, block.coords[i], block.coords[j])
    tot += time.time() - t
    print(f"  ({i},{j}) rmsd {r.rmsd:.4f} disp {r.max_displacement:.3f} start {r.start} it {r.iterations}")
print(f"mean {tot / n_pairs:.4f} s/pair, tree nodes {graph.tree_size}, "
      f"peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MiB")
