# Progress - 06-ensemble-e2e-phase3

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-09T13:35:02+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-06T20:45:54+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-08T08:44:49+00:00 executing - escape_tracking: v1 Start: 3499742069fc76a7a17919bcd3cbf01fcfca5a91 slice 06 execute begun 2026-12-08
- 2026-12-08T11:47:44+00:00 blocked - blocked: product defect review/export.py:781 _crest_sampling validates CrestSampling for the GFN2 gate-level ensembles (sampler_used=crest, no CREST block); Ru after-run export fails; fix slice to be compiled by resolve, slice 06 resumes after
- 2026-12-08T13:42:32+00:00 executing - escape_tracking: v1 Start: 9cb76da3a577d7ecea21f866674ebed9f69afe4f slice 06 RESUME after slice 12 PASS (9cb76da): Ru by re-export of the kept record c2b62e83, then NHC, CPA 2026-12-08
- 2026-12-08T14:46:01+00:00 blocked - paused by TJ 12-08 for the NHC history purge
- 2026-12-08T18:25:56+00:00 executing - escape_tracking: v1 Start: 591cfb1efc21d204c6d2fb8a2cea871d908ffbd6 resumed after the NHC purge + slice 13 PASS (12-08 18:25Z); NHC job first (memory measurement), then NHC before, Ru before, CPA
- 2026-12-09T02:12:20+00:00 blocked - waiting on slice 14 (TJ ee route b + F8 route A); slice 06 working-tree files left uncommitted
- 2026-12-09T04:11:49+00:00 executing - resumed after slice 14 PASS (Start 36b0345); escape_tracking: v1
- 2026-12-09T05:06:46+00:00 blocked - waiting on slice 15, TJ C (single negative mode re-search); CPA and NHC cached reruns done (v0104-s06-cpa-rerun2, v0104-s06-nhc-rerun); resume = rerun CPA after slice 15 PASS
- 2026-12-09T07:23:11+00:00 executing - resumed after slice 15 PASS (Start 473e4c5); escape_tracking: v1
- 2026-12-09T12:29:06+00:00 executed - executed: candidates (not promoted), Phase 3 body, proof, gates green after the scrub fix; CPA minor old replay bounded; commit b1674e7 + ledger. Hand-back to lead before audit.
- 2026-12-09T13:12:26+00:00 audit_failed - audit iteration 1 FAIL (473e4c5..ccf7eb8): proof contract evidence missing (per-job table incl. NHC memory.peak, records/scripts sha256s, candidate shas and recorder commands, dedup/oracle provenance, per-stage cache table, per-member initial_mode); body 6.3 row 4 reversed. Numbers verified; suites green.
- 2026-12-09T13:28:47+00:00 executing - fix round 1: proof addendum 02 and body 6.3 committed c83c94a; no recompute
- 2026-12-09T13:28:47+00:00 executed - fix round 1: proof addendum 02 and body 6.3 committed c83c94a; no recompute
- 2026-12-09T13:35:02+00:00 audited
