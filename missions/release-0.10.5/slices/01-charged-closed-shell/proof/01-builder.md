---
slice: OPR.0.10.5.1
candidate_sha: f4249e4fbf7ad97de0e4c6750b8802df216a669a
artifact_type: guard
verdict: CLEAR
money_evidence: full suite 5743 passed 1 skipped exit 0; 11/11 mutations caught;
  105 plan digests + 76 stage keys byte-equal Start vs end; no pin edited
---

# Builder evidence: OPR.0.10.5.1 charged closed-shell species bind and run; what is not charge-safe is refused at bind

Start `e089ec0` (resolve's batch-2 compile commit). Builder evidence, not a QA verdict. TJ Q-J1 A (12-01): charged closed-shell support in core, open shell refused. ADR-0102 is PROPOSED; no lore was edited or approved. Scratch: `<home>/.cache/eta-rxncat-tmp/r0105-01/` (scripts, records, logs); nothing from it is committed. No engine ran: every run is a fake engine or a recorder. Commands ran from the main checkout with `uv run --no-sync`.

## What changed

- `src/eta_rxncat/core/models.py`: `NEUTRAL_ONLY_ENGINES = frozenset({"mace", "rdkit_ff"})` beside `EngineTag`; exported from `core/__init__.py`. It enters no key and no digest (no stage, plan or key code reads it; only the binder does).
- `src/eta_rxncat/orchestrator/run_plan.py`: `_check_neutral_closed_shell` is replaced by `_check_charge_support` (same place in `bind_plan`, after the identity checks and before the compositions); `_node_level_ids` (opt levels, then each refinement that applies: `reoptimize` skips TS nodes, `ts_refine` runs only on them, restating `refine.applies`, which imports this module); public `node_charge_state(node)` (rank-1 template total charge; multiplicity `1 + sum(count x (m - 1))`). `bind_plan`'s docstring lists the new codes and order.
- `src/eta_rxncat/conformers/ts_sampler.py`: `NoAnchorError(ConformerInputError)`, raised by `_anchor`; `search_ts_samples`' docstring names it. A caller catching `ConformerInputError` still catches it.
- `src/eta_rxncat/orchestrator/ts_ensemble.py`: `except NoAnchorError: return fail("seed:no_anchor", seed_result)` beside the `seed:no_embedding` catch.
- `src/eta_rxncat/orchestrator/ts_fallback.py`: `"seed:no_anchor"` in `_FALL_THROUGH_REASONS`. The run-time `charged_run_not_supported_v070` check (`_check_neutral_closed_shell`, `run_ts_with_fallback`) is unchanged.
- C-7: `orchestrator/reporting.py` (`CHARGE_COLUMNS`, `_charge_cells`, `_node_rows(..., plan)`, columns appended only when a row has them, `csv_text` reads them as optional cells); `review/run_data.py` (`NetworkNode.charge`, `NetworkNode.spin_multiplicity`, both omitted while `None`; one `CHANGES` line); `review/export.py` `_network` sets them only off (0, 1); `review/schema/run_data.v1.schema.json` regenerated with `python -m eta_rxncat.review.schema` (the drift test's own command).
- Tests: new `tests/unit/orchestrator/test_charged_v0105.py` (37); amended `tests/unit/orchestrator/test_run_plan.py` (closed-code list, `RETIRED_CODES`, the charged test now binds, the open-shell test expects the v0.10.5 code).

## Refusals (all in `bind_plan` via `_check_charge_support`, before any engine call)

| Item | Code | Check | Tests |
|---|---|---|---|
| C-1 | `open_shell_run_not_supported_v0105:<node>` | `run_plan.py:454` | `test_an_open_shell_component_is_refused`, `test_an_open_shell_charged_component_is_refused_as_open_shell`, `test_run_plan.py::test_bind_plan_open_shell_is_refused` |
| C-5 | `charged_run_not_supported_v070:<node>` | `run_plan.py:459` | `test_a_candidate_plan_with_a_charged_node_is_refused_at_bind` |
| C-2 | `level_engine_neutral_only:<level>:<engine>:<node>` | `run_plan.py:465` | `test_an_opt_level_on_a_neutral_only_engine_is_refused[mace,rdkit_ff]`, `test_a_refine_level_on_a_neutral_only_engine_is_refused[single_point,reoptimize,ts_refine]`, `test_a_ts_refine_on_a_neutral_only_engine_spares_charged_species` |
| C-3 | `charged_ts_sampling_not_supported_v0105:<node>` | `run_plan.py:469` | `test_a_charged_ts_that_would_be_sampled_is_refused[openconf,etkdg,crest]`; seeds-only binds: `test_a_seeds_only_charged_ts_binds` |
| C-4 | `charged_graph_sampling_not_supported_v0105:<node>` | `run_plan.py:479` | `test_a_sampled_charged_graph_species_is_refused`; seeds-only binds: `test_a_seeds_only_charged_graph_species_binds` |
| C-6 | `graph_key_charge_conflict:<node>:<node>` | `run_plan.py:484` | `test_two_charges_of_one_graph_key_are_refused`; same charge twice binds: `test_one_charge_of_one_graph_key_twice_binds` |

C-1 accept: `test_a_charged_closed_shell_plan_binds[-1,1]`, `test_the_retired_code_is_no_longer_raised_for_a_charged_species`, `test_run_plan.py::test_bind_plan_charged_closed_shell_binds`. `charged_run_not_supported_v080` is no longer raised; it stays in the test's closed set as `RETIRED_CODES` and stays readable in `tests/unit/review/test_lenient_v070.py` (unchanged).

C-4 formal charges: `test_a_charged_smiles_species_keeps_its_formal_charge` runs the real `generate` on `C[N+](C)(C)C` (+1) and `CC(=O)[O-]` (−1) under `openconf` and `etkdg`: the molecule handed to openconf's `search_minimum` and to each ETKDG pass carries the formal charge, `sampler_used` is the requested one (no fallback), and every pool member has the charge.

Run: `test_a_charged_plan_runs_and_composes_the_barrier[-1,1]`: the G8 cycle (I + S -> T -> I + P) on water/hydroxide/H3O2− and water/hydronium/H5O2+, seeds-only TS, through `run_plan` with the species and TS runners replaced by recorders (as `test_scheduler_wiring`'s G8 test). Each runner receives the node's charge (S, P, T at ±1, I at 0); every node `computed`; span = (G_T − G_I − G_S) in kcal/mol to 1e-9, TDI/TDTS = I/T. `test_a_charged_cycle_that_does_not_balance_is_refused`: the composition sums charges (`composition_mismatch:c:overall`).

### C-2 finding (Confidence Mandate residual)

Paths that reach a force field without being a plan level, so C-2 does not apply and nothing is refused: openconf's own force-field ranking inside a SMILES species' conformer search (its `openconf_energy_window_kcal_mol` window) ranks samples from the charged SMILES molecule and reports no energy. The `rdkit_ff` engine class is built only for a level (`orchestrator/species.py` `ENGINE_CLASSES`). The ETKDG paths compute no energy. TS fragment bond orders (`ts_sampler._fragment_mol`, `DetermineBonds(charge=0)`) are the C-3 reason and are now unreachable for a charged TS.

## C-7 fields and pins

- Summary (`summary.json`, `nodes.csv`): `nodes` rows carry `charge` and `spin_multiplicity` only for a node off (0, 1); `csv_columns["nodes"]` gains the two columns only when some row has them (cells empty on neutral rows). `test_the_summary_shows_charge_only_on_charged_rows`.
- RunData export: `network.nodes[].charge` and `.spin_multiplicity`, omitted while `None`; set only off (0, 1). `Species` already carried charge and multiplicity (unchanged). `test_the_run_data_network_shows_charge_only_on_charged_nodes`. The review bundle (HTML view) is not changed.
- Pins: before building, 356 pin/snapshot tests collected in `test_dump_stability` (250), `test_case_dump_pins` (7), `test_plan_compat_v090` (11), `test_no_embedding_plan` (12), `test_plan_digest_pins` (7), `thermo/test_ts` (47), `utils/test_json_close` (22) (`--collect-only`, `ETA_RXNCAT_SI_DIR` set). None was edited; all pass in the full suite. The schema file `run_data.v1.schema.json` changed (additive, regenerated; `test_the_committed_schema_matches_the_model` passes); it is a contract file, not a record pin.

## Digest and key neutrality

Script `<scratch>/keyrec/test_keyrec.py` (pytest, `ETA_RXNCAT_SI_DIR` set): for every committed plan (`git ls-files 'tests/**/*.plan.yaml' 'tests/**/plan.json'`, 105 files: the e2e8 digest-pin set, e2e9, openconf_cu, the 10 shipped case plans, the v0.8.0/v0.9.0/v0.10.0 fixture plans) `plan_sha256` and the sha256 of the bound species, TS and level inputs (`bind_plan`); and for four fake-engine toy runs (`test_scheduler`'s default, fall-through, two-level and ETKDG plans: 62 tasks, 76 stage keys) every task's stage keys.

- Start (`e089ec0`, before any edit), twice: both exit 0; `cmp` exit 0; sha256 `68d48e7305ee0e745177f85560473701e72711d2d6ea2746ce71716832140d58`. All 105 plans loaded and bound.
- End (the committed tree): exit 0; `cmp` against Start exit 0; same sha256.

## C-8

`test_a_collinear_fragment_has_no_anchor` (the real `_anchor` on a linear fragment raises `NoAnchorError`); `test_no_anchor_is_on_the_fall_through_list`; `test_a_template_without_an_anchor_falls_through_to_the_next`: on `toy_plan(exo=("costly", "seed"))` the sampler meets the real `_anchor` failure for rank 1; attempts `[(1, fell_through, seed:no_anchor), (2, chosen, None)]`, TSx computed on TSx2, the rank-1 unit's ensemble `failed_reason == "seed:no_anchor"`, TSn computed.

## Mutations

`<scratch>/mutate.py`: one exact snippet per mutant, the slice's tests (`test_charged_v0105.py`, `test_run_plan.py`, `test_reporting.py`, `review/test_run_data.py`), restore, sha256 check. Exit 0; all five source files' sha256 match the pre-mutation record afterwards.

| Mutant | Result | Tests that failed |
|---|---|---|
| M1 open shell | CAUGHT exit 1 | `test_an_open_shell_charged_component_is_refused_as_open_shell`, `test_an_open_shell_component_is_refused`, `test_bind_plan_open_shell_is_refused`, `test_codes_are_the_closed_set` |
| M2 candidate | CAUGHT exit 1 | `test_a_candidate_plan_with_a_charged_node_is_refused_at_bind`, `test_codes_are_the_closed_set` |
| M3 neutral-only engine | CAUGHT exit 1 | `test_a_refine_level_on_a_neutral_only_engine_is_refused[reoptimize-S]`, `test_a_refine_level_on_a_neutral_only_engine_is_refused[single_point-S]`, `test_a_refine_level_on_a_neutral_only_engine_is_refused[ts_refine-T]`, `test_an_opt_level_on_a_neutral_only_engine_is_refused[mace-medium]`, `test_an_opt_level_on_a_neutral_only_engine_is_refused[rdkit_ff-uff]`, `test_codes_are_the_closed_set` |
| M4 charged TS sampling | CAUGHT exit 1 | `test_a_charged_ts_that_would_be_sampled_is_refused[crest]`, `test_a_charged_ts_that_would_be_sampled_is_refused[etkdg]`, `test_a_charged_ts_that_would_be_sampled_is_refused[openconf]`, `test_codes_are_the_closed_set` |
| M5 charged graph sampling | CAUGHT exit 1 | `test_a_sampled_charged_graph_species_is_refused`, `test_codes_are_the_closed_set` |
| M6 graph key charge conflict | CAUGHT exit 1 | `test_codes_are_the_closed_set`, `test_two_charges_of_one_graph_key_are_refused` |
| M7 refine applies rule | CAUGHT exit 1 | `test_a_refine_level_on_a_neutral_only_engine_is_refused[ts_refine-T]`, `test_a_ts_refine_on_a_neutral_only_engine_spares_charged_species` |
| M8 no_anchor catch | CAUGHT exit 1 | `test_a_template_without_an_anchor_falls_through_to_the_next` |
| M9 no_anchor allow-list | CAUGHT exit 1 | `test_a_template_without_an_anchor_falls_through_to_the_next`, `test_no_anchor_is_on_the_fall_through_list` |
| M10 summary omit rule | CAUGHT exit 1 | `test_real_records_fill_the_tables`, `test_the_files_and_the_contract_columns`, `test_the_summary_shows_charge_only_on_charged_rows` |
| M11 export omit rule | CAUGHT exit 1 | `test_the_run_data_network_shows_charge_only_on_charged_nodes` |

## Gates

- `uv run --no-sync ruff check .`: exit 0 ("All checks passed!").
- `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0 (1584 files already formatted).
- `uv run --no-sync mypy`: exit 0 (no issues in 115 source files).
- Full suite through the line: `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-01-suite --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash -c "python3 <scratch>/hostcheck.py || exit 3; export TMPDIR=<home>/.cache/eta-rxncat-tmp ETA_RXNCAT_SI_DIR=<home>/.local/share/eta-rxncat/si ETA_RXNCAT_XTB=<xtb>; /usr/bin/time -v timeout 3500 uv run --no-sync pytest -q -p no:cacheprovider"`: exit 0; host check ok (MemAvailable 14794 MiB, cooperating pids excluded, no foreign engine); 5743 passed, 1 skipped, 271 deselected; wall 21:35; peak RSS 2,759,152 kB. Main `.venv` (extras fork) only; the new test file was staged before the run.
- Earlier targeted run (orchestrator, review, `test_dump_stability`, casestudy; started before `test_run_plan.py` was amended): 1772 passed, 3 failed, the three amended tests (`test_codes_are_the_closed_set`, the old charged and open-shell tests); all three pass in the amended file and in the full suite.
- `python3 tools/publish_scrub.py`: exit 0 (5020 tracked files, 0 violations); rerun after this proof was written, before the commit.
- `hyper_codegraph.py index`: `index: ok`. `hyper_spec.py resolve`: exit 0; `hyper_gates.py mode`: interactive.
- Ledger: `ensure-node --from-spec`: exit 0, "no change" (six glob touches skipped; `ts_sampler.py`, `openconf_sampler.py`, `generate.py` owned by `eta_rxncat_conformers`/`eta_rxncat_openconf_sampler`, `engines/__init__.py` by `eta_rxncat_engines`); the node keeps its 8 `files`. `hypergraph_updater.py --from-diff e089ec0 --apply --slice OPR.0.10.5.1 --json`: exit 0; dirty `eta_rxncat_conformers`, `_core`, `_reporting`, `_review`, `_scaffold`, `_scheduler`, `_selectivity`, `_species_runner`; 21-node radius; code graph ok; `unmapped` is the four mission/slice record paths plus untracked files; it marked ADR-0102..0106 stale (lore written by the hook, staged as written; no copy-aside grant).
