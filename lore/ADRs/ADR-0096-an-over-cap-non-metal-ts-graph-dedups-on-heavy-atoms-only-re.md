## Context

ADR-0044 (CANON) merges TS ensemble members on shape and face, at 0.125 Å RMSD calibrated with H, over every automorphism of the graph. A graph whose H-included automorphism count exceeds `max_automorphisms` (100,000) stops `dedup_capped`.
- NHC's TS5RR/TS5SS graphs have 1,990,656 H-included automorphisms, so they cannot be sampled today.
- Heavy-atom only they have 192.
- Metal graphs (Ru) already dedup heavy-atom only.

TJ Q-I2 A (12-06): ensembles for Ru, CPA and NHC.

## Decision (amends ADR-0044)

1. **Fallback.** A **non-metal TS** graph whose H-included count exceeds `max_automorphisms` dedups on heavy atoms only, exactly as the metal path does. It is recorded as `dedup_atoms: heavy_only_fallback` on the ensemble.
   - It applies to TS graphs only:
     - the TS ensemble's table (`permutations_and_atoms`);
     - the TS sampler's own table, which also removes ADR-0092's latent uncaught raise;
     - refined TS ensembles through `refine.py`, which keep `dedup_atoms`.
   - The perceived-graph **species path keeps the cap** (`heavy_fallback=False`). An over-cap species graph is still recorded `dedup_capped` as before (ruled 12-07).
   - Any graph under the cap is unchanged, so no shipped result can move.
   - The minima's SMILES path is not changed (all shipped minima are under the cap).
2. **Basis change, stated.** A heavy-only RMSD is smaller than the H-included one for the same pair, so the 0.125 Å threshold merges more under the fallback. Each merge loses at most RT ln 2 = 0.41 kcal/mol of Boltzmann weight. ADR-0044's flag for a merge whose |ΔG| > 0.05 kcal/mol is kept.
3. **Memory.** `min_rmsds` is computed in bounded chunks over the permutation axis, with results byte-identical to the unchunked computation. Before chunking, CPA's 65,536-permutation pre-dedup over 95 CREST starts peaked at 10.1 GiB (resolve, 12-06).

## Consequences

- NHC TSs can be sampled.
- The dedup basis (`dedup_atoms`) is recorded on each TS ensemble (slice 04).
- The automorphism count on the graph actually used (resolve measured Ru TS_cis: 8 on the seed-end graph, 32 on SI) is **not part of this decision's build**. It is delivered by v0.10.4 slice 05's coverage records (R17).
- The v0.10.4 push waits on TJ's approval of this node.
