# DEDUP_BODY_08: the exact graph-consistent pairing, measured offline (OPR.0.10.4.8, frame evidence OPR.0.10.4.10, rotor rule OPR.0.10.4.11)

For TJ's approval of ADR-0098. Facts and sources only; every number below is from a file named beside it.

## 1. The one plain sentence

No released number moves: all nine released case plans are seeds-only, so the pairing is never built for them (count first).

## 2. D, B and B_H, measured (never picked)

- **The rotor rule (ADR-0098 decision 8; TJ b', 12-08: "b': contact test, D 0.781 (Rec)").** The H of a contact-free CH3, NH3 or SiH3 leave the comparison (the partition, the assignment, the fit, the RMSD and the displacement); every other H stays in (OH, CH2, a hydride, an agostic or bridging H). A candidate is a C, N or Si atom with exactly four neighbours: three H bonded only to it and one non-H atom. It is refused, and its H stay in, if any of its H has a second atom (any element, other than its centre) within the perceiver cutoff (covalent-radius sum + 0.45 A) in the reference or any member, or if its centre or any of its H is an uncertain atom (decision 5). A methyl at a different angle is the same conformer. Source: `free_rotor_hydrogens` and `RotorFreeGraph` in `conformers/pairing.py`; rows by `measure.py rotor <block>`.
- **D = 0.781 A** (TJ, Q-D6 A, 12-07: "A: 0.781 A (Rec)"; kept by b'). It lies inside the real gap (0.507, 1.026) A under the rule; the formula's midpoint is 0.767 A, and D is not re-derived. `measure.py ends` recomputes the ends and stops the run when the lower end leaves 0.507 +- 0.002 A or D leaves the gap. D sits 0.274 A above the lower end and 0.245 A below the upper.
  - **The gap exists.** With the frame, every distinct pair under 0.125 A RMSD moves an atom by at least 1.026 A while every same-structure pair on the four blocks moves its largest atom by at most 0.507 A (with the rotor rule). Without the rule the lower end was 0.536 A (NHC TS5RR, pair (143, 164), moved atom 101, an H of a methyl); the rule removes those H.
  - **Lower end under the rule, 0.507 A.** The largest displacement of any pair with RMSD < 0.125 A on the four blocks, guarded pairing with the rotor H left out, from the stored rows (`after_NHC_TS5RR_r.json` `0355fcf345b2…`, `after_CPA_TS-1-major_r.json` `c8a4ea0f4ecc…`, `after_Ru_TS_cis_r.json` `d50430eb3f35…`, `after_Ru_TS_trans_r.json` `941402feb781…`): NHC TS5RR 0.426, CPA TS-1-major 0.507, Ru TS_cis 0.000, Ru TS_trans 0.000. The maximum is CPA TS-1-major (pair (41, 53), RMSD 0.1237 A, moved atom 82); CPA has no rotor, so its end is unchanged. NHC's own end is 0.426 A. The `in_gap` threshold is the four-block end.
  - **Upper end, 1.026 A.** The smallest displacement of a distinct pair under 0.125 A RMSD: agostic H opened (99 atoms, RMSD 0.1036 A) against hydride 45 deg 1.132, OH rotamer 1.625.
  - **The frame.** Each hard case is set in a rigid frame of about 100 atoms, so that the same local change shows its real displacement: 94 Ar atoms at `numpy.random.default_rng(3).uniform(-6.0, 6.0, size=(94, 3)) + [12.0, 0.0, 0.0]`, identical in both structures, bonded to nothing, each a singleton class (`PairingGraph.build(..., singletons=frame)`), the model's own atoms first. The moves: the hydride (`metal_hydride()`, H index 1) turned in the yz plane to `[0, 1.6 sin t, 1.6 cos t]`; the agostic H (`agostic_methyl()`, H index 2) moved to `[2.55, 0.85, 0.0]`. Construction: `tests/unit/conformers/pairing_cases.py` (`frame_cases`); verdicts and table values asserted to 0.002 A by `test_frame_cases_reproduce_the_recorded_table`.
  - **Why the ends are taken over pairs under 0.125 A RMSD only.** A pair at or over 0.125 A is split by RMSD alone whatever D is, so its displacement says nothing about D. The 90 degree hydride shows it: in the 6-atom model the Kabsch fit rotates the whole model to absorb the moved atom, giving RMSD 0.211 A (RMSD alone splits it) and displacement 0.321 A; in the frame the RMSD is 0.219 A and the displacement 2.116 A. The 6-atom model's 0.321 A is not used as an end: RMSD alone already separates that pair.
  - **A 30 degree hydride shift merges, as TJ chose.** In the frame, with the rule, it moves the hydride 0.766 A (< D) at RMSD 0.081 A. The OH rotamer (1.625 A), the agostic H opened (1.026 A) and a 45 degree hydride shift (1.132 A) stay separate.
  - A methyl at the worst cyclic mismatch moves 2 r sin 30 = 1.03 A (r = 1.03 A), for context: D sits below it; the rotor rule is what merges a turned methyl.
  - `in_gap` is displacement above 0.507 A (the lower end under the rule): a merge whose displacement exceeds every displacement the measured same-structure pairs reach.
  - Kept structures (guarded rows, greedy first-kept) by RMSD alone / D = 0.508 / D = 0.781 / D = 1.025 A: NHC TS5RR 51 / 51 / 51 / 51; CPA TS-1-major 17 / 17 / 17 / 17; Ru TS_cis 24 / 24 / 24 / 24; Ru TS_trans 13 / 13 / 13 / 13. Any D in the gap keeps the RMSD-only counts.
- **B = 0.3063 A**, the largest heavy-contact spread: NHC TS5RR 0.0687 (pair [85, 87], member 79, d 1.638 -> 1.707); CPA TS-1-major 0.0433 (pair [5, 10], member 68, d 1.725 -> 1.769); Ru TS_cis 0.3063 (pair [1, 3], member 15, d 1.478 -> 1.784); Ru TS_trans 0.1260 (pair [0, 73], member 0, d 2.504 -> 2.378).
- **B_H = 0.2487 A**, the same over H-heavy contacts: NHC TS5RR 0.0125; CPA TS-1-major 0.0115; Ru TS_cis 0.2426; Ru TS_trans 0.2487.
  - Without the forming pairs: NHC TS5RR B 0.0687, B_H 0.0125; CPA TS-1-major B 0.0403, B_H 0.0115; Ru TS_cis B 0.3063, B_H 0.2426; Ru TS_trans B 0.1260, B_H 0.2487.
  - Rule: the largest |d_member - d_reference| over every pair bonded (perceiver cutoff, H one bond) in the reference or any member; source `measure.py spread`, blocks by sha256 in section 3.

## 3. Before and after, per block

Before = today's code replayed (`permutations_atoms_basis` + `min_rmsds`, greedy first-kept at 0.125 A). After = `pair_rmsd`, greedy first-kept at 0.125 A and displacement < D (ADR-0098), on the unguarded graph, the guarded graph (B, B_H above) with every H counted (no rule), and the guarded graph with the free-rotor H left out (the rotor rule, decision 8).

| Block | sha256 | Atoms | Members | Before basis | Before kept (today's code) | After kept (unguarded) | After kept (guarded, no rule) | After kept (rotor rule) |
|---|---|---|---|---|---|---|---|---|
| NHC TS5RR | `c95651da778e9223…` | 104 | 165 | heavy_only_fallback (192 automorphisms) | 45 | 76 | 76 | **51** |
| CPA TS-1-major | `46aabc98c6327852…` | 123 | 95 | all_atoms (65,536 automorphisms) | 17 | 17 | 17 | **17** |
| Ru TS_cis | `7ea43e6fda24038f…` | 100 | 24 | heavy_only_metal (4 automorphisms) | 24 | 24 | 24 | **24** |
| Ru TS_trans | `ce1e7c724a974fad…` | 100 | 13 | heavy_only_metal (16 automorphisms) | 13 | 13 | 13 | **13** |

**NHC TS5RR: 51 kept under the rotor rule, 76 without it (guarded; 76 unguarded), against 45 under ADR-0096's heavy-only fallback and 45 measured for today's code in this replay.** CPA 17, Ru TS_cis 24 and Ru TS_trans 13 are the same with and without the rule (`measure.py rules` stops the page otherwise).

### NHC TS5RR

- First ten kept: before [0, 1, 5, 8, 12, 16, 17, 18, 19, 21]; after (unguarded) [0, 1, 2, 3, 5, 12, 13, 16, 17, 19]; after (guarded, no rule) [0, 1, 2, 3, 5, 12, 13, 16, 17, 19]; after (rotor rule) [0, 1, 5, 8, 12, 13, 16, 17, 18, 19].
- Free rotors: 4 accepted (centres [46, 47, 48, 100]; 12 H left out of 104 atoms, 92 compared); refused: none. Lower end under the rule 0.426 A.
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
  - … 71 more: all 86 are in Appendix A (NHC_TS5RR).
- Classes 72, largest class 9; guarded run: 6 singleton atoms, 72 classes.
- Cost: after 39.3 ms/pair (13530 pairs, 531 s, peak RSS 130 MiB, 52 tree nodes); before replay 3 s, peak RSS 372 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 0 of 13530; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### CPA TS-1-major

- First ten kept: before [0, 7, 14, 19, 23, 26, 27, 31, 53, 57]; after (unguarded) [0, 7, 14, 19, 23, 26, 27, 31, 53, 57]; after (guarded, no rule) [0, 7, 14, 19, 23, 26, 27, 31, 53, 57]; after (rotor rule) [0, 7, 14, 19, 23, 26, 27, 31, 53, 57].
- Free rotors: 0 accepted (centres []; 0 H left out of 123 atoms, 123 compared); refused: none. Lower end under the rule 0.507 A.
- Before-merges that the pairing does not merge: **0** of 78; of these 0 differ in a hydrogen (the largest move is an H).
- Classes 60, largest class 4; guarded run: 7 singleton atoms, 93 classes.
- Cost: after 48.8 ms/pair (4465 pairs, 218 s, peak RSS 132 MiB, 26 tree nodes); before replay 614 s, peak RSS 534 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 0 of 4465; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### Ru TS_cis

- First ten kept: before [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (unguarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (guarded, no rule) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (rotor rule) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].
- Free rotors: 7 accepted (centres [15, 16, 35, 38, 55, 58, 61]; 21 H left out of 100 atoms, 79 compared); refused: centre 41: uncertain [41] (fail-safe, decision 5: the atom is in this block's guard set, section 5 lists its events, e.g. a heavy pair within B of the perceiver cutoff; the rotor stays in the comparison; not a contact refusal). Lower end under the rule 0.000 A.
- Before-merges that the pairing does not merge: **0** of 0; of these 0 differ in a hydrogen (the largest move is an H).
- Classes 72, largest class 6; guarded run: 18 singleton atoms, 72 classes.
- Cost: after 35.9 ms/pair (276 pairs, 10 s, peak RSS 127 MiB, 55 tree nodes); before replay 0 s, peak RSS 126 MiB.
- Bias, implemented against the unconstrained prototype (Hungarian per class, one start): non-automorphic prototype mappings 138 of 276; same/different flips at 0.125 A: 0; implemented non-automorphic: 0 (asserted on every mapping).
### Ru TS_trans

- First ten kept: before [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (unguarded) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (guarded, no rule) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]; after (rotor rule) [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].
- Free rotors: 8 accepted (centres [15, 16, 35, 38, 41, 55, 58, 61]; 24 H left out of 100 atoms, 76 compared); refused: none. Lower end under the rule 0.000 A.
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
| hydride 15 deg in a frame (100 atoms) | 100 | 98 | 0.0404 | 0.390 | 1 | same | same |
| hydride 30 deg in a frame (100 atoms) | 100 | 98 | 0.0801 | 0.774 | 1 | same | same |
| hydride 45 deg in a frame (100 atoms) | 100 | 98 | 0.1184 | 1.145 | 1 | different | different |
| hydride 90 deg in a frame (100 atoms) | 100 | 98 | 0.2188 | 2.116 | 1 | different | different |
| agostic H opened in a frame (99 atoms) | 99 | 97 | 0.1036 | 1.026 | 2 | different | different |

The OH pair has all-atom RMSD 0.1119 A (< 0.125 A: RMSD alone merges it) and displacement 1.625 A (>= D: the displacement check keeps it apart). Routes and licence evidence: `tests/unit/conformers/data/pairing/SOURCES.md`.

### 6.1 The rotor hard cases (slice 11): without the rule and with it

Each case is paired twice on the same graph and frame: with every H counted (no rule) and with the free-rotor H left out (rotor rule, `free_rotor_hydrogens` over the pair). Verdict at RMSD < 0.125 A and D = 0.781 A.

| Case | Atoms | Rotors (centre) | Refused | Without the rule: RMSD / displacement / verdict | With the rule: RMSD / displacement / verdict | Moved atom (with) |
|---|---|---|---|---|---|---|
| Ir-CH3 methyl turned 60 deg, in the frame | 100 | [2] | none | 0.1762 / 1.020 / different | 0.0000 / 0.000 / same | 1 |
| hydride 30 deg, in the frame | 100 | [2] | none | 0.0801 / 0.774 / same | 0.0809 / 0.766 / same | 1 |
| hydride 45 deg, in the frame | 100 | [2] | none | 0.1184 / 1.145 / different | 0.1196 / 1.132 / different | 1 |
| agostic H opened, in the frame | 99 | none | centre 1: contact (2, 0) 1.85 A < 2.36 A | 0.1036 / 1.026 / different | 0.1036 / 1.026 / different | 2 |
| OH rotamer, 70 C | 213 | [70] | none | 0.1119 / 1.625 / different | 0.1127 / 1.625 / different | 71 |

The agostic H has one bond (to C) in the perceiver's graph, so its CH3 is a candidate; its Ti-H contact (1.85 A, inside the 2.36 A cutoff) refuses the rotor, so every H stays in and the case is unchanged. The hydride is not a rotor H; the OH is not a candidate (two neighbours); the far CH3 of the OH pair is a rotor and does not move.

## 7. Oracles (test-only; evidence, not a gate)

**Provenance (slice 11):** every oracle run in this section is slice 08's, unchanged since, and was not re-run in slices 10 or 11; the rest of this section is carried over unchanged.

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

`docs/prd/v0.10.4/pairing_measure/` holds the scripts (sha256 in the proof); `measure.py` writes the JSONs this page reads (`measure.py rotor <block>`, then `ends` and `rules`, for the rotor rule) and `body.py` writes this page.


## Appendix A. Every before-merge the pairing does not merge (all blocks)

Before = today's code (`permutations_atoms_basis` + `min_rmsds`) merged the member into the kept one at < 0.125 A. After = `pair_rmsd` (unguarded graph) with the same threshold and displacement < D. The before RMSD is on the same atoms with the best automorphism of today's basis; the after columns are the pairing's own. The last column gives the verdict of the same pair under the rotor rule (guarded graph, free-rotor H left out). Nothing here points at scratch.

Of these 86 pairs, 58 merge under the rotor rule. The other 28 stay split (28 of them by RMSD alone, 0.125-0.166 A; the largest displacement of any of them is 0.597 A).

### NHC TS5RR: all 86 before-merges the pairing does not merge

| Member | Into | Before RMSD (A) | After RMSD (A) | Largest displacement (A) | Moved atom | Moved element | Merges under the rotor rule |
|---|---|---|---|---|---|---|---|
| 2 | 0 | 0.0841 | 0.1976 | 1.114 | 101 | H | yes |
| 3 | 0 | 0.1111 | 0.1300 | 0.352 | 101 | H | yes |
| 6 | 0 | 0.0597 | 0.1840 | 1.135 | 101 | H | yes |
| 7 | 0 | 0.1166 | 0.1331 | 0.395 | 101 | H | yes |
| 10 | 0 | 0.0659 | 0.1831 | 1.110 | 101 | H | yes |
| 11 | 0 | 0.1088 | 0.1987 | 1.095 | 102 | H | yes |
| 13 | 1 | 0.1201 | 0.1684 | 0.589 | 94 | H | no |
| 20 | 5 | 0.1189 | 0.2148 | 1.250 | 103 | H | no |
| 24 | 18 | 0.0271 | 0.1675 | 1.012 | 101 | H | yes |
| 25 | 21 | 0.0960 | 0.1995 | 1.074 | 103 | H | yes |
| 30 | 19 | 0.1176 | 0.1347 | 0.395 | 102 | H | yes |
| 34 | 0 | 0.1227 | 0.1411 | 0.318 | 78 | H | no |
| 35 | 32 | 0.1186 | 0.1269 | 0.322 | 83 | H | yes |
| 36 | 0 | 0.1036 | 0.1955 | 1.051 | 102 | H | yes |
| 40 | 5 | 0.1245 | 0.1306 | 0.314 | 89 | O | no |
| 41 | 31 | 0.0821 | 0.1850 | 0.965 | 101 | H | yes |
| 42 | 21 | 0.0488 | 0.1799 | 1.085 | 103 | H | yes |
| 46 | 33 | 0.0950 | 0.1903 | 0.914 | 101 | H | yes |
| 49 | 18 | 0.0846 | 0.1953 | 1.047 | 103 | H | yes |
| 51 | 21 | 0.0484 | 0.1764 | 1.120 | 102 | H | yes |
| 54 | 19 | 0.0830 | 0.1905 | 1.054 | 103 | H | yes |
| 55 | 19 | 0.1216 | 0.2133 | 1.272 | 101 | H | yes |
| 58 | 19 | 0.1202 | 0.2200 | 1.157 | 103 | H | no |
| 59 | 57 | 0.0885 | 0.1961 | 1.237 | 101 | H | yes |
| 60 | 43 | 0.1239 | 0.1390 | 0.366 | 37 | H | no |
| 61 | 57 | 0.0597 | 0.1742 | 1.008 | 102 | H | yes |
| 63 | 28 | 0.1155 | 0.2070 | 1.048 | 103 | H | no |
| 66 | 47 | 0.1220 | 0.1382 | 0.266 | 16 | H | no |
| 69 | 43 | 0.0803 | 0.1898 | 1.128 | 102 | H | yes |
| 70 | 53 | 0.1123 | 0.1291 | 0.289 | 102 | H | yes |
| 71 | 43 | 0.1111 | 0.2106 | 1.191 | 103 | H | yes |
| 75 | 57 | 0.0995 | 0.2041 | 1.294 | 101 | H | yes |
| 77 | 28 | 0.0553 | 0.1760 | 1.043 | 103 | H | yes |
| 78 | 43 | 0.1048 | 0.2082 | 1.195 | 101 | H | yes |
| 85 | 52 | 0.0462 | 0.1722 | 1.045 | 102 | H | yes |
| 86 | 43 | 0.1173 | 0.2091 | 1.068 | 102 | H | no |
| 87 | 28 | 0.1037 | 0.2117 | 1.275 | 103 | H | yes |
| 89 | 57 | 0.0781 | 0.1915 | 1.172 | 101 | H | yes |
| 92 | 21 | 0.1224 | 0.1322 | 0.340 | 101 | H | no |
| 93 | 43 | 0.1227 | 0.1403 | 0.423 | 102 | H | no |
| 94 | 76 | 0.0452 | 0.1797 | 1.084 | 102 | H | yes |
| 96 | 67 | 0.1066 | 0.1952 | 1.066 | 103 | H | yes |
| 97 | 83 | 0.0787 | 0.1908 | 1.088 | 102 | H | yes |
| 98 | 53 | 0.0753 | 0.1909 | 1.131 | 101 | H | yes |
| 99 | 43 | 0.1175 | 0.2081 | 1.094 | 101 | H | yes |
| 101 | 100 | 0.0821 | 0.1864 | 0.964 | 103 | H | yes |
| 102 | 81 | 0.0147 | 0.1706 | 1.029 | 103 | H | yes |
| 103 | 100 | 0.0392 | 0.1742 | 1.078 | 101 | H | yes |
| 105 | 91 | 0.0281 | 0.1716 | 1.020 | 103 | H | yes |
| 106 | 43 | 0.0877 | 0.2019 | 1.196 | 103 | H | yes |
| 107 | 33 | 0.1070 | 0.2120 | 1.113 | 102 | H | no |
| 108 | 52 | 0.0554 | 0.1694 | 0.980 | 102 | H | yes |
| 110 | 47 | 0.1176 | 0.1370 | 0.288 | 78 | H | no |
| 112 | 33 | 0.1208 | 0.2080 | 1.112 | 101 | H | no |
| 113 | 57 | 0.0821 | 0.1937 | 1.185 | 103 | H | yes |
| 115 | 91 | 0.0528 | 0.1821 | 1.072 | 101 | H | yes |
| 116 | 83 | 0.0491 | 0.1691 | 1.065 | 102 | H | yes |
| 119 | 33 | 0.1183 | 0.2081 | 1.137 | 101 | H | no |
| 120 | 53 | 0.0754 | 0.1888 | 1.128 | 103 | H | yes |
| 121 | 43 | 0.1207 | 0.2117 | 1.236 | 101 | H | no |
| 123 | 43 | 0.1176 | 0.1366 | 0.323 | 102 | H | no |
| 125 | 33 | 0.1100 | 0.1355 | 0.358 | 78 | H | no |
| 126 | 57 | 0.1069 | 0.2013 | 1.083 | 102 | H | yes |
| 128 | 57 | 0.0941 | 0.2016 | 1.282 | 103 | H | yes |
| 130 | 43 | 0.1232 | 0.1406 | 0.318 | 101 | H | no |
| 131 | 28 | 0.1224 | 0.1409 | 0.273 | 37 | H | no |
| 132 | 57 | 0.0862 | 0.1992 | 1.276 | 103 | H | yes |
| 134 | 111 | 0.0903 | 0.1942 | 1.093 | 101 | H | yes |
| 136 | 5 | 0.1175 | 0.1346 | 0.289 | 102 | H | no |
| 137 | 133 | 0.0157 | 0.1717 | 1.039 | 101 | H | yes |
| 140 | 33 | 0.1149 | 0.1351 | 0.483 | 82 | H | no |
| 141 | 57 | 0.1172 | 0.2168 | 1.288 | 103 | H | no |
| 142 | 19 | 0.1240 | 0.2228 | 1.251 | 101 | H | no |
| 143 | 57 | 0.0972 | 0.2020 | 1.138 | 103 | H | yes |
| 147 | 53 | 0.0462 | 0.1800 | 1.113 | 103 | H | yes |
| 149 | 118 | 0.0648 | 0.1691 | 0.978 | 101 | H | yes |
| 150 | 133 | 0.0498 | 0.1814 | 1.086 | 103 | H | yes |
| 151 | 133 | 0.0262 | 0.1741 | 1.017 | 103 | H | yes |
| 153 | 148 | 0.1229 | 0.2158 | 1.198 | 102 | H | no |
| 154 | 57 | 0.1167 | 0.2031 | 1.246 | 101 | H | yes |
| 155 | 81 | 0.1065 | 0.2070 | 1.075 | 101 | H | yes |
| 156 | 57 | 0.1241 | 0.1436 | 0.483 | 103 | H | no |
| 157 | 53 | 0.0874 | 0.1925 | 1.056 | 103 | H | yes |
| 158 | 95 | 0.1161 | 0.1269 | 0.247 | 65 | H | yes |
| 161 | 47 | 0.1226 | 0.1436 | 0.317 | 78 | H | no |
| 164 | 43 | 0.1231 | 0.1866 | 0.957 | 102 | H | no |

### CPA TS-1-major: all 0 before-merges the pairing does not merge

| Member | Into | Before RMSD (A) | After RMSD (A) | Largest displacement (A) | Moved atom | Moved element | Merges under the rotor rule |
|---|---|---|---|---|---|---|---|

### Ru TS_cis: all 0 before-merges the pairing does not merge

| Member | Into | Before RMSD (A) | After RMSD (A) | Largest displacement (A) | Moved atom | Moved element | Merges under the rotor rule |
|---|---|---|---|---|---|---|---|

### Ru TS_trans: all 0 before-merges the pairing does not merge

| Member | Into | Before RMSD (A) | After RMSD (A) | Largest displacement (A) | Moved atom | Moved element | Merges under the rotor rule |
|---|---|---|---|---|---|---|---|

