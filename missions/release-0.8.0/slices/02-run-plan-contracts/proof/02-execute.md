---
slice: OPR.0.8.0.2
candidate_sha: 7670fdd35baf9ab2d98cb59807fd803d9c5fb7f9
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only, fix round 1: full pytest 3046 passed;
  ruff, format oracle, mypy exit 0; ledger validate ok"
---

# Slice 02 builder evidence (not a QA verdict)

Start `291b666`; code commit `8e76479`; blast radius and progress commit `e88c347`.

## 1. Fields against mission §5 "Contracts" (requirement 1)

All in `src/eta_rxncat/core/run_plan_models.py`, all `CoreModel` (frozen, `extra="forbid"`).
"req" means no default. `int` types are strict. Floats refuse NaN and infinity.

| class | fields (type, default) |
|---|---|
| LevelOfTheory | id str req; engine_stage StageConfig req; engine_runtime dict[str, ScalarValue] {}; optimizer geometric\|prfo\|None None; optimizer_options dict[str, ScalarValue] {} |
| RefineLevel | level_id str req; kind single_point\|reoptimize\|ts_refine req; only_lowest_bool bool False |
| SpeciesBinding | node_id str; template_id str; component_index NonNegativeInt; smiles str (all req); seed_geometries list[MolecularState] []; conformer_options dict[str, ScalarValue] {} |
| TSTemplateBinding | template_id str req; forming_bonds list[tuple[int,int]] req; constrained_core list[int] req; expected_face tuple[int,...]\|None None; orientation_centers list[int] [] |
| TSBinding | node_id str; templates list[TSTemplateBinding]; reactant_node_ids list[str] (all req) |
| FreeSpecies | node_id str; count PositiveInt (req) |
| CycleState | node_id str req; kind intermediate\|transition_state req; free_species list[FreeSpecies] [] |
| CycleSpec | id str; states list[CycleState] (min 2); overall_reactants list[FreeSpecies]; overall_products list[FreeSpecies] (all req) |
| RunPlan | schema_version Literal[1] req; graph ReactionGraph req; levels list[LevelOfTheory] min 1; opt_level_ids list[str] min 1; refine_levels [] ; gate_level_id str\|None None; energy_level_id str\|None None; species list[SpeciesBinding] req; ts list[TSBinding] req; ensemble_options TSEnsembleOptions req; ts_fallback_bool True; cycles list[CycleSpec] [] |
| TaskOutcome | task_id str; phase A\|B\|C; node_id str; template_id str\|None; level_id str\|None; stage_kind str\|None; status computed\|cached\|pruned\|failed\|stopped\|skipped_upstream; reason_code Code\|None; stage_keys list[str]; engine_calls NonNegativeInt; rows_created NonNegativeInt (all req) |
| GraphNodeResult | node_id str; status computed\|pruned\|failed\|stopped\|unbound; template_id_used str\|None; fallback FallbackRecord\|None; g_hartree_by_level dict[str,float]; reason_code Code\|None (all req) |
| EnergeticSpanResult | cycle_id str; energy_level_id str; temperature_k float; delta_g_rxn_kcal_mol float; g_rel_kcal_mol_by_state dict[str,float]; energetic_span_kcal_mol float\|None; tdi_node_id str\|None; tdts_node_id str\|None; tdts_before_tdi_bool bool\|None; tof_span_per_s float\|None; tof_sos_per_s float\|None; x_tof_by_state dict[str,float]; refused_reason Code\|None; notes_codes list[Code] (all req) |
| SchedulerRun | schema_version Literal[1]; plan_sha256 str; eta_version str; nodes dict[str,GraphNodeResult]; tasks list[TaskOutcome]; selectivity SelectivityResult\|None; pruning list[PruningDecision]; cycles dict[str,EnergeticSpanResult]; inert_pruning_rule_ids list[str]; timings dict[str,float] (all req) |

`FallbackRecord` is already a core model (`core/enumeration_models.py:336`); it is imported. No
new model and no change to the orchestrator.

## 2. Tests (requirements 2-4), `tests/unit/core/test_run_plan_models.py`

- Validators, passing: `test_plan_valid`, `test_two_pair_cycle_accepted`, `test_defaults`,
  `test_nullable_results_accepted`.
- Validators, refusing: `test_plan_refused[0..22]`, `test_cycle_refused[0..6]`,
  `test_field_refusals[...]` (26 cases), `test_unknown_keys_refused[<model>]` (13).
- JSON round trip and export: `test_json_round_trip[<model>]` for all 13 classes.
- YAML round trip: `test_run_plan_yaml_round_trip`. `core/io.py` has a YAML reader for graphs
  only and no YAML writer, so the test uses `yaml.safe_dump` / `safe_load` + `model_validate`. No
  RunPlan file loader is added (slice 07).
- Regex: `test_code_pattern_equals_run_data` (`CODE_PATTERN` equals `review.run_data.Code`'s).

## 3. Isolation and diff (requirement 5)

- `uv run pytest tests/unit/core/test_run_plan_models.py tests/unit/core/test_core_import_isolation.py -v -p no:cacheprovider`:
  exit 0, 89 passed (88 new plus the isolation test).
- `git diff --stat 291b666 8e76479 -- src/eta_rxncat/core`: `__init__.py` +30,
  `run_plan_models.py` +441; 2 files, 471 insertions, no other core file.

## 4. Required checks (requirement 6)

| command | exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (953 files) |
| `uv run ruff format --check .` (environment item: untracked `spec/` folders) | 1 |
| `uv run mypy` | 0 (94 source files) |
| `timeout 3600 uv run pytest -p no:cacheprovider -q` (TMPDIR and ETA_RXNCAT_XTB set) | 0: 3039 passed, 202 deselected, 255 s |

The full run was made on the tree committed as `8e76479`, before the SPEC task ticks and the field
note. Host before it: 9 GiB available; one other rig's test processes (87 % and 52 % CPU). No
engine, GPU or E2E command.

Iteration: `uv run pytest tests/unit/core -q` exit 0 (651 passed). The first `ruff check .` exited
1 (21 missing test docstrings, D103); fixed.

## 5. Ledger

- `hyper_codegraph.py index`: `index: ok`, exit 0 (at the start and again before the updater).
- `ensure-node --from-spec <SPEC>`: exit 0, "skipped glob touch
  tests/unit/core/test_run_plan_models*.py" (covered by `tests/unit/core/**`).
- core `files` before: `src/eta_rxncat/core/**`, `tests/unit/core/**`, `tests/data/**`,
  `docs/prd/v0.1.0/DISCREPANCIES.md`, `spec/compiled/architecture.yml`. After: the same five plus
  `src/eta_rxncat/core/run_plan_models.py` and `src/eta_rxncat/core/__init__.py` (appended by the
  merge; both already inside the glob). Nothing dropped.
- `ensure-node --id eta_rxncat_core --description-file ...`: exit 0. Description 1687 → 1804
  (+117, under the SPEC's 150; now above the 1700 mark, under the 2000 cap).
- `hypergraph_updater.py --from-diff 291b666... --apply --slice OPR.0.8.0.2 --json`, once: exit 0.
  Dirty: cli, core, hw_probe, scaffold, store. The other 12 nodes are in the radius
  (needs_review). `lore_stale_candidates: []`.
- `unmapped`: `missions/release-0.8.0/{NOTES.md,PROGRESS.md}`, this slice's `SPEC.md` and
  `PROGRESS.md`, the two `.claude/*.bak-*` files, and untracked files under `spec/archive/` and
  `spec/process/` (names printed by the updater; not opened).
- `progress --event executed`: exit 0. `hyper_ledger.py validate`: ok, exit 0.

No paper is relied on, so README References is unchanged.

## Deviations and readings for the audit to rule on

1. **Completeness is validated on RunPlan** (§5: "every non-TS node's components and every TS node
   are bound"). The SPEC's validator list does not name it. Reading: each TS node has a
   `TSBinding`; each other node has every component of its lowest-rank template bound (lower-ranked
   templates may stay unbound). Effect on slice 07: `unbound_node:<id>` cannot be reached from a
   validated `RunPlan` (nor can `unknown_level`, from the SPEC's own list).
2. **TS rank order is validated** (§5: "rank order; the rank-1 template is bound"): the first bound
   template is the node's lowest rank and graph ranks strictly increase, which also refuses a
   repeated or empty list. This overlaps slice 07's `ts_binding_missing_rank1`.
3. "Every id resolves" also covers `reactant_node_ids`, `free_species`, `overall_reactants`,
   `overall_products` and the `component_index` range.
4. `CycleSpec` requires an even number of states (R12: `I0, T0, ..., I(n-1), T(n-1)`), so
   `I, T, I` is refused.
5. **Not validated**, because §5 does not list it: duplicate level ids, duplicate cycle ids
   (they would collide in `SchedulerRun.cycles`), duplicate species or TS bindings, a TS binding on
   a non-TS node, a species binding on a TS node, and cycle-state kind against node kind. The
   closed binder codes have no duplicate-id code.
6. Non-finite floats are also refused in the three option maps, which would not round-trip.
   `ReactionGraph` metadata and rule parameters (unchanged core models) can still hold a
   non-finite float; such a plan would not round-trip.
7. `SchedulerRun` refuses `selectivity.ratio = inf`, which `SelectivityResult` allows. ADR-0065
   (PROPOSED) writes "Infinity" in run records; the SPEC says non-finite is refused, so that was
   followed.
8. No sorted-key canonical serialiser (R24) is added; "canonical JSON" here is
   `model_dump_json` → `model_validate_json`.
9. `CODE_PATTERN` is exported from `eta_rxncat.core` beside the 13 classes. `TaskStatus` and
   `NodeStatus` are module-level aliases, not exported.
10. The last task box was ticked just before the commit and the single updater run.
11. Three commits (code, blast radius, proof), as in slice 01.

## Fix round 1 (mission R50, audit iteration 1 item 7)

Code commit `0e0c5d1`, progress commit `7670fdd`. Supersedes deviation 7 and, for
`selectivity.ratio` only, the "Floats refuse NaN and infinity" line in section 1.

- `SchedulerRun._check_finite_ratio` is dropped. `SchedulerRun._infinite_ratio`, a JSON-only
  wrap serializer on `selectivity`, writes an infinite ratio as `"Infinity"`. The module
  docstring states the exception. No field, type or default changed.
- Round trip: `test_infinite_ratio_round_trip` (the dump holds `"Infinity"`; the reload equals
  the original, ratio inf).
- Refusals: the ratio=inf case left `test_field_refusals`; it now refuses ratio NaN, ratio −inf
  and `timings` −inf, beside the existing `timings` +inf.
- Isolation: `uv run pytest tests/unit/core/test_run_plan_models.py
  tests/unit/core/test_core_import_isolation.py -q -p no:cacheprovider`: exit 0, 92 passed.
- `git diff --stat 291b666 7670fdd -- src/eta_rxncat/core`: `__init__.py` +30,
  `run_plan_models.py` +455; no other core file.

| command | exit |
|---|---|
| `uv run pytest tests/unit/core -q -p no:cacheprovider` | 0: 654 passed |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (954 files) |
| `uv run mypy` | 0 (94 source files) |
| `timeout 3600 uv run pytest -p no:cacheprovider -q` (TMPDIR and ETA_RXNCAT_XTB set) | 0: 3046 passed, 202 deselected, 293 s |

The full run was made on the tree committed as `0e0c5d1`, before the SPEC task tick. Host before
it: 9 GiB available, no engine or E2E process of this rig. No engine, GPU or E2E command.

Ledger: `hyper_codegraph.py index --if-stale` exit 0. The updater (`--from-diff 291b666
--apply`) ran twice. The first run used the wrong id, `--slice OPR.0.8.0.02`, and changed only
`last_slice` on 17 nodes. It was undone with `git restore spec/compiled/architecture.yml`, and
the run with `--slice OPR.0.8.0.2` reported "no change" with identical JSON output: the same five
dirty nodes as round 1, already committed in `e88c347`. The ledger has no diff in this round.
`hyper_ledger.py validate`: ok. `ensure-node` was not rerun (no new file; description
unchanged). `progress --event executing` and `executed`: exit 0.
