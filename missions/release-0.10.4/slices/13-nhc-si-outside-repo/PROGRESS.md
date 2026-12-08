# Progress - 13-nhc-si-outside-repo

> Current state and retained outcomes for this slice. `hyper_spec.py progress` regenerates
> "Current state" and appends to "Outcomes"; never rewrite an Outcomes line.

## Current state

<!-- BEGIN HACF GENERATED: current-state -->
- hacf_status: audited
- status: done
- last event: 2026-12-08T18:21:48+00:00 audited
<!-- END HACF GENERATED: current-state -->

## Outcomes

- 2026-12-08T15:55:36+00:00 compiled - created by hyper_scope.py slice create
- 2026-12-08T16:05:14+00:00 executing - executing slice 13 (OPR.0.10.4.13); Start 20c9f53 (post-purge); escape_tracking: v1
- 2026-12-08T17:29:55+00:00 executed - Executed: the NHC case reads its SI from ETA_RXNCAT_SI_DIR (one resolver, sha256-pinned si.sha256), the graph rebuilds byte-identically from a committed skeleton, NHC tests skip with named reasons. Full suites exit 0: SI absent 5575 passed 49 skipped; SI present 5623 passed 1 skipped. T12 cut. Memory probe did not show the fork double-count removed at the peak (dwell 0.62 ms old, 0.32 ms new); see proof/01-builder.md.
- 2026-12-08T18:21:48+00:00 audited
