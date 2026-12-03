# Progress - 06-five-tier-e2e-phase3

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-03T00:46:47+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-01T20:26:56+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-02T06:06:56+00:00 executing - escape_tracking: v1 slice 06 executing from Start 2b635b7 (resumed fresh context; heavy five-tier runs via the host queue)
- 2026-12-02T06:41:58+00:00 blocked - Tier 5 UMA run stopped on EmbeddingFailedError (ts_sampler.py:349) raised out of run_plan, not caught by the scheduler; no tier result produced. Stop-and-report to the lead.
- 2026-12-02T06:43:00+00:00 executing - escape_tracking: v1 resumed per lead ruling: Tiers 1-4 both engines and GFN2 Tier 5 per node; UMA Tier 5 held for the fix slice
- 2026-12-03T00:12:12+00:00 executed - Slice built and run. Ten tier x engine runs (45 pass, 0 fail, 21 reported, 16 not computable; stall count 0); Tier 5 rerun on the slice 12 code; 22-bundle review (M12 smoke 1037 checks, 0 failed, in each browser); ACCEPTANCE_RESULT.json from the generator; E2E doc and Phase 3 body; candidates commit 77e6d51; both forks' full suites green (4297 and 4294 passed).
- 2026-12-03T00:37:29+00:00 audit_failed - Audit iteration 1 FAIL (601bffc..f2fed4f + b32223a): U1 ACCEPTANCE_RESULT.json stalls.sources names 22 nonexistent paths (missing runs/); U2 the per-command host checks are not in the committed proof. Everything else met: R35 mutated both ways, assembles and record reproduce byte-equal, suites green in both forks.
- 2026-12-03T00:40:31+00:00 executing - fix round 1 for the audit's U1 (stall-source paths) and U2 (scrubbed host-check summary); artefact fixes only, no engine run, no candidate change.
- 2026-12-03T00:40:31+00:00 executed - fix round 1 done: the record names the real stall-source files (new test fails on the old line, passes on the fix; only the 22 source paths differ in the regenerated record); the proof holds the scrubbed host-check summary for all 20 jobs.
- 2026-12-03T00:46:47+00:00 audited
