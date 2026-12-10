---
slice: OPR.0.10.5.4
candidate_sha: 6d78f69b8bc5b2e714f64b144fd053da74561c4c
artifact_type: guard
verdict: CLEAR
money_evidence: "replay at 6d78f69: 0 of 362 decisions changed (252 g + 110
  partner), 162/181 entries, 0 refusals; suites extras 5847p/1s, no-extras
  5844p/4s exit 0; T1-T7 green; 3/3 mutations caught; only pre-ruled pin move
  (mirror_method on water)"
---

# Builder evidence: OPR.0.10.5.4 the mirror check on the pairing; `PairingError` caught once in `EnsemblePairing`

Start `c1c9ccf` (slice 03's build commit; slice 04 has no dependency). Build commit `6d78f69`. This is builder evidence, not a QA verdict. It carries TJ Q-D3 "B: move it too" (12-04) and the S_N2 page 4A (12-10 ~03:50Z: g without the guard's singletons, all species). ADR-0104 is PROPOSED; no lore was edited or approved. Scratch: `<scratch>/x0105-04/` (suites, mutations, host check) and `<scratch>/r0105/s04/` (the replay). Nothing in scratch is committed. No engine ran; the replay reads stored geometries only.

## Proof contract

### 1. Tests T1–T7 and the mutations

`tests/unit/conformers/test_mirror_pairing.py` (19 tests) and `tests/unit/orchestrator/test_pairing_refusal_ts.py` (8 tests): `uv run --no-sync pytest -q -p no:randomly <both files>`, exit 0, 27 passed.

| Item | Test(s) | Result |
|---|---|---|
| T1 | `test_t1_a_chiral_and_an_achiral_conformer_give_g_2_and_g_1` (butane gauche g = 2, anti g = 1, MMFF94 geometries) | pass |
| T2 | `test_t2_a_mirror_partner_is_dropped_at_the_lower_g` (both orders of G) | pass |
| T3 | `test_t3_a_guard_singleton_geometry_keeps_g_1` (P1a_n, guard flags C2/C4 at 2.24 Å; guarded build reads the image distinct at RMSD 2.13 Å; built g = 1) | pass |
| T4 | site 1 `test_t4_site_1_the_ts_sampler_keeps_both_on_a_refusal`; site 2 `test_t4_site_2_the_ensemble_keeps_every_member_on_a_refusal`; site 3 `test_t4_site_3_the_refinement_keeps_every_member_on_a_refusal`; site 4 `test_t4_site_4_the_species_dedup_keeps_both_on_a_refusal`; site 5 `test_t4_site_5_the_pool_pre_dedup_keeps_both_on_a_refusal`; site 6 (mirror) `test_t4_site_6_mirror_partners_are_kept_on_a_refusal` and `test_t4_site_6_a_refused_build_keeps_everything`. Premise (each copy merges without a refusal): `test_the_unrefused_sites_merge_the_same_copies` | pass |
| T5 | `test_t5_the_mirror_paths_refusal_gives_g_1_and_says_so` (function); `test_t5_a_refused_mirror_pairing_gives_g_1_and_the_outcome` (through `run_species`) | pass |
| T6 | `test_t6_a_perceived_graph_species_stays_g_1_with_no_mirror_check` (spy: no mirror call) | pass |
| T7 | `test_t7_the_old_table_is_not_called_on_the_mirror_path` (every `_rmsd` table function raises) | pass |

The refusal is forced by monkeypatching `RotorFreeGraph.pair` (or `PairingGraph.build`) to raise `PairingError`.

Mutations, each on a scratch copy of `src` imported with `PYTHONPATH=<scratch>/s04-mut/<m>/src` and the main `.venv` python (import path printed), both new files run:

| Mutation | Caught by | Result |
|---|---|---|
| M1 guard back in the g build (`guard=True` in `mirror_check`) | `test_t3_a_guard_singleton_geometry_keeps_g_1` | 1 failed, 26 passed |
| M2 the `compare` catch dropped (`raise`) | every T4 site test (1–6), both T5 tests, the two refusal unit tests | 11 failed, 16 passed |
| M3 a refusal flipped to `same = True` | every T4 site test (1–6) and the two refusal unit tests | 9 failed, 18 passed |

M3 leaves T5 green by design: the g path reads `refused` before `same`, so a refusal is g = 1 either way.

### 2. The replay

- Command (host line, CPU, stores opened `mode=ro`): `EXPECT_SHA=6d78f69b… bash <scratch>/r0105/s04/drive-replay.sh`, which runs `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-04-replay-full --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/r0105/s04/replay-slot.sh`. The slot runs the host check first and blocking (`hostcheck.py` sha256 `b1b5e4ff…`; ok), then `PYTHONPATH=<scratch>/r0105/wt/src CUDA_VISIBLE_DEVICES= <repo>/.venv/bin/python replay_s04.py`. The script asserts the worktree is at `6d78f69` with no local changes and that `eta_rxncat` imports from it.
- Exit 0; job wall 18 s; replay process wall 17.1 s, peak RSS 415,264 kB. Dry check first on 5 entries (exit 0).
- Scripts: `replay_s04.py` sha256 `33421a41f8dde773df31dd9dcbb1577be24b923e63d39adfa7f6b4b2c87c440a` (a copy of PM-D2's `replay.py` `13b3a1b5…`: record set, plan resolution, geometry loading and G recompute unchanged; OLD read from PM-D2's raw output, NEW = the built `degeneracy.degeneracy_check` and `degeneracy.mirror_partners`); `report_s04.py` `56ab65ca…` (PM-D2's counting rules). Inputs reused read-only from PM-D2: `records_index.json` `52903b84…`, `store_index.json` `73250833…`, `rundata_index.json` `5f764935…`, `replay_raw.json` `501502a3…`, `PMD2.json` `30959d91…`.
- The record set: the 63 record files are byte-equal between `ee61631` and `6d78f69` (`git diff --stat ee61631 6d78f69 -- <the 63 paths>`: empty).

| total | PM-D2 (ee61631, guard in the g build) | slice 04 (built, 6d78f69) |
|---|---|---|
| species_entries | 181 | 181 |
| species_replayed | 162 | 162 |
| no_store_found | 13 | 13 |
| out_of_scope_perceived_graph | 6 | 6 |
| g_decisions_compared | 252 | 252 |
| g_decisions_changed | 22 | **0** |
| partner_decisions_compared | 110 | 110 |
| partner_decisions_changed | 0 | **0** |
| decisions_compared | 362 | 362 |
| decisions_changed | 22 | **0** |
| not_reproduced (old vs stored), g / partner entries | 0 / 0 | 0 / 0 |
| new vs stored: g mismatches / partner entry mismatches | – | 0 / 0 |
| entries_partners_not_replayable | 9 | 9 |
| `PairingError` (caught refusals) | 0 | 0 |
| replayed entries graph-achiral | 142 | 142 |
| new-method wall, all entries | 3.83 s | 3.03 s |

Coverage, stated: 162 of 181 entries; 13 have no store, 6 are `perceived_graph` (out of scope); 9 entries' partner decisions are not replayable (fewer stored geometries than records, or no G). The 22 g changes PM-D2 saw (guard singletons, P1a_n and downstream_exo_minor) are 0 on the built code. No stop rule fired.

### 3. Record fields and pins

| Field | Where | Omit rule |
|---|---|---|
| `pairs_refused` | `DedupPairingRecord` (`core/selectivity_models.py`) | omitted at 0 |
| `mirror_method` (`"pairing"`) | `SpeciesConformerRecord` (`core/run_plan_models.py`), from `SpeciesResult` via `scheduler._conformer_record` | written only for a graph-achiral SMILES species (whose g the pairing decides); omitted (`None`) otherwise and in every older record |
| `mirror_outcome` (`"mirror_pairing_refused"`) | same | omitted while `None` |

`DedupPairingRecord.n_classes`/`largest_class` are now `NonNegativeInt` (0 only for a refused build); every stored value is ≥ 1, so no record changes.

Pins (SR-4): counted at Start: `test_dump_stability` 8, `test_case_dump_pins` 3, `test_plan_compat_v090` 9, `test_no_embedding_plan` 11, plus the `assert_json_close` users (`test_ts.py`, `test_json_close.py`, `test_five_tier_harness.py`); 524 passed / 6 skipped at Start (`uv run --no-sync pytest -q -p no:randomly <the 7 files>`, exit 0).

- Moved, under the pre-ruling: `test_no_embedding_plan::test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[default|fallback]`. The only difference is `$.species_conformers[*]: extra ['mirror_method']`; every species there is water (`"O"`, graph-achiral). The test now asserts `mirror_method == "pairing"` and pops it, as it already does for `sampler_used`; the snapshot files and their sha256 pins are unchanged.
- Unchanged: `test_dump_stability`, `test_case_dump_pins`, `test_plan_compat_v090` and every other pin; all pass in both final full suites below.

### 4. Gates

| Gate | Command | Exit |
|---|---|---|
| ruff check | `uv run --no-sync ruff check .` | 0 |
| ruff format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1602 files formatted) |
| mypy | `uv run --no-sync mypy` | 0 (116 source files) |
| full suite, both forks | `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-04-suite --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/x0105-04/suite.sh` (host check first, blocking; new files staged before) | 0 |
| — extras (main `.venv`) | `uv run --no-sync pytest -q -p no:cacheprovider -rs` | 0: 5847 passed, 1 skipped, 272 deselected; 19:36; peak RSS 2,756,120 kB |
| — no-extras (scratch venv from `uv export --frozen`, project `uv pip install --no-deps -e`) | `<venv>/bin/python -m pytest -q -p no:cacheprovider -rs` | 0: 5844 passed, 4 skipped (fairchem); 16:28; peak RSS 2,069,540 kB |
| publish scrub | `python3 tools/publish_scrub.py` | 0 (before commit 1, and again after this proof) |

Job wall 2165 s. Code graph: `hyper_codegraph.py index`: `index: ok`.

## Deviations for the auditor

1. **Files outside `hacf_touches`:** `core/run_plan_models.py` (the two record fields) and `orchestrator/scheduler.py` (two pass-through lines). The SPEC puts the fields on "the run record"/"the species record", which is `SpeciesConformerRecord`; both files are in the mission's L-6 list. `core/models.py` (in touches) is unchanged.
2. **The species cap is gone.** The mirror path was the last caller of the automorphism table in `src`, so a SMILES species past `max_automorphisms` no longer fails `dedup_capped` (ADR-0104, Consequences). `test_a_capped_species_is_recorded_and_the_plan_continues` became `test_a_species_past_the_cap_now_computes`; two docstrings that said the mirror check reads the table were corrected. `species.py` still catches `DedupCappedError` (now unreachable from species code; left in place).
3. **Tests edited for the move:** `test_frequency_dispositions` patches `mirror_partners` (the new name `species.py` calls); `test_scheduler_wiring` scans `degeneracy.mirror_partners` for the `mirror_partner` code; `test_frozen_atoms`' stub result gains the two mirror attributes.
4. **`mirror_method` scope.** Written for graph-achiral SMILES species only (where the pairing decides g), per the lead's pre-ruling. A graph-chiral SMILES species' partner check also runs on the pairing but the field is omitted there; its g never had a geometric check.
5. **A refused pair reports the identity-mapping fit** (`start: refused`, finite RMSD), because the TS ensemble records `rmsd_to_seed` from every comparison (a `NonNegativeFiniteFloat`). Non-finite or misshaped coordinates report 0.
6. **Two commits.** `6d78f69` (code + tests) so the replay could run on a worktree at the slice's commit, then this proof/ledger/progress commit.
7. **Count first on the mirror path:** g builds a pairing over [x, mirror(x)] for every graph-achiral SMILES record; partners build nothing below two records (nothing to compare).
