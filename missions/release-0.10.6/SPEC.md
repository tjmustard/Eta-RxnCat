---
id: OPR.0.10.6
mission: release-0.10.6
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope mission create)"
created: "2026-12-13"
intent: "eta v0.10.6: the Ir case study (Faiges 2021, four +1 migratory-insertion TSs, one UMA gate on the Ir/L2 pair), plus two promised fixes: the face check that refused the correct GFN2 S_N2 saddle, and a dedup pre-filter that skips pairs and stays a proof."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0014, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0042, ADR-0044, ADR-0047, ADR-0050, ADR-0077, ADR-0086, ADR-0090, ADR-0094, ADR-0095, ADR-0097, ADR-0098, ADR-0099, ADR-0102, ADR-0103, ADR-0106, ADR-0107, ADR-0108, ADR-0109, ADR-0110, ADR-0111]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.6 — the Ir case (Faiges 2021), the face-check fix and the dedup pre-filter

## Intent

eta v0.10.6 does three things:
- It ships the Ir case study: four cationic (+1), closed-shell, 128-atom migratory-insertion TSs from Faiges 2021,
  with a tutorial, an E2E that runs it, and a review page. All four run in the shipped plan. V1, the Ir/L2 pair, is the only
  energy gate. The fourth TS, L1_R, starts from the paper's geometry with one hydrogen moved by a fixed rule, and is checked at 0.40
  (below).
- It fixes the TS face check, which refused the correct GFN2 S_N2 saddle, and runs the GFN2 barrier again
  (report-only).
- It replaces the dedup pre-filter, which skips no pair today, with an exact RMSD bound that is a proof.

It also changes one rule (ADR-0110), a mode with a positive frequency no longer limits a TS's check values, and one number (ADR-0111):
the forming C–H window starts at 1.15 Å.

**The Ir structures don't ship (TJ, 12-13).** The numbers, the records and the tutorial do. A user supplies the paper's SI (slice 07).

**L1_R's start is settled (TJ, 12-13).** The first start was eta's own, so it can't be shipped or downloaded. The new one is made from the
paper's geometry by a rule, and it passed on UMA on the first try (T-19).

**Old shas.** The unpushed history was rewritten on 12-14. Look up a sha from before that in `docs/history-rewrite-2026-12-14.md`.

Compiled by resolve on 2026-12-12 local time (12-13 UTC, the clock of the lead rulings cited below) from:
- `spec/active/Draft_PRD.md` rev 2 (sha256 `7d2cbb97c9206a39b6c4a7a03ebeec3cce46e6805f511cf636d29ba4a9453c67`);
- `spec/active/RedTeam_Report.md` (sha256 `a7b88dcc999a6c9dde580bf46c0f6d7357943e615e9088bc3bd40ab1a2a72fe2`;
  0 blockers, 1 high, 6 medium, 6 low).

Base: `18a65a4`. Code facts were read there. If a builder finds the code differs, the code wins and the difference
is a finding.

**Compiled in three sessions (R17).**
- Session 1: this spec and slice 01.
- Session 2 (12-13): slice 02, TJ's answers below, and L1_R's outcome written as open.
- Session 3 (12-13): slices 03 to 05, by a fresh resolve session, after L1_R's second attempt passed and TJ answered
  Q-L6.
- Text replan (12-13), after slice 03's audit failed on three statements about the paper (T-12). No value, gate, plan
  or window changed.
- Plan B (12-13), after TJ moved the 12-08 rule into v0.10.6: ADR-0110, the new slice 06, and slices 04 and 05 revised (T-13 to T-18).
  The red team reviewed the draft first (0 blockers, 1 high, 6 medium, 8 low) and recomputed every number. V1 and its window didn't
  change.
- External SI (12-13), after TJ's three answers on the Ir structures, the C–H window and Ru: slices 07 and 08, and ADR-0111 (T-19 to T-23).
  The red team reviewed the draft first (0 blockers, 3 high, 6 medium, 6 low). No check value changed.
- L1_R's start (12-14 UTC), after slices 07 and 08 were audited, the history was rewritten, and TJ's rule-made start passed: slices 06, 04
  and 05, ADR-0110 and this spec. No check value, window or gate changed.
- The graft's alignment RMSD (12-14), after the release: slice 09, a test-only fix that TJ ordered because GitHub's tests fail on some of its
  machines (T-25). No architect or red-team stage. No product code, plan, digest or result changed, and the tag `v0.10.6` doesn't move.
- The Paton 2011 structures (12-14), after the release: slice 10 takes them out of the current version, because no licence was found for their
  source (T-26). No architect or red-team stage. No `src/` file, plan, digest or result changes, and no tag moves.

### TJ decisions (binding). Cite by date, never by queue id.

| Id | Text | Effect |
|---|---|---|
| Q-K1 A | Ir, TS-only, 4 TSs, seeds-only, +1 | The case's shape |
| Q-K2 A | V1 and V3 as sign gates | V1 stays a gate, with Q-L3's window. V3 is report-only (Q-L6) |
| Q-K4 | "Measure, then decide (Rec)" | Measured twice (12-12 failed, 12-13 passed), then decided by Q-L6: V1 gates, V2 and V3 are report-only |
| L1_R (12-13) | "Try L1_R properly" | One more measured attempt, with its pass rule written first and nothing tuned after. It ran on 12-13 and passed. The attempt is spent |
| Q-L1 (12-13) | "A: 0.45 / 0.15 all (Rec)" | Signed overlap 0.45 and bond score 0.15 for L2_S, L2_R and L1_S. L1_R has none (Q-L6) |
| Q-L2 (12-13) | "A: replace it (Rec)" | Slice 02 and ADR-0108: the exact RMSD bound, by direct SVD |
| Q-L3 (12-13) | "A: 2.4 to 4.6 (Rec)" and "Confirm +4.248" | V1 gates on [2.4, 4.6] kcal/mol, and +4.248 is confirmed. It is our subtraction of two SI electronic energies, not the selectivity the paper reports (0.9) |
| Q-L4 (12-13) | "A: accept both (Rec)" | R-7 and R-8 stay as known limits, in ADR-0107 and the README backlog (slice 05) |
| Q-L5 (12-13) | "A: one-imag only (Rec)" | **Superseded by ADR-0110 (plan B).** ADR-0109: ADR-0094's "at least 0.03 above" limit counts only geometries with exactly one imaginary mode. L1_R's 0.538 at the paper's geometry, and L1_S's 0.399, go in their records with the reason they aren't counted (slice 03). Answered before L1_R's second attempt ran |
| Q-L6 (12-13) | A: report L1_R, don't gate on it | **Replaced the same day by plan B,** except that V1 stays the only energy gate |
| Plan B (12-13) | "B: 12-08 rule into v0.10.6" | ADR-0110: a mode with a positive frequency no longer limits a check value. Only this part of the 12-08 rule enters v0.10.6; leaving out the rest is the lead's ruling |
| ADR-0109 (12-13) | "Approve it (Rec)" | ADR-0110 then supersedes it |
| L1_R's check (12-13) | "A: yes to both (Rec)" | L1_R is a checked TS at 0.40 / 0.15, as an exception to ADR-0040. Asked with eta's own start; the start changed later that day, below |
| Scan points (12-13) | "A: no, 0.40 stands (Rec)" | Asked again with the numbers shown: points of a restrained scan don't count for a value. L2_S keeps 0.45 |
| L1_S (12-13) | "A: yes, both L1 TSs (Rec)" | The ADR-0040 exception names L1_S too: its paper geometry has two imaginary modes on UMA |
| +4.248 (12-13) | "A: keep, label derived (Rec)" | V1's value and window stay. The release notes say that we first called it the paper's value, and that it isn't |
| On the modes (12-13) | "All 4 Ir TSs look great. Even L1_R" | TJ's visual verdict on the four TSs' modes, seen on a page. It goes in L1_R's record and in the release notes. It is not Phase 3: slice 04's fresh TSs still get their own confirm/reject lines |
| On timing (12-13) | "Ship, metric next (Rec)" | **Partly replaced by plan B:** the 12-08 rule's first part is in v0.10.6. v0.10.6 ships now. A study of a better acceptance metric runs separately, for v0.10.7. Nothing from it enters this release |
| Ir structures (12-13) | "A: keep them out (Rec)" | Slice 07. No Ir structure, nor anything that can rebuild one, stays in the repository or in this branch's history. Users supply the SI |
| Window (12-13) | "B: window starts at 1.15 Å" | Slice 08 and ADR-0111, for every forming C–H bond. TJ chose this over an exception for L1_R |
| Ru's licence (12-13) | "C: leave, don't ask" | The Ru structures stay public. `SOURCES.md` and the inventory state both records. Nobody contacts ACS |
| L1_R's start (12-13) | "A: rule-moved H, 1-2 tries (Rec)" | The paper's geometry with H97 moved to C–H 1.40 Å. It passed on the first try (12-14, 00:53Z). The second start was not run, and the search is over |
| Lore (12-14) | Ten ADRs approved | Among them 0107, 0108 and 0109 of this release, and ADR-0077, which confirms the C–N and C–O windows, [1.55, 2.55] Å. ADR-0110 and ADR-0111 are still PROPOSED |
| Q-K5 B | Rh is its own release | Out (v0.10.10) |
| Q-K6 | "Ir + all Ir–H + C=C (Rec)" | The seven-atom core, as a written rule |
| Q-T2 C | "Per-TS (Ru rule)" | TJ approves Ir's check values before slice 03 compiles: done for the three TSs in the plan (Q-L1). L1_R's was approved on 12-13, before slice 06 compiled |
| G: A (12-10) | The face fix is a committed v0.10.6 item; re-run the GFN2 barrier | Slices 01 and 04 |
| 12-11 | "B: approve + revisit item (Rec)" | Slice 02: drop the pre-filter or tighten it; a tighter one stays a proof. Settled by Q-L2 |
| 12-14 | "A: Yes, fix on main now (Rec)" | Slice 09: the tests allow 1e-9 Å on the graft's alignment RMSD, and on nothing else new. Main moves only after GitHub's tests pass on the branch |
| SI structures (12-14) | "A: Replace with our own (Rec)"; "B: Plan the rewrite now"; "A: Stay public (Rec)" | Slice 10 removes only the Paton 2011 files. Our own structures and the history rewrite are planned separately |
| Standing | One release per case. Cite every paper, verified DOIs only. Citations move from Planned to Built with the item. Phase 3 on a page, one confirm/reject line per TS. Licence before code or data | Every slice |

### L1_R: checked at 0.40

The second attempt ran on 12-13 from 12:06:01Z to 12:19:57Z, under `<planning>/M1B_PLAN.md` (`<planning>` is the lead's
folder `drafts/v0.10.6-ir/`; sha256 `8d985414…de852b`), written before it ran. The control on L2_S passed first, 9 of 9.

**Result: pass, 14 of 14 items.**
- eta's search converged in 8 steps at eta's default settings. The saddle has one imaginary mode, −244.2 cm⁻¹.
- It lies 0.092 Å from the paper's geometry, with the paper's face and no spectator bond changed.
- Item 4 passed by 0.0000033: the gap to the next mode is 0.0800033 against a limit of 0.08. Run-to-run noise is about 0.00004, so a
  repeat could land on either side. That limit was the attempt's own, and the shipped plan doesn't have it.

**The start that ships, run on 12-14 (UTC) from 00:53:46Z to 00:55:25Z,** under rules frozen before it ran (`L1R_START.md`, sha256
`ad4720c9…da455`; the report is `L1R_RUN.md`, both in the lead's folder `drafts/v0.10.6-ext-si/`).
- The start is the paper's geometry with H97 moved along C96–H97 to C–H 1.40 Å, the top of L1_R's own scan on UMA. No other atom moves.
- **It passed on the first try.** First pick 0.668 (0.60 needed), 12 steps, one imaginary mode at −244.3 cm⁻¹, signed overlap 0.4737, scores
  0.478 and 0.217, 0.092 Å from the paper's geometry, the paper's face.
- **It is the 12-13 saddle:** 0.00002 Å RMSD and 0.00005 kcal/mol away. So V2 and V3 keep their values.
- The gap to the next mode was 0.07995. The second attempt's own limit of 0.08 would have missed it by 0.00005.

**How it got a value.**
- Its signed overlap is 0.4738. An Ir–H stretch at 1977 cm⁻¹ has 0.3938. Under ADR-0094's two limits no usable value existed.
- ADR-0110 drops the upper limit. 0.4738 − 0.05, rounded down to 0.05, is 0.40. So is 0.4737 − 0.05. The floor for each bond score is 0.15, as for the others.

**Which geometries count (ADR-0110 item 2).** Converged saddles and the paper's geometry, each with exactly one imaginary mode.
- Two of the five L1_R scan points with one imaginary mode have lower overlaps, 0.148 and 0.410. Counting 0.410 would give 0.35. One L2_S
  scan point, at 0.404, would break L2_S's approved 0.45.
- The definition was written after these numbers were known. TJ saw them and kept 0.40.

**What ships.** L1_R is the fourth node of the plan. The graph's skeleton names the paper's file and the rule, and the graph builder makes
the start from the user's SI. The case's structure `L1_R` stays the paper's geometry, which the SI energy belongs to. V2 and V3 are rows
that gate nothing. The record of all three searches stays.

**What it does not show.** The insertion mode is not clearly separate from the Ir–H stretch, and no rule now asks for that. Nobody
followed the path from this saddle down to its two minima. The paper's geometry fails the mode check on UMA, so TJ made the exception to
ADR-0040. Two searches from two starts found the same saddle.

**All four TSs on UMA.** ΔΔE‡ is R − S, in kcal/mol.

| | Derived from the SI's electronic energies | UMA at the paper's geometry | UMA relaxed (12-12, 12-13) | In this release |
|---|---|---|---|---|
| V1 (Ir/L2) | +4.248 | +3.567 | +3.492 | Gate, [2.4, 4.6], re-run by slice 04 |
| V2 (Ir/L1) | −1.226 | −1.399 | −0.788 | Reported, re-run by slice 04; gates nothing |
| V3 = V1 − V2 | +5.474 | +4.966 | +4.280 | Reported, re-run by slice 04; gates nothing |

Resolve recomputed the six UMA values from the stored energies on 12-13. The red team recomputed the modes of the four saddles, the four
paper geometries and the ten scan points with its own code.

### What the paper reports, and what we derived

Positive means S is favoured. Resolve read every cell in the article and the SI on 12-13.

| ΔΔE‡ or ΔΔG‡, R − S, kcal/mol | L1 | L2 | Whose number |
|---|---|---|---|
| ΔΔG‡, the paper's final level, as the article prints it (Table 1, p. 3425) | 0.1 | 0.9 | Reported |
| The same level in the SI (Tables S4 and S6, second column) | 0.0 | 1.2 | Reported |
| ΔΔG‡, B3LYP-D3 (the same tables, first column) | −1.7 | +3.2 | Reported |
| ΔΔE‡, B3LYP-D3, electronic | −1.226 (V2) | +4.248 (V1) | **Derived:** our subtraction of the SI geometry file's energies |
| ee, calculated (article Scheme 1, p. 3426; SI Tables S5 and S7) | 3% S | 70% S | Reported |
| ee, experiment (the same places) | 2% S | 63% S | Reported |

- **The paper concludes S for both ligands,** and more strongly for L2. It reports no reversal between them.
- **The sign for L1 depends on the level.** The SI's electronic energies, the paper's own B3LYP-D3 free energies and UMA
  favour R for L1. The paper's final level and its experiment give S, by very little.
- **V1, V2 and V3 are ours.** The paper prints none of them. V3 = +5.474 has no counterpart in it at any level.
- The final level is PBE-D2/6-311G* single points on B3LYP-D3/6-31G* geometries, with quasi-harmonic free energies at
  298.15 K (article, Computational Details; its ref 31 is Grimme 2012). The SI's 0.0 for L1 has a footnote: 0.01.
- The paper's tables list each TS relative to the lowest one. R − S is read from the rows of our four TSs: `L1_R` is
  TSL1/si+, `L1_S` TSL1/re−, `L2_R` TSL2/si−, `L2_S` TSL2/re+.
- The article's final figures and the SI's differ by 0.1 and 0.3. The paper doesn't say why, and neither do we.
- The substrate is (E)-1-(but-2-en-2-yl)-4-methoxybenzene, a **trisubstituted** olefin.

## 1. Introduction & Goals

**Problem.**
- No shipped case tests eta on iridium, and no shipped E2E runs a charged metal TS.
- `seed:face_undetermined` refuses the correct GFN2 S_N2 saddle, because the leaving Cl sits inside the bond cutoff
  and is read as a face reference. v0.10.5 shipped without a GFN2 number for that reason.
- The v0.10.5 moments pre-filter skips 0 pairs on every case.

**What the first Ir measurement found (12-12, one search per TS on UMA, through eta's pipeline at `18a65a4`).** The rule
was written first.
- **L1_R gave no TS:** `seed:ts_search_failed:mode_lost` after 75 recorded frames. The highest frame was 218.2
  kcal/mol above the start and the last was 139.0. One failed search does not prove that UMA has no such saddle, and the
  later ones (12-13 and 12-14, above) found it from other starts.
- The other three TSs converged in 12 to 18 steps and passed every check.
- That run used looser search options than the release plan (first pick 0.30, 300 steps), no GFN2 level and no case
  files. **The release plan has been bound, not run.**

### Goals (each gated in §8)

1. A declared breaking partner inside the bond cutoff no longer refuses a TS's face. No shipped key moves.
2. The pre-filter skips pairs on every replayed case, with no merge changed.
3. A user runs the Ir tutorial and sees eta's ΔΔE‡ for the Ir/L2 pair beside the value derived from the paper's SI
   energies, and beside the paper's own final figure, 0.9. They can tell which numbers the paper reports and which we
   derived. They also see the Ir/L1 values (V2, V3), which gate nothing, and read how L1_R was found and why its check is 0.40.
4. The S_N2 GFN2 plan gives a barrier, and its UMA plan is unchanged.

**What V1 can and cannot show.** A pass shows that the code, the model and the settings still give these saddles,
with S below R for L2 by the expected amount. V1's window comes from eta's own two UMA values, so a pass is a
regression check. It does not show agreement with the paper, whose own final figure for this pair, 0.9, lies outside the
window. V1 alone never tests the ligand effect. UMA's sign differs between the ligands (V2 negative, V1 positive). That
is reported, is not a tested gate, and is not a finding of the paper, which concludes S for both. The tutorial, the
page and the release notes say so.

**Audience.** A computational chemist running eta from a source checkout. No new actor, service, credential or
permission.

## 2. Confidence Mandate

**Score: 9/10** for this spec and for each slice.

**Settled:**
- Every red-team finding has a disposition (§5).
- The face defect and its fix were reproduced on the two committed saddles at `18a65a4`: GFN2 refused → −1, UMA −1 →
  −1 (resolve, 12-12).
- No shipped plan's face or frozen atoms move: the red team's probe, re-run by resolve, covers all four templates that
  declare breaking bonds.
- The exact bound was prototyped on a copy of `da315b1` (resolve, 12-13): four tests in the 24 dedup test files moved,
  all pre-ruled in slice 02, and no pin did.

- The case shape works: resolve built a throwaway case outside the repo (12-13), with L1_R as a structure, three TSs in
  the plan and V1 as the only comparison. The plan binds and `check_case` returns no finding.
- L1_R's shipped start converged to the known saddle on UMA (12-14).
- The four-TS case works too (12-13): no finding, four TSs bound, the other three unchanged, and all three rows computed from the stored
  energies. The red team repeated the check with its own edits.

**Not known, not blocking:** the GFN2 S_N2 result is predicted, not run, and the release plan for Ir has been bound, not
run (slice 04). The unit tests haven't run on the four-TS case (slice 06).

## 3. Scope

### In scope

| Item | Slice |
|---|---|
| The face check and the frozen atoms leave out a declared breaking partner | 01 |
| The pre-filter replaced by the exact RMSD bound, with the Mirsky reference | 02 |
| The Ir case directory, plan, L1_R's record, tutorial and offline tests; the missing Parthiban 2001 row in the licence inventory | 03 |
| L1_R in the plan at 0.40 / 0.15 from its rule-made start, the graph builder's new key, V2 and V3 as rows without a gate, and the texts that go with ADR-0110 | 06 (before 04) |
| The Ir structures leave the repository; the two licence records for Ir and for Ru | 07 (first) |
| The forming C–H window from 1.15 Å | 08 |
| The heavy runs: the Ir E2E and the S_N2 case again (both plans), and one Phase 3 page | 04 |
| The verdict: version, CHANGELOG, README, tutorials; the C–N and C–O "pending" markers; Ir in `POLICY.md`; the inventory's Ir row | 05 |

### Out of scope

- Any search for L1_R outside the shipped plan, and any other Ir/L1 TS in its place.
- Any gate on V2 or V3.
- The other parts of the 12-08 rule: the per-bond score as the deciding score, one global cutoff, scoring every bond, the coordinate
  system, and logging ignored modes. The metric study, for v0.10.7, takes them up.
- Any minimum, ΔG‡ or Boltzmann ee for Ir. Four TSs out of 30 per ligand cannot give an ee.
- A separate GFN2 TS-search plan for Ir. The UMA plan adds a report-only GFN2/ALPB(CH₂Cl₂) single point instead.
- The orientation check at a centre with a leaving atom, and a face rule for planar centres (R-7, R-8).
- Rh (v0.10.10), the labile metal-bond declaration (v0.10.7), and the single-atom optimiser skip.
- **Lead backlog, not in this release:**
  - the stale "PROPOSED" at `models.py:38`, `test_charged_v0105.py:3`, the pinned S_N2 plan comments and
    `architecture.yml:557`;
  - the slice 06 doc generator of v0.10.5; mixed-halogen CX₄; the 4-bond pin and its docstring;
  - the unreachable `except DedupCappedError`; the `run_species` and `max_automorphisms` docstrings;
  - the perceiver docstring at `mapping/report.py:22` (an H can take two bonds near a metal); A6; O2.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Slice |
|---|---|---|---|
| US-001 | As a user of a form/break TS, I want the **face check** not to refuse me because the leaving atom sits inside the bond cutoff | The GFN2 S_N2 saddle gets a face, and the same one as the UMA saddle. The orientation check is not covered (R-8) | 01 |
| US-002 | As a maintainer, I want shipped plans unchanged | Every shipped plan keeps its `plan_sha256`, its frozen atoms and every stage key | 01 |
| US-003 | As a user of conformer ensembles, I want the same merges in less time | Merges byte-identical on the three replayed cases, with pairs skipped on each and no wrong skip | 02 |
| US-004 | As a computational chemist, I want to run the Ir tutorial and see eta's ΔΔE‡ beside the paper's numbers, and know which of those are the paper's own | The tutorial runs verbatim and exits 0, with the difference shown. +4.248 is labelled as derived from the SI's energies, and the paper's 0.9 and 0.1 stand beside it | 03, 04 |
| US-005 | As a reader, I want to see what eta found for L1_R on UMA, and how | The tutorial says: at the paper's geometry eta declines to start at its defaults; the 12-12 looser search failed; the 12-13 search found the TS from a start made by a scan; the 12-14 search found it again from the paper's geometry with one hydrogen moved, the start that ships; its value is 0.40, how that was set and what wasn't counted; another mode comes within 0.08 of it. V2 and V3 are rows that gate nothing, each with the paper's own figure or "no counterpart" beside it | 06, 04 |
| US-007 | As a user with the paper's SI, I want to make the Ir case with two commands | From the published file, the script and the graph builder give files that match their pins, and `case check` passes. Without the SI, the error names the variable, the missing file and `SOURCES.md` | 07 |
| US-006 | As TJ, I want to confirm or reject every TS on one page | One line for each TS slice 04 runs: four Ir and two S_N2. L1_R's line says that a rule moved one hydrogen of its start and that its value is lower | 04 |

## 5. Technical Specifications

### Finding dispositions (red team 0B/1H/6M/6L)

The lead accepted each finding's "Closes it" text as the default (12-13). Departures are named.

| Id | Decision | What changes | Slice |
|---|---|---|---|
| H-1 | **Resolved** (Q-L3, 12-13) | TJ confirmed +4.248 (derived from the SI's energies) and approved the window [2.4, 4.6] before slice 03 compiles, not at Phase 3. Slice 04 requires V1's row to read `pass`; `unconfirmed_not_gated` is a failure. The draft's reason for a 1.5 margin was false: S_N2's K2 uses 1.0 and Ru and CPA use 1.5 | 03, 04 |
| M-1 | **Resolved** | The bound is computed with `numpy.linalg.svd(centred, compute_uv=False)` on the kept atoms, and the XᵀX eigenvalue form is forbidden. The property test has a nearly flat boundary pair, with the eigenvalue form as its mutation. The slice and ADR-0108 say so | 02 |
| M-2 | **Accepted** (R-7) by TJ (Q-L4, 12-13) | The rule stays. The claim that the fix never turns a readable face into a refusal is dropped. A test states the planar outcome. The ADR, R-7 and the README backlog name it | 01, 05 |
| M-3 | **Accepted** (R-8) by TJ (Q-L4, 12-13) | User story 3 of the draft is narrowed to the face check (US-001). The ADR, R-8 and the README backlog name the orientation check as a known limit. The slice is not widened | 01, 05 |
| M-4 | **Resolved** (revised by plan B) | L1_R is in the plan, so slice 04 expects exactly four Ir members, one for each TS. Anything else is stop-and-report. The tutorial and the page state every attempt on L1_R. The draft's "the whole Ir run has been done once" is corrected in §2 | 03, 04 |
| M-5 | **Resolved** | §1 says what V1 shows. The tutorial, the README line and the page say that V1 covers one ligand pair, and that the sign difference between L1 and L2 on UMA is not a tested gate and is not the paper's conclusion. `SOURCES.md` and the plan comment call the thresholds a regression guard | 03, 04, 05 |
| M-6 | **Resolved** | The one pair (0.45, 0.15) stands for L2_S, L2_R and L1_S, each from its own measured modes (Q-L1). L1_R has its own pair, 0.40 / 0.15, from its own saddle, and the plan comment says so | 03, 06 |
| L-1 | **Resolved** | The peak is 218.2 kcal/mol, not 208 (§1). The tutorial uses it | 03 |
| L-2 | **Resolved** | One line in the basis under `measurements/`: the rule asked for the picked mode's eigenvalue and overlap and the runner-up's; the failure record holds none of them; the verdict rests on item 1 and stands | 03 |
| L-3 | **Resolved** | Slice 02 pre-rules the tests that move (`test_no_embedding_plan.py`, `test_dedup_sites_ts.py`, `test_dedup_prefilter.py`, `test_dedup_prefilter_ts.py`) and states the count identity with `pairs_refused` | 02 |
| L-4 | **Resolved** | Q-L2 was answered on 12-13, so 02 stays and 04 depends on it | 02, 04 |
| L-5 | **Resolved** | `--ram-mb 11776` for slice 04 (lead ruling, 12-13). It needs 13,824 MB free, so expect exit 75, or 3 from the in-slot check. Resubmit; never lower the number | 04 |
| L-6 | **Resolved** | Slice 04 runs both S_N2 plans on a fresh store. `frozen_atoms` at `ts_fallback.py:292` is on slice 01's list: a grafted template declares no breaking bonds, so it passes none | 01, 04 |

**Points raised only in the section analyses:**

| Section | Point | Decision |
|---|---|---|
| §6.1 | Core is missing from slice 01's nodes | **Resolved.** The docstring edit in `core/run_plan_models.py` touches `eta_rxncat_core`; the blast radius below is re-measured |
| §6.2 | A user plan with both `expected_face` and breaking bonds can flip sign and be refused `face_mismatch_pathway` | **Resolved.** The ADR says it, and slice 05's CHANGELOG warns. No shipped plan does this |
| §6.3 | Is it worth an ADR? | **Resolved.** Yes: dropping the filter needs a lore change too |
| §6.3 | Tighten the old mass-weighted bound instead | **Out of scope.** It skips 0.1 / 17.9 / 0.8 % of sampler pairs (CPA / Ru / NHC) |
| §6.4 | A later model update moves L2_R's overlaps by 0.011 | **Resolved.** Slice 04's stop rule covers it (R-1) |
| §6.5 | The old GFN2 fixture will not go red, though TJ's 12-10 note expected it to | **Resolved.** Only the dump-stability test reads it. Slice 04's Phase 3 row tells TJ |
| §6.6–§8 | Three constraints to add | **Resolved.** In §6 |
| §10 | Rev 1's M-7 is partly fixed, not fixed | **Resolved.** §2 says the release plan has not run |

### Finding dispositions, external-SI draft (red team 0B/3H/6M/6L, 12-13)

The lead accepted all fifteen. All are closed or in a compiled slice.

| Id | Decision | Where |
|---|---|---|
| H-1 | A converged but weak L1_R saddle lowers the value for every start. The table of outcomes said so | Closed: the run passed |
| H-2 | The question to TJ said that a new start needs one more L1_R search, and that it might not start | Closed (12-13) |
| H-3 | An allow-list of file names, a scan before anything enters the candidates folder, and a test that a rotated copy can't pass | 04 |
| M-1 | "The same saddle" also needs an all-atom RMSD of at most 0.05 Å and a frequency within 10 cm⁻¹. A miss is a stop, not proof of a different TS | Closed: 0.00002 Å and 0.07 cm⁻¹ |
| M-2 | No reflog expiry and no `git gc` before the push (still in force) | The history rewrite (done 12-14) |
| M-3 | Right before the push, list the objects of the exact range and refuse the seven Ir files | 05 |
| M-4 | `869a211`'s message loses "CC BY 4.0" in the same rewrite | The history rewrite (done 12-14) |
| M-5 | Two constraints in §6 and ADR-0110 item 6 had a text ready for each answer | Closed: option A's text is in |
| M-6 | With the SI, the proof gives the number of Ir and NHC skips, and it is 0 | 07, 08; then 06, 04, 05 |
| L-1, L-2, L-3, L-6 | The restore is written down and tried; the fingerprints go with the private backup; the changed sha in `9c65128`'s message is recorded; the stale output is replaced | The history rewrite (done 12-14) |
| L-4, L-5 | The L1_R file test is named as the one skip with its own reason. No text says that the energies are under CC BY 4.0 | 07 |

### Resolved trade-off log

| # | Trade-off | Decision | By |
|---|---|---|---|
| T-1 | When a breaking partner leaves the face | Only when at least two other neighbours remain; otherwise it stays, as today. The choice reads the graph, never the geometry, so a seed and its members always use the same reference atoms. A geometric test (keep the partner when the rest is flat) was rejected: near the limit it would give the seed and a member different references | TJ G: A (12-10) for the fix; resolve for the rule |
| T-2 | One rule or two for the face and the frozen atoms | One. `frozen_atoms` freezes the atoms the face reads | Draft §6.2 |
| T-3 | Planar centres and the orientation check | Known limits, not fixed here | TJ, Q-L4 (12-13) |
| T-4 | Slice order | 01 first: it changes code that the heavy slice runs | Draft §6.1 |
| T-5 | Replace the pre-filter, drop it or leave it | Replace it with the exact RMSD bound, computed by direct SVD. The faster eigenvalue form is forbidden, because it breaks the proof | TJ, Q-L2 (12-13); red team M-1 for the SVD |
| T-6 | V1's window | [2.4, 4.6] kcal/mol: a margin of 1.0 around eta's own two values, rounded outward. A wider one catches less | TJ, Q-L3 (12-13) |
| T-7 | L1_R after its first failure: accept it, or try again | One more attempt, from a better start at default settings, with the rule first. It isn't a re-run under SR-8: TJ ordered it, and nothing follows it without him | TJ, "Try L1_R properly" (12-13) |
| T-8 | **Replaced by T-13.** L1_R passed, but no check value is valid for it: loosen the rule, gate it anyway, or report it | Report it. V1 is the only gate, and the rule stays until the metric study | TJ, Q-L6 (12-13) |
| T-9 | **Replaced by T-15.** How L1_R appears in the case | As a structure with its SI energy and a record under `measurements/`, not as a plan node. At eta's default 0.50 its 0.4738 fails, and no per-TS value is valid | Lead ruling, 12-13; resolve checked that the case format takes it |
| T-10 | **Replaced by T-16.** V2 and V3 as comparison rows or as cited values | Cited values only. A comparison on a node the plan doesn't have passes `case check` and then always reads `missing`, which looks like a failed run. The case test keeps such a row out | Resolve |
| T-11 | Commit the scan scripts, or only their data | Only the data: the scan and verdict records, the start and the saddle. The record gives the recipe in words, with the scripts' sha256s. Nothing in the repo could test the scripts, which drive the GPU engine through private functions | Resolve |
| T-12 | Slice 03's audit failed (12-13): this spec gave our differences as the paper's values, said the paper finds a reversal, and called the olefin tetrasubstituted. Add the paper's figures as case values, or as cited text | Cited text with locators. Case values would move the dump pins, and nothing compares with them. V1 to V3 stay `derived`, and every table says whose number each one is. The window, the gate and TJ's "Confirm +4.248" are unchanged | Lead and resolve |
| T-13 | Ship L1_R as a record under the old rule, or move the 12-08 rule into v0.10.6 | Move its first part: positive-frequency modes no longer limit a value (ADR-0110). L1_R is checked at 0.40. The cost is that no limit now asks the reaction mode to stand apart | TJ (12-13); the lead for leaving out the rest |
| T-14 | Reopen slice 03, or add a slice | A new slice, 06, between 03 and 04. Slice 03's audit closed on its own spec, and the rule change gets one diff and its own audit | Resolve; agreed by the lead (12-13) |
| T-15 | Which geometry is L1_R in the case | Both, each in its place. The structure stays the paper's, because the SI energy belongs to it. The graph node holds the rule-made start (T-19), because UMA has no reaction mode at the paper's | Resolve |
| T-16 | V2 and V3 now that L1_R runs | Rows without a gate. They cost no extra computing. If L1_R fails they read `missing`, which no tool calls a failure, so slice 04 checks L1_R itself | Resolve; agreed by the lead (12-13) |
| T-17 | Which geometries count for a value | Converged saddles, including one refused only for its overlap or a bond score, and the paper's geometry. Scan points, starts and frames don't count. Written after the numbers were known, and the ADR says so | TJ, with the numbers shown (12-13); red team H-1 for the refused saddles |
| T-18 | Where slice 04 stops on a bond score | At 0.20, the 0.05 rule as written, although L2_R has only 0.008 of room. Loosening it because it is tight would fit the rule to the numbers | Lead ruling (12-13) |
| T-19 | L1_R's start, now that eta's can't ship: a start made from the paper's geometry by a fixed rule, a start only we hold, or L1_R as a record again | A start made by a fixed rule. It passed on the first try | TJ (12-13) |
| T-24 | Where the rule lives | In the skeleton, as an optional key that the graph builder applies. The user's two commands then make the start, and a pin checks it. No coordinate is committed | Resolve (12-14) |
| T-20 | Reopen slice 03 for the removal, or add a slice | A new slice, 07, before everything else. Slice 03 is audited | Resolve, on the lead's order (12-13) |
| T-21 | Ship the four structures under the article's CC BY 4.0, or keep them out | Out. ACS's own records disagree: figshare says CC BY-NC 4.0 for the coordinate file, the article page and Crossref say CC BY 4.0. Cited energies and distances stay | TJ (12-13) |
| T-22 | The paper's L1_R clears the C–H window by less than 0.10 Å: an exception, or a wider window | A wider window, from 1.15 Å. The cost is in ADR-0111 | TJ (12-13) |
| T-23 | When to rewrite the history | Once, right after slice 07's audit. The old and new tips then have the same tree, and no later slice builds on commits that go away | Lead (12-13) |
| T-25 | GitHub's tests depend on the machine: leave it, round the number in the product, or allow 1e-9 Å in the tests | In the tests, for this one number. Rounding would change plans and digests, and leaving it makes a green run a matter of luck. The cost: these tests no longer see a change of the RMSD below 1e-9 Å | TJ (12-14) |
| T-26 | The N4 case without its structures: keep it as an external-SI case, or take it out | Out. The record keeps its numbers, and a list the scrub reads refuses the files' return. The cost: the only Tier 3 case with an oxygen and with two unequal forming bonds is gone until our own structure replaces it, and the v0.5.0 acceptance can't be rerun in full | TJ (12-14) for the removal; resolve for its form |

### Slices

| # | Slice | Heavy | Depends on | State |
|---|---|---|---|---|
| 01 | face-breaking-partner | no | — | audited |
| 02 | dedup-exact-bound | replay only | 01 (same package) | audited |
| 03 | ir-case-data-tutorial | no | 01 | audited |
| 07 | ir-external-si | no | 03 | audited |
| – | The history rewrite (not a slice) | no | 07 audited | done 12-14 |
| 08 | ch-window | no | 07 and the rewrite | audited |
| 06 | l1r-gated | no | 03, 07, 08 | audited |
| 04 | e2e-phase3 (Ir, and the S_N2 case again) | yes | 01, 02, 03, 06, 07, 08 | audited |
| 05 | verdict | no | 04 and TJ's Phase 3 | audited; released as `v0.10.6` |
| 09 | graft-rmsd-tolerance | no | 05 | audited |
| 10 | paton-structures-out | no | 09 | compiled; runs next |

The table is the order of work. The lead releases each slice.

### Blast radius (measured, `hyper_ledger.py impact --files`, `18a65a4`)

Slice 01's seven `src/` files:
- **Nodes:** `eta_rxncat_conformers`, `eta_rxncat_core`, `eta_rxncat_scheduler`, `eta_rxncat_selectivity`,
  `eta_rxncat_species_runner`.
- **Reached:** 20 of 22 nodes, because core is touched. Core's change is one docstring.
- **Unmapped:** none.

Slice 02's three `src/` files (`da315b1`):
- **Nodes:** `eta_rxncat_conformers`, `eta_rxncat_core`, `eta_rxncat_selectivity`.
- **Reached:** 20 of 22 nodes, because core is touched.
- **Unmapped:** none.

Slices 03 to 06 change no `src/` file but two in slice 05: the version line in `src/eta_rxncat/__init__.py`, and a comment in
`core/ts_models.py`. Slices 05 and 06 were measured again at `7456add`:
- **Slice 03's nodes:** `eta_rxncat_species_runner` (the case files and the plan-key pins), `eta_rxncat_casestudy` (its
  tests), `eta_rxncat_scaffold` (docs). Reached: 9 of 22.
- **Slice 06's nodes:** the same three as slice 03's, the graph builder included. Reached: 9 of 22.
- **Slice 04's nodes:** `eta_rxncat_scaffold` (`docs/prd/`). Candidates are unmapped by design.
- **Slice 05's nodes:** `eta_rxncat_scaffold`, `eta_rxncat_cli` through `pyproject.toml`, and `eta_rxncat_core` and `eta_rxncat_thermo`
  through the marker edits. Reached: 21 of 22, because core is touched. Comments and docstrings only.
- No ledger node is missing.

Slices 07 and 08 (`eae4f79`):
- **Slice 07's nodes:** the same three as slice 03's. No `src/` file. The new script `tests/e2e/ir_si_to_xyz.py` is test tooling.
- **Slice 08's node:** `eta_rxncat_core`, one line of `core/ts_models.py`. Reached: 20 of 22. No stage key or digest reads the window.

Slice 09 (`147a9ea`): test files only. Nodes: `eta_rxncat_scaffold`, `eta_rxncat_species_runner`, `eta_rxncat_hw_probe`. Reached: 20 of 22.

Slice 10 (`92ec3ff`): no `src/` file. Nodes: `eta_rxncat_scaffold`, `eta_rxncat_species_runner`. Reached: 9 of 22. Unmapped: the new
`tests/withdrawn.sha256`, which the audit maps to `eta_rxncat_scaffold`.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.**
  - `python3 tools/publish_scrub.py` exits 0 before each commit, and again after the proof is written. No baseline
    raise without a lead ruling.
  - Proofs use `<home>`, `<seat>`, `<queue-item>`, `<scratch>` and `<planning>`. No queue ids, seat addresses or home
    paths in tracked files or commits.
  - No PDF, SI file name, SI prose, figure or download stamp.
- **SR-2 Heavy runs** (slice 04, slice 02's replays, and audit re-runs only).
  - The line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash
    -c '<host check> && <command>'`, with the host check first and blocking in the slot.
  - **Reservations:** 11776 for slice 04; 4096 for GFN2 alone, CPU suites and replays.
  - No `--gpu`. `--wait-s` ≤ 3600.
  - **Exit 75 or 3 means resubmit, never a verdict.** Never lower a reservation to get in.
  - A timeout, cap kill or OOM is stop-and-report.
  - Environment: `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E silently
    skips), `-m e2e` in every E2E pytest command, `uv run --no-sync` in the main checkout.
  - Record each `job run` line, its exit, its wall and its peak RSS.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha.
  Candidates are committed alone. Only TJ promotes.
- **SR-4 Pins.**
  - Every new field is omitted at its default. Count the byte pins and the fresh-run snapshot tests before building:
    `test_dump_stability`, `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan`,
    `test_stage_keys_v060` and the `assert_json_close` users.
  - A pin or an existing test that moves and is not pre-ruled in the slice SPEC is a stop, not a re-pin.
  - 0-based indices everywhere. Doc claims are derived from records.
- **SR-5 Process.**
  - `hyper_codegraph.py index` first; the updater once, after the commit. Never edit `architecture.yml` by hand, and
    never list it in `hacf_touches`.
  - The ruff format oracle uses `--extend-exclude spec/archive --extend-exclude spec/process`.
  - Stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md` unless the slice names it).
  - No push, tag or promote. Never touch older missions or `PRDs/`. No new dependency.
  - Commits under this machine's git identity, ending with exactly the two footer lines (`Agentic-Assistant`,
    `Agentic-Framework` from `.agents/hacf-manifest.json`). No co-author trailer. Never `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012. Every paper relied on is in README References
  and cited again in the tutorials. Verified DOIs only. `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMap. Read the licence before any
  third-party code or data, and record the check in the proof.
- **SR-8 Never re-run for a better result.** A run with no value because of a bug may run again after the fix, under
  the same stop rules.

### Contracts

| Contract | Slice |
|---|---|
| `breaking_bonds`, an optional argument (default empty) of `forming_bond_configuration`, `frozen_atoms` and `search_ts_samples` | 01 |
| `prefilter_moment_tolerance_rel` on a dedup record: still read, never written, left out whenever it is unset. `pairs_prefiltered` keeps its name and now counts skips by the bound | 02 |

No slice adds a field, code, outcome or plan key. Slice 03 adds one case, one plan and their pins. Slice 06 adds one node to that plan and two rows to that
case, and moves their three pins and the graph's. It also adds one optional key, `stretch`, to the skeleton format of
`tests/e2e/build_case_graph.py`, which is test tooling. Slice 07 moves one pin, the case's dump. Slice 08 changes one value in a table and moves none of these pins.

**Reused:** `TSTemplateBinding.breaking_bonds` (ADR-0095), G-E (ADR-0103), charged closed-shell runs (ADR-0102), the
case harness.

### Lore (proposed by resolve; only TJ approves)

| ADR | Decision | Slice | Relates |
|---|---|---|---|
| ADR-0107 | A declared breaking partner is not a face reference when at least two other neighbours remain; frozen atoms follow | 01 | amends ADR-0042 |
| ADR-0108 | The pre-filter is the exact RMSD lower bound from the singular values, by direct SVD; the eigenvalue form is forbidden | 02 | supersedes ADR-0106; amends ADR-0098 decisions 4 and 7 |
| ADR-0109 | ADR-0094's "at least 0.03 above" limit counts only geometries with exactly one imaginary mode; one left out is still recorded, with the reason | 03 | amends ADR-0094 item 2 |
| ADR-0110 | Positive-frequency modes never limit a check value; which geometries count; the exception to ADR-0040 for L1_R and L1_S | 06 | supersedes ADR-0109; amends ADR-0094 item 2, ADR-0095 item 8 and ADR-0103 item 6 |
| ADR-0111 | The forming H–C window starts at 1.15 Å; a reference distance may come from a structure outside git | 08 | amends ADR-0086 and ADR-0077 |

Two field notes on iridium are in `NOTES.md`. The push waits on TJ's approval of every ADR this release adds. TJ approved 0107, 0108 and
0109 on 12-14. ADR-0110 and ADR-0111 go to TJ after slice 04 has run.

**Binding lore this mission obeys:** ADR-0003, 0014, 0019, 0027, 0035, 0036, 0040, 0042, 0044, 0047, 0050, 0077, 0086, 0090, 0094, 0095,
0097, 0098, 0099, 0102, 0103, 0107, 0108 and 0109 (until TJ approves ADR-0110). ADR-0108 superseded ADR-0106 on 12-14.

### Dependencies

- Runtime unchanged; no new dependency. Engines: `uma_direct` and `xtb_subprocess` GFN2.
- Citations:
  - Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. *Organometallics* **2021**, *40*,
    3424–3435, DOI 10.1021/acs.organomet.1c00450. The article: CC BY 4.0 at Crossref and OpenAlex (read by the
    architect on 2026-12-04 and 2026-12-12) and on ACS's article page (read 2026-12-13). The SI's coordinate file: CC BY-NC 4.0 in ACS's
    figshare record 16782628 (read 2026-12-13). The records disagree, so no structure is committed (T-21).
  - Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI 10.1002/chem.201200497.
  - Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895–904, DOI
    10.1021/jp0031000.
  - Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI 10.1093/qmath/11.1.50.

## 6. Negative Constraints

- **DO NOT** search for L1_R outside the shipped plan. The searches TJ allowed are over: 12-12, 12-13 and the start check of 2026-12-14
  00:53Z (UTC).
- **DO NOT** gate V2, V3, any GFN2 value, any ee or any ΔG. V1 is the only gate, and TJ has approved it (Q-L3).
- **DO NOT** start L1_R from the paper's geometry as printed. Its start is that geometry with H97 moved to C–H 1.40 Å by the skeleton's
  rule. **DO NOT** attach the SI energy to the start.
- **DO NOT** bring anything from the acceptance-metric study into this release.
- **DO NOT** commit, print or log an Ir coordinate, or a file that can rebuild one. That covers graphs, starts, saddles, mode files, stores and
  review bundles.
- **DO NOT** say which of the two licence records is right, for Ir or for Ru, or contact ACS.
- **DO NOT** rewrite history, expire a reflog or run `git gc` without the lead's go.
- **DO NOT** change a threshold or a window after seeing an E2E result.
- **DO NOT** call V1 "enantioselectivity", or describe it as testing the ligand effect. It is "ΔΔE‡ between the
  paper's named TS pair" for one ligand.
- **DO NOT** change L1_R's 0.40 or 0.15, whatever slice 04 finds. **DO NOT** call the sign difference
  between the ligands tested, or say the paper finds a reversal.
- **DO NOT** label V1, V2 or V3 "the paper's" or "reported". They are derived from its SI energies. Wherever +4.248 is
  shown to a reader, the paper's own 0.9 is shown with it.
- **DO NOT** compute the RMSD bound from XᵀX. **DO NOT** let the pre-filter change a merge or read an energy.
- **DO NOT** change any shipped plan's `plan_sha256` or stage key, `perceive_bonds`, `optimize/prfo.py` or
  thermochemistry.
- **DO NOT** widen slice 01 to the orientation check.
- **DO NOT** commit a PDF, SI prose, or a PDF or SI file name. **DO NOT** add a dependency.
- **DO NOT** promote a fixture, approve lore, push or tag. **DO NOT** read `spec/archive/` or
  `tests/candidate_outputs/`.

## 7. Risks & Mitigation

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | A re-run shifts a TS to within 0.05 of its value. Least room: the GFN2 S_N2's overlap (0.005), then L2_R's bond score (0.008) and overlap (0.010) | Low: two runs agree to 0.001 | The value's basis | Stop and report. The checks themselves have about 0.05 more to spare |
| R-2 | The fixed GFN2 S_N2 run is refused for another reason | Low | No GFN2 number again | The saddle's other checks passed in v0.10.5. Slice 01's fake-engine run covers the path first |
| R-3 | TJ rejects ADR-0108 | Low: he chose the replacement (Q-L2) | Slice 02, and the push | Its commits revert cleanly; ADR-0106's filter comes back |
| R-4 | V1 leaves its window | Very low | The gate | Two runs gave 3.492. Stop and report, never re-tune |
| R-5 | A reader takes L1_R's result for more than it is: a reproduction of the paper's TS, or proof of a ligand reversal. Or takes +4.248 for the selectivity the paper reports | Medium | Reputation | The tutorial says how many UMA searches ran and how each ended, that a rule moved one hydrogen of the start, how close the two modes are, that UMA's sign difference between the ligands is not a tested gate and is not the paper's conclusion, and that the paper's TS is a B3LYP-D3/PCM one. It shows 0.9 and 0.1 beside the derived values |
| R-6 | A user plan with `expected_face` and breaking bonds is refused `face_mismatch_pathway` after the upgrade | Low: no shipped plan sets both | One plan to re-declare | The ADR and the CHANGELOG warn |
| R-7 | **Accepted (M-2; TJ, 12-13).** At a planar centre the two remaining neighbours can lie in a plane with the centre and the forming partner. The face is then refused, or its sign is noise close to the plane, where today the breaking partner gives a steady sign. Trigger: an sp² reacting centre with a declared leaving group | None today: no shipped plan and no Ir TS. Likely in later metal cases | A correct TS or member is refused (`face_undetermined`, `face_mismatch`). No route to accepting a wrong face was found | A test states the outcome; the ADR and the README backlog name it. |
| R-8 | **Accepted (M-3; TJ, 12-13).** The orientation check has the same defect. `_orientation_volumes` reads the three lowest-index neighbours, so a declared centre that holds a leaving atom inside the cutoff can be refused `seed:orientation_ambiguous`. Trigger: `orientation_centers` at a reacting carbon, as a chiral S_N2 needs | None today: S_N2 declares none, and CPA's centres do not touch its breaking pair | A correct TS is refused | The face rule does not carry over: a plain S_N2 carbon is flat at the saddle without the partner. The ADR and the README backlog name it. |
| R-9 | **Closed (12-13).** L1_R's second attempt could have ended late or untested | — | — | It ended with a pass, and TJ answered Q-L6 the same day |
| R-10 | TJ rejects a fresh Ir TS at Phase 3 that looked good on the 12-13 page | Low: all four re-run from the same seeds on the same code path | Slice 05 waits | The 12-13 sentence is not used as a Phase 3 answer. Stop, and ask TJ what the page showed |
| R-11 | L1_R misses in slice 04 | Low: two searches from different starts found it, and run-to-run noise is about 0.00004 | V2 and V3 have no value, and the release needs a replan | Slice 04's table says what stops. V1 doesn't depend on L1_R. Recommended then: ship L1_R as a record again |
| R-12 | A reader doubts a definition written after the numbers were known | Medium | Trust in 0.40 | ADR-0110, the record and the CHANGELOG all say so, with the table and the hashes |
| R-13 | An Ir structure reaches GitHub through the old history or a later output | Low | A public copy of a file whose licence is disputed | Slice 07 and the rewrite (both done), then slice 04's allow-list and scan, then a check of the exact push range (05) |
| R-14 | A broken SI folder only skips tests, so a suite looks green | Medium | A false pass | Each proof gives the number of Ir and NHC skips with the SI, and it is 0 |
| R-15 | **Closed (12-14).** No start that can ship might have worked for L1_R | — | — | The rule-made start passed on the first try |

## 8. Success Metrics

| Slice | Gate |
|---|---|
| 01 | The GFN2 S_N2 saddle gets face −1, as the UMA saddle does. Every shipped plan keeps its `plan_sha256`, frozen atoms and stage keys. Each call site's mutation is caught. Suites green |
| 02 | Merges byte-identical on the three replayed cases, pairs skipped on each, no wrong skip. The nearly flat boundary pair merges |
| 03 | `case check` exits 0. The offline tutorial run exits 0 and has every row. V2 and V3 recompute from the stored energies. The tutorial and `SOURCES.md` separate the paper's figures from the derived ones |
| 07 | No tracked file holds an Ir geometry. From the published SI, two commands give a case that passes `case check` with the plan digest unchanged. Both suite states exit 0, with no Ir or NHC skip when the SI is there |
| 08 | The C–H window reads (1.15, 1.9). Every reference distance clears its window by at least 0.10 Å. Only the named tests change |
| 06 | `case check` exits 0 with four nodes. V1 is the only gate. Each value in the plan is at most the lowest counted measurement minus 0.05. The user's two commands make L1_R's start, equal to the one that ran. Only the case's own pins move |
| 04 | V1's row reads `pass` inside [2.4, 4.6]. L2_S, L2_R, L1_S and L1_R each give exactly one TS, and V2 and V3 have values. The S_N2 GFN2 plan gives a barrier, and on a fresh store its UMA plan gives 14.202 kcal/mol and −439.2 cm⁻¹. Only numbers of the Ir run are committed, and the staging check exits 0 |
| 05 | TJ has confirmed or rejected every TS on the page; version, CHANGELOG and README done; no C–N or C–O window is called pending in the code; `publish_scrub.py` exits 0 |
| 09 | With the graft's RMSD moved by 3 ULP at its source, the 12 tests that failed on GitHub pass; moved by 2e-9 Å, they fail. Both suites exit 0. Then GitHub is green on the branch (the lead's gate) |
| 10 | No tracked path has one of the four Paton blob ids. The scrub refuses each file at its old path and under a new name. The v0.5.0 record is byte-identical. Both suites exit 0. Then GitHub is green on the branch (the lead's gate) |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.6.1 | slices/01-face-breaking-partner | The TS face check and the frozen atoms leave out a declared breaking partner when at least two other neighbours remain, so the correct GFN2 S_N2 saddle gets a face; no shipped plan's face, frozen atoms or key moves. |
| OPR.0.10.6.2 | slices/02-dedup-exact-bound | The dedup pre-filter becomes an exact RMSD lower bound from the singular values of the centred coordinates, so it skips pairs on every replayed case and never one the pairing would merge; merges stay byte-identical. |
| OPR.0.10.6.3 | slices/03-ir-case-data-tutorial | The Ir case (Faiges 2021) ships offline: four structures, a three-TS UMA plan with V1 as its only gate, the measured record of L1_R with V2 and V3 shown from it, and a tutorial that runs verbatim on the fake engine. |
| OPR.0.10.6.4 | slices/04-e2e-phase3 | The shipped Ir tutorial runs on UMA and V1 reads pass inside its window; both S_N2 plans run again on fresh stores, the GFN2 one now with a barrier; the candidates and the Phase 3 body go to TJ with one line per fresh TS. |
| OPR.0.10.6.5 | slices/05-verdict | v0.10.6 closes after the Phase 3 answer: version, CHANGELOG with expected against actual, README and Roadmap with Ir moved to Built, both tutorials current, and the design documents exported. |
| OPR.0.10.6.6 | slices/06-l1r-gated | The shipped Ir plan holds all four TSs: L1_R starts from the paper's geometry with one hydrogen moved by a fixed rule and is checked at 0.40 / 0.15 under ADR-0110, V2 and V3 become rows without a gate, and V1 stays the only gate. |
| OPR.0.10.6.7 | slices/07-ir-external-si | No Ir structure stays in the repository: the case reads the user's copy of the SI (ADR-0099), a short script makes its four structures from the published file, the records and the tutorial stay, and the licence conflict is stated for Ir and for Ru. |
| OPR.0.10.6.8 | slices/08-ch-window | The forming C-H distance window starts at 1.15 A instead of 1.2 (ADR-0111), so every reference structure clears it by at least 0.10 A; no plan digest, stage key or stored verdict changes. |
| OPR.0.10.6.9 | slices/09-graft-rmsd-tolerance | The tests allow 1e-9 A on the graft's alignment RMSD and on no other new value (TJ, 2026-12-14), so GitHub's tests pass whichever machine runs them; no product code, plan, digest or stage key changes. |
| OPR.0.10.6.10 | slices/10-paton-structures-out | The two Paton 2011 structures and every geometry computed from them leave the current version, because no licence was found for their source (TJ, 2026-12-14); the v0.5.0 record keeps its numbers, and the publish scrub refuses their return. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
