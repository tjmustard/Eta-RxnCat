---
slice: OPR.0.8.0.8
candidate_sha: 03bbac5ac6f1a2e6e993243acf0cbc0ce33a4a83
artifact_type: guard
verdict: NOT-CLEAR
money_evidence: "builder evidence only, partial: R53 and run lock committed;
  pytest 3296, ruff, format oracle, mypy exit 0; scheduler.py blocked on R47"
---

# Execute proof (partial, blocked): OPR.0.8.0.08 scheduler

Builder record, not a QA verdict. Start `b08e08c`; code commit `03bbac5`.

## Done

- **Index:** `python3 .agents/scripts/hyper_codegraph.py index` printed `index: ok`.
- **R53:** `core/run_plan_models.py` field `FiniteFloat | None` plus validator;
  `energetic_span.py` diff is limited to the `result()` default (`0.0` to `None`, which only the
  `missing_state` and the two early `non_finite_result` returns use) and the docstring sentence.
  - Core: `test_refused_result_without_delta_g_round_trips_as_null`,
    `test_missing_delta_g_without_a_refusal_is_refused`.
  - Analyzer: `test_refusal_missing_state` (4 cases), `test_refusal_non_finite_input` (2),
    `test_refusal_non_finite_reaction_free_energy`. Finite values kept: existing
    `test_refusal_state_composition_mismatch`, `test_refusal_not_exergonic`.
  - Slice 03's published-example test file and data are not in the diff.
- **Run lock (partial task):** `orchestrator/_runlock.py` and
  `tests/unit/orchestrator/test_scheduler_runlock.py` (second run refused under 1 s, SIGKILL
  release, non-inheritance, network filesystems refused). The acquire/release order around the
  store needs `run_plan` and is not tested yet, so the task box stays unticked.

## Checks at `03bbac5` content

- `uv run ruff check .` exit 0
- `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0
- `uv run mypy` exit 0 (99 source files)
- `timeout 590 uv run pytest -q -p no:cacheprovider` (TMPDIR and ETA_RXNCAT_XTB set) exit 0:
  3296 passed, 203 deselected
- No engine, GPU or E2E command was run.

## Blocker

SPEC "Engine lifecycle (R9, R36, R47)": "one engine per level group, built lazily at the group's
first cache miss (an all-hit rerun constructs none)". The reused runners, which the SPEC tells
this slice to call unchanged, construct an engine before every first cache lookup, because the
stage key needs `engine.stage` and `engine.identity`:

- `orchestrator/species.py:297` (`_Runner.__init__`) and `:448` (`single_point`)
- `orchestrator/ts.py:255` (`_TSRun.__init__`)
- `orchestrator/ts_ensemble.py:329` (`_PreRelax`) and `:444` (identity before the seed runs)

Construction is the expensive step: `engines/_fairchem_bridge.py:157` loads the UMA predict unit
in `__init__` (after hashing the checkpoint at `:152`), and
`engines/pyscf_gpu_cpu/engine.py:214` queries the GPU in `__init__`. No engine offers its keyed
stage and identity without construction. Each runner call also builds its own engine, so "one
engine per level group" and the `_engine_factory` seam both need to reach `build_engine`
(`species.py:270`); `species.py`, `ts.py`, `ts_ensemble.py` and `engines/` are not in this
slice's touches.

## Not done

`scheduler.py`, `refine.py`, `__init__.py` exports, golden and variant tests, R10 enumeration,
G8 oracle, `member_gates_for` (R58), the Phase C call (R54), ensure-node, the updater (deferred
so it runs once over the whole slice; core compression goes with it).
