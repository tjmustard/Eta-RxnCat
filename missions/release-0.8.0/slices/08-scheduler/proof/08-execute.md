---
slice: OPR.0.8.0.8
candidate_sha: 91aaac7
artifact_type: guard
verdict: NOT-CLEAR
money_evidence: "builder evidence only, partial: R59 keying committed; pytest
  3348, ruff, format, mypy exit 0; scheduler.py blocked, RunPlan lacks the
  candidate and the selectivity kind"
---

# Execute proof (partial, blocked again): OPR.0.8.0.08 scheduler

Builder record, not a QA verdict. Start `b08e08c`. Code commits `03bbac5` (first build: R53, run
lock) and `91aaac7` (resume: R59 keying, provider, lazy engine group).

## First build (at `03bbac5`)

- Index `ok`. R53 complete: `core/run_plan_models.py` field `FiniteFloat | None` plus validator;
  `energetic_span.py` diff limited to the `result()` default and the docstring sentence. Tests
  `test_refused_result_without_delta_g_round_trips_as_null`,
  `test_missing_delta_g_without_a_refusal_is_refused`, `test_refusal_missing_state`,
  `test_refusal_non_finite_input`, `test_refusal_non_finite_reaction_free_energy`.
- Run lock `orchestrator/_runlock.py` with `test_scheduler_runlock.py`. The acquire/release order
  around the store needs `run_plan` and is untested.
- ruff, format oracle, mypy exit 0; `uv run pytest` exit 0, 3296 passed, 203 deselected.

## Resume (at `91aaac7`)

### Built

- `Engine.keying(stage, **runtime) -> EngineKeying(stage, identity)` on base, `rdkit_ff`,
  `xtb_subprocess`, `pyscf_gpu_cpu`, `FairchemEngine` (UMA, eSEN) and `mace`. Each engine's pure
  checks moved into classmethods that `__init__` and `keying` both call.
- `species.build_engine` reads a private `ContextVar`, unset by default. `LazyEngine` and
  `LazyEngineGroup` (memo on stage JSON and sorted runtime; `scope()`; `release()` per R9).

### Keying equality (`tests/unit/engines/test_engine_keying.py`)

Each row compares stage, identity and the stage keys of five kinds against a constructed engine.

| Engine | Tests | Loader | Hashed files |
|---|---|---|---|
| rdkit_ff | `test_rdkit_keying_matches` (4) | none | none |
| xtb_subprocess | `..._fake_binary` (3), `..._provisioned_binary` | none (`--version`) | none |
| pyscf_gpu_cpu | `test_pyscf_keying_matches_cpu` (7), `..._gpu_constructed_engine` (2) | faked GPU | none |
| uma_direct, esen_omol25 | `test_fairchem_keying_matches` (2), `..._without_references` (2) | stubbed `_load` | fake route-B files |
| uma_direct, esen_omol25 | `test_fairchem_keying_hashes_the_cached_files` (2), UMA env | stubbed `_load` | cached `uma-s-1p2p1.pt`, `esen_sm_conserving_all.pt` and their registry reference files |
| mace | `..._real_weights` | stubbed `_load_model` | `~/.cache/eta-rxncat/mace/2023-12-03-mace-128-L1_epoch-199.model` |
| mace | `..._stubbed_weights` | stubbed | faked pinned hash |

- `test_every_registered_engine_overrides_keying`, `test_base_keying_refuses_and_never_constructs`.
- `test_keying_refuses_what_the_constructor_refuses` (17 cases: same type and message).
- `test_keying_never_loads_or_touches_torch_or_the_gpu` (loaders and `gpu_modules` raise;
  `torch`, `cupy`, `mace`, `gpu4pyscf` unimportable).
- UMA env: `test_fairchem_registry_and_keying_import_no_torch` (fresh interpreter),
  `test_registry_matches_fairchem_s_own`.
- Lifecycle: shared engine per request, build on first evaluate, any other attribute builds,
  weakref of the real engine dead after release, `close()` called, pools emptied (faked),
  `build_engine` unchanged outside and after a scope.
- `test_all_hit_rerun_constructs_nothing`: through `run_species` with a counting rdkit_ff, **not**
  through `run_plan`. The R59 task box stays unticked until that test exists.

### Checks

- `uv run ruff check .` exit 0 (re-run by the pre-commit hook after a one-line docstring fix)
- `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0
- `uv run mypy` exit 0 (99 source files)
- `timeout 595 uv run pytest -q -p no:cacheprovider` (TMPDIR, ETA_RXNCAT_XTB) exit 0:
  3348 passed, 4 skipped (the four fairchem tests), 203 deselected
- `CUDA_VISIBLE_DEVICES= .venv-accept-uma/bin/python -m pytest -m "" test_engine_keying.py -k
  "fairchem or registry"` exit 0: 8 passed, none skipped. Real checkpoints were hashed, not loaded.

## Blocker

`scheduler.py` cannot be built as written: `RunPlan` lacks two inputs the SPEC needs.

1. "TS nodes run the TS ensemble path: plans made by `plan_from_candidate` call
   `run_ts_with_fallback` (`orchestrator/ts_fallback.py:263`) unchanged". That function takes an
   `EnumeratedCandidate` (`ts_fallback.py:268`) and reads its `records` (graft close contacts,
   mapped forming bonds and core; `ts_fallback.py:247-257, 353-358`). `RunPlan`
   (`core/run_plan_models.py:206-235`) holds no candidate and no graft record, and
   `plan_from_candidate` returns only a `RunPlan`. `run_plan(plan, store)` cannot obtain one.
2. "The selectivity scoring and the typed rule evaluation reuse `score_selectivity`
   (`selectivity.py:110`)". It requires `kind` (`ee` | `de` | `regio`). No field of `RunPlan`,
   `ReactionGraph` or `PathwayPruningRule` holds it; the Tier 4 YAMLs state `selectivity: kind: de`
   and `harness_to_plan` drops it. `SchedulerRun.selectivity` records the kind.

## Not done

`scheduler.py`, `refine.py` stub, `__init__.py` exports, golden and variant tests, R10
enumeration, G8 oracle, `member_gates_for` (R58), the Phase C call (R54), R50, the lock order test,
the `run_plan` all-hit test, ensure-node, the updater (still deferred to run once over the whole
slice; core and engines compression go with it).

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
