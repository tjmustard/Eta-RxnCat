## Context

ADR-0094 (CANON) item 2 puts a per-TS overlap threshold between two limits: at least 0.05 below every measured overlap of the
reaction mode, and at least 0.03 above the highest overlap of any mode with a positive frequency.

On 2026-12-08 TJ decided against the second limit: "only negative or imaginary frequencies are of importance here positive ones
are not. When determining if a transition state is a transition state we need to only look at the negative frequency and how it
overlaps with the transition state active vectors that we've defined. Additionally we only want one negative frequency or imaginary
frequency not two or more." That was planned for v0.11.0. On 2026-12-13 TJ moved it: "B: 12-08 rule into v0.10.6".

The case that forced it is L1_R, one of the four Ir TSs of Faiges 2021 (DOI 10.1021/acs.organomet.1c00450). Its saddle on UMA has
one imaginary mode with a signed overlap of 0.4738. An Ir–H stretch at 1977 cm⁻¹ has 0.3938. The two limits then leave only 0.423768 to
0.423772, so no usable value exists.

The code never applied the second limit. `thermo/ts.py` records the highest overlap of a positive-frequency mode and no check reads
it. The limit was applied by people, when a value was set and when a run was judged.

## Decision

1. **Modes with positive frequencies no longer limit a value.** The "at least 0.03 above" limit is removed, both when a value is
   set and when a run is judged. This covers the overlap threshold and the per-bond score floor.
2. **Which geometries count for the limit that stays, "at least 0.05 below".** A geometry counts if it passes item 3's mode count
   (both cutoffs), and it is one of these:
   - a converged result of an unrestrained TS search for that TS, at any level the value applies to, conformer members included;
   - the paper's own geometry for that TS.

   **A result eta refused can still count.** A converged result counts unless a check **other than the overlap and the bond scores**
   refuses it: mode count, structure, face, distance, phase or active atoms. One refused only for its overlap or a bond score counts.
   Each result left out is listed with the check that refused it. So a saddle can't be called "a different TS" because its
   overlap is low.

   **A point of a restrained scan, a start geometry and a frame of a search don't count.** We chose those distances, so we could
   also choose how low the overlap goes. The paper's geometry isn't converged on UMA either, but its source fixes it.

   **This item was written after seeing the numbers** (2026-12-13), and L1_R's value depends on it. TJ saw those numbers and kept it
   the same day: "A: no, 0.40 stands (Rec)". See "The scan points" below.
3. **Exactly one imaginary mode stays required,** as the code already does: one mode below −20 cm⁻¹, and that mode below −50 cm⁻¹.
4. **Nothing else in the setting rule changes.** A value is at most the lowest counted measurement minus 0.05, rounded down to 0.05.
   TSs of one case may share the lowest one's value, if TJ approves it. TJ approves each value before anything compiles on it. A run
   that comes within 0.05 of a value, for the overlap or a bond score, is stop-and-report. No value is changed to make a run pass.
5. **The highest positive-mode overlap is still recorded** (ADR-0094 item 5). It gates nothing. A record that leaves out a measured
   geometry under item 2 lists it, with its overlap and the reason.
6. **An exception to ADR-0040 for L1_R and L1_S of Faiges 2021.** ADR-0040 wants the paper's geometry to pass the mode check on UMA,
   and sends a miss to TJ first.
   - **L1_R** has no imaginary mode there. TJ, 2026-12-13, "A: yes to both (Rec)": it may be a checked TS. Its start is the paper's
     geometry with one hydrogen moved by a fixed rule (TJ, 2026-12-13: "A: rule-moved H, 1-2 tries (Rec)"), because the start eta made first
     can't be shipped. If L1_R isn't in the shipped plan, this line has no effect.
   - **L1_S** has two, at −444 and −145 cm⁻¹. The first is the reaction (overlap 0.581) and the second is not (0.027). Its saddle on
     UMA has exactly one (overlap 0.555). TJ, 2026-12-13: "A: yes, both L1 TSs (Rec)".

   The exception covers the mode check of these TSs. It sets no energy gate and is no precedent.

**What this ADR changes elsewhere.**
- It supersedes ADR-0109, which kept the second limit but counted fewer geometries for it.
- ADR-0095 item 8: the check on every searched ensemble member keeps its lower side only. The 0.32 ceiling on Ru goes.
- ADR-0103 item 6: the sentence that keeps "ADR-0094 item 2's two-sided rule" no longer holds.

**This is not the whole 12-08 rule.** TJ decided the parts below on 2026-12-08 too: "We should be scoring all bonds and in the correct
coordinate system", and on the three open points "1. B  2. Global with per TS overrides  3. Ok". The lead left them out of v0.10.6, and
told TJ so on 2026-12-13. The metric study asks TJ whether the score choice still stands. Nothing here changes them:
- one per-bond score as the deciding score;
- one global cutoff with per-TS overrides;
- scoring every declared bond on every TS (CPA, Ru and Cu leave some out today);
- the coordinate system of the score;
- logging each small imaginary mode that is ignored.

**Two things this ADR leaves as they are.**
- **The search still reads positive modes.** P-RFO's first step takes the best overlap among all modes, positive ones included, and
  refuses below 0.60 (ADR-0034). That chooses where a search goes. It doesn't judge the result.
- **ADR-0101 and ADR-0103 stay in force.** Both say v0.11.0's TS rule will replace them. This ADR is not that rule.

## Every value already set

Each value still holds. Removing a limit can't make a valid value invalid (it does allow lower ones: see the costs), and item 2
counts the geometries these values were set from. The last column is the old lower limit, for comparison.

| TS | Value | Counted signed overlaps (Ru: forming bond only) | Highest value allowed | Holds | Old lower limit |
|---|---|---|---|---|---|
| Ru TS_trans | 0.35 | 0.474 paper, 0.420 saddle, 0.432 and 0.440 members | 0.370 | yes | 0.313 |
| Ru TS_cis | 0.35 | 0.511 paper, 0.519 saddle, 0.474 member | 0.424 | yes | 0.343 |
| S_N2 (both levels) | 0.85 | 0.929 UMA saddle, 0.905 GFN2 saddle | 0.855 | yes | 0.046 |
| Ir L2_S | 0.45 | 0.576 paper, 0.517 saddle | 0.467 | yes | 0.423 |
| Ir L2_R | 0.45 | 0.568 paper, 0.510 saddle | 0.460 | yes | 0.436 |
| Ir L1_S | 0.45 | 0.555 saddle | 0.505 | yes | 0.415 |
| Ir L1_R | 0.40 (TJ, 2026-12-13) | 0.474 saddle, found in three runs from two starts | 0.424 | yes | 0.424 |

- **Ru** shares one value, set by TS_trans; TS_cis alone would allow 0.40. The row lists kept members only. Counting the excluded ones
  changes nothing: six TS_cis searches ended on one saddle at 0.511 (five refused by the face check, one by the TS validation), and
  the other 21 searched members are all at 0.40 or above (CHANGELOG, v0.10.4). Those six did break the old 0.32 ceiling (0.334 to
  0.338). TJ ruled on them on 12-08 ("B: report with a note"), and that stands.
- **Ru on GFN2** has no overlap: neither search reached a frequency run.
- **S_N2 on GFN2:** v0.10.5's face check refused this saddle as "face undetermined", through a fault that v0.10.6 fixes. It
  counts. The E2E run of 2026-12-14 found it again (0.905), and the fixed check accepted it. Without it the
  limit would be 0.879, and 0.85 would still hold.
- **Pd's 0.35** (ADR-0094 item 4) isn't in the table because it isn't built. It will be set again under this rule.
- **L1_S** would allow 0.50 on its own. TJ approved one value, 0.45, for the three Ir TSs on 12-13. Its paper geometry is
  not counted: it has two imaginary modes, at −444 cm⁻¹ (overlap 0.581) and −145 cm⁻¹.
- **L1_R's** paper geometry is not counted: it has no imaginary mode on UMA. Its saddle was found in three runs from
  two starts: on 2026-12-13 (0.4738), and twice on 2026-12-14 UTC from the start that ships (0.4737 both times). The second of
  those is the E2E run of the shipped plan. The first two saddles are 0.00002 Å apart.
- **A GFN2 search for L2_S** (2026-12-03) ended at C–H 2.073 Å with overlap 0.104. The distance check refuses it, because the window ends at
  1.9, so it doesn't count.
- CPA, NHC and Cu use the global 0.50, so item 2 never applied to them.

The per-bond floors follow the same rule:

| TS | Floor | Lowest counted score | Highest floor allowed | Holds |
|---|---|---|---|---|
| S_N2 | 0.70 | 0.784 (GFN2) | 0.734 | yes |
| Ir L2_S, L2_R, L1_S | 0.15 | 0.210, 0.208, 0.209 (Ir–H) | 0.160, 0.158, 0.159 | yes |
| Ir L1_R | 0.15 (TJ, 2026-12-13) | 0.217 (Ir–H) | 0.167 | yes |

**The room is small.** Item 4 stops a run below value + 0.05:

| | Overlap stop | Least room | Score stop | Least room |
|---|---|---|---|---|
| S_N2 | 0.90 | 0.005 (GFN2) | 0.75 | 0.034 (GFN2) |
| Ir L2_S, L2_R, L1_S | 0.50 | 0.010 (L2_R) | 0.20 | 0.008 (L2_R) |
| Ir L1_R | 0.45 | 0.024 | 0.20 | 0.017 |

The E2E run of 2026-12-14 cleared every stop in this table, with the same least room. No value moves.

## The scan points

The start of 2026-12-13 came from a scan: L1_R's forming C–H was held at 14 distances, out and back, and everything else was relaxed on UMA. The same
scan ran first on L2_S as a control. Hessians were stored for six points of each. These are the ten with exactly one
mode below −20 cm⁻¹:

| TS | Sweep, point | C–H (Å) | Imaginary mode (cm⁻¹) | Signed overlap | C–H score | Ir–H score | Highest positive-mode overlap |
|---|---|---|---|---|---|---|---|
| L1_R | forward 2 | 1.345 | −20.9 | **0.1480** | 0.139 | 0.079 | 0.3713 |
| L1_R | forward 3 (the 12-13 start) | 1.401 | −342.3 | 0.5497 | 0.582 | 0.223 | 0.4060 |
| L1_R | forward 4 | 1.453 | −326.6 | 0.5446 | 0.595 | 0.199 | 0.4131 |
| L1_R | backward 2 | 1.350 | −189.3 | **0.4099** | 0.399 | 0.204 | 0.3853 |
| L1_R | backward 3 | 1.402 | −342.5 | 0.5571 | 0.590 | 0.226 | 0.4017 |
| L2_S | forward 7 | 1.594 | −305.4 | 0.6240 | 0.778 | 0.126 | 0.4218 |
| L2_S | forward 8 | 1.645 | −481.3 | 0.6213 | 0.792 | 0.103 | 0.4107 |
| L2_S | forward 9 | 1.705 | −106.8 | **0.4035** | 0.506 | 0.067 | 0.4300 |
| L2_S | backward 3 | 1.401 | −395.2 | 0.5415 | 0.576 | 0.217 | 0.3890 |
| L2_S | backward 4 | 1.453 | −275.5 | 0.5253 | 0.568 | 0.198 | 0.4032 |

The other two have no imaginary mode: L1_R backward 1 (C–H 1.296) and L2_S backward 2 (C–H 1.344). The remaining 22 points
of each scan have no Hessian, so nothing is known there.

**How they were computed** (offline, 2026-12-13; no engine ran). For each point, the stored UMA Hessian and geometry went through
eta's `normal_modes`. The mode is the lowest one, as a unit Cartesian displacement. The overlap is its absolute projection on the
unit vector in which C–H shortens and Ir–H lengthens with equal weight. These are the validator's measures. The scan's own record gives
different numbers, such as 0.518 for L1_R backward 2, because it uses P-RFO's Hessian without mass weighting. Recomputing that
number the same way gives 0.5179, so the geometry and the Hessian belong together. The red team recomputed all ten rows, the four
saddles and the four paper geometries with its own code, and every number matched. Slice 06 puts the rows in L1_R's record
(`measurements/L1_R.json`), with the sha256 of each Hessian and geometry.

**What counting them would do.** ADR-0094 says "over every measured geometry of that TS". Read word for word:
- L1_R's value would be 0.35 (from 0.410), or 0.05 (from 0.148) if the mode at −20.9 cm⁻¹ counted too. It fails item 3's −50 cm⁻¹
  cutoff. Neither value is 0.40.
- L2_S's approved 0.45 would fail too: 0.404 allows 0.35 at most.
- The scores at L2_S forward 7 to 9 would also fail the approved floor of 0.15.

**The case for leaving them out.** No earlier value counted one: Ru, S_N2 and the three Ir values were set from paper geometries and
converged saddles. How low the overlap goes at a scan point depends on which distances someone chose to scan, not on the TS.
**The case against.** The definition was written when its effect on L1_R was known, and it is what makes 0.40 possible.

## Consequences

**What this costs.**
- **No limit now says the reaction mode must stand apart from the others.** At L1_R's paper geometry, an ordinary vibration at 1517
  cm⁻¹ has overlap 0.538 and bond scores 0.544 and 0.259. It would pass L1_R's 0.40 and 0.15, and also the 0.45 of the other three.
  Only its positive frequency sets it apart.
- **A low value is easier to reach.** The second limit stopped a TS with a weak, mixed mode from getting a value at all. Now the
  rule gives it a low one. TJ's approval of each value is the remaining check, so the request must show the highest
  positive-mode overlap beside the proposed value.
- **Each value comes from the saddle it checks.** So it can't show that this saddle is right. It only shows that a later run gives
  the same one. ADR-0103 says this for S_N2, and it holds for all of them.
- **Ru has no per-bond floor.** There, an overlap of 0.35 now stands with less behind it than at the other TSs.
- **L1_R is checked although its paper geometry never passed.** Its value rests on one saddle, found
  in three runs from two starts. The third run used the same start as the second, so it shows that the result repeats, not that
  another start leads there.
- **L1_R's mode really is mixed.** At its saddle, an Ir–H stretch comes within 0.08 of the reaction mode (0.0800, 0.07995
  and 0.0799 in the three runs). That stays true, and stays in
  its record.

**What still protects a result.**
- Exactly one imaginary mode, below −50 cm⁻¹, and the overlap itself.
- The per-bond floor and direction, where a TS opts in. At the four Ir saddles no positive-frequency mode passes both floors. The
  Ir–H stretch that came closest to L1_R's mode moves C–H the wrong way (−0.093).
- The structure, distance, phase and active-atom checks.
- The face check, but only on sampled members, or where a plan sets `expected_face`. The Ir plan samples nothing and sets none, so
  no run checks the face of the four Ir TSs. In v0.10.6 the E2E run's stop rule compares it with the paper geometry's, and all four matched
  on 2026-12-14.

**No code, plan digest, stage key or stored result changes.** Two docstrings (`core/ts_models.py`) still call the recorded
number part of the stop rule; they're a later cleanup.

## Status

PROPOSED for mission OPR.0.10.6 (2026-12-13). Amends ADR-0094 item 2, ADR-0095 item 8 and ADR-0103 item 6, and makes
an exception to ADR-0040. Supersedes ADR-0109.

**L1_R held in the E2E run of 2026-12-14.** The run gave one member with one imaginary mode, at −244.19 cm⁻¹:
- The signed overlap is 0.4737. The value is 0.40 and the stop is 0.45.
- The bond scores are 0.478 (C–H) and 0.217 (Ir–H). The floor is 0.15 and the stop is 0.20.
- The saddle is 0.092 Å RMSD from the paper's geometry, with the same face.

The other three Ir TSs and S_N2 at both levels cleared their stops too. TJ's own confirm-or-reject marks on these TSs are
still open. The v0.10.6 push waits for TJ's approval of this ADR.
