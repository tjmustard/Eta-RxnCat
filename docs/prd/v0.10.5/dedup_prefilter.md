# v0.10.5 dedup: the principal-moment pre-filter and the profiled pairing (slice OPR.0.10.5.6)

TJ, Q-K2 (12-10 ~04:20–04:40Z): **"A + C (Rec)"**. A is a principal-moment pre-filter in front of the exact pairing (ADR-0106, PROPOSED, amending ADR-0098 decisions 4 and 7). C is a profile of the pairing and a speedup that changes no recorded value. Energy is never read (ADR-0097, ADR-0044). Every number below comes from `dedup_prefilter.json` beside this file, which the slice's harness wrote from the replay records.

The pairing is the exact hierarchical node assignment of J. M. Vásquez-Pérez, *J. Chem. Theory Comput.* 2026, 22 (12), 6118–6127, doi 10.1021/acs.jctc.6c00545 (as cited in the README).

## The rule

- Principal moments of inertia: mass-weighted, about the centre of mass, over the pairing's own atoms (free-rotor atoms left out), sorted ascending. Relative difference = max_k |I_k^a − I_k^b| / max(I_k^a, I_k^b).
- Above **0.061** the pair is not the same structure and no pairing is computed (`pairs_prefiltered`). Otherwise the pairing decides, as before. Basis: 2 × 0.030616 (PM-D1's largest merged-pair difference).
- A component whose larger moment is below **W / (1 − √(1 − 0.061))² ≈ 1,042 W** does not count. W is the largest mass-weighted residual Σ m|e|² of a pair the pairing merges: N r² of unit-mass residual (the site's RMSD r over the pairing's N own atoms) on the heaviest atoms first, each up to D² (D = 0.781 Å). For such a pair |√I_k^a − √I_k^b| ≤ √W for every principal moment, the first-order term included, so a counted component cannot pass 0.061: the filter never skips a pair the pairing would merge. W is per pair (12,396 amu·Å² floor for I–C≡C–C≡C–I, 1,563 for butane, at r = 0.125 Å). It can only skip less. Not covered: floating-point rounding at a pair exactly on the bound.
- On at the five merge-deciding sites (species dedup, openconf pre-dedup, TS sampler pre-dedup, refine-level ensemble merge, TS-ensemble merge). Off at the seed RMSD (`rmsd_to_seed`, `EnsemblePairing.measure`) and both mirror checks.

## C: the profile (CPA sampler pre-dedup, the largest per-pair cost)

`cProfile` over the CPA store's sampler pre-dedup replay at `7d8d02f`, through the host line (CPU, `--ram-mb 4096`): 17,767 pairings, 899 s in the pairing (50.6 ms per pair under the profiler), wall 909 s, peak RSS 115.5 MiB.

| Function (own time) | Calls | Own s | Cumulative s |
|---|---|---|---|
| `~:0(<method 'reduce' of 'numpy.ufunc' objects>)` | 19,864,618 | 574.22 | 574.22 |
| `pairing.py:649(_squared_distances)` | 3,198,060 | 236.98 | 748.76 |
| `pairing.py:661(_best_for_start)` | 146,962 | 27.7 | 115.12 |
| `pairing.py:473(_solve)` | 5,868,579 | 8.75 | 17.19 |
| `pairing.py:685(pair_rmsd)` | 17,767 | 6.49 | 898.39 |
| `_linalg.py:1667(svd)` | 751,890 | 4.43 | 7.8 |

**Verdict:** `_squared_distances` holds 749 s of 899 s (83 %), 3,198,060 calls (the rotation grid: 180 per pair), almost all in numpy's generic reduce summing a 3-wide axis. The assignment (`assign`, `_solve`) and the fits are small. PM-D1 expected the starts and alternations to dominate; the profile shows the distance matrix does.

**The speedup (`93f7b08`):** `_squared_distances` forms (dx·dx + dy·dy) + dz·dz, the same products added in the same order, so every value is bit-identical; `_best_for_start`'s inline copy of the formula calls it. No start, iteration, assignment or float changes. Tests compare the arrays and whole pairings against the Start functions bit for bit.

## The replay (before `7d8d02f`, after `51cac1e`)

PM-D1's private store copies, opened read-only; no engine; each run one host-line job (CPU, `--ram-mb 4096`). Sampler blocks through the v0.10.4 slice 06 driver; the TS-ensemble merges re-decided from the stored `ts_opt` geometries; the species dedups that could be mapped to stored geometries replayed through `dedup.py`.

| Case | TS | Merges (bytes) | Identical | Distinct starts | Pairs paired before → after | Pre-filtered | Skipped |
|---|---|---|---|---|---|---|---|
| CPA | TS-1-major | 52 (10,863) | yes | 16 | 377 → 377 | 0 | 0.0 % |
| CPA | TS-1-minor | 295 (62,115) | yes | 119 | 17,390 → 17,390 | 0 | 0.0 % |
| Ru | TS_cis | 514 (108,360) | yes | 65 | 10,564 → 10,564 | 0 | 0.0 % |
| Ru | TS_trans | 662 (139,389) | yes | 59 | 10,951 → 10,951 | 0 | 0.0 % |
| NHC | TS5RR | 343 (72,419) | yes | 136 | 27,081 → 27,081 | 0 | 0.0 % |
| NHC | TS5SS | 175 (37,017) | yes | 56 | 5,458 → 5,458 | 0 | 0.0 % |

Every block: `pairs_compared(after) + pairs_prefiltered(after) = pairs_compared(before)`; distinct starts and the searched set equal the record. **TS ensembles:** every level's re-decided merges and `rmsd_to_seed` are bit-identical before and after:

| Case | Ensemble | Candidates | Recorded merges | Re-decided = recorded pairs | Pre-filtered after |
|---|---|---|---|---|---|
| CPA | TS-1-major@gfn2_alpb_toluene | 4 | 0 | yes | 0 |
| CPA | TS-1-major@uma | 11 | 7 | yes | 0 |
| CPA | TS-1-minor@gfn2_alpb_toluene | 5 | 0 | yes | 0 |
| CPA | TS-1-minor@uma | 11 | 6 | yes | 0 |
| Ru | TS_cis@gfn2_alpb_toluene | 2 | 0 | yes | 0 |
| Ru | TS_cis@uma | 5 | 1 | yes | 0 |
| Ru | TS_trans@gfn2_alpb_toluene | 3 | 0 | yes | 0 |
| Ru | TS_trans@uma | 11 | 6 | yes | 0 |
| NHC | TS5RR@uma | 11 | 10 | yes | 0 |
| NHC | TS5SS@uma | 11 | 10 | yes | 0 |

**Species (minima) dedups.** The search: every `species_conformers` entry of the three run records, mapped through its unit's `geometry_opt` keys (in order) and the bound plan's species spec; a mapping counts only when the replay reproduces the recorded kept groups (their sizes and count, energy window included).

| Case | Species | Dedup inputs | Mapped | Identical before/after |
|---|---|---|---|---|
| CPA | A-1.0@gfn2_alpb_toluene | 1 | below two inputs | n/a |
| CPA | A-1.0@uma | 1 | below two inputs | n/a |
| CPA | B-1.0@gfn2_alpb_toluene | 1 | below two inputs | n/a |
| CPA | B-1.0@uma | 1 | below two inputs | n/a |
| Ru | int4atrans.0@gfn2_alpb_toluene | 9 | yes | yes |
| Ru | int4atrans.0@uma | 9 | yes | yes |
| NHC | M4.0@gfn2_alpb_toluene | 11 | yes | yes |
| NHC | M4.0@uma | 11 | yes | yes |
| NHC | R2.0@gfn2_alpb_toluene | 6 | **no (coverage gap)** | n/a |
| NHC | R2.0@uma | 6 | **no (coverage gap)** | n/a |

NHC R2 (both levels) is the gap: its replay merges three inputs the record keeps apart, so the order of the stored `geometry_opt` keys does not map to the dedup's inputs; it is not counted as replayed. The openconf pre-dedup's own inputs (the raw pool) are not stored, so that site is not replayed either.

**No merged pair above the tolerance.** The largest relative moment difference over every merged pair in the before run:

| Case | Sampler | Ensemble | Species | Smallest moment seen (amu·Å²) |
|---|---|---|---|---|
| CPA | 0.01837 | 0.00018 | — | 15,776 |
| Ru | 0.02710 | 0.00014 | 0.00024 | 4,638 |
| NHC | 0.03062 | 0.00010 | 0.00040 | 1,311 |

Largest overall: **0.030616** (NHC sampler), PM-D1's value; below 0.061.

**The floor on these cases.** Its upper bound per case, from all atoms of the heaviest structure (the pairing's own atoms leave rotor H out, which only lowers it): CPA ≤ 121,530 amu·Å², Ru ≤ 96,496 amu·Å², NHC ≤ 37,236 amu·Å². A component counts only at or above its pair's floor; the skips in the tables above are measured with it.

## The shares (as measured, never tuned)

Share = sampler pre-dedup replay minutes over the v0.10.4 job wall (Phase 3 body §6: Ru 130, NHC 106, CPA 57 min), an upper bound for the in-run share. The per-pair cost counts only pairs the pairing computed.

| Case | Pairs skipped | Replay wall before → after (min) | Pairing per pair before → after (ms) | Share before → after | 10 % line |
|---|---|---|---|---|---|
| CPA | 0.0 % | 14.74 → 4.02 | 49.4 → 13.21 | 25.9 % → 7.1 % | below |
| Ru | 0.0 % | 8.37 → 3.21 | 22.89 → 8.5 | 6.4 % → 2.5 % | below |
| NHC | 0.0 % | 15.6 → 4.68 | 28.51 → 8.39 | 14.7 % → 4.4 % | below |

A skips the pairs above (with the exact floor, fix round 2); C cuts each remaining pairing by the per-pair ratio. PM-D1 projected NHC and CPA above 10 % under A alone at a floor-free filter (12.0 % and 17.4 %). Measured here: below 10 %: CPA, Ru, NHC. Reported as measured, never tuned.

**Under the exact floor, A skips no pair on any of these cases** (pre-filtered: CPA 0 of 17,767, Ru 0 of 21,515, NHC 0 of 32,539). No component at or above its pair's floor differed by more than 0.061, so the pairing decided every pair. The drop in share is C's per-pair speedup alone. Fix round 1's floor skipped 32.9 % (CPA), 58.9 % (Ru) and 20.0 % (NHC); that was not shown safe, and the audit found merged copies it would skip on other structures.

## Jobs

| Run | Case | Wall | Peak RSS |
|---|---|---|---|
| before | CPA | 890 s | 124.0 MiB |
| before | Ru | 506 s | 183.2 MiB |
| before | NHC | 938 s | 149.3 MiB |
| after | CPA | 243 s | 122.4 MiB |
| after | Ru | 195 s | 183.4 MiB |
| after | NHC | 282 s | 149.7 MiB |

