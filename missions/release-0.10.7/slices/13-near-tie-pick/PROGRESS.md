# Progress - 13-near-tie-pick

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-30T10:10:11+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-28T02:13:47+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-28T09:15:26+00:00 executing - escape_tracking: v1; Start eeb3a41a29eaff8e6c01bfeb405442003070e48d (slice 08 final); slice 13 near-tie pick
- 2026-12-29T08:35:59+00:00 executed - code 89c7d38 (Start eeb3a41); proof/01-guard.md written at close-out from recorded scratch outputs; replay kept the seed in dft1 to dft3, both mutations caught, suites 6417/6280/6277 passed; the five-run check is slice 14's (5 of 5 kept index 0 and passed); lint ok
- 2026-12-30T03:01:18+00:00 audit_failed - audit iteration 1 of 5 at f99967e (code 89c7d38): test_ensemble_records_v0104.py:56 not moved to the helper (MR1, SPEC section 3); the proof's site list omits it; no test fails when lowest_is_seed_bool is reverted (auditor mutations L and M survive). Suites, gates, prepush and the other 13 mutations pass.
- 2026-12-30T03:03:13+00:00 executing - fix round 1 for audit iteration 1 (test and proof work only, no src change, no GPU run): move the three test-side copies onto the helper, add the lowest_is_seed_bool tests (auditor mutations L and M) and the visit_order edge test (mutation G), account for every test-side copy in the proof.
- 2026-12-30T06:21:32+00:00 executed - fix round 1 for audit iteration 1 (tests and proof only, src unchanged from 89c7d38): three test-side copies moved onto pick, two lowest_is_seed_bool tests added (auditor mutations L and M caught, control passes), visit_order edge asserted (mutation G caught); proof sections 1 and 12; unit 37 passed, SI suite 6446 passed / 1 skipped, gates all exit 0; lint ok
- 2026-12-30T10:10:11+00:00 audited - audit iteration 2 of 5 at 89e922c (code 89c7d38; fix round tests and proof only, src unchanged since f99967e): the three iteration-1 items are met (three test copies on pick; proof section 1 accounts for every grep hit at Start; lowest_is_seed_bool tests catch auditor mutations L and M, edge test catches G; 16 of 16 mutations caught, controls 37 passed). Suites in a worktree: si 6445/1, nosi 6308/138, noextras 6305/141, all exit 0. Gates exit 0. Ledger reconcile left to slice 08's audit.
