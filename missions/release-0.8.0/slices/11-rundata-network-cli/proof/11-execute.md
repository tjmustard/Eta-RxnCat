---
slice: OPR.0.8.0.11
candidate_sha: 12d4e76
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: schema diff additions only, v0.7.0
  reader loads the v0.8.0 document, RunRecord export byte-equal; full pytest
  3538 passed; ruff, format oracle, mypy exit 0"
---


# Execute proof: OPR.0.8.0.11 RunData sections, scheduler export, `eta-rxncat run`

Builder record, not a QA verdict. Start `a9f91c4`; code commit `12d4e76`. The range also holds the
replan 10 and 11 spec commits and the block record (4f679ad, ab99e8c, 6ea68e4).

## Schema diff and drift (requirements 1 and 2)

`git diff a9f91c4 12d4e76 --numstat -- src/eta_rxncat/review/schema`: `604 0`, additions only, so
no existing Literal changed. `test_run_data.py::test_the_committed_schema_matches_the_model`
passes. `CHANGES` gains a second `(1, "v0.8.0: ...")` entry.

## Unit-walk diff (R63: tightened)

`git diff a9f91c4 12d4e76 -- tests/unit/review/test_run_data.py`:

- `UNIT_SUFFIXES` + `_k`, `_s`, `_per_s`;
- new `MAP_SUFFIXES = ("_by_level", "_by_state")`, stripped before the suffix check;
- `UNITLESS_FLOATS` + `x_tof`, reason added to the docstring;
- `_numbers` also walks `additionalProperties`, so float maps are now checked (they were skipped);
- new assertion that `g_hartree_by_level`, `x_tof_by_state`, `temperature_k`, `budget_s` are walked.

No assertion or set member removed.

## v0.7.0 reader (requirement 3)

`tests/unit/review/test_lenient_v070.py` imports `git show v0.7.0:.../run_data.py`:
`test_the_v070_reader_loads_the_v080_document`, `test_every_new_code_is_in_the_document`,
`test_a_null_reaction_free_energy_needs_a_refusal`. Codes: the four stall codes,
`geometric_other:LinAlgError`, the 12 binder codes, the analyzer codes, `no_valid_member:endo`.
The v0.8.0 document is the stub export with the codes and sections written in by hand.

## Exporter (requirement 4)

`tests/unit/review/test_scheduler_export.py`, 18 passed. Determinism:
`test_two_exports_are_byte_equal_and_read_back`. R63 repros:
`test_a_fall_through_exports_one_run_per_node_and_level`,
`test_two_ts_nodes_on_one_pathway_get_node_ids`,
`test_a_node_with_two_bound_templates_qualifies_its_species`,
`test_two_ts_nodes_sharing_a_template_id_get_node_qualified_ids`,
`test_units_that_disagree_are_refused[engine|fallback]`. R57:
`test_a_stalled_sample_has_its_missing_reason`,
`test_a_record_stall_marks_only_its_missing_row[exclusion|attempt]`,
`test_a_graft_stall_is_summarised_with_null_budgets`.

RunRecord path unchanged:

- the 15 `test_a_finite_v070_record_reserialises_to_its_bytes` cases and the older export tests pass
  with no edit to `test_export.py`;
- stub-record export, Start (worktree on `PYTHONPATH`) against the commit: equal bytes, no budget
  `723adeedc9a24a87…` (10743 B), budget 6000 `ed7206a454a43bbb…` (8919 B). Script:
  `~/.cache/eta-rxncat-tmp/s11-bytes.py`.
- No v0.7.0 fixture changed.

## CLI (requirement 5), `tests/unit/cli/test_run_cli.py`, 10 passed

| Path | Test |
|---|---|
| exit 0, both files | `test_a_run_writes_the_record_and_the_run_data` |
| exit 0, no `--out` | `test_without_out_only_the_record_is_written_beside_the_store` |
| exit 0, failed node | `test_a_failed_node_still_exits_zero` |
| `PlanBindingError` | `test_a_binding_refusal_is_its_code` |
| `ValidationError` | `test_an_invalid_plan_prints_locations_and_types_only` |
| `StoreInUseError` | `test_a_store_in_use_is_refused` |
| `UnsupportedStoreFilesystemError` | `test_a_network_filesystem_is_refused` |
| `EngineError` | `test_an_engine_error_prints_its_type_only` |
| other `OSError` | `test_a_missing_plan_file_prints_its_type_only` |
| usage, exit 2 | `test_run_needs_a_store` |

## Required checks (requirement 6)

- `uv run ruff check .` exit 0; `uv run ruff format --check . --extend-exclude spec/archive
  --extend-exclude spec/process` exit 0; `uv run mypy` exit 0 (101 files).
- `uv run pytest -p no:randomly -q` (TMPDIR and ETA_RXNCAT_XTB set, timeout 3600): exit 0, 3538
  passed, 4 skipped, 203 deselected, 411 s. Host before: 9 GiB available, no other test run seen in
  the top memory users. `pgrep -x xtb` afterwards: none.
- No E2E, GPU, UMA or DFT run.

## Ledger

`index: ok`. `ensure-node --from-spec` exit 0: `eta_rxncat_review` files before
`review/**`, `tests/unit/review/**`; after, those plus `review/run_data.py`, `review/export.py`,
`review/__init__.py` (redundant under the glob; none dropped). The three skipped globs are already
owned. Descriptions (`--description-file`): review 1700 to 1402, cli 1550 to 1177 (compressed
first). `validate: ok`. Updater once, exit 0: dirty cli, core, hw_probe, review, scaffold, store
(core, hw_probe, scaffold, store through shared ownership of the ledger file or as the diff maps);
`lore_stale_candidates: []`; `unmapped`: mission files, two `.claude` backups and the untracked
`spec/archive`, `spec/process` trees. Full output:
`~/.cache/eta-rxncat-tmp/s11-updater.json`.

## Deviations, choices and limits for the audit

1. No `plan.candidate`: the record's `candidates` is empty ("else none"), but the runs carry
   `candidate_id` `plan`, which `export_run_data` refuses. The shared machinery (`_resolve`, split
   out of `export_run_data`) is given an in-memory stand-in with no sites or grafts.
2. `scheduler_run.json` without `--out` goes beside the store (SPEC silent on where).
3. `run_data.json` is written without a trajectory byte budget (SPEC silent). `review-bundle` uses
   one; a large run may need it before slice 16 bundles it.
4. The CLI also maps `OSError`, other `ValueError`, store and sqlite errors to `error: <Type>`.
   `OptimizerWorkerError` is not caught. `--out` is created before the run and its files are
   overwritten. A `loc` of an invalid plan can contain a key name taken from the input.
5. `main` gained a keyword `_engine_factory` as the test seam.
6. R63 pruning mapping, as written: a rule whose gap exceeds the threshold but whose minor pathway
   has no priority >= 2 node exports `ddG_dagger_not_above_threshold`. Code read, not reproduced.
7. `ddG_dagger_kcal_mol` follows v0.7.0's match (candidate, pathway, engine), so every level run
   on the same engine identity gets the gap, also two TS nodes of one pathway. The scheduler
   scores at the gate level; the entry takes the energy level's engine, as the SPEC says.
8. `analysis`/`validation` are the defaults, which the scheduler's `ts_recipe` leaves unset.
9. Stall entries omit `wall_time_s`. `network.tiers` is `[{tier, node_ids}]`.
10. R57 attempt codes: any missing pre-relax row of a non-chosen template whose attempt holds a
    stall code is marked. Scheduler runs also mark from `run.stalls`.
11. The export reads past a refined `ts_opt` row's `hessian_methods` (needed for refined levels;
    a string constant, tested equal to `refine`'s).
12. The export reads new float maps with the default 12 digits, not their unit family's.
13. `eta_rxncat_review` now imports the orchestrator (lazily) and the cli runs it; no ledger edge
    was added. For the audit's reconciliation.
14. README's CLI table and run-data section do not mention `run` or the new sections (outside the
    touches; slice 17's doc refresh).
15. Test only: `test_a_candidate_plan_exports_its_candidate` repeats the plan setup of
    `test_scheduler_wiring.py`.
16. While this slice ran, resolve edited the mission `SPEC.md` and slices 15 and 16 in the same
    tree (replan 12, lead confirmed). Not staged.
