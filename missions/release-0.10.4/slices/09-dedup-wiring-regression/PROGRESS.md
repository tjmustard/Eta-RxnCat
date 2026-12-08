# Progress - 09-dedup-wiring-regression

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-08T08:40:54+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-07T12:58:19+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-08T02:38:20+00:00 executing - escape_tracking: v1; Start 0b472df7a4546a5a97100b4350721a1d30286027; ADR-0098 CANON (b60ec0a) confirmed from lore list.
- 2026-12-08T05:28:01+00:00 executed - escape_tracking: v1; Start 0b472df7a4546a5a97100b4350721a1d30286027; pairing wired at five dedup sites (ADR-0098), fallback removed, dedup.rule 2 key, records, 5 toy-plan pin pairs re-pinned to the ruled pin_diff, inventory docs/prd/v0.10.4/dedup_regression.md, blocks NHC 51 CPA 17 Ru 24 and 13; full pytest 5579 passed 1 skipped exit 0; proof proof/01-builder.md.
- 2026-12-08T05:43:06+00:00 audit_failed
- 2026-12-08T05:45:23+00:00 executing - slice 09 fix round 1 (audit FAIL 1/5: U1 U2 U3); escape_tracking: v1; Start 434bc9e987928fcc1db14c9ce289f72976e94426
- 2026-12-08T07:54:31+00:00 executed - slice 09 fix round 1 built (audit FAIL 1/5 U1 U2 U3); Start 434bc9e; suite 5588 passed 1 skipped
- 2026-12-08T08:40:54+00:00 audited
