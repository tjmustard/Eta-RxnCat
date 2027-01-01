---
id: OPR.0.10.7
mission: release-0.10.7
stage: wip
verified: "2026-12-20 against scaffold (hyper_scope mission create)"
created: "2026-12-20"
intent: "eta v0.10.7 takes the Liu 2013, Cheong 2004 and Falcone 2021 (CPA) structures out of the current version: eta builds 23 structures of its own for Liu and Cheong, and the CPA case reads its structures from the user's copy of the paper's SI (ADR-0099)."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0019, ADR-0027, ADR-0034, ADR-0035, ADR-0040, ADR-0042, ADR-0047, ADR-0077, ADR-0086, ADR-0087, ADR-0089, ADR-0090, ADR-0094, ADR-0099, ADR-0101, ADR-0110, ADR-0111]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.7 — structures of our own

## Intent

eta v0.10.7 takes the Liu 2013, Cheong 2004 and Falcone 2021 (CPA) structures out of the current version:
- **Liu and Cheong:** eta builds 23 structures itself, and the tests use those. The old results keep their numbers and lose their geometry.
- **CPA:** the case stays, and its structures are read from the user's copy of the paper's SI (ADR-0099).

It changes no check value or window. It changes `src/` in two places, both tie-breaks:
- `conformers/pairing.py` (slice 07, T-21);
- the TS ensemble's pick between members of near-equal G, in `orchestrator/ts_ensemble.py`, `orchestrator/refine.py` and `review/bundle.py` (slice 13, T-22).

**Compiled in parts.** Slices 01 to 10 are compiled (03 to 10 on 2026-12-21), slices 13 and 14 on 2026-12-28, and slice 11 on 2026-12-31 (T-27). Slice 12 was held for the history rewrite and is compiled on 2027-01-01 (T-29), after it. Slice 13 takes the next free number, because 11 and 12 are already named; it builds between 08 and 09.

**Compiled from** (in `<planning>/`):
- `v0.10.7-precompile/Draft_PRD.md`, sha256 `9d315e42995fb00ab08d367c6a8dceacfe5b0710ffb7f9816674721527b7b7fa`;
- `v0.10.7-precompile-redteam/RedTeam_Report.md`, sha256 `200314dc6bfa29b47cbc5c1584a301d3d4ef32bf4585a0b78ec8c3004ac4064e`, and its two addenda, `Addendum_rewrite_approved.md`, sha256 `e88b0699ae2810403c441262a5162b8266ff687611a6db2972f1c2b007821511`, and `Addendum_appendix_b.md`, sha256 `62e5a3c9094415149982a75ce1d573cc5517e04bdfc36ad711e7bd6895a0fe3e`: 24 findings (2 blockers, 7 high, 10 medium, 5 low);
- `v0.10.7-precompile/APPENDIX_B.md`, sha256 `fc846d631438808a780564f38122de722c9dde4a325f299ecc3c24c7410e8e34`, which replaces the draft's Appendix B.

Code facts were read at `2d4e405`. If a builder finds the code differs, the code wins and the difference is a finding.

### TJ decisions (binding). Cite by date, never by queue id.

| Id | Verbatim, 2026-12-14 | Effect |
|---|---|---|
| D1 | "A: Yes, build as planned (Rec)" | 23 structures of our own replace Liu's 14 and Cheong's 9. TJ was told that they will be numerically the same as the eta results we delete, and that only their origin differs |
| D2 | "A: Keep numbers, drop geometry (Rec)" | The old results keep energies, frequencies and verdicts, and lose their geometry |
| D3 | "B: Move out of git (rule)" | The four CPA structures leave git, as NHC and Ir did |
| SI | "A: Replace with our own (Rec)"; "B: Plan the rewrite now"; "A: Stay public (Rec)" | The repository stays public while this is built |
| H1 | "A: Once, at the end (Rec)" | One history rewrite, after slice 11. **v0.10.7 is tagged after it** |
| H2 | "A: Delete + recreate repo (Rec)" | How the rewritten history reaches GitHub |
| H3 | "A: One translation table (Rec)" | Old commit ids are translated in one document |
| H4 | "B: With the rewrite" | The public CI log goes then too |

**H1 to H4 approve the rewrite's plan. They aren't the go.** TJ gives that separately, on a page with the rehearsal's results.

## 1. Introduction & Goals

The public repository holds structures from three papers whose licences don't let us share them under our rule:
- Liu 2013 (DOI `10.1021/ja408437u`) and Cheong 2004 (DOI `10.1021/ja0464746`): their supporting files are CC BY-NC 4.0.
- Falcone 2021 (DOI `10.1039/d0ob02458a`): the article is CC BY 3.0, and its supporting file states no licence.

With everything calculated from them, that is 237 files for the first two and 37 for CPA, plus 1,122 candidate files that nobody opened.

**For whom:** anyone who clones eta, TJ as the person responsible for what it publishes, and the developers whose tests run on GitHub.

### Goals

1. The current version holds no structure from these papers, and nothing calculated from one.
2. GitHub keeps testing what it tests now, except a named list of CPA tests. That includes loading files written by older versions.
3. Anyone can check that our structures didn't start from the papers' files.
4. The current version is ready for the one history rewrite.

## 2. Confidence Mandate

**Score: 9/10 for slices 01 and 02.** Their counts, the CPA skeleton, the three plan digests and the private guard were checked on a private clone.

**Slices 03 to 12 have no score yet.** What is open:
- Appendix B is written, with rules for the 12 TSs, the graft and the 11 molecules. The red team rebuilt all 35 starts from its text and found no wrong sign, index or name. Revision 2 covers F21 to F24.
- No search has run. Two of the twelve TSs are expected to fail, and others might.
- How many tests change is known only as an upper bound from reading code. Slice 07 measures it.

**Questions for TJ: none.**

## 3. Scope

### In scope

| Item | Slice | State |
|---|---|---|
| The 1,122 candidate files and 161 proof screenshots leave | 01 | compiled |
| CPA as an external-SI case, with its guards | 02 | compiled |
| The recipe, the 23 starts, the scans and the private fingerprints for Liu, Cheong and Paton | 03 | compiled |
| The searches, and our own graft for TS1b_n | 04 | compiled |
| The 17 plans with our structures, 15 of them run, and one Phase 3 page | 05 | compiled |
| The old results of v0.3.0 to v0.9.0 cut to numbers, and synthetic old-format files | 06 | compiled |
| The tests, inputs, plans and fixtures switch to our structures | 07, 08, 09 | compiled |
| The rest leaves, the withdrawn list is completed, and the end scans run | 10 | compiled |
| A deterministic pick between TS ensemble members of near-equal G (T-22) | 13 | compiled |
| Documents and the release record | 11 | compiled |
| After the rewrite: the translation table and the header lines (lead, `4328028`), the release text that depends on it | 12 | compiled (T-29) |

### Out of scope

- **The history rewrite itself.** It has its own approved plan. No slice rewrites, force-pushes, moves a tag or deletes anything on GitHub.
- The Ru, NHC, Ir, S_N2 and openconf Cu structures. A replacement for Paton 2011.
- Pd, which moves to a later release.
- Any change to `src/`, a window, a limit or a check, except slice 07's one fix in `pairing.py` (T-21) and slice 13's tie-break (T-22). If a slice seems to need one, it stops.
- **Backlog (T-22):** the same near-tie pick in the minima ensemble (`conformers/dedup.py`, `degeneracy.py`, `ensemble.py`, `orchestrator/species.py`), which needs its own decision because `ConformerEnsemble` validates `lowest_index` as the exact argmin; slice 07's pairing tie sites; and P-RFO recovery after rejections, unless slice 13's runs show it is needed. **Backlog (T-23):** the "lowest-G" docstrings outside slice 13's touches (`selectivity_models.py`, `run_plan_models.py`, `scheduler.py`, `casestudy/models.py`) and the page labels "Lowest member is the seed" and "lowest-G member" in `review/bundle.py`, which slice 13 keeps because changing them moves page pins.
- The TS metric study's decision record, which goes to the next release (lead, 12-14).
- **Backlog (T-17):** a targeted run of ours that finds real hydrogen-swap examples (`h_relabel`, `h_count_differs`, `heavy_bonds_differ`), so that the relabelling code has real-data tests again after slice 06 drops the 11 old examples (TJ's page option b, 2026-12-22).
- **Backlog:** the optimizer worker that waits inside `relax_constrained_core` (slice 04's two O_Anti_10 stalls; TJ, 2026-12-22).

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Slice |
|---|---|---|---|
| US1 | As TJ, I want these papers' structures off main | The end scans find nothing in the tree at slice 10's commit, with the expected fingerprint counts | 01, 02, 06 to 10 |
| US2 | As TJ, I want one page to judge our own TSs | Every gated TS and both grafts, each with its mode, old and new energy, and confirm or reject | 05 |
| US3 | As a contributor, I want GitHub to test a clone with no extra files | Green after each slice. The only new skips are the CPA tests named in slice 02's proof | all |
| US4 | As a user, I want to run the CPA tutorial | With the paper's SI and the tutorial's steps, `case check` passes and the three plan digests are unchanged | 02 |
| US5 | As a reader, I want to see where a structure came from | Each of the 23 has a record: SMILES, DOI, recipe values, start, settings and result, with sha256s | 03, 04 |
| US6 | As a developer, I want a removed file refused if it comes back | `publish_scrub.py` refuses a withdrawn path or content. The private guard refuses it from an old branch too | 02, 10 |
| US7 | As a reader of an old release record, I want its numbers | Every `ACCEPTANCE_RESULT.json` before v0.10.7 is byte-identical. Each numbers-only file names the original's sha256 | 06 |
| US8 | As a user with old result files, I want eta to go on loading them | GitHub loads synthetic files in each old format | 06 |

- US1 As TJ, I want these papers' structures off main. Acceptance: The end scans find nothing in the tree at slice 10's commit, with the expected fingerprint counts. Slice: 01, 02, 06 to 10.
- US2 As TJ, I want one page to judge our own TSs. Acceptance: Every gated TS and both grafts, each with its mode, old and new energy, and confirm or reject. Slice: 05.
- US3 As a contributor, I want GitHub to test a clone with no extra files. Acceptance: Green after each slice. The only new skips are the CPA tests named in slice 02's proof. Slice: all.
- US4 As a user, I want to run the CPA tutorial. Acceptance: With the paper's SI and the tutorial's steps, `case check` passes and the three plan digests are unchanged. Slice: 02.
- US5 As a reader, I want to see where a structure came from. Acceptance: Each of the 23 has a record: SMILES, DOI, recipe values, start, settings and result, with sha256s. Slice: 03, 04.
- US6 As a developer, I want a removed file refused if it comes back. Acceptance: `publish_scrub.py` refuses a withdrawn path or content. The private guard refuses it from an old branch too. Slice: 02, 10.
- US7 As a reader of an old release record, I want its numbers. Acceptance: Every `ACCEPTANCE_RESULT.json` before v0.10.7 is byte-identical. Each numbers-only file names the original's sha256. Slice: 06.
- US8 As a user with old result files, I want eta to go on loading them. Acceptance: GitHub loads synthetic files in each old format. Slice: 06.

## 5. Technical Specifications

### Finding dispositions (red team 2B/7H/10M/5L)

The lead ruled on all of them on 12-14. "Appendix B" is the architect's file named above. The red team checked it: it closes F1, F2, F10, F12 and F16, and F3 together with F22 and F23.

| Id | Decision | Slice |
|---|---|---|
| F1 | We make our own graft for TS1b_n, on GFN2 and on UMA, before any plan is rendered. Both go on TJ's page. The tested route stays. New constraint in §6 | 04, 05 |
| F2 | Appendix B gives numbered SMILES, held atoms, proton positions and torsions. Elements, bonds, atom order and the acid proton's place were read from the 23 old files by a script that prints no coordinate. The orientations are the architect's, from the words | 03 |
| F3 | Appendix B gives a measurable rule per TS for the result, committed before the search | 03, 04 |
| F4 | The saddle is the member with the lowest free energy among those that count. The record lists the others | 04 |
| F5 | Slice 05 stops only when a gated row goes from pass to fail. Every other change goes on TJ's page | 05 |
| F6 | The guarantee that old files load stays: a few files per old format, with invented coordinates, made by a script and labelled synthetic | 06, 10 |
| F7 | The promotion commit isn't pushed alone. The first slice after it updates the counts. The counts may move in 06 to 10, each change explained | 06 to 10 |
| F8 | After TJ's confirm, the plans need equal digests and stage keys, not equal bytes, because the file paths in them change | 08, 09 |
| F9 | A rejected TS gets a small new slice, after 06 is audited | after 05 |
| F10 | Appendix B gives four conditions for the 11 molecules | 03, 04 |
| F11 | CPA's guards come with its removal. Liu's, Cheong's and Paton's fingerprints come in 03. The private guard must catch a known file | 02, 03 |
| F12 | The starts are built from an exported tree, without `.git` and without any of the 237 files. Its file list is recorded | 03 |
| F13 | The ADR is proposed when 03 is compiled and approved before 04. It says correctly what ADR-0027 decides | before 04 |
| F14 | CPA's three plan pins skip without the SI, and the breaking-bonds test leaves CPA out as it does Ir | 02 |
| F15 | The v0.4.0 rebuild route goes because the rewrite would break it, not slice 01 | 01 |
| F16 | Appendix B names three atoms per molecule for its frame | 03 |
| F17 | Files that get new contents at the same path aren't put on the withdrawn list. Slice 06's files are listed only in 10, because 22 of them equal v0.10.0 files that stay until then | 06, 09, 10 |
| F18 | The private guard matches removed candidates by path, and by blob id only where nothing that stays has that id. It is tested against HEAD, main and all 17 tags before it counts. The list for the rewrite marks each entry "by path" or "by content" | 02, 03, 10 |
| F19 | Slice 11 writes nothing that the rewrite makes false. Text about old releases and old commit ids, the table and the v0.10.7 badge wait for 12 | 11, 12 |
| F20 | The commit after the rewrite is slice 12: built by the builder, audited by the auditor, on the rewritten history, before the tag. Slice 11 is on main and green on GitHub before the rewrite | 11, 12 |
| F21 | The starts are rounded to 6 decimals after steps 2 and 3 of the recipe. GitHub's test rebuilds them and checks rules, bonds and stereochemistry, and the sha256 of the committed files. It never compares regenerated coordinates: the 0.001 Å comparison is a local check that builder and auditor record | 03 |
| F22 | The three proline searches declare `allowed_h_moves` for the acid proton (`[4, 3, 11]`, `[18, 20, 17]`, `[20, 19, 17]`) and leave `seed_checks` off. The proline rows of the three Tier 5 plans declare the same moves. **Read in the code at `2d4e405`:** these plans have no candidate, so the scheduler runs them without `seed_checks`, and their active atoms already hold every atom the binder asks for. eta doesn't check the 2.2 Å limit, so slice 05's record script does: a row over it doesn't count, whatever eta's gate says, and a test covers that check. The record and TJ's page name each row that passes only because of the declaration | 04, 05 |
| F23 | A proline result counts only if the acid proton is bonded to one of its two atoms and at most 2.2 Å from the other. O_13 counts with any rotamer on the named face. Mirror images of O_13, N_14_prime and N_14 are the same TS | 04 |
| F24 | The graft relaxes for 200 steps, once 200 more, then stops and the lead is told | 04 |

### Corrections to the Draft PRD

| Draft, line | Now |
|---|---|
| 24: H1 to H3 are open | Answered on 12-14 (table above) |
| 46, 374: "if TJ says go"; the rewrite needs a separate go | The plan is approved. The go is still separate |
| 105: the ADR is needed before 07; slice 11 is the release | The ADR is needed before 04. Slice 11 goes to main, and the tag waits for the rewrite |
| 148 (R7): twins on Ru or S_N2 | Invented stand-ins, which need no other case. Ru's 32 automorphisms can't replace CPA's 65,536 |
| 278, 378: the tag depends on H1 | The tag comes after the rewrite and slice 12. **Without a go, the lead asks TJ whether to tag without it** |
| Appendix A: "ADR-0027 keeps candidate files in git" | It says how candidates are committed and who may read them. It doesn't say they must be kept |
| Appendix C: the CPA plan pins aren't affected | They skip. `test_acceptance_record_case.py` was missing from the list; it keeps running |

### Resolved trade-off log

| # | Trade-off | Decision | By |
|---|---|---|---|
| T-1 | Rebuild CPA too, or external SI | External SI. The case reproduces that paper, so it needs the paper's structures | TJ, D3 |
| T-2 | One slice for all removals, or 01 and 02 first | First. They take the most files off main and need nothing else | Draft; lead |
| T-3 | Borrowed CPA structures in tests: skip, use Ru, or invent | Invent. GitHub keeps every one of those tests, and no licence question can come back | Resolve |
| T-4 | TS1b_n: our own graft, or start it from our saddle | Our own graft. The other way retires a tested route | Lead, F1 |
| T-5 | Old-format files: accept the loss, or keep synthetic ones | Synthetic. They test the format, not the chemistry | Lead, F6 |
| T-6 | Guard candidates by id or by path | By path. 688 files that stay share an id with one (red team's count) | Lead, F18 |
| T-7 | How the private guard finds a returning file | It reads the tip's whole tree and every file added in the range. A list of new objects can leave out a file that the old history already has | Resolve |
| T-8 | N_14: drop it, or keep it as our own rotamer | Keep it, report-only, and drop it only if its search fails. The record says that it's our rotamer, doesn't claim that it's the paper's N-14, and doesn't compare the two energies as if they were one structure | Lead, 12-14 |
| T-9 | Phase 3 page: "numerically the same as the old results", or what slice 04 measured | What was measured: same method, new origin, and slice 04's three marked differences (TS4a -3.05, N_14_prime +5.78, N_Anti_12 +4.17 kcal/mol). D1's effect says TJ was told the structures would be numerically the same; that is now known wrong. D1 is TJ's row and isn't edited here; the lead tells TJ | Lead, 12-22 |
| T-10 | O_13 dropped: what the three Tier 5 plans do | Node `TS_dma_O` (O_13 its only template) is removed; no O_13 search runs. Its two UMA-gated rows read fail by that decision, ruled in advance in slice 05 and shown to TJ; they're not a stop | TJ 12-21 (drop); resolve (consequence) |
| T-11 | dimethyltetrazine a flagged exception; TS3a found without a barrier | No plan of slice 05 holds TS3a or a tetrazine; the flags reach only the page | TJ, 12-22 |
| T-12 | O_Anti_10 and O_Syn_11 found, not missed | The plans take the found TSs; O_Anti_10 marked recovered on the page | TJ, 12-22 |
| T-13 | O_Anti_10 try-2 record has no plan digest or stage keys | Slice 05 writes a link file beside the audited record, from the store, CPU only; the record isn't edited | Resolve, 12-22 |
| T-14 | Slice 05's GPU limit | 1.5 h of engine GPU-lane time, a 48-minute abort timer per engine job, no third run after a stall, stop and report. UMA jobs `--gpu` and 16384 MiB (slice 04's lead rulings) | Lead, 12-22 |
| T-15 | The 11 relabelling examples ours can't replace: drop them, a later targeted run, or TJ's own | Drop them now in slice 06 and name the coverage each test loses. An `exact` case may use our promoted N_Anti_12 geometries. The sha256s go to slice 10's list (F17) | TJ, 12-22 ("D2 H-relabel examples: a") |
| T-16 | Slice 05's proof errors, found after its audit | Corrected in words by slice 06, in a new `proof/03-corrections.md`; the audited proof files aren't edited. The CREST `SOURCES.md` column and the link file's note are corrected in place | Lead, 12-23; resolve (the separate file) |
| T-17 | Real hydrogen-swap examples for the relabelling code | A backlog item for a later release (Out of scope) | Lead, 12-23 |
| T-18 | Slices 08 and 09 after 05, 06 and TJ's answers | Facts only. 09 no longer replaces the 14 `tests/data/` files and has no swap stop. `TS_dma_O`'s two UMA rows read fail as ruled in 05 (TJ: "DMA test without gate: FINE"). 08 states that our TS3a has no barrier, so `test_t3_tetrazine`'s UMA TS3a window and ordering can't pass; its stop rule stands until the lead rules | Lead, 12-23 |
| T-19 | The three old files slice 06 kept as inputs, which neither 07 nor 08 named | Each leaves with the slice that reads it: the v0.7.0 run record with 07 (two of its three readers are unit modules; 07 may change `test_v070_stalls` for it), the two `m1_relaxed` files with 08 (start of TS1b_n in its e2e5 plans; 8 of 10 readers are its modules, and 08 changes the two unit readers). Removed, listed in `removed_originals.py`, checked against slice 06's numbers files; each done-check runs with them hidden | Lead, 12-23 (after slice 06's audit) |
| T-20 | `test_t3_tetrazine`'s two UMA TS3a rows (window [10.0, 24.0], ordering TS4a < TS3a) | Recorded as a known fail, "no TS3a barrier: dimethyltetrazine is a flagged exception (TJ 12-22)"; kept with their evidence, not a stop | TJ, 12-23 ("A") |
| T-21 | `moved_atom` of an exact duplicate pair is the argmax of round-off and differs between the two numpy forks (slice 07, fix round 1) | One `src/` fix inside slice 07, not a new slice: in `pairing.py`, at both sites, the lowest index within 1e-9 Å of the largest displacement (atom 0 when all are below it); `max_displacement` unchanged; every pair clear of the floor keeps its `moved_atom`. Other tie sites are listed and go to the lead | Lead, 12-24 |
| T-22 | The TS1a_n seed and sample 1 are one TS whose G differ by about 4e-8 Eh, so GPU noise picks which one the DFT search starts from: 4 steps from the seed, 8 or a failure from sample 1 (slice 08's runs dft1 to dft3). Fix it in v0.10.7 before 08's audit, or later | Now, as slice 13, built after 08's last commit and before 08's audit. Within `G_TIE_WINDOW_HARTREE = 1e-5` (0.0063 kcal/mol), a TS ensemble keeps and refines the lower member index, at five TS sites. The minima ensemble and the pairing sites go to the backlog. Done-check: five `test_v080_dft` runs all keep the seed and pass. Amends ADR-0044 and ADR-0093 inside the window (PROPOSED decision) | TJ, 12-27 Pacific ("B"); lead (the tie-break); resolve (the window) |
| T-23 | Slice 13's red team (`slices/13-near-tie-pick/redteam.md`, 4 Medium, 4 Low, no blocker): which set the pick is over, where the helper lives, which test copies change, and which pins may move | All eight accepted, in slice 13 and ADR-0113. The pick is `pick(S)` over the set the record holds, and the merge's first visit need not be the pick (F1). The constant and helper live in a new standard-library-only `thermo/near_tie.py` (F2). The test copies are named; `judge_try` and the minima readers are excluded (F3). The pre-ruled pins add member `weight`, values derived from `G_pathway_hartree` or `e_hartree` within 2 W, and `outside_window` flips within W of the edge (F4); any other moved pin still stops the slice and no fixture is re-taken. Resolve's re-count replaces 514/499 with 509/494 distinct merges and finds one distinct pair inside W that changes no pick | Lead, 12-28 (leaning); resolve |
| T-24 | Slice 13's run r1 kept the seed and still failed `test_v080_dft` (`too_many_rejections`, P-RFO stage 780 s against the 654 s gate). From dft1's start, step 2's predicted and actual energy changes were about 1e-7 Eh, the size of the DFT run-to-run noise (1e-7 to 5e-7), so the ratio accept test decided by noise. Fix it in v0.10.7 before 08's audit, or later | Now, as slice 14 (depends on 13), not an amendment of 13. 13's code is committed and proven, its SPEC forbids touching P-RFO, and the new change needs its own red team. On a `pyscf_gpu_cpu` level only, a P-RFO step with \|predicted\| and \|actual\| both under `ENERGY_NOISE_FLOOR_HARTREE = 5e-6` Eh is accepted iff the gradient norm does not rise, and trust is unchanged. Outside the band the step is judged as today. The rule lives in a new module and `prfo.py` is not edited, so the identity and every UMA and xtb key hold. Only the DFT `ts_opt` key moves, through `stage_key_options` (ADR-0101's precedent). 13's five-run done-check moves to 14 and is judged once on the combined commit. ADR-0114 PROPOSED, an exception to ADR-0033 (CANON); TJ's approval is needed | TJ, 12-28 PM Pacific ("A"); lead (the request); resolve (slice 14, the floor, the band) |
| T-25 | Slice 14's red team (`slices/14-noise-aware-accept/redteam.md`, 1 High, 2 Medium, 4 Low): the done-check's observer can't see the new search, the band is energy-only, five passing runs are weak evidence on the accept flip, and four wording and record gaps | All seven accepted, in slice 14 and ADR-0114. F1: `tests/e2e/v080_dft.py`'s observer also wraps `NoiseAwarePRFOOptimizer.find_saddle` (outermost call only) and a refined TS node with no recorded search fails `prfo`; a measurement fix, no gate value moves; the two e2e files join the touches. F2: the band also needs the trial inside the max-gradient criterion (4.5e-4, existing) and a negative followed eigenvalue; a single-negative-eigenvalue guard is not added (it errs to rejection and no run records the count). F3: an INFO log line per sub-F step; each run counts its flips against today's ratio test; five runs kept (no-flip chance about 2%); a pass with no flip is no-harm evidence only, and the lead decides. F4: the edge claim corrected, edge distances recorded, stop on a failed search near the edge. F5: the floor sub-cases stated and tested. F6: the exception named at the head of ADR-0114's body; the title suffix needs a rename no lore verb offers (the lead's call). F7: the builder lists where the options entries appear, or "none" | Lead, 12-28 (leanings); resolve |
| T-26 | Six tracked unit data files hold Liu 2013 geometry (`FILES.csv` lines 237 to 242), and no slice touched them, so slice 10's end check would stop on them. Slice 08's auditor found four of them, and the lead's note about slice 07's audit found a fifth. Resolve's whole-tree scan of every hit path at `c49451a` found the sixth and showed there are no others | They join slice 10 (§1a). The three case-study plans get copies of our promoted v0.10.7 Tier 4 pruned plans at the same path, so they aren't withdrawn (F17). The two v0.7.0 starts leave: the test reads our TS1a_n start and builds sample 6's clash itself. The v0.9.0 toy run leaves, and a synthetic v0.9.0 file from `make_synthetic.py` replaces it (F6). Each removed path goes into `withdrawn.sha256`. R30 covers expected values; no limit, window or tolerance moves. Red team skipped by the lead: the replan follows patterns already red-teamed | Lead, 12-30; resolve (the routes) |
| T-27 | Slice 11 from the 12-14 draft, after slices 13 and 14, ADR-0112 to 0114 going CANON, Pd's move and slice 10's 26 kept paths. No v0.10.7 record script exists, and v0.10.0's can't read the promoted fixtures (they hold no `walls.json` or `tier_delta.json`). The draft's first R38 bullet says "numerically the same", which T-9 found wrong | Compiled. A new `acceptance_record_v0107.py` derives the record from committed files only (fixtures' `assertions.json` and `ts_review.json`, `docs/prd/v0.10.7/structures/`, `own_plans.changed_rows` against v0.10.0's fixtures), with a byte-equality test and two refusals; no commit id, date or wall in it. Facts that live only in prose (TJ's confirm, T-20's known fail, the five DFT runs, the CPA skips) are cited in the CHANGELOG by file and date. The release notes state the measured differences (T-9). F19 extends to the old contents of slice 10's 26 kept paths and to the design export, which waits. Pd's roadmap row takes the release the lead names, else "a later release". Existing "as of this date" sentences stay and are listed for slice 12. The CHANGELOG heading takes slice 11's commit day; slice 12 sets the tag's day if it differs | Lead, 12-31 (the request); resolve (the record, the wording rules) |
| T-28 | Slice 11's scoped red team (`<planning>/v0.10.7-s11-redteam/RedTeam_Report.md`, at `151905d`: 2 High, 6 Medium, 5 Low): "12 TSs and 11 molecules" overclaims; the text has no rule for what the guards refuse; the record could carry a date and walls through O_Anti_10's `recovered`; its byte test can pass while wrong; the refusals are under-specified; §3's search misses the badge form and history words; the 26-path rule is ambiguous; the expected misses were misnamed; the Tier 5 UMA report-only gap was left out | All 13 accepted, in slice 11. Counts from the record: 11 of 12 TSs found, 10 of 11 molecules count. A return is described only by what the in-repo scrub and `withdrawn.sha256` do, with their limits (they don't refuse old contents at the 26 kept paths or old plan bytes under a new name), or not at all; no public text names a private check (the lead's private pre-push gate closes slice 10's audit gap since 12-31). The record's inputs are named, `recovered` is a boolean from the link file, no tier status word, five citations, no `source`; the test adds golden values measured outside the script (re-measured at Start), a read-set check, a no-time check and parametrised refusals keyed on `(engine, id)` and the new status. §3: an allowed form (this version only), order-free patterns with history words, a whole-tree search, commit ids resolved by `git rev-parse`. §4: the expected misses were O_Anti_10 and O_Syn_11; the proline gap −5.45 against the printed 2.5 is stated, report-only. No second red-team pass: the rulings tighten wording and tests, not the design | Lead, 12-31 (F1 to F9, Pd "a later release"); resolve (F10 to F14) |
| T-29 | Slice 12 after the rewrite of 2027-01-01 (done and public; main `4328028`). The held draft had slice 12 build the translation table and the header lines, but the lead's commit `4328028` already holds both. Slice 11's audit left carry items F-a, F-b, F-c, F-e, Dev 6 and the no-extras venv; slice 11 deferred the version bump and three README entries to 12; TJ set a point-release rule on 2027-01-01 | Compiled from the held row. Slice 12 writes the version bump, the badge, the three README entries, the CHANGELOG date, History rewrite subsection and correcting lines after slice 11's as-of sentences (which stay word for word), the carry items and TJ's point-release rule with its test in the CHANGELOG preamble. It doesn't redo the table or the headers. **Its audit covers `4328028` as well** (F20): only the table and 277 header lines in 270 proofs changed, every new id resolves, a fixed-seed sample of titles matches the pre-rewrite copy, the mission check gives no new error, and the scrub and guard are clean. The private guard now needs `--fingerprint-repo` | Lead, 2027-01-01 (scope, F20 coverage, the guard flag); TJ, 2027-01-01 (the point-release rule and its test); resolve (the placements, the correcting line, the sample check) |

### Slices

| # | Slice | Heavy | Depends on | To main | State |
|---|---|---|---|---|---|
| 01 | candidates-out | no | v0.10.6 slice 10 on main | at once | compiled |
| 02 | cpa-external-si | no | 01 | at once | compiled |
| 03 | recipe and starts | no | 02 | not needed | compiled |
| 04 | searches and grafts | GPU | 03, TJ's approval of the ADR | waits for TJ's look | compiled |
| 05 | plans and runs, then the Phase 3 page | GPU | 04 | the same | compiled |
| 06 | old results to numbers | no | 05 built; it can run while TJ looks | after TJ's look | compiled |
| 07 | unit and integration tests switch | no | TJ's confirm, 06 | yes | compiled |
| 08 | Liu: e2e, inputs, 14 plans, fixtures | by-hand modules | 07 | yes | compiled |
| 13 | near-tie pick in the TS ensemble (T-22) | GPU (run r1; its five-run check moved to 14, T-24) | 08 built; **08's audit waits for 13** | with 08 | compiled |
| 14 | noise-aware P-RFO accept test on DFT (T-24) | GPU (five `test_v080_dft` runs, for 13 and 14 together) | 13 built; **08's and 13's audits wait for 14** | with 08 | compiled |
| 09 | Cheong: tests, 3 plans, fixtures | by-hand modules | 08 audited (at a sha with 13 and 14) | yes | compiled |
| 10 | the rest out, guards, end scans | no | 09 | at once | compiled |
| 11 | documents and release record | no | 10 | yes, green before the rewrite | compiled |
| – | The history rewrite (not a slice) | no | 11 on main, TJ's go | its own plan | – |
| 12 | after the rewrite: version, release text, carry items (T-29); audit covers `4328028` | no | 11, the rewrite | yes; then the tag | compiled |

The table is the order of work, one slice at a time. The lead releases each one.

### Blast radius

The red team measured it with `hyper_ledger.py impact --files` (five paths, `2d4e405`).
- **Touched:** `eta_rxncat_scaffold` and `eta_rxncat_species_runner`.
- **Reached:** nine of 22 nodes: those two and casestudy, cli, integration, reporting, review, scheduler, selectivity.
- One `src/` file changes (`conformers/pairing.py`, slice 07, T-21), which adds `eta_rxncat_conformers`; otherwise the radius is about tests.
- Slice 13 (T-22) changes `orchestrator/ts_ensemble.py`, `orchestrator/refine.py` and `review/bundle.py`. `hyper_ledger.py impact --files` (resolve, `e2c0762`): nodes `eta_rxncat_selectivity`, `eta_rxncat_scheduler`, `eta_rxncat_review`; radius adds `casestudy`, `cli`, `integration` and `reporting`, all already reached. With the helper's new file `thermo/near_tie.py` (T-23), the same command at `81a0c4e`, using `thermo/boltzmann.py` to stand in for the unmapped new file, adds node `eta_rxncat_thermo`; the radius adds `energetic_span` and `openconf_sampler`, which the ledger reaches through `thermo` though the new module is imported only by slice 13's three files.
- Slice 14 (T-24) adds `optimize/prfo_noise_aware.py` and changes `optimize/__init__.py`, `orchestrator/scheduler.py` and `orchestrator/ts_ensemble.py`. `hyper_ledger.py impact --files` (resolve, `89c7d38`, with `optimize/prfo_single_negative.py` standing in for the unmapped new file, plus `orchestrator/ts.py` for the G-E refusal it relies on): nodes `eta_rxncat_optimize`, `eta_rxncat_scheduler`, `eta_rxncat_selectivity`, `eta_rxncat_species_runner`. The radius adds `conformers`, `enumerator`, `mapping`, `optimize` and `topology_audit` to those already reached. `prfo.py` is not edited, so no shipped UMA or xtb key moves. Red team F1 (T-25) adds `tests/e2e/v080_dft.py` and `tests/e2e/test_v080_dft.py`: `hyper_ledger.py impact --files` (resolve, `e2446e4`) maps them to `eta_rxncat_species_runner`, already reached, and the radius adds nothing new.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.**
  - `python3 tools/publish_scrub.py` exits 0 before each commit, and again after the proof is written. No baseline raise without a lead ruling.
  - From slice 02 on, the private guard is clean on the commit and on the range.
  - Proofs use `<home>`, `<seat>`, `<queue-item>`, `<scratch>` and `<planning>`. No queue ids, seat addresses or home paths in tracked files or commits.
  - No PDF, SI file name, SI prose, figure or download stamp.
- **SR-2 Heavy runs, suites included.**
  - The line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> --wait-s 3600 -- bash -c '<host check> && <command>'`, with the host check first and blocking in the slot.
  - **Reservations:** 14336 for UMA; 4096 for GFN2 alone, CREST and CPU suites. No `--gpu`.
  - **Exit 75 or 3 means resubmit, never a verdict.** Never lower a reservation to get in. A timeout, cap kill or OOM is stop-and-report.
  - Environment: `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E silently skips), `-m e2e` in every E2E pytest command, `uv run --no-sync` in the main checkout.
  - Record each `job run` line, its exit, its wall and its peak RSS.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha. Candidates are committed alone. Only TJ promotes.
- **SR-4 Pins.**
  - A pin or an existing test that moves and isn't pre-ruled in the slice SPEC is a stop, not a re-pin.
  - Each suite result gives passed, skipped and deselected, against the slice before. A new skip is a failure, except the CPA tests of slice 02.
  - 0-based indices everywhere. Doc claims are derived from records.
- **SR-5 Process.**
  - `hyper_codegraph.py index` first; the updater once, after the commit. Never edit `architecture.yml` by hand, and never list it in `hacf_touches`.
  - The ruff format oracle uses `--extend-exclude spec/archive --extend-exclude spec/process`.
  - Stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md` unless the slice names it).
  - No push, tag or promote. Never touch `PRDs/` or an older mission, except the lines a slice names. No new dependency.
  - Commits under this machine's git identity, ending with exactly the two footer lines (`Agentic-Assistant`, `Agentic-Framework` from `.agents/hacf-manifest.json`). No co-author trailer. Never skip a hook, never `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012. Every paper relied on is in README References and cited again in the tutorials. Verified DOIs only. `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMap. Read the licence before any third-party code or data, and record the check in the proof.
- **SR-8 Never re-run for a better result.** A run with no value because of a bug may run again after the fix, under the same stop rules.

### Contracts

No field, code, outcome or plan key is added. The contracts are files:

| Contract | Slice |
|---|---|
| `si.sha256` for CPA; its 32 calculated files in `tests/withdrawn.sha256` | 02 |
| `<name>.numbers.json`, which names the original file and its sha256. The old name isn't reused | 06 |
| `tests/fixtures/v0.10.7/structures/`, filled only by TJ's promotion | after 05 |

### Lore (proposed by resolve; only TJ approves)

One ADR: "A structure whose source doesn't allow sharing is replaced by one eta builds, or read from the user's copy". Resolve proposes it when slice 03 is compiled, and TJ approves it before slice 04, because the searches run under its points 2 and 4. Slices 01 and 02 don't need it: 01 contradicts no ADR, and 02 follows ADR-0099.

ADR-0113, proposed with slice 13 (2026-12-28): within `G_TIE_WINDOW_HARTREE` a TS ensemble keeps and refines the lower member index. It amends ADR-0044 and ADR-0093 (for TS nodes only) inside the window; resolve amended its text for slice 13's red team (T-23) while it is still PROPOSED. TJ approves it, best before slice 08's audit, which judges code built under it.

ADR-0114, proposed with slice 14 (2026-12-28): on a `pyscf_gpu_cpu` TS search, a P-RFO step whose predicted and actual energy changes are both under 5e-6 Eh is judged by the gradient norm. It is a narrow exception to ADR-0033 (CANON), so TJ's approval is needed, best before slice 14's audit (and so before 08's). Resolve amended its text for slice 14's red team (T-25) while it is still PROPOSED.

**Binding lore this mission obeys:** ADR-0019, 0027, 0034, 0035, 0040, 0042, 0047, 0077, 0086, 0087, 0089, 0090, 0094, 0099, 0101, 0110 and 0111.

### Dependencies

- Runtime unchanged; no new dependency. Engines: UMA, GFN2 and CREST as they are, from slice 04 on.
- Citations: the three papers above; Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI 10.1002/chem.201200497.

## 6. Negative Constraints

- **DO NOT** build from a held slice.
- **DO NOT** open, print, log or commit a coordinate of these papers. `git show` and `git diff` of a removal print the old contents: use `--stat` or `--name-status`.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.
- **DO NOT** use a paper's geometry, or an old eta result, as a start, a fallback, an alignment target or a hint.
- **DO NOT** render or run a plan that holds a structure made from one of the 23 files.
- **DO NOT** call our `N_14` the paper's N-14.
- **DO NOT** let an old energy accept or refuse a TS.
- **DO NOT** change `src/`, a limit, a window, a tolerance or an existing `ACCEPTANCE_RESULT.json`. The three exceptions are slice 07's fix in `pairing.py` (T-21), slice 13's tie-break with its one new constant, `G_TIE_WINDOW_HARTREE` (T-22), and slice 14's noise-aware P-RFO module with its one new constant, `ENERGY_NOISE_FLOOR_HARTREE` (T-24). `prfo.py` itself is never edited.
- **DO NOT** reuse the path of a file on the withdrawn list.
- **DO NOT** skip, xfail or deselect a test, except the CPA tests of slice 02.
- **DO NOT** promote a fixture or approve lore. Only TJ does.
- **DO NOT** push, rewrite history, move a tag, run `git gc`, expire a reflog, or delete anything on GitHub.
- **DO NOT** tag v0.10.7 before the rewrite and slice 12, unless TJ says so.
- **DO NOT** write that our structures are different from the old results, or that a licence question is settled.
- **DO NOT** touch the Ru, NHC, Ir, S_N2 or openconf Cu structures.

## 7. Risks & Mitigation

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | A search doesn't find its TS | Two expected | A test loses its structure | Two tries, then stop, or the outcome named beforehand. The lead asks TJ |
| R-2 | Tests check less and the counts don't show it | Medium | Goal 2 | 02, 06 and 08 to 09 each list by name what is no longer checked |
| R-3 | An old branch brings the files back | Low | The structures are public again | The private guard, from slice 02 |
| R-4 | The guard refuses a file that stays | Found by the red team (F18) | Ordinary pushes blocked | Candidates by path. Tested on HEAD, main and 17 tags |
| R-5 | Liu's geometry hides inside one of our plans | Found by the red team (F1) | A third rewrite | Our own graft, the constraint in §6, and the end scans |
| R-6 | A broken SI folder only skips tests, so a suite looks green | Medium | A false pass | Each proof gives the number of CPA, NHC and Ir skips with the SI, and it is 0 |
| R-7 | Someone doubts that the starts are ours | Medium | Trust | The table committed first, an exported tree, the sha256 chain |
| R-8 | Everything stays public in the old tags | Certain until the rewrite | Accepted by TJ ("Stay public") | The CHANGELOG says so with a date |
| R-9 | TJ doesn't give the go | Unknown | No tag | The lead asks TJ whether to tag without the rewrite |

## 8. Success Metrics

| Slice | Gate |
|---|---|
| 01 | None of the 1,283 files is tracked, and the other candidates are unchanged. The suite's counts are unchanged. GitHub green |
| 02 | None of the 37 files is tracked. With the SI, `case check` exits 0 and the three digests hold. New skips on GitHub: CPA tests only. The private guard finds nothing. GitHub green |
| 03 to 12 (held) | The end scans find nothing for the four papers at slice 10's commit, with the expected fingerprint counts. 17 plan digests move and no other plan's. TJ got one Phase 3 page and one ADR, unless he rejected a TS |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.7.1 | slices/01-candidates-out | The 1,122 unopened candidate files and the 161 proof screenshots leave the current version by name, the five proofs that named the screenshots say so in one line each, and the v0.4.0 record script loses its route to the old candidate commits. |
| OPR.0.10.7.2 | slices/02-cpa-external-si | No file in git holds a CPA geometry or anything that can rebuild one: the case reads its four structures from the user's copy of the paper's SI, the CPA tests that need one skip without it and say why, and the scrub and a private guard refuse the files' return. |
| OPR.0.10.7.3 | slices/03-recipe-starts | eta gets its own start structures for 12 transition states and 11 molecules, made by a committed script from a SMILES and a table of round numbers before any search runs, and private scans show that no paper geometry is in them. |
| OPR.0.10.7.4 | slices/04-searches | eta finds its own 12 transition states and 11 molecules from slice 03's starts and grafts TS1b_n's start, by rules written before the first search, with a sha256 chain from start to result and every result kept as a candidate. |
| OPR.0.10.7.5 | slices/05-plans-runs-page | The 17 run plans get our structures, 15 of them run, and TJ sees one page with every transition state, its mode and every changed result, while no committed plan or fixture is replaced. |
| OPR.0.10.7.6 | slices/06-old-results | The 97 fixtures of v0.3.0 to v0.9.0 stop holding geometry from Liu 2013 or Cheong 2004 while what they proved stays readable as numbers, and every test that read one still checks what it checked or the proof names what it no longer recomputes. |
| OPR.0.10.7.7 | slices/07-unit-switch | Every unit and integration test that reads one of the 23 old structures reads ours instead, so hiding the 23 files breaks no test outside tests/e2e/. |
| OPR.0.10.7.8 | slices/08-liu-e2e | The committed plans and fixtures for Liu 2013 become ours (the e2e5 inputs, the 14 Tier 1 to 4 plans and v0.10.7's Tier 1 to 4 fixtures), so hiding Liu 2013's files breaks no test. |
| OPR.0.10.7.9 | slices/09-cheong-e2e | The committed plans and fixtures for Cheong 2004 become ours (the three Tier 5 plans and their fixtures), so hiding Cheong 2004's files breaks no test. |
| OPR.0.10.7.10 | slices/10-rest-out-guards | The current version holds no structure from Liu 2013, Cheong 2004, Paton 2011 or Falcone 2021 and nothing calculated from one, a whole-tree scan shows it, and the scrub and the private guard refuse a return. |
| OPR.0.10.7.11 | slices/11-documents | The documents say what v0.10.7 contains and where its structures come from, every number in them comes from a committed file, and the version and a release record derived from the promoted files are ready, with nothing written that the history rewrite would make false. |
| OPR.0.10.7.12 | slices/12-after-rewrite | On the rewritten history v0.10.7 becomes releasable: the version is 0.10.7, the README and CHANGELOG say what shipped and what the rewrite changed, the slice 11 audit's carry items are closed, TJ's point-release rule is written down, and the audit covers the lead's header commit 4328028 too. |
| OPR.0.10.7.13 | slices/13-near-tie-pick | When two TS ensemble members are within a stated free-energy window of each other, eta keeps and refines the lower-index member (the seed first), so last-bit GPU noise no longer decides which TS goes on to the next level. |
| OPR.0.10.7.14 | slices/14-noise-aware-accept | A DFT TS search judges a P-RFO step whose predicted and actual energy changes are both inside the measured DFT energy noise by the gradient, not by their ratio, so last-bit GPU noise no longer decides whether the search converges in 4 steps or fails. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
