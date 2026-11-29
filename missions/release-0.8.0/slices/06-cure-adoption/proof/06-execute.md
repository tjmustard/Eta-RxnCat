---
slice: OPR.0.8.0.6
candidate_sha: 6760cc66c425e652bc309efb9a69f68cfac3fd99
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: stalls and worker deaths uncached with
  their codes; 19 new/rewritten tests fail at start; pytest 3221 passed, Tier X
  6/0/0, ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.06 cure adoption

Builder record, not a QA verdict. Start `8758926`; code commit `bca8ef6`; test commit `6760cc6`.
All test ids are under `tests/unit/` (offline UFF or stubs).

## Requirements 2-6: test ids, failing at the start

Run at `8758926` in a detached worktree (new test files copied in, `PYTHONPATH` on its `src`,
`-k` selection over six files): 19 failed, 16 passed.

- 2: `orchestrator/test_cure_adoption.py::test_a_pre_relax_stall_writes_no_row_and_a_rerun_retries_it`,
  `orchestrator/test_ts_ensemble.py::test_a_stalled_pre_relax_is_excluded_and_the_ensemble_continues`
  (real worker child, 2.0 s budget, child gone). Both fail at start.
- 3: `orchestrator/test_ts_fallback.py::test_a_graft_pre_relax_stall_stops_and_is_not_cached`,
  `::test_a_dead_worker_stops_the_node_and_is_not_cached[graft|ensemble]`. Fail at start.
- 4: `test_cure_adoption.py::test_a_species_stall_drops_the_conformer_and_writes_no_row`,
  `::test_every_species_conformer_stalling_empties_the_ensemble`,
  `::test_a_stalled_imaginary_mode_push_drops_the_conformer`. Fail at start.
- 5: `test_cure_adoption.py::test_an_old_timeout_row_replays_and_counts_with_a_new_stall` (one old
  row + one new stall reach cap 2), `::test_one_stall_alone_does_not_reach_the_cap`. Fail at start.
- 6: the old row's replay is asserted inside the cap test above (fails at start only through the
  new stall). `test_ts_fallback.py::test_an_old_graft_timeout_row_still_stops_the_node` guards the
  fallback's old-row mapping; it was added after the start run and describes unchanged behaviour, so
  it is not a fail-then-pass test.

Passing at the start too, because the behaviour already held there (guards, not fail-then-pass):
`test_a_dead_worker_raises_out_of_the_ensemble_and_writes_no_row`,
`test_another_worker_error_propagates_uncached`. Species worker death
(`test_a_species_worker_death_propagates_and_writes_no_row`) was not in the start selection; the
propagation is likewise pre-existing.

## Store row counts around a stalled run (requirements 2-4)

- Ensemble, two samples, sample 1 stalls: `constrained_preopt` rows 1 (the good sample only),
  `rows_created` 1; after the rerun 2, and the rerun made 1 optimizer call.
- Graft stall: 0 `constrained_preopt` rows. Dead worker: 0 rows (graft), 1 row (the graft's, when
  a member's worker dies).
- Species, one conformer stalls: `geometry_opt` rows = calls - 1; the rerun makes 1 call and the
  count reaches calls. Every conformer stalling, or a worker death on call 0: 0 rows.

## Requirement 1: removed or rewritten deadline tests

`test_deadline.py`, removed (the mechanism they test is deleted):
- `test_a_stalled_loop_is_interrupted_near_the_budget`: no in-process interrupt; the worker's
  `test_r30_5_every_stall_shape_is_killed_in_time` covers stalls.
- `test_a_loop_that_swallows_one_exception_is_still_interrupted`: no re-send exists.
- `test_a_broad_except_exception_cannot_swallow_it`: no asynchronous exception exists.
- `test_no_exception_arrives_after_a_block_that_finishes_in_time`, `..._that_raises`,
  `test_no_exception_arrives_after_a_timeout`: no watchdog thread to leak.
- `test_none_starts_no_watchdog`: no `deadline` context.
- `test_the_budget_scales_with_load_up_to_the_cap`: `effective_budget_s` deleted.
Kept: the invalid-budget refusal (now on `validate_budget`) and the import test.

`test_ts_ensemble.py`: `SpinRelax` removed; `test_the_cached_timeout_is_a_cache_hit` removed
(stalls are not cached; old rows are covered under 5/6); `test_a_loaded_host_records_the_effective_budget`
removed (no budget scaling); `test_the_budget_is_not_part_of_the_stage_key` became
`test_the_ignored_budget_warns_and_changes_no_row`; `test_the_default_budget_and_a_none_budget`
became `..._do_not_warn`; the stalled-pre-relax test now uses a real stalling child.
`test_ts_ensemble_guards.py`: timeout stubs became `stall_stubs.StallingRelax`;
`test_a_cached_run_reaches_the_same_cap` became `test_a_rerun_retries_the_stalls_and_reaches_the_same_cap`.
`test_ts_fallback.py`: `TimeoutRelax` and `test_a_graft_pre_relax_timeout_stops` replaced (stall,
death, old-row tests).
`test_prerelax_frames.py`: the `stall` frame case removed (a stall writes no row).
`test_geometric_worker.py`: `test_default_process_is_inline_and_starts_nothing` became
`..._is_the_worker_...`; equality runs now name `process="inline"`.
`test_scratch_cwd.py` names `process="inline"` (it tests the inline sandbox).

## R41 edge cases

`optimize/test_geometric_worker.py::test_r41_a_killed_worker_leaves_no_temp_dir_and_complete_frames[busy_loop|sigkill]`:
the parent's `TMPDIR` is empty afterwards; one complete frame per answered evaluation. Fails at start.

## Requirement 7

CHANGELOG `[Unreleased]` "Changed", first two entries (R56 result change with the slice 05 audit
figures 98/128 calls, 2.51 Å, 0.015977/0.022438 Eh; removed guard).
Provenance: `test_r56_worker_rows_are_marked_with_their_threads[worker|inline]`. It passes at the
start too: slice 05 already recorded the field. No key or keyed option changed.

## Requirement 8: checks

| command | exit | result |
|---|---|---|
| `uv run ruff check .` | 0 | clean |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 974 files |
| `uv run mypy` | 0 | 97 files |
| `uv run pytest -p no:cacheprovider -q -rs` (at `6760cc6`'s content) | 0 | 3221 passed, 203 deselected, 0 skipped, max RSS 359896 kB |
| same, before `6760cc6` | 0 | 3220 passed |
| `uv run pytest -m "integration and xtb" ... --junitxml` (Tier X) | 0 | junit tests=6, failures=0, errors=0, skipped=0; RSS 189484 kB; 121 s |
| `uv run pytest tests/unit/optimize/test_geometric_worker_gfn2.py -m xtb` | 0 | 1 passed, RSS 138672 kB |

Host checks (`free -g`, `pgrep`, own calls before the engine runs): 8 GiB available each time, no
eta pytest/worker/xtb process (floor 4 GiB; peak RSS stayed under 2 GiB). `ETA_RXNCAT_XTB` set,
`TMPDIR` on disk, timeout 3600. After the suite `pgrep -af "_geometric_worker|stage/bin/xtb"`
printed no process.
`test_t4_flexible_helpers.py` passed in the full suite.

## Touches extension (lead ruling A, qitem-20261129070254-f64d047d1c95f061)

The three files added to `hacf_touches` were the only other users of `deadline`. Their exact diff:
`git diff 8758926 bca8ef6 -- tests/e2e/`. Content: `t4_flexible.py` drops the `deadline` wrapper,
the `budget_s` parameter and the `_deadline` import, catches `OptimizerStallError` and records
`graft_pre_relax_stall` (`STALL_REASON`; `TIMEOUT_REASON` kept for the old records and the
synthetic gate test); the helper test's looping stub became a stall-raising stub, the `5.0` call
dropped it, `import time` went; `test_t4_flexible.py` changes one docstring sentence. Gate names,
verdict logic, the record's `budget_s` field, fixtures and record shapes are unchanged.

## Deviations and residue for the audit

1. The in-memory stall record is a new additive field `TSEnsembleRun.stalls` (`PreRelaxStall`);
   `TSEnsembleExclusion` (core, outside touches) is unchanged. `PreRelaxStall` is not exported from
   `eta_rxncat.orchestrator` (`__init__.py` is outside touches).
2. A species imaginary-mode push drops the conformer `optimizer_stall` if either direction stalls,
   even if the other converged (`_push` now returns a reason string on failure).
3. `run_constrained_point` on a stall raises `OptimizationFailedError` naming `optimizer_stall`
   (it raises that for every `optimize` failure); it writes no row. Not named by the slice.
4. A dead worker's fallback attempt records wall time 0.0 (graft) or the graft's wall (ensemble);
   exit code is not carried into `FallbackRecord`.
5. A stalled sample's `SampleKeys.pre_relax_key` names a row that does not exist (until a rerun).
   `tests/e2e/v070.py:412` and `review/export.py:477` look rows up by that key; neither was
   exercised on a stalled run here (outside this slice; slices 11 and 14 should check).
6. `_geometric_worker.py:129` still has a comment about an asynchronous deadline signal (outside
   touches).
7. `hypergraph_updater.py` ran once (after `bca8ef6`, before `6760cc6`, which changes one test
   file). It marked cli, core, hw_probe and store dirty because their file lists name
   `architecture.yml`. Its `unmapped` list holds the mission files, two untracked
   `.claude/settings.local.json.bak-*` files and untracked `spec/archive`/`spec/process` paths.
8. Ledger descriptions (no file lists changed): selectivity 1616 -> 1401, species_runner
   1698 -> 1692, optimize 1492 -> 1500.
9. A tooling note: one test file (`test_scratch_cwd.py`) was edited by a scratch script run with
   `python3 <path>`, not by Write/Edit.
