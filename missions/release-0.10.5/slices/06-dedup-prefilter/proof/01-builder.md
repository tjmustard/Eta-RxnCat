---
slice: OPR.0.10.5.6
candidate_sha: e86705a
artifact_type: guard
verdict: CLEAR
money_evidence: "replays 7d8d02f vs 93f7b08: 6 blocks merges byte-identical, 40
  ensemble merges + 4 species dedups identical, 0 gate failures, max merged-pair
  moment diff 0.030616 < 0.061; shares CPA 25.7->4.9, Ru 6.4->0.9, NHC 14.8->3.5
  pct (all below 10); _squared_distances 83 pct of pairing, bit-identical
  speedup; floor 10 amu.A2; suites extras 5900p/1s, no-extras 5897p/4s exit 0"
---

# Builder evidence: OPR.0.10.5.6, the principal-moment pre-filter and the profiled pairing (TJ Q-K2 "A + C (Rec)")

Start `7d8d02f` (slice 05's audit close-out). Build commits: `0623997` (feat: the filter, floor, record fields, seed path, tests, the ADR-0106 floor line), `93f7b08` (perf: the bit-identical distance sum), `06b06c4` (lore hash resync), `e86705a` (fix: a test helper's id reuse; the doc). `e28e6f2` between them is slice 03's audit close-out, not this slice. This is builder evidence, not a QA verdict. ADR-0106 is PROPOSED; the only lore edit is the one floor line the lead ruled (12-10 06:03Z), committed in `0623997`; nothing was approved. Scratch: `<scratch>/s0106/` (harness, scripts, logs), the replay worktree `<scratch>/r0105/wt` (now at `93f7b08`, left for the lead). Nothing in scratch is committed. No engine ran. `tests/candidate_outputs/` and `spec/archive/` were not read.

## Proof contract

### 1. Start, the pin count, and the fresh-run tests that hold a skipped pair

- Start: `7d8d02f478ab04f6966939f1f71902b3392d173a` (`git rev-parse HEAD` before any edit).
- Pins counted (SR-4). Stored-record pins (never re-run): the three `tests/fixtures/v0.10.4/*.uma-ens/scheduler_run.json`; their dump tests (`test_dump_stability`, `test_case_dump_pins`) pass unchanged. `pairs_compared` appears in `tests/unit/conformers/{test_dedup_fallback,test_dedup_sites,test_mirror_pairing}.py`, `tests/unit/orchestrator/{test_dedup_fallback_record,test_dedup_sites_ts,test_pairing_refusal_ts,test_species_dedup_records}.py` and `tests/unit/orchestrator/data/no_embedding_{default,fallback}_record.json`. `assert_json_close` users: `test_no_embedding_plan`, `test_plan_compat_v090`, `tests/unit/thermo/test_ts.py`, `test_five_tier_harness`, `tests/unit/utils/test_json_close.py`, and two e2e files.
- Fresh-run tests that hold a pair the filter skips (each found by running the targeted set with the filter on): `test_dedup_sites_ts::test_the_ensemble_decides_with_the_pairing`, `test_dedup_sites_ts::test_the_refinement_decides_with_the_pairing`, and `test_no_embedding_plan::test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[default|fallback]`. No other targeted test moved.

### 2. The profile and the speedup

- Command: `python3 hacf-host.py job run --job exec0105-06-prof --ram-mb 4096 ... -- bash <scratch>/s0106/slot.sh` (MODE=prof), inside: host check, then `/usr/bin/time -v .venv/bin/python <scratch>/s0106/prof.py <ru_replay.py> <cpa store> ... uma`, at `7d8d02f` in the worktree. Job exit 0, job wall 1250 s (incl. queue); process wall 909 s, peak RSS 115.5 MiB.
- 17,767 pairings, 898.8 s in the pairing (50.6 ms per pair under the profiler).

| Function | Calls | Own s | Cumulative s |
|---|---|---|---|
| numpy `ufunc.reduce` | 19,864,618 | 574.2 | 574.2 |
| `pairing.py _squared_distances` | 3,198,060 | 237.0 | 748.8 |
| `pairing.py _best_for_start` | 146,962 | 27.7 | 115.1 |
| `pairing.py _solve` | 5,868,579 | 8.8 | 17.2 |
| `pairing.py pair_rmsd` | 17,767 | 6.5 | 898.4 |
| `numpy svd` | 751,890 | 4.4 | 7.8 |

- Verdict: `_squared_distances` = 749 s of 899 s (83 %), 180 calls per pair (the icosahedral grid), dominated by numpy's generic reduce over the 3-wide axis. `assign`/`_solve` 20.9 s, `_kabsch` 16.2 s. PM-D1 expected the starts and alternations; the profile names the distance matrix.
- Speedup (`93f7b08`): `_squared_distances` returns `(dx*dx + dy*dy) + dz*dz`, the same products summed in the same order as the old `sum(axis=2)` over 3 values, so bit-identical; `_best_for_start`'s inline copy calls it. Per-pair gain, measured on the replays (pairs the pairing computed): CPA 49.17 → 13.37 ms, Ru 22.88 → 6.40 ms, NHC 28.64 → 8.30 ms (the after figure includes no filter cost: skipped pairs are counted apart at ~0.1 ms).
- Bit-identity tests: `test_squared_distances_are_bit_identical_to_the_start` (array bytes against the Start formula, n = 1..120) and `test_the_pairing_is_bit_identical_to_the_start` (64 pairings of 4 molecules: every `PairResult` field, mapping, RMSD, displacement, start, starts, steps, equal to the Start `_squared_distances` + `_best_for_start`). No change needing a different count or float was considered (none was needed).

### 3. Tests, mutations, the floor, the record fields

New tests: `tests/unit/conformers/test_dedup_prefilter.py` (10) and `tests/unit/orchestrator/test_dedup_prefilter_ts.py` (1), all pass.

| SPEC test | Test |
|---|---|
| over tolerance: no pairing (RotorFreeGraph.pair calls 0), same false, pairs_prefiltered rises | `test_a_pair_over_the_tolerance_is_not_paired` |
| under tolerance: the pairing decides, equal to the unfiltered pairing | `test_a_pair_under_the_tolerance_is_decided_by_the_pairing` |
| moments invariant to rotation, translation, permutation | `test_the_moments_ignore_rotation_translation_and_atom_order` |
| the floor: near-linear copy not skipped, merged | `test_the_floor_keeps_a_near_linear_copy_for_the_pairing` |
| seed RMSD for an over-tolerance candidate | `test_an_over_tolerance_member_keeps_its_rmsd_to_seed` |
| mirror path never filtered | `test_the_mirror_checks_are_never_filtered` |
| record: both fields omitted at 0; a v0.10.4 record round-trips | `test_the_record_omits_both_fields_at_zero`, `test_a_v0104_record_round_trips_to_its_bytes` |
| speedup bit-identical | the two tests in §2 |

Mutations (`<scratch>/s0106/mutate.py`: each on a scratch copy of `src`, `PYTHONPATH` first, import path checked; both new test files run):

| Mutation | Caught by (exit 1) |
|---|---|
| filter removed | `test_a_pair_over_the_tolerance_is_not_paired` |
| tolerance → 0.0 | `test_a_pair_under_the_tolerance_is_decided_by_the_pairing` (+4 others) |
| floor dropped | `test_the_floor_keeps_a_near_linear_copy_for_the_pairing` |
| seed RMSD routed through `compare` | `test_an_over_tolerance_member_keeps_its_rmsd_to_seed` |
| a skip returned as `same=True` | `test_a_pair_over_the_tolerance_is_not_paired` (+1) |
| (extra) constructor default `prefilter=True` (mirror filtered) | `test_the_mirror_checks_are_never_filtered` (+1) |
| (extra) speedup sum reordered `dx² + (dy² + dz²)` | `test_squared_distances_are_bit_identical_to_the_start` |

- **Floor:** `PREFILTER_MOMENT_FLOOR_AMU_ANGSTROM2 = 10.0` amu·Å². Reason: a near-linear structure's smallest moment is Σ m d⊥², and copies within the 0.125 Å dedup RMSD differ in it by about M × 0.125² (10 amu·Å² at M = 640 amu); a component whose larger moment is below the floor does not count. Measured: the smallest moment of any structure compared in the before replay is 1,311 amu·Å² (NHC), so the floor skipped nothing on the stored blocks. The ADR-0106 line is in `0623997`.
- **Record fields:** `DedupPairingRecord.pairs_prefiltered` (int) and `DedupPairingRecord.prefilter_moment_tolerance_rel` (dimensionless, set to 0.061 only when `pairs_prefiltered` > 0); both popped by `_omit_unset` at 0.
- **Where:** `EnsemblePairing(prefilter=False)` by default; `EnsemblePairing.build(prefilter=True)`, which all five merge sites use; both mirror checks construct directly (no filter). `measure` = the unfiltered path (`rmsd_to_seed`); `compare` = filter, then the same `_paired` body.

### 4. Both replays

Harness `<scratch>/s0106/s06.py` (sha256 `775d03b4cd390ba8…`), slot `slot.sh` (`9967970f…`), driver `drive.sh` (`4ba945be…`), comparison `compare.py` (`fbc22f2c…`), the v0.10.4 driver `ru_replay.py` unchanged (`38a87b26088ad799…`, PM-D1's). Stores: PM-D1's private copies `<scratch>/r0105/pmd1/stores/{cpa,ru,nhc}`, opened `mode=ro`. Dry checks first (one Ru unit; then parts 2–3 on all cases), each through the host line.

| Run | Job | Worktree sha (checked in the slot) | Exit | Job wall | Per case: process wall, peak RSS |
|---|---|---|---|---|---|
| before | `exec0105-06-before` | `7d8d02f` | 0 | 2556 s | CPA 885 s 121.7 MiB; Ru 506 s 182.9 MiB; NHC 944 s 139.4 MiB |
| after | `exec0105-06-after` | `93f7b08` | 0 | 663 s | CPA 168 s 122.4 MiB; Ru 69 s 183.2 MiB; NHC 226 s 148.4 MiB |

`python3 <scratch>/s0106/compare.py before after compare.json`: exit 0, **0 gate failures**.

| Case | TS | Merges identical (bytes) | Distinct starts = recorded | Searched set | Paired before → after + pre-filtered = before | Skipped |
|---|---|---|---|---|---|---|
| CPA | TS-1-major | yes (10,863) | 16 | same | 377 → 366 + 11 | 2.9 % |
| CPA | TS-1-minor | yes (62,115) | 119 | same | 17,390 → 11,563 + 5,827 | 33.5 % |
| Ru | TS_cis | yes (108,360) | 65 | same | 10,564 → 2,314 + 8,250 | 78.1 % |
| Ru | TS_trans | yes (139,389) | 59 | same | 10,951 → 6,533 + 4,418 | 40.3 % |
| NHC | TS5RR | yes (72,419) | 136 | same | 27,081 → 21,444 + 5,637 | 20.8 % |
| NHC | TS5SS | yes (37,017) | 56 | same | 5,458 → 4,589 + 869 | 15.9 % |

Every other pairing-record field (n_classes, largest_class, uncertain/rotor sets, refusals) is identical before/after; `starts`/`iterations_total` fall with the skipped pairs.

- **Ensemble merges:** every TS unit at every level with ≥ 2 candidates (10 ensembles; the 40 recorded merges are CPA 13, Ru 7, NHC 20) re-decided from the stored `ts_opt` geometries through the built `EnsemblePairing`: merges and `rmsd_to_seed` bit-identical before/after, and the re-decided (kept, merged) pairs equal the recorded ones in all 10. Harness approximations, the same in both runs: an outside-window kept candidate has no recorded G, so it gets an order-only proxy; faces are not re-checked (face-mismatched samples are already excluded). One observation, not a gate: Ru TS_trans@gfn2's re-measured `rmsd_to_seed` differs from its members' recorded values (the refinement level's members carry a value this harness does not recompute the same way); it is identical before/after.
- **Minima (species) dedups:** the search, every `species_conformers` entry of the three records, mapped through the unit's `geometry_opt` keys in order and the bound plan's species spec, counted only if the replay reproduces the recorded kept groups. Mapped and identical before/after: Ru int4atrans (gfn2, uma; 9 inputs each), NHC M4 (gfn2, uma; 11 each). Not mapped (coverage gap): NHC R2 (gfn2, uma; 6 each): the replay merges three inputs the record keeps apart, so the key order does not map. CPA's four species have one input each (nothing to dedup). The openconf pre-dedup site is not replayable (its raw pool is not stored). Count: 4 mapped, 2 unmapped.
- **Largest merged-pair moment difference (before run):** 0.030616 (NHC sampler; Ru 0.027100, CPA 0.018371; ensembles ≤ 0.000176; species ≤ 0.000405). Expected 0.0306: met, equal to PM-D1's value at `ee61631` (before slice 05), so slice 05's CX₃ rule moved no merged pair's atom set enough to show here (slice 05's own replay recorded 0 CX₃ candidates; not re-counted here). No merged pair above 0.061.

### 5. Shares (as measured; v0.10.4 job walls Ru 130, NHC 106, CPA 57 min)

| Case | Skipped | Replay min before → after | ms per paired pair | Share before → after | 10 % |
|---|---|---|---|---|---|
| CPA | 32.9 % | 14.67 → 2.78 | 49.17 → 13.37 | 25.7 % → 4.9 % | below |
| Ru | 58.9 % | 8.37 → 1.12 | 22.88 → 6.40 | 6.4 % → 0.9 % | below |
| NHC | 20.0 % | 15.68 → 3.74 | 28.64 → 8.30 | 14.8 % → 3.5 % | below |

Document: `docs/prd/v0.10.5/dedup_prefilter.md` + `dedup_prefilter.json` (written by `<scratch>/s0106/make_doc.py` from `compare.json`, the call logs, the `time -v` files and the profile).

### 6. Pre-ruled pin moves (before → after; merges and every other field identical)

Measured by `<scratch>/s0106/pins/test_s06_pins.py` (the filter off = tolerance ∞ = Start behaviour, then on):

| Test | Record | pairs_compared | pairs_prefiltered | starts | iterations_total | iterations_max |
|---|---|---|---|---|---|---|
| `test_the_ensemble_decides_with_the_pairing` | ensemble | 42 → 39 | — → 3 | 336 → 312 | 756 → 702 | 3 → 3 |
| same | sampler | 322 → 89 | — → 233 | 3764 → 1064 | 7528 → 2128 | 2 → 2 |
| `test_the_refinement_decides_with_the_pairing` | refine | 2 → 1 | — → 1 | 16 → 8 | 38 → 19 | 3 → 3 |
| `no_embedding[default]` | ts_units[0], [1] sampler | 30 → 26 | — → 4 | 244 → 211 | 548 → 474 | 3 → 3 |
| `no_embedding[fallback]` | ts_units[1], [2] sampler | 30 → 26 | — → 4 | 244 → 211 | 548 → 474 | 3 → 3 |

`pairs_capped` 0 → 0 throughout; the tolerance field appears as 0.061. Test changes: `test_dedup_sites_ts` counts `measure` calls in its spy and asserts `pairs_compared + pairs_prefiltered` = calls (the seed RMSD moved to `measure`); `test_no_embedding_plan` pairs each skipped pair aside and adds its exact amounts back, then requires the unchanged sha-pinned snapshot (no snapshot or pin sha was edited). No stage key, `plan_sha256`, merge or RMSD moved.

### 7. Oracles

Run from the main checkout; ruff/format/mypy at `06b06c4` (tree = `e86705a`'s code), suites through the host line.

| Oracle | Command | Exit |
|---|---|---|
| ruff check | `uv run --no-sync ruff check .` | 0 |
| ruff format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1613 files already formatted) |
| mypy | `uv run --no-sync mypy` | 0 (116 source files) |
| full suite, extras fork (numpy 2.4.6) | job `exec0105-06-suite` (`--ram-mb 4096`), `uv run --no-sync pytest -q -p no:cacheprovider -rs` | 0: 5900 passed, 1 skipped, 1100 s, peak RSS 2.63 GiB |
| full suite, no-extras fork (numpy 2.5.5, `uv pip install --no-deps -e` venv) | same job, `<noextras>/python -m pytest -q -p no:cacheprovider -rs` | 0: 5897 passed, 4 skipped, 900 s, peak RSS 1.97 GiB |
| publish scrub | `python3 tools/publish_scrub.py` | 0 before the proof (5138 tracked files, 0 violations); rerun after it, in the handoff |

The suites ran at HEAD `06b06c4` with the docs staged and the fixed test in the tree: the same content `e86705a` commits. The skips are the expected environment skips (fairchem/torch absent or present).

**First suite run (r1), exit 1, and the fix (a deviation for the auditor).** Job `exec0105-06-suite` at `93f7b08`: extras 5900 passed; no-extras 1 failed, `test_no_embedding_plan::test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[fallback]` (`assert rec.pairs_prefiltered == len(pairs)`: 0 vs 4) in this slice's own `undo_prefilter` helper. Cause: the helper keyed its set-aside pairs by `id(self)` and never released them, so a freed `EnsemblePairing`'s id could be reused by a later one, which then inherited 4 pairs it never skipped; whether it happens depends on memory layout. Probe before any decision (job `exec0105-06-fork`, exit 0, `<scratch>/s0106/fork/`): a pytest plugin logged every record's id and counts for the old and the fixed test file in both forks. The per-record `pairs_prefiltered`/`pairs_compared`/`starts`/`iterations_total` sequence is byte-identical in all four runs (md5 `ccb7088c…`): the filter makes the same decision under numpy 2.4.6 and 2.5.5. The old test's no-extras run shows one reused id; the fixed test shows none. The fix (`e86705a`, test only): each entry holds its pairing alive and `record` asserts identity. No pin, snapshot or source changed. r1 logs are kept as `<scratch>/s0106/suite-*-full-r1.log`.

**Commits.** `0623997` feat, `93f7b08` perf, `06b06c4` lore (ADR-0106's `content_sha256` resync in `lore_hypergraph.yml` after the floor line, on the lead's instruction 12-10 21:45Z; no status change), `e86705a` fix (the test helper) + `docs/prd/v0.10.5/dedup_prefilter.{md,json}`. `e28e6f2` is slice 03's audit close-out.
