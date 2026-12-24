# Progress - 07-unit-switch

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audit_failed
- status: active
- last event: 2026-12-24T15:08:16+00:00 audit_failed
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-21T06:10:43+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-23T21:38:47+00:00 executing - executing: slice OPR.0.10.7.7 (07-unit-switch), Start f9862dc2861c6e15ea94a1c1d32f297812d00ff5, escape_tracking: v1
- 2026-12-24T12:01:35+00:00 executed
- 2026-12-24T15:08:16+00:00 audit_failed - audit FAIL (iteration 1, range f9862dc..99fb138): in the no-extras numpy 2.5.5 fork (CI's locked sync), test_no_embedding_plan byte_equal_to_the_start_sha[default] and [fallback] fail on merges[0].moved_atom (8 vs 13). Both passed at Start in that fork. Unmet: mini-requirement 1 and the pytest oracle. Loop record hacf-loop-07-unit-switch.md.
