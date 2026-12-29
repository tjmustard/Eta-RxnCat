---
slice: OPR.0.10.7.14
candidate_sha: f92e52fdb31e8e9232ddc13938c3eac515aafbb0
artifact_type: guard
verdict: PASS
money_evidence: "5 of 5 v080_dft runs kept index 0 and passed; band changed 2 decisions (both accepts the ratio test would reject); prfo wall 221-227 s vs 654 s; one pre-ruled pin moved; prfo.py byte-identical"
---

# Slice 14 (OPR.0.10.7.14): a noise-aware P-RFO accept test on DFT levels

Start `1ebfa58`. Code commit `d568453` (15 files; `prfo.py`, UMA and xtb keys, fixtures and records untouched). Later commits are progress records only. Nothing pushed. HACF v0.6.18. ADR-0114 went CANON at `ede82b9` after the code was written; the text it built to is unchanged.
Every pytest and engine run was a host-line job (`hacf-host.py job run --job s0107-14-<label> --rig eta-rxncat-hacf --ram-mb <4096 | 22528 with --gpu> --wait-s 3600 -- ...`, host check first in the slot). Exit 75 or 3 was resubmitted, never read as a verdict.

## Result in words

**5 of 5 runs kept index 0 and passed (all three commands, exit 0, every gate pass). The band changed 2 decisions over the five runs, both of them accepts the ratio test would have rejected (r3 step 2, ratio -1.667; r4 step 2, ratio -0.541). No run had a search that failed, so there is no run in which the old test failed and the new one passed; the evidence is two flipped steps, not a rescued search.** The flags are recomputed from the stored history (see deviation 1).

## 1. Per-run table (slice 14 and slice 13 checks together)

All five: job `s0107-14-rN`, 22528 MiB, `--gpu`, fresh store, tree `s14/run` at `d568453`, job exit 0. `prfo` wall limit is 654 s (3 x PM4's 218 s); the observer now records the DFT search (slice 14 F1), so this gate is no longer vacuous. Limits for the other steps: ts_frequency 264 s, cyclopentadiene 72 s, cyclopropene 24 s. No step was over its limit or missing in any run.

| | r1 | r2 | r3 | r4 | r5 |
|---|---|---|---|---|---|
| job attempts (exit 75 or 3 resubmits) | 1 | 1 | 1 | 1 | 3 |
| kept member (command 1) | index 0, start d59e5917 | same | same | same | same |
| seed G (Eh) | -310.5473989737 | -310.5473989937 | -310.5473990854 | -310.5473987067 | -310.5473992112 |
| sample 1 merged into 0, dG (kcal/mol) | -6.3e-05 | -6.3e-05 | +3.04e-04 | -2.66e-04 | +3.90e-04 |
| \|dG\| in Eh (window 1e-5) | 1.0e-07 | 1.0e-07 | 4.8e-07 | 4.2e-07 | 6.2e-07 |
| DFT ts_opt start (geometry hash) | 7a1ed460 | same | same | same | same |
| DFT steps / rejections | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 |
| gradient / Hessian calls (command 2) | 5 / 1 | 5 / 1 | 5 / 1 | 5 / 1 | 5 / 1 |
| in-band steps (of 3 moves) | 2 | 2 | 2 | 2 | 2 |
| flips, direction | 0 | 0 | 1, band accepts (ratio -1.667) | 1, band accepts (ratio -0.541) | 0 |
| smallest edge distance (Eh) | 4.85e-06 | 4.85e-06 | 4.66e-06 | 4.85e-06 | 4.85e-06 |
| prfo wall (s) vs 654 | 220.6 | 226.7 | 222.5 | 221.9 | 224.6 |
| ts_frequency wall (s) vs 264 | 80.4 | 81.5 | 80.9 | 82.5 | 81.9 |
| cyclopentadiene / cyclopropene wall (s) | 44.8 / 9.1 | 44.3 / 9.6 | 47.4 / 9.3 | 46.9 / 10.0 | 45.9 / 9.9 |
| command 1 (uma) wall / peak RSS | 0:35 / 6808 MiB | 0:34 / 6755 | 0:39 / 6783 | 0:50 / 6799 | 0:41 / 6767 |
| command 2 (dft) wall / peak RSS | 5:58 / 1580 MiB | 6:06 / 1591 | 6:03 / 1594 | 6:06 / 1600 | 6:07 / 1596 |
| command 3 (rerun) outcome, wall / RSS | pass, 0:03 / 209 | pass, 0:04 / 207 | pass, 0:03 / 209 | pass, 0:05 / 209 | pass, 0:04 / 209 |
| tests (uma / dft / rerun) | pass / pass / pass | same | same | same | same |
| gates (7 items) | pass | pass | pass | pass | pass |

The per-step rows (actual change, ratio, max gradient, followed eigenvalue, trust, band flag) of every run are in the scratch table `s14/table.txt` (made by `s14/runtable.py`, numbers only). In every run step 1 is outside the band (actual about 1.7e-5), steps 2 and 3 are in it (max gradient 3.1e-5 and 2.5e-5, eigenvalues -0.0615 and -0.0599), and trust stays 0.1 throughout. All five histories have the same shape as the offline table's dft1 (4 steps, converged, final max gradient 2.5e-5).

## 2. Offline table from the stored dft1-dft3 and r1 (slice 13) histories (indicative)

Made before any run (`s14table.py`, exit 0; gmax stands in for the gradient norm; frames hold no gradients). The guards hold, so the stop condition did not fire:

- **dft1** (converged, 4 steps): step 1 is outside the band; steps 2 and 3 are in it (eigenvalue -0.0615 and -0.0599, max gradient 3.1e-5 and 2.5e-5) and both rules accept them. Edge distances at least 4.65e-6. 0 flips.
- **dft2** (converged, 8 frames): 4 flips (steps 2, 3, 5, 6), each a step where the ratio test rejected and the band accepts; step 2's ratio was -0.129.
- **dft3 and slice 13's r1** (both `too_many_rejections`, frames only): steps 2-7 are in the band by energy and gradient; the followed eigenvalue is not recorded in frames and is presumed from dft1 at the same point, so those rows are weaker evidence. The band would accept all of them.

## 3. Unit tests and mutations (host-line job `muts`, 4096 MiB, `PYTHONDONTWRITEBYTECODE=1`, imported value printed each time)

New tests: `tests/unit/optimize/test_prfo_noise_aware.py` (14 test functions), `tests/unit/orchestrator/test_noise_aware_wiring.py` (6), together 22 collected items, and four functions (five items) in `tests/e2e/test_v080_dft.py` (observer, F1). They cover every bullet of the plan's test list: the in-band accept in both noise signs with trust unchanged; the rising gradient rejected in both signs (trust x 0.25, exact refresh); |pred| < F but |actual| >= F judged by the ratio; |pred| < 1e-8 with |actual| >= F accepted by the floor; the max-gradient condition; the positive-eigenvalue condition; the INFO line; equality with the base outside the band; the base halving trust or rejecting on the same noise; `_ts_optimizer` by engine and the key moving by exactly two entries; G-E and `single_negative` refused; identity unmoved.

| run | what | imported | result |
|---|---|---|---|
| unit | all 22 new unit tests | floor 5e-06 | exit 0, 22 passed |
| mut0 control | unmutated copy | 5e-06 | exit 0, 22 passed |
| mut1 | floor set to 1e-8 | 1e-08 | exit 1, 7 failed (the noise-sign tests among them) |
| mut2 | gradient comparison inverted | 5e-06 | exit 1, 10 failed (the in-band tests) |
| mut3 | band reduced to \|pred\| < F | 5e-06 | exit 1, 4 failed |
| mut4 | max-gradient condition dropped | 5e-06 | exit 1, 2 failed (the long-step test) |
| mut5 | eigenvalue condition dropped | 5e-06 | exit 1, 1 failed (the positive-eigenvalue test) |
| mut6 | observer wrap of the new search dropped | `tests/e2e/v080_dft.py` of the mutated copy | exit 1, 2 failed of 5 |
| mut6 control | observer unmutated | | exit 0, 5 passed, 21 deselected |

Three earlier `muts` jobs were void and are not evidence: the first two failed in collection or in the unmutated control because of defects in my own new tests (a `StageConfig` without a basis, a wrong engine literal, a stub engine with the wrong tag, an over-strict assertion); the third control still failed one test (a loop over engine names included one that is not a valid literal). All were test defects, fixed before the job quoted above. A unit job of mine was also killed by my own `timeout` while it waited in the host queue.

## 4. Suites against slice 13's last commit (`89c7d38`; its job `all1`)

| suite | slice 13 | slice 14 (tree at `d568453`) |
|---|---|---|
| main, SI present | 6417 passed, 1 skipped, 261 deselected | 6443 passed, **1 failed**, 1 skipped, 261 deselected |
| no SI | 6280 passed, 138 skipped, 261 deselected | 6306 passed, **1 failed**, 138 skipped, 261 deselected |
| no extras | 6277 passed, 141 skipped, 261 deselected | 6303 passed, **1 failed**, 141 skipped, 261 deselected |

Each suite's one failure is the same test, `test_shipped_plans_keep_their_frozen_atoms_and_keys`: the DFT plan's `ts_opt` key moved, the pre-ruled pin move (section 5). The pin was then updated and the four affected files rerun (51 passed, 3 deselected, exit 0), not the whole suites (deviation 2). With the pin fixed the counts are 27 passed above slice 13's in each (22 unit + 5 e2e), skipped and deselected unchanged, which matches the three tables. Other gates, one host-line job `gates`: `ruff check .` exit 0; `ruff format --check --extend-exclude spec/archive --extend-exclude spec/process .` exit 0; `mypy` exit 0; `hyper_lore.py validate` exit 0; `tools/publish_scrub.py` exit 0 (rerun after this proof is written).

## 5. Pin list (R30, SR-4)

| pin | class | old | new | reason |
|---|---|---|---|---|
| `tests/unit/orchestrator/test_shipped_plan_keys_v0106.py`, `PINS["e2e8/t3_ts1a_n_dft.plan.yaml"]`, third digest | DFT `ts_opt` key digest | `3c72bde11042dace8fe3624f1764d15faf1436d62e8da53f98039d9a17341a66` | `e22b25718371936c9b27f4ebdd1c4bc182b4d834592cb8d77319ad583d849a45` | the `ts_opt` of a `pyscf_gpu_cpu` level is now keyed with `opt.accept_test = noise_aware` and `opt.accept_test_version = src-<module hash>` |

Nothing else moved: the plan digest and frozen atoms of that plan, every other plan's keys, all UMA and xtb keys, `test_stage_keys_v060.py`, `test_frames.py`, every fixture, record and `ACCEPTANCE_RESULT.json`. `tests/unit/orchestrator/test_refine_scheduler.py` (asserts the optimizer type) and `example_reaction_graph.yaml` pass unchanged. The monkeypatches of `_ts_optimizer` (test_cu_minimum, test_cu_plans, test_overlap_threshold, test_refine_chain, test_refine_scheduler, test_resume_toy, test_scheduler, test_scheduler_export, test_tutorial_runner) and `run_plan.py:1037` (enumeration inputs only) are the bypass sites of the plan item; none needed a change.

## 6. Identity and greps

- `sha256sum src/eta_rxncat/optimize/prfo.py` = `897c4e19cb4e738aa4ac9093065bf9418cf7f105bfff4c61539da9bdf5fd9d60`, equal to its sha at `89c7d38`; `git diff 89c7d38 HEAD -- src/eta_rxncat/optimize/prfo.py` is empty. `prfo_single_negative.py` and `prfo_bond_motion.py` untouched.
- `git grep` of `src-897c4e19cb4e738a` excluding `tests/candidate_outputs`: `89c7d38` 150 files / 159 lines (the SPEC's figure); `1ebfa58` 151 / 164 (slice documents); HEAD 153 / 168 (two new test files and the pin docstring). The value itself is unchanged everywhere.
- `git diff 1ebfa58 HEAD -- tests/e2e/v080_dft.py`: `WALL_FACTOR`, the PM4 values (218, 24, 8, 88) and the limits do not appear in any changed line; the only change to the gate is that `over_limit_bool` is also true when a TS_NODE refinement has no recorded search (new `missing_bool`), plus the observer wrapping `NoiseAwarePRFOOptimizer.find_saddle` once (depth guard).

## 7. Ledger and updater

`hyper_ledger.py ensure-node --from-spec` exit 0: node `eta_rxncat_optimize` gained `src/eta_rxncat/optimize/prfo_noise_aware.py` and `src/eta_rxncat/optimize/__init__.py`, and lost nothing (files before: six entries; after: those plus the two); the glob touches and the files owned by other nodes (`scheduler.py`, `ts_ensemble.py`, `v080_dft.py`, `test_v080_dft.py`) were skipped as owned elsewhere. `hypergraph_updater.py --from-diff 1ebfa58 --apply --slice OPR.0.10.7.14 --json` run once, exit 0: nodes `eta_rxncat_optimize`, `eta_rxncat_scaffold`, `eta_rxncat_scheduler`, `eta_rxncat_selectivity`, `eta_rxncat_species_runner` marked dirty; lore marked stale: ADR-0113, ADR-0114 (committed in `d568453`). The 126 `unmapped` paths are untracked or archived files outside this slice (`.claude/*.bak*`, `spec/archive`, `spec/process`, `uma_LICENSE.txt`, `tests/test_hacf_readme.py`) plus this slice's own mission files and `spec/compiled/architecture.yml`.

## 8. Deviations for the auditor to rule on

1. **The band flags in section 1 are recomputed from the stored histories, not read from the optimizer's own log.** The per-step INFO line is not captured in the run logs. Prediction is taken as actual / ratio (unknown at a floor step with ratio exactly 1.000), max |g_trial| is the stored max gradient, and the gradient-norm comparison cannot be recomputed from stored data, so a "flip" means the ratio test and the recorded decision disagree. The edge distances use the same data.
2. The three suites were run once; the single failure in each was the expected pin, fixed and verified by the targeted rerun of the four files, not by a second full-suite run.
3. r2's chain parent was killed on the lead's host hold (04:26Z) while r2's job ran on; r2 was recorded by hand, and r3 to r5 went in a second chain after the lead's release. r5 took three job attempts (each waited up to 3600 s in the host queue behind other teams' jobs).
4. `s0107-14-muts` job outputs before the last are void (section 3); one 6-test pytest of mine (the wiring file) ran outside the host line.
5. The slice went `blocked` and back to `executing` (commits `642b4e4` and `f92e52f`) around the host reboot and the ADR-0114 approval.
