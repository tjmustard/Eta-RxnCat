---
intent: 'eta v0.10.6: the Ir case study (Faiges 2021, four +1 migratory-insertion TSs, one UMA gate on the Ir/L2 pair), plus two promised fixes: the face check that refused the correct GFN2 S_N2 saddle, and a dedup pre-filter that skips pairs and stays a proof.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0014, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0042, ADR-0044, ADR-0047, ADR-0050, ADR-0094, ADR-0097, ADR-0098, ADR-0102, ADR-0103, ADR-0106]
---

# SuperPRD: eta v0.10.6 — the Ir case (Faiges 2021), the face-check fix and the dedup pre-filter

Draft rev 2, architect, 2026-12-12. It replaces rev 1 of 2026-12-04 (sha256 `874e4afc…`), which planned the Ir
case as v0.10.5. Base: `18a65a4`. Code facts were read there; where the code differs, the code wins and the
difference is a finding.

`<planning>` is the planning folder `drafts/v0.10.6-ir/`. It holds `M1_RULE.md`, `M1_VERDICT.md`,
`M1_RECORD.json`, `IR_GE_VALUES.md` and `PREFILTER_MEASURE.md`.

## 1. Introduction and goals

**The outcome.** A user runs eta on a published enantio-determining Ir step and sees whether it picks the same
winner as the paper. Two defects TJ has already ruled on are closed in the same release.

1. **Ir case.** Four cationic (+1), closed-shell, 128-atom TSs from Faiges 2021, with a tutorial, an E2E that runs
   the tutorial, and a review page. One gate: V1, the Ir/L2 pair.
2. **Face check (TJ G: A, 12-10, committed).** `seed:face_undetermined` refuses the correct GFN2 S_N2 saddle.
   Fix it, then run the GFN2 barrier again (report-only).
3. **Dedup pre-filter (TJ B, 12-11).** The shipped one skips 0 pairs on every case. Replace it with a bound that
   skips pairs and is still a proof, or drop it (question Q-L2).

### The L1_R measurement TJ asked for has run, and it failed

TJ, Q-K4: "Measure, then decide (Rec)". The pass rule was written first (`M1_RULE.md`, sha256 `3275339e…`). One
search ran on 2026-12-12 at 14:34Z, on UMA, through eta's real pipeline at `18a65a4`.

- **L1_R: no TS.** Result `seed:ts_search_failed:mode_lost` after 75 recorded frames. The search followed a stiff
  mode up to about 139 kcal/mol above its start (208 at the highest sampled frame) and lost it. Rule item 1 fails,
  so the rule fails. The verdict was written before any energy was read.
- **What it means.** By TJ's rule, V2 and V3 are report-only, L1_R's failure is shown as a finding, and V1 is the
  only gate. It does not prove that UMA has no such saddle: one search from one start failed. It is not re-run.
- **The other three TSs converged** in 12 to 18 steps and passed every check.

## 2. Confidence mandate

**Confidence: 8/10.** The whole Ir run has been done once through the real pipeline, so the main unknowns are
gone. What keeps it from 9:

1. **The Ir check value fits narrowly** (R-1). L2_R's allowed range is 0.436 to 0.460.
2. **The GFN2 S_N2 result is predicted, not run** (R-2). The face fix was tested on the stored saddle only.
3. **The pre-filter changes a CANON decision** (R-3), so it needs TJ's answer and a new ADR.

## 3. Scope

### In

- The case directory, plan, tutorial, E2E and review page for four Ir TSs.
- The face-check fix, and a new run of the S_N2 case.
- The pre-filter change, by TJ's answer to Q-L2.
- Cheap fixes in files these slices already open (§9).

### Out

- Any second search for L1_R, or another R-leading Ir/L1 TS in its place.
- Any minimum, ΔG‡ or Boltzmann ee for Ir. Four TSs out of 30 per ligand cannot give an ee.
- A separate GFN2 TS-search plan for Ir. It would gate nothing, and the 12-03 GFN2 search from L2_S slid back to
  the reactant. The UMA plan adds a GFN2/ALPB(CH₂Cl₂) single point instead, as the Ru case does. This drops a
  part of rev 1.
- Rh (v0.10.10, TJ Q-K5 B), the labile metal-bond declaration (v0.10.7), and the single-atom optimiser skip.

## 4. User stories

1. As a computational chemist, I run the Ir tutorial from a source checkout and get eta's ΔΔE‡ beside the paper's,
   with the difference shown.
2. As a reader, I see that one of the four TSs was not found on UMA, with its reason, not a missing row with no
   explanation.
3. As a user of a form/break TS, I am not refused because the leaving atom still sits inside the bond cutoff.
4. As a user of conformer ensembles, I get the same merges in less time, or the same code with one unused filter
   removed.
5. As TJ, I confirm or reject every TS on one page.

**Actors.** Nothing new: a local user, TJ for Phase 3 and lore, and the rig's seats. No network service, no
credential, no new permission.

## 5. TJ decisions that bind

| Id | Text | Effect here |
|---|---|---|
| Q-K1 A | Ir, TS-only, 4 TSs, seeds-only, +1 | §6.4 |
| Q-K2 A | V1 and V3 sign gates | V1 stays; V3 falls under Q-K4 |
| Q-K4 | "Measure, then decide (Rec)" | Measured: failed. V1 is the only gate |
| Q-K5 B | Rh is its own release | Out |
| Q-K6 | "Ir + all Ir–H + C=C (Rec)" | The seven-atom core, as a written rule; the three-atom fraction is shown beside it |
| Q-T2 C | "Per-TS (Ru rule)" | TJ approves Ir's values before the compile (Q-L1) |
| 12-10, G: A | The face fix is a committed v0.10.6 item; re-run the GFN2 barrier | Slices 01 and 04 |
| 12-11 | "B: approve + revisit item (Rec)" | Slice 02: drop the pre-filter or tighten it; a tighter one stays a proof |
| Standing | One release per case. Cite every paper, verified DOIs only. Citations move from Planned to Built with the item. Phase 3 on a page, one confirm/reject line per TS. Licence before code or data | §7 |

### Open questions for TJ (sent to the advisor; one row each)

| Id | Question | Options | Recommended | Blocks |
|---|---|---|---|---|
| **Q-L1** | Ir's TS check values | **A:** overlap 0.45 and bond score 0.15 on all four TSs. **B:** overlap 0.445 / 0.448 / 0.460 per TS, score 0.15. **C:** no two-bond check; the default C–H overlap of 0.50 | **A** | The compile of slice 03 |
| **Q-L2** | The pre-filter | **A:** replace it with the exact RMSD bound. **B:** drop it. **C:** leave it | **A** | The compile of slice 02 only |

## 6. Technical specifications

### 6.1 Slice order: one release, five slices

| # | Slice | Heavy | Depends on | Nodes |
|---|---|---|---|---|
| 01 | face-breaking-partner | no | — | conformers, selectivity, scheduler |
| 02 | dedup-exact-bound | replay only | 01 (same package) | conformers, core (docstring and one field) |
| 03 | ir-case-data-tutorial | no | 01 | none in `src/` |
| 04 | e2e-phase3 (Ir, and the S_N2 case again) | **yes** | 01, 02, 03 | none in `src/` |
| 05 | verdict | no | 04 + TJ's Phase 3 | version and docs |

**Why the face fix is in this release and first.** TJ committed it to v0.10.6. It changes the code Ir's E2E runs,
so it must land before the heavy slice. It is about ten lines with a seconds-long re-measure. A separate release
would add a second Phase 3 and a second publish for one report-only number.

**Why the pre-filter is its own slice.** It is the only part that waits on Q-L2. If TJ has not answered, 01 and 03
go ahead. If TJ picks C, 02 is dropped.

**Measured blast radius** (`python3 .agents/scripts/hyper_ledger.py impact`, 22 nodes, delta mode): the planned
`src/` files map to `eta_rxncat_conformers`, `eta_rxncat_selectivity` and `eta_rxncat_scheduler`. They reach
casestudy, cli, integration, openconf_sampler, reporting, review and species_runner. Nothing is unmapped.
Touching `core/selectivity_models.py` in slice 02 also touches `eta_rxncat_core`, which reaches 20 nodes.

### 6.2 Slice 01: leave a declared breaking partner out of the face check

**The defect.** At the GFN2 saddle both C–Cl are 2.211 Å, under the 2.23 Å bond cutoff, so the leaving Cl is
perceived as bonded to C. `forming_bond_configuration` (`conformers/ts_sampler.py:193`) takes the two
lowest-index neighbours as its reference atoms. The leaving Cl is one of them. Cl, C and Cl are in a line, so the
volume is 0 and the saddle is refused.

**The fix.**
- `forming_bond_configuration` and `frozen_atoms` take the template's declared `breaking_bonds`. The shared helper
  `_others` (`:186`) leaves out a declared breaking partner **when at least two other neighbours remain**.
  Otherwise the partner stays, as today, so the fix never turns a face eta can read now into a refusal.
- Pass it at every face call: `ts_sampler.py:699, 808`, `ts_ensemble.py:904, 1187` and `refine.py:752`. A grafted
  fallback template (`ts_fallback.py:444`) carries no breaking bonds and passes none.
- `frozen_atoms` follows the same rule, because it freezes the atoms the face reads (`run_plan.py:577`).

**Proof so far** (offline, on the stored saddles with the shipped perceiver):

| Saddle | C–Cl | Today | With the fix |
|---|---|---|---|
| GFN2 | 2.2111 Å | refused (volume 0) | face −1 |
| UMA | 2.3204 Å | face −1 | face −1 |

**What must not change.** Only the two S_N2 plans and the CPA ensemble plan declare breaking bonds. CPA's breaking
pair (0, 1) shares no atom with its forming pair (5, 10), so its faces, frozen atoms and keys stay as they are.
Every stage key of every shipped plan is unchanged.

**Acceptance.**
- `test_a_breaking_partner_inside_the_cutoff_is_no_face_reference`: a three-H carbon with both halogens perceived
  gives the same face as with one perceived. It fails on today's code.
- `test_a_breaking_partner_stays_when_fewer_than_two_others_remain`.
- `test_shipped_plans_keep_their_frozen_atoms_and_keys`.
- A fake-engine run of the GFN2 plan's seed path on the stored saddle returns a member.
- Mutation: dropping the breaking bonds at each call site turns a test red.

### 6.3 Slice 02: an exact bound in place of the moments test (if Q-L2 is A)

**The bound.** Let σ_k be the three singular values of a structure's centred coordinates (the pairing's own
atoms, each with unit mass). For any atom pairing and any rotation,

> RMSD ≥ √( Σ_k (σ_k^a − σ_k^b)² / N )

This is Mirsky's inequality (Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI
[`10.1093/qmath/11.1.50`](https://doi.org/10.1093/qmath/11.1.50), resolved at Crossref 2026-12-12). The pairing
merges only when its RMSD is inside the site's limit. If the bound is already over the limit, no pairing can
merge the two, and the skip is safe for every structure.

**Why it beats the shipped test.** The shipped one compares mass-weighted moments to a measured 6.1 % and needs
a worst-case floor to be safe. That floor is so high that it never fires. This one tests the quantity the merge
rule uses, with no masses, no tolerance and no floor.

**Measured** (the v0.10.4 stores, replayed offline at `18a65a4`; every pair was also paired in full):

| Case | Sampler pairs | Skipped | Wrong skips | Replay time, today → projected | Share of the job, today → projected |
|---|---|---|---|---|---|
| CPA | 17,767 | 57.8 % | 0 | 249 → 110 s | 7.3 → 3.2 % |
| Ru | 21,515 | 52.9 % | 0 | 196 → 76 s | 2.5 → 1.0 % |
| NHC | 32,539 | 38.3 % | 0 | 285 → 181 s | 4.5 → 2.8 % |

- Over all 72,139 pairs (sampler, TS-ensemble and species), the bound never exceeded the pairing's own RMSD. The
  largest bound on any merged pair was 0.070 Å, against the 0.125 Å limit.
- **The gain is real but small:** about 2 minutes per ensemble case, on jobs of 57 to 130 minutes. The stronger
  reason is simpler code: one formula with a proof replaces a tolerance, a floor and a filter that never fires.
- The times are projected from per-pair times, not measured with the filter in place. The builder measures them.
- Not covered: NHC's R2 species dedup, whose stored inputs do not map to the record (a known gap in v0.10.5's replay
  too). The proof does not depend on the replay.

**The change.**
- `EnsemblePairing._skips` computes the bound and skips when it exceeds `rmsd_max` by more than 1e-9 Å, a margin
  for rounding only. Remove `PREFILTER_MOMENT_TOLERANCE_REL`, `prefilter_moment_floor`, `principal_moments` and
  `moment_difference`; only the filter and its tests use them.
- It stays on at the same five merge sites and off for `rmsd_to_seed` and both mirror checks. Energy is never
  read (ADR-0044, ADR-0097).
- `DedupPairingRecord.pairs_prefiltered` starts to be written. Pairs compared plus pairs skipped equals today's
  pairs compared. `prefilter_moment_tolerance_rel` stays in the model, so any user's old record still loads, and
  is never written again. No shipped fixture has either field.
- `DEDUP_RULE` stays 2: no merge changes, so no key changes.

**Acceptance.**
- Replay all three cases before and after: merges, distinct starts and the searched set are byte-identical.
- A property test: random rotations, permutations and noise on at least five structure types, including a linear
  one, a planar one and a four-atom one. The bound never exceeds the pairing's RMSD.
- The audit's earlier counter-examples (merged copies that fix round 1's floor would have skipped) are in the test.
- Shares are reported as measured, never tuned.

**If Q-L2 is B:** delete the filter, its constants, its floor and its tests. Keep both record fields for reading.

### 6.4 Slice 03: the Ir case data and tutorial

**Source.** Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. *Organometallics* **2021**,
*40*, 3424–3435, DOI [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450). **Licence:
CC BY 4.0**, first checked 2026-12-04 and re-read 2026-12-12 at Crossref and OpenAlex. The duties are attribution, the
licence link and a note of changes. They go in `SOURCES.md` and a licence-inventory row.

**The step.** In a cationic Ir(III) dihydride η²-dihydrogen complex, one hydride moves onto an olefin carbon.
The paper calls this step both rate- and enantio-determining.

| Id | Paper's name | Product | Forming C–H | Breaking Ir–H | Receiving carbon | Core (seven atoms) |
|---|---|---|---|---|---|---|
| L2_S | TSL2/re+ | S | 95–51 | 48–51 | more substituted | 48, 49, 50, 51, 90, 95, 96 |
| L2_R | TSL2/si− | R | 95–51 | 48–51 | less substituted | 48, 49, 50, 51, 90, 95, 96 |
| L1_S | TSL1/re− | S | 96–97 | 92–97 | less substituted | 92, 93, 94, 95, 96, 97, 98 |
| L1_R | TSL1/si+ | R | 96–97 | 92–97 | more substituted | 92, 93, 94, 95, 96, 97, 126 |

All indices are 0-based, in the SI's order. Each TS has 128 atoms (C56H65IrO4PS).

**The core rule, as written in `SOURCES.md`:** Ir + the forming-bond H + every H perceived as bonded to Ir + the
receiving carbon + its Ir-bonded carbon neighbour. It is computed for each seed and never copied between TSs.

**The compared values** (kcal/mol, electronic energy, R minus S):

| Id | What | Paper | eta on UMA: SI geometry / relaxed | Use |
|---|---|---|---|---|
| **V1** | ΔΔE‡, Ir/L2 | +4.248 | +3.567 / +3.492 | **The gate:** window [1.9, 5.1], margin 1.5 |
| V2 | ΔΔE‡, Ir/L1 | −1.226 | −1.399 / no L1_R | report-only |
| V3 | V1 − V2 | +5.474 | +4.966 / no L1_R | report-only |

- **V1's window** is [min − 1.5, max + 1.5] of the two UMA values, rounded outward. All the shipped window gates use
  the 1.5 margin; rev 1's 1.0 was a one-off. The window is above zero, so it also tests the sign. Today's run gave
  3.4915, which reproduces the 12-02 value. TJ approves the window at Phase 3.
- The window tests UMA's reproducibility, not agreement with the paper. The difference is always shown.
- V2 and V3 rows read `missing`. An ungated missing row does not fail the E2E (`tutorial_runner`'s
  `comparison_problems` checks only gated rows), and `run` and `summary` exit 0 with a failed TS (checked on
  today's run).
- The printed ΔΔG‡ and ee values are display rows, and each names its zero TS. Every ΔG cites Grimme 2012.

**The plan** (`tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/plans/uma.plan.yaml`; schema 1, family
`rh_ir`). This shape binds at `18a65a4`.
- UMA P-RFO at eta's **default** options. M-1's loose ones (first pick 0.30, 300 steps) are not used. The three
  good TSs pick at 0.698 to 0.734 against the default 0.60 and finish in at most 18 of 100 steps. L1_R then stops
  at step 0 (its best pick is 0.347) and not after a long walk uphill.
- A report-only GFN2 single point with ALPB(CH₂Cl₂) on each TS.
- Each template declares its breaking bond and Q-L1's values. `species: []`, seeds only, `topology_policy: report`.

**The tutorial** (`docs/tutorials/ir-ps-hydrogenation-faiges2021.md`) says, beyond the usual sections:
- why the charge is +1, and why no ee is predicted;
- that "+" and "−" mean the more and less substituted carbon, so V1 compares the insertion carbon as well as the face;
- that eta perceives the η²-H₂ as two Ir–H bonds and never as H–H, so the H–H distance is the thing to read;
- that the seven-atom energy check cannot tell this motion from an H₂ rotation, so identity rests on the two-bond
  check;
- L1_R's result, in plain words, from M-1 and the E2E.

**Acceptance.**
- `case check` exits 0.
- `test_ir_case.py` pins: the plan's values; the core rule recomputed from `perceive_bonds` for each seed; V1's
  window recomputed from the committed basis; and the two refusals on the real plan, sampled →
  `charged_ts_sampling_not_supported_v0105:L2_S` and triplet → `open_shell_run_not_supported_v0105:L2_S`.
- An offline run of the tutorial with fake engines, where L1_R fails, exits 0 and has every row.
- The new plan file is pinned in the dump-stability tests.
- `measurements/` holds the basis, with M-1's record and rule named as "run once, failed".

### 6.5 Slice 04: the heavy runs and one Phase 3 page

1. **Ir tutorial E2E** on UMA. M-1 took 10 min 10 s, about half of it on L1_R and loading the model.
   Expect 6 to 7 minutes.
2. **The S_N2 case again, both plans** (seconds each). The GFN2 plan is the re-run TJ asked for. The UMA plan shows
   the fix left it alone: it must reproduce 14.202 kcal/mol and −439.2 cm⁻¹.

**Stop and report to the lead** if any of these happens. Never re-tune, never re-run for a better number.
- L2_S, L2_R or L1_S has no member, or V1 leaves its window.
- A signed overlap or a bond score under its approved value (0.45 and 0.15 if Q-L1 is A), or any other real mode
  less than 0.03 below the approved overlap.
- L1_R **does** return a member. That contradicts M-1 and needs TJ.
- Drift of a TS from its own SI geometry: RMSD over 0.25 Å, or over 0.15 Å on C–H, Ir–H or the η²-H₂ H–H.
- The S_N2 GFN2 TS is refused again, or the UMA plan moves.

**Drift, from M-1 (all inside the limits):**

| TS | RMSD | C–H, SI → eta | Ir–H, SI → eta | H–H, SI → eta |
|---|---|---|---|---|
| L2_S | 0.116 | 1.358 → 1.396 | 1.688 → 1.679 | 0.930 → 0.988 |
| L2_R | 0.126 | 1.385 → 1.378 | 1.681 → 1.687 | 0.889 → 0.958 |
| L1_S | 0.091 | 1.413 → 1.435 | 1.674 → 1.668 | 0.875 → 0.926 |

**The page** (the advisor builds it) has one confirm/reject line for each of the four Ir TSs and the S_N2 GFN2
and UMA TSs. L1_R's line shows its failure. Each Ir row shows both bond scores, the overlap with its range, both
energy fractions (seven-atom and three-atom), the drift, and the imaginary frequency.

**The old GFN2 fixture.** TJ's note expected the promoted v0.10.5 fixture to fail once the fix lands. At `18a65a4`
the only test that reads it is the dump-stability test, which checks that the file re-serialises byte for byte. So
it will not go red. It stays as the record of what v0.10.5 did, and the new result goes to Phase 3 as a v0.10.6
candidate. The outcome TJ wanted, a fresh review, is the same.

### 6.6 Slice 05: the verdict

Record, version 0.10.6, CHANGELOG, README and tutorials.
- README: Ir moves from Planned to Built with **Faiges 2021 only**. Borràs 2015 was considered and not used, and
  the line says so. The face fix and the pre-filter leave the backlog.
- `docs/tutorials/charged-sn2.md` lines 221 to 227 and the README's S_N2 text stop describing the defect and give
  the new GFN2 number. It is report-only: the prototype's 10.60 is 0.01 below 10.61, the bottom of the **UMA**
  window, which does not apply to GFN2.
- No push until every ADR this release amends is approved by TJ.

### 6.7 Measurements: done and still needed

| Id | What | Who | State | What would change the plan |
|---|---|---|---|---|
| M-0 | Ir binds at +1; the refusals fire | architect | **Done, passes** (both M-1's plan and §6.4's) | — |
| M-1 | One L1_R search on UMA | architect | **Done, failed** | It already did: V1 is the only gate |
| M-2 | UMA memory and time | architect | **Done:** 5,283 MiB peak for the process; 10 min 10 s | A peak above the reservation in slice 04 is stop-and-report |
| M-3 | GFN2/ALPB single points at +1 | 12-03 records | Done at the SI geometries, all four | — |
| M-4 | The bound's skip rate | architect | **Done:** 38 to 58 % of sampler pairs, no wrong skip | A wrong skip would have ended option A |
| M-5 | S_N2 GFN2 through the fixed code | builder, slice 04 | Needed | A refusal means the fix is wrong: back to slice 01 |

**Memory reservation.** The process peaked at 5,283 MiB, but the host line recorded 10,554 MiB and marked the job
over budget. That is almost exactly twice the process peak, which fits a short-lived fork being counted twice; I
did not prove it. Under the v0.10.5 rule, max(7168, measured + 1 GiB), the process needs 7,168 MB. The line judges
by its own figure, so I recommend `--ram-mb 11776` for slice 04. The lead decides.

## 7. Negative constraints

- Do NOT re-run M-1 or search for L1_R again with other options, starts or thresholds.
- Do NOT gate V2, V3, any GFN2 value, any ee or any ΔG.
- Do NOT change a threshold or a window after seeing an E2E result.
- Do NOT call V1 "enantioselectivity". It is "ΔΔE‡ between the paper's named TS pair".
- Do NOT write Q-L1's values into a plan before TJ answers.
- Do NOT let the pre-filter change a merge, or read an energy.
- Do NOT commit a PDF, SI prose, or a PDF or SI file name. Do NOT add a dependency.
- Do NOT promote a fixture, approve lore, push or tag. Do NOT read `spec/archive/` or `tests/candidate_outputs/`.
- Carry the v0.10.5 mission's standing rules SR-1 to SR-8 forward, with the reservation above.

## 8. Risks

| Id | Risk | Likelihood | Plan |
|---|---|---|---|
| R-1 | A re-run shifts L2_R's overlaps and breaks the two-sided rule (slack 0.014 and 0.010) | Low: M-1 and the 12-02 run agree to 0.001 | Stop and report. The check itself has 0.060 to spare |
| R-2 | The fixed GFN2 S_N2 run is refused for another reason | Low | The saddle's other checks passed in v0.10.5; slice 01's fake-engine run covers the path first |
| R-3 | TJ does not answer Q-L2, or rejects the ADR | Medium | Slice 02 is separable and drops out cleanly |
| R-4 | V1 leaves the window | Very low | Two runs gave 3.492; the window's lower end is 1.6 away |
| R-5 | A reader takes L1_R's failure for a defect in the paper | Medium | The tutorial says one UMA search failed, and that the paper's TS is a B3LYP-D3/PCM one |
| R-6 | The breaking-partner rule hides a real face change | Low | It drops only a declared partner, and only when two references remain |

## 9. The lead's backlog

**In, because the slice already opens the file:**
- 01: `run_plan_models.py:189` and `ts.py:71`, whose docstrings say only the structure identity check reads
  `breaking_bonds`. G-E made that untrue, and this slice adds another reader. Also the stale "PROPOSED" at
  `ts_fallback.py:81`.
- 03: the missing Parthiban 2001 row in the licence inventory, beside the new Ir row.

**Not in this release:** the stale "PROPOSED" at `models.py:38`, `test_charged_v0105.py:3`, the pinned S_N2 plan
comments and `architecture.yml:557`; the slice 06 doc generator; mixed-halogen CX₄; the 4-bond pin and its
docstring; the unreachable `except DedupCappedError`; the `run_species` and `max_automorphisms` docstrings; the
perceiver docstring at `mapping/report.py:22` (an H can take two bonds near a metal); A6; O2.

## 10. Rev 1's red-team findings

| Finding | Status | Why |
|---|---|---|
| H-1 the bond-share measure had no definition | **Obsolete** | ADR-0103 defines the per-bond score, and Q-T2 C sets it per TS. Ir: 0.208 to 0.595 |
| H-2 M-1 needed a pass rule first | **Fixed** | `M1_RULE.md`, then the run, then the verdict |
| H-3 the signed check moves Ir's margins | **Fixed, with a correction** | Opted in at 0.45. The report put the other modes at 0.030 or less; that was the next mode only. The real highest is **0.385 to 0.406**, so the allowed range is narrow. The amendments it waited on are CANON (ADR-0094, ADR-0103) |
| M-1 the breaking Ir–H is not perceived as a bond | **Obsolete** | The shipped check judges motion, not perception. All three TSs passed it today |
| M-2 the core rule, read literally, misses the moving H | **Fixed** | §6.4's wording |
| M-3 search options belong to the level | **Fixed** | Defaults for all four |
| M-4 the memory figure is not a cap | **Fixed** | Measured on the real pipeline; §6.7 |
| M-5 the pairs also differ in insertion carbon | **Fixed** | §6.4's table and tutorial |
| M-6 two drift checks could not fail | **Fixed** | Distances against each TS's own SI geometry, §6.5 |
| M-7 the real TS path never ran on Ir | **Fixed** | M-1 ran it end to end |
| L-1 "sign plus a window" is not a gate | **Fixed** | One window gate |
| L-2 name each table's zero TS | **Fixed** | §6.4 |
| L-3 the perceiver's docstring | **Open, lead backlog** | §9 |
| L-4 copy the host rule | **Fixed** | SR-2 is carried forward, §7 |
| L-5 Rh wording | **Fixed** | Rh is v0.10.10 |
| L-6 prove the charge refusals on the Ir plan | **Fixed** | Done in M-0, pinned in slice 03 |

## 11. Success metrics

1. The Ir tutorial runs verbatim in the E2E and exits 0. V1 is inside its approved window.
2. L2_S, L2_R and L1_S each give one confirmed TS. L1_R gives a visible, explained failure.
3. The S_N2 GFN2 plan gives a barrier, and its UMA plan still gives 14.202 kcal/mol.
4. Every shipped plan keeps its stage keys, and every replayed merge is byte-identical.
5. If Q-L2 is A: the replay skips pairs on all three cases, with no wrong skip.
6. TJ has confirmed or rejected every TS on the page before anything is promoted.

## 12. Proposed lore

For TJ to approve; no seat approves it. Numbers are given when resolve writes them.

1. **ADR, amends ADR-0042.** A template's declared breaking partner is not a face reference when at least two
   other neighbours remain. Frozen atoms follow the same rule. *Why:* a leaving atom inside the bond cutoff is
   collinear with the forming bond and refuses a correct saddle.
2. **ADR, supersedes ADR-0106 and amends ADR-0098 decisions 4 and 7** (only if Q-L2 is A). The pre-filter is the
   exact RMSD lower bound from the singular values. It needs no tolerance and can never skip a merge. If B: an
   ADR that retires ADR-0106.
3. **Field note.** Near a metal, eta perceives η²-H₂ as two M–H bonds and never as H–H. Judge it by the H–H
   distance. (Compression to 0.70 Å did not change it; red team, 12-04.)
4. **Field note.** The next mode's overlap is not the highest competing overlap. Ir's next mode is at 0.030 or
   less, but another real mode reaches 0.41. Read `max_non_reaction_signed_overlap`.

**Binding lore this draft obeys:** ADR-0003, 0014, 0019, 0027, 0035, 0036, 0040, 0042, 0044, 0047, 0050, 0094, 0097,
0098, 0102, 0103 and 0106 (until the one above replaces it). ADR-0077, 0086, 0089 and 0090 are PROPOSED, so they
are context.
