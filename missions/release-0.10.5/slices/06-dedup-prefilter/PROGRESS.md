# Progress - 06-dedup-prefilter

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-11T04:33:49+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-10T06:00:22+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-10T18:41:43+00:00 executing - Start 7d8d02f478ab04f6966939f1f71902b3392d173a; base 7d8d02f; escape_tracking: v1
- 2026-12-10T22:47:29+00:00 executed
- 2026-12-11T00:48:39+00:00 audit_failed
- 2026-12-11T00:54:04+00:00 executing - fix round 1 (audit FAIL iteration 1: small-moment floor); Start 6902431 (cba62c8 + dd0c349 after it are not 06's; HEAD at dd0c349); escape_tracking: v1
- 2026-12-11T01:40:51+00:00 executed - fix round 1 built: floor = M r^2 / 0.061 per pair (142d634); band test fails on 6902431's floor, passes on 142d634; after replay vs a0106/before 0 gate failures, skip counts identical to 6902431's after; suites extras 5901p/1s, no-extras 5898p/4s exit 0
- 2026-12-11T01:47:41+00:00 audit_failed
- 2026-12-11T01:50:40+00:00 executing - fix round 2 (audit iter 2 FAIL; lead ruling option A 12-11 01:5xZ): floor from a first-order bound. Start 879e37f. escape_tracking: v1
- 2026-12-11T03:17:47+00:00 executed - fix round 2 built: exact floor W/(1-sqrt(1-0.061))^2 (51cac1e) + doc re-measured (164102c); replay 0 gate failures, 0 skips on all cases; suites both forks exit 0 at 164102c
- 2026-12-11T04:33:49+00:00 audited
