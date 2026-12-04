---
slice: OPR.0.10.0.11
candidate_sha: "6688523"
artifact_type: guard
verdict: CLEAR
money_evidence: CREST wired into the TS ensemble; real-binary E2E 4 passed;
  P1-P3 and X1 caught; both suites exit 0 (4777 and 4774 passed)
---

# Execute proof: OPR.0.10.0.11 CREST wiring into the TS ensemble

Builder record, not a QA verdict. `Start` is `68d20ea`. The code commit is `6688523`. No push, no tag.
`<home>` is the home directory, `<tmp>` the seat's disk scratch.

## 1. The branch (requirements 1, 2)

`conformers/ts_sampler.py`: `search_ts_samples` chooses the sampler with an explicit `match`
(`openconf` with its ETKDG fallback as before, `etkdg`, `crest`, `assert_never`). `crest` runs
`place_and_reset` on the raw block, then the start check on every placed structure, then the unchanged
tail (pre-dedup, face, `TSSample`) with sources `crest:<k>` and no force-field energy. It does no I/O:
the block and the check are arguments, and it raises `ConformerInputError` without either.

**Where the check's helpers come from** (the Confidence Mandate's residual):
`orchestrator/ts_ensemble.py::_crest_start_check` returns a `CrestStartCheck` callable over
`chemistry_check` (ADR-0085, forming pairs ignored) then `find_clash` on seed bonds plus forming
bonds, as the existing seed check calls it. A start that fails both is counted as `bond_changed`.
`conformers` imports nothing from `orchestrator`. Diff: `git show 6688523`.

Trap: `test_a_fixture_replay_keeps_the_frozen_atoms_and_runs_no_other_sampler` and the `only_crest`
fixture make `_etkdg_candidates`, `search_from_pose` and `build_openconf_mol` raise.

Fixture replays through the stand-in binary (reported, not pinned),
`uv run --no-sync pytest tests/unit/conformers/test_crest_wiring.py -q -s`, 13 passed:

| fixture | raw | excluded bond / clash | graph kept | distinct samples | drift max (frozen RMSD, A) | largest frozen-atom deviation (A) |
|---|---|---|---|---|---|---|
| proline_N | 38 | 0 / 0 | 38 | 3 | 0.0382 | 0.0596 |
| Cu TS | 135 | 0 / 0 | 135 | 17 | 0.1479 | 0.2728 |

Every sample's frozen atoms are byte-equal to the seed. The recorded drift is the frozen-atom RMSD
after the fit, as R28 defines it. PM13's "up to 0.27 A" matches the largest single-atom deviation
(last column, `<tmp>/s11/drift.py`), not the RMSD.

## 2. Mutation pins (requirement 2)

`python3 <tmp>/s11/mutate.py`: a detached worktree with the changed files copied in, the main `.venv`,
`PYTHONPATH=<wt>/src` (the script prints the import path, inside the worktree), the two new test
files; worktree removed after.

| tree | result | caught by |
|---|---|---|
| unmutated | exit 0, 30 passed | |
| P1 `place_and_reset` call removed | exit 1, 3 failed | both fixture replays; the ensemble record test |
| P2 fit removed (reset only) | exit 1, 7 failed | the 1e-9 A recovery, the drift test, both replays, 3 ensemble tests |
| P3 reset removed (fit only) | exit 1, 3 failed | the reset test, both replays |
| X1 post-reset check removed | exit 1, 6 failed | both replays, the refusal count, 3 ensemble tests |

## 3. Bind check and run-time outcomes (requirements 3, 4)

`orchestrator/scheduler.py`: `_check_crest_binding` (line 608) is called at line 1584, directly after
`_check_plan(bound)` at 1583, before the lock and any engine call. `bind_plan` is unchanged. It calls
slice 10's `check_crest()` when the plan binds a TS node and its sampler is `crest`.

Tests in `tests/unit/orchestrator/test_crest_ensemble.py`:

- `test_a_plan_this_host_cannot_run_is_refused_before_the_lock`, three codes
  (`crest_binary_unavailable`, `crest_version_mismatch`, `crest_tmpdir_on_tmpfs`): the store
  directory stays empty (no store, lock or stage row) and 0 searches ran.
- `test_a_plan_without_crest_needs_no_binary`.
- `test_a_failed_search_stops_with_its_code_and_never_falls_back`, `exit_3`, `timeout`, `no_output`,
  `parse`, `atom_order_changed`: `seed:crest_failed:<code>`, `falls_through` False, no relax, no
  `ts_conformer_search` row.
- `test_a_binary_missing_at_run_time_propagates` (`CrestUnavailableError`).
- `test_a_failed_search_stops_the_node_without_trying_the_next_template` (`ts_fallback_bool: true`).

`ts_fallback.py` is unchanged: no CREST code is on the allow-list.

## 4. Records (requirement 5)

| surface | what carries the CREST fields |
|---|---|
| `TSEnsemble` | `crest_version`, `crest_binary_sha256`, `crest_method`, `n_crest_conformers`, `crest_wall_s`, `crest_cache_hit`, `crest_frozen_drift_max_angstrom`, `crest_translation_only_fit`, `crest_excluded_bond_changed`, `crest_excluded_clash`, `crest_runtime`; all omitted at None |
| scheduler record | through `TSEnsemble` |
| RunData v1 | `Candidate.crest` (`CrestSampling`), omitted at None; schema regenerated with `python -m eta_rxncat.review.schema` |
| bundle | a CREST table and a member source table, only for `crest` candidates |
| `eta-rxncat summary` | `samplers` rows say `crest` (unchanged code) |

`test_the_records_the_bundle_and_the_summary_carry_crest` walks all of them.
`test_every_committed_scheduler_record_still_loads_unchanged` round-trips every
`tests/fixtures/**/scheduler_run.json` to the same JSON. `tests/unit/test_dump_stability.py` is
unchanged and passes.

## 5. Rerun (requirement 6)

`test_a_crest_ensemble_records_what_ran_and_reruns_from_the_cache`: the second run on the same store
has `crest_cache_hit` True, the same `crest_wall_s`, a canonical-JSON projection equal without
`crest_cache_hit`, the same sample sources, and the stand-in's search count stays 1.

## 6. `crest_vs_openconf` (requirement 7)

`tests/e2e/five_tier.py::crest_vs_openconf(out, openconf, crest)` takes two `ComparedRun(plan,
record, store)` and writes `crest_vs_openconf.json`: one row per (TS node, template, level) of either
run, status `ok`, `missing` or `stopped` with the reason; members with source, origin, dG-dagger,
weight, degeneracy, heavy-atom RMSD to the seed and `identity_rule`; each run's selectivity and the
change; Grimme, Chem. Eur. J. 2012, 18, 9955 (10.1002/chem.201200497). No engine, no search.
`tier_delta` is unchanged. Offline tests: `test_crest_vs_openconf_writes_a_row_per_template` and
`test_crest_vs_openconf_keeps_a_missing_or_stopped_template_as_a_row`. `ts_review` rows carry
`source`.

## 7. E2E

`tests/e2e/test_crest_stage.py::test_the_crest_branch_end_to_end_on_proline_n`: real CREST 3.0.2
search on the proline_N seed, then `search_ts_samples` with the runner's check. The tail calls no
engine, so no engine stub is involved.

Host line (`<tmp>/s11/crest_chain.sh`): `hacf-host.py job run --job s11-crest-e2e --rig
eta-rxncat-hacf --ram-mb 4096 -- bash <tmp>/s11/crest_chain.sh slot`. The slot runs the host check
first, then, with `ETA_RXNCAT_ACCEPTANCE=1`, `systemd-run --user --scope -p MemoryMax=4G -p
MemorySwapMax=0 timeout 1800 uv run --no-sync pytest -m crest tests/e2e/test_crest_stage.py -v -s`.

**Job exit 0**, 10:26:34Z to 10:30:34Z, MemAvailable 21118 MB, hostcheck ok, 4 passed in 239 s.

Counts (reported, never pinned), slice 11's branch on proline_N: raw 44, distinct 2, excluded bond 0
/ clash 0, drift max 0.0335 A, search wall 11.6 s. Slice 10's three tests passed in the same job.

## 8. Oracles and suites

| check | command | result |
|---|---|---|
| lint | `uv run --no-sync ruff check .` | exit 0 |
| format | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | exit 0 |
| types | `uv run --no-sync mypy` | exit 0, 107 files |
| suite, extras (numpy 2.4.6) | host job `exec0100-11-final-extras`, `.venv`, `--ram-mb 4096` | exit 0: 4777 passed, 1 skipped, 252 deselected |
| suite, no extras (numpy 2.5.5) | host job `exec0100-11-final-noextras`, scratch venv | exit 0: 4774 passed, 4 skipped, 252 deselected |
| scrub | `python3 tools/publish_scrub.py` | exit 0, 0 violations (with the new files staged) |

Both suites ran the tree committed as `6688523`; the slice 10 audit's records-only commit `8ff1125`
landed during the second. One late edit, before either suite started: `crest_vs_openconf` now reuses
`five_tier.GRIMME_2012` instead of a second constant (then ruff, format, and 194 passed in
`test_crest_ensemble.py` and `test_five_tier_harness.py`).

## 9. Ledger and progress

- `hyper_codegraph.py index` exit 0, then `hypergraph_updater.py --from-diff 68d20ea --apply --slice
  OPR.0.10.0.11 --json` exit 0, once. `hyper_ledger.py validate` ok.
- Dirty: conformers, core, crest_sampler, review, scaffold, scheduler, selectivity, species_runner.
  Radius adds cli, energetic_span, engines, enumerator, integration, mapping, openconf_sampler,
  optimize, reporting, store, thermo, topology_audit. `lore_stale_candidates` empty. `unmapped`:
  mission files, spec/archive, spec/process and untracked files outside this slice.
- `8ff1125` (slice 10 audit) made no ledger change; its review patch is carried into audit 11
  by the lead's ruling, recorded in that commit message.
- `ensure-node --from-spec` exit 2 (the SPEC has no `node_id`). No new source module, so no new node.
- `progress --event executing`, then `executed`. Three field notes in the mission `NOTES.md`.

## Deviations and findings for the audit

1. `crest_translation_only_fit` is one field beyond R29's list (T26 says the fit is "recorded").
2. RunData carries the CREST fields as one nested `Candidate.crest`, not flat.
3. `ts_review` rows gained `source` for every sampler. The bundle's member source table is written
   only for `crest`.
4. `crest_vs_openconf` also reads each run's store, for the member geometries behind the RMSD.
5. `bond_changed` is judged before `clash`.
6. A failed CREST search records no `crest_*` fields on the ensemble.
7. One earlier edit to `selectivity_models.py` (a docstring line length) was made with a heredoc
   Python write instead of the edit tool.
8. The codebase-orientation sub-agent of `/hyper-execute` was not used; I read the files.
9. Carried for slice 12 (R6-H2): a capped CREST runs in a sibling systemd scope outside the job's
   `MemoryMax` scope, so its `--ram-mb` should be 6144 plus the cap. Not changed here.
10. No UMA search ran; CREST starts on UMA are slice 12.
