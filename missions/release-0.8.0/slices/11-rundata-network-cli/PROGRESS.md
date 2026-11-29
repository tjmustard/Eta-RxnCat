# Progress - 11-rundata-network-cli

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-11-29T15:54:48+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-11-29T02:06:35+00:00 compiled - created by hyper_scope.py slice create
- 2026-11-29T12:34:15+00:00 executing - Start efc0a540; escape_tracking: v1
- 2026-11-29T12:35:13+00:00 blocked - export_scheduler_run(run, store) is not buildable: SchedulerRun and the store lack the graph, per-sample stage keys, ensembles, engine identity and stall budget records that network, run_summary and per-node content require; needs resolve
- 2026-11-29T15:19:43+00:00 executing - escape_tracking: v1; Start a9f91c4 (HEAD 4f679ad adds only replan 10 specs); resumed after block d8a6d40 (replan 9)
- 2026-11-29T15:21:29+00:00 blocked - BLOCKED: R61 mapping yields duplicate unit ids (fall-through; shared pathway) and duplicate species ids (multi-template node), so export_run_data refuses the record; needs a resolve ruling
- 2026-11-29T15:25:14+00:00 executing - Resume after replan 11 (R63). Start a9f91c4. escape_tracking: v1
- 2026-11-29T15:41:38+00:00 executed
- 2026-11-29T15:54:48+00:00 audited
