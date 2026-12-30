# Progress - 08-liu-e2e

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-30T11:34:42+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-21T06:10:43+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-24T19:39:03+00:00 executing - escape_tracking: v1; Start 88863d7b936b3b6541418a4a5bba49052ba697cc; slice 08 execute begins
- 2026-12-28T09:13:46+00:00 executed - Slice 08 executed. Start 88863d7; code commits 5dd8b20 and e2c0762; proof commit eba8809 (proof/01-guard.md). With the 23 Liu files hidden only slice 09's test_e2e9_tier5_data fails; digests equal slice 05, keys re-taken input-only; suites 6396/6259/6256 passed, no new skip; accept_v030-v060 pass. Open: test_v080_dft command 2 fails on our TS1a_n (near-tie ensemble pick), fixed by the tie-break slice (TJ B, 12-27 PST). escape_tracking: v1
- 2026-12-30T11:31:18+00:00 audit_failed
- 2026-12-30T11:33:01+00:00 executing - Fix round 1 (audit FAIL iteration 1, U1): section 6 and money_evidence of proof/01-guard.md now point v080_dft at slice 14's evidence (9eba113, audited PASS 24f447b; jobs s0107-14-r1 to r5 all exit 0, 5 of 5 kept index 0). Proof only; no code, no rerun.
- 2026-12-30T11:33:01+00:00 executed - Fix round 1 (audit FAIL iteration 1, U1): section 6 and money_evidence of proof/01-guard.md now point v080_dft at slice 14's evidence (9eba113, audited PASS 24f447b; jobs s0107-14-r1 to r5 all exit 0, 5 of 5 kept index 0). Proof only; no code, no rerun.
- 2026-12-30T11:34:42+00:00 audited
