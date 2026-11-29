# Progress - 08-scheduler

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-11-29T12:28:23+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-11-29T02:06:11+00:00 compiled - created by hyper_scope.py slice create
- 2026-11-29T08:12:32+00:00 executing - escape_tracking: v1; Start b08e08c; slice 08 scheduler first build
- 2026-11-29T08:19:28+00:00 blocked - R47 lazy engines unbuildable in the slice's touches: runners construct an engine before the first cache lookup (species.py:297/448, ts.py:255, ts_ensemble.py:329/444); R53 and the run lock are committed (03bbac5)
- 2026-11-29T08:23:41+00:00 executing - escape_tracking: v1; Start b08e08c; resume after replan 7 (R59)
- 2026-11-29T08:40:02+00:00 blocked - scheduler.py unbuildable: RunPlan holds no EnumeratedCandidate for run_ts_with_fallback and no selectivity kind for score_selectivity; R59 keying is committed (91aaac7)
- 2026-11-29T08:49:12+00:00 executing - escape_tracking: v1; Start b08e08c; resume 2 after replan 8 (R60)
- 2026-11-29T12:14:10+00:00 executed
- 2026-11-29T12:28:23+00:00 audited
