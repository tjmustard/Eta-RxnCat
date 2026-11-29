---
slice: OPR.0.8.0.20
candidate_sha: 6e0a453
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3648 passed with TMPDIR and
  ETA_RXNCAT_XTB set; ruff, format oracle, mypy exit 0; fallback projections
  equal across two stores"
---

# Execute proof: OPR.0.8.0.20 projection without wall times, stale worker dirs swept

Builder record, not a QA verdict. Start `0a40fca`; code commit `6e0a453`. Every pytest run
exported `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp`.

## Requirements 1-2: projection

The fallback plan (slice 10 harness, `TSn` rank 1 tagged `two_imag`), two separate stores, by a
scratch script run on the Start source (throwaway worktree, since removed) and on `6e0a453`'s:

    Start 0a40fca:
      TSn attempt keys: outcome, rank, reason, template_id, wall_time_s (both attempts)
      projection.nodes.TSn.fallback.attempts[1].wall_time_s: 0.0002155369147658348 vs 0.00015775207430124283
      unequal
    after:
      TSn attempt keys: outcome, rank, reason, template_id (both attempts)
      equal

Tests, `tests/unit/orchestrator/test_projection_fallback.py` (3 passed):
- `test_two_stores_give_byte_equal_projections`: includes the negative control. The two runs'
  `TSn` times differed, so the copies with times put back were asserted unequal.
- `test_the_projection_holds_no_wall_time` (the guard; the record still holds them)
- `test_the_projection_keeps_the_other_attempt_fields`

## Requirement 3: sweep cases

`tests/unit/optimize/test_worker_stale_dirs.py` (28 passed), every sweep on a `tmp_path` root.
Removed: `test_a_dead_owners_directory_is_removed`, `test_a_reused_pid_is_removed`.
Kept: `test_a_live_owners_directory_is_kept`, `test_a_foreign_boot_is_kept`,
`test_a_foreign_pid_namespace_is_kept`, `test_an_unmarked_directory_is_kept`,
`test_a_symlink_is_kept_and_its_target_untouched`, `test_a_non_matching_name_is_kept`,
`test_another_users_directory_is_kept`, `test_a_marker_for_another_pid_is_kept`,
`test_a_marker_missing_a_field_is_kept[pid|boot_id|pid_ns|start_ticks]`,
`test_an_unparsable_marker_is_kept[5 cases]`, `test_an_unreadable_marker_is_kept`,
`test_a_linked_marker_is_kept`, `test_an_unreadable_owner_stat_is_kept`.
Other: `test_a_removal_error_keeps_that_directory_only`, `test_a_missing_root_is_no_error`,
`test_without_proc_nothing_is_marked_or_removed`,
`test_a_run_marks_its_directory_and_a_clean_run_leaves_none`,
`test_the_sweep_runs_once_per_process`.

## Requirement 4: SIGKILL then a fresh start

`test_sigkill_then_a_fresh_start_removes_the_directory` (real worker, rdkit_ff UFF):

    before: ['eta-geometric-worker-1260672-7qs54qww', 'eta-geometric-worker-control']
    after: ['eta-geometric-worker-control']

`pgrep -af "eta_rxncat\._geometric_worker import"` afterwards: no process (exit 1).

## Requirement 5: required checks

| Command | Exit | Result |
|---|---|---|
| `uv run ruff check .` | 0 | All checks passed |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1032 files already formatted |
| `uv run mypy` | 0 | no issues in 101 source files |
| `uv run pytest -q -p no:cacheprovider` (TMPDIR, ETA_RXNCAT_XTB) | 0 | 3648 passed, 4 skipped, 203 deselected, 422 s |
| `uv run pytest tests/unit/test_references.py` | 0 | 15 passed |

Slice 10's `test_resume.py` and slice 08's `test_scheduler.py` pass unedited. No new citation.

## Requirement 6: CLI

`tests/unit/cli/test_run_cli.py` (6 selected, passed):
`test_an_optimizer_error_prints_its_type_only[OptimizerWorkerError|OptimizerInputError|OptimizerWorkerDiedError|OptimizerUnavailableError]`,
`test_run_out_under_the_budget_is_the_unbudgeted_export`,
`test_run_out_passes_the_bundle_budget_and_decimates`.

## Ledger

Descriptions (characters, before to after): scheduler 1906 to 1532, optimize 1500 to 1639,
cli 1177 to 1226. No `files` list changed.
