---
slice: OPR.0.8.0.5
candidate_sha: 972f504
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: GFN2 worker == inline byte for byte;
  three stall shapes killed at 2.0 s budget; full pytest 3217 passed; ruff,
  format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.05 geomeTRIC worker, pipe protocol and inactivity watchdog

Builder record, not a QA verdict. Start `fe3a456`; code commit `972f504`.

## Requirement 2: isolation on the real launch path

- `test_child_loads_nothing_forbidden_and_the_parents_eta`: the child's modules at exit hold no
  `eta_rxncat.engines*`, torch, rdkit, fairchem, pyscf or cupy; its only `eta_rxncat` modules are
  `eta_rxncat` and `eta_rxncat._geometric_worker`; its `eta_rxncat.__file__` equals the parent's;
  its three thread variables are "4" and the parent has none set.
- `test_child_imports_the_eta_a_pythonpath_parent_imported`: a parent running a copied tree through
  `PYTHONPATH` gets a child that imports that tree.

## Requirements 3-4: stalls, slow engine, R30

Patched inactivity budget 2.0 s (test log):

| shape | elapsed (s) | gap at kill (s) |
|---|---|---|
| Python busy loop | 2.007 | 2.002 |
| libc `pause` | 2.007 | 2.002 |
| native spin (`pthread_spin_lock` twice) | 2.007 | 2.001 |

Slow engine: one call sleeps 4 s with the 2 s budget; the run converged (4.014 s) on the same child.
Startup: `test_the_startup_budget_fires_on_its_own` (budget 0.001 s, `budget_kind="startup"`).

R30 test ids in `tests/unit/optimize/test_geometric_worker.py`:
1 `test_r30_1_a_retryable_error_in_the_child_takes_the_next_step`;
2 `test_r30_2_an_exhausted_ladder_raises_as_before`;
3 `test_r30_3_any_other_error_is_a_worker_error`;
4 `test_r30_4_a_dead_worker[exit-3|sigkill--9]`, `test_r30_4_a_worker_killed_during_an_engine_call`;
5 `test_r30_5_every_stall_shape_is_killed_in_time[busy_loop|pause|spin]`;
6 `test_r30_6_the_original_exception_and_a_dead_child[engine|other|interrupt]`.

## Requirement 5: orphans, cwd, logging

- `test_a_killed_parent_leaves_no_child[engine|stalled_child]`: parent SIGKILLed; no child thread
  running within 2 s.
- `test_close_context_manager_and_disposal_leave_no_child`, `test_the_calling_thread_owns_the_worker`.
- `test_cwd_scratch_and_logging_are_untouched`: after a success, an engine error and a stall the cwd
  is the caller's and empty, TMPDIR is empty, `geometric` and root logger state unchanged.
- After the full suite: `pgrep -af '[e]ta_rxncat\._geometric_worker import'` printed nothing, exit 1.

## Requirement 6: byte equality and checks

UFF (offline, parent and child both at 4 BLAS threads, one persistent child):
`test_worker_equals_inline_byte_for_byte[plain|frozen|dihedral|exhausted|ladder|engine_error|plain_again]`
compare every evaluated geometry, the frames with accepted marks, and the outcome.

GFN2 host check, its own call just before the run: `free -g` available 8 GiB (floor 4); no eta
pytest or xtb process in the top CPU list or `pgrep`.

Command: `env TMPDIR=... ETA_RXNCAT_XTB=... /usr/bin/time -v timeout 3600 uv run pytest
tests/unit/optimize/test_geometric_worker_gfn2.py -m xtb -p no:cacheprovider -q -s -rs`: exit 0,
1 passed in 6.61 s, max RSS 138912 kB. `pgrep` afterwards matched only the calling shell.

| case | final xyz sha256 (first 16) | energy (Eh) | calls | inline == worker |
|---|---|---|---|---|
| TS1a_n core frozen | de549790a928dca6 | -22.05934900232 | 7 | geometries, frames, outcome |
| cyclopentadiene | ae9b86f15a782129 | -13.71437836886 | 6 | geometries, frames, outcome |
| ladder (maxiter 3, all fail) | n/a | -22.05922242836 | 120 | geometries, frames, outcome |

The first two hashes equal resolve's PM1 `inline@4` values.

Required checks at `972f504` content:
- `uv run pytest -p no:cacheprovider -q`: exit 0, 3217 passed, 203 deselected.
- `uv run ruff check .`: exit 0.
- `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0.
- `uv run mypy`: exit 0, 97 source files.

## Deviations for the audit

See the handoff row.
