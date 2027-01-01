---
slice: OPR.0.10.7.11
candidate_sha: 37552a37f5c247c1d969ce84e577480a3b372590
artifact_type: guard
verdict: PASS
money_evidence: "Record regenerates byte-identically (76 inputs); suites exit 0 at bec7fa5: 6434/1, 6297/138, 6294/141; golden values re-measured at Start match 151905d; scrub 0 violations"
---

# Slice 11 (OPR.0.10.7.11): the documents and the v0.10.7 release record

Start `e1f0b33`. Code commits `3e0cda3` (11 files; the documents, the record, its script and test), `c5207cf` and `bec7fa5` (the SOURCES.md input tests and the e2e5 rows, ruling B below). Candidate sha `bec7fa5`. `src/` unchanged; nothing pushed, nothing tagged. HACF v0.6.18. Every pytest run was a host-line job (`hacf-host.py job run`, R364, `--wait-s` at most 3600, resubmitted on exit 75). The final suites ran in the worktree `<scratch>/s11/wt` at `bec7fa5`; `git status` there showed 0 changed files before and after each suite. (A first set of suites at `3e0cda3` found the failures that led to ruling B; section 8.) Scratch is in `<scratch>/s11/`. The job chain wakes the lead at its end (`chain.sh`, last line).

## 0. Three lead rulings that change this slice (12-31)

- **Version and badge (ruling C, 12-31 08:0xZ).** Mini-requirement 7 and the four-file bump (`pyproject.toml`, `__version__`, `uv.lock`, `tests/unit/test_package.py`) are **deferred to slice 12**. Measured reason: with the version at 0.10.7 and the badge untouched, `check_version_identity` returned `['badge: no release-v0.10.7 badge']`. I reverted the four files (`git diff e1f0b33 -- pyproject.toml src uv.lock tests/unit/test_package.py` is empty at `3e0cda3`). The record's `version: 0.10.7` stays as written.
- **Three README entries (ruling A, 12-31 08:0xZ).** The Features subsection, the Roadmap Built bullet and the intro pitch bullet are tied together by `test_identity.py`, which at 0.10.6 wants the newest Features subsection to end `(v0.10.6)`. They move to slice 12. Their text is saved at `v0.10.7-s12-carry/README_entries.md` in the lead's drafts folder. Measured: `check_version_identity` and `listing_problems` both return `[]` at `3e0cda3`.
- **Three tests amended (ruling B, 12-31 17:3xZ).** The new `SOURCES.md` removes the rows of the removed Liu files, and three existing tests pinned those rows. They are outside the SPEC's file list; the ruling of 2026-12-31 is the reason. Conditions kept: each test still catches what it is for, positive pins added, both-ways mutation check, no limit, window or tolerance moved (R30). The tests were amended, not deleted:

| Test (file) | Old | New | Reason |
|---|---|---|---|
| `test_t3_inputs.py` `test_sources_row[name]` (x4: 3_dimethyltetrazine, 4_bis_cf3_tetrazine, TS3a, TS4a) | a row `\| \`xyz/<name>\`` with the HF-1 sha256 | `test_sources_says_where_our_structures_come_from` (SOURCES.md names "eta's own since v0.10.7", `RECIPE.md`, `docs/prd/v0.10.7/structures/`, `tests/fixtures/v0.10.7/structures/`, the DOI) and `test_sources_has_no_row_for_a_removed_liu_file` (x4: no row, HF-1 sha256 absent) | the rows of the removed files are gone; the new tests pin the pointer and the absence |
| `test_t4_inputs.py` `test_sources_row` (x3: P1b_x, TS1a_x, TS1b_x) and `test_sources_records_the_header_energies_and_procedure` | a row with sha256, SI page and "Liu"; the header E/H/G values, pdftotext, SI file name and its sha256 | the same two new tests, plus the four printed G values (-349.718879, -349.721825, -310.428509, -310.435319) and the DOI; unused `import re` removed | the SI-derived rows and the SI procedure are gone; the printed energies remain |
| `test_v070_inputs.py` `test_sources_has_a_matching_row_for_every_input` | a row for each input, Liu rows for our files | our files need a row `\| \`tests/fixtures/v0.10.7/structures/<stem>.xyz\`` containing "eta's own" and no Liu row; the `r_*` files keep their sha256-row check; docstring corrected | same |

  `test_t3_inputs.py::test_a_withdrawn_structure_keeps_its_row` is unchanged; it failed at `3e0cda3` because my rewrite dropped the "withdrawn 2026-12-14" column of the two Paton rows, and passes again since `c5207cf` restored it (my slip). `bec7fa5` added the sha256 to the two kept `r_` rows, which the v0.7.0 test needs (my slip, found by the mutation control).
  **Mutation check, both ways** (`s11/mut.sh`, job `build-0107-11-mut`, exit 0, at `bec7fa5`): control (three amended files on the new tree) 14 passed; the Start versions of the same files against the new tree: 9 failed, 4 passed (they do catch the change); `RECIPE.md` pointer removed: 2 failed; Liu rows put back (TS3a, TS1a_x with HF-1 sha256): 3 failed; a printed G value altered: 2 failed; a v0.7.0 row (TS1a_n.result) removed: 1 failed; the withdrawn column removed from a Paton row: 2 failed. The worktree was unchanged after.
  **Touches.** The ruling asks that the three files be added to the slice's touches "the usual way". `hyper_spec.py` has no verb that amends touches, so I did not edit the SPEC frontmatter by hand; flagged for the lead.
  **noextras venv.** The 4 `test_crest_sampler` failures in the no-extras suite at `3e0cda3` were my setup: the scratch venv's editable install pointed at slice 10's worktree and the `python -I` child ignores PYTHONPATH. I repointed it (`uv pip install --no-deps -e s11/wt`); the lead accepted this as setup, not product.
- Build deviation of mine: I first put a clause inside the v0.5.0 and v0.6.0 README claim sentences; `test_identity.py` pins those sentences and 8 tests failed (7 were that, one the heading). The clause now follows the sentence ("Since v0.10.7 these structures are eta's own."), and the sentences are verbatim again.

## 1. The record

- Command: `uv run --no-sync python tests/e2e/acceptance_record_v0107.py . docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` → exit 0, "76 inputs", 125,967 bytes. `cmp` with the same command written to scratch (`s11/record.json`) is identical (exit 0). The test's part 1 does that comparison on every run.
- Test `tests/e2e/test_acceptance_record_v0107.py`: part 1 byte equality; part 2 golden values; the citations test; the read-set test (opens exactly the 76 named inputs); the no-time test (no `wall`, `time`, `date`, `counted_by` key, no date string, no 40-hex id); and the refusals: a missing input (9 parameters), an extra input (2), an unknown status, a fail that is not pre-ruled (3, including the GFN2 twin), a stale pre-ruling, a missing changed row, and the CLI exits 1 and 2.
- **Golden values at Start `e1f0b33` against the red team's at `151905d`** (measured by the script's own pieces, read-only, before any text was written):

| Quantity | At `151905d` (red team) | At `e1f0b33` (me) |
|---|---|---|
| `changed_rows` counts | same 59, value_changed 18, status_changed 9, pre_ruled 2 | same 59, value_changed 18, status_changed 9, pre_ruled 2 |
| pre_ruled pairs | `(uma, t5.dma_O13_ts_gate)`, `(uma, t5.dma_gap_negative)` | the same two |
| TS outcomes | 11 found, 1 stop (O_13) | 11 found, 1 stop (O_13) |
| molecules | 10 count; dimethyltetrazine stop, does not count | the same |
| compared / marked | 7 compared; marked TS4a, N_14_prime, N_Anti_12 | the same |

  Start and `151905d` differ only in the red team's answer (`e1f0b33` is the answer commit), and no input of the record changed between them.

## 2. One row per number in the changed texts

Source: the record (`docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`, path in the second column) unless another committed file is named.

| Number or claim in the text | Where it comes from |
|---|---|
| Rows per tier and engine, pass/fail/reported/not computable (CHANGELOG Results table; t1 6/0/1/0 on both engines, t2 4/0/3/0 and 5/0/2/0, t3 3/0/3/0 and 5/0/1/0, t4 4/0/4/0 and 6/0/2/0, t5 GFN2 1/0/5/10, t5 UMA 8/2/5/1; rows 7, 7, 6, 8, 16) | `tiers.t1..t5.<engine>.counts` |
| 88 rows compared; 59 same, 18 value changed (9 pass, 9 reported), 9 status changed, 2 pre-ruled | `changed_rows.counts` and the `class`, `new.status`, `old.status` of `changed_rows.rows` (counted: 5 not computable to pass, 2 not computable to reported, 2 reported to not computable, 2 pass to fail) |
| The two UMA fail rows are `t5.dma_O13_ts_gate`, `t5.dma_gap_negative` | `pre_ruled` |
| 7 of 12 TSs compared; 4 within 0.1 kcal/mol, 3 marked | `structures.ts.*.compared`, `.marked` |
| TS1a_n −0.00003, TS1a_x −0.00010, TS1b_n −0.00014, TS1b_x +0.00023 kcal/mol; G values to 7 decimals | `structures.ts.<name>.difference_kcal_mol`, `ours`, `old` (rounded in the text) |
| **TS4a −3.054** kcal/mol, ΔG‡ 11.546 against 14.600 | `structures.ts.TS4a` (`quantity` is the 1 M ΔG‡) |
| **N_14_prime +5.775** (G −613.1393246 against −613.1485278) | `structures.ts.N_14_prime` (5.7750858) |
| **N_Anti_12 +4.166** (G −879.1417980 against −879.1484362) | `structures.ts.N_Anti_12` (4.1655593) |
| TS4a's old value comes from `t3_ts4a.uma.numbers.json` (v0.5.0) | the record's `inputs` list, read by the script |
| Tier 5 UMA report-only: proline gap −5.45 (printed 2.5), span 31.04 (printed 22.2) | `changed_rows.rows` ids `t5.proline_gap_reported` (−5.4537) and `t5.proline_span_reported` (31.0363), run `t5.uma`; printed values from Cheong 2004 (README References) |
| 11 TS records found, 1 stop (O_13); 10 molecules count, dimethyltetrazine does not | `structures.ts`, `structures.molecules` (counts true for 10, false for dimethyltetrazine) |
| two grafts, both converged; O_Anti_10 recovered | `structures.grafts`, `structures.recovered` |
| `G_TIE_WINDOW_HARTREE` = 1e-5 Eh = 0.0063 kcal/mol; 235 of 509 merges, 2 of 24 picks | `src/eta_rxncat/` constant; ADR-0113 (slice 13's proof) |
| `ENERGY_NOISE_FLOOR_HARTREE` = 5e-6 Eh; five runs kept the seed and passed; search 221 to 227 s against 654 s; band changed two decisions | ADR-0114 and slice 14's proof, `proof/01-guard.md`, "Result in words" |
| 57 tests skip without the SI | slice 02's proof, `proof/01-builder.md`, "6. What GitHub no longer checks" |
| 96 `*.numbers.json`; what is no longer recomputed; the 11 relabelling examples | slice 06's proof, `proof/01-guard.md`, sections 4 and 5; `git ls-files '*.numbers.json' | wc -l` |
| 26 kept paths; 242 rows; 212 withdrawn entries | slice 10's proof, `proof/01-guard.md` |
| O_13 not found, TJ 2026-12-21; O_Anti_10 stalled twice; GPU 2.60 h against 2 h (0.99 h without the stalls) | mission `NOTES.md` and slice 04's proof, cited by date and heading |
| TJ's review 2026-12-22, answered in `NOTES.md` of 2026-12-23 | mission `NOTES.md` |
| Lore states: ADR-0112, 0113, 0114 CANON | `lore/MAP.md` at `3e0cda3` |

## 3. The three searches (SPEC section 3), commands and results

Script `<scratch>/s11/searches.sh <Start> <end>` (pattern set P, case-insensitive). Results below are from the run at the final code commit: `bash searches.sh e1f0b330 bec7fa54` (exit 0; log `s11/searches-final.log`): search 1 15 hits, search 2 1803 hits in 361 files, search 3 17 tokens and 0 resolve. The classification below was made at `3e0cda3` (1806 hits in 363 files); the later commits changed only SOURCES.md and tests and removed 3 hits, added none to search 1. Raw output of the first run: `out2/search1.txt`, `search2.txt`, `tokens.txt`.

**Search 1, added lines** (`git diff e1f0b33 3e0cda3 -U0 -- . ':!missions' ':!docs/prd/v0.10.7/ACCEPTANCE_RESULT.json'`, through P): 15 hits, all classified:
- 8 are "recovered" naming O_Anti_10's second try or `structures.recovered` (CHANGELOG, the script and its test); not a statement about commits, tags or history.
- 4 are "release record" (the record file's name in the CHANGELOG and the script's test), matching `v0.10.7 … release`; not a statement about a tag, badge or release link.
- 2 are the Pd move: "Pd moves out of v0.10.7 to a later release" and the README line; no release number is invented.
- 1 is "P-RFO recovery after rejections stay on the backlog"; unrelated.
- No hit is a sentence about other commits, tags, history, GitHub, clones, a v0.10.7 tag, badge or release link.

**Search 2, whole tree** (`git grep -n -i -E P -- . ':!tests/candidate_outputs' ':!spec' ':!missions' ':!lore' ':!docs/prd/v*/design' ':!.agents'`): 1806 hits in 363 files (1801 in 360 before the commit; the 5 more are my new files). Classified by pattern and place:
- `recover`, `remain`, `history`, `rewrite`, `clone`, `reachable` (the technical words): src (`optimizer`, `orchestrator`, `engine_reachable.py`, `publish_scrub.py`), fixtures and tests, `lore_hypergraph.yml`, and old PRD, plan and discrepancy documents. None is a new sentence of this slice. The documents `docs/history-rewrite-2026-12-08.md` and `docs/history-rewrite-2026-12-14.md` are the rewrite records themselves, unchanged.
- The specific F19-type hits are the ones listed in section 4 (all existing, none added by me) plus the Roadmap/CHANGELOG hits above.
- No hit is in the files this slice added except the section-3-search-1 ones.

**Search 3, commit-id tokens** (`\b[0-9a-f]{7,40}\b` over the added prose lines, resolved with `git rev-parse -q --verify '<tok>^{commit}'`): 17 tokens, 0 resolve to a commit. (The tokens are digit runs: decimals, DOI and figshare numbers; no sha.) No queue id, no commit id and no coordinate appears in an added line (the scrub: 0 violations).

## 4. Existing "as of this date" sentences, left word for word (file:line at `3e0cda3`)

| File:line | Sentence (begins) | Class |
|---|---|---|
| `CHANGELOG.md:215` | "The N4 case can't be run from this version. The tags v0.5.0 to v0.10.6 still hold the files." | existing, the v0.10.6 Removed bullet (was 15) |
| `CHANGELOG.md:221-222` | "As of 2026-12-20 the old tags still hold the removed files." | existing (was 21-22) |
| `CHANGELOG.md:230-231` | "... 2026-12-20 the old tags still hold the removed files." | existing (was 30-31) |
| `README.md:1052-1053` | "on 2026-12-14 ... the tags v0.5.0 to v0.10.6 still hold them." | existing (was 1051-1052) |
| `docs/licence-inventory.md:27` and `:31` | the CPA and the N4 rows' "read" dates | existing |
| `tests/e2e/data/e2e5/SOURCES.md:34` | "The release tags v0.5.0 to v0.10.6 still hold the files. `tests/withdrawn.sha256` refuses their return." | existing Paton paragraph, word for word (was 66) |
| `docs/history-rewrite-2026-12-08.md`, `docs/history-rewrite-2026-12-14.md` | dated rewrite records | classified as historical records; unchanged |
| the `docs/prd/v*/design/` files | old design documents | excluded by the search; unchanged |

## 5. Every sentence about a return of the removed files

Only one: CHANGELOG, "Known limits", bullet "A return of the removed files". It says that `tools/publish_scrub.py` with `tests/withdrawn.sha256` refuses a file at a listed path whatever its bytes and a file whose bytes the list holds under any name, and that it does not refuse old contents put back at one of the 26 kept paths or old plan bytes under a new name. That is the allowed form: the scrub and `withdrawn.sha256` only, both limits named, no private guard, no pre-push gate, no claim that a check refuses every return. The e2e5 `SOURCES.md` sentence "`tests/withdrawn.sha256` refuses their return" is the existing Paton paragraph (section 4), kept word for word as the SPEC ordered. The README says nothing about a return.

## 6. The reference sweep (SPEC section 1)

Command: `git grep -n -i -E "ja408437u|ja0464746|Liu's|Cheong's|SI structure" -- README.md CHANGELOG.md 'docs/**/*.md' 'tests/e2e/data/**/SOURCES.md' ':!docs/prd/v*/design/' ':!tests/candidate_outputs'`.

| Hit | Action |
|---|---|
| README 225, 247 (v0.5.0 and v0.6.0 claims) | sentence kept verbatim; a sentence added after it ("Since v0.10.7 these structures are eta's own.") |
| README 331 (Liu citation naming a number's source) | left: it names a printed number's source |
| README 402 (Tier 5 sentence) | clause "eta's own structures since v0.10.7" added |
| README 1044 and 1051-1053 (Paton, withdrawn) | left word for word |
| README References: Liu 2013, Cheong 2004 "Used for" | rewritten: printed energies, barrier references and selectivities; the structures are eta's own since v0.10.7 |
| CHANGELOG older sections (lines ~1221, 1406, 1755, 1791, 1855-1856 at Start) | untouched (older releases) |
| `docs/licence-inventory.md` | two new rows for Liu 2013 and Cheong 2004 (no coordinates; the printed numbers only) |
| `tests/e2e/data/e2e5/SOURCES.md`, `e2e8/SOURCES.md`, `e2e9/SOURCES.md` | tables of removed files removed; where the structures come from now; the Liu citation kept for printed numbers; the three `r_*_cyclopropene.xyz` rows kept |
| `docs/tutorials/openconf-conformers.md` | two paragraphs say the structure is eta's own; the paper stays cited for the name and chemistry; no `tutorial-e2e` block changed |
| `docs/prd/v0.8.0/REFERENCES_SOURCES.md:84`, `docs/prd/v0.9.0/E2E_FIVE_TIER.md` (lines 19, 45, 106, 112) | **findings for the lead**: older release documents that still say these papers' SI structures are used; not edited (older release's record) |
| `docs/tutorials/nhc-michael-wang2020.md:114`, `tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md:142` | "SI structure" there means the NHC paper's own structure; unrelated |

`tests/unit/test_references.py` passes (host-line run, section 8).

## 7. Tool checks

Run in the main checkout at `bec7fa5` with the proof not yet written:

| Command | Exit / result |
|---|---|
| `uv run --no-sync ruff check .` | 0 |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0, 1817 files already formatted |
| `uv run --no-sync mypy` | 0, 118 source files |
| `python3 .agents/scripts/hyper_lore.py validate` | 0, "validate: ok" |
| `python3 tools/publish_scrub.py` | 0 violations, 4703 tracked files (rerun after the proof is written: below) |
| `git diff e1f0b33 -- src pyproject.toml uv.lock` | empty (version bump deferred) |
| `git diff e1f0b33 --name-only -- '*ACCEPTANCE_RESULT.json' tests/fixtures lore` | only `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` (new) |
| `python3 .agents/scripts/hyper_spec.py lint missions/release-0.10.7/slices/11-documents` | 0, "lint: ok" |
| `git diff e1f0b33 --shortstat -- . ':!missions' ':!spec'` | 14 files changed, 5379 insertions, 160 deletions |

Ledger: `hyper_ledger.py ensure-node --from-spec missions/release-0.10.7/slices/11-documents/SPEC.md` exit 0 ("eta_rxncat_scaffold: written"; the e2e8/e2e9 SOURCES.md and the two record scripts were skipped because `eta_rxncat_species_runner` owns them). Node `eta_rxncat_scaffold` `files` before to after: added `docs/tutorials/openconf-conformers.md` and `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`; nothing removed (`s11/node-before.txt`, `node-after.txt`). `hyper_codegraph.py index` ok. `hypergraph_updater.py --from-diff e1f0b33 --apply --slice OPR.0.10.7.11 --json` exit 0, run once at `3e0cda3` (not rerun after `c5207cf` and `bec7fa5`, which touch only test files and one SOURCES.md already owned): nodes `eta_rxncat_scaffold`, `eta_rxncat_species_runner`; blast radius casestudy, cli, integration, reporting, review, scaffold, scheduler, selectivity, species_runner; `lore_stale_candidates: []`; `unmapped` 126 (spec/archive and spec/process files, `.claude/settings.local.json.bak-*`, mission PROGRESS/SPEC files, `spec/compiled/architecture.yml`, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`). Nodes are marked dirty and the radius needs review; the audit reconciles. Lore stale marks: none.

## 8. The suites against slice 10

Worktree `s11/wt` at `bec7fa5`, 0 changed before and after, host-line jobs, 4096 MiB each, chain log `s11/chain.log` (the first submission of the without-SI and no-extras suites waited the full hour under the R364 run-alone hold and exited 75; resubmitted, never a verdict).

| Suite | Result | Slice 10 | Change |
|---|---|---|---|
| with SI (extras) | exit 0: 6434 passed, 1 skipped, 259 deselected, 1199 s | 6409 / 1 | +25 passed, no new skip |
| without SI | exit 0: 6297 passed, 138 skipped, 259 deselected, 1175 s | 6272 / 138 | +25 passed, no new skip |
| no extras | exit 0: 6294 passed, 141 skipped, 259 deselected, 1014 s | 6269 / 141 | +25 passed, no new skip |

The +25 are the new test module's tests net of the amended ones. Earlier at `3e0cda3` (`s11/run1/`): 11 failed in the with-SI and without-SI suites (9 tests pinning removed rows, ruling B; 2 my Paton-column slip) and 15 in no-extras (the same 11 plus 4 from the stale venv). All are fixed above. Targeted run at the README fix: 224 passed (`test_acceptance_record_v0107.py`, `test_identity.py`, `test_references.py`, `test_package.py`).

## 9. Residue

- Version bump, badge and three README release entries: slice 12 (ruling C and A above).
- `docs/prd/v0.8.0/REFERENCES_SOURCES.md` and `docs/prd/v0.9.0/E2E_FIVE_TIER.md` still mention the papers' SI structures (section 6).
- The Roadmap's numbering of v0.10.8 to v0.10.10 was left unchanged.
- The CHANGELOG's date `2026-12-31` is the commit day (local); slice 12 may move it with the tag.
- Touches of the three amended tests: no `hyper_spec` verb; SPEC frontmatter not hand-edited (section 0).
- Process: I used inline python (heredoc) for several file edits, namely the CHANGELOG, the three tests and the proof draft, instead of Edit or Write; they ran without prompt and the content was verified after. A mis-targeted `sed -i` briefly broke the Paton table header in e2e5 `SOURCES.md`; repaired, the final table was checked (and test `test_a_withdrawn_structure_keeps_its_row` passes).
- This proof's own mission files (PROGRESS, SPEC status) are committed with it.
- The host queue held my first job 90 minutes (R364 run-alone hold until 2027-01-04, lead confirmed); the first targeted run exited 75 on the full wait, and the second run found the `test_identity.py` failures that I fixed before the commit.
