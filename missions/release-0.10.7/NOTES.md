---
mission: OPR.0.10.7
name: release-0.10.7
created: "2026-12-20"
---

# Notes - release-0.10.7

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-20 - mission scaffolded.
- 2026-12-20 - compiled in parts: slices 01 and 02 now, 03 to 12 held. `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` exits 1 at this compile, with this output:

  ```
  mission: missions/release-0.10.7
  US1: 01-candidates-out, 02-cpa-external-si
  US2: (no slice)
  US3: 01-candidates-out, 02-cpa-external-si
  US4: 02-cpa-external-si
  US5: (no slice)
  US6: 02-cpa-external-si
  US7: (no slice)
  US8: (no slice)
  uncovered stories: US2, US5, US7, US8
  fix the lines above
  ```

  The lead's ruling (2026-12-20 06:00Z): a deviation from hyper-resolve Step 3b for this staged compile only. US2, US5, US7 and US8 belong to the held slices 03 to 06. The check must exit 0 once slices 03 to 06 are compiled, and the batch that brings in 06 doesn't hand back without that.
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.1) PROMOTED_FILES in acceptance_record_v040.py is read by check(), not only by merge; removing the v0.3.0 candidates left ADR-0027 with an anchor that matches no path. anchors: none
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.2) Break scripts that allocate near the job's reservation: one process per job or reserve the sum (two at once peaked 4555 MB over 4096 and the rig ran alone for 7 days). anchors: none
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.2) pytest -rs gives file:line, not ids; for a proof list of new skips, collect with a plugin that reads the skipif marks (no test runs). anchors: none
- 2026-12-21 (resolve) Batch 2 compiled: slices 03, 04 and 05, and ADR-0112 proposed with 03 (TJ approves it before 04 is built). `hyper_stories.py --mission missions/release-0.10.7 --require` exits 1 with "uncovered stories: US7, US8"; both belong to slice 06, still held. Under the lead's ruling of 2026-12-20 06:00Z, the batch that brings in 06 doesn't hand back until it exits 0.
- 2026-12-21 (resolve) Batch 3 compiled: slices 06 to 10. `hyper_stories.py --mission missions/release-0.10.7 --require` exits 0, "every story is covered"; the deviation of 2026-12-20 is closed. The never-run modules that slices 07 to 09 name come from a collection-only run at 529e666: 40 modules have every test deselected by default, and 27 of them name a Liu or Cheong input. Slices 11 and 12 stay held.
- 2026-12-21 [field-note] (agent:hyper-execute, slice OPR.0.10.7.4) CHECKPOINT build-execute (context cap). Start 4543f49; C1 bcb003c (own_structures.py, test_own_structures_searches.py, test_own_structures.py imports RESULT_RULES). UNCOMMITTED: --other-methyl step (turn_other_methyl, relax_other_methyl, CLI flag) + its unit test in the same two files; test job s0107-04-t4 was running (log <scratch>/s04/t4.log): if 0 failed, ruff+scrub+guard text, commit it alone BEFORE running the remedy. Run folder <scratch>/s04/run; helper scripts in <scratch>/s04 (job.sh adds --gpu for uma: LEAD deviation 07:14Z, name in proof; relax_all.sh; mol_rest.sh). Done: step 1 cyclopentadiene+dimethoxybutadiene counted; dimethyltetrazine kept imaginary mode (-31.9 then -30.7 cm-1) after 60-degree turn; slice recorded blocked; lead ruled option B once (turn OTHER methyl, row <queue-item>): run 'molecules --only dimethyltetrazine --other-methyl' via job.sh uma 14336; still imaginary => failed, stop and send record to lead. Jobs possibly finished: s0107-04-mol3 (other 8 molecules), s0107-04-relax1 (GFN2 12 first starts). Next: check those logs, step 3 searches per TS (job.sh uma, one TS per job, then start2 only after a miss), step 4 graft after TS1a_n, scans (guard), records, candidates commit alone, gates, updater once, proof, progress executed (needs executing event re-run: slice is blocked), hand back, no push. Disclosures for proof: printed 150 chars of old TS1a_n template from t3.uma plan; --gpu lead-ruled; other-methyl lead-ruled after failure; SPEC cannot continue graft from last geometry (optimizer raises). anchors: none
- 2026-12-21 [field-note] (agent:hyper-execute, slice OPR.0.10.7.4) CHECKPOINT addendum (lead 07:19Z): s0107-04-mol2 peaked 14769 MB over its 14336 reservation, so our runs-alone flag runs to 2026-12-28T07:16:14Z. mol3 withdrawn, resubmitted as s0107-04-mol3b at 16384 --gpu; job.sh now forces >=16384 and --gpu for every uma job. Name the over-budget peak and the 16384 raise in the proof. anchors: none
- 2026-12-21 [field-note] (agent:hyper-execute, slice OPR.0.10.7.4) Field note: a UMA ensemble search can wait 40 to 50 minutes at 0% GPU inside the optimizer worker (relax_constrained_core) and then succeed (O_Syn_11 try 2, 2438 s) or never return (O_Anti_10 try 2, twice). Give any search batch a 48-minute SIGABRT timer with faulthandler, and count the lane time: three slow searches put the GPU lane at 2.6 h. Also: the host line makes each job wait for an empty host after a 14336 reservation overran, so batch searches in one job. anchors: none
- 2026-12-21 [decision] (TJ, via the lead, slice OPR.0.10.7.4) O_13 is dropped from this release's tests. TJ: "It likely needs DFT level of theory to capture this TS." Phase 3 page wording: not found from our own starts; likely needs DFT-level theory. No more O_13 searches. dimethyltetrazine/TS3a, O_Anti_10 and the 2 h GPU limit stay with TJ.
- 2026-12-22 [decision] (TJ, via the lead, slice OPR.0.10.7.4) The other three. dimethyltetrazine: accepted as a flagged exception and TS3a searched ("A"). O_Anti_10: TJ, after the lead asked which "A" was meant: "A meant count the recovered saddle"; the saddle (-343.5 cm-1, dG-dagger 29.14 kcal/mol) counts, marked as recovered from a try that stalled twice. GPU limit: accepted after the fact (2.60 h against 2 h; 0.99 h without the two stalls). TS3a was found on its first try (-461.1 cm-1); eta gives it no barrier because dimethyltetrazine does not count (UMA's lowest mode there is -31.8 cm-1, 92% hydrogen: a methyl twist). Phase 3 page: flag dimethyltetrazine, TS3a without a barrier, and O_Anti_10 as recovered; the O_Anti_10 stall (optimizer worker inside `relax_constrained_core`) goes to the backlog as a separate bug.
- 2026-12-22 (resolve) Replan of slice 05 after slice 04's results and TJ's decisions (T-9 to T-14). The Tier 5 plans drop node `TS_dma_O` (O_13); on UMA, `dma_O13_ts_gate` and `dma_gap_negative` read fail by that decision, which is ruled in advance as not a stop. The page states the three marked differences and doesn't call our structures numerically the same as the old results; D1's wording goes to TJ through the lead. O_Anti_10's try-2 link goes into a new file beside its audited record. Slice 05 gets a 1.5 h GPU limit, a 48-minute abort timer per engine job, and no third run after a stall. 17 plans bind and 15 run, unchanged.
- 2026-12-22 [field-note] (agent:hyper-execute, slice OPR.0.10.7.5) checkpoint 12-22 20:10Z: Start 9641d31. Done: tests/e2e/own_plans.py (render 17 plans from committed data + slice 04 structures by sha256, compare, proton check, O_Anti_10 link) and tests/unit/test_own_plans.py (11 pass); plans rendered to scratch s05/out/plans, 17 scan clean after lead ruling 12-22 (propanal/product states = own RDKit ETKDG embed seed 42, named own_embed; the three first-render Tier 5 files that hit 55 Cheong rows were deleted from scratch 12-22 20:05Z, never run, contents never printed); link file s05/out/O_Anti_10.try2_link.json built (3 rows). Next: commit C1, submit GFN2 and UMA tier jobs for the 14 clean plans (own tier driver still to write: tier/crest/rows commands), then Tier 5 and CREST, 14 replacements, scans, candidates, suites, proof. No host job after 12-23 06:30Z. Never push. anchors: none
- 2026-12-23 [decision] (TJ, Phase 3 answers of 2026-12-22 Pacific evening, relayed verbatim by the advisor through the lead) In part: "D2 H-relabel examples: a"; "DMA test without gate: FINE"; and all 11 gated TSs CONFIRM. D2 option a: drop the 11 hydrogen-relabelling examples now, naming the coverage each test loses.
- 2026-12-23 (resolve) Replan of slice 06 (T-15 to T-17). It drops the 11 `tests/data/ts_h_relabel` files and changes `test_h_relabel.py` (one `exact` case may use our promoted N_Anti_12 geometries), with the lost coverage named per case and the sha256s left for slice 10's list. It also corrects slice 05's proof in words, in a new `proof/03-corrections.md` beside the audited files, and corrects the CREST `SOURCES.md` column and the link file's note. Real hydrogen-swap examples go to the backlog in the mission's Out of scope.
- 2026-12-23 (resolve) Facts-only replan of slices 08 and 09 (T-18). 09's intent loses "the 14 files in tests/data/" (changed in the slice and in the generated table). Its swap stop is gone, the 14 old sha256s are checked absent, and the `TS_dma_O` rows are stated as ruled. 08 names the two `test_t3_tetrazine` UMA rows that need a TS3a barrier (the window [10.0, 24.0] and the ordering) for a lead ruling before its build; TS4a's window holds at 11.55 kcal/mol.
- 2026-12-23 [field-note] (agent:hyper-execute, slice OPR.0.10.7.6) CHECKPOINT 12-23 12:35Z, base 2ba0d40, nothing committed: tasks done = hidden-97 run, 96 numbers files (0 scan hits after lead ruling), 94 old files and ts_h_relabel removed (staged), 3 kept as inputs (m1_relaxed x2 -> slice 08, ethyl_endo_xtb runrecord -> slice 07), synthetic old-format files, 12 modules switched; next = test_five_tier_harness, v0100, own_structures_searches, dump_stability COUNTS, then suites/gates/commit/proof. Full resume notes: scratch s06/RESUME.md. Files touched: tests/e2e/{old_numbers,acceptance_record_v050,acceptance_record_v060,v080,five_tier}.py, tests/unit/* (reporting, node_energies, summary_cli, views_v090, export, export_forming_window, seeds_only_window, h_relabel, core/*), tests/data/old_format/*, tests/fixtures/v0.*/**.numbers.json. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
