# Progress - release-0.10.0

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
| OPR.0.10.0.1 | 01-openconf-dependency-adapter | audited |  | 2026-12-03T18:30:34+00:00 audited |
| OPR.0.10.0.2 | 02-minima-openconf-default | audited | OPR.0.10.0.1 | 2026-12-03T19:47:18+00:00 audited |
| OPR.0.10.0.3 | 03-frozen-atoms-ts-default-caps | audited | OPR.0.10.0.1, OPR.0.10.0.2 | 2026-12-03T21:26:08+00:00 audited |
| OPR.0.10.0.4 | 04-metal-species-cu-plans-tier-delta | audited | OPR.0.10.0.2, OPR.0.10.0.3, OPR.0.10.0.8 | 2026-12-04T00:21:02+00:00 audited |
| OPR.0.10.0.5 | 05-heavy-t5-cu-reruns | audited | OPR.0.10.0.4, OPR.0.10.0.8 | 2026-12-04T03:02:20+00:00 audited |
| OPR.0.10.0.6 | 06-heavy-t1-t4-reruns-phase3 | compiled | OPR.0.10.0.4, OPR.0.10.0.5, OPR.0.10.0.8, OPR.0.10.0.9 | 2026-12-03T16:37:31+00:00 compiled |
| OPR.0.10.0.7 | 07-tutorial-docs-verdict | compiled | OPR.0.10.0.6, OPR.0.10.0.12 | 2026-12-03T16:37:31+00:00 compiled |
| OPR.0.10.0.8 | 08-h-relabel-identity | audited | OPR.0.10.0.3 | 2026-12-03T22:32:28+00:00 audited |
| OPR.0.10.0.9 | 09-hc-window-cu-uma | audited | OPR.0.10.0.4, OPR.0.10.0.5 | 2026-12-04T06:11:51+00:00 audited |
| OPR.0.10.0.10 | 10-crest-provisioning-options-cache | compiled | OPR.0.10.0.3, OPR.0.10.0.9, OPR.0.10.0.6 | 2026-12-04T04:58:33+00:00 compiled |
| OPR.0.10.0.11 | 11-crest-wiring | compiled | OPR.0.10.0.10 | 2026-12-04T04:58:38+00:00 compiled |
| OPR.0.10.0.12 | 12-heavy-crest-t5-cu | compiled | OPR.0.10.0.11, OPR.0.10.0.5, OPR.0.10.0.9, OPR.0.10.0.6, OPR.0.10.0.13 | 2026-12-04T04:58:42+00:00 compiled |
| OPR.0.10.0.13 | 13-ts-topology-seed-only | compiled | OPR.0.10.0.6 | 2026-12-04T06:37:40+00:00 compiled |
<!-- END HACF GENERATED: slice-table -->
