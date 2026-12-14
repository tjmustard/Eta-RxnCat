# RedTeam_Report: eta v0.10.6 (the Ir case, the face-check fix, the dedup pre-filter)

**For:** resolve (`/hyper-resolve`) and the lead.
**Input:** `spec/active/Draft_PRD.md` rev 2, sha256 `7d2cbb97c9206a39b6c4a7a03ebeec3cce46e6805f511cf636d29ba4a9453c67` (matches). Code and lore read at `18a65a4`.
**Evidence of my own:** scripts in `<home>/.cache/eta-rxncat-tmp/rt0106/`. CPU only; no engine ran; nothing in `src`, `tests`, missions or lore was touched.

## Verdict

**0 blockers, 1 high, 6 medium, 6 low.** The draft can go to resolve.

- **Pre-filter (slice 02):** the maths is right. I could not break it with 4,000 adversarial pairs. The formula must be computed one specific way, or rounding breaks the proof (M-1).
- **Face fix (slice 01):** it fixes the S_N2 saddle and moves no shipped plan. One safety claim about it is false (M-2), and a sister check has the same defect (M-3).
- **Ir gate (slices 03, 04):** V1 is a regression check. As planned it would not gate at all during the gated run (H-1).
- **M-1's verdict:** the rule was applied as written. FAIL stands.

**TJ's open questions.** Neither recommendation changes.
- **Q-L1:** A stands. Its text should say that L1_R's value has no measurement behind it (M-6).
- **Q-L2:** A stands, with M-1's condition.
- **New, Q-L3:** V1's window, and TJ's confirmation of the paper's value (H-1). Sent to the advisor.

## What I recomputed

| Claim in the draft | Result | How |
|---|---|---|
| The bound never exceeds the pairing's RMSD | **Holds.** 72,139 stored pairs: 0 violations, 0 wrong skips. 4,000 adversarial pairs (linear, planar, spherical, 2 to 20 atoms, noise aimed along the principal axes): 0 violations, 2,682 merges, the tightest at 0.9999 of the limit | `raw.py`, `adv.py`, against eta's own `EnsemblePairing` |
| Skip rates 57.8 / 52.9 / 38.3 % | **Match** | `raw.py` |
| Largest bound on a merged pair, 0.070 Å | **Matches** (0.0704) | `raw.py` |
| Times 249 → 110, 196 → 76, 285 → 181 s | **Consistent.** Pair time alone gives 241 → 102, 185 → 64, 275 → 170 s | `raw.py` |
| Only the two S_N2 plans and the CPA ensemble plan declare breaking bonds | **True** | grep of every plan |
| Their faces and frozen atoms do not change | **True** on all four templates, with a prototype of the fix | `face.py` |
| GFN2 saddle: refused → −1; UMA: −1 → −1 | **True** | the architect's probe, re-run |
| V1 = +3.492 relaxed | **True** (3.4915) | `ir.py`, from the M-1 store |
| Overlaps, bond scores, first picks, step counts | **Match** | `ir.py` |
| The release plan binds; both refusals fire; the seven-atom core rule | **True** on all four seeds | `bind_plan` |
| All shipped window gates use a 1.5 margin | **False** (H-1) | `case.yaml` files |
| The fix never turns a readable face into a refusal | **False** (M-2) | `face.py` |
| L1_R peaked at 208 kcal/mol | **218.2** (L-1) | `ir.py` |

**Blast radius:** `python3 .agents/scripts/hyper_ledger.py impact --files <the 9 planned src files>` gives five nodes touched (conformers, core, scheduler, selectivity, species_runner) and 20 reached, nothing unmapped. §6.1 lists three nodes before slice 02. The §9 docstring edit in `core/run_plan_models.py` means slice 01 touches core too.

## Findings

### High

#### H-1 V1 would not gate during the gated run, and the reason for its wider window is wrong

- **The gate is off until TJ confirms the paper's value.** `docs/case-studies/POLICY.md`: "An unconfirmed value is never gated." `casestudy/compare.py` `_judge` then returns `reported / unconfirmed_not_gated`, and `tutorial_runner.comparison_problems` accepts that code. The draft never asks TJ to confirm V1's value.
- **The window is approved too late.** §6.4 says "TJ approves the window at Phase 3", which is after slice 04 has run. So the E2E can exit 0 with V1 at any value. The S_N2 case had its value confirmed (Q-K3, 12-10) before its run.
- **The margin's reason is false.** §6.4: "All the shipped window gates use the 1.5 margin; rev 1's 1.0 was a one-off." The shipped S_N2 gate K2 uses 1.0 (`case.yaml:117`). Ru and CPA use 1.5.
- **Effect:** the window widened from [2.4, 4.6] to [1.9, 5.1] on that reason. Both hold eta's values and the paper's, so no verdict changes, but the wider one catches less. TJ's Q-K2 A approved V1 as a *sign* gate, so a window is new to him either way.
- **Closes it:** TJ answers Q-L3 (window, and confirmation of +4.248) before slice 03 compiles. Slice 04's acceptance requires V1's row to read `pass`, not `unconfirmed_not_gated`. Correct the margin sentence.
- **Rests on:** ADR-0040 (CANON, margin ≥ 1.0), TJ Q-K2, POLICY.md.

### Medium

#### M-1 The exact bound stops being exact if it is computed the way the planning script computed it

- **Evidence:** the draft says "singular values" and allows a 1e-9 Å rounding margin. The script behind its numbers (`pf.py`) takes square roots of the eigenvalues of XᵀX instead. For a flat or linear structure that loses half the digits: the error reaches 1.1e-7 Å, about 100 times the margin. A direct SVD's error is 6e-15 Å.
- **It breaks merges.** I built 4,000 nearly flat 24-atom pairs with a true RMSD 3e-9 Å under the limit. The eigenvalue form skipped **1,442** pairs that eta's pairing merges. The SVD form skipped none (`gram.py`).
- **Size:** it only matters within about 1e-7 Å of the limit, so no stored case is affected. But "can never skip a merge" is the whole argument for the ADR, and the v0.10.5 floor failed three audits on this kind of gap.
- **Closes it:** the slice and the ADR name `numpy.linalg.svd(centred, compute_uv=False)` on the kept atoms and forbid the XᵀX form. Add a nearly flat boundary pair to the property test, with the eigenvalue form as its mutation.
- **Rests on:** ADR-0098, ADR-0106 (CANON).

#### M-2 "The fix never turns a face eta can read now into a refusal" is false

- **Evidence:** §6.2 says this because two other neighbours remain. Two neighbours are not enough: if they lie in a plane with the centre and the forming partner, the volume is 0. Counter-example (`face.py`): a planar centre with two ring-type neighbours, the forming partner in their plane and the breaking partner above it. Today: −1. With the fix: **refused**.
- **Near the plane the sign is noise.** Moving the forming partner by ±0.02 Å gives +1 and −1 with the fix, and −1 both times today. In an ensemble that shows up as a false `face_mismatch`.
- **Could a wrong face pass?** I found no route. Members are still compared with a seed read on the same atoms. The risk is false refusal.
- **Scope:** no shipped plan and no Ir TS is affected. Planar centres with a leaving group are what later metal releases bring.
- **Closes it:** delete the claim, add the planar case as a test that states the outcome, and raise R-6 from "hides a real face change" to include "refuses or flips at a planar centre". The ADR says the same. Keep the rule itself.
- **Rests on:** ADR-0042 (CANON).

#### M-3 The orientation check has the same defect, so user story 3 is only half met

- **Evidence:** `_orientation_volumes` (`ts_ensemble.py:518`) reads a centre's three lowest-index neighbours from the same perceived graph. On the stored GFN2 S_N2 saddle those include both chlorines, the volume is 0.0, and a plan with that carbon in `orientation_centers` would fail `seed:orientation_ambiguous` (`orient.py`).
- **Effect:** a plan that declares orientation centres at the reacting carbon (a chiral S_N2 needs to) is still refused for the reason this slice removes. The S_N2 case declares none. CPA's centres (5, 10) do not touch its breaking pair (0, 1).
- **A caution:** a plain S_N2 carbon is near-planar at the saddle, so leaving the partner out gives a small volume too (7e-8 Å³ at the UMA saddle). The face rule does not carry over.
- **Closes it:** narrow story 3 to the face check, and record the orientation check as a known limit in the ADR and the README backlog. Do not widen the slice.

#### M-4 The release run will not show the L1_R failure the draft describes

- **Evidence:** M-1 searched with a 0.30 first pick and lost the mode after 75 frames (`mode_lost`). The release plan uses the default 0.60, and L1_R's best pick is 0.347, so it stops before step 0 with `no_reaction_mode`. No search happens. §6.4 says so once, then asks the tutorial for "L1_R's result … from M-1 and the E2E" without saying they are two different failures.
- **Two consequences:**
  - §6.5's stop rule "L1_R **does** return a member" can hardly fire at these settings. It is not a live check.
  - §2's "The whole Ir run has been done once through the real pipeline" is too strong. M-1 used other search options, no GFN2 level, and no case files or comparison. The release plan has been bound, not run.
- **Closes it:** pin L1_R's expected reason, `seed:ts_search_failed:no_reaction_mode`, as slice 04's expectation, with anything else as stop-and-report. The tutorial and the page state both results: eta declines to start at its default, and the one search with a looser start failed. Correct §2.

#### M-5 A pass on V1 proves that eta repeats itself on one ligand, and the draft should say only that

- **Evidence:** V1's window comes from eta's own two UMA values for the same two structures. The 0.45 and 0.15 thresholds come from the same three saddles they judge. The two runs agree to 0.001, so on unchanged code none of them can fail.
- **What a pass does show:** the code, model and settings still give these saddles, S below R for L2 by the expected amount. It catches a broken charge path, a wrong saddle or a changed model.
- **What it does not show:** agreement with the paper, or the paper's ligand effect. That effect is the sign reversal between L1 and L2, and it needs V3. §1's outcome, "sees whether it picks the same winner as the paper", holds for one ligand of two.
- **Closes it:** the tutorial, README line and page say "one ligand pair; the L1/L2 reversal is not tested, because one L1 TS was not found". `SOURCES.md` and the plan comment call the thresholds a regression guard, as the S_N2 plan does (ADR-0103 item 5).

#### M-6 L1_R's check values have no measurement behind them

- **Evidence:** ADR-0094 item 2 sets a threshold from the measured overlaps "of that TS", and its consequences ask each family for "its own measured basis". L1_R has no reaction mode: no imaginary mode at the paper's geometry and no converged saddle. Its 0.45 / 0.15 are copied from the other three.
- **Effect:** nothing numerical, because the value is never reached (M-4). But TJ is asked to approve it as if the rule gave it.
- **Closes it:** the Q-L1 row and the plan comment say "L1_R: copied from the other three, not measured, never reached". If L1_R ever gives a member, its value goes back to TJ. Q-L1's recommendation stays A.
- **Rests on:** ADR-0094, ADR-0103 (CANON), TJ Q-T2 C.

### Low

- **L-1 The peak is 218, not 208 kcal/mol.** §1's figure comes from a script that prints every eighth frame. Over all 75 frames the highest is 218.2 above the start; the last is 139.0. Correct it before it reaches the tutorial.
- **L-2 One recording duty in M-1's rule was not met.** The rule says the picked mode's eigenvalue and overlap and the runner-up's "are recorded". The failure record holds none of them, and `M1_VERDICT.md` does not say so. The overlaps (0.347, 0.344) are in the rule itself. The verdict rests on item 1 and stands. Add one line to the basis in `measurements/`.
- **L-3 Slice 02 does not name the tests and record texts that move.** These read the old constant or counts: `test_no_embedding_plan.py` (`undo_prefilter`), `test_dedup_sites_ts.py`, `test_dedup_prefilter.py`, `test_dedup_prefilter_ts.py`. SR-4 makes an unlisted pin move a stop. Also, "compared plus skipped equals today's compared" fails if a skipped pair is one the pairing would have refused; write it with `pairs_refused`.
- **L-4 The slice order hides a wait.** §6.1 says 01 and 03 go ahead without Q-L2, but 04 depends on 02. Say that 02 leaves the release if Q-L2 is unanswered when 03 closes.
- **L-5 The 11,776 MB reservation may not be admitted.** The host rule needs 2,048 MB on top, so 13,824 MB free. M-1's slot had 13,500 MiB. The lead should expect exit 75 and resubmit, or pick another figure.
- **L-6 Two small gaps.** The S_N2 UMA re-run proves nothing on a store that already holds its rows, so require a fresh store. §6.2's call list leaves out `frozen_atoms` at `ts_fallback.py:292`, which also passes no breaking bonds.

## Section analyses

### §1–§2 Goals and confidence Analysis
* **Clarifying Questions:** Does "the whole Ir run" mean M-1's plan or the release plan? They differ (M-4).
* **What-If Scenarios:** A reader takes V1's pass for agreement with the paper (M-5).
* **Points for Improvement:** M-4, M-5, L-1. With H-1 and M-1 closed, 8/10 is fair.

### §3–§5 Scope, stories and TJ's decisions Analysis
* **Clarifying Questions:** Is V1 the sign gate TJ approved (Q-K2 A) or a window? (H-1)
* **What-If Scenarios:** TJ confirms V1's value only at Phase 3, so the recorded run never gated it (H-1).
* **Points for Improvement:** Add Q-L3 to the open questions. Narrow story 3 (M-3). I found no other conflict with §5's decisions or with binding lore.

### §6.1 Slice order Analysis
* **Clarifying Questions:** What happens to 04 if Q-L2 is late? (L-4)
* **What-If Scenarios:** Q-L1 or Q-L3 is late: 03 waits and 04 with it. 01 can still finish.
* **Points for Improvement:** L-4, and core in slice 01's node list.

### §6.2 Face fix Analysis
* **Clarifying Questions:** Which outcome is wanted at a planar centre, a refusal or today's reading? (M-2)
* **What-If Scenarios:** A user's own plan sets both `expected_face` and breaking bonds. The reference atoms change, so the sign can flip and the TS is refused `face_mismatch_pathway`. No shipped plan does this; the CHANGELOG should warn.
* **Points for Improvement:** M-2, M-3, L-6.

### §6.3 Pre-filter Analysis
* **Clarifying Questions:** Which routine computes the singular values? (M-1)
* **What-If Scenarios:** A later change swaps in the faster eigenvalue form and every stored replay still passes (M-1).
* **Points for Improvement:** M-1, L-3. **Is it worth an ADR?** Yes, narrowly. Dropping the filter needs a lore change too, so the paperwork is equal. The saving is 2 to 4 % of a job, but pairs grow with the square of the ensemble. Tightening the old mass-weighted bound, TJ's other idea, skips only 0.1 / 17.9 / 0.8 % of sampler pairs (CPA / Ru / NHC), which rules it out.

### §6.4 Ir case Analysis
* **Clarifying Questions:** Who confirms V1's literature value, and when? (H-1)
* **What-If Scenarios:** A later model update moves L2_R's overlaps by 0.011: the two-sided rule breaks while the check still passes. The draft's stop rule covers it.
* **Points for Improvement:** H-1, M-4, M-5, M-6. I checked that the release plan binds, that the sampled and triplet plans are refused, and that the core rule gives the listed seven atoms on all four seeds. The breaking Ir–H is not perceived as a bond at any seed, so slice 01 does not change Ir.

### §6.5 Heavy runs and Phase 3 Analysis
* **Clarifying Questions:** Fresh store for both S_N2 plans? (L-6)
* **What-If Scenarios:** L1_R fails with a third reason. Today's stop list would let it through (M-4).
* **Points for Improvement:** M-4, L-5. The draft is right that the old GFN2 fixture will not go red: only the dump-stability test reads it. TJ's 12-10 condition 4 expected otherwise, so the Phase 3 row should tell him.

### §6.6–§8 Verdict, measurements, constraints and risks Analysis
* **Clarifying Questions:** None.
* **What-If Scenarios:** The E2E passes with V1 `unconfirmed_not_gated` and the record says "V1 inside its window" (H-1).
* **Points for Improvement:** Add three constraints. Do NOT start slice 04 before V1's value and window are confirmed. Do NOT compute the bound from XᵀX. Do NOT describe V1 as testing the ligand effect.

### §9–§12 Backlog, rev 1 findings, metrics and lore Analysis
* **Clarifying Questions:** None.
* **What-If Scenarios:** None beyond those above.
* **Points for Improvement:** Of §10's 16 answers, 15 hold. **M-7 "Fixed" is partial:** M-1 ran the real TS path, but not the release plan (M-4). H-3's correction is right: the highest competing overlaps are 0.385 to 0.406, and rev 1's 0.030 was the next mode only. The first ADR should carry M-2 and M-3; the second, M-1.

**Next:** resolve triages this with `/hyper-resolve`.
