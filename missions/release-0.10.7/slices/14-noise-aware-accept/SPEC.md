---
id: OPR.0.10.7.14
slice: 14-noise-aware-accept
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-28 against scaffold (hyper_scope slice create)"
created: "2026-12-28"
intent: "A DFT TS search judges a P-RFO step whose predicted and actual energy changes are both inside the measured DFT energy noise by the gradient, not by their ratio, so last-bit GPU noise no longer decides whether the search converges in 4 steps or fails."
depends_on: [OPR.0.10.7.13]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_optimize
parent: null
hacf_touches: [src/eta_rxncat/optimize/prfo_noise_aware.py, src/eta_rxncat/optimize/__init__.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, "tests/unit/**/*.py", "tests/integration/**/*.py", tests/e2e/v080_dft.py, tests/e2e/test_v080_dft.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0033, ADR-0073, ADR-0101, ADR-0103, ADR-0113, ADR-0114]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: a noise-aware P-RFO accept test for DFT TS searches

`depends_on`: slice 13 (OPR.0.10.7.13): code committed at `89c7d38`, `executing`, with its proof not yet written. This slice builds on 13's last commit. **Slice 13's five-run done-check moves here** and is judged once, on this slice's commit, which holds both fixes. **Slice 08's audit waits for this slice**, and 13's audit waits for this slice's runs. Slices 09 and 10 follow. Node: `eta_rxncat_optimize` (the new module `optimize/prfo_noise_aware.py`). The level choice reaches `eta_rxncat_scheduler` (`orchestrator/scheduler.py`) and the ensemble re-search guard reaches `eta_rxncat_selectivity` (`orchestrator/ts_ensemble.py`). The suites run on CPU; the done-check runs use the GPU (§6).

## Intent

A DFT TS search judges a P-RFO step whose predicted and actual energy changes are both inside the measured DFT energy noise by the gradient, not by their ratio. That way, last-bit GPU noise no longer decides whether the search converges in 4 steps or fails.

**Why** (TJ, 2026-12-28 PM Pacific, via the advisor: "A". That means make the DFT TS search noise-aware inside v0.10.7, before slice 08 is audited, and accept about 2–3 more days. `test_v080_dft` is not recorded as a known fail; mission T-24.)

### 1. The defect (slice 13's run r1 and the builder's offline diagnosis; numbers only)

- **Slice 13's pick works.** r1 kept the seed (index 0), and the offline replay keeps it in dft1 to dft3.
- **r1 still failed `test_v080_dft`** with `too_many_rejections`. Its P-RFO stage took 779.7 s, over the 654 s gate. Its DFT P-RFO start matches dft1's: same geometry hash, max |dx| 3.1e-7 Å at step 0, dE +8.3e-9 Eh.
- **Steps 0 and 1 agree.** At step 2 the trial gmax is 3.104e-5 (dft1) and 3.109e-5 (r1) Eh/Bohr, down from 4.86e-4. dft1 accepted (ratio 0.652) and r1 rejected. Step 3 of r1 (trial gmax 2.56e-5) and every later step were rejected too: six in a row.
- **Both changes at step 2 are about 1e-7 Eh.** dft1's actual change is +1.0e-7, so its predicted change is about +1.5e-7. The run-to-run DFT energy noise is 1e-7 to 5e-7 Eh (r1, dft1, dft2, dft3). dft2 flipped at the same step with the opposite sign (ratio −0.129), then needed 8 steps.
- **dft1's step 3 was accepted only by the old floor.** Its ratio is exactly 1.000, so |predicted| < `ratio_floor_hartree` = 1e-8, while its actual change was −3.5e-7 Eh.
- **The test.** `prfo.py:442-447`: `ratio = 1.0 if |predicted| < 1e-8 else actual/predicted`; accept iff `0 ≤ ratio ≤ 3` (ADR-0033). Near convergence, where max gradient ≤ 4.5e-4 Eh/Bohr and step ≤ 1.8e-3 Bohr, predicted changes are 1e-7 to 1e-6 Eh. That is the size of the noise, so the ratio there is noise.

### 2. The rule

- **One named constant**, defined once: `ENERGY_NOISE_FLOOR_HARTREE = 5e-6` (0.0031 kcal/mol), in the new module `src/eta_rxncat/optimize/prfo_noise_aware.py`.
- **The noise band (red team F2).** A step is in the band when all four hold, where F is the floor:
  1. |predicted| < F;
  2. |actual| < F;
  3. the trial point is inside the max-gradient criterion: max |g_trial| ≤ `max_gradient_hartree_per_bohr` (the search's resolved option, 4.5e-4 Eh/Bohr by default, ADR-0033);
  4. the followed eigenvalue the step was built on is negative: `eigenvalues[followed] < 0`.
  - **Why 3 and 4.** Energy alone doesn't mean "near convergence": on a long early step the uphill part of `predicted` and the downhill parts can cancel to under F. Condition 3 ties the band to §1's own motivation, and uses the *trial* gradient, because at r1's and dft1's step 2 the current point is at 4.86e-4, outside the criterion, while the trial is at 3.1e-5. Condition 4 is where ‖g‖ falling is the step's expected outcome on the followed mode: with b_f > 0 a correct uphill step raises ‖g‖, so the ratio test judges it, as today. Both use values already in the loop; no new tolerance.
  - **Not required: a single negative eigenvalue.** With a second negative eigenvalue a correct step can raise ‖g‖, so the gradient test may reject it. That errs toward rejection, it cannot pass a non-TS (the trial is inside the gradient criterion and the TS frequency stage still checks the end point), and no run records the count, so a guard on it could not be checked against r1. The in-band log line (§6) records the count, so a run where it mattered is visible.
  - **In the band**, the step is accepted iff ‖g_trial‖₂ ≤ ‖g‖₂. Both are the **unprojected** Cartesian gradients (the convergence test's own, ADR-0033), at the trial point and at the current point. An accepted step in the band leaves the trust radius unchanged, because its ratio carries no information. A rejected step in the band is handled as a rejection is today: trust × 0.25, the rejection count, and an exact Hessian.
  - **Outside the band**, every line is today's: the ratio (with the 1e-8 floor), `0 ≤ ratio ≤ 3`, and the trust update at `prfo.py:475-478`.
  - The recorded `TSStep.ratio` is computed as today in both cases. No field is added.
- **Why both changes, not only the predicted one.** If |predicted| < F but |actual| ≥ F, the energy moved by more than noise and the quadratic model missed it. That is a real signal, so today's ratio test judges the step.
- **The floor sub-cases (red team F5).** Today's ratio test is unchanged outside the band, including its 1e-8 floor, so:
  - |predicted| ≥ 1e-8, |predicted| < F, |actual| ≥ F: outside the band, judged by the ratio, which is real signal here;
  - |predicted| < 1e-8, |actual| ≥ F: outside the band, and today's floor sets ratio = 1.0, so the step is accepted whatever `actual` is. That is today's behaviour, kept; the reasoning of the bullet above does not hold for this sub-case, and this slice doesn't change it (§4);
  - |predicted| < 1e-8 inside the band: judged by the gradient instead of always accepted. That is stricter than today. dft1's step 3 is one (ratio exactly 1.000, actual −3.5e-7); §6's offline table gives its gmax before and after, so the reader sees whether the band keeps that accept.
- **Why the gradient norm.** The gradient is what convergence is judged on (ADR-0033), and in the band it is far above its own noise: at step 2, r1 and dft1 differ by 5e-8 Eh/Bohr on a gmax of 3.1e-5. A P-RFO step near a saddle should reduce the gradient, and a step that raises it is rejected. On the measured steps, the band test accepts r1's steps 2 and 3 (gmax 4.86e-4 → 3.1e-5 → 2.56e-5, both trials inside 4.5e-4) and dft1's steps 2 and 3, whatever the sign of the energy noise, provided their followed eigenvalue is negative, which §6's offline table confirms from dft1's history before any run.

**Why 5e-6 Eh.**
- **Noise.** One evaluation's run-to-run noise is at most 5e-7 Eh (the four runs above), so a difference of two energies is at most 1e-6. The engine already treats 1e-6 Eh as DFT energy noise (`pyscf_gpu_cpu` `stability_noise_eh`, `engine.py:160`).
- **Margin.** F is 5 times the difference bound. At |predicted| = F, the noise moves the ratio by at most 0.2 out of an accept window 3 wide, so outside the band the ratio is not noise-dominated.
- **What it leaves alone.** dft1's step 1 (actual +1.76e-5, ratio 1.387, predicted about 1.27e-5) is outside the band and is judged as today. The band covers the last approach, where the measured steps sit at 1e-7 Eh.
- **Scale.** 5e-6 Eh is 0.0031 kcal/mol: half of slice 13's `G_TIE_WINDOW_HARTREE` and under a tenth of ADR-0044's 0.05 kcal/mol merge flag. A TS whose energy is wrong by that much is not a different TS.
- **The edge (corrected for red team F4).** A step within noise (1e-6) of either energy edge can fall on either side of the band from run to run, and the two sides do not always agree:
  - |predicted| near F and |actual| near F: the ratio is about 1, so both sides accept it;
  - |predicted| well under F and |actual| within 1e-6 of F: inside, the gradient decides; outside, the ratio is about 5 or more and today's test rejects. The coin flip remains for such a step. It needs a model error of about 5e-6 Eh on a step predicted near 1e-6; the measured steps sit at 1e-7, far from it;
  - a step whose true ratio is below 0.2 can still flip at |predicted| ≥ F, as it can today.
  - No rule change: §6 records each step's edge distance and stops on a deciding step near the edge.

### 3. Where it reaches (the levels and the stages)

- **`prfo.py` is not edited.** Its source bytes are the optimizer identity (ADR-0033, R11). They key every `ts_opt` row of every level, and 150 tracked files pin `src-897c4e19cb4e738a` on 159 lines (`git grep -c` at `89c7d38`, excluding `tests/candidate_outputs`), among them the guard `tests/unit/orchestrator/test_stage_keys_v060.py:18,76`. Editing it would move every TS key of UMA, xtb and DFT. The precedents are ADR-0101 (`prfo_single_negative.py`) and ADR-0103 (`prfo_bond_motion.py`), which changed the search in their own modules and kept the base identity.
- **The new module** holds `ENERGY_NOISE_FLOOR_HARTREE`, a `_Search` subclass and `NoiseAwarePRFOOptimizer(PRFOOptimizer)`.
  - The subclass overrides `run`. Its loop is the base's, with the accept test and the trust update moved into one method that applies §2. It needs no other base method changed.
  - The optimizer keeps the base `identity` and options and returns `stage_key_options` = `{"opt.accept_test": "noise_aware", "opt.accept_test_version": <this module's src- sha>}`, as ADR-0101's module does. So only its searches are keyed apart.
- **The selection.** `scheduler._ts_optimizer(level)` (`scheduler.py:277`) returns `NoiseAwarePRFOOptimizer()` when `level.engine_stage.engine == "pyscf_gpu_cpu"` (the test `scheduler.py:1511` already uses for the DFT gate set) and `PRFOOptimizer()` otherwise. No plan field and no plan change.
- **What that reaches today.** Exactly one stage: the `ts_opt` of the `m062x` `ts_refine` level in `tests/e2e/data/e2e8/t3_ts1a_n_dft.plan.yaml`, the only tracked plan with a `pyscf_gpu_cpu` level and a TS (`git grep -l pyscf_gpu_cpu -- '*.yaml'`: that plan and `tests/data/reaction_graphs/example_reaction_graph.yaml`, which the builder checks has no P-RFO on a `pyscf_gpu_cpu` level). Every UMA and xtb search, seed, ensemble member, re-search, graft and CREST step keeps `PRFOOptimizer` and its key. The DFT `reoptimize` uses geomeTRIC and is untouched.
- **Combinations are refused, not dropped.**
  - G-E: `ts.with_bond_motion` already raises `ValueError` for any TS search that is not exactly `PRFOOptimizer` (`ts.py:175`), so G-E on a DFT level is refused. A unit test pins that.
  - ADR-0101's re-search: `ts_ensemble._research_recipe` (`:774`) would replace a noise-aware search with `SingleNegativePRFOOptimizer` and silently drop the rule. It raises `ValueError` instead when the recipe's search is `NoiseAwarePRFOOptimizer` and `research_initial_mode` is `single_negative`. No shipped plan reaches either case.
- **Calls that bypass the scheduler** (a test that builds `PRFOOptimizer` itself on a DFT engine) keep the base test. The builder lists them with `git grep` at the Start sha.
- **The in-band log line (red team F3).** The new module writes one `logging` line at INFO for each step whose energy changes are both under F (conditions 1 and 2), whether or not 3 and 4 hold: step, |predicted|, |actual|, ‖g‖₂, ‖g_trial‖₂, max |g_trial|, the followed eigenvalue, the number of negative projected eigenvalues, whether the step is in the band, the decision, and the decision today's ratio test would have made. It is a log line, not a record field: it touches no key, record or fixture, and it reaches the job log of a failed run.

### 3b. The done-check's observer (red team F1; a measurement fix, not a loosening)

- **The defect.** `tests/e2e/v080_dft.py`'s `engine_observer` times searches by patching `PRFOOptimizer.find_saddle` on the base class (`:281`, `:347`). `NoiseAwarePRFOOptimizer` must override `find_saddle` (the base hard-codes its own `_Search`), so the patch never sees the DFT search: `step_walls` records no TS-node search, the 654 s `prfo` gate passes whatever the wall (`walls["prfo"] is None`), and every P-RFO exact Hessian is logged with `in_saddle_search_bool: False` and counted into the 264 s `ts_frequency` wall.
- **The fix, in `tests/e2e/v080_dft.py`:**
  - the observer also wraps `NoiseAwarePRFOOptimizer.find_saddle`, and restores it, as it does the base. Only the outermost search call is recorded and flags its evaluations, so a subclass that calls a wrapped method can't count one search twice. The base wrap stays, so command 1's and every UMA search's facts are unchanged;
  - `step_walls` makes the `prfo` gate non-vacuous: when the command refined `TS_NODE` (it appears in `refinements`) and `saddle_searches` holds no search for it, `prfo` fails as a missing measurement, not passes.
- **What does not change:** no limit, `WALL_FACTOR`, PM4 value or gate threshold (654 s, 72 s, 264 s), and no assertion is removed or weakened. The fix only lets the gates see what they were written to see.

### 4. Not in this slice (stated, not widened)

- **UMA and xtb searches.** They share `prfo.py` but not this module, and no rejection problem was measured on them.
- **P-RFO recovery after rejections** and the cap of 5 consecutive rejections: unchanged.
- **Slice 07's pairing tie sites** stay on the backlog.
- **Step counts in `observed.json`, and per-step `accepted_bool`/trust/ratio in a failed search's payload** (the builder's backlog note of 12-28): backlog, with that note.
- **`ratio_floor_hartree`** keeps its default of 1e-8 and its meaning. The band is a second, separate test.
- **No change** to the convergence criteria, the trust bounds, `max_steps`, `max_wall_time_s`, the Hessian refresh, `test_v080_dft`'s assertions, its 654 s, 72 s and 264 s gates, or any limit, window or tolerance. The only new value is `ENERGY_NOISE_FLOOR_HARTREE`. The observer fix of §3b is in `tests/e2e/`, and it changes what is measured, never a limit.

### 5. Pins (SR-4, pre-ruled here; R30 for each value that moves: old, new and reason in the proof)

- **Pre-ruled.** A pin may move only because a `ts_opt` on a `pyscf_gpu_cpu` level is now keyed with the two `stage_key_options` entries of §3. That covers:
  - that stage's key, and every key, digest or sha256 computed from it (the TS frequency and later stages of the same DFT command);
  - the recorded options of that search, which gain the two entries where a record copies the key's stage options. Where it copies `TSSearchResult.options` (the resolved P-RFO options) they don't appear; the builder lists where they appear, or writes "none" for this class (red team F7);
  - a scheduler or refine unit test whose expected optimizer for a `pyscf_gpu_cpu` level is `PRFOOptimizer` (`tests/unit/orchestrator/test_refine_scheduler.py` monkeypatches `_ts_optimizer`; the builder lists each test that asserts the type).
- **Not allowed to move:** the optimizer identity (`prfo`, `src-897c4e19cb4e738a`) anywhere, `test_stage_keys_v060.py` and `test_frames.py` as written, every UMA and xtb key, and every plan digest. Each is checked unchanged.
- **Any other moved pin stops the slice.**
- **No committed fixture, record or `ACCEPTANCE_RESULT.json` changes.** If a test compares a fresh DFT key or record with a committed fixture (for example `tests/fixtures/v0.8.0/dft_ts1a_n/`) and needs it re-taken to pass, stop and report to the lead. Only TJ promotes.

### 6. The done-check runs (slice 13's and this slice's, judged once; the run table goes to TJ)

- **Offline first (CPU, no engine).** The builder's scratch stores of dft1, dft2 and r1 hold their DFT P-RFO rows. A converged search holds `history`, a failed one only `frames` (E and gmax). For each step, give actual ΔE, the predicted ΔE (actual/ratio where a ratio is recorded and isn't the floor's 1.0), whether the step is in the band, and the decision today and under §2. The band decision uses gmax as a stand-in for ‖g‖₂, because frames hold no gradient vector. That makes this table indicative, not a gate, and it says so. Where the stores are gone, say so. Also per step:
  - `followed_eigenvalue_hartree_per_bohr2` where `history` holds it (a failed search's frames don't: write "not recorded"), and whether conditions 3 and 4 of §2 hold (red team F2);
  - the edge distance, min(|F − |predicted||, |F − |actual||) (red team F4);
  - for dft1's step 3, gmax before and after, and the band's decision on it (red team F5).
  - **Before any run:** if the table shows that conditions 3 or 4 exclude dft1's step 2 or 3, stop and report to the lead; the rule as written would not have changed the measured case.
- **Five runs of `test_v080_dft`** at this slice's commit, run as slice 08 runs it (`-m e2e`, its marked tests). Each is its own host-line job with `--gpu` and **22528 MiB** (lead), with a fresh store and the same tree. Nothing changes between runs.
- **Why five (red team F3).** It is slice 13's count, kept. For the pick it is enough: if the pick still flipped (p = 1/2 per run), 5 clean runs would happen at most 1 in 32. For the accept flip a pass count alone is weak: 1 of the 3 DFT searches from the seed failed (dftb, dft1, r1), so with no fix 5 of 5 would still pass about (2/3)⁵ ≈ 13% of the time. The evidence for the accept fix is therefore direct, read from each run's in-band decisions, not from the count:
  - a **flip** is an in-band step where the band's decision differs from today's ratio test's (from the history for a converged search, from the in-band log line of §3 for a failed one);
  - a run with a flip that accepted a step the ratio test would have rejected, whose search then converged within the gates, is direct evidence the fix did its work;
  - a run with no flip is evidence of no harm only.
  - Five stays enough: the measured searches have about 2 in-band steps each, and the ratio test rejected step 2 in 2 of the 4 measured searches (r1 and dft2 rejected it; dftb and dft1 accepted). Taking a flip chance of 1/3 per in-band step, below that measured 1/2, five runs with no flip at all would happen about (2/3)¹⁰ ≈ 2% of the time. More runs would add GPU time without changing what a flip shows.
- **Per run, recorded:**
  - the job line, exit, wall and peak RSS;
  - command 1: the kept TS1a_n member's index and start hash, the seed's and sample 1's G with their |ΔG|, and the merges;
  - command 2: DFT steps, rejections, steps judged in the band, the flips (each with its direction: band accepts where the ratio rejects, or the reverse), the smallest edge distance of any step, gradient and Hessian counts, the P-RFO stage wall against the 654 s gate (read from the observer of §3b, with the TS-node search present), the TS frequency wall against 264 s, and cyclopentadiene and cyclopropene against theirs;
  - command 3: its outcome;
  - each test's outcome.
- **Pass:** all 5 keep index 0, and all 5 pass the module. The proof states it in words, "5 of 5 kept index 0 and passed; the band changed N decisions over the five, M of them accepts the ratio test would have rejected", not only "5/5".
- **If all five pass with no flip (N = 0):** the slice still passes (the gates held and nothing was harmed), but the proof says the runs are no direct evidence for the accept fix, and the lead decides whether that is enough. No extra run is made for it (SR-8).
- **Stop and report to the lead:**
  - a run keeps another member (slice 13's rule did not reach its site);
  - a run keeps the seed and a DFT search still fails or misses a gate;
  - a step in the band is rejected and the search then fails (the gradient is noisy too: report the step's ‖g‖ values from the log line);
  - a failed search has a step within 1e-6 Eh of an energy edge of the band (red team F4);
  - the DFT command refined `TS_NODE` and the observer recorded no search for it (§3b).
- Exit 75 or 3 means resubmit, never a run. A timeout, cap kill or OOM is stop-and-report. No sixth run for a better result (SR-8).

## Covers

US3

## 1. The Confidence Mandate

**Score: 9/10.** The site, the numbers and the floor's evidence are measured. The change is one new module, chosen at one place. It keeps the base identity, so no shipped UMA or xtb key moves. Unit tests pin both sides of the band, and the five runs pin the result.

**Not known:**
- whether every DFT search from the seed now converges within the gate (dftb and dft1 did in 4 steps; r1 and dft2 rejected at step 2, and dft3 failed);
- whether the DFT gradient is quiet enough in the band in every run (r1 vs dft1: 5e-8 on 3.1e-5);
- whether dft1's steps 2 and 3 have a negative followed eigenvalue (condition 4). §6's offline table reads it from dft1's history before any run, and stops if not.

## Mini-requirements

1. `ENERGY_NOISE_FLOOR_HARTREE = 5e-6` is defined once, in `optimize/prfo_noise_aware.py`. `prfo.py` is byte-identical to `89c7d38`, and the identity `src-897c4e19cb4e738a` is unchanged.
2. In the band (|predicted| < F, |actual| < F, max |g_trial| ≤ `max_gradient_hartree_per_bohr`, and a negative followed eigenvalue), a step is accepted iff ‖g_trial‖₂ ≤ ‖g‖₂, and the decision is the same whatever the sign of the energy noise. An accepted step in the band leaves trust unchanged; a rejected one is handled as today. A step that fails any of the four conditions is judged by today's ratio test, including its 1e-8 floor. Each step with both energy changes under F writes §3's INFO log line.
3. Outside the band, `NoiseAwarePRFOOptimizer` gives the same history, step for step and value for value, as `PRFOOptimizer` on the same engine and start.
4. `_ts_optimizer` returns the noise-aware search for `pyscf_gpu_cpu` levels only. Its `ts_opt` key carries the two `stage_key_options` entries, and every other level's key is unchanged.
5. G-E and ADR-0101's re-search on a noise-aware recipe are refused with `ValueError`, not dropped.
6. Every moved pin is in §5's pre-ruled class and listed (R30). No fixture, limit, window, gate or tolerance moved.
7. `test_v080_dft`'s observer records the noise-aware search (§3b): its evaluations carry `in_saddle_search_bool: True`, `step_walls` times it against the 654 s gate, and a refined `TS_NODE` with no recorded search fails `prfo`. No gate value changes.
8. Five `test_v080_dft` runs at this slice's commit: all keep index 0 and all pass, with §6's table, the flips counted and the pass put in words. This is also slice 13's done-check.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha (slice 13's last commit). Confirm with `git grep` over `src/ tests/ ':!tests/candidate_outputs'`: `prfo.py`'s users, the `_ts_optimizer` monkeypatches, the direct `PRFOOptimizer` constructions on a DFT engine, and the plans with a `pyscf_gpu_cpu` level. Send anything beyond §3 to the lead before changing it.
- [x] `optimize/prfo_noise_aware.py`: the constant, the `_Search` subclass with the §2 accept-and-trust method, `NoiseAwarePRFOOptimizer` (base identity and options, `stage_key_options`), and its export from `optimize/__init__.py`. The module docstring says why `prfo.py` is not edited, as ADR-0101's does.
- [x] `scheduler._ts_optimizer` by engine; the `_research_recipe` refusal; docstrings at both sites.
- [x] Unit tests (`tests/unit/optimize/`, `tests/unit/orchestrator/`), each with a mock engine:
  - a step in the band, where the trial gradient falls, is accepted with actual = +noise and with actual = −noise (both inside F), with trust unchanged;
  - the same step with a trial gradient that rises is rejected in both signs (trust × 0.25, exact refresh);
  - |predicted| < F (and ≥ 1e-8) but |actual| ≥ F is judged by the ratio;
  - |predicted| < 1e-8 and |actual| ≥ F is accepted by today's floor, unchanged (F5);
  - energy changes both under F but max |g_trial| above `max_gradient_hartree_per_bohr` (a long step whose predicted parts cancel) is judged by the ratio (F2);
  - energy changes both under F with a positive followed eigenvalue is judged by the ratio (F2);
  - the INFO log line is written for each step with both energy changes under F, with the fields of §3 (`caplog`);
  - a search whose steps all lie outside the band gives a history equal to `PRFOOptimizer`'s, every field;
  - the base `PRFOOptimizer` on the in-band step still rejects it when the noise sign makes the ratio negative (today's behaviour, kept for every non-DFT level);
  - `_ts_optimizer` picks by engine, and the `ts_opt` key differs from the base's only on the `pyscf_gpu_cpu` level;
  - G-E and `single_negative` on a noise-aware recipe raise `ValueError`;
  - `PRFOOptimizer().identity.version` is still `src-897c4e19cb4e738a`.
- [x] `tests/e2e/v080_dft.py` observer fix (§3b), with CPU unit tests in `tests/e2e/test_v080_dft.py` (no engine): the observer records a search run by `NoiseAwarePRFOOptimizer` once, with `in_saddle_search_bool: True` on its evaluations; `step_walls` with a refined `TS_NODE` and no TS-node search fails `prfo`; the existing `step_walls` tests pass unchanged.
- [x] **Mutations, both ways:** the floor set to 1e-8 fails the noise-sign tests; the gradient comparison inverted fails the in-band tests; the band test reduced to |predicted| < F alone fails the |actual| ≥ F test; dropping condition 3 fails the long-step test; dropping condition 4 fails the positive-eigenvalue test; dropping the observer's new wrap fails the observer test. Run a control after each one.
- [ ] Both suites and the no-extras suite through the host line at 4096 MiB (SR-2); the pin list (§5). Commit named files.
- [ ] §6: the offline table, then the five runs.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** edit `src/eta_rxncat/optimize/prfo.py`, `prfo_single_negative.py` or `prfo_bond_motion.py`.
- **DO NOT** loosen `test_v080_dft`, its 654 s, 72 s or 264 s gates, `WALL_FACTOR`, a PM4 value, or any other limit, window, gate or tolerance. In `tests/e2e/` change only the observer and `step_walls` of §3b, and their tests. Don't change `ratio_floor_hartree`'s default or meaning.
- **DO NOT** change the noise-aware rule's reach beyond `pyscf_gpu_cpu` levels, or add a plan field.
- **DO NOT** change or re-take a committed fixture, record or `ACCEPTANCE_RESULT.json`.
- **DO NOT** put a coordinate in the slice, a log, a proof or a row. Name geometries by hash. No paper coordinates anywhere.
- **DO NOT** run a sixth `test_v080_dft` for a better result.

## Proof contract

- [ ] The `git grep` lists of the first plan item at the Start sha, with anything beyond §3 sent to the lead.
- [ ] `prfo.py` byte-identical to `89c7d38` (sha256), and the identity pins unchanged (`git grep -c src-897c4e19cb4e738a` excluding `tests/candidate_outputs`: 150 files, 159 lines at `89c7d38`).
- [ ] The unit tests and the six mutations with their controls, each with command and exit.
- [ ] The observer fix of §3b: its tests, and `git diff` of `tests/e2e/v080_dft.py` showing no limit, factor or PM4 value changed.
- [ ] The moved-pin list of §5, each with its class and R30's old, new and reason, or "none".
- [ ] The offline table of §6 (indicative), or the statement that the stores are gone.
- [ ] §6's table for the five runs, with the job line, exit, wall and peak RSS of each, the flips per run, and the pass in words. This also closes slice 13's mini-requirement 6.
- [ ] Both suites and the no-extras suite against slice 13's last commit (passed, skipped, deselected), and ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- Slice 13's run r1 and the builder's offline diagnosis (its rows to the lead, 2026-12-28), including the P-RFO history table of r1 against dft1.
- Slice 08's by-hand runs dftb and dft1 to dft3 (slice 13 §1).
- ADR-0033 (CANON; the accept test `0 ≤ ρ ≤ 3`, the identity from `prfo.py`'s sha). This replan's PROPOSED decision, ADR-0114, makes a narrow exception to it for `pyscf_gpu_cpu` TS searches inside the band. ADR-0101 and ADR-0103 are the module precedent, and ADR-0073 governs DFT refinement.
- `pyscf_gpu_cpu` `stability_noise_eh` = 1e-6 Eh (`engines/pyscf_gpu_cpu/engine.py:160`).
- The red team's report beside this SPEC, `redteam.md` (at `e2446e4`), resolved in replan mode on 2026-12-28 (mission T-25, `resolution.md` beside this SPEC): F1 to F7 all accepted, in §2, §3, §3b, §4, §5, §6, the mini-requirements, the plan and the proof contract; ADR-0114 amended to match.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim. For §6's runs only, UMA jobs use `--gpu` and 22528 MiB (lead).

## Status

- compiled

## Dependencies

- Slice 13 (OPR.0.10.7.13): code at `89c7d38`, built on slice 08's last commit. Slice 13's done-check runs here, and slices 08's and 13's audits wait for this slice.
