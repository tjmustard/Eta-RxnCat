---
slice: OPR.0.10.6.9
candidate_sha: ac9cfebec49f2165e739bd2bfa788703369d7282
artifact_type: guard
verdict: CLEAR
money_evidence: old helper +3 ULP fails exactly the 12, new passes +-3 ULP and
  +2 ULP apply, fails +-2e-9; extras and no-extras suites exit 0, 0 Ir or NHC
  skips; scrub 0
---

# Builder evidence: OPR.0.10.6.9, the tests allow 1e-9 Å on the graft's alignment RMSD

Start `7dc46156fee0d74fc575984d1f8909416060bebe`, build commit `ac9cfebec49f2165e739bd2bfa788703369d7282`. Builder evidence, not a QA verdict.
Test files only, CPU only, no engine run, no dependency, no third-party code read. `<scratch>` is the builder's scratch folder.
The tests, `src/` and the plans at Start equal `147a9ea` (empty `git diff 147a9ea 7dc4615 -- src tests`), so the "old helper" is the one at `147a9ea`.

## 1. Nothing outside the five test files moved

- `git diff --stat 147a9ea -- src .github tests/fixtures tests/e2e/data tests/e2e/plans.py`: empty (0 lines).
- The build commit changes the five touched test files and the slice's own PROGRESS and SPEC records, nothing else.
- Syntax trees (`<scratch>/astcheck.py`, `ast.dump` after dropping docstrings, against `git show 147a9ea:<file>`), exit 0:
  `tests/e2e/test_plans_e2e8.py` equal, `tests/e2e/test_v080_tier4_hf13.py` equal, `tests/unit/test_five_tier_harness.py` equal.
  The three files differ from `147a9ea` in comments and docstrings only.

## 2. The helper

`tests/json_close.py`: `RMSD_ABS_TOL = 1e-9`. JSON helper: a float whose key is `alignment_rmsd_angstrom` and whose direct parent key is `metadata`,
compared as `not abs(a - b) <= RMSD_ABS_TOL` (NaN fails); lists reset the parent. Text helper: both lines match exactly
`<indent>metadata: {alignment_rmsd_angstrom: <number>}`, same indent, same check; any other line stays byte-exact. Failures name the JSON path or the line.
Docstrings of `COORD_ABS_TOL`, `RMSD_ABS_TOL`, both helpers and the comments in the three test files name the coordinates (TJ 2026-12-09) and this RMSD (TJ 2026-12-14).

## 3. The helper tests (`tests/unit/utils/test_json_close.py`)

The 22 existing tests are unedited and pass. 21 test cases are new; on the old helper (`147a9ea`, run before the helper was written) exactly the 12 "passes" cases failed
and the 9 "stays exact or fails" cases passed. After the change all 43 pass (exit 0).

| New test | Cases | Result |
|---|---|---|
| `test_rmsd_a_few_ulp_change_passes_in_a_plan_and_a_bare_state` | up and down, 1, 2, 3 ULP; under `state.metadata` and bare `metadata`; both ways round | 6 pass |
| `test_rmsd_a_2e9_change_fails_and_names_the_path` | +2e-9, -2e-9 | 2 pass (the helper fails, naming `$.state.metadata.alignment_rmsd_angstrom`) |
| `test_rmsd_nan_fails` | NaN against a number, a number against NaN, NaN against NaN | pass |
| `test_rmsd_another_metadata_float_and_conv_tol_stay_exact` | 1 ULP on `metadata.other`; 1 ULP on `conv_tol` | pass |
| `test_rmsd_the_key_outside_metadata_stays_exact` | top level; `metadata.x.alignment_rmsd_angstrom`; inside a list under `metadata` | pass |
| `test_text_rmsd_a_few_ulp_change_passes` | up and down, 1, 2, 3 ULP; both ways round | 6 pass |
| `test_text_rmsd_a_2e9_change_fails_and_names_the_line` | +2e-9, -2e-9 (line 6) | 2 pass |
| `test_text_rmsd_with_a_second_key_or_another_indent_stays_exact` | 1 ULP in a `metadata` line with a second key; the RMSD line re-indented | pass |
| `test_text_rmsd_nan_and_other_lines_stay_exact` | NaN RMSD line; 1 ULP on another float line | pass |

## 4. The mutation table

Throwaway worktree at `7dc4615` under `<scratch>`, removed afterwards; main `.venv` python with `PYTHONPATH=<worktree>/src`, `PYTHONDONTWRITEBYTECODE=1`;
`<scratch>/mutate.py` restores `align.py` from git before every row, edits the file right after `rmsd` is computed (and `Superposition.apply` for row 6),
and prints the `align.py` path (inside the worktree) and the graft's RMSD from `pure_graft_start()`. Run as one host-line job (4096 MB, host check first in the slot, exit 0).
Pytest on the three files: 207 selected, 13 deselected by the default markers.

| # | Helper | Change at the source | Graft RMSD printed | Result |
|---|---|---|---|---|
| 1 | old | none (control) | 0.08982400052411212 | 207 passed |
| 2 | old | RMSD +3 ULP | 0.08982400052411216 | 12 failed, 195 passed |
| 3 | new | none (control) | 0.08982400052411212 | 207 passed |
| 4 | new | RMSD +3 ULP | 0.08982400052411216 | 207 passed |
| 5 | new | RMSD -3 ULP | 0.08982400052411207 | 207 passed |
| 6 | new | RMSD +3 ULP and `apply()` +2 ULP on every number | 0.08982400052411216 | 207 passed |
| 7 | new | RMSD +2e-9 | 0.08982400252411211 | 12 failed, 195 passed |
| 8 | new | RMSD -2e-9 (not in the SPEC, same shape) | 0.08982399852411212 | 12 failed, 195 passed |

The 12 failing tests in rows 2, 7 and 8 are the same 12, and nothing else in the three files fails:

1. `test_plans_e2e8.py::test_regeneration_gives_the_committed_bytes[hf13_ts1b_x_graft.uma]`
2. `…[t4_mapped_selectivity_pruned.gfn2]`
3. `…[t4_mapped_selectivity_pruned.uma]`
4. `test_plans_e2e8.py::test_plan_loads_binds_and_round_trips[hf13_ts1b_x_graft.uma]`
5. `…[t4_mapped_selectivity_pruned.gfn2]`
6. `…[t4_mapped_selectivity_pruned.uma]`
7. `test_plans_e2e8.py::test_mapped_plan_first_stage_keys_equal_the_harness[gfn2]`
8. `…[uma]`
9. `test_plans_e2e8.py::test_hf13_plan_first_stage_keys_equal_the_harness`
10. `test_v080_tier4_hf13.py::test_hf13_plan_without_starts_is_the_committed_plan`
11. `test_five_tier_harness.py::test_with_the_pure_graft_the_plans_are_the_committed_yaml[gfn2]`
12. `…[uma]`

Failing assertion of each (rows 2 and 7 were rerun in the suites job to capture them, `<scratch>/mutate-assert.log`; all 12 name the RMSD and nothing else):

- Old helper, +3 ULP: 12 `AssertionError` lines, 3 from the text helper (`json_close.py:102`: line 106 for `hf13_ts1b_x_graft.uma`, line 148 twice for the
  two mapped plans; `metadata: {alignment_rmsd_angstrom: 0.08982400052411216}` differs from `…212`) and 9 from the JSON helper (`json_close.py:175`): three at
  `$.metadata.alignment_rmsd_angstrom`, and six at `$.graph.nodes[2]` or `[3].templates[0].components[0].state.metadata.alignment_rmsd_angstrom`
  (three each way round: `…212 differs from …216` and `…216 differs from …212`). Every line names the RMSD; the log does not pair each line with its test name.
- New helper, +2e-9 (`json_close.py:115` text, `:202` JSON): the same twelve locations, each `… beyond 1e-9` / `beyond 1e-9 Å` on the RMSD.
- The stage-key tests (7 to 9) fail in the check before the keys, as the SPEC says; no stage-key comparison changed.

## 5. Suites, gates, one host-line job (4096 MB, host check first in the slot, exit 0)

Run on the tree that was then committed: `git diff HEAD -- src tests` sha256 `640fdf95…c1dc6` before and after, tracked-file status identical before and after.
Environment: `TMPDIR`, `ETA_RXNCAT_XTB` set; GPU not hidden.

| Check | Command (from the project root) | Exit | Result |
|---|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 | All checks passed |
| ruff format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | clean |
| mypy | `uv run --no-sync mypy` | 0 | no issues |
| scrub | `python3 tools/publish_scrub.py` | 0 | 5353 tracked files, 0 violations |
| No-extras suite, as GitHub runs it | `UV_PROJECT_ENVIRONMENT=<scratch>/venv-noextras uv sync --frozen` (exit 0, numpy **2.5.5**), then `env -u ETA_RXNCAT_SI_DIR <venv>/bin/python -m pytest -rs -p no:cacheprovider` | 0 | 5933 passed, 84 skipped, 273 deselected, 2 warnings, 17 min 34 s |
| Main environment suite | `ETA_RXNCAT_SI_DIR=<si folder> uv run --no-sync pytest -rs -p no:cacheprovider` (numpy **2.4.6**) | 0 | 6016 passed, 1 skipped, 273 deselected, 4 warnings, 19 min 52 s |

Skips: the main suite's one skip is `tests/unit/cli/test_cli.py` (torch installed, the no-torch path can't be observed); Ir skips 0, NHC skips 0.
The no-extras suite had no SI folder, so its 84 skips are the SI-gated and extras-gated tests (60 skip-reason lines, `SI not supplied` among them).
Peak RSS of the jobs was not read (`unknown`).

## 6. Ledger and blast radius

- `hyper_ledger.py ensure-node --from-spec …/09-graft-rmsd-tolerance/SPEC.md` exit 0: `eta_rxncat_scaffold` no change; `files` identical before and after
  (the other four paths are owned by `eta_rxncat_hw_probe` and `eta_rxncat_species_runner`, which it skips by design). `spec/compiled/architecture.yml` is tracked.
- `hypergraph_updater.py --from-diff 7dc4615 --apply --slice OPR.0.10.6.9 --json`, run once, exit 0: dirty `eta_rxncat_hw_probe`, `eta_rxncat_scaffold`,
  `eta_rxncat_species_runner`, the rest of the radius `needs_review`; code graph `stale_index` (widens nothing); `lore_stale_candidates` empty, no lore file changed.
  `unmapped`: the progress records, `.claude` backups and `spec/archive` paths; no invented node.

## 7. Not covered

Only GitHub's own machines can show the end result; one green run can be luck, so rows 2 to 8 carry the weight. The final gate is the lead's: the branch pushed, GitHub green, then main.
