---
slice: OPR.0.8.0.19
candidate_sha: 1ad0cc7
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ts/species units and stalls filled on
  toy runs, all-hit equality; full pytest 3468 passed; ruff, format oracle, mypy
  exit 0"
---

# Execute proof: OPR.0.8.0.19 Scheduler records for export

Builder record, not a QA verdict. Start `bb5ee3b`; code commit `1ad0cc7`.

## Model table (requirement 1), `core/run_plan_models.py`, exported from `eta_rxncat.core`

All are `CoreModel`.

| Model | Fields (as built; equal to the SPEC) |
|---|---|
| `SampleKeyRecord` | `index: NonNegativeInt`, `source: _Code`, `pre_relax_key`, `ts_opt_key`, `frequency_key: str \| None = None` |
| `FrequencyDispositionRecord` | `frequency_key: str`, `kind: Literal[kept, superseded_by_push, dropped]`, `reason: _Code \| None = None`, `superseded_by_key: str \| None = None` |
| `StallRecord` | `node_id: str`, `template_id: str \| None`, `level_id: str`, `stage_kind: Literal[constrained_preopt, geometry_opt]`, `sample_index: NonNegativeInt \| None`, `code: _Code`, `budget_kind: Literal[startup, inactivity]`, `budget_s: FiniteFloat`, `last_gap_s: FiniteFloat`, `wall_time_s: FiniteFloat \| None` (no defaults) |
| `TSUnitRecord` | `node_id`, `template_id`, `level_id: str`, `engine: EngineIdentity`, `optimizers: list[OptimizerIdentity] = []`, `fallback: FallbackRecord`, `ensemble: TSEnsemble \| None = None`, `samples: list[SampleKeyRecord] = []`, `stall_cap_reached_bool: bool = False` |
| `SpeciesUnitRecord` | `node_id`, `template_id: str`, `component_index: NonNegativeInt`, `level_id: str`, `engine`, `optimizers = []`, `stage_keys: dict[str, list[str]] = {}`, `frequency_dispositions: list[FrequencyDispositionRecord] = []` |
| `SchedulerRun` (+) | `ts_units`, `species_units`, `stalls`, each default `[]`; validators: canonical order, units unique, every `node_id` in `nodes` |

The SPEC's mini-requirement 1 says "six core models"; it names five new ones, plus the three
`SchedulerRun` lists. Tests: `tests/unit/core/test_run_plan_models_units.py` (each validator
passing and refusing, round trip with every field set, a record without the lists unchanged).

## Toy-run units and the all-hit equality (requirement 2)

`scratchpad/dump_units.py` on the toy plan and fake engine; keys cut to 12 characters, the
ensemble summarised.

```
TS unit {"node_id":"TSn","template_id":"TSn1","level_id":"low","engine":{"name":"xtb_subprocess","version":"fake-1","model":null},
 "optimizers":[{"name":"geometric","version":"1.1.1"},{"name":"prfo","version":"src-0123456789abcdef"}],
 "fallback":{"node_id":"TSn","attempts":[{"template_id":"TSn1","rank":1,"outcome":"chosen",...}],"chosen_template_id":"TSn1","stop_reason":null},
 "samples":[{"index":0,"source":"seed","pre_relax_key":null,"ts_opt_key":"044ccacbc6e5","frequency_key":"7a779fd32d92"},
  {"index":1,"source":"fragment_embed:0","pre_relax_key":"f23a9ca52069","ts_opt_key":"a382eccc9553",...},
  {"index":2,"source":"perturb:0","pre_relax_key":"0f6ce26c268d","ts_opt_key":"997b839bc249",...}],
 "stall_cap_reached_bool":false,"ensemble":{"members":1,"excluded":[],"G_pathway_hartree":-99.838781...}}
species unit {"node_id":"R","template_id":"t1","component_index":0,"level_id":"low","engine":{...},
 "optimizers":[{"name":"geometric","version":"1.1.1"}],
 "stage_keys":{"conformer_search":["7d954b021c91"],"geometry_opt":["5be8afc0018a"],"frequency":["c38addff7070"],"single_point":[]},
 "frequency_dispositions":[{"frequency_key":"c38addff7070","kind":"kept","reason":null,"superseded_by_key":null}]}
ts equal True
species equal True
rerun stalls [] constructed 0
record bytes 11771 ensemble bytes 1861
```

Size (the Confidence Mandate's residual, not gated): on the toy record the two ensembles are 1861
of 11771 bytes, one summed member each. No large-ensemble record was measured.

Tests in `tests/unit/orchestrator/test_scheduler_units.py`:
`test_a_toy_run_fills_one_unit_per_template_and_component`,
`test_a_pushed_species_records_the_superseded_row`,
`test_every_attempt_carries_the_walks_full_record`,
`test_an_all_hit_rerun_has_the_same_units`,
`test_a_candidate_node_records_units_from_the_returned_run`.

## Stalls (requirement 3)

```
{"node_id":"TSn","template_id":"TSn1","level_id":"low","stage_kind":"constrained_preopt","sample_index":1,"code":"pre_relax_failed:OptimizerStallError","budget_kind":"inactivity","budget_s":90.0,"last_gap_s":90.25,"wall_time_s":0.0000211}
{"node_id":"R","template_id":"t1","level_id":"low","stage_kind":"geometry_opt","sample_index":0,"code":"optimizer_stall","budget_kind":"inactivity","budget_s":90.0,"last_gap_s":90.25,"wall_time_s":null}
```

The second is the `EnsembleEmptyError` path. Tests: `test_a_ts_stall_has_a_wall_time`,
`test_a_species_stall_on_the_empty_ensemble_path` (also: the rerun retries and has no stall), and
in `test_species_stalls.py`: `test_a_stalled_conformer_is_kept_on_the_result` (no row for the
stalled key), `test_the_empty_ensemble_carries_the_stalls`, `test_a_stalled_push_is_recorded`,
`test_a_failed_pool_carries_no_stall`.

## Projection (requirement 4)

`test_the_projection_ignores_the_review_lists`: with a real stall and both unit lists filled, the
canonical projection equals that of the record with the three lists emptied. `result_projection`'s
code is unchanged (docstring only).

## Slice 08 tests and required checks (requirement 5)

- No existing test file changed: `git diff bb5ee3b --stat -- tests` lists only the three new files.
- `test_scheduler.py`, `test_scheduler_wiring.py`, `test_scheduler_runlock.py`, `test_run_plan.py`,
  `test_run_plan_candidate.py`: 125 passed. The three new files: 38 passed.
- `uv run ruff check .` exit 0; `uv run ruff format --check . --extend-exclude spec/archive
  --extend-exclude spec/process` exit 0; `uv run mypy` exit 0 (101 files).
- `uv run pytest -p no:randomly` (TMPDIR and ETA_RXNCAT_XTB set, timeout 3600): exit 0, 3468
  passed, 4 skipped, 203 deselected, 237 s. Host before it: 11 GiB available, another rig's pytest
  running. `pgrep -x xtb` afterwards: no process.
- No E2E, GPU or UMA run.

## Ledger

Descriptions via `ensure-node --description-file`, characters before to after: core 1266 to 1419,
scheduler 1363 to 1447 (cap 1500), species_runner 1697 to 1674 (compressed first, cap 1700). Core
was 1266, not "above 1700" as the SPEC says, so it needed no compression. `validate: ok`.
`ensure-node --from-spec`: no change. Updater run once after `1ad0cc7`, exit 0.

## Deviations and limits for the audit

1. Candidate nodes: only the chosen template has a `TSEnsembleRun`, so every other attempt's unit
   has the full fallback record and no ensemble or samples, and its stalls are not recorded; a
   stopped `graft_pre_relax_stall` gives the attempt code but no `StallRecord`. The SPEC names the
   returned run as the candidate path's source; recording more needs a change in `ts_fallback.py`
   (outside the touches).
2. A species run that raises (empty ensemble, dead worker) still gets a unit, with empty
   `stage_keys` and dispositions: the runner returns no keys then. `tasks[*].stage_keys` has them.
3. A worker death on a generic TS walk gives a unit without ensemble or samples.
4. `species_stalls` is carried by a new subclass `SpeciesEnsembleEmptyError` in `species.py`
   (`conformers/errors.py` is outside the touches). A pool-search empty error is re-raised as the
   subclass so every error from `run_species` has the attribute. The scheduler reads it with
   `getattr(..., ())`.
5. The three lists are left out of the JSON when empty (a `model_serializer`), so an old record
   serialises byte for byte as before.
6. The scheduler fills ensembles, samples and keys only from real `TSEnsembleRun` and
   `SpeciesResult` objects, because slice 08's tests patch the runners with plain namespaces.
7. TS units list both of the level's optimizers (geomeTRIC, P-RFO), also for a clash attempt that
   ran neither.
8. Refinement fills no units here (slice 09).
