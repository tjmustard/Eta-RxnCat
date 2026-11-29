---
slice: OPR.0.8.0.10
candidate_sha: 69f13ab
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: C=40, every kill resumed to the
  byte-equal projection with no orphan; added level adds only single_point rows;
  full pytest 3507 passed; ruff, format oracle, mypy exit 0"
---

# Slice 10 execute proof: kill-and-resume and incremental stages

Start `dda0f08`. Code commit `69f13ab`. Tests only; no product code changed.

## Files

- `tests/unit/orchestrator/test_resume_toy.py`: toy plan, `ResumeEngine`, `child_main` (no tests).
- `tests/unit/orchestrator/test_resume.py`: 5 tests, all in the default suite.

Toy plan: tiers 1 and 2; typed rule `gap` (prunes `Dx`); species fallback on node `S`
(rank 1 dimethyl ether fails `optimization_failed`, rank 2 ethanol chosen); `single_point`
refinement `high`; cycle `c` (computed span, arithmetic only: both states hold R and TSn).
Species run on RDKit UFF through geomeTRIC in `worker` mode; TS nodes use the scripted stubs.
Engine: fake, through `_engine_factory`. The kill is `os.kill(os.getpid(), SIGKILL)` on entering
call k, in a `python -I -c` child with eta from `worker_client.source_root()`.

## Requirements 1 and 2: the sweep

`timeout 900 uv run pytest tests/unit/orchestrator/test_resume.py -s -q` at `69f13ab`, exit 0,
5 passed in 66.36 s. C=40 in 15 tasks. Sweep wall 62.9 s (40 runs, 1.17-1.96 s per k, kill plus
resume). P sha256 `5397c72df857d562e4fe110d3fa32f966d1d6b4c10748c59e04227f1a93f676b`.
Every row: resumed projection byte-equal to P (so the same sha256), lock acquired after the kill,
`0 <= extra <= task_calls`, no orphan.

| k | extra | task calls | children at kill | orphans | projection sha256 (prefix) |
|---|---|---|---|---|---|
| 1-4 | 0,1,2,3 | 4 | 1 | 0 | 5397c72d |
| 5 | 0 | 1 | 1 | 0 | 5397c72d |
| 6 | 0 | 3 | 1 | 0 | 5397c72d |
| 7 | 0 | 1 | 1 | 0 | 5397c72d |
| 8 | 0 | 2 | 1 | 0 | 5397c72d |
| 9 | 0 | 3 | 1 | 0 | 5397c72d |
| 10 | 0 | 2 | 1 | 0 | 5397c72d |
| 11 | 0 | 3 | 1 | 0 | 5397c72d |
| 12 | 0 | 3 | 1 | 0 | 5397c72d |
| 13 | 0 | 1 | 1 | 0 | 5397c72d |
| 14 | 0 | 2 | 1 | 0 | 5397c72d |
| 15 | 0 | 3 | 1 | 0 | 5397c72d |
| 16 | 0 | 2 | 1 | 0 | 5397c72d |
| 17 | 0 | 3 | 1 | 0 | 5397c72d |
| 18 | 0 | 2 | 1 | 0 | 5397c72d |
| 19 | 0 | 2 | 1 | 0 | 5397c72d |
| 20-35 | k-20 (0..15) | 16 | 1 | 0 | 5397c72d |
| 36 | 0 | 1 | 1 | 0 | 5397c72d |
| 37-40 | 0 | 1 | 0 | 0 | 5397c72d |

Orphan check: the child writes its live children to a file before the kill; the parent then scans
`/proc` for 2 s for (a) any process with that ppid and (b) any `eta_rxncat._geometric_worker`
command line that was a recorded child or carries the run's environment marker.
`test_the_orphan_check_sees_a_survivor` is its negative control. After the suite,
`pgrep -af "[_]geometric_worker; main|[f]rom test_resume_toy"` found nothing (exit 1).

## Requirement 3: refusal

Second run while a held child owns the store: `StoreInUseError` in 0.0008 s, 0 engine calls.

## Requirement 4: added level

`high` completed, then `high` + `extra` (a second `single_point`): opt/freq hits 8, misses 0,
4 new engine calls, all on `extra`. The one non-`cached` old task replays S's stored rank-1
failure (status `failed`, 0 calls, 0 rows).

| stage kind | rows before | rows after |
|---|---|---|
| conformer_search | 3 | 3 |
| constrained_preopt | 4 | 4 |
| frequency | 4 | 4 |
| geometry_opt | 4 | 4 |
| single_point | 4 | 8 |
| ts_opt | 6 | 6 |

## Requirement 5: required checks (after the last code edit)

| Command | Exit | Result |
|---|---|---|
| `uv run ruff check .` | 0 | All checks passed |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1010 files already formatted |
| `uv run mypy` | 0 | no issues in 101 source files |
| `timeout 3600 uv run pytest --durations=8` (TMPDIR, ETA_RXNCAT_XTB set) | 0 | 3507 passed, 4 skipped, 203 deselected, 317.27 s; sweep test 57.72 s |

Bounded runtime: the full sweep is under 120 s, so it runs every k in the default suite; no
`slow` marker, no sample, `pyproject.toml` unchanged.

## Ledger

`ensure-node --from-spec`: exit 0, "no change" (glob already on the node; `pyproject.toml` and the
ledger path skipped as owned elsewhere); node files unchanged (8 entries). No description edit, so
no compression was needed. Updater run once after `69f13ab`:
`hypergraph_updater.py --from-diff dda0f08 --apply --slice OPR.0.8.0.10 --json`, exit 0;
dirty `eta_rxncat_scheduler`, `eta_rxncat_species_runner` (its `tests/unit/orchestrator/**` glob);
radius adds `eta_rxncat_integration`, `eta_rxncat_selectivity`; no lore stale candidates.
`unmapped`: this slice's three mission files, plus untracked `.claude/*.bak-*`, `spec/archive/**`
and `spec/process/**` entries that predate the slice.

## For the auditor

1. **G4 (cached wall times).** No TS fallback in the toy plan; the SPEC asks only for a species
   fallback. A scratch probe (not committed) on `toy_plan(endo=("two_imag", "seed"))`: separate
   stores gave unequal projections (rank-2 `wall_time_s` 0.000203 against 0.000224), the same store
   gave equal ones, and they were equal with the fallback records removed. So "a resumed run equals
   an uninterrupted run in another store" does not hold for a plan with a TS fallback.
2. A run killed during an optimization leaves its `eta-geometric-worker-*` directory in `TMPDIR`
   (seen under the sweep's per-k folders). No process survives. The harness sets the child's
   `TMPDIR` to the per-k folder.
3. "Task" for the extra-call bound is the scheduler task (one stage kind of one runner call), read
   in execution order by a test spy on `_Scheduler.emit`; `run_plan` gained no flag.
4. The kill lands in the run process on entering an engine call, so a live worker is waiting or
   idle at that moment; a kill while the worker itself is computing, or of the worker alone, is not
   swept (the SPEC defines the kill points by engine-call index).
