---
slice: OPR.0.10.4.5
candidate_sha: a020444558de737a76cf52c87cadad0b762f8312
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence: fix round 1, 5/5 new mutations caught; full
  pytest 5506 passed"
---

# Slice 05 fix round 1 (builder evidence, not a QA verdict)

Base 9ee8daf (feature eca6b7b plus ledger and executed marks). Progress recorded `executing` then `executed`. No engine ran.

## What changed
- **U1 / R20c (1).** `tests/e2e/acceptance_record_case.py`: `ignored_rows` skips the rows of every un-run plan (role superseded,
  gate_rerun or ensemble) other than the selected ensemble plan, in `comparison_rows` and in `bundle_block`'s case-rows check.
  New test `test_unrun_ensemble_rows_do_not_refuse_a_tutorial_record` on a current-shape case (tutorial and harness comparisons and
  the bundle carry `K1e` missing/plan_run_missing; default path and `plans=["uma","gfn2"]`), and
  `test_the_rows_of_any_unrun_plan_are_skipped_too` (superseded, gate_rerun). Older records re-derive unchanged: the existing
  record tests pass without `--plans`.
- **R20c (2).** New optional `--rederived-from <committed candidates root>` (`build_record(rederived_from=...)`): each plan key's
  current `summary.json` sha256 must equal the committed one (else `RecordError`), and the record gains `comparison_rederived`
  per plan key = {committed case_comparison sha256, committed case_sha256, summary sha256s, current case_sha256, reason}. Absent flag:
  no key, record unchanged. Tests: `test_a_rederived_record_names_what_it_was_derived_from`, `test_a_rederived_record_refuses_other_summaries`.
- **U2.** `test_failed_last_frame_export.py`: the node has two failing templates; the frame is on the first-ranked unit only and a
  different frame on the later one, so taking the last-ranked unit fails.
- **U3.** The three tutorials' "Ensemble (v0.10.4)" sections and the three SOURCES re-cite the README's openconf entry
  (Wagen, openconf (Rowan) 0.0.21, github.com/rowansci/openconf, commit fdc1af5, MIT; software, no paper).

## Rulings cited
- Lead, 12-07 12:20Z: fix U1-U3; `ensemble_records_bool` is a read-only property derived from the SPEC-named R14/R15 fields, accepted as within the 10:52Z ruling.
- Lead, 12-07 12:25Z, R20c (resolve's proposal): (1) = U1 widened to every un-run plan; (2) `--rederived-from` with the comparison_rederived block, each part with a named mutation.

## Mutations (throwaway copy via the host line, job s05-mut-fix1; 5 of 5 caught)
U1 filter removed; R20c skip narrowed to ensemble plans; comparison_rederived block dropped; summary sha check skipped; U2 last-ranked unit's frame.

## Oracles
ruff check exit 0; ruff format --check (spec/archive, spec/process excluded) exit 0, 1467 files; mypy exit 0 (112 files);
full pytest via the host line (job s05-full-fix1) 5506 passed, 1 skipped, 260 deselected, exit 0.

## Third-party code (TJ hard rule, 12-07 12:39Z)
No third-party code was read this fix round beyond pydantic (MIT) lines shown in test tracebacks. Nothing to check or record.
