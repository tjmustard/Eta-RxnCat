---
slice: OPR.0.10.4.5
candidate_sha: 36e5258b952a3c4d32cb671e68db15c650ecb06e
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence: 13/13 mutations caught; full pytest 5501
  passed; ruff, format, mypy exit 0"
---

# Slice 05 builder evidence (not a QA verdict)

Start 3003a9932cb5186592e818a0e9c4e5d0c3427b3d, branch feature/eta-rxncat-v0.10.4. Heavy runs went through
`hacf-host.py job run --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck cpu> && <cmd>'`. No engine ran.

## Declared outside touches (lead rulings, 12-07)
1. `core/run_plan_models.py`: optional `pool_size`, `pre_dedup_survivors`, `lowest_is_seed_bool` on `SpeciesConformerRecord` and
   `sampling_energy_rel_kcal_mol` on `SampleKeyRecord`; all omitted at `None`.
2. `orchestrator/scheduler.py`: `_conformer_record` (the three kwargs) and the call site that passes `coverage_bool`.
   Gate signal (option 1): `plan.ensemble_options.ensemble_records_bool` (`core/selectivity_models.py`, property on
   `TSEnsembleOptions`: true when `frozen_drift_max_angstrom` or `crest_energy_window_kcal_mol` is set), read at the
   `_conformer_record(...)` call in `scheduler.py`. Only the three slice-05 ensemble plans set either. No new plan field.
   Tests: `test_species_minima_coverage_v0104.py` (a, b through `run_plan`), `test_no_embedding_plan.py` snapshots unchanged.
3. `casestudy/compare.py` `_judge` only: a gated row whose plan has role `ensemble` and has no run reads `missing`.
   Tests in `test_casestudy_compare.py` (unrun ensemble, non-ensemble still fails, ran ensemble judged as before).

## Pre-ruled pin moves (old -> new)
- `CASE_DUMP_SHA256`: Ru f89bbfd1... -> 9ae46a8d56163af9...; CPA b7fc5c11... -> ade85691bcf12e3a...; NHC ea35946d... -> e5eb8764f6cf5f74... (full values in the test).
- `PLAN_SHA256_V0104`: three new entries (Ru bb95113298853d06, CPA 5c8e6bfd3800286f, NHC a23605e6eeba2555).
- `ETA_VIEW_JS_SHA256` (two files): 977013b2... -> a8764796444934998efe21be5a477170fa4e955cffb0e8cb0588c55a212626c3.
- `crest.impl` 1 -> 2 in `test_crest_cache.py`; the impl-miss monkeypatch now uses `CREST_IMPL + 1`.
- `test_node_energy_compare.py` CPA re-derive: shipped rows only, `case_sha256` and `eta_version` taken from the committed file.
- `test_cpa_case`, `test_nhc_case`, `test_ru_case`, `test_plan_bonds` list assertions; `test_acceptance_record_case.py`
  fixture strips the shipped ensemble plan (it is the v0.10.1 two-plan shape; its own tests add `uma-ens`).
- Unchanged: 74/27/82/24 re-dumps, every older `PLAN_SHA256*`, the fresh-run snapshots, the RunData schema (regenerated, no diff
  beyond the slice-05 fields; `SCHEMA_VERSION` 1).

## Mutations (throwaway copy, main .venv python, PYTHONPATH=copy/src; 13 of 13 caught)
drift after the bond check; energy fed to the Boltzmann sum; `-ewin` always added; `crest.ewin_kcal_mol` always keyed; records
written at defaults; minima gate removed; minima wiring dropped; compare role check removed; compare run check removed;
role check always true; mirror check removed; R20b fallback dropped; flag condition removed. R20a's four mutations are in the
fork's test docstrings and were not re-run by the builder.

## Existing tests
R20a: `tests/unit/test_acceptance_record_case.py`'s pre-existing v0.10.1 tests pass unchanged; only the shared fixture strips the new ensemble plan.

## Deviations for the auditor
- Refine-level `SampleKeys` (`orchestrator/refine.py`, not in touches) carry no sampling energy.
- A refused CREST start records `identity_changed` without a sub-reason (the check returns only the code); searched exclusions carry `identity_changed:<reason>`.
- `kept_members_le_1` uses `members_kept` (post-merge, pre-window), as the SPEC words it.
- `value_moved_over_margin` is computed only when the caller supplies the shipped value and margin in the comparison row (slice 06).
- A candidate's `gated_level` is the engine identity name.
- 8.7 is TJ's rounding of 6.72 + 2.0 (8.72); the plans record both parts. ADR-0097 matches the build; its decision 3 (per-member re-ranking) is slice 06's.
- The ensemble E2E (`-m e2e`) is collectable and was not run (no engines).

## Oracles (command, exit)
- `uv run --no-sync ruff check .` exit 0.
- `uv run --no-sync ruff format --check --extend-exclude spec/archive --extend-exclude spec/process .` exit 0 (1465 files formatted).
- `uv run --no-sync mypy` exit 0 (no issues in 112 source files).
- Full `uv run --no-sync pytest -q` through the host line (job s05-full): 5501 passed, 1 skipped, 260 deselected, exit 0.
- `case check` on the three cases: exit 0 each. Mutation run (13 of 13 caught): exit 0.
