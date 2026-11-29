---
id: OPR.0.8.0.19
slice: 19-scheduler-export-records
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Make SchedulerRun carry the per-node review data the RunData exporter needs (TS ensembles, sample keys, species stage keys, frequency dispositions, engine identities, stall records), additively and outside result_projection, before refinement and export use it."
depends_on: [OPR.0.8.0.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/core/__init__.py, "tests/unit/core/test_run_plan_models*.py", src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/species.py, "tests/unit/orchestrator/test_scheduler*.py", "tests/unit/orchestrator/test_species*.py", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Scheduler records for export

## Intent

Make `SchedulerRun` carry what the RunData exporter needs to give TJ's Phase 3 page the v0.7.0
per-node review content (TS ensembles, per-sample keys, species stage keys, frequency dispositions,
engine identities, stall records), additively and outside `result_projection`, before slices 09
and 11 use it (mission R61; slice 11 BLOCKED report `qitem-20261129123538-85c3c3cc…`).

Context the builder needs:
- **Why** (read the code at `d8a6d40`): `SchedulerRun` (`core/run_plan_models.py:475`) and
  `GraphNodeResult` (:412) hold no per-sample keys, ensembles, dispositions or full engine identity.
  - The scheduler (`orchestrator/scheduler.py` `run_ts_node` :689, `run_candidate_node` :753)
    keeps only `run.ensemble` and a wall time from `TSEnsembleRun` (`ts_ensemble.py:150-175`). It
    discards `samples` (`SampleKeys`, :106), `stalls` (`PreRelaxStall`, :126) and
    `stall_cap_reached_bool`.
  - `species.py:549` turns `OptimizerStallError` into `optimizer_stall` and drops its
    `budget_kind`, `budget_s` and `last_gap_s` (`optimize/errors.py:81`).
  - A stall writes no row, and the store (`store/artifact_store.py` `get`) returns payloads only,
    so the store cannot supply any of this later.
- **Core additions** (`core/run_plan_models.py`; all `CoreModel`, codes are `_Code`, floats
  finite; exported from `eta_rxncat.core`):
  - `SampleKeyRecord(index: NonNegativeInt, source: _Code, pre_relax_key: str | None = None,
    ts_opt_key: str | None = None, frequency_key: str | None = None)`, mirroring `SampleKeys`.
  - `FrequencyDispositionRecord(frequency_key: str, kind: Literal["kept", "superseded_by_push",
    "dropped"], reason: _Code | None = None, superseded_by_key: str | None = None)`, mirroring
    `species.FrequencyDisposition` (:352).
  - `StallRecord(node_id: str, template_id: str | None, level_id: str, stage_kind:
    Literal["constrained_preopt", "geometry_opt"], sample_index: NonNegativeInt | None, code:
    _Code, budget_kind: Literal["startup", "inactivity"], budget_s: FiniteFloat, last_gap_s:
    FiniteFloat, wall_time_s: FiniteFloat | None)`.
    - `sample_index` is the TS sample, or the species conformer id.
    - `wall_time_s` is `PreRelaxStall`'s; `None` for a species stall, whose error has none.
  - `TSUnitRecord(node_id: str, template_id: str, level_id: str, engine: EngineIdentity,
    optimizers: list[OptimizerIdentity] = [], fallback: FallbackRecord, ensemble: TSEnsemble |
    None = None, samples: list[SampleKeyRecord] = [], stall_cap_reached_bool: bool = False)`.
    - There is one per TS template attempted at a level.
    - `fallback` is **always** the walk's full record, including the all-chosen case that
      `GraphNodeResult.fallback` (slice 08, unchanged) leaves `None`.
  - `SpeciesUnitRecord(node_id: str, template_id: str, component_index: NonNegativeInt,
    level_id: str, engine: EngineIdentity, optimizers: list[OptimizerIdentity] = [],
    stage_keys: dict[str, list[str]] = {}, frequency_dispositions:
    list[FrequencyDispositionRecord] = [])`.
    - There is one per bound component run at a level.
    - `stage_keys` is the runner's `keys` (stage kind → keys in run order).
  - `SchedulerRun` gains `ts_units: list[TSUnitRecord] = []`, `species_units:
    list[SpeciesUnitRecord] = []` and `stalls: list[StallRecord] = []`.
    - Validators: `ts_units` are unique on `(node_id, template_id, level_id)`, `species_units`
      on `(node_id, template_id, component_index, level_id)`, and every unit's and stall's
      `node_id` is a key of `nodes`.
    - All three lists are sorted by those keys (stalls by `(node_id, level_id, stage_kind,
      sample_index)`), so the record stays canonical.
    - The selectivity "Infinity" serializer (R50) is unchanged.
  - Every existing `SchedulerRun` JSON (empty new lists) round-trips unchanged.
- **Species stalls** (`orchestrator/species.py`):
  - At :549 keep the error's fields: `SpeciesResult` gains `stalls: tuple[SpeciesStall, ...] =
    ()` (conformer id, `budget_kind`, `budget_s`, `last_gap_s`).
  - `EnsembleEmptyError` raised by `run_species` carries the same tuple as an attribute
    `species_stalls` (default `()`), so the drop-all path loses nothing.
  - `run_species`'s public signature and every row and key are unchanged (R32: stalls stay
    uncached).
- **Scheduler** (`orchestrator/scheduler.py`): fill the three lists in Phases A and B.
  - Engine identity comes from the level group's `keying` (R59), never by constructing.
  - Optimizer identities come from the optimizers the runner used.
  - `samples`, `stalls` and `stall_cap_reached_bool` come from `TSEnsembleRun`; the candidate path
    uses `run_ts_with_fallback`'s returned run.
  - A unit is recorded on a cache hit too: an all-hit rerun's lists equal the first run's, except
    `stalls`, which an all-hit rerun cannot have because stalls are uncached.
  - Slice 09's refinement kinds fill the same records at their refine level (slice 09 depends on
    this slice).
- **`result_projection` (R28) is unchanged:** it excludes `ts_units`, `species_units` and `stalls`
  (stall numbers are run-only and the rest is review data whose keys `tasks[*].stage_keys` already
  carry). Test: the projection of a run equals the projection of the same run with the three lists
  emptied, so G4, G10 and slice 10's byte comparisons are untouched.
- **Tests** (offline, fake engine through `_engine_factory`):
  - Each validator, passing and refusing.
  - The JSON round trip with every new field set.
  - A toy run fills one TS unit (ensemble, samples and full fallback, including an all-chosen one)
    and one species unit (keys, a `superseded_by_push` disposition).
  - A fake stalling worker gives one TS `StallRecord` with `wall_time_s`, and a species stall gives
    one with `wall_time_s` None, including on the `EnsembleEmptyError` path.
  - An all-hit rerun's unit lists equal the first run's.
  - The projection test above.
  - Every slice 08 test and stage key is unchanged.
- **Ledger:** scheduler (≤ 1500); core is above 1700, so compress it first (before and after counts
  in the proof); species_runner (≤ 1700).
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Edit files with Write/Edit only (no heredoc or inline-script file writes).
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** Every cited record, runner and scheduler site was read at `d8a6d40`, and each new
field mirrors a value a runner already returns. Residual: `TSEnsemble` sizes in the record for
large ensembles (measured in the proof; not gated).

## Mini-requirements

1. The six core models and the three `SchedulerRun` lists exist as named, with their validators,
   sorted and canonical; old records round-trip unchanged.
2. The scheduler fills one unit per (node, template, level) and per (node, template, component,
   level), on hits too, with keying identities and full fallback records.
3. Species and TS stalls are recorded with their budget fields, including on the
   `EnsembleEmptyError` path; nothing about a stall is cached.
4. `result_projection` is unchanged and ignores the three lists.
5. No stage key, row, `run_species` signature or slice 08 test changes; the default suite is
   green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] Core models and validators; exports.
- [x] `species.py` stall fields; scheduler filling the lists.
- [x] Tests.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change any stage key, store row, keyed option, `GraphNodeResult`, `TaskOutcome` or
  `result_projection`.
- **DO NOT** construct an engine to read an identity, or cache a stall.
- **DO NOT** change `run_species`'s, `run_ts_with_fallback`'s or `run_plan`'s public signature.

## Proof contract

- [ ] The model table against this SPEC, field by field (requirement 1).
- [ ] The toy-run unit dump and the all-hit equality (requirement 2).
- [ ] The stall test ids and dumps (requirement 3).
- [ ] The projection test (requirement 4).
- [ ] Slice 08's test ids green, and the required checks exit 0 (requirement 5).

## Source material

- Mission R16, R28, R32, R50, R57, R59, R61; slice 11 BLOCKED report
  `qitem-20261129123538-85c3c3cc…`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.8 (the scheduler).
<!-- END HACF GENERATED: current-state -->
