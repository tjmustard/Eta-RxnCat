---
slice: OPR.0.10.7.5
candidate_sha: 58775f1
artifact_type: guard
verdict: PASS
money_evidence: "15 runs on our structures, no gated row pass to fail, 3 CREST inputs replaced, relabel examples missing, suites +11, 86.0 of 90 GPU min"
---

# Slice 05 (OPR.0.10.7.5): the 17 run plans on our structures, 15 runs, for TJ's page

Start `9641d31`. HACF v0.6.18. Commits: C1 `c0e2243` (renderer, proton check, 11 tests), `2dced28`
(candidates, 309 files), `d535e13` (link file, CREST block driver), `cf1f5c9` (environment records),
`58775f1` (CREST inputs, two re-pinned numbers) and the close-out commit. `git diff 9641d31..HEAD -- src` is empty.
No coordinate is printed here or in any row. Nothing is pushed.

## Mini-requirements

| # | Requirement | Evidence |
|---|---|---|
| 1 | 17 plans bind, 15 run | All 17 rendered plans load and bind (and the 17 old ones). Run: 14 tier runs (t1 to t5 on GFN2 and UMA, t5 per node) and 1 CREST. Not run: `e2e8/t3_ts1a_n_dft`, `e2e8/hf13_ts1b_x_graft.uma` (rendered and bound only) |
| 2 | Plan sha256s match slice 04's records | `own_plans.load_ours` matches every molecule, TS and graft by sha256 to `docs/prd/v0.10.7/structures/*.json` and refuses a mismatch (test `test_checked_refuses_a_wrong_sha256`) |
| 3 | Field comparison shows only structures, proton moves, removed node, and the lead-ruled own embed | `compare` classes every difference: t1 structure 1; t2 3; t3 5; t4 unmapped 4, mapped 6; hf13 4; dft 3; each t5: structure 8, own_embed 2, proton_move 3, removed_node 25. Unexpected: 0 in all 17. Frozen-atom lists equal everywhere (the O_13 entry dropped) |
| 4 | No gated row pass to fail | `own_plans rows` over all ten tier runs: no `stop` row. Two pre-ruled rows fail on UMA: `t5.dma_O13_ts_gate` and `t5.dma_gap_negative` (O_13 dropped, TJ 2026-12-21). New-fail wiring rows: none (the UMA t5 wiring and proline rows went not_computable to pass or reported) |
| 5 | Changed-row table from both assertions.json with none missing | `changed_rows.json` in the candidates: 88 rows over ten runs, none missing on either side; classes same 59, value_changed 18, status_changed 9, pre_ruled 2 |
| 6 | Proton limit checked and tested | `proton_status` and 3 tests; every counted proline member is within 2.2 A with no H moved (N_Anti_12 member at 1.52 A, O_Anti_10 member at 1.67 A, in t5.uma and in the CREST run). No row passes only by the declaration |
| 7 | Candidates committed alone | Committed in `2dced28` (309 files, `tests/candidate_outputs/v0.10.7/`). Deviation: `tests/e2e/own_plans.py` rode in that commit (accepted by the lead). The ten `environment.json` files were rewritten with `<home>` in `cf1f5c9` after the scrub refused them |
| 8 | Page inputs | Below |
| 9 | Link file | `docs/prd/v0.10.7/structures/O_Anti_10.try2_link.json`: plan sha256 and digest re-rendered offline equal, 3 stage rows (constrained_preopt, ts_opt, frequency), max geometry difference 4.96e-6 A, CPU only, no engine |
| 10 | GPU at most 1.5 h | 86.0 min engine-job lane time (below) |

## The 17 plans (`plan_digest` old and new, first 12 hex; differences by kind)

| Plan | Engine | Status | Digest old | Digest new | Differences |
|---|---|---|---|---|---|
| `e2e8/hf13_ts1b_x_graft.uma` | uma | bound only | `ac534e5893f5` | `a1e8fa026380` | {'structure': 4} |
| `e2e8/t3_ts1a_n_dft` | uma | bound only | `78af1daad63e` | `bdb6f4cae6e4` | {'structure': 3} |
| `e2e8/t4_endo_exo_unmapped.gfn2` | gfn2 | run | `f2408075bd22` | `338d39f7b126` | {'structure': 4} |
| `e2e8/t4_endo_exo_unmapped.uma` | uma | run | `f4a446926dec` | `ef3e79bce39d` | {'structure': 4} |
| `e2e8/t4_mapped_selectivity_pruned.gfn2` | gfn2 | run | `f5c56caf3894` | `377caeff9bbb` | {'structure': 6} |
| `e2e8/t4_mapped_selectivity_pruned.uma` | uma | run | `31f88e7fd6be` | `0cade34c5b88` | {'structure': 6} |
| `e2e9/t1.gfn2` | gfn2 | run | `6ab60da7434c` | `ff0d3daef974` | {'structure': 1} |
| `e2e9/t1.uma` | uma | run | `3ab318dcf436` | `bda98a6fd28d` | {'structure': 1} |
| `e2e9/t2.gfn2.gas` | gfn2 | run | `f28ba0b62d46` | `6bc5b5c96372` | {'structure': 3} |
| `e2e9/t2.gfn2` | gfn2 | run | `53c0449d99a0` | `5ae5f80727ed` | {'structure': 3} |
| `e2e9/t2.uma.gas` | uma | run | `e7e6abbe2cbc` | `32ac35fc91c5` | {'structure': 3} |
| `e2e9/t2.uma` | uma | run | `5c78a04fdc56` | `2abc25c9d1b3` | {'structure': 3} |
| `e2e9/t3.gfn2` | gfn2 | run | `8c43918f4aa9` | `25f96f973907` | {'structure': 5} |
| `e2e9/t3.uma` | uma | run | `31d5ccdcf066` | `91b4f619ed1c` | {'structure': 5} |
| `e2e9/t5.crest.uma` | uma | run | `0c6e30fae99e` | `efaa81caa156` | {'own_embed': 2, 'proton_move': 3, 'removed_node': 25, 'structure': 8} |
| `e2e9/t5.gfn2` | gfn2 | run | `482978951c21` | `f1a9114f1f84` | {'own_embed': 2, 'proton_move': 3, 'removed_node': 25, 'structure': 8} |
| `e2e9/t5.uma` | uma | run | `64d7c0ec3728` | `34814bb734c8` | {'own_embed': 2, 'proton_move': 3, 'removed_node': 25, 'structure': 8} |

## Lead deviation (2026-12-22)

The `propanal` and `product` graph states of the three Tier 5 plans were cut from the paper. Lead ruling (option A): own
RDKit ETKDGv3 embed, seed 42, `AddHs(smiles)` order, no paper file read; kind `own_embed` in the comparison; on TJ's
page under "Decided and flagged". Test `test_own_embed_feeds_only_symbols_charge_and_the_atom_order_check` shows two
different embeds bind to equal species specs. The three first-rendered plans (which carried the two cut states) were
rendered in scratch only to be scanned; they never ran and never entered git, and were deleted unprinted.

## Runs (host line; every engine job `timeout -s ABRT 48m`, `PYTHONFAULTHANDLER=1`)

| Job | Kind | Wall | Exit |
|---|---|---|---|
| `s0107-05-gfn2-all` t1 t2 t3 t4 t5 | GFN2, 4096 MiB | 21 s, 10 s, 24 s, 55 s, 474 s | 0 each |
| `s0107-05-uma-all` t1 t2 t3 t4 | UMA `--gpu` 16384 MiB | 37 s, 39 s, 86 s, 118 s | 0 each |
| same job, t5 | UMA | 2054 s | 134: TS_proline_O stalled in `relax_constrained_core` (GPU 0 percent, store untouched about 20 min); I sent SIGABRT at 34 min (14 min before the timer); eta frames are in the log. Stall 1 of 2 |
| `s0107-05-t5o-rerun` (TS_proline_O only, unchanged; the three landed nodes kept) | UMA | 2161 s | 0 |
| same job as t5, then CREST (`ETA_RXNCAT_CREST_MEMORY_MAX_MB=256`, the whole `t5.crest.uma`) | CPU inside the UMA job | 664 s | 0 |
| `s0107-05-crest-blocks2` (two blocks on our N_Anti_12 TS) | CPU 6400 MiB | 29 s | 0 (the first submit `s0107-05-crest-blocks` exited 1 at 1 s: my driver passed a tuple; fixed) |

GPU lane (engine jobs): 280 s + 2054 s + 2161 s + 664 s = 5159 s = 86.0 min of 90 (the CREST time is counted although it is
CPU, because it ran inside the booked job). Suites booked `--gpu` are listed and not counted. A second stall would have
stopped the slice; none occurred.

## Changed results, marked and flagged (for the page)

- Changed rows: 18 value_changed (small: t1 to t4 move by 1e-4 to 1e-2 in the row's unit; no window moves), 9 status_changed, 2 pre_ruled. The full table is `changed_rows.json` in the candidates.
- Status changes on UMA t5: `proline_gap_reported` not_computable to reported (-5.45 kcal/mol), `proline_span_reported` to reported (31.04), `wiring_dG_rxn_finite` (-5.43), `wiring_tdi_is_enamine` (proline_enamine), `wiring_tdts_is_O_Anti_10`, `wiring_tof_sos_positive`, `wiring_tof_span_positive` to pass; `dma_gap_literature` reported to not_computable (O_13 dropped). `proline_O_outcome_reported`: failed:no_reaction_mode to computed@O_Anti_10.
- GFN2 t5: `dma_O13_ts_gate` reported to not_computable (`no_node:TS_dma_O`); `N14_outcome_reported` and `proline_N_outcome_reported` stay failed with a different reason.
- Marked (more than 0.1 kcal/mol from old): slice 04's TS4a -3.05, N_14_prime +5.78, N_Anti_12 +4.17; no row passes only by the proton rule; no reflected result.
- Decided and flagged: dimethyltetrazine (-31.8 cm-1, 92 percent H, flagged exception 2026-12-22); TS3a found at -461.1 cm-1 with no barrier shown; bis_cf3_tetrazine counts at -19.1; O_13 dropped (old outcomes of its three rows: `dma_O13_ts_gate` pass/computed, `dma_gap_negative` pass/-6.85, `dma_gap_literature` reported/-6.85; new on UMA: fail, fail, not_computable); O_Anti_10 counted 2026-12-22 (-343.5 cm-1, dG-dagger 29.14 kcal/mol at 1 M, Grimme 2012, DOI 10.1002/chem.201200497); O_Anti_10 and O_Syn_11 found though the recipe expected no TS; the own embed of propanal and product; the omission of the CREST run's `run_data.json`.
- The page never says our structures are numerically the same as the old results.
- Pins changed: `test_loose_pucker_diagnostic.py::test_the_seed_has_the_recorded_pucker` torsions +2.4/+23.0/-38.7 to +3.2/-26.0/+38.8 (our seed is in the other ring pucker, the sign flip is the data); `::test_the_furthest_other_pucker_start_is_chosen` 5 starts to 4 (2 in the other pucker either way) and 0.51 A to 0.307 A (the two other-pucker starts are 0.304 and 0.307 A, so the choice is real). Values read from the files with `diagnostic.torsion`, `search_ts_samples` and `select_loose_start`. Mutation check in a worktree, three mutations (torsion sign, other-pucker sign, furthest to nearest): the re-pinned tests fail 1, 2 and 1 tests; the old tests on the old data fail 1, 2 and 1 as well; both controls pass.

## R20 (the 14 files made from Cheong's TSs)

- 3 CREST inputs replaced by ours (`tests/data/crest`: seed = our chosen N_Anti_12 TS, two fresh CREST 3.0.2 GFN-FF blocks of 128 and 45 conformers, `SOURCES.md` updated). The four consumer test files plus the sampler tests: 91 pass.
- 11 relabelling files NOT replaced. Search of our own results (stores of t5.gfn2, t5.uma with its rerun and the CREST run; 52 stored `ts_opt` geometries audited against each template with eta's `audit_structure`): 51 exact and intact, 1 not intact (O_Anti_10, class heavy_bonds_differ), 0 h_relabel, 0 h_count_differs. Nothing swapped by hand. Missing examples, to TJ's page (options: drop them naming the lost coverage, a later targeted run of ours, or TJ's own): in `test_pm11_accepts_and_rejects`: 3 h_relabel (O_13_s2, O_13_s6, O_13_s10; O_13 dropped), 2 h_count_differs (O_13_s4, O_13 dropped; N_Anti_12_s3), 4 heavy_bonds_differ (O_13_s8, O_13 dropped; N_Anti_12_s4, s7, s9; ours has the class once, O_Anti_10); in `test_pm11_dedup_and_face_after_relabelling`: O_13_s2, O_13_s10, O_13_s6 (all O_13, dropped); and `test_the_fixtures_are_the_recorded_files` (the count 11). The old files and tests stay in git for this slice.

## Scans (private guard; Liu2013, Cheong2004, Paton2011, CPA)

- 17 plans: 0 hits (after the own embed). Candidates folder (309 files): 0 hits. CREST blocks: 0 hits (the proline_N block holds one Liu2013 row, below the threshold of 3).
- One hit found and kept out: the CREST run's `run_data.json` (`trajectories` 7190 and `frequencies` 278 Cheong2004 rows). Trace, counts and indices only: 9 of 70 trajectory entries and 8 of 40 frequency entries hit, all cycle species (dimethylamine_enamine, proline_enamine, product, propanal); every frame hits, frame 0 included; the entries started from our seeds (2 frames each) and every TS entry do not hit. Test, CPU, no engine: raw ETKDGv3 does not hit; eta `generate` (default sampler openconf, seed 42, n_embed 10) reproduces the rows (proline_enamine 8 of 8 pool members, 35 to 43 rows; dimethylamine_enamine 2 of 2); propanal's pool does not hit. Reading (lead 2026-12-22): a false match, the fingerprint set holds eta's own earlier output; the propanal and product frequency hits are relaxed outputs not explained by the pool test. The file stays out of git; no other candidate holds trajectories or frequencies of these species.
- The pre-push scan on the final sha is the lead's, before any push.

## Gates

| Gate | Result |
|---|---|
| ruff check | All checks passed |
| ruff format oracle (`--extend-exclude spec/archive --extend-exclude spec/process`) | 1770 files already formatted (exit 0) |
| mypy | Success: no issues found in 116 source files |
| lore validate | ok |
| scrub (`tools/publish_scrub.py check`) | 4479 tracked files, 0 violations (rerun after this proof) |
| pytest with SI and extras (job `s0107-05-suite-si`) | 6330 passed, 1 skipped, 267 deselected, exit 0 (slice 04: 6319/1/267; +11 new tests) |
| pytest without SI | 6193 passed, 138 skipped, 267 deselected, exit 0 |
| pytest no-extras, no-SI (job `s0107-05-suite-noextras`) | 6190 passed, 141 skipped, 267 deselected, exit 0 (slice 04: 6179/141/267; +11) |
| Ledger | `ensure-node --from-spec` printed "no change" (it skips the globs); `ensure-node --id eta_rxncat_species_runner --files <25 + 2>` wrote 27 files (`tests/e2e/own_plans.py`, `tests/unit/test_own_plans.py` added); a first try with only the two files replaced the 25 and was restored from git at once |
| Updater | `hypergraph_updater.py --from-diff 9641d31 --apply --slice OPR.0.10.7.5 --json`, run once; nodes marked dirty or needs_review for the audit |

## Disclosures

- Full suites ran at the close only; the targeted tests ran at C1 (11 passed).
- `tests/test_hacf_readme.py` (untracked, not mine) is in the working tree, as in earlier slices.
- Scratch outside git: `<scratch>/s05` (rendered plans, results, logs, stores).
