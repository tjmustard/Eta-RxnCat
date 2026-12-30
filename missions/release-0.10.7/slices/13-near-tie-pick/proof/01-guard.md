---
slice: OPR.0.10.7.13
candidate_sha: 89c7d38
artifact_type: guard
verdict: PASS
money_evidence: "seed kept in replay dft1-dft3; 2 mutations caught; suites 6417/6280/6277 passed (21 above slice 08), no moved pin; r1 kept index 0 but its DFT search failed on accept noise; five-run check is slice 14's (5 of 5 kept index 0 and passed)"
---

# Slice 13 (OPR.0.10.7.13): keep the lower-index TS member when G differs by under 1e-5 Eh

Start `eeb3a41` (slice 08's last commit). Code commit `89c7d38` (8 files, 454 insertions, 11 deletions; `git diff eeb3a41 89c7d38 -- src tests/e2e` touches no fixture, record or `ACCEPTANCE_RESULT.json`). Nothing pushed. HACF v0.6.18. This file was written at close-out from the builder's recorded scratch outputs (`s13/out/`, `s13/by/r1`) and from the repository; no run and no code change was made for it. Slice 14's proof (`proof/01-guard.md` of slice 14, committed in `9eba113`) holds the five runs of section 6. No coordinate appears here; geometries are named by hash.

## 1. Site list at Start, and the test-side copies

The five sites of SPEC section 3 use `thermo/near_tie.py` (`G_TIE_WINDOW_HARTREE = 1e-5`, `visit_order`, `pick`; standard library only). At `89c7d38`, `git grep near_tie` outside the module itself:

| site | file |
|---|---|
| the merge in `run_ts_ensemble` | `src/eta_rxncat/orchestrator/ts_ensemble.py` (import line 117, docstring 1410) |
| `lowest_is_seed_bool` | same file |
| `refine._lowest` and `refine._merge_shapes` | `src/eta_rxncat/orchestrator/refine.py` (import line 101; docstrings 235, 657; `_lowest` 402, used at 295 and 496) |
| the review page's lowest member | `src/eta_rxncat/review/bundle.py` (import line 37) |
| test-side copies of the pick | `tests/e2e/cu_minimum.py` (import 46), `tests/e2e/v080_dft.py` (import 58) |

No site was found beyond the list. `judge_try`, the minima readers, `pairing.py` and the P-RFO optimizer are untouched.

**Test-side copies, every one that `git grep -nE "(min|sorted)\(.*(G_hartree|g_hartree|gibbs_free_energy_hartree)" eeb3a41 -- tests ':!tests/candidate_outputs'` finds at Start, and what became of each** (audit iteration 1 found the first three missing here and the first still on the old rule; fixed in the fix round, section 12):

| copy at Start | what it is | what happened |
|---|---|---|
| `tests/unit/orchestrator/test_ensemble_records_v0104.py:56`, `min(... key=G).index == 0` | the expected `lowest_is_seed_bool` | moved onto `pick` in the fix round |
| `tests/unit/orchestrator/test_node_energies.py:242`, `min(..., key=(G, index))` | the refined lowest member of a TS refinement | moved onto `pick` in the fix round |
| `tests/unit/orchestrator/test_node_energies.py:268`, same | the refined lowest member | moved onto `pick` in the fix round |
| `tests/e2e/cu_minimum.py:93` | the member the check follows | moved onto `pick` at `89c7d38` |
| `tests/e2e/v080_dft.py:454` | the member the check follows | moved onto `pick` at `89c7d38` |
| `tests/e2e/derived.py:39`, `:304` | the lowest-G conformer record (minima) | not a TS member pick; left |
| `tests/e2e/own_structures.py:488` | `judge_try`'s chosen structure over a try's counting members | `judge_try` is unchanged by SPEC section 3; left |
| `tests/e2e/t4_flexible.py:557` | the lowest G value, as a number | a value, not a member; left |
| `tests/unit/orchestrator/test_node_energies.py:215` | the lowest G value minus a margin, as a number | a value, not a member; left |
| `tests/unit/orchestrator/test_scheduler.py:397` | `sorted` of a dict's level keys | unrelated hit of the pattern; left |

## 2. Unit tests and both mutations (host-line job `s0107-13-all1`, 4096 MiB, host check first, exit 0 for the job)

New tests: `tests/unit/thermo/test_near_tie.py` and `tests/unit/orchestrator/test_near_tie_sites.py` (21 tests: both input orders and both G orders inside the window, a pair at 1.5 times the window ordered by G, a three-member chain, `run_ts_ensemble` with a mock engine keeping index 0 with `dG_kcal_mol` < 0, `_merge_shapes`, `_lowest`, `lowest_is_seed_bool` and the bundle agreeing, and the three-member case of SPEC section 2).

| run | what | exit | result |
|---|---|---|---|
| unit | the 21 new tests | 0 | 21 passed |
| control | unmutated copy | 0 | 21 passed |
| mut1 | helper back to ordering by `(G, index)` | 1 | 14 failed, 7 passed (the inside-window tests fail: order `[1, 0]`, pick 1 instead of 0) |
| mut2 | window of 1 Eh | 1 | 5 failed, 16 passed (the outside-window and flag tests fail: `W == 1e-5`, `flagged_merges == []`) |

Both mutations are caught and the control passes.

## 3. Pin list (section 5)

None. The suites below pass with no moved pin, no changed digest, no re-taken fixture; the commit message records "no moved pin" and the commit touches no pin file.

## 4. Edge margin of section 2 against the difference noise

SPEC section 2's measurements (committed JSON only, numbers only): the largest run-to-run change of one member's G is 1.9e-7 Eh (sample 1, dft2 against dft3), so a difference of two noisy Gs moves by about 3.8e-7 Eh. The merges nearest the window edge are 9.415e-6 Eh (5.8e-7 below the edge) and 1.0648e-5 Eh (6.5e-7 above). Margins against the difference noise: 5.8e-7 / 3.8e-7 = 1.5 below and 6.5e-7 / 3.8e-7 = 1.7 above. That is about 1.5 times the difference noise, not 50 times (the 50 is against the single-member noise, red team F5). A pair within noise of the edge is still decided by noise; no committed merge lies in that band.

## 5. By-hand comparators that will show T-22's moved values on their next run (red team F8)

Neither gates and neither runs in this slice. At `89c7d38`: `tests/e2e/v080.py:385-392` compares each member's `start_sha256` by index against the promoted fixture (`old_starts`, appended to `later["member_start_sha256"]`), and `tests/e2e/acceptance_record_v070.py:281` compares `dG_dagger_kcal_mol`, `G_pathway_hartree`, `n_members` and `n_merges` against the previous record. A difference there after this slice is the new pick, not a regression.

## 6. Offline replay of dft1 to dft3 (slice 08's stores, seed kept) and run r1

Replay (`replay.py`, in the job `all1` bundle, tree `s13/wt`; stored UMA stages, 12 store gets all hits each):

| store | exit | members kept | merge | pick |
|---|---|---|---|---|
| dft1 | 0 | index 0, start `d59e5917`, G -310.5473989969 | kept 0, merged 1, dG +4.8e-05 kcal/mol | seed, index 0 |
| dft2 | 0 | index 0, start `d59e5917`, G -310.5473989304 | kept 0, merged 1, dG -6.7e-05 kcal/mol | seed, index 0 |
| dft3 | 0 | index 0, start `d59e5917`, G -310.5473988556 | kept 0, merged 1, dG -2.3e-04 kcal/mol | seed, index 0 |

The seed is kept in each (slice 08's by-hand runs kept the seed in one run and sample 1 in two). A fourth store, `dftb`, exited 4 and printed nothing; it is not part of the SPEC's dft1-dft3 and is not claimed.

**Run r1** (slice 13's one run of `test_v080_dft`, the 12-28 stop): job `s0107-13-r1`, `--ram-mb 22528 --gpu`, one attempt, started 13:56Z after waiting for the GPU, job exit 1 at 15:04Z. Command `uma`: passed, wall 0:43, peak RSS 6735 MiB. Command `dft`: failed, wall 13:57 (835.9 s of test), peak RSS 1576 MiB. Kept member: index 0 (seed, start `d59e5917`; merge of sample 1 with dG +2.28e-04 kcal/mol, inside the window). Failure: `ts_converged` false, `ts_search_failed:too_many_rejections`; `prfo` wall 779.7 s (over 654 s; the old observer measured it), `ts_frequency` not reached. The pick worked; the DFT search failed on accept-test noise (predicted change near convergence 1e-7 to 1e-6 Eh against GPU energy noise of the same size, so the ratio test rejected good steps). That diagnosis is why the 12-28 replan made slice 14 and moved the five-run check there.

**The five-run check (SPEC section 6) is slice 14's.** Slice 14's proof records five runs of `test_v080_dft` at `d568453` (which contains `89c7d38`): all 5 kept index 0 (start `d59e5917`) and every one passed (all three commands, exit 0, all gates pass).

## 7. Suites against slice 08's last commit (`eeb3a41`), through the host line (4096 MiB, job `all1`, exit 0)

The suites ran in worktree `s13/wt` at `eeb3a41` carrying the slice's changes; `git -C s13/wt diff HEAD` is byte-identical to `git diff eeb3a41 89c7d38`, so they ran the committed tree.

| suite | slice 08 (last commit) | slice 13 | pytest exit |
|---|---|---|---|
| main, SI present | 6396 passed | 6417 passed, 1 skipped, 261 deselected | 0 |
| no SI | 6259 passed | 6280 passed, 138 skipped, 261 deselected | 0 |
| no extras | 6256 passed | 6277 passed, 141 skipped, 261 deselected | 0 |

Each is 21 above slice 08's, which are the 21 new tests, with no new skip. (Slice 08's figures are from its proof, `suites 6396/6259/6256 passed`.)

## 8. Lint and gates

Slice 13's own ruff, format-oracle, mypy, lore-validate and scrub runs were not recorded separately in the builder's scratch. They were run on the tree that contains `89c7d38` unchanged in slice 13's files, by slice 14's job `gates` at `d568453`: `ruff check .` exit 0; `ruff format --check --extend-exclude spec/archive --extend-exclude spec/process .` exit 0; `mypy` exit 0; `hyper_lore.py validate` exit 0; `tools/publish_scrub.py` exit 0. The scrub is rerun after this file is written, and `hyper_spec.py lint` runs on the slice.

## 9. Ledger and updater

The updater ran once for slice 14 over `1ebfa58`..`d568453`, which does not include slice 13's files. Slice 13's own updater run was not recorded, so none is made here (paper work only; the lead asked to be told before any ensure-node or updater run). The auditor should treat slice 13's ledger as covered by whatever the lead decides.

## 10. Deviations and open points for the auditor

1. Section 8 and 9 above: slice 13's lint gates and updater are not separately recorded; slice 14's gate run on the containing tree is cited instead.
2. The `dftb` replay exited 4 with no output; not in the SPEC's list.
3. The suites ran in a worktree carrying the slice's changes uncommitted, shown byte-identical to the commit (section 7).
4. The slice went `executing` and held after r1; the five-run check moved to slice 14 by the 12-28 replan.

## 11. Addendum (12-29): ledger run for slice 13, on the lead's go

The lead's ruling of 12-29 17:00Z supersedes the last two sentences of section 9. Slice 14's audit (`24f447b`) did not run apply-review, so the ledger was byte-identical to `9eba113` before this run (`git diff --stat 9eba113 HEAD` over `spec/compiled/architecture.yml`, `lore` and `lore_hypergraph.yml`: empty).

1. `hyper_codegraph.py index`: exit 0, ok.
2. `hyper_ledger.py ensure-node --from-spec missions/release-0.10.7/slices/13-near-tie-pick/SPEC.md`: exit 0, `eta_rxncat_selectivity: no change`. Skipped, each as owned by another node: `thermo/near_tie.py` (`eta_rxncat_thermo`, whose glob `src/eta_rxncat/thermo/**` already covers it), `orchestrator/refine.py` (`eta_rxncat_scheduler`), `review/bundle.py` (`eta_rxncat_review`); the three test globs need `--files` and were left alone. Node file lists before and after were identical for `eta_rxncat_thermo`, `eta_rxncat_selectivity`, `eta_rxncat_review` and `eta_rxncat_scheduler`. So `near_tie.py` was covered by a glob already; it was not an unowned file.
3. `hypergraph_updater.py --from-diff eeb3a41 --apply --slice OPR.0.10.7.13 --json`, run once: exit 0. The range `eeb3a41`..HEAD holds slice 13's commits and slice 14's, so the dirty set is the union. Dirty: `eta_rxncat_optimize`, `eta_rxncat_review`, `eta_rxncat_scaffold`, `eta_rxncat_scheduler`, `eta_rxncat_selectivity`, `eta_rxncat_species_runner`, `eta_rxncat_thermo`. Of these, `eta_rxncat_review` and `eta_rxncat_thermo` are new relative to slice 14's run (slice 13's own reach); the other five were already dirty. Blast radius: 17 further nodes marked `needs_review`. Unmapped paths: 143 (untracked or archived files and the missions' own files). Lore stale candidates: 0 new (ADR-0113 and ADR-0114 were marked stale by slice 14's run).
4. The only tracked file the run changed is `spec/compiled/architecture.yml` (19 insertions, 19 deletions). The shared-node reconcile is left to slice 08's audit, as the lead ruled.
5. Not claimed: `apply-review` was not run, and no node was marked clean.

## 12. Fix round 1 (12-30), for audit iteration 1 (test and proof work; `src/` unchanged, no GPU run)

The audit failed on three points. Each is answered here. The fix changes no `src` file (`git diff f99967e 6fa31c4 -- src` is empty; `src` differs from `89c7d38` only by slice 14's four files, `optimize/__init__.py`, `optimize/prfo_noise_aware.py`, `orchestrator/scheduler.py` and `orchestrator/ts_ensemble.py`, which carry no pick line), so `candidate_sha` above stays the code under judgment; the fix commit changes tests, progress files and this file only.

1. **MR1, test-side copies.** `test_ensemble_records_v0104.py` (the expected `lowest_is_seed_bool`) and both `test_node_energies.py` copies now call `pick`. The lead ruled that the two `test_node_energies.py` copies move too, so every test-side copy of the TS member pick is on one rule. No assertion changed its outcome (37 tests of the four files pass; see below). The full table is in section 1.
2. **Proof contract item 1.** Section 1 now lists every hit of the `git grep` at Start and what became of it.
3. **MR4, `lowest_is_seed_bool`.** Two tests added to `test_near_tie_sites.py`:
   - `test_a_distinct_sample_below_the_seed_inside_the_window_leaves_the_seed_the_pick`: seed and `B` kept, `B` 0.4 W below the seed. The pick is the seed, the flag is True; the old rule (argmin of the kept members) names `B` and gives False.
   - `test_lowest_is_seed_reads_the_kept_members_not_the_merged_samples`: seed 1.5 W and `B` 0.9 W above `B2`; `B2` merges into `B`; the kept set {`B`, seed} has the seed 0.6 W above `B`. The flag is True over the kept members, and False over the candidates (pick is `B`) and under the old rule.
   - The surface's thermal shape term was measured by a host-line probe at zero tilt (`B`'s shape sits 3.17 W above the seed's at equal scripted energy), and the tests carry it as `SHAPE_B`. The first two job runs failed 2 of 37 on defects in these new tests (an assertion that the merge list is empty, which the surface's unscripted seed copies break; then tilts that ignored the shape term). Both were the new tests' setup, not the product; the third run passes.
4. **Mutation G (cheap item).** `test_a_member_just_outside_and_just_inside_the_edge` now also asserts `visit_order` at the edge, in both input orders.

**Runs** (host line, each submitted into the host queue; exit 75 and 3 only resubmitted):

| job | what | exit | result |
|---|---|---|---|
| `s0107-13-fix1-unit` | the four test files | 0 | 37 passed |
| `s0107-13-fix1-muts` | mutations, each against `test_near_tie.py` and `test_near_tie_sites.py`, imported module path printed | 0 | control 23 passed; L (`lowest_is_seed_bool` over kept by `(G, index)`): 2 failed, both new tests; M (`pick(candidates)`): 1 failed, the merged-samples test; G (`visit_order` edge `<`): 1 failed, the edge test |
| `s0107-13-fix1-si` | full suite, SI, GPU probe first | 0 | 6446 passed, 1 skipped, 261 deselected |
| `s0107-13-fix1-gates` | static gates | 0 | `ruff check .` 0; `ruff format --check --extend-exclude spec/archive --extend-exclude spec/process .` 0; `mypy` 0; `hyper_lore.py validate` 0 |

The suite count: 6417 at `89c7d38` plus slice 14's 27 plus these 2 new tests is 6446. The suite ran with the test edits in the tree before this file was written; the later change is this file only. Only the SI suite was rerun, as the lead ordered; the no-SI and no-extras counts are unchanged by two tests that need neither.

Left open, not this slice: ADR-0113's anchors still lack `thermo/near_tie.py` (the auditor's backlog item, the lead's list).
