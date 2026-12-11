# PROOF - OPR.0.10.5.6 the principal-moment pre-filter and a profiled pairing (TJ Q-K2 "A + C (Rec)")

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Every `## Proof contract` item maps to `proof/01-builder.md`: Start and pins (§1); the profile and speedup (§2); tests, mutations, the floor and the record field names (§3); both replays, the ensemble and species merges and the largest merged-pair moment difference (§4); the shares and the document path (§5); the pre-ruled pin moves (§6); the oracles and the r1 suite failure with its fix (§7).

## Artifacts

- proof/01-builder.md - guard CLEAR: replays 7d8d02f vs 93f7b08: 6 blocks merges byte-identical, 40 ensemble merges + 4 species dedups identical, 0 gate failures, max merged-pair moment diff 0.030616 < 0.061; shares CPA 25.7->4.9, Ru 6.4->0.9, NHC 14.8->3.5 pct (all below 10); _squared_distances 83 pct of pairing, bit-identical speedup; floor 10 amu.A2; suites extras 5900p/1s, no-extras 5897p/4s exit 0
- proof/02-builder.md - guard CLEAR: fix 1: floor M r^2/0.061 per pair (max 275.4 on the cases, < 1311); band test fails on 6902431's 10, passes on 142d634; after replay vs a0106/before 0 gate failures, skips identical to 6902431's after; shares CPA 25.9->4.8, Ru 6.4->0.9, NHC 14.7->3.5 pct; suites extras 5901p/1s, no-extras 5898p/4s exit 0
- proof/03-builder.md - guard CLEAR: fix 2: exact floor W/(1-sqrt(1-0.061))^2 ~1042 W (51cac1e); new tests (bowed I2C4, noisy p-C6H4I2) fail on 879e37f's floor, pass on mine; replay vs a0106/before 0 gate failures, merges identical, 0 pairs skipped on all cases; shares CPA 25.9->7.1, Ru 6.4->2.5, NHC 14.7->4.4 pct (C alone); suites extras 5903p/1s, no-extras 5900p/4s exit 0
- proof/04-qa.md - qa PASS: exact floor W/(1-sqrt(1-0.061))^2 verified (derivation vs code; probe4 3,791 pairs 0 merges changed, bound tight only on the boundary); mutate3 16/16; replay vs before 0 gate failures, 0 skipped; suites exit 0

## Residue / caveats

- Species dedups: 4 mapped, 2 unmapped (NHC R2 gfn2/uma: key order does not map); the openconf pre-dedup is not replayable (raw pool not stored). Stated in `proof/01-builder.md` §4.
- The small-moment floor is exact since fix round 2 (W / (1 − √(1 − 0.061))², `proof/03-builder.md`): the filter never skips a pair the pairing would merge, floating-point rounding at the exact bound aside. On the three stored cases it leaves the filter skipping 0 pairs; the shares fall by C's speedup alone. It goes to TJ with ADR-0106's approval (lead). Rounds 0 and 1's floors (10 amu·Å²; M r² / 0.061) are superseded.
- Shares are v0.10.4's upper-bound method (replay wall over job wall), not a fresh job.
