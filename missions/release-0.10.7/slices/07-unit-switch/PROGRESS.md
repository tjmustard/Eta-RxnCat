# Progress - 07-unit-switch

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-25T02:46:56+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-21T06:10:43+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-23T21:38:47+00:00 executing - executing: slice OPR.0.10.7.7 (07-unit-switch), Start f9862dc2861c6e15ea94a1c1d32f297812d00ff5, escape_tracking: v1
- 2026-12-24T12:01:35+00:00 executed
- 2026-12-24T15:08:16+00:00 audit_failed - audit FAIL (iteration 1, range f9862dc..99fb138): in the no-extras numpy 2.5.5 fork (CI's locked sync), test_no_embedding_plan byte_equal_to_the_start_sha[default] and [fallback] fail on merges[0].moved_atom (8 vs 13). Both passed at Start in that fork. Unmet: mini-requirement 1 and the pytest oracle. Loop record hacf-loop-07-unit-switch.md.
- 2026-12-24T19:37:14+00:00 executing - fix round 1 (audit 07 FAIL). Start 021178b, replan 3db8cac. Recorded after the fix commit 1e22e06, not before the first edit. escape_tracking: v1
- 2026-12-24T19:37:14+00:00 executed - fix round 1 commit 1e22e06: moved_atom deterministic (pairing.py floor 1e-9 plus lowest index); SI 6397, no-SI 6260, no-extras numpy 2.5.5 6257 passed; proof section 10
- 2026-12-25T02:35:48+00:00 audit_failed - audit FAIL (iteration 2, range 021178b..88863d7): the proof's site list (SPEC section 5, "Other sites") names no site in conformers/ and no sort; the RMSD sort at the GRID_REFINE cut in pairing.py is unlisted. Proof text only. Code, records, the three suites (no-extras numpy 2.5.5 included), mutations and prepush all pass. Loop record hacf-loop-07-unit-switch.md.
- 2026-12-25T02:37:33+00:00 executing - fix round 2 (audit 07 FAIL iteration 2). Start 88863d7, proof text only. Recorded after the fix commit 3dfa2d1, not before the first edit. escape_tracking: v1
- 2026-12-25T02:37:33+00:00 executed - fix round 2 commit 3dfa2d1: proof section 10 lists the conformers/ tie sites with verdicts (pairing.py:773 latent/backlog, pairing.py:859 out of scope, energy sorts index-tie-broken, others index sets). No src or test change; lint ok, scrub 0 violations
- 2026-12-25T02:40:29+00:00 audit_failed - audit FAIL (iteration 3, range 875d564..28d4b25, proof read): proof section 10 says only two conformers sites order by an RMSD or a distance, but the running minimums in pairing.py (518 and 729 strict, 763 and 781 with a 1e-12 floor) select by squared distance or RMSD and are not listed (SPEC section 5, Other sites). Proof text only. Scrub, lint, ruff, format and lore validate exit 0. Loop record hacf-loop-07-unit-switch.md.
- 2026-12-25T02:42:06+00:00 executing - fix round 3 (audit 07 FAIL iteration 3). Start fc2d220, proof text only. Recorded after the fix commit d9a1b2b. escape_tracking: v1
- 2026-12-25T02:42:06+00:00 executed - fix round 3 commit d9a1b2b: proof section 10 sweep widened to running minimums and maximums (exact command, 103 hits, verdict per site); sentence corrected. No src or test change; lint ok, scrub 0 violations
- 2026-12-25T02:46:56+00:00 audited
