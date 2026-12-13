# v0.10.6 dedup: the exact RMSD bound in place of the moments pre-filter (slice OPR.0.10.6.2)

TJ, Q-L2 (12-13): **"A: replace it (Rec)"** (ADR-0108, PROPOSED). Every number below comes from
`dedup_exact_bound.json` beside this file, which the slice's harness wrote from the replay records.

## The rule

Before pairing two structures at a merge-deciding site, compute RMSD ≥ √(Σₖ (σₖᵃ − σₖᵇ)² / N) over the pairing's own N
atoms (free-rotor atoms left out), each structure centred on its mean; σₖ are the singular values of the N × 3 matrix,
by direct SVD (Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI 10.1093/qmath/11.1.50). Skip the pairing when the
bound is over the site's limit by more than 1e-9 Å. The pairing is the exact hierarchical node assignment of
J. M. Vásquez-Pérez, *J. Chem. Theory Comput.* **2026**, *22*, 6118–6127, DOI 10.1021/acs.jctc.6c00545.

## The replay (before `92206ae`, after `9d32e12`)

The v0.10.4 stores of CPA, Ru and NHC as private copies, opened read-only; no engine; each run one host-line job (CPU,
`--ram-mb 4096`). Sampler blocks through the v0.10.4 slice 06 driver; the TS-ensemble merges re-decided from the stored
`ts_opt` geometries; the species dedups that map to stored geometries replayed through `dedup.py`.

| Case | Sampler pairs | Skipped | Fraction | Wrong skips (all phases) | Sampler replay, min | Share of the v0.10.4 job |
|---|---|---|---|---|---|---|
| CPA | 17,767 | 10,274 | 57.8 % | 0 | 4.07 → 1.74 | 7.1 % → 3.1 % |
| Ru | 21,515 | 11,375 | 52.9 % | 0 | 3.32 → 1.2 | 2.6 % → 0.9 % |
| NHC | 32,539 | 12,465 | 38.3 % | 0 | 4.86 → 2.92 | 4.6 % → 2.8 % |

Time saved in the sampler replay: CPA 2.3 min, Ru 2.1 min, NHC 1.9 min. Share = sampler replay minutes over the v0.10.4 job wall (Ru 130, NHC 106,
CPA 57 min), v0.10.5's method; an upper bound for the in-run share.

## Gates (all passed, 0 failures)

**Sampler blocks.** Merge lists byte-identical, distinct starts and searched set equal the record, on every block:

| Case | TS | Merges (bytes) | Identical | Distinct starts | Pairs paired before → after | Skipped |
|---|---|---|---|---|---|---|
| CPA | TS-1-major | 52 (10,863) | yes | 16 | 377 → 308 | 69 |
| CPA | TS-1-minor | 295 (62,115) | yes | 119 | 17,390 → 7,185 | 10,205 |
| Ru | TS_cis | 514 (108,360) | yes | 65 | 10,564 → 1,887 | 8,677 |
| Ru | TS_trans | 662 (139,389) | yes | 59 | 10,951 → 8,253 | 2,698 |
| NHC | TS5RR | 343 (72,419) | yes | 136 | 27,081 → 16,319 | 10,762 |
| NHC | TS5SS | 175 (37,017) | yes | 56 | 5,458 → 3,755 | 1,703 |

**TS ensembles.** Re-decided merges and `rmsd_to_seed` identical before and after:

| Case | Ensemble | Candidates | Recorded merges | Identical | Skipped after |
|---|---|---|---|---|---|
| CPA | TS-1-major@gfn2_alpb_toluene | 4 | 0 | yes | 0 |
| CPA | TS-1-major@uma | 11 | 7 | yes | 0 |
| CPA | TS-1-minor@gfn2_alpb_toluene | 5 | 0 | yes | 4 |
| CPA | TS-1-minor@uma | 11 | 6 | yes | 10 |
| Ru | TS_cis@gfn2_alpb_toluene | 2 | 0 | yes | 1 |
| Ru | TS_cis@uma | 5 | 1 | yes | 7 |
| Ru | TS_trans@gfn2_alpb_toluene | 3 | 0 | yes | 3 |
| Ru | TS_trans@uma | 11 | 6 | yes | 18 |
| NHC | TS5RR@uma | 11 | 10 | yes | 0 |
| NHC | TS5SS@uma | 11 | 10 | yes | 0 |

For Ru `TS_trans@gfn2_alpb_toluene` the re-decided `rmsd_to_seed` differs from the stored record's in both runs (as in
v0.10.5's replay), so it is not from this change.

**Species dedups.**

| Case | Species | Dedup inputs | Mapped | Identical | Skipped after |
|---|---|---|---|---|---|
| CPA | A-1.0@gfn2_alpb_toluene | 1 | below two inputs | n/a | n/a |
| CPA | A-1.0@uma | 1 | below two inputs | n/a | n/a |
| CPA | B-1.0@gfn2_alpb_toluene | 1 | below two inputs | n/a | n/a |
| CPA | B-1.0@uma | 1 | below two inputs | n/a | n/a |
| Ru | int4atrans.0@gfn2_alpb_toluene | 9 | yes | yes | 21 |
| Ru | int4atrans.0@uma | 9 | yes | yes | 21 |
| NHC | M4.0@gfn2_alpb_toluene | 11 | yes | yes | 15 |
| NHC | M4.0@uma | 11 | yes | yes | 15 |
| NHC | R2.0@gfn2_alpb_toluene | 6 | **no (coverage gap)** | n/a | n/a |
| NHC | R2.0@uma | 6 | **no (coverage gap)** | n/a | n/a |

- **No wrong skip.** Every skipped pair was also paired in full, outside the timing, and none was the same structure.
- **The bound held.** On every paired call of both runs, bound ≤ the pairing's RMSD + 1e-9 Å. The largest bound on a
  merged pair was 0.0704 Å against the 0.125 Å limit.
- **Count identity.** On every block, ensemble and species record, compared + refused + skipped after equals the same
  sum before.
- **Coverage gaps.** NHC's R2 species dedup (both levels) does not map to stored inputs: its replay does not reproduce
  the recorded groups. The conformer pool pre-dedup's own inputs (the raw pool) are not stored, so that site is not
  replayed.

## Time and memory

| Case | Sampler wall, s | Pairing per computed pair, ms | Skipped pair, ms | Full pairing of skips (untimed), s | Peak RSS before / after |
|---|---|---|---|---|---|
| CPA | 244.17 → 104.36 | 13.48 → 13.2 | 0.081 | 136.17 | 124.8 / 125.4 MiB |
| Ru | 199.38 → 71.76 | 8.87 → 6.2 | 0.08 | 121.74 | 186.7 / 187.3 MiB |
| NHC | 291.72 → 175.11 | 8.8 → 8.43 | 0.074 | 106.33 | 154.6 / 155.9 MiB |

The per-pair pairing time is over the pairs each run computed; the sets differ, so it is not a like-for-like speed.

## Jobs

| Job | Code | Exit | Wall, with the queue wait | Ended (UTC) |
|---|---|---|---|---|
| eta-0106-s02-before | `92206ae` | 75 | 3600 s | 2026-12-13T08:18:46Z |
| eta-0106-s02-before | `92206ae` | 0 | 3764 s | 2026-12-13T09:26:30Z |
| eta-0106-s02-after | `9d32e12` | 75 | 3600 s | 2026-12-13T10:27:08Z |
| eta-0106-s02-after | `9d32e12` | 0 | 1622 s | 2026-12-13T10:59:10Z |

Exit 75 is the host line being busy; the job was resubmitted. Harness `s06.py` sha256
`e8ac54c9ea17…`, gate script `compare.py` `7b7db93c4ca3…`, v0.10.4 driver
`ru_replay.py` `38a87b26088a…`.
