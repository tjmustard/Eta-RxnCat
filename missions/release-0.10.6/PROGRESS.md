# Progress - release-0.10.6

> Durable acceptance state for this mission. `hyper_spec.py progress` regenerates the slice
> table below; in-process steps belong in the working agent's todo tool.

## Acceptance

- [ ] Scope complete
- [ ] Implementation in progress
- [ ] QA / review pass
- [ ] Merge / ship

<!-- BEGIN HACF GENERATED: slice-table -->
| id | slice | hacf_status | depends_on | last event |
|---|---|---|---|---|
| OPR.0.10.6.1 | 01-face-breaking-partner | audited |  | 2026-12-13T07:15:34+00:00 audited |
| OPR.0.10.6.2 | 02-dedup-exact-bound | audited | OPR.0.10.6.1 | 2026-12-13T13:08:33+00:00 audited |
| OPR.0.10.6.3 | 03-ir-case-data-tutorial | audited | OPR.0.10.6.1 | 2026-12-13T21:10:42+00:00 audited |
| OPR.0.10.6.4 | 04-e2e-phase3 | audited | OPR.0.10.6.1, OPR.0.10.6.2, OPR.0.10.6.3, OPR.0.10.6.6, OPR.0.10.6.7, OPR.0.10.6.8 | 2026-12-14T13:01:02+00:00 audited |
| OPR.0.10.6.5 | 05-verdict | audited | OPR.0.10.6.4 | 2026-12-14T18:42:48+00:00 audited |
| OPR.0.10.6.6 | 06-l1r-gated | audited | OPR.0.10.6.3, OPR.0.10.6.7, OPR.0.10.6.8 | 2026-12-14T11:14:30+00:00 audited |
| OPR.0.10.6.7 | 07-ir-external-si | audited | OPR.0.10.6.3 | 2026-12-14T03:18:21+00:00 audited |
| OPR.0.10.6.8 | 08-ch-window | audited | OPR.0.10.6.7 | 2026-12-14T07:26:39+00:00 audited |
| OPR.0.10.6.9 | 09-graft-rmsd-tolerance | audited | OPR.0.10.6.5 | 2026-12-14T21:52:05+00:00 audited |
| OPR.0.10.6.10 | 10-paton-structures-out | executing | OPR.0.10.6.9 | 2026-12-14T21:58:51+00:00 executing |
<!-- END HACF GENERATED: slice-table -->
