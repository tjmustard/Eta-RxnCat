---
slice: OPR.0.10.4.9
candidate_sha: 0b472df7a4546a5a97100b4350721a1d30286027
artifact_type: guard
verdict: CLEAR
money_evidence: "stored blocks through the wired path: NHC 51, CPA 17, Ru 24 and 13; pins moved by exactly the ruled diff (pin_diff: 0 unexplained after re-pin); full pytest 5579 passed, 1 skipped, exit 0"
---

# Builder evidence: OPR.0.10.4.9 the pairing at all five dedup sites (ADR-0098)

Start `0b472df7a4546a5a97100b4350721a1d30286027` (`candidate_sha` above is the Start: the commit sha is in the hand-back, because this file is part of the commit). Builder evidence, not a QA verdict. Measurements ran on the FINAL code: `pairing.py` sha256 `ae2e52745f215c46...`, `ts_ensemble.py` `7bef09598557ebf8...`; no source file changed after the 5579-test run.

## What changed

| Site | File | Operator | Records |
|---|---|---|---|
| 1 TS sampler pre-dedup | `conformers/ts_sampler.py` (`search_ts_samples(..., reference_bonds)`, `reference_graph`) | `lt` | `TSSampling.dedup` (`DedupRunRecord`) |
| 2 TS ensemble | `orchestrator/ts_ensemble.py` | `lt` plus ADR-0044 face equality | `dedup_atoms: pairing`, `dedup_pairing`, `sampler_dedup`, merge fields, `crest_block_key` |
| 3 refine merge | `orchestrator/refine.py` (`_merge_shapes` returns the pairing) | `lt` plus face | same, carried through `_sampler_record`/`_summed` |
| 4 species dedup | `conformers/dedup.py` (`dedup_with_record`) | `le` | `SpeciesResult.dedup_run`, `dedup_after_push_run` |
| 5 generate pool pre-dedup | `conformers/generate.py` (`_pre_dedup`) | `le`, a seed is never removed | `ConformerPool.pre_dedup`, `SpeciesResult.pool_dedup` |

One `EnsemblePairing` per site (`pairing.py`): count first (`build` returns `None` below two structures, the guard and the rotor set are not evaluated), `ensemble_guard`, `free_rotor_hydrogens`, `RotorFreeGraph`; `compare` returns a `Comparison` (`same`, margin to D, `in_gap`). Constants, one each and no site literal (a test greps the sources): `DISPLACEMENT_MAX_ANGSTROM` 0.781, `DISPLACEMENT_SAME_END_ANGSTROM` 0.507 (not 0.426), `GUARD_HEAVY_SPREAD_ANGSTROM` 0.3063, `GUARD_H_SPREAD_ANGSTROM` 0.2487, `DEDUP_RULE` 2. The TS reference graph is `perceive_bonds(seed_final)` plus the forming pairs, built once and given to the sampler and the ensemble (a spy test asserts both got the same graph).

ADR-0096's fallback is deleted: `permutations_atoms_basis`/`permutations_and_atoms` lose `heavy_fallback`; `DedupBasis` is `all_atoms | heavy_only_metal`; the TS ensemble builds no table and has no `dedup_capped`. The mirror/degeneracy check and thermo keep the table and the 100,000 cap (`dedup_capped` survives only from `degeneracy.py`, and `run_species` still handles it).

Cache (item 3): only the species `conformer_search` stage stores content that depends on a dedup (the pool payload `pre_dedup_survivors`). Its key gets `options["dedup.rule"] = DEDUP_RULE` when `len(pool.members) >= 2` (`species.py`, `conformer_search`); one-member and seeds-only keys are byte-identical (`test_the_pool_key_carries_the_dedup_rule_only_when_two_members_could_be_compared`). The TS ensemble, the sampler's kept starts and the aggregate store no dedup-dependent content under a stage key (`ts_ensemble.py` `build_stage_key` calls take `self.stage(...)`, which holds no dedup input), so none gains the key.

## Rulings by orch-lead (12-08), recorded as given

1. **Species-pool key**: SPEC line 120 (key `dedup.rule: 2`) against line 144 (shipped seeds-only case plans byte-identical): line 144 covers seeds-only plans; a toy plan whose species pool has two or more members really compares, so that pin may move by exactly that key. Ruled 03:22Z. Old -> new: `species_units[*].stage_keys.conformer_search[0]` `7d954b021c91480d6b756e5bb6f8b732e3bcc6051748f84dc3879d3b11b2088e`... (prefix `7d954b02`) -> `612f90569ad335d6c575c4c41ade9505d05f7ee76492892608b20a5d4bf4b435` (`612f9056`).
2. **ts_opt key**: accepted as intended ADR-0098 behaviour (03:27Z). Evidence, `dedup_regression/probe_pairs.py` on the real toy run: 70 pairs; in 24 the pairing RMSD exceeds the old table's; in all 24 the table's best permutation (an automorphism of the same reference graph) moves a guard-uncertain atom, which decision 5's fail-safe pins as a singleton; 0 of the 24 are explained otherwise; the other 46 agree to 4 dp. So the sampler's survivors change (`samples[2]` `perturb:0` -> `fragment_embed:1`), and `pre_relax_key`, `ts_opt_key` and the keys that depend on them move.
3. **Re-pin**: GO 03:28Z, to exactly the `pin_diff.tsv` diff (causes 1 to 3).

**Retraction.** The first `pin_diff` and probe runs (sent to the lead at 03:25Z, reporting a pruning flip, equal-G members and "selectivity 0%") omitted `test_scheduler`'s autouse `stubs` fixture, so they ran a different plan. The lead's ruling (b), a stub change, was withdrawn on the corrected run. The fixture is unchanged. The numbers in this proof are from the corrected scripts, which now apply the fixture.

## The pins: base, the moved snapshots and the diff

At the base `0b472df` (throwaway worktree, `PYTHONPATH=<wt>/src`, main `.venv` python): `test_no_embedding_plan`, `test_plan_compat_v090`, `test_push_rededup` and the three pre-ruled fallback files: **45 passed**.

`pin_diff.py` (each pin run exactly as its test runs it, every differing leaf listed, `pin_diff.tsv`) before the re-pin: 204 moved leaves in each `no_embedding` pin (record 198 + projection 6), 6 in `plan_compat` default and fall_through, 12 in two_levels. Nodes, pruning, selectivity, every G, statuses, reason codes, topology audits and the member lists (one member per TS, the two candidate merges as pinned) did not move. By cause:

| Cause | Paths |
|---|---|
| 1 species key | `species_units[0,1].stage_keys.conformer_search[0]`; `tasks[0].stage_keys[0]`, `tasks[9].stage_keys[0]` (projection too) |
| 2 sampler survivors | `ts_units[*].samples[2].source/pre_relax_key/ts_opt_key`; `tasks[3].stage_keys[2]` (`997b839b`.. -> `a8babae4`..), `tasks[5].stage_keys[1]`, `tasks[6].stage_keys[2]`, `tasks[8].stage_keys[1]`; `ensemble.merges[0,1].rmsd_angstrom` 5.6e-08 -> 3.4e-16 (the other start relaxes to the same saddle) |
| 3 additive fields (omitted where nothing compared) | `dedup_atoms`, `dedup_pairing.*`, `sampler_dedup.*` (8 merges per pathway), `merges[].max_displacement_angstrom/moved_atom/displacement_margin_angstrom/in_gap_bool` |

Re-pin by `repin.py` (a snapshot keeps every byte except the moved leaves; floats within 1e-12 keep their old bytes; `eta_version` stays `0.8.0`), sha256 prefixes old -> new:

| File | old | new |
|---|---|---|
| `no_embedding_default_record.json` | `28cb7e4e87dbab79` | `39470eb5b3603add` |
| `no_embedding_default_projection.json` | `6c7fbb9567a8ab10` | `498fd67a4b9afac9` |
| `no_embedding_fallback_record.json` | `da9dbfa94a1a4cfa` | `61fc1ae92eaf0d9b` |
| `no_embedding_fallback_projection.json` | `933de7f4272a180e` | `d65b06ef83a39ade` |
| `plan_compat_v090_default.json` | `9e4e9bf4bd3dd0b7` | `fc147e9dfd217e4e` |
| `plan_compat_v090_fall_through.json` | `5c939bca39758ea1` | `a4ea645174f02082` |
| `plan_compat_v090_two_levels.json` | `af516f799cf0ba72` | `c3bf89c30f4c7203` |

After the re-pin `pin_diff.py` prints `0 moved paths` for all five pins (ne:default, ne:fallback, pc:default, pc:fall_through, pc:two_levels), and the two pin test files pass (23 passed). No `test_dump_stability` pin moved (the full run is green).

## Every other moved test: old value, new value, why

| Test | Old | New | Why |
|---|---|---|---|
| `test_dedup_fallback.py` (pre-ruled, rewritten) | over-cap graph dedups on heavy atoms, records `heavy_only_fallback` | over-cap table raises `DedupCappedError`; the sampler has no cap and records the pairing | ADR-0098 removes the fallback |
| `test_dedup_fallback_record.py`, `test_refine_dedup_atoms.py` (pre-ruled, rewritten) | record `heavy_only_fallback` | record `dedup_atoms: pairing` and its `DedupPairingRecord`; seeds-only records nothing | same |
| `test_ts_openconf::test_proline_gives_a_distinct_openconf_sample` -> `..._starts_that_differ_by_a_free_rotor_merge_into_the_seed` | at least one openconf sample survives (table RMSD >= 0.125) | both starts merge (RMSD 0.071, 0.098; displacement 0.313, 0.473; free-rotor H 33, 34, 35 left out) | slice 11's rotor rule, now wired |
| `test_ts_openconf` Cu and `test_cu_plans` | `rmsd_heavy_atom_only is True` | `None` | no heavy-only table in the TS dedup |
| `test_ts_sampler::test_order_and_pre_dedup` | table RMSD >= 0.125 between kept samples | no kept sample is the same structure as an earlier one under the pairing | guard-pinned atoms keep starts the table merged (cause 2) |
| `test_ts_sampler::test_options_drive_the_count_and_the_dedup` | radius 50 A drops every sample | `0 < len(wide) < len(base)` | a merge also needs displacement under D |
| `test_ensemble_records_v0104` | `automorphism_count >= 1`, `dedup_basis == all_atoms` | both `None`; `dedup_atoms == pairing` | no table |
| `test_frozen_atoms` (2 tests) | a cap of 1 fails a TS `dedup_capped` / stops node TSn | no TS stop; node computes (species cap test unchanged) | no TS cap |
| `test_frozen_atoms`, `test_terminal_face_ensemble` spies | `search_ts_samples(seed, frozen, *args)` | accept `**kw` (`reference_bonds`) | new keyword |
| `test_refine_kinds` | `_merge_shapes` returns 3 | returns 4 (adds the pairing) | the pairing record |
| `test_push_rededup` | stub `_dedup_after_push` returns records | returns `(records, None)` | the record rides with it |
| `test_crest_ensemble` | no key assert | `crest_block_key` is a 64-hex string | new field |

New: `test_dedup_sites.py` (16), `test_dedup_sites_ts.py` (8): constants pinned, no site literal, OH rotamer kept apart, methyl rotamer merges, agostic pair kept apart, count first, spies at every site, the same graph for sampler and ensemble, the `dedup.rule` key, omitted-when-absent dumps, fallback removal.

## MAX_TREE_NODES docstring (item "correct")

`docs/prd/v0.10.4/dedup_regression/tree_range.py`, run through the host line (`exec09-tree`, exit 0): over the four stored blocks, guarded and unguarded, **tree nodes 17 to 109** and **options per `assign` 34 to 242**, exactly the numbers now in the `pairing.py` docstrings (NHC 52 and 169, CPA 17 to 26 and 34 to 52, Ru TS_cis 55 and 122, Ru TS_trans 64 to 109 and 142 to 242). No bound value changed.

## The regression inventory

`docs/prd/v0.10.4/dedup_regression.md` (tables, scripts and corrections inside). Summary: a dedup ran in 60 of 82 committed `scheduler_run.json`; on the 27 `run_data.json` the kept members through the wired path make **0 merges**; 3 species groups (`crest_t5` product, propanal; `cu_min`) store fewer geometries than members and cannot be judged offline; no record holds a dropped member, so what the pairing would have kept in its place needs a re-run (wall times in table 1).

- v2's `TS1a_n` "dG +72.3 kcal/mol" pair was two levels mixed into one group: `dft_ts1a_n` holds the TS at `m062x` (pyscf M06-2X/6-31G*, G -310.4321) and at `uma` (G -310.5474) under one species id; v3 groups per node and level, one member each.
- An earlier row set with `0<-1..0<-10` at RMSD 0.000 came from grouping all optimised samples (`run_data.json` lists the merged ones too); fixed by reading the kept members from `scheduler_run.json`. **Corrected in fix round 1 (`02-builder-fix1.md`):** those zero-RMSD pairs were not an instrument error; they were the recorded merges re-deriving correctly (269 of them, all still merge).
- **(d) the four stored blocks through the wired path** (host line, `--ram-mb 4096`, hostcheck first; `blocks.py`; result fields, not file bytes): NHC TS5RR kept **51** of 165 (109.2 s, 91 MiB), CPA TS-1-major **17** of 95 (21.9 s), Ru TS_cis **24** of 24 (5.9 s, one `uncertain` refusal, no contact refusal), Ru TS_trans **13** of 13 (1.6 s). Exit 0 each; every count equals slice 11's page.

## Commands and exits (all from the repository root)

| Command | Exit / result |
|---|---|
| `ruff check .` | exit 0, "All checks passed!" |
| `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | exit 0, 1498 files already formatted |
| `mypy` | "Success: no issues found in 113 source files" |
| `hacf-host job run --job exec09-full ... -- exec09-pytest.sh full tests` (`ETA_RXNCAT_XTB` set; hostcheck ok first) | `RC pytest 0`: **5579 passed, 1 skipped, 271 deselected**, 1115 s |
| `hacf-host job run` x4 `blocks.py <block>` | exit 0 x4 |
| `hacf-host job run` `tree_range.py`, `inventory_b.py` | exit 0, exit 0 |
| `python3 docs/prd/v0.10.4/dedup_regression/pin_diff.py` (after re-pin) | 0 moved paths in 5 of 5 |

The scrub, `hyper_spec lint`, the ledger and the updater results are in the hand-back (they run after this file is written).

## Disclosures for the auditor to rule on

1. `EnsemblePairing`, `Comparison` and the B and B_H constants live in `pairing.py` (inside the slice's touches); the SPEC names only the D constants.
2. A SMILES species uses the SMILES `AddHs` graph for its reference graph, not a perceived one.
3. `rmsd_to_seed_angstrom` is now filled after the candidates are collected.
4. `rmsd_heavy_atom_only`, `dedup_atoms: heavy_only_fallback`, TSCoverage `automorphism_count` and `dedup_basis` are no longer produced by the TS path (`dedup_basis`, `dedup_atoms` values stay valid for old records).
5. `pairing_measure/measure.py before` and `body.py` can no longer replay the removed fallback, so the NHC "before" column cannot be regenerated at HEAD.
6. The one skipped test is the suite's own skip; I did not look at which.

## Licence log

No third-party code or data was read. The pairing is the exact hierarchical node assignment written from its published pseudocode in slice 08; nothing was opened, fetched or summarised from any other source in this slice.
