# Progress - release-0.10.4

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
| OPR.0.10.4.1 | 01-identity-gate | audited |  | 2026-12-06T23:56:02+00:00 audited |
| OPR.0.10.4.2 | 02-plan-fields-case-roles | audited | OPR.0.10.4.1 | 2026-12-07T00:50:05+00:00 audited |
| OPR.0.10.4.3 | 03-identity-e2e | audited | OPR.0.10.4.2 | 2026-12-07T03:37:05+00:00 audited |
| OPR.0.10.4.4 | 04-dedup-fallback-chunked-rmsd | audited | OPR.0.10.4.3 | 2026-12-07T10:30:30+00:00 audited |
| OPR.0.10.4.5 | 05-ensemble-plans-records | audited | OPR.0.10.4.4 | 2026-12-07T13:51:52+00:00 audited |
| OPR.0.10.4.6 | 06-ensemble-e2e-phase3 | audited | OPR.0.10.4.9, OPR.0.10.4.12, OPR.0.10.4.13, OPR.0.10.4.14, OPR.0.10.4.15 | 2026-12-09T13:35:02+00:00 audited |
| OPR.0.10.4.7 | 07-verdict | audited | OPR.0.10.4.6 | 2026-12-09T18:27:10+00:00 audited |
| OPR.0.10.4.8 | 08-dedup-pairing | audited | OPR.0.10.4.5 | 2026-12-07T22:34:55+00:00 audited |
| OPR.0.10.4.9 | 09-dedup-wiring-regression | audited | OPR.0.10.4.8, OPR.0.10.4.10, OPR.0.10.4.11 | 2026-12-08T08:40:54+00:00 audited |
| OPR.0.10.4.10 | 10-dedup-frame-evidence | audited | OPR.0.10.4.8 | 2026-12-07T23:30:40+00:00 audited |
| OPR.0.10.4.11 | 11-dedup-rotor-rule | audited | OPR.0.10.4.10 | 2026-12-08T02:35:47+00:00 audited |
| OPR.0.10.4.12 | 12-refined-crest-export | audited | OPR.0.10.4.9 | 2026-12-08T13:38:51+00:00 audited |
| OPR.0.10.4.13 | 13-nhc-si-outside-repo | audited | OPR.0.10.4.12 | 2026-12-08T18:21:48+00:00 audited |
| OPR.0.10.4.14 | 14-ee-over-ensembles | audited | OPR.0.10.4.13 | 2026-12-09T04:09:37+00:00 audited |
| OPR.0.10.4.15 | 15-ensemble-single-negative-mode | audited | OPR.0.10.4.14 | 2026-12-09T07:20:34+00:00 audited |
| OPR.0.10.4.16 | 16-ci-green | executing | OPR.0.10.4.7 | 2026-12-09T22:11:10+00:00 executing |
<!-- END HACF GENERATED: slice-table -->
