---
slice: OPR.0.10.0.6
candidate_sha: 8eb39c684bb4bad4b23b188ca67f665a6856dab7
artifact_type: guard
verdict: CONCERNING
money_evidence: Tiers 1-4 ran on both engines; two gated rows flipped on GFN2 (a
  TS node with no searched sample has no audit); candidates await the operator;
  suites 4650/4647 exit 0
---

# Execute proof: OPR.0.10.0.6 heavy run 2 (Tiers 1-4, tier deltas, Phase 3 row)

Builder record, not a QA verdict. `Start` is `7a743ef`. The code commit is `8eb39c6` (generator,
its test, the regenerated record). No push, no tag. `<home>` is the home directory, `<tmp>` the
seat's disk scratch.

**Findings:** one gated row went pass -> fail on `t3.gfn2` and `t4.gfn2`
(`ts_topology_records_allowed_forming`; section 3). **Pending:** the eight candidate sets await the
operator's commit (requirement 5; section 7). **Phase 3 row:** complete for the default path, **not
yet for TJ** (slice 12 appends the CREST blocks).

## 1. Candidates of slices 05 and 09, and PM5

Slice 05 candidates `af02175`; slice 09 candidates `cfacbb9`. PM5 (mission NOTES) gives slice 06's
timeouts: GFN2 t1-t4 300 / 140 / 500 / 960 s, UMA 260 / 200 / 580 / 840 s; those were used. Task 1:
`hyper_codegraph.py index` -> `index: ok`.

## 2. Job lines, host checks, exits, walls (requirement 1)

Each: `hacf-host.py job run --job s06-<tier>-<engine> --rig eta-rxncat-hacf --ram-mb <4096 gfn2 |
6144 uma> -- bash <tmp>/s06-slot.sh <engine> <timeout> <tier>`. The slot runs the host check first
(blocking), then `timeout <s> .venv/bin/python -m pytest -p no:cacheprovider -s -rs -m "e2e and (xtb
or mlip_uma)" "tests/e2e/test_e2e9_five_tier.py::test_tier[<tier>.<engine>]"`, GFN2 inside
`systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`; `PYTHONFAULTHANDLER=1`,
`ETA_RXNCAT_XTB` set, disk `TMPDIR`, no `--gpu`. UMA ran on `device: cuda`. No 75, no refusal, no
timeout, no cap kill. No test was skipped: each command reports 1 passed or 1 failed.

| job | host check (MemAvailable MB / floor) | HEAD | job exit | engine exit | wall s | timeout s | pytest |
|---|---|---|---|---|---|---|---|
| s06-t1-gfn2 | ok, 20725 / 6144 | `7a743ef` | 0 | 0 | 18 | 300 | 1 passed |
| s06-t2-gfn2 | ok, 20856 / 6144 | `7a743ef` | 0 | 0 | 6 | 140 | 1 passed |
| s06-t3-gfn2 | ok, 20524 / 6144 | `7a743ef` | 1 | 1 | 19 | 500 | 1 failed |
| s06-t4-gfn2 | ok, 20428 / 6144 | `7a743ef` | 1 | 1 | 42 | 960 | 1 failed |
| s06-t1-uma | ok, 20798 / 8192 | `fa440b4` | 0 | 0 | 43 | 260 | 1 passed, 15 warnings |
| s06-t2-uma | ok, 20609 / 8192 | `fa440b4` | 0 | 0 | 36 | 200 | 1 passed, 15 warnings |
| s06-t3-uma | ok, 20336 / 8192 | `fa440b4` | 0 | 0 | 65 | 580 | 1 passed, 15 warnings |
| s06-t4-uma | ok, 20582 / 8192 | `fa440b4` | 0 | 0 | 78 | 840 | 1 passed, 15 warnings |

HEAD moved from `7a743ef` to `fa440b4` between the GFN2 and UMA jobs: slice 09's audit close-out
(records and `architecture.yml` only; no `src/` or `tests/` change). Nothing was rebased.

`openconf_max_out`: no Tier 1-4 plan carries an explicit value, so every command used the preset
default. No plan file, window or gate was changed.

## 3. Gate outcomes (requirement 2)

| tier x engine | rows by status | failed rows |
|---|---|---|
| t1.gfn2 | pass 6, reported 1 | none |
| t2.gfn2 | pass 4, reported 3 | none |
| t3.gfn2 | fail 1, pass 2, reported 2 | `t3.ts_topology_records_allowed_forming` |
| t4.gfn2 | fail 1, pass 3, reported 3 | `t4.ts_topology_records_allowed_forming` |
| t1.uma | pass 6, reported 1 | none |
| t2.uma | pass 5, reported 2 | none |
| t3.uma | pass 5 | none |
| t4.uma | pass 6, reported 1 | none |

Pass -> fail flips: exactly two, both `ts_topology_records_allowed_forming` (`t3.gfn2`, `t4.gfn2`).
Those two jobs exit 1 for that reason, with `assertions.json` and `tier_delta.json` written. Cause:
`five_tier.obs_ts_topology` returns False when a TS node has no `ts_sample` audit. On GFN2 openconf
generated nothing beyond the seed for the cyclopropene TS (`TS1a_n`: `generated_before_truncation`
1, samples = seed only), so no sample was searched and no audit written. Every audit that exists
has allowed changes equal to the forming bonds, and the node computed with its seed member. Reported,
not tuned (R16); the lead agrees (12-04 06:30Z) and has put the question to TJ; any harness change is
a separate replan. No other status changed.

## 4. `tier_delta.json` (requirement 3)

| tier x engine | sha256 | changed row ids |
|---|---|---|
| t1.gfn2 | `3a38fcd984750996915c8f244d830a10c3236bb2c67328c16a4b5af28900cf50` | `t1.boltzmann_g_not_above_lowest`, `t1.scis_supplement_reported`, `t1.weights_sum_to_one` |
| t2.gfn2 | `69e75e7ab77656b2e8e20c185c4782e637b57b4e12ff898d32ee2ecd1b2e63c2` | `t2.dG_r_gas_present`, `t2.dG_r_gas_window`, `t2.dG_r_solvated_reported`, `t2.second_run_gas_cache_hits_reported` |
| t3.gfn2 | `0be210bd4f5e3425b6d0153aa65bdc35054f7b63a04376d891c4f568c1d3c70a` | `t3.TS1a_n_dG_dagger_window`, `t3.TS1b_n_dG_dagger_window`, `t3.ts_topology_records_allowed_forming` |
| t4.gfn2 | `4d4aa95bb61e2b8fa847adf937439fc2174bf262df6eb77c68fe1f7372c260b2` | `t4.ddG_dagger_above_half`, `t4.ts_topology_records_allowed_forming` |
| t1.uma | `0acb9b72500fc4f48e172079faf393e488b17ed9a96f2b81cd0d231e9445fc46` | `t1.boltzmann_g_not_above_lowest`, `t1.conformers`, `t1.scis_supplement_reported` |
| t2.uma | `a09ab7e225c63c977e20f53161fd1e9ee24e1a908b343a6869a2606ba92c9e1f` | `t2.dG_r_gas_present`, `t2.dG_r_gas_window`, `t2.dG_r_solvated_reported`, `t2.second_run_gas_cache_hits_reported` |
| t3.uma | `005f701c9a007987ecd91513f3e0e17fba0c420f724066e90de3b52fa50153a8` | `t3.TS1a_n_dG_dagger_window`, `t3.TS1b_n_dG_dagger_window` |
| t4.uma | `1b3ba6ee2d134c23a8e374e5cb41215a8c420ae925af6a6c08638e809def64cf` | `t4.ddG_dagger_above_half` |

## 5. R16b (requirement 4)

Table in section 5 of the Phase 3 row below: openconf 8/10 with `diene_v1`, 0/2 with `none` (equal
on both engines' runs); engine-optimised members 3 of 5 s-cis on GFN2 and on UMA; PM10 beside it.

## 6. Acceptance record (requirement 6)

- `uv run --no-sync python tests/e2e/acceptance_record_v0100.py <tmp>/s06-run/accroot <out>`: exit 0
  twice, byte-equal; the third run wrote `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` (sha256
  `ce1daf41893d926f25ae3fa219d155690995cf36e6d1c4c296ad2433a035178b`, equal to the first two).
- `<tmp>/s06-verify-record.py`: exit 0. `version`, `proline_n_openconf`, `cu_ts`, `cu_min`, both
  `tiers.t5.*` blocks, every earlier citation and all 33 earlier `inputs` hashes equal the committed
  file. `inputs` now 79; `tiers` and `tier_delta` hold 10 keys; `t1_scis_supplement` is `reported`.
- The root is slice 09's accroot plus this slice's eight sets.
- `uv run --no-sync pytest -p no:cacheprovider -q tests/e2e/test_acceptance_record_v0100.py`: 14
  passed (new test, slice 05 audit finding 1: fail-closed on missing input, byte-stable).

## 7. Candidates (requirement 5): operator's commit pending

Seat writes to `tests/candidate_outputs/` are permission-denied (lead). 166 files staged in
`<tmp>/s06-run/final/`; manifest `<tmp>/s06-run/derived/MANIFEST.sha256` (sha256
`1f0b4ff76856cc2e3307cdc2775884a603c5d4b392c5acc23a9ba9d1280ca91e`). Excluded: the eight
`environment.json` files (they hold home paths; v0.9.0's fixtures have none). No file in the sets
holds a home path. Stores kept in `<tmp>/s06-run/state/` until the audit closes. `git show --stat`
goes here once the commit exists.

## 8. TS confirm/reject table (requirement 9)

Section 11 of the row below, generated from the `ts_review.json` rows (CPU step run by the harness
after each command). Lines: t3.gfn2 2, t3.uma 2, t4.gfn2 4, t4.uma 4, t5.uma 4, cu_ts.gfn2 1,
cu_ts.uma 2; t1, t2 and t5.gfn2 0. Total 19. H relabel 0. `mode_unavailable` none.

## 9. Required checks (requirement 8)

On code `8eb39c6`:

| check | exit | result |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | all checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1248 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 106 source files |
| full suite, extras (numpy 2.4.6) | 0 | 4650 passed, 1 skipped, 248 deselected |
| full suite, no-extras scratch venv (numpy 2.5.5) | 0 | 4647 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` (before `8eb39c6`) | 0 | 3524 tracked files, 0 violations |

Both suites ran through `hacf-host.py job run --job exec0100-06-final-<fork> --rig eta-rxncat-hacf
--ram-mb 4096 -- bash -c "<host check> && timeout 3000 <python> -m pytest -q -p no:cacheprovider"`,
host check ok, job exit 0 (06:45Z and 07:20Z). The 248 deselected tests (e2e, slow, gpu, xtb, MLIP)
were not run in these; Tiers 1-4 ran as section 2. The scratch venv is removed.

Commit: `8eb39c6`. While the suites ran, another seat committed `49a3037` (replan 7, new slice 13;
spec files only, slice 06's files untouched).

Ledger, after the commit: `ensure-node --from-spec` exit 2 (no `node_id`; nothing changed);
`hyper_codegraph.py index` exit 0; `hypergraph_updater.py --from-diff 7a743ef --apply --slice
OPR.0.10.0.6 --json` exit 0, run once. Dirty: `eta_rxncat_cli`, `_core`, `_hw_probe`, `_scaffold`,
`_species_runner`, `_store`; blast radius `needs_review`, 20 nodes; `lore_stale_candidates` empty.
The `--from-diff` range also holds `fa440b4` and `49a3037`, so their mission files are in
`unmapped`, with `spec/archive`, `spec/process` and the untracked files.

## 10. Deviations for the auditor

1. `tests/e2e/test_acceptance_record_v0100.py` is new and outside `hacf_touches` (lead addition).
2. Candidates not committed by this seat; all runs went to scratch (lead).
3. The harness writes `<root>/v0.9.0/<tier>.<engine>`; the manifest places them under `v0.10.0/`.
4. `environment.json` excluded from the candidate sets.
5. The record gained a `citations.tiers_1_4` entry.
6. R16b's s-cis criterion is the harness's `<= 90` degrees; the SPEC and PM10 say `< 90`.
7. `ensure-node --from-spec` not applicable (slice `node_id` null).
8. Each job is one pytest command per tier x engine; `ts_review` ran inside it, not as its own step.

## 11. Phase 3 row body (requirement 7)

Derived from scratch outputs before the candidates commit.

---

### Phase 3 row: v0.10.0, openconf as the default conformer search

**Not yet for TJ.** Complete for the default (openconf) path. Slice 12 appends one CREST block per TS template (mission R32); the page goes to TJ after that. Generated from `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` and the runs' `ts_review.json` rows. Free energies, and every dG-dagger and ddG-dagger, are quasi-RRHO (Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497). Candidate paths are under `tests/candidate_outputs/v0.10.0/` once the operator commits them; only TJ promotes to `tests/fixtures/v0.10.0/`, and v0.9.0's fixtures stay v0.9.0's record.

#### 1. Outcomes that changed (read first)

| tier x engine | row | v0.9.0 | v0.10.0 |
|---|---|---|---|
| t3.gfn2 | `t3.ts_topology_records_allowed_forming` | pass: True | fail: False |
| t4.gfn2 | `t4.ts_topology_records_allowed_forming` | pass: True | fail: False |

Both are the same finding (mission R16: reported, not tuned). The row asks that every TS node have a `ts_sample` topology audit whose allowed changes are its forming bonds; an audit is written only for a searched sample. On GFN2, openconf generated nothing beyond the seed pose for the cyclopropene + cyclopentadiene endo TS, so no sample was searched for that node and no audit exists. The node computed with its seed member, and every audit that does exist has allowed changes equal to the forming bonds. v0.9.0 (ETKDG) audited 9 samples of that node.

| tier x engine | run | TS node | samples searched | ts_sample audits | audits matching forming bonds |
|---|---|---|---|---|---|
| t3.gfn2 | main | `TS1a_n` | 0 | 0 | 0 of 0 |
| t3.gfn2 | main | `TS1b_n` | 1 | 1 | 1 of 1 |
| t4.gfn2 | pruned | `TS1b_n` | 1 | 1 | 1 of 1 |
| t4.gfn2 | pruned | `TS1b_x` | 1 | 1 | 1 of 1 |
| t4.gfn2 | unmapped | `TS1a_n` | 0 | 0 | 0 of 0 |
| t4.gfn2 | unmapped | `TS1a_x` | 1 | 1 | 1 of 1 |

No other row changed status on any tier x engine. New in v0.10.0: the reported `t1.scis_supplement_reported` row (section 5).

#### 2. Delta tables, v0.9.0 -> v0.10.0

Tiers 1-4 compare with the promoted `tests/fixtures/v0.9.0/` (`tier_delta.json`). Tier 5's `tier_delta.json` has an **empty v0.9.0 side** (no Tier 5 fixtures exist), so Tier 5 is compared with the v0.9.0 acceptance record instead. `*` marks a changed status or value.

##### t1.gfn2

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t1.boltzmann_g_not_above_lowest` | pass: -2.58e-04 | pass: -2.58e-04 | * |
| `t1.conformers` | pass: 5 | pass: 5 |  |
| `t1.kept_members_topology_intact` | pass: True | pass: True |  |
| `t1.lowest_has_no_imaginary_mode` | pass: True | pass: True |  |
| `t1.scis_supplement_reported` | - | reported: (object) | * |
| `t1.summary_written` | pass: True | pass: True |  |
| `t1.weights_sum_to_one` | pass: 0.000000 | pass: 1.11e-16 | * |

- sampler_used: v0.9.0 dimethoxybutadiene [etkdg] -> v0.10.0 dimethoxybutadiene [openconf]
- species_member_counts: v0.9.0 main/dimethoxybutadiene.0/gfn2 5 -> v0.10.0 main/dimethoxybutadiene.0/gfn2 5
- ts_ensemble_sizes: v0.9.0 - -> v0.10.0 -
- ts_member_counts_by_origin: v0.9.0 - -> v0.10.0 -

##### t1.uma

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t1.boltzmann_g_not_above_lowest` | pass: -3.58e-04 | pass: -3.56e-04 | * |
| `t1.conformers` | pass: 6 | pass: 5 | * |
| `t1.kept_members_topology_intact` | pass: True | pass: True |  |
| `t1.lowest_has_no_imaginary_mode` | pass: True | pass: True |  |
| `t1.scis_supplement_reported` | - | reported: (object) | * |
| `t1.summary_written` | pass: True | pass: True |  |
| `t1.weights_sum_to_one` | pass: 0.000000 | pass: 0.000000 |  |

- sampler_used: v0.9.0 dimethoxybutadiene [etkdg] -> v0.10.0 dimethoxybutadiene [openconf]
- species_member_counts: v0.9.0 main/dimethoxybutadiene.0/uma 6 -> v0.10.0 main/dimethoxybutadiene.0/uma 5
- ts_ensemble_sizes: v0.9.0 - -> v0.10.0 -
- ts_member_counts_by_origin: v0.9.0 - -> v0.10.0 -

##### t2.gfn2

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t2.dG_r_gas_present` | pass: -52.357855 | pass: -52.360179 | * |
| `t2.dG_r_gas_window` | reported: -52.357855 | reported: -52.360179 | * |
| `t2.dG_r_solvated_reported` | reported: -49.822530 | reported: -49.794279 | * |
| `t2.second_run_gas_cache_hits_reported` | reported: (object) | reported: (object) | * |
| `t2.second_run_gas_tasks_cached` | pass: True | pass: True |  |
| `t2.second_run_sp_tasks_computed` | pass: True | pass: True |  |
| `t2.summary_written` | pass: True | pass: True |  |

- sampler_used: v0.9.0 P1a_n [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg] -> v0.10.0 P1a_n [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]
- species_member_counts: v0.9.0 gas/P1a_n.0/gfn2 1; gas/cyclopentadiene.0/gfn2 1; gas/cyclopropene.0/gfn2 1; main/P1a_n.0/gfn2 1; main/P1a_n.0/gfn2_alpb_dioxane 1; main/cyclopentadiene.0/gfn2 1; main/cyclopentadiene.0/gfn2_alpb_dioxane 1; main/cyclopropene.0/gfn2 1; main/cyclopropene.0/gfn2_alpb_dioxane 1 -> v0.10.0 gas/P1a_n.0/gfn2 1; gas/cyclopentadiene.0/gfn2 1; gas/cyclopropene.0/gfn2 1; main/P1a_n.0/gfn2 1; main/P1a_n.0/gfn2_alpb_dioxane 1; main/cyclopentadiene.0/gfn2 1; main/cyclopentadiene.0/gfn2_alpb_dioxane 1; main/cyclopropene.0/gfn2 1; main/cyclopropene.0/gfn2_alpb_dioxane 1
- ts_ensemble_sizes: v0.9.0 - -> v0.10.0 -
- ts_member_counts_by_origin: v0.9.0 - -> v0.10.0 -

##### t2.uma

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t2.dG_r_gas_present` | pass: -32.005598 | pass: -32.001827 | * |
| `t2.dG_r_gas_window` | pass: -32.005598 | pass: -32.001827 | * |
| `t2.dG_r_solvated_reported` | reported: -50.158647 | reported: -50.132694 | * |
| `t2.second_run_gas_cache_hits_reported` | reported: (object) | reported: (object) | * |
| `t2.second_run_gas_tasks_cached` | pass: True | pass: True |  |
| `t2.second_run_sp_tasks_computed` | pass: True | pass: True |  |
| `t2.summary_written` | pass: True | pass: True |  |

- sampler_used: v0.9.0 P1a_n [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg] -> v0.10.0 P1a_n [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]
- species_member_counts: v0.9.0 gas/P1a_n.0/uma 1; gas/cyclopentadiene.0/uma 1; gas/cyclopropene.0/uma 1; main/P1a_n.0/gfn2_alpb_dioxane 1; main/P1a_n.0/uma 1; main/cyclopentadiene.0/gfn2_alpb_dioxane 1; main/cyclopentadiene.0/uma 1; main/cyclopropene.0/gfn2_alpb_dioxane 1; main/cyclopropene.0/uma 1 -> v0.10.0 gas/P1a_n.0/uma 1; gas/cyclopentadiene.0/uma 1; gas/cyclopropene.0/uma 1; main/P1a_n.0/gfn2_alpb_dioxane 1; main/P1a_n.0/uma 1; main/cyclopentadiene.0/gfn2_alpb_dioxane 1; main/cyclopentadiene.0/uma 1; main/cyclopropene.0/gfn2_alpb_dioxane 1; main/cyclopropene.0/uma 1
- ts_ensemble_sizes: v0.9.0 - -> v0.10.0 -
- ts_member_counts_by_origin: v0.9.0 - -> v0.10.0 -

##### t3.gfn2

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t3.TS1a_n_dG_dagger_window` | reported: 12.935009 | reported: 12.934188 | * |
| `t3.TS1b_n_dG_dagger_window` | reported: 18.444843 | reported: 18.444022 | * |
| `t3.summary_written` | pass: True | pass: True |  |
| `t3.ts_gates_pass` | pass: {TS1a_n: computed, TS1b_n: computed} | pass: {TS1a_n: computed, TS1b_n: computed} |  |
| `t3.ts_topology_records_allowed_forming` | pass: True | fail: False | * |

- sampler_used: v0.9.0 TS1a_n [etkdg]; TS1b_n [etkdg]; cyclobutene [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg] -> v0.10.0 TS1a_n [openconf]; TS1b_n [openconf]; cyclobutene [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]
- species_member_counts: v0.9.0 main/cyclobutene.0/gfn2 1; main/cyclopentadiene.0/gfn2 1; main/cyclopropene.0/gfn2 1 -> v0.10.0 main/cyclobutene.0/gfn2 1; main/cyclopentadiene.0/gfn2 1; main/cyclopropene.0/gfn2 1
- ts_ensemble_sizes: v0.9.0 main/TS1a_n/TS1a_n/gfn2 1; main/TS1b_n/TS1b_n/gfn2 1 -> v0.10.0 main/TS1a_n/TS1a_n/gfn2 1; main/TS1b_n/TS1b_n/gfn2 1
- ts_member_counts_by_origin: v0.9.0 main/TS1a_n/TS1a_n/gfn2 {seed: 1}; main/TS1b_n/TS1b_n/gfn2 {seed: 1} -> v0.10.0 main/TS1a_n/TS1a_n/gfn2 {seed: 1}; main/TS1b_n/TS1b_n/gfn2 {seed: 1}

##### t3.uma

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t3.TS1a_n_dG_dagger_window` | pass: 19.582111 | pass: 19.585613 | * |
| `t3.TS1b_n_dG_dagger_window` | pass: 29.094436 | pass: 29.097914 | * |
| `t3.summary_written` | pass: True | pass: True |  |
| `t3.ts_gates_pass` | pass: {TS1a_n: computed, TS1b_n: computed} | pass: {TS1a_n: computed, TS1b_n: computed} |  |
| `t3.ts_topology_records_allowed_forming` | pass: True | pass: True |  |

- sampler_used: v0.9.0 TS1a_n [etkdg]; TS1b_n [etkdg]; cyclobutene [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg] -> v0.10.0 TS1a_n [openconf]; TS1b_n [openconf]; cyclobutene [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]
- species_member_counts: v0.9.0 main/cyclobutene.0/uma 1; main/cyclopentadiene.0/uma 1; main/cyclopropene.0/uma 1 -> v0.10.0 main/cyclobutene.0/uma 1; main/cyclopentadiene.0/uma 1; main/cyclopropene.0/uma 1
- ts_ensemble_sizes: v0.9.0 main/TS1a_n/TS1a_n/uma 1; main/TS1b_n/TS1b_n/uma 1 -> v0.10.0 main/TS1a_n/TS1a_n/uma 1; main/TS1b_n/TS1b_n/uma 1
- ts_member_counts_by_origin: v0.9.0 main/TS1a_n/TS1a_n/uma {perturb: 1}; main/TS1b_n/TS1b_n/uma {perturb: 1} -> v0.10.0 main/TS1a_n/TS1a_n/uma {seed: 1}; main/TS1b_n/TS1b_n/uma {seed: 1}

##### t4.gfn2

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t4.ddG_dagger_above_half` | reported: 3.977290 | reported: 3.977290 | * |
| `t4.major_is_endo` | reported: endo | reported: endo |  |
| `t4.pruning_consistent` | pass: True | pass: True |  |
| `t4.pruning_fired_reported` | reported: {endo_exo_ddG: [downstream_exo_minor]} | reported: {endo_exo_ddG: [downstream_exo_minor]} |  |
| `t4.summary_written` | pass: True | pass: True |  |
| `t4.ts_gates_pass` | pass: True | pass: True |  |
| `t4.ts_topology_records_allowed_forming` | pass: True | fail: False | * |

- sampler_used: v0.9.0 TS1a_n [etkdg]; TS1a_x [etkdg]; TS1b_n [etkdg]; TS1b_x [etkdg]; cyclobutene [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg] -> v0.10.0 TS1a_n [openconf]; TS1a_x [openconf]; TS1b_n [openconf]; TS1b_x [openconf]; cyclobutene [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]
- species_member_counts: v0.9.0 pruned/cyclobutene.0/gfn2 1; pruned/cyclopentadiene.0/gfn2 1; unmapped/cyclopentadiene.0/gfn2 1; unmapped/cyclopropene.0/gfn2 1 -> v0.10.0 pruned/cyclobutene.0/gfn2 1; pruned/cyclopentadiene.0/gfn2 1; unmapped/cyclopentadiene.0/gfn2 1; unmapped/cyclopropene.0/gfn2 1
- ts_ensemble_sizes: v0.9.0 pruned/TS1b_n/TS1b_n/gfn2 1; pruned/TS1b_x/TS1b_x/gfn2 1; unmapped/TS1a_n/TS1a_n/gfn2 1; unmapped/TS1a_x/TS1a_x/gfn2 1 -> v0.10.0 pruned/TS1b_n/TS1b_n/gfn2 1; pruned/TS1b_x/TS1b_x/gfn2 1; unmapped/TS1a_n/TS1a_n/gfn2 1; unmapped/TS1a_x/TS1a_x/gfn2 1
- ts_member_counts_by_origin: v0.9.0 pruned/TS1b_n/TS1b_n/gfn2 {seed: 1}; pruned/TS1b_x/TS1b_x/gfn2 {perturb: 1}; unmapped/TS1a_n/TS1a_n/gfn2 {seed: 1}; unmapped/TS1a_x/TS1a_x/gfn2 {perturb: 1} -> v0.10.0 pruned/TS1b_n/TS1b_n/gfn2 {seed: 1}; pruned/TS1b_x/TS1b_x/gfn2 {openconf: 1}; unmapped/TS1a_n/TS1a_n/gfn2 {seed: 1}; unmapped/TS1a_x/TS1a_x/gfn2 {openconf: 1}

##### t4.uma

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t4.ddG_dagger_above_half` | pass: 4.601972 | pass: 4.602164 | * |
| `t4.major_is_endo` | pass: endo | pass: endo |  |
| `t4.pruning_consistent` | pass: True | pass: True |  |
| `t4.pruning_fired_reported` | reported: {} | reported: {} |  |
| `t4.summary_written` | pass: True | pass: True |  |
| `t4.ts_gates_pass` | pass: True | pass: True |  |
| `t4.ts_topology_records_allowed_forming` | pass: True | pass: True |  |

- sampler_used: v0.9.0 TS1a_n [etkdg]; TS1a_x [etkdg]; TS1b_n [etkdg]; TS1b_x [etkdg]; cyclobutene [etkdg]; cyclopentadiene [etkdg]; cyclopropene [etkdg]; downstream_exo_minor [etkdg] -> v0.10.0 TS1a_n [openconf]; TS1a_x [openconf]; TS1b_n [openconf]; TS1b_x [openconf]; cyclobutene [openconf]; cyclopentadiene [openconf]; cyclopropene [openconf]; downstream_exo_minor [openconf]
- species_member_counts: v0.9.0 pruned/cyclobutene.0/uma 1; pruned/cyclopentadiene.0/uma 1; pruned/downstream_exo_minor.0/uma 1; unmapped/cyclopentadiene.0/uma 1; unmapped/cyclopropene.0/uma 1 -> v0.10.0 pruned/cyclobutene.0/uma 1; pruned/cyclopentadiene.0/uma 1; pruned/downstream_exo_minor.0/uma 1; unmapped/cyclopentadiene.0/uma 1; unmapped/cyclopropene.0/uma 1
- ts_ensemble_sizes: v0.9.0 pruned/TS1b_n/TS1b_n/uma 1; pruned/TS1b_x/TS1b_x/uma 1; unmapped/TS1a_n/TS1a_n/uma 1; unmapped/TS1a_x/TS1a_x/uma 1 -> v0.10.0 pruned/TS1b_n/TS1b_n/uma 1; pruned/TS1b_x/TS1b_x/uma 1; unmapped/TS1a_n/TS1a_n/uma 1; unmapped/TS1a_x/TS1a_x/uma 1
- ts_member_counts_by_origin: v0.9.0 pruned/TS1b_n/TS1b_n/uma {perturb: 1}; pruned/TS1b_x/TS1b_x/uma {seed: 1}; unmapped/TS1a_n/TS1a_n/uma {seed: 1}; unmapped/TS1a_x/TS1a_x/uma {perturb: 1} -> v0.10.0 pruned/TS1b_n/TS1b_n/uma {openconf: 1}; pruned/TS1b_x/TS1b_x/uma {openconf: 1}; unmapped/TS1a_n/TS1a_n/uma {seed: 1}; unmapped/TS1a_x/TS1a_x/uma {seed: 1}

##### t5.gfn2

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t5.dma_O13_ts_gate` | reported: failed | reported: failed |  |
| `t5.dma_N14p_ts_gate` | reported: failed | reported: failed |  |
| `t5.dma_gap_negative` | not_computable: None | not_computable: None |  |
| `t5.spectator_rings_intact` | reported: True | reported: True |  |
| `t5.dma_gap_literature` | not_computable: None | not_computable: None |  |
| `t5.proline_gap_reported` | not_computable: None | not_computable: None |  |
| `t5.proline_span_reported` | not_computable: None | not_computable: None |  |
| `t5.proline_O_outcome_reported` | reported: failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) | reported: failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) |  |
| `t5.proline_N_outcome_reported` | reported: failed:all_templates_failed (seed:ts_search_failed:max_steps) | reported: failed:all_templates_failed (seed:ts_search_failed:max_steps) |  |
| `t5.N14_outcome_reported` | reported: failed:all_templates_failed (seed:gate_failed:forming_overlap) | reported: failed:all_templates_failed (seed:gate_failed:forming_overlap) |  |
| `t5.wiring_tdi_is_enamine` | not_computable: None | not_computable: None |  |
| `t5.wiring_tdts_is_O_Anti_10` | not_computable: None | not_computable: None |  |
| `t5.wiring_tof_span_positive` | not_computable: None | not_computable: None |  |
| `t5.wiring_tof_sos_positive` | not_computable: None | not_computable: None |  |
| `t5.wiring_dG_rxn_finite` | not_computable: None | not_computable: None |  |
| `t5.summary_written` | pass: True | pass: True |  |

- sampler_used: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N [etkdg]; TS_dma_N14 [etkdg]; TS_dma_O [etkdg]; TS_proline_N [etkdg]; TS_proline_O [etkdg]; dimethylamine_enamine [openconf]; nitrosobenzene [openconf]; product [openconf]; proline_enamine [openconf]; propanal [openconf]
- species_member_counts: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/dimethylamine_enamine.0/gfn2 1; TS_dma_N/nitrosobenzene.0/gfn2 1; TS_dma_N14/dimethylamine_enamine.0/gfn2 1; TS_dma_N14/nitrosobenzene.0/gfn2 1; TS_dma_O/dimethylamine_enamine.0/gfn2 1; TS_dma_O/nitrosobenzene.0/gfn2 1; TS_proline_N/nitrosobenzene.0/gfn2 1; TS_proline_N/proline_enamine.0/gfn2 7; TS_proline_O/nitrosobenzene.0/gfn2 1; TS_proline_O/product.0/gfn2 10; TS_proline_O/proline_enamine.0/gfn2 7; TS_proline_O/propanal.0/gfn2 2
- ts_ensemble_sizes: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/TS_dma_N/N_14_prime/gfn2 0; TS_dma_N14/TS_dma_N14/N_14/gfn2 0; TS_dma_O/TS_dma_O/O_13/gfn2 0; TS_proline_N/TS_proline_N/N_Anti_12/gfn2 0; TS_proline_O/TS_proline_O/O_Anti_10/gfn2 0; TS_proline_O/TS_proline_O/O_Syn_11/gfn2 0
- ts_member_counts_by_origin: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/TS_dma_N/N_14_prime/gfn2 {}; TS_dma_N14/TS_dma_N14/N_14/gfn2 {}; TS_dma_O/TS_dma_O/O_13/gfn2 {}; TS_proline_N/TS_proline_N/N_Anti_12/gfn2 {}; TS_proline_O/TS_proline_O/O_Anti_10/gfn2 {}; TS_proline_O/TS_proline_O/O_Syn_11/gfn2 {}

##### t5.uma

| row | v0.9.0 | v0.10.0 | |
|---|---|---|---|
| `t5.dma_O13_ts_gate` | pass: computed | pass: computed |  |
| `t5.dma_N14p_ts_gate` | pass: computed | pass: computed |  |
| `t5.dma_gap_negative` | pass: -6.852704 | pass: -6.852793 | * |
| `t5.spectator_rings_intact` | pass: True | pass: True |  |
| `t5.dma_gap_literature` | reported: -6.852704 | reported: -6.852793 | * |
| `t5.proline_gap_reported` | not_computable: None | not_computable: None |  |
| `t5.proline_span_reported` | not_computable: None | not_computable: None |  |
| `t5.proline_O_outcome_reported` | reported: failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) | reported: failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) |  |
| `t5.proline_N_outcome_reported` | reported: computed@N_Anti_12 | reported: computed@N_Anti_12 |  |
| `t5.N14_outcome_reported` | reported: computed@N_14 | reported: computed@N_14 |  |
| `t5.wiring_tdi_is_enamine` | not_computable: None | not_computable: None |  |
| `t5.wiring_tdts_is_O_Anti_10` | not_computable: None | not_computable: None |  |
| `t5.wiring_tof_span_positive` | not_computable: None | not_computable: None |  |
| `t5.wiring_tof_sos_positive` | not_computable: None | not_computable: None |  |
| `t5.wiring_dG_rxn_finite` | not_computable: None | not_computable: None |  |
| `t5.summary_written` | pass: True | pass: True |  |

- sampler_used: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N [openconf]; TS_dma_N14 [openconf]; TS_dma_O [openconf]; TS_proline_N [openconf]; TS_proline_O [etkdg]; dimethylamine_enamine [openconf]; nitrosobenzene [openconf]; product [openconf]; proline_enamine [openconf]; propanal [openconf]
- species_member_counts: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/dimethylamine_enamine.0/uma 1; TS_dma_N/nitrosobenzene.0/uma 1; TS_dma_N14/dimethylamine_enamine.0/uma 1; TS_dma_N14/nitrosobenzene.0/uma 1; TS_dma_O/dimethylamine_enamine.0/uma 1; TS_dma_O/nitrosobenzene.0/uma 1; TS_proline_N/nitrosobenzene.0/uma 1; TS_proline_N/proline_enamine.0/uma 7; TS_proline_O/nitrosobenzene.0/uma 1; TS_proline_O/product.0/uma 10; TS_proline_O/proline_enamine.0/uma 7; TS_proline_O/propanal.0/uma 2
- ts_ensemble_sizes: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/TS_dma_N/N_14_prime/uma 1; TS_dma_N14/TS_dma_N14/N_14/uma 1; TS_dma_O/TS_dma_O/O_13/uma 1; TS_proline_N/TS_proline_N/N_Anti_12/uma 1; TS_proline_O/TS_proline_O/O_Anti_10/uma 0; TS_proline_O/TS_proline_O/O_Syn_11/uma 0
- ts_member_counts_by_origin: v0.9.0 (no fixture) -> v0.10.0 TS_dma_N/TS_dma_N/N_14_prime/uma {openconf: 1}; TS_dma_N14/TS_dma_N14/N_14/uma {seed: 1}; TS_dma_O/TS_dma_O/O_13/uma {openconf: 1}; TS_proline_N/TS_proline_N/N_Anti_12/uma {openconf: 1}; TS_proline_O/TS_proline_O/O_Anti_10/uma {}; TS_proline_O/TS_proline_O/O_Syn_11/uma {}

#### 3. TS ensembles and selectivity (Q-T2 B)

Ensemble sizes and members by origin per template are in each table above. In Tiers 3 and 4 every TS ensemble holds one member on both versions; the member's origin changed in several (`perturb` in v0.9.0, `seed` or `openconf` now). In Tier 5 openconf added no new TS structure (slice 05 proof section 3).

| tier x engine | plan | major | v0.9.0 ddG-dagger (kcal/mol) | v0.10.0 ddG-dagger (kcal/mol) | v0.9.0 selectivity % | v0.10.0 selectivity % |
|---|---|---|---|---|---|---|
| t4.gfn2 | `79e574beaad6` | endo | 1.753225 | 1.753226 | 90.1384 | 90.1384 |
| t4.gfn2 | `f2408075bd22` | endo | 3.977290 | 3.977290 | 99.7573 | 99.7573 |
| t4.uma | `fbf6aab37a07` | endo | 1.410330 | 1.410326 | 83.0635 | 83.0634 |
| t4.uma | `f4a446926dec` | endo | 4.601972 | 4.602164 | 99.9154 | 99.9154 |

Rows are paired by rank of ddG-dagger, since the plan hash of a pruned run changes with the exo start it relaxes. Tiers 1-3 have no selectivity row; Tier 5's selectivity-related rows are in its tables above (not computable on both versions, except the reported dimethylamine gap).

#### 4. PM7 re-pins (slices 02 and 03 proofs)

- Slice 02 (minima flip): 26 test failures, a 18 / b 5 / c 3; none a product defect. a = tests of ETKDG behaviour now say `sampler: etkdg`; b = pre-v0.10.0 pins kept, the plan made `etkdg` test-side. **Class c, for TJ:** the summary writes one more file, `samplers.csv`.
- Slice 03 (TS flip): a 35 / b 6 / c 6. **Class c, for TJ:** graft pre-relaxation and its cache key now hold core plus face closure; three new bind codes; `samplers.csv` gains `kind=ts` rows. The Cu TS openconf pins also moved by design (T18).

#### 5. The `diene_v1` supplement and Tier 1's s-cis row (R16b, reported, never gated)

`diene_v1` widens openconf's torsion rule `crystalff_205` to {180, +40, -40} degrees; it is on by default and recorded. SHA-256 `6d39843e963a12d3ffd58415691fb9aff554840b18bd6ee036dcd67d6df7c963`. Species `C=C(/C=C/OC)OC`, seed 42; s-cis = |phi(0-1-2-3)| <= 90 deg.

| count (s-cis / total) | with `diene_v1` | with `none` |
|---|---|---|
| this slice, openconf, default preset and window | 8 / 10 | 0 / 2 |
| PM7 audit (slice 02), preset `ensemble` | 8 / 10 | 0 / 2 |
| PM7 audit (slice 02), preset `rapid` | 4 / 5 | 0 / 5 |
| PM10 (resolve), `ensemble` and `spectroscopic` / `rapid` | 8 / 10 and 4 / 5 | 0 s-cis in all 35 preset x window pairs |

| engine-optimised members (Tier 1 run) | s-cis | total | without geometry |
|---|---|---|---|
| gfn2 (main) | 3 | 5 | 0 |
| uma (main) | 3 | 5 | 0 |

PM10's cause: openconf's rule `crystalff_205` gives that rotor one angle, 180 degrees; it is not an energy window effect (PM10's criterion reads < 90 deg, the harness's <= 90 deg). The supplement covers the diene C-C single bond only, not the enol ether C-O, enamine C-N, acid C-OH or nitrosoarene C-N rotors.

#### 6. proline_N (slice 05)

`proline_n_openconf` = **not_handled** (criterion (b) >= 1 on UMA).

| engine | openconf samples | distinct members | merged |
|---|---|---|---|
| gfn2 | 0 | 0 | 0 |
| uma | 1 | 0 | 1 |

#### 7. Cu TS and Cu minimum (slices 05 and 09)

Derived from openconf's Rowan example; no paper behind them. TJ sees the Cu TS once on its own page, built by the advisor after slice 09's audit; it is not repeated here beyond these facts.

| run | node | located | members (source, imag. cm-1, weight) | wall s |
|---|---|---|---|---|
| cu_ts.gfn2 | computed | True | m0 seed, -1315.95, 1.000 | 358 |
| cu_ts.uma | computed | True | m0 seed, -943.67, 0.016; m2 openconf:3, -948.84, 0.984 | 442 |

Cu minimum (UMA, recipe from the lowest-G TS member): recipe passed True, 0 imaginary modes, 0 bonds lost, 0 gained; `cu_min` search: 6 conformers (openconf).
Cu GFN2 searched none of its openconf samples (max_out 1 left only the seed's duplicate). The bound 7-atom frozen set leaves 9 distinct Cu poses (36 with 4 atoms): a cheap follow-up TJ can request (slice 05).

#### 8. Frozen-atom design

Frozen atoms are a project concept: forming-bond atoms, the constrained core and the face closure, recorded with their reasons. Frozen atoms are held in sampling and pre-/graft relaxation, never in P-RFO.

#### 9. Forming H-C window check (PM12, ADR-0086, slice 09)

- Window 1.2-1.9 A for every forming H-C bond (TJ Q-HC1 A). 7 good TSs list a forming H-C bond, at 1.2695-1.4351 A, all inside. The Cu TS is 1.667 A (eSEN seed), 1.578 A (UMA), 1.520 A (GFN2). The one H-C outside is a TJ "bad" (2.07 A). **No outlier.**
- The 5 NHC TS5RR/TS5SS TSs list no forming bond, so none has a forming H-C bond. L1_R from the paper SI (1.2695 A, not committed) is 0.07 A above the lower bound, under ADR-0077's 0.10 A rule: TJ's ruling is needed when a release commits it (ADR-0086).

#### 10. Walls of this slice's runs (job `engine_exit` wall, s)

| tier | GFN2 wall / timeout | UMA wall / timeout |
|---|---|---|
| t1 | 18 / 300 | 43 / 260 |
| t2 | 6 / 140 | 36 / 200 |
| t3 | 19 / 500 | 65 / 580 |
| t4 | 42 / 960 | 78 / 840 |

#### 11. TS confirm/reject table (T16, TJ Q-C8 A)

Indices are 0-based. Pair distances are d- / d(TS) / d+ in angstrom at 0.05 A max-atom displacement along the imaginary mode. Lines per set (H relabel lines): t1.gfn2 0 (0), t1.uma 0 (0), t2.gfn2 0 (0), t2.uma 0 (0), t3.gfn2 2 (0), t3.uma 2 (0), t4.gfn2 4 (0), t4.uma 4 (0), t5.gfn2 0 (0), t5.uma 4 (0), cu_ts.gfn2 1 (0), cu_ts.uma 2 (0). Total 19. mode_unavailable: none. A set with 0 lines has no gated TS.

| TS id | tier x engine | imag. cm-1 (modes) | pairs | xyz, mode file | identity | TJ verdict (confirm/reject + note) |
|---|---|---|---|---|---|---|
| `TS1a_n.TS1a_n.gfn2.m0` | t3.gfn2 | -290.3 (1) | C1-C2 2.502 / 2.405 / 2.308 (forming); C3-C5 2.502 / 2.405 / 2.308 (forming); C3-H13 2.901 / 2.826 / 2.750 (other); C2-H9 2.901 / 2.826 / 2.750 (other); C1-C3 3.048 / 2.972 / 2.898 (other) | `tests/candidate_outputs/v0.10.0/t3.gfn2/runs/main/TS1a_n.TS1a_n.gfn2.m0.xyz`, `tests/candidate_outputs/v0.10.0/t3.gfn2/runs/main/TS1a_n.TS1a_n.gfn2.m0.mode.json` | exact | |
| `TS1b_n.TS1b_n.gfn2.m0` | t3.gfn2 | -392.4 (1) | C1-C2 2.204 / 2.304 / 2.403 (forming); C3-C5 2.205 / 2.304 / 2.403 (forming); C2-C5 2.834 / 2.907 / 2.982 (other); C1-C3 2.833 / 2.907 / 2.981 (other); C3-H12 2.670 / 2.739 / 2.809 (other) | `tests/candidate_outputs/v0.10.0/t3.gfn2/runs/main/TS1b_n.TS1b_n.gfn2.m0.xyz`, `tests/candidate_outputs/v0.10.0/t3.gfn2/runs/main/TS1b_n.TS1b_n.gfn2.m0.mode.json` | exact | |
| `TS1a_n.TS1a_n.uma.m0` | t3.uma | -453.2 (1) | C1-C2 2.383 / 2.294 / 2.204 (forming); C3-C5 2.371 / 2.281 / 2.191 (forming); C1-C3 2.952 / 2.886 / 2.822 (other); C2-C5 2.944 / 2.878 / 2.814 (other); C2-H9 2.794 / 2.735 / 2.676 (other) | `tests/candidate_outputs/v0.10.0/t3.uma/runs/main/TS1a_n.TS1a_n.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/t3.uma/runs/main/TS1a_n.TS1a_n.uma.m0.mode.json` | exact | |
| `TS1b_n.TS1b_n.uma.m0` | t3.uma | -577.2 (1) | C1-C2 2.108 / 2.207 / 2.305 (forming); C3-C5 2.109 / 2.207 / 2.304 (forming); C1-C3 2.775 / 2.841 / 2.910 (other); C2-C5 2.775 / 2.841 / 2.909 (other); C2-H8 2.611 / 2.664 / 2.718 (other) | `tests/candidate_outputs/v0.10.0/t3.uma/runs/main/TS1b_n.TS1b_n.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/t3.uma/runs/main/TS1b_n.TS1b_n.uma.m0.mode.json` | exact | |
| `TS1b_n.TS1b_n.gfn2.m0` | t4.gfn2 | -392.4 (1) | C1-C2 2.204 / 2.304 / 2.403 (forming); C3-C5 2.205 / 2.304 / 2.403 (forming); C2-C5 2.834 / 2.907 / 2.982 (other); C1-C3 2.833 / 2.907 / 2.981 (other); C3-H12 2.670 / 2.739 / 2.809 (other) | `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/pruned/TS1b_n.TS1b_n.gfn2.m0.xyz`, `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/pruned/TS1b_n.TS1b_n.gfn2.m0.mode.json` | exact | |
| `TS1b_x.TS1b_x.gfn2.m1` | t4.gfn2 | -405.6 (1) | C1-C2 2.416 / 2.317 / 2.219 (forming); C3-C5 2.416 / 2.317 / 2.219 (forming); C1-C3 2.992 / 2.918 / 2.845 (other); C2-C5 2.992 / 2.918 / 2.845 (other); C2-H8 2.818 / 2.749 / 2.680 (other) | `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/pruned/TS1b_x.TS1b_x.gfn2.m1.xyz`, `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/pruned/TS1b_x.TS1b_x.gfn2.m1.mode.json` | exact | |
| `TS1a_n.TS1a_n.gfn2.m0` | t4.gfn2 | -290.3 (1) | C1-C2 2.502 / 2.405 / 2.308 (forming); C3-C5 2.502 / 2.405 / 2.308 (forming); C3-H13 2.901 / 2.826 / 2.750 (other); C2-H9 2.901 / 2.826 / 2.750 (other); C1-C3 3.048 / 2.972 / 2.898 (other) | `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/unmapped/TS1a_n.TS1a_n.gfn2.m0.xyz`, `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/unmapped/TS1a_n.TS1a_n.gfn2.m0.mode.json` | exact | |
| `TS1a_x.TS1a_x.gfn2.m1` | t4.gfn2 | -370.0 (1) | C1-C2 2.473 / 2.375 / 2.277 (forming); C3-C5 2.473 / 2.375 / 2.277 (forming); C2-C5 3.025 / 2.950 / 2.875 (other); C1-C3 3.025 / 2.950 / 2.875 (other); C3-H13 2.885 / 2.812 / 2.738 (other) | `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/unmapped/TS1a_x.TS1a_x.gfn2.m1.xyz`, `tests/candidate_outputs/v0.10.0/t4.gfn2/runs/unmapped/TS1a_x.TS1a_x.gfn2.m1.mode.json` | exact | |
| `TS1b_n.TS1b_n.uma.m1` | t4.uma | -577.2 (1) | C1-C2 2.108 / 2.207 / 2.305 (forming); C3-C5 2.109 / 2.207 / 2.304 (forming); C1-C3 2.775 / 2.841 / 2.910 (other); C2-C5 2.775 / 2.841 / 2.909 (other); C2-H8 2.610 / 2.664 / 2.718 (other) | `tests/candidate_outputs/v0.10.0/t4.uma/runs/pruned/TS1b_n.TS1b_n.uma.m1.xyz`, `tests/candidate_outputs/v0.10.0/t4.uma/runs/pruned/TS1b_n.TS1b_n.uma.m1.mode.json` | exact | |
| `TS1b_x.TS1b_x.uma.m1` | t4.uma | -553.4 (1) | C1-C2 2.304 / 2.206 / 2.109 (forming); C3-C5 2.349 / 2.260 / 2.171 (forming); C1-C3 2.914 / 2.848 / 2.783 (other); C2-C5 2.941 / 2.876 / 2.812 (other); C2-H8 2.713 / 2.659 / 2.605 (other) | `tests/candidate_outputs/v0.10.0/t4.uma/runs/pruned/TS1b_x.TS1b_x.uma.m1.xyz`, `tests/candidate_outputs/v0.10.0/t4.uma/runs/pruned/TS1b_x.TS1b_x.uma.m1.mode.json` | exact | |
| `TS1a_n.TS1a_n.uma.m0` | t4.uma | -453.2 (1) | C1-C2 2.383 / 2.294 / 2.204 (forming); C3-C5 2.371 / 2.281 / 2.191 (forming); C1-C3 2.952 / 2.886 / 2.822 (other); C2-C5 2.944 / 2.878 / 2.814 (other); C2-H9 2.794 / 2.735 / 2.676 (other) | `tests/candidate_outputs/v0.10.0/t4.uma/runs/unmapped/TS1a_n.TS1a_n.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/t4.uma/runs/unmapped/TS1a_n.TS1a_n.uma.m0.mode.json` | exact | |
| `TS1a_x.TS1a_x.uma.m0` | t4.uma | -444.2 (1) | C1-C2 2.402 / 2.306 / 2.209 (forming); C3-C5 2.446 / 2.358 / 2.271 (forming); C1-C3 2.973 / 2.904 / 2.837 (other); C2-C5 2.999 / 2.931 / 2.864 (other); C2-H9 2.811 / 2.748 / 2.686 (other) | `tests/candidate_outputs/v0.10.0/t4.uma/runs/unmapped/TS1a_x.TS1a_x.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/t4.uma/runs/unmapped/TS1a_x.TS1a_x.uma.m0.mode.json` | exact | |
| `TS_dma_N.N_14_prime.uma.m1` | t5.uma | -431.6 (1) | C2-N4 1.876 / 1.792 / 1.709 (forming); C2-C11 2.737 / 2.689 / 2.641 (other); C2-O5 2.544 / 2.496 / 2.448 (other); C3-N4 2.770 / 2.729 / 2.688 (other) | `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/TS_dma_N.N_14_prime.uma.m1.xyz`, `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/TS_dma_N.N_14_prime.uma.m1.mode.json` | exact | |
| `TS_dma_N14.N_14.uma.m0` | t5.uma | -523.4 (1) | C2-N4 1.820 / 1.725 / 1.631 (forming); C3-N4 2.783 / 2.725 / 2.666 (other); C2-C11 2.494 / 2.449 / 2.404 (other); C2-O5 2.485 / 2.442 / 2.399 (other) | `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/TS_dma_N14.N_14.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/TS_dma_N14.N_14.uma.m0.mode.json` | exact | |
| `TS_dma_O.O_13.uma.m1` | t5.uma | -504.8 (1) | C11-O13 1.774 / 1.694 / 1.614 (forming); C11-N14 2.570 / 2.525 / 2.480 (other); O13-C26 2.533 / 2.496 / 2.459 (other); O13-H29 2.846 / 2.812 / 2.778 (other) | `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/TS_dma_O.O_13.uma.m1.xyz`, `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/TS_dma_O.O_13.uma.m1.mode.json` | exact | |
| `TS_proline_N.N_Anti_12.uma.m1` | t5.uma | -422.8 (1) | C8-N10 1.906 / 1.819 / 1.733 (forming); C8-C12 2.727 / 2.678 / 2.630 (other); C8-O11 2.598 / 2.552 / 2.505 (other); N10-C32 2.774 / 2.730 / 2.687 (other) | `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1.xyz`, `tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1.mode.json` | exact | |
| `cu_ts.cu_ts.gfn2.m0` | cu_ts.gfn2 | -1316.0 (1) | Cu78-C80 1.902 / 1.902 / 1.901 (forming); H79-C81 1.574 / 1.520 / 1.465 (forming); H59-H79 2.504 / 2.552 / 2.601 (other); H79-C80 2.559 / 2.520 / 2.480 (other); H79-C82 2.336 / 2.297 / 2.259 (other) | `tests/candidate_outputs/v0.10.0/cu_ts.gfn2/cu_ts.cu_ts.gfn2.m0.xyz`, `tests/candidate_outputs/v0.10.0/cu_ts.gfn2/cu_ts.cu_ts.gfn2.m0.mode.json` | exact | |
| `cu_ts.cu_ts.uma.m0` | cu_ts.uma | -943.7 (1) | Cu78-C80 2.072 / 2.070 / 2.067 (forming); H79-C81 1.633 / 1.578 / 1.523 (forming); H59-H79 2.437 / 2.481 / 2.526 (other); H79-C80 2.600 / 2.561 / 2.523 (other); H79-C82 2.300 / 2.261 / 2.223 (other) | `tests/candidate_outputs/v0.10.0/cu_ts.uma/cu_ts.cu_ts.uma.m0.xyz`, `tests/candidate_outputs/v0.10.0/cu_ts.uma/cu_ts.cu_ts.uma.m0.mode.json` | exact | |
| `cu_ts.cu_ts.uma.m2` | cu_ts.uma | -948.8 (1) | Cu78-C80 2.072 / 2.070 / 2.068 (forming); H79-C81 1.634 / 1.579 / 1.525 (forming); H59-H79 2.451 / 2.496 / 2.541 (other); H79-C82 2.317 / 2.278 / 2.239 (other); H79-C80 2.606 / 2.567 / 2.529 (other) | `tests/candidate_outputs/v0.10.0/cu_ts.uma/cu_ts.cu_ts.uma.m2.xyz`, `tests/candidate_outputs/v0.10.0/cu_ts.uma/cu_ts.cu_ts.uma.m2.mode.json` | exact | |
