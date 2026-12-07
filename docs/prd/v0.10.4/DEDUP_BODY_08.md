# DEDUP_BODY_08: the exact graph-consistent pairing, measured offline (OPR.0.10.4.8)

For TJ's approval of ADR-0098. Facts and sources only; every number below is from a file named beside it.

## 1. The one plain sentence

No released number moves: all nine released case plans are seeds-only, so the pairing is never built for them (count first).

## 2. D, B and B_H, measured (never picked)

- **No D separates the two ends: the measured ranges overlap.** The largest displacement of a pair that RMSD alone calls the same (0.536 A) is *larger* than the smallest displacement of a pair that is really different (0.321 A), so no displacement limit keeps every distinct pair apart and merges every same pair. Any value in [0.321, 0.536] (the midpoint is 0.428 A) trades one error for the other; this page reports the ends and does not pick (Q-D1 A needs a gap; this is the finding for TJ). The counts below use the midpoint 0.428 A only so that a number exists.
  - Lower end, (i): the largest atom displacement of any pair with all-atom RMSD < 0.125 A on the four blocks (unguarded pairing): NHC TS5RR 0.536, CPA TS-1-major 0.507, Ru TS_cis 0.000, Ru TS_trans 0.000.
  - Upper end, (ii): the smallest displacement of a real distinct hard-case pair: OH rotamer (213 atoms) 1.625, metal hydride moved 90 deg 0.321, agostic H opened to a terminal site 0.648.
  - A methyl at the worst cyclic mismatch moves 2 r sin 30 = 1.03 A (r = 1.03 A), for context: D sits below it.
  - `in_gap` is displacement > 0.536 A (the lower end) (no gap exists here, see above).
- **B = 0.3063 A**, the largest heavy-contact spread: NHC TS5RR 0.0687 (pair [85, 87], member 79, d 1.638 -> 1.707); CPA TS-1-major 0.0433 (pair [5, 10], member 68, d 1.725 -> 1.769); Ru TS_cis 0.3063 (pair [1, 3], member 15, d 1.478 -> 1.784); Ru TS_trans 0.1260 (pair [0, 73], member 0, d 2.504 -> 2.378).
- **B_H = 0.2487 A**, the same over H-heavy contacts: NHC TS5RR 0.0125; CPA TS-1-major 0.0115; Ru TS_cis 0.2426; Ru TS_trans 0.2487.
  - Without the forming pairs: NHC TS5RR B 0.0687, B_H 0.0125; CPA TS-1-major B 0.0403, B_H 0.0115; Ru TS_cis B 0.3063, B_H 0.2426; Ru TS_trans B 0.1260, B_H 0.2487.
  - Rule: the largest |d_member - d_reference| over every pair bonded (perceiver cutoff, H one bond) in the reference or any member; source `measure.py spread`, blocks by sha256 in section 3.

## 3. Before and after, per block

Before = today's code replayed (`permutations_atoms_basis` + `min_rmsds`, greedy first-kept at 0.125 A). After = `pair_rmsd`, greedy first-kept at 0.125 A and displacement < D (ADR-0098), on the guarded graph (B, B_H above) and unguarded.

| Block | sha256 | Atoms | Members | Before basis | Before kept | After kept (unguarded) | After kept (guarded) |
|---|---|---|---|---|---|---|---|
| NHC TS5RR | `c95651da778e9223…` | 104 | 165 | heavy_only_fallback (192 automorphisms) | 45 | 77 | 77 |
| CPA TS-1-major | `46aabc98c6327852…` | 123 | 95 | all_atoms (65,536 automorphisms) | 17 | 19 | 19 |
| Ru TS_cis | `7ea43e6fda24038f…` | 100 | 24 | heavy_only_metal (4 automorphisms) | 24 | 24 | 24 |
| Ru TS_trans | `ce1e7c724a974fad…` | 100 | 13 | heavy_only_metal (16 automorphisms) | 13 | 13 | 13 |

**NHC TS5RR: 77 kept after (unguarded), 77 guarded, against 45 under ADR-0096's heavy-only fallback and 45 measured for today's code in this replay.**

### NHC TS5RR

- First ten kept: before [0, 1, 5, 8, 12, 16, 17, 18, 19, 21]; after (unguarded) [0, 1, 2, 3, 5, 12, 13, 16, 17, 19]; after (guarded) [0, 1, 2, 3, 5, 12, 13, 16, 17, 19].
- Before-merges that the pairing does not merge: **86** of 120; of these 85 differ in a hydrogen (the largest move is an H).
  - member 2 into 0: after RMSD 0.1976 A, largest displacement 1.114 A, moved atom 101.
  - member 3 into 0: after RMSD 0.1300 A, largest displacement 0.352 A, moved atom 101.
  - member 6 into 0: after RMSD 0.1840 A, largest displacement 1.135 A, moved atom 101.
  - member 7 into 0: after RMSD 0.1331 A, largest displacement 0.395 A, moved atom 101.
  - member 10 into 0: after RMSD 0.1831 A, largest displacement 1.110 A, moved atom 101.
  - member 11 into 0: after RMSD 0.1987 A, largest displacement 1.095 A, moved atom 102.
  - member 13 into 1: after RMSD 0.1684 A, largest displacement 0.589 A, moved atom 94.
  - member 20 into 5: after RMSD 0.2148 A, largest displacement 1.250 A, moved atom 103.
  - member 24 into 18: after RMSD 0.1675 A, largest displacement 1.012 A, moved atom 101.
  - member 25 into 21: after RMSD 0.1995 A, largest displacement 1.074 A, moved atom 103.
  - member 30 into 19: after RMSD 0.1347 A, largest displacement 0.395 A, moved atom 102.
  - member 34 into 0: after RMSD 0.1411 A, largest displacement 0.318 A, moved atom 78.
  - member 35 into 32: after RMSD 0.1269 A, largest displacement 0.322 A, moved atom 83.
  - member 36 into 0: after RMSD 0.1955 A, largest displacement 1.051 A, moved atom 102.
  - member 40 into 5: after RMSD 0.1306 A, largest displacement 0.314 A, moved atom 89.
  - … 71 more (full table in the scratch JSON).
- Classes 72, largest class 9; guarded run: 6 singleton atoms, 72 classes.
- Cost: after 39.3 ms/pair (13530 pairs, 531 s, peak RSS 130 MiB, 52 tree nodes); before replay 3 s, peak RSS 372 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 0 of 13530; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### CPA TS-1-major

- First ten kept: before [0, 7, 14, 19, 23, 26, 27, 31, 53, 57]; after (unguarded) [0, 7, 14, 19, 23, 26, 27, 31, 52, 53]; after (guarded) [0, 7, 14, 19, 23, 26, 27, 31, 52, 53].
- Before-merges that the pairing does not merge: **3** of 78; of these 3 differ in a hydrogen (the largest move is an H).
  - member 20 into 0: after RMSD 0.1154 A, largest displacement 0.436 A, moved atom 96.
  - member 52 into 19: after RMSD 0.1164 A, largest displacement 0.436 A, moved atom 96.
  - member 79 into 0: after RMSD 0.1016 A, largest displacement 0.454 A, moved atom 62.
- Classes 60, largest class 4; guarded run: 7 singleton atoms, 93 classes.
- Cost: after 48.8 ms/pair (4465 pairs, 218 s, peak RSS 132 MiB, 26 tree nodes); before replay 614 s, peak RSS 534 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 0 of 4465; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### Ru TS_cis

- First ten kept: before [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (unguarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (guarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].
- Before-merges that the pairing does not merge: **0** of 0; of these 0 differ in a hydrogen (the largest move is an H).
- Classes 72, largest class 6; guarded run: 18 singleton atoms, 72 classes.
- Cost: after 35.9 ms/pair (276 pairs, 10 s, peak RSS 127 MiB, 55 tree nodes); before replay 0 s, peak RSS 126 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 138 of 276; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### Ru TS_trans

- First ten kept: before [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (unguarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (guarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].
- Before-merges that the pairing does not merge: **0** of 0; of these 0 differ in a hydrogen (the largest move is an H).
- Classes 55, largest class 12; guarded run: 15 singleton atoms, 67 classes.
- Cost: after 53.5 ms/pair (78 pairs, 4 s, peak RSS 127 MiB, 109 tree nodes); before replay 0 s, peak RSS 126 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 40 of 78; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).

## 4. Cost against M-6c

- CPA's 95-start greedy pre-dedup with the pairing (guarded graph): **22 s, peak RSS 131 MiB**, 444 pairs, 17 kept.
- M-6c (today's code, unchunked): 1,987 s, 10,351 MB. Slice 04's chunked re-measure: 1,141.6 s, 470 MiB.

## 5. Guard (fail-safe singleton) events

Each uncertain atom is a singleton class, so it can only split. The bound per atom is RT ln k with k its class size in the unguarded graph (298.15 K, RT = 0.592 kcal/mol).

Recomputed here with `ensemble_guard` over the saddle and every member, at B = 0.3063 A and B_H = 0.2487 A (the maxima in section 2); the stored singleton set is checked equal.

### NHC TS5RR: 6 singleton atoms (stored set equal: True)

| Atom | Element | Class size k (unguarded) | RT ln k (kcal/mol) | Events |
|---|---|---|---|---|
| 3 | C | 1 | 0.000 | heavy_pair (3, 71) value 2.182 vs 1.970 (bonded) |
| 21 | C | 1 | 0.000 | heavy_pair (21, 22) value 2.191 vs 1.970; heavy_pair (21, 27) value 2.098 vs 1.920; heavy_pair (21, 22) value 2.216 vs 1.970 (+329 more) |
| 22 | C | 1 | 0.000 | heavy_pair (21, 22) value 2.191 vs 1.970; heavy_pair (21, 22) value 2.216 vs 1.970; heavy_pair (21, 22) value 2.216 vs 1.970 (+163 more) |
| 27 | N | 1 | 0.000 | heavy_pair (21, 27) value 2.098 vs 1.920; heavy_pair (27, 28) value 2.134 vs 1.870; heavy_pair (21, 27) value 2.104 vs 1.920 (+164 more) |
| 28 | N | 1 | 0.000 | heavy_pair (27, 28) value 2.134 vs 1.870 |
| 71 | C | 1 | 0.000 | heavy_pair (3, 71) value 2.182 vs 1.970 (bonded) |

### CPA TS-1-major: 7 singleton atoms (stored set equal: True)

| Atom | Element | Class size k (unguarded) | RT ln k (kcal/mol) | Events |
|---|---|---|---|---|
| 0 | C | 1 | 0.000 | heavy_pair (0, 1) value 1.728 vs 1.970 (bonded); heavy_pair (0, 1) value 1.728 vs 1.970 (bonded); heavy_pair (0, 1) value 1.728 vs 1.970 (bonded) (+93 more) |
| 1 | C | 1 | 0.000 | heavy_pair (0, 1) value 1.728 vs 1.970 (bonded); heavy_pair (0, 1) value 1.728 vs 1.970 (bonded); heavy_pair (0, 1) value 1.728 vs 1.970 (bonded) (+93 more) |
| 5 | C | 1 | 0.000 | heavy_pair (5, 10) value 1.725 vs 1.970 (bonded); heavy_pair (5, 10) value 1.725 vs 1.970 (bonded); heavy_pair (5, 10) value 1.725 vs 1.970 (bonded) (+93 more) |
| 10 | C | 1 | 0.000 | heavy_pair (5, 10) value 1.725 vs 1.970 (bonded); heavy_pair (5, 10) value 1.725 vs 1.970 (bonded); heavy_pair (5, 10) value 1.725 vs 1.970 (bonded) (+93 more) |
| 19 | C | 2 | 0.411 | heavy_pair (19, 30) value 2.554 vs 2.280; heavy_pair (19, 30) value 2.555 vs 2.280; heavy_pair (19, 30) value 2.554 vs 2.280 (+92 more) |
| 27 | C | 2 | 0.411 | heavy_pair (27, 30) value 2.547 vs 2.280; heavy_pair (27, 30) value 2.478 vs 2.280; heavy_pair (27, 30) value 2.476 vs 2.280 (+93 more) |
| 30 | P | 1 | 0.000 | heavy_pair (27, 30) value 2.547 vs 2.280; heavy_pair (19, 30) value 2.554 vs 2.280; heavy_pair (27, 30) value 2.478 vs 2.280 (+188 more) |

### Ru TS_cis: 18 singleton atoms (stored set equal: True)

| Atom | Element | Class size k (unguarded) | RT ln k (kcal/mol) | Events |
|---|---|---|---|---|
| 0 | Ru | 1 | 0.000 | heavy_pair (0, 25) value 2.607 vs 2.620 (bonded); heavy_pair (0, 25) value 2.534 vs 2.620 (bonded); heavy_pair (0, 41) value 2.823 vs 2.670 (+46 more) |
| 1 | C | 1 | 0.000 | heavy_pair (1, 95) value 2.063 vs 1.970 (bonded); heavy_pair (1, 3) value 1.699 vs 1.970 (bonded); heavy_pair (1, 95) value 2.063 vs 1.970 (bonded) (+34 more) |
| 3 | C | 1 | 0.000 | heavy_pair (1, 3) value 1.699 vs 1.970 (bonded); heavy_pair (1, 3) value 1.755 vs 1.970 (bonded); heavy_pair (1, 3) value 1.674 vs 1.970 (bonded) (+9 more) |
| 24 | C | 1 | 0.000 | heavy_pair (24, 33) value 2.203 vs 1.970 |
| 25 | N | 1 | 0.000 | heavy_pair (0, 25) value 2.607 vs 2.620 (bonded); heavy_pair (0, 25) value 2.534 vs 2.620 (bonded); heavy_pair (0, 25) value 2.563 vs 2.620 (bonded) (+22 more) |
| 33 | C | 1 | 0.000 | heavy_pair (24, 33) value 2.203 vs 1.970 |
| 41 | C | 1 | 0.000 | heavy_pair (0, 41) value 2.823 vs 2.670; heavy_pair (0, 41) value 2.819 vs 2.670; heavy_pair (0, 41) value 2.781 vs 2.670 (+21 more) |
| 74 | C | 1 | 0.000 | heavy_pair (74, 76) value 2.241 vs 1.970; heavy_pair (74, 77) value 2.251 vs 1.970; heavy_pair (74, 76) value 2.243 vs 1.970 (+47 more) |
| 75 | N | 1 | 0.000 | heavy_pair (75, 77) value 2.192 vs 1.920; heavy_pair (75, 78) value 2.151 vs 1.870; heavy_pair (75, 77) value 2.221 vs 1.920 (+23 more) |
| 76 | C | 1 | 0.000 | heavy_pair (74, 76) value 2.241 vs 1.970; heavy_pair (76, 78) value 2.197 vs 1.920; heavy_pair (74, 76) value 2.243 vs 1.970 (+47 more) |
| 77 | C | 1 | 0.000 | heavy_pair (74, 77) value 2.251 vs 1.970; heavy_pair (75, 77) value 2.192 vs 1.920; heavy_pair (74, 77) value 2.252 vs 1.970 (+47 more) |
| 78 | N | 1 | 0.000 | heavy_pair (75, 78) value 2.151 vs 1.870; heavy_pair (76, 78) value 2.197 vs 1.920; heavy_pair (76, 78) value 2.218 vs 1.920 (+23 more) |
| 86 | C | 1 | 0.000 | heavy_pair (86, 88) value 2.266 vs 1.970; heavy_pair (86, 89) value 2.264 vs 1.970; heavy_pair (86, 88) value 2.257 vs 1.970 (+47 more) |
| 87 | N | 1 | 0.000 | heavy_pair (87, 89) value 2.197 vs 1.920; heavy_pair (87, 90) value 2.149 vs 1.870; heavy_pair (87, 89) value 2.215 vs 1.920 (+23 more) |
| 88 | C | 1 | 0.000 | heavy_pair (86, 88) value 2.266 vs 1.970; heavy_pair (88, 90) value 2.191 vs 1.920; heavy_pair (86, 88) value 2.257 vs 1.970 (+47 more) |
| 89 | C | 1 | 0.000 | heavy_pair (86, 89) value 2.264 vs 1.970; heavy_pair (87, 89) value 2.197 vs 1.920; heavy_pair (86, 89) value 2.249 vs 1.970 (+47 more) |
| 90 | N | 1 | 0.000 | heavy_pair (87, 90) value 2.149 vs 1.870; heavy_pair (88, 90) value 2.191 vs 1.920; heavy_pair (88, 90) value 2.217 vs 1.920 (+23 more) |
| 95 | C | 1 | 0.000 | heavy_pair (1, 95) value 2.063 vs 1.970 (bonded); heavy_pair (1, 95) value 2.063 vs 1.970 (bonded); heavy_pair (1, 95) value 2.063 vs 1.970 (bonded) (+22 more) |

### Ru TS_trans: 15 singleton atoms (stored set equal: True)

| Atom | Element | Class size k (unguarded) | RT ln k (kcal/mol) | Events |
|---|---|---|---|---|
| 0 | Ru | 1 | 0.000 | heavy_pair (0, 25) value 2.921 vs 2.620; heavy_pair (0, 28) value 2.926 vs 2.620; heavy_pair (0, 25) value 2.923 vs 2.620 (+7 more) |
| 1 | C | 1 | 0.000 | heavy_pair (1, 94) value 2.085 vs 1.970 (bonded); heavy_pair (1, 94) value 2.085 vs 1.970 (bonded); heavy_pair (1, 94) value 2.085 vs 1.970 (bonded) (+11 more) |
| 25 | N | 2 | 0.411 | heavy_pair (25, 28) value 2.169 vs 1.870; heavy_pair (0, 25) value 2.921 vs 2.620; heavy_pair (0, 25) value 2.923 vs 2.620 (+4 more) |
| 28 | N | 2 | 0.411 | heavy_pair (25, 28) value 2.169 vs 1.870; heavy_pair (0, 28) value 2.926 vs 2.620; heavy_pair (0, 28) value 2.907 vs 2.620 (+2 more) |
| 74 | C | 1 | 0.000 | heavy_pair (74, 76) value 2.248 vs 1.970; heavy_pair (74, 77) value 2.254 vs 1.970; heavy_pair (74, 76) value 2.243 vs 1.970 (+25 more) |
| 75 | N | 1 | 0.000 | heavy_pair (75, 77) value 2.191 vs 1.920; heavy_pair (75, 78) value 2.150 vs 1.870; heavy_pair (75, 77) value 2.220 vs 1.920 (+12 more) |
| 76 | C | 1 | 0.000 | heavy_pair (74, 76) value 2.248 vs 1.970; heavy_pair (76, 78) value 2.199 vs 1.920; heavy_pair (74, 76) value 2.243 vs 1.970 (+25 more) |
| 77 | C | 1 | 0.000 | heavy_pair (74, 77) value 2.254 vs 1.970; heavy_pair (75, 77) value 2.191 vs 1.920; heavy_pair (74, 77) value 2.251 vs 1.970 (+25 more) |
| 78 | N | 1 | 0.000 | heavy_pair (75, 78) value 2.150 vs 1.870; heavy_pair (76, 78) value 2.199 vs 1.920; heavy_pair (76, 78) value 2.219 vs 1.920 (+12 more) |
| 86 | C | 1 | 0.000 | heavy_pair (86, 88) value 2.266 vs 1.970; heavy_pair (86, 89) value 2.264 vs 1.970; heavy_pair (86, 88) value 2.256 vs 1.970 (+25 more) |
| 87 | N | 1 | 0.000 | heavy_pair (87, 89) value 2.198 vs 1.920; heavy_pair (87, 90) value 2.149 vs 1.870; heavy_pair (87, 89) value 2.217 vs 1.920 (+12 more) |
| 88 | C | 1 | 0.000 | heavy_pair (86, 88) value 2.266 vs 1.970; heavy_pair (88, 90) value 2.191 vs 1.920; heavy_pair (86, 88) value 2.256 vs 1.970 (+25 more) |
| 89 | C | 1 | 0.000 | heavy_pair (86, 89) value 2.264 vs 1.970; heavy_pair (87, 89) value 2.198 vs 1.920; heavy_pair (86, 89) value 2.248 vs 1.970 (+25 more) |
| 90 | N | 1 | 0.000 | heavy_pair (87, 90) value 2.149 vs 1.870; heavy_pair (88, 90) value 2.191 vs 1.920; heavy_pair (88, 90) value 2.218 vs 1.920 (+12 more) |
| 94 | C | 1 | 0.000 | heavy_pair (1, 94) value 2.085 vs 1.970 (bonded); heavy_pair (1, 94) value 2.085 vs 1.970 (bonded); heavy_pair (1, 94) value 2.085 vs 1.970 (bonded) (+11 more) |


## 6. Hard cases

| Case | Atoms | Classes | RMSD (A) | Largest displacement (A) | Moved atom | Verdict at 0.125 A and D | Expected |
|---|---|---|---|---|---|---|---|
| OH rotamer (213 atoms) | 213 | 142 | 0.1119 | 1.625 | 71 | different | different |
| eta5-Cp, ring 72 deg + methyl 120 deg | 15 | 5 | 0.0261 | 0.042 | 0 | same | same |
| metal hydride moved 90 deg | 6 | 4 | 0.2109 | 0.321 | 1 | different | different |
| eta2-alkene, carbons swapped | 7 | 3 | 0.0000 | 0.000 | 1 | same | same |
| agostic H opened to a terminal site | 5 | 3 | 0.3672 | 0.648 | 2 | different | different |

The OH pair has all-atom RMSD 0.1119 A (< 0.125 A: RMSD alone merges it) and displacement 1.625 A (>= D: the displacement check keeps it apart). Routes and licence evidence: `tests/unit/conformers/data/pairing/SOURCES.md`.

## 7. Oracles (test-only; evidence, not a gate)

### 7.1 spyrmsd 0.9.0 (MIT, networkx backend selected at run time; rustworkx 0.18.1 is its required dependency)

| Set | Atoms | eta RMSD | spyrmsd RMSD | difference | eta same | spyrmsd same | iRMSD (small set, `--inversion off`) |
|---|---|---|---|---|---|---|---|
| CC conformer 1 | 8 | 0.070009 | 0.070009 | -2.9e-16 | True | True | 0.070009 |
| CC conformer 2 | 8 | 0.187810 | 0.187810 | +8.3e-17 | False | False | 0.187810 |
| CC conformer 3 | 8 | 0.232090 | 0.232090 | -3.6e-16 | False | False | 0.232090 |
| CC(C)(C)O conformer 1 | 15 | 0.305019 | 0.305019 | -5.0e-16 | False | False | 0.314416 |
| CC(C)(C)O conformer 2 | 15 | 0.443601 | 0.443601 | -2.2e-16 | False | False | 0.443601 |
| CC(C)(C)O conformer 3 | 15 | 0.530364 | 0.530364 | +8.9e-16 | False | False | 0.668000 |
| Cc1ccccc1 conformer 1 | 15 | 0.089629 | 0.089629 | -3.5e-15 | True | True | 0.089629 |
| Cc1ccccc1 conformer 2 | 15 | 0.164523 | 0.164523 | +4.2e-15 | False | False | 0.164523 |
| Cc1ccccc1 conformer 3 | 15 | 0.120856 | 0.120856 | -9.9e-15 | True | True | 0.120856 |
| Cc1cc(C)cc(C)c1 conformer 1 | 21 | 0.177551 | 0.177551 | +5.4e-15 | False | False | 0.177551 |
| Cc1cc(C)cc(C)c1 conformer 2 | 21 | 0.323123 | 0.323123 | +1.7e-15 | False | False | 0.323123 |
| Cc1cc(C)cc(C)c1 conformer 3 | 21 | 0.234487 | 0.234487 | +1.2e-15 | False | False | 0.234487 |
| eta5-Cp model | 15 | 0.068828 | 0.068828 | +1.1e-14 | True | True | 0.068828 |
| eta2-alkene model | 7 | 0.000000 | 0.000000 | +7.3e-18 | True | True | 0.000000 |
| metal hydride model | 6 | 0.000000 | 0.000000 | +3.2e-16 | True | True | 0.000000 |
| agostic model | 5 | 0.000000 | 0.000000 | +4.2e-16 | True | True | 0.000000 |

Sets spyrmsd could not run:

| Set | Atoms | Why |
|---|---|---|
| NHC TS5RR | 104 | more than 5,000 automorphisms with H (enumeration is exponential) |
| CPA TS-1-major | 123 | more than 5,000 automorphisms with H (enumeration is exponential) |
| Ru TS_cis | 100 | more than 5,000 automorphisms with H (enumeration is exponential) |
| Ru TS_trans | 100 | more than 5,000 automorphisms with H (enumeration is exponential) |
| OH rotamer pair | 213 | more than 5,000 automorphisms (69 CH2 groups) |
| int4atrans | 100 | one structure (nothing to compare); H-included graph far past the cap |

### 7.2 iRMSD 0.2.0 (LGPL-3.0; isolated venv outside every repo; TJ Q-O1 B)

Run as `irmsd compare --inversion off` (eta's pairing never reflects), CLI only, stderr discarded unread, exit codes only. Wheel `irmsd-0.2.0-py3-none-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`, sha256 `3f2467ffaadc06f2077f952bbcbb0cc76f0a20aff631df9b886812d01741e4e5` (from PyPI metadata, checked by `pip --require-hashes`). iRMSD's value is a single-structure heuristic match; it is evidence, not the exact minimum.

| Block | Atoms | Member vs 0 | eta RMSD (A) | eta largest displacement (A) | iRMSD (A) | iRMSD exit | iRMSD s |
|---|---|---|---|---|---|---|---|
| NHC TS5RR | 104 | 1 | 0.6788 | 1.562 | 0.6788 | 0 | 0.1 |
| NHC TS5RR | 104 | 2 | 0.1976 | 1.114 | 0.1976 | 0 | 0.1 |
| NHC TS5RR | 104 | 3 | 0.1300 | 0.352 | 0.1300 | 0 | 0.1 |
| NHC TS5RR | 104 | 4 | 0.0652 | 0.178 | 0.0652 | 0 | 0.1 |
| NHC TS5RR | 104 | 5 | 0.2314 | 1.284 | 0.2314 | 0 | 0.1 |
| NHC TS5RR | 104 | 6 | 0.1840 | 1.135 | 0.1840 | 0 | 0.1 |
| NHC TS5RR | 104 | 7 | 0.1331 | 0.395 | 0.1331 | 0 | 0.1 |
| NHC TS5RR | 104 | 8 | 0.2465 | 1.273 | 0.2465 | 0 | 0.1 |
| CPA TS-1-major | 123 | 1 | 0.0376 | 0.126 | 0.0376 | 0 | 0.1 |
| CPA TS-1-major | 123 | 2 | 0.0381 | 0.125 | 0.0381 | 0 | 0.1 |
| CPA TS-1-major | 123 | 3 | 0.0209 | 0.057 | 0.0209 | 0 | 0.1 |
| CPA TS-1-major | 123 | 4 | 0.0400 | 0.132 | 0.0400 | 0 | 0.1 |
| CPA TS-1-major | 123 | 5 | 0.0416 | 0.147 | 0.0416 | 0 | 0.1 |
| CPA TS-1-major | 123 | 6 | 0.0633 | 0.194 | 0.0633 | 0 | 0.1 |
| CPA TS-1-major | 123 | 7 | 0.5188 | 2.486 | 0.5188 | 0 | 0.1 |
| CPA TS-1-major | 123 | 8 | 0.4881 | 2.375 | 0.4881 | 0 | 0.1 |
| Ru TS_cis | 100 | 1 | 0.3108 | 1.085 | 0.3108 | 0 | 0.1 |
| Ru TS_cis | 100 | 2 | 0.8264 | 4.474 | 0.8264 | 0 | 0.1 |
| Ru TS_cis | 100 | 3 | 0.8439 | 4.513 | 0.8439 | 0 | 0.1 |
| Ru TS_cis | 100 | 4 | 0.6087 | 1.932 | 0.6087 | 0 | 0.1 |
| Ru TS_cis | 100 | 5 | 0.3729 | 1.057 | 0.3729 | 0 | 0.1 |
| Ru TS_cis | 100 | 6 | 0.3193 | 0.914 | 0.3193 | 0 | 0.1 |
| Ru TS_cis | 100 | 7 | 0.7418 | 4.111 | 0.7609 | 0 | 0.1 |
| Ru TS_cis | 100 | 8 | 0.5385 | 1.354 | 0.5385 | 0 | 0.1 |
| Ru TS_trans | 100 | 1 | 0.7686 | 2.926 | 0.7686 | 0 | 0.1 |
| Ru TS_trans | 100 | 2 | 0.7510 | 3.033 | 0.7510 | 0 | 0.1 |
| Ru TS_trans | 100 | 3 | 0.2594 | 1.283 | 0.2594 | 0 | 0.1 |
| Ru TS_trans | 100 | 4 | 0.7641 | 4.113 | 0.7641 | 0 | 0.1 |
| Ru TS_trans | 100 | 5 | 0.3976 | 1.524 | 0.3976 | 0 | 0.1 |
| Ru TS_trans | 100 | 6 | 0.2413 | 1.207 | 0.2413 | 0 | 0.1 |
| Ru TS_trans | 100 | 7 | 0.8244 | 4.293 | 0.8244 | 0 | 0.1 |
| Ru TS_trans | 100 | 8 | 0.8956 | 3.013 | 0.8956 | 0 | 0.1 |

Of 32 block pairs, 32 returned a value (exit 0); iRMSD equals eta's RMSD to 1e-6 A on 31, is higher on 1 and lower on 0. Higher means the heuristic stopped above the exact minimum eta found; lower would mean eta missed a better pairing (or iRMSD paired outside the graph).

### 7.3 molalign/conformsd: could not run

| Tool | Licence | conda-forge | GitHub releases | PyPI | Outcome |
|---|---|---|---|---|---|
| molalign/conformsd (`qcuaeh/molalignlib`) | GPL-3.0 | not found | none | not found | not run (no binary; TJ's Q-O1 B covers iRMSD only) |

The CREST 3.0.2 binary is not iRMSD and offers no pairwise comparison, so it was not substituted. The molalign test skips cleanly while `ETA_RXNCAT_MOLALIGN` is unset.

## 8. Reproducing

`docs/prd/v0.10.4/pairing_measure/` holds the scripts (sha256 in the proof); `measure.py` writes the JSONs this page reads and `body.py` writes this page.

