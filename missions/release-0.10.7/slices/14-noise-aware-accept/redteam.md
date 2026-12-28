# Red team: slice 14 (noise-aware P-RFO accept test) and ADR-0114

- **Judged:** `missions/release-0.10.7/slices/14-noise-aware-accept/SPEC.md` (OPR.0.10.7.14), `lore/ADRs/ADR-0114-…md` (PROPOSED), the T-24 row, slice table, blast radius and Negative Space edits in `missions/release-0.10.7/SPEC.md`, and slice 13's amended §6, all at `2083a35`.
- **Red team:** spec-red-team, 2026-12-28. Our own code and committed files only. No spec/archive or tests/candidate_outputs read. Numbers only, no coordinates.
- **Verdict:** the rule's site, its key isolation and its scheduler scope are right. **One High finding (F1) blocks the build as written:** the done-check's own timing observer in `tests/e2e/v080_dft.py` cannot see the new optimizer, so the 654 s P-RFO gate goes vacuous and the 264 s TS-frequency gate absorbs every P-RFO Hessian. Two Medium findings (F2, F3) should be settled in the SPEC before the build. F4 to F7 are Low.

## Findings

### F1 (High): `test_v080_dft`'s observer patches `PRFOOptimizer.find_saddle`, which the new class must override

- **Evidence.**
  - `tests/e2e/v080_dft.py:281,347` replaces `PRFOOptimizer.find_saddle` on the base class with `timed_saddle`, which sets `context["saddle"]` and appends to `seen["saddle_searches"]` (`:329-345`).
  - The base `find_saddle` hard-codes the base search: `return _Search(...).run(x0)` (`prfo.py`, end of `find_saddle`). So a subclass can only use its own `_Search` subclass by overriding `find_saddle`, as both precedents do (`prfo_single_negative.py:151,178`; `prfo_bond_motion.py:213`). SPEC §3 ("the subclass overrides `run`") forces the same.
  - A method defined on `NoiseAwarePRFOOptimizer` shadows the patched base attribute. `refine._MethodOptimizer.find_saddle` (`refine.py:610`) calls the wrapped object's own method, so the patch is never reached for the DFT search.
- **Impact, both gates of the done-check go wrong:**
  - `step_walls` (`v080_dft.py:706,713`): no search with `node == TS_NODE` is recorded, so `walls["prfo"]` is `None` and `over_limit_bool` is `False` (`:724`). **The 654 s gate passes whatever the wall.** This is the gate r1 failed (780 s), so the five runs could not show the fix met it. In effect it is a loosening, which §4 and the lead's item 6 forbid.
  - Every DFT evaluation inside the search is logged with `in_saddle_search_bool: False` (`:303`). `ts_frequency` sums every TS-node Hessian evaluation not in a search (`:708-711`), so it adds each P-RFO exact Hessian (step 0, every rejection, every fifth accept) to the frequency wall. Against 3 × 88 = 264 s that is likely a false fail, and a stop-and-report that is the harness's fault.
  - `facts["saddle_searches"]` (`:408`) feeds the run's evidence too, so §6's "P-RFO stage wall against the 654 s gate" cannot be filled in.
- **Also:** `hacf_touches` lists `tests/unit/**` and `tests/integration/**` only. The fix lives in `tests/e2e/`, so the builder could not make it without going outside the slice.
- **Fix.**
  - Add `tests/e2e/v080_dft.py` and `tests/e2e/test_v080_dft.py` to `hacf_touches`, and say in §4 that this is a measurement fix, not a loosening: no limit, factor or PM4 value changes.
  - Have the observer time the search the scheduler actually runs. Two ways: also wrap `NoiseAwarePRFOOptimizer.find_saddle` (and restore it), or wrap one level up at `refine._MethodOptimizer.find_saddle`, which every refinement search passes through whatever the optimizer class. The second doesn't depend on class names.
  - Make the gate non-vacuous: if the DFT command refined a TS and `saddle_searches` has no entry for `TS_NODE`, `step_walls` flags `prfo` as failed (missing measurement), not as passing.
  - Unit tests in `tests/e2e/test_v080_dft.py` (CPU, no engine): the observer records a search by `NoiseAwarePRFOOptimizer` with `in_saddle_search_bool` set on its evaluations, and `step_walls` with no TS-node search fails `prfo`.
  - Mutation: drop the new wrap, and the observer test fails.

### F2 (Medium): "accept iff ‖g_trial‖ ≤ ‖g‖" is a sound test only near a first-order saddle, and the band doesn't require that

- **The good part.** Moving off the saddle along the followed (negative) mode raises |g|, because there g ≈ b_f·x grows. So the gradient test rejects walking off the TS along the reaction mode, and that is the main way a TS search fails. Any wrong end point still meets the TS frequency stage's checks, so the rule cannot make a non-TS pass. Within those bounds the rule is a reasonable choice.
- **Where it is wrong.** Take the P-RFO step components `dx_k = -F_k/(b_k - λ)` (`prfo.py:172,178`). The first-order change of ‖g‖² along the step is 2 gᵀH dx = −2 Σ F_k² b_k/(b_k − λ_k).
  - On the followed mode, λ_p > max(0, b_f). If b_f < 0 the term lowers ‖g‖. If b_f > 0 (a convex region, or a Bofill Hessian that lost the negative eigenvalue), the correct uphill step *raises* ‖g‖.
  - On a minimised mode, λ_n < min(0, b_k). If b_k > 0 the term lowers ‖g‖. If b_k < 0 (a second negative eigenvalue), the step raises it.
  - So ‖g‖ falling is the step's own expected outcome only when the projected Hessian has exactly one negative eigenvalue and it is the followed one. Elsewhere the test can reject a correct step or accept a step whose model is wrong.
- **The band is energy-only.** |predicted| < F does not mean "near convergence". `predicted` is the sum of an uphill part (followed mode) and downhill parts (the others), and the two can cancel on a long step early in a search, up to the trust radius (0.10 Bohr at the start, up to 0.30). SPEC §1 motivates the band with "near convergence, where max gradient ≤ 4.5e-4", but §2's rule does not say so.
- **Fix (pick one or both; neither adds a value):**
  - Apply the band only when `eigenvalues[followed] < 0` and it is the only negative projected eigenvalue. Both are already computed in the loop (`_projected_eigen`). Otherwise the ratio test judges the step.
  - Apply the band only when the trial point is inside the gradient criteria, i.e. max |g_trial| ≤ `max_gradient_hartree_per_bohr` (4.5e-4, an existing option). That ties the rule to §1's own motivation. It keeps the measured cases: r1 and dft1's step 2 lands at 3.1e-5 and r1's step 3 at 2.56e-5. The current point at step 2 is 4.86e-4, so a test on the *current* gradient would miss step 2 and fix nothing.
  - Either way: add unit tests that put a step in the band with a positive followed eigenvalue, and with a long step whose predicted parts cancel, and pin the decision. In §6's offline table, add `followed_eigenvalue_hartree_per_bohr2` (already in `TSStep`) for each in-band step, to confirm the guard keeps r1's and dft1's steps 2 and 3.
  - Amend ADR-0114's "The rule" the same way.

### F3 (Medium): five passing runs are weak evidence on the accept flip, and a failed run doesn't record what the stop rule asks for

- **The count.** §6's "at most 1 in 32" is for the pick (p = 1/2 per run). For the accept flip, the measured rate from the seed is 1 failure in 3 (dftb and dft1 pass, r1 fails). If the fix did nothing, 5 of 5 would still pass with probability about (2/3)⁵ ≈ 13%. From three samples, the rate itself is very uncertain. So five clean runs do not on their own show "the coin flip is gone".
- **What would show it.** `TSStep.ratio` is recorded as today (§2). For every step of a converged search, both decisions can be read from the history: today's (`0 ≤ ratio ≤ 3`) and the actual `accepted_bool`. The step where they differ is where the rule acted.
- **A gap in the failure case.** A failed search keeps only `frames` (E and gmax; §6, offline bullet). Stop rule 3 asks to "report the step's ‖g‖ values" for a rejected in-band step. A failed run doesn't record ‖g‖₂, the band flag or the decision, and §4 puts adding them to the payload on the backlog.
- **Fix.**
  - Per run, record: the number of in-band steps, and the number where today's ratio test would have given another decision. Pair it with a stated reading: a run where the band never changed a decision is no evidence for the fix, only that it did no harm.
  - In the proof, put the pass in words: "5 of 5 kept index 0 and passed; the band changed N decisions over the five", not only "5/5".
  - Have the new module write one `logging` line at INFO for each in-band decision: step, |predicted|, |actual|, ‖g‖₂, ‖g_trial‖₂, the decision. It touches no key, record or fixture, and it reaches the job log of a failed run. Stop rule 3 can then be answered. Say in §4 that this is a log line, not a record field.
  - The "larger sample" failure that five runs cannot show is F2's case and F4's edge. The unit tests of F2 and the edge record of F4 cover them without more GPU runs.

### F4 (Low): the edge analysis misses |predicted| ≪ F with |actual| near F

- **Evidence.** §2 "The edge" covers |predicted| near F, where the ratio is about 1 on both sides. It does not cover a step with |predicted| well under F and |actual| within about 1e-6 of F. There:
  - inside the band, the gradient test decides;
  - outside, the ratio is about ±5 or more, so today's test rejects.
  - Noise of 1e-6 on the difference moves such a step across the edge, so the coin flip remains for it.
- **Impact.** Small: it needs a model error of about 5e-6 on a step predicted at about 1e-6. The measured steps sit at 1e-7, far from it. But the SPEC claims both sides of the edge agree, and in this case they don't.
- **Fix.** Correct the claim in §2 and ADR-0114. In §6's table, record for each step the smaller of |F − |predicted|| and |F − |actual||, and add a stop-and-report when a step that decided the run's outcome sits within 1e-6 of F. No rule change.

### F5 (Low): with |predicted| < 1e-8 and |actual| ≥ F, the step is accepted without a test, against §2's stated reason

- **Evidence.** §2 says: if |predicted| < F but |actual| ≥ F, "the energy moved by more than noise and the quadratic model missed it … today's ratio test judges the step". But today's test sets `ratio = 1.0` when |predicted| < `ratio_floor_hartree` = 1e-8 (`prfo.py:446`), so such a step is accepted whatever `actual` is, even a fall of 1e-4 Eh. That is today's behaviour and §4 keeps the floor, correctly. The SPEC's reasoning just doesn't hold for that sub-case.
- **Also:** inside the band, a step with |predicted| < 1e-8 is now judged by the gradient instead of always accepted. dft1's step 3 (ratio exactly 1.000, actual −3.5e-7) is one. That is stricter than today, and nothing measured shows its gradient fell.
- **Fix.** State both cases in §2. The unit test "|predicted| < F but |actual| ≥ F is judged by the ratio" uses a |predicted| ≥ 1e-8, and a second test pins the floor case as accepted (today's behaviour, unchanged). In §6's offline table, give dft1's step 3 gmax before and after, so the reader can see whether the new test would have kept that accept.

### F6 (Low): ADR-0114 is a clean narrow exception, but ADR-0033's reader won't see it

- **Evidence.** ADR-0033 (CANON) states the mechanism in one line: "reject on rho < 0 or rho > 3". ADR-0114 overrides that for one engine inside the band and links it only through `relates_to` (`lore_hypergraph.yml`, ADR-0114 node). ADR-0101 and ADR-0103 changed the first-step pick, which ADR-0033 doesn't fix, so they weren't exceptions to it. ADR-0114 is the first exception to ADR-0033's own text.
- **Judgement.** ADR-0033 does not need amending: the exception is narrow, keyed and in its own module, and ADR-0033's other rules (convergence, Hessian refresh, trust bounds, identity) hold. But someone reading ADR-0033 or the MAP should see that it has an exception.
- **Fix.** Follow ADR-0081's convention ("… (widens ADR-0041)") and end ADR-0114's title with "(narrows ADR-0033's accept test)", so `lore/MAP.md` shows it. TJ decides at approval whether ADR-0033 also gets a pointer.

### F7 (Low): §5's pre-ruled "recorded options gain the two entries" may be an empty class

- **Evidence.** `stage_key_options` enters the `ts_opt` key's stage options (`ts.py:409`). `TSSearchResult.options` is `dict(self.options)`, the resolved P-RFO options (`prfo.py`, `_result`), and doesn't carry them. Where a record copies the key's stage options, the entries appear; where it copies the result's options, they don't.
- **Fix.** None needed beyond the builder's report: list where the entries appear, or say "none" for that class. Mentioned so an absent change isn't read as a missing step.

## Checked, no finding

- **Dispatch key.** `engine == "pyscf_gpu_cpu"` is the right key. It is the one engine with the measured noise, and `scheduler.py:1511` already keys the DFT gate set on it. Every TS recipe the scheduler builds goes through `ts_recipe` → `_ts_optimizer` (`scheduler.py:1040-1056`, the fallbacks at `:1184` and `:1275`).
- **Bypasses.** The only other `src/` construction, `run_plan.py:1037`, builds a recipe whose search is never run ("only the seed is used", `:1033`). No review, re-run or CLI path builds a P-RFO. A cached replay can't serve an old DFT row, because the key changes. `with_bond_motion` raises only when `min_score` is set (`ts.py:172-177`), and the one DFT plan declares no G-E (`t3_ts1a_n_dft.plan.yaml:189-197`). `_research_recipe` is built eagerly (`ts_ensemble.py:1044`), so the refusal would fire on any ensemble at a DFT level with `single_negative`. The default is `forming_overlap` (`selectivity_models.py:317`), and no shipped plan sets it there.
- **Keys.** `_MethodOptimizer` passes `stage_key_options` through (`refine.py:594-596`). The base identity stays, so `opt.name`/`opt.version` and every UMA and xtb key hold.
- **5e-6 Eh.** It is justified by the stated bound (5 × the 1e-6 difference bound) and is far under any chemical distinction (0.0031 kcal/mol). Inside the band it hides no energy change that a TS acceptance depends on. Outside it nothing changes. The `stability_noise_eh` analogy is loose, since that value bounds a stability-analysis energy lowering rather than run-to-run noise, but the four measured runs carry the argument without it.
- **No loosening in the SPEC text.** No limit, window, gate, `max_steps`, trust bound or tolerance changes, and `ratio_floor_hartree` keeps its default. F1 is the one place where the effect, not the text, loosens a gate.
