eta v0.9.0 summary reports (mission release-0.9.0, R9, R10; red team M-4, M-6).

- Derived only from `scheduler_run.json` files and their RunPlans, never from the store. Runs and plans are paired by recomputed `plan_sha256`; unmatched or duplicate inputs are refused; runs are sorted by (plan_sha256, eta_version, run file sha256) so argument order never changes bytes.
- `summary.json` (SUMMARY_SCHEMA 1) is canonical JSON with `csv_columns`, `references` (Grimme 2012 whenever a free-energy column is written) and the stated ranking key; five CSV tables have fixed, unit-suffixed columns written with the stdlib csv module; NaN is refused and Infinity is written as the SchedulerRun serializer writes it.
- Candidate ranking: ddG_dagger_kcal_mol descending, then the major pathway's dG_dagger_kcal_mol ascending, then candidate_id.
