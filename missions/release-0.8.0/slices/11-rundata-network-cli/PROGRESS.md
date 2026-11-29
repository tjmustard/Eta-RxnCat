# Progress - 11-rundata-network-cli

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: blocked
- status: active
- last event: 2026-11-29T12:35:13+00:00 blocked
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-11-29T02:06:35+00:00 compiled - created by hyper_scope.py slice create
- 2026-11-29T12:34:15+00:00 executing - Start efc0a540; escape_tracking: v1
- 2026-11-29T12:35:13+00:00 blocked - export_scheduler_run(run, store) is not buildable: SchedulerRun and the store lack the graph, per-sample stage keys, ensembles, engine identity and stall budget records that network, run_summary and per-node content require; needs resolve
