Planned: slice 03 (sn2-case-run) of release-0.10.5 ends with TJ's Phase 3 verdict on the charged S_N2 case, and its outputs become deterministic tests against approved fixtures.

What changed (mission R-13, TJ Phase 3, 12-10: "1 confirm, 2 confirm, P: A, G: A"):
- both S_N2 TSs confirmed: UMA ts.t1.uma.m0 (-439.2 cm-1, D3h) and the GFN2 saddle (-432.0 cm-1, D3h);
- all 38 candidates at 30d2fec promoted to tests/fixtures/v0.10.5/ by the lead's commit 40ac927, so the auditor judges the outputs against the fixtures rather than as novel output;
- the GFN2 face_undetermined refusal (R-12) is accepted for v0.10.5 only. The CHANGELOG calls it a defect that removed the report-only GFN2 number; the fix is a committed v0.10.6 item, after which the GFN2 barrier is re-run and the promoted fixture (which records the refusal) is expected to fail and force a new Phase 3 review;
- the builder updates the record counts in test_dump_stability COUNTS to match the promoted records (summary 27 to 29, scheduler_run 85 to 87, run_data 28 to 29).

Why it matters: the promotion and the refusal acceptance are TJ's decisions, so the story keeps them as recorded conditions, and a future fixture failure is the designed signal that the defect is fixed.
