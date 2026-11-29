# Progress - release-0.8.0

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
| OPR.0.8.0.1 | 01-starter-graph-references | audited |  | 2026-11-29T02:49:51+00:00 audited |
| OPR.0.8.0.2 | 02-run-plan-contracts | audited | OPR.0.8.0.1 | 2026-11-29T03:48:13+00:00 audited |
| OPR.0.8.0.3 | 03-energetic-span | audited | OPR.0.8.0.2 | 2026-11-29T04:11:46+00:00 audited |
| OPR.0.8.0.4 | 04-hessian-route-cartesian | audited | OPR.0.8.0.1 | 2026-11-29T04:32:20+00:00 audited |
| OPR.0.8.0.5 | 05-geometric-worker | audited | OPR.0.8.0.1 | 2026-11-29T05:22:39+00:00 audited |
| OPR.0.8.0.6 | 06-cure-adoption | audited | OPR.0.8.0.5 | 2026-11-29T07:35:39+00:00 audited |
| OPR.0.8.0.7 | 07-plan-binder | audited | OPR.0.8.0.2 | 2026-11-29T08:11:10+00:00 audited |
| OPR.0.8.0.8 | 08-scheduler | audited | OPR.0.8.0.3, OPR.0.8.0.6, OPR.0.8.0.7 | 2026-11-29T12:28:23+00:00 audited |
| OPR.0.8.0.9 | 09-refinement-levels | audited | OPR.0.8.0.4, OPR.0.8.0.8, OPR.0.8.0.18, OPR.0.8.0.19 | 2026-11-29T14:41:13+00:00 audited |
| OPR.0.8.0.10 | 10-resume-incremental | audited | OPR.0.8.0.8, OPR.0.8.0.9 | 2026-11-29T15:12:13+00:00 audited |
| OPR.0.8.0.11 | 11-rundata-network-cli | audited | OPR.0.8.0.8, OPR.0.8.0.19 | 2026-11-29T15:54:48+00:00 audited |
| OPR.0.8.0.12 | 12-network-view | executing | OPR.0.8.0.11 | 2026-11-29T17:04:32+00:00 executing |
| OPR.0.8.0.13 | 13-e2e-plans | compiled | OPR.0.8.0.7, OPR.0.8.0.9 | 2026-11-29T02:06:40+00:00 compiled |
| OPR.0.8.0.14 | 14-tier4-resume-hf13-e2e | compiled | OPR.0.8.0.10, OPR.0.8.0.11, OPR.0.8.0.13, OPR.0.8.0.20 | 2026-11-29T02:06:43+00:00 compiled |
| OPR.0.8.0.15 | 15-dft-ts-refinement-e2e | compiled | OPR.0.8.0.9, OPR.0.8.0.13, OPR.0.8.0.14, OPR.0.8.0.21 | 2026-11-29T02:06:46+00:00 compiled |
| OPR.0.8.0.16 | 16-review-bundle-phase3 | compiled | OPR.0.8.0.12, OPR.0.8.0.14, OPR.0.8.0.15 | 2026-11-29T02:07:00+00:00 compiled |
| OPR.0.8.0.17 | 17-verdict | compiled | OPR.0.8.0.16 | 2026-11-29T02:07:03+00:00 compiled |
| OPR.0.8.0.18 | 18-cartesian-d-second-functional | audited | OPR.0.8.0.4 | 2026-11-29T13:00:03+00:00 audited |
| OPR.0.8.0.19 | 19-scheduler-export-records | audited | OPR.0.8.0.8 | 2026-11-29T13:26:24+00:00 audited |
| OPR.0.8.0.20 | 20-projection-worker-dirs | compiled | OPR.0.8.0.10 | 2026-11-29T15:16:10+00:00 compiled |
| OPR.0.8.0.21 | 21-refine-chain | compiled | OPR.0.8.0.9 | 2026-11-29T15:43:41+00:00 compiled |
<!-- END HACF GENERATED: slice-table -->
