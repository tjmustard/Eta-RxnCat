---
id: OPR.0.10.7.11
slice: 11-documents
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-31 against 151905d (replan after its scoped red team, T-28)"
created: "2026-12-31"
intent: "The documents say what v0.10.7 contains and where its structures come from, every number in them comes from a committed file, and the version and a release record derived from the promoted files are ready, with nothing written that the history rewrite would make false."
depends_on: [OPR.0.10.7.10]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [README.md, CHANGELOG.md, docs/licence-inventory.md, docs/case-studies/POLICY.md, docs/tutorials/openconf-conformers.md, tests/e2e/data/e2e5/SOURCES.md, tests/e2e/data/e2e8/SOURCES.md, tests/e2e/data/e2e9/SOURCES.md, docs/prd/v0.10.7/ACCEPTANCE_RESULT.json, tests/e2e/acceptance_record_v0107.py, tests/e2e/test_acceptance_record_v0107.py, pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, tests/unit/test_package.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the documents and the release record

`depends_on`: slice 10 (OPR.0.10.7.10), audited. Node: `eta_rxncat_scaffold`. No `src/` change except the version string. CPU only.

## Intent

The documents say what v0.10.7 contains and where its structures come from, every number in them comes from a committed file, and the version and the release record are ready. **The tag isn't set here.** This slice goes to main and must be green on GitHub **before** the history rewrite, because the rewrite relies on main's files having passed (F20).

**Compiled 2026-12-31 from the 12-14 draft** (mission T-27). What changed since the draft: slices 13 and 14 joined the release (ADR-0113, ADR-0114, both CANON), ADR-0112 is CANON, Pd moved to a later release, slice 10 kept 26 paths with new contents, and the draft's first R38 bullet ("numerically the same") was replaced by what slice 04 measured (T-9).

**Replanned 2026-12-31 after its scoped red team** (`<planning>/v0.10.7-s11-redteam/RedTeam_Report.md`, judged at `151905d`: 2 High, 6 Medium, 5 Low; mission T-28). All 13 findings are accepted: F1 to F9 by the lead's rulings of 12-31, F10 to F14 by resolve. Labels "RT-Fn" below refer to that report.

### 1. What changes

| File | Change |
|---|---|
| `tests/e2e/acceptance_record_v0107.py` (new) | Derives the release record from committed files only (§2) |
| `tests/e2e/test_acceptance_record_v0107.py` (new) | Byte equality with the committed record, golden values from outside the script, the read-set check and the refusals (§2) |
| `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` (new) | The script's output, written first. Every text below takes its numbers from it or from a file named in §2's table |
| `CHANGELOG.md` | `## [Unreleased]` becomes `## [0.10.7] - <the day of this slice's commit>`, keeps its three `### Removed` bullets as they are, and gains the release's sections in v0.10.6's shape: summary paragraph, results, TJ's review, expected against actual, stop-and-report events and rulings, known limits, Added, Changed, Fixed, Documentation. An empty `## [Unreleased]` stays above it. Slice 12 sets the tag's day if it differs |
| `README.md` | (a) A v0.10.7 bullet in the intro list and a v0.10.7 release section under Features, in v0.10.6's shape (§4). (b) The current-tense sentences that say a structure is Liu's or Cheong's (today lines 225–226, 247 and 401–402; a citation that only names the source of a number, such as line 330's, stays) are corrected in place or each gets one clause "(eta's own structures since v0.10.7)"; earlier release sections otherwise stay as they were written. (c) References: Liu's and Cheong's "Used for" become their printed energies, barrier references and selectivities, with the structures named as eta's own since v0.10.7 (`tests/e2e/data/structures/RECIPE.md`). (d) Roadmap: a v0.10.7 Built entry that keeps every citation it relies on; Pd's Planned row loses "v0.10.7" and reads "a later release" (lead, 12-31), its citations unchanged; the backlog line "a study of a better TS acceptance metric, for v0.10.7" says "for the next release". **The badge on line 31 and every release link stay** (§3) |
| `docs/licence-inventory.md` | Two new rows, Liu 2013 and Cheong 2004, in the Paton row's shape: **no coordinates**; the printed energies, barrier references and selectivities only; the supporting files are CC BY-NC 4.0 on ACS's figshare records 2366077 (Liu) and 3317755 (Cheong), read 2026-12-14, records only; our structures replace them (ADR-0112); Where: the `e2e5`, `e2e8` and `e2e9` `SOURCES.md` and `RECIPE.md`. No clause about old tags, old releases or history (§3) |
| `tests/e2e/data/e2e5/SOURCES.md` | Its tables of the removed files go. It says where the structures come from now (`RECIPE.md`, `docs/prd/v0.10.7/structures/`, the promoted fixtures) and keeps the Liu citation for the printed numbers. The three files still in `e2e5/xyz/` keep their rows. The Paton sentence about tags (today line 66) stays word for word and is listed (§3) |
| `tests/e2e/data/e2e8/SOURCES.md` | The Tier 3 and 4 structures are eta's own since v0.10.7; the Liu citation stays for its numbers |
| `tests/e2e/data/e2e9/SOURCES.md` | Only lines 186–187: the Tier 1–3 species are eta's own, not "the e2e5 fixtures' (Liu…)" |
| `docs/tutorials/openconf-conformers.md` | Only wording that says a structure comes from the paper (the Tier 1 diene, today lines 46–48; `N_Anti_12`, today lines 120–122): the structure is eta's own, the paper stays cited for the name and the chemistry. No `tutorial-e2e` block changes |
| `docs/case-studies/POLICY.md` | One paragraph: a test or tutorial that only needs a structure of some kind uses one that eta builds, with its record, and a structure whose source doesn't allow sharing is replaced or read from the user's copy (ADR-0112, next to the external-SI paragraph that cites ADR-0099) |
| `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, `tests/unit/test_package.py` | `0.10.6` to `0.10.7`, the four lines v0.10.6's bump changed (pyproject line 7, `__version__`, the lock's eta-rxncat `version`, the test's docstring and assert). Nothing else in `src/` |

Any other sentence the builder finds that the papers' structures are still in the tree (search `ja408437u`, `ja0464746`, "Liu's", "Cheong's", "SI structure" over README, `docs/**/*.md` and every `SOURCES.md`, excluding `docs/prd/v*/design/`) is a finding for the lead, not a silent extra edit; the proof lists every hit and what was done.

### 2. The release record (R37)

`acceptance_record_v0107.py <repo> <out.json>` reads only committed files and writes sorted-key JSON with a final newline. It may import `review_rows` and `unit_blocks` from `acceptance_record_v0100.py`, `Candidates` from `acceptance_record_v080.py`, `changed_rows` from `own_plans.py` and `NO_O13_ROWS` from `five_tier.py`; it changes none of them. **It does not reuse `crest_run_block`, `stall_block` or `tier_block`** (the first two require and copy walls; the third's status word overclaims, RT-F12).

**The expected inputs are named, not globbed** (RT-F5d):
- the ten `tests/fixtures/v0.10.7/t{1..5}.{gfn2,uma}/assertions.json` and the ten of `tests/fixtures/v0.10.0/` that `changed_rows` compares;
- the 15 `ts_review.json` under `tests/fixtures/v0.10.7/` (t3 to t5 runs and `crest_t5.uma`) and the `scheduler_run.json` each one's `review_rows` call reads;
- the 26 files of `docs/prd/v0.10.7/structures/`: 12 TS records, 11 molecule records, the two graft records and `O_Anti_10.try2_link.json`.

A missing named file, or an extra file in `structures/` or an extra `runs/*/ts_review.json`, is a `RecordError`.

| Block | Holds | From |
|---|---|---|
| `version` | "0.10.7" | constant |
| `citations` | five works: Liu 2013 and Cheong 2004, each labelled "printed energies, barrier references and selectivities"; Grimme 2012 (quasi-RRHO); GFN2-xTB (Bannwarth 2019) and UMA, with the entries v0.10.0's record uses for those two (RT-F13) | constants |
| `tiers.<tier>.<engine>` | every `assertions.json` row as it stands (id, kind, status, value, bound, unit, note) and `counts` by status. **No tier status word** (RT-F12) | v0.10.7 `assertions.json` |
| `pre_ruled` | the `(engine, id)` pairs that `NO_O13_ROWS` gives as `fail`, each with its v0.10.7 status, value and note | `five_tier.NO_O13_ROWS`, v0.10.7 `assertions.json` |
| `changed_rows` | the rows and counts of `changed_rows(<repo>/tests/fixtures/v0.10.0, <repo>/tests/fixtures/v0.10.7)`, called with the roots of the tree it was given, never `own_plans.OLD_FIXTURES` | `own_plans.changed_rows` |
| `ts_review` | per run, member counts and the review rows | the 15 `ts_review.json` and their `scheduler_run.json` |
| `structures.ts.<name>` | `outcome`; for a compared TS, `compared`, `quantity`, `ours`, `old`, `difference_kcal_mol`, `marked`. **Not** `source` (it names a file that is now a numbers file, RT-F14) | the 12 TS records |
| `structures.molecules.<name>` | `outcome`, `counts` | the 11 molecule records |
| `structures.grafts.<name>` | `converged` (a graft record has no `outcome`, RT-F14) | the two graft records |
| `structures.recovered` | `{"O_Anti_10": true}`, the boolean `recovered` of the link file. Nothing from `O_Anti_10.json`'s `tries[*].search.recovered` object, which holds TJ's dated words and two walls (RT-F3) | `O_Anti_10.try2_link.json` |
| `inputs` | repo path → sha256 of **every** file read, including those `changed_rows` and `review_rows` open themselves (RT-F4) | the files |

**Refusals** (`RecordError`; RT-F5):
1. a named input missing, or an extra one (above);
2. a row status outside `pass`, `fail`, `reported`, `not_computable`;
3. a row that reads `fail` in v0.10.7 whose `(engine, id)` is not a pre-ruled pair; keyed on the **new** status and on the engine, so a `not_computable → fail` or `fail → fail` row is refused as well as `pass → fail`;
4. a pre-ruled pair that doesn't read `fail` (a stale pre-ruling);
5. a `changed_rows` class outside `same`, `value_changed`, `status_changed`, `pre_ruled`, or a non-empty `stop`, or a `row_missing` (which `changed_rows` produces silently when a v0.10.7 `assertions.json` is absent).

**Not in the record:** a commit id, a date, a wall or any time field, and anything that lives only in prose. Walls and dates are left out **by selection**: the structure records, `scheduler_run.json` and `command.json` do hold them (RT-F3). TJ's confirm of the 11 gated TSs, the two tetrazine TS3a rows (T-20), O_13's drop, the five `test_v080_dft` runs of slices 13 and 14 and the CPA skips live in the mission SPEC, `NOTES.md` and the slice proofs; the CHANGELOG cites each by file and heading and by date, never by line, queue id or commit id.

**The test** (collected by default; no engine, no SI, no GPU):
1. **Bytes:** runs the script into a temp file; `cmp` equal to the committed record.
2. **Golden values from outside the script** (RT-F4), each re-measured at the build's Start sha and named in the proof beside the red team's value at `151905d`: `changed_rows` counts `{same: 59, value_changed: 18, status_changed: 9, pre_ruled: 2}`; `pre_ruled` is exactly the two `uma` pairs `t5.dma_O13_ts_gate` and `t5.dma_gap_negative`, each `fail` with note `not computable: no_node:TS_dma_O`; TS outcomes 11 `found` and 1 `stop` (O_13); molecules 10 with `counts: true` and dimethyltetrazine `stop`, `counts: false`; 7 TSs compared, 4 unmarked, marked exactly `{TS4a, N_14_prime, N_Anti_12}`, and for every compared TS `marked == abs(difference_kcal_mol) > own_structures.MARK_KCAL_MOL`, recomputed in the test.
3. **Read set:** with `Path.open`, `Path.read_text`, `Path.read_bytes` and `builtins.open` recorded, the set of repo files the script reads equals the keys of `inputs`.
4. **No time in the record:** no key matches `wall|time|date|counted_by`, and no string matches `20\d\d-\d\d-\d\d`.
5. **Refusals, parametrised, each on a copy of the inputs** (the copy's roots passed to the script and so to `changed_rows`): one file removed from each input class (a v0.10.7 `assertions.json`, a v0.10.0 one, a `ts_review.json`, a TS record, a molecule record, a graft record, the link file); a stray structure record; a stray `runs/X/ts_review.json`; a status outside the four; `fail` set on a `uma` pass row, on `t5.uma t5.dma_gap_literature` (not_computable) and on `t5.gfn2 t5.dma_O13_ts_gate` (the gfn2 twin of a pre-ruled id); a pre-ruled row set to `not_computable`. Each must raise `RecordError`.

### 3. What this slice must not write (F19)

The rewrite will change these, so they wait for slice 12:

| Not here | Why |
|---|---|
| That old releases or old tags still hold the files, or that they've lost them | The first stops being true, the second isn't true yet |
| **Any statement about other commits, tags, history, GitHub or clones**, including about the old contents of the 26 paths slice 10 kept with new contents (23 `FILES.csv` paths and three text files, slice 10's proof). The allowed form is about this version only: "at v0.10.7 these paths hold eta's own contents", and "Gone are …" in the existing sense of "not in the current version" (RT-F7) | The same |
| Anything about old commit ids | The translation table doesn't exist yet |
| A badge, link or sentence that points to a v0.10.7 tag or a v0.10.7 release page | There's no such tag |
| A new commit id in running text or in the record | It changes in the rewrite. A proof's `candidate_sha` header stays: slice 12 updates it |
| The design export (`docs/prd/v0.10.7/design/`) | It would carry text about the rewrite into the tree; slice 12 or the lead decides it |

**What the texts may say about a return of the removed files** (RT-F2, lead 12-31): only what the in-repo checks do, with their limits, or nothing. `tools/publish_scrub.py` with `tests/withdrawn.sha256` refuses a withdrawn path with other bytes and withdrawn bytes under any name. It does **not** refuse old contents put back at one of the 26 kept paths, or old plan bytes under a new name, because those bytes are not on the withdrawn list. A sentence that names one of these limits is allowed; "the guard and the scrub refuse any return", or any sentence that describes or relies on a check that isn't in the repository, is not. No public text names the private guard or a pre-push gate.

**Existing "as of this date" sentences stay word for word.** The proof lists every one with file and line at this slice's commit, so that slice 12 finds them. At `151905d` the red team found: `CHANGELOG.md` 15, 21–22 and 30–31; `README.md` 1051–1052; `docs/licence-inventory.md` 27 and 31; `tests/e2e/data/e2e5/SOURCES.md` 66; and text in `docs/history-rewrite-2026-12-08.md` and older design files, which the proof classifies.

**The searches** (RT-F6, RT-F10). Pattern set P, case-insensitive:
- `v0\.10\.7.{0,40}(tag|badge|release)` and `(tag|badge|release).{0,40}v0\.10\.7` (either order: the badge form is `badge/release-v0.10.7`);
- `old(er)? (tags|releases|versions|commits)`, `(earlier|previous|prior) (tags|releases|versions|commits)`, `still (hold|has|have|contain)`, `tags v0\.`, `history`, `rewrite`, `remain`, `recover`, `purge`, `gone from`, `latest release`, `reachable`, `no longer (exist|available)`, `clone`.

1. **Added lines:** `git diff <Start> HEAD -U0 -- . ':!missions' ':!docs/prd/v0.10.7/ACCEPTANCE_RESULT.json' | grep '^+'` through P. Every hit is listed and classified; none may be a new F19 sentence.
2. **Whole tree at the slice commit:** `git grep -n -i -E` with P, excluding `tests/candidate_outputs`, `spec`, `missions`, `lore`, `docs/prd/v*/design` and `.agents`. Every hit is listed with file and line and classified (existing sentence kept, technical use, or a finding); this is the "as of this date" list.
3. **Commit ids:** `\b[0-9a-f]{7,40}\b` over the added lines of prose files only (Markdown, not the record, which item 4 of the test covers); each token is resolved with `git rev-parse -q --verify '<tok>^{commit}'`. Any token that resolves is a hit, all-digit tokens included. A hit is allowed only where the line names it as a sha256 prefix, and then it is listed.

### 4. What the release notes say plainly (R38, as amended by T-9, F19 and T-28)

Each statement below is one proof row with its committed source.

- **Our structures** (RT-F1): eta made starts for 12 TSs and 11 molecules from SMILES and a committed recipe (`RECIPE.md`, ADR-0112), searched by the same method as before. It found 11 of the 12 TSs (O_13 wasn't found and was dropped) and 10 of the 11 molecules count (dimethyltetrazine is a flagged exception). Counts from the record's `structures` block. No sentence says "all", "23 structures of its own" or "every structure". The old results keep their numbers and lost their geometry (D2).
- **The energy comparison** (T-9, RT-F14): 7 TSs compared; 4 within `MARK_KCAL_MOL` (0.1 kcal/mol) of the old result; three marked, each with its quantity: TS4a −3.05 kcal/mol on ΔG‡(1 M), its old value cited by its numbers file (`t3_ts4a.uma.numbers.json` of v0.5.0); `N_14_prime` +5.78 and `N_Anti_12` +4.17 kcal/mol on G, against v0.10.0's runs. Not "numerically the same", and not "different structures".
- **Searches against expected** (RT-F8): two TSs were expected to miss, O_Anti_10 and O_Syn_11 (slice 04's SPEC); both were found, O_Anti_10 recovered from a try that stalled twice (TJ 12-22). One that wasn't expected to fail, O_13, wasn't found and was dropped (TJ 12-21: likely needs DFT). Among the molecules, dimethyltetrazine kept an imaginary mode and is a flagged exception, so our TS3a has no barrier (TJ 12-22). TJ confirmed all 11 gated TSs (12-22). Sources: slice 04's SPEC and proof, `NOTES.md`.
- **Rows** (RT-F12): per tier and engine, the counts by status from the record, never a "pass"/"fail" word for a tier. The two UMA `TS_dma_O` rows read fail by decision (T-10, "DMA test without gate: FINE"); `test_t3_tetrazine`'s two UMA TS3a rows are a recorded known fail (T-20).
- **Newly computed Tier 5 UMA values** (RT-F9): the two report-only rows that v0.10.0 couldn't compute: `t5.proline_gap_reported` −5.45 kcal/mol against Cheong 2004's printed 2.5, with the opposite sign, and `t5.proline_span_reported` 31.04 against the printed 22.2. Labelled report-only (ADR-0047), citing Cheong 2004 and Grimme 2012, values from the record. The rows that went from not computable to pass are counted from `changed_rows`.
- **`N_14`** is our own rotamer, not claimed to be the paper's N-14 (T-8).
- **CPA:** which tests GitHub no longer runs (slice 02's proof list, by name or by count with the list's path) and how to run them with the SI (the tutorial's "Obtaining the SI").
- **Old results:** which values are no longer recomputed, only compared (slice 06's list), and the hydrogen-relabelling examples dropped (T-15).
- **A return of the removed files:** only as §3 allows, or nothing.
- **Slice 13** (ADR-0113): within `G_TIE_WINDOW_HARTREE` = 1e-5 Eh a TS ensemble keeps and refines the lower member index. **Slice 14** (ADR-0114, an exception to ADR-0033): on `pyscf_gpu_cpu` levels a P-RFO step with predicted and actual changes both under `ENERGY_NOISE_FLOOR_HARTREE` = 5e-6 Eh is judged by the gradient norm; only the DFT `ts_opt` stage key moves. The five `test_v080_dft` runs and how many decisions the band changed, from slice 14's proof. **Slice 07** (T-21): `moved_atom` of an exact duplicate pair is now fork-independent.
- **Pd** moves out of v0.10.7 to "a later release"; its citations stay.
- Every ΔG‡ or ΔΔG‡ shown cites Grimme 2012 (SR-6).
- Proofs are cited by file and heading, never by line: slice 12 edits proof headers (RT-F14).

## Covers

US3, US5

## 1. The Confidence Mandate

**Score: 9/10.** It follows twelve audited slices of this release and v0.10.6's release slice. The record script is now specified input by input, with golden values measured by the red team and refusals for each way it could print a false row; the wording rules have an allowed form and two searches. What stays open is wording judgment in the CHANGELOG, which the audit checks line by line against the record.

## Mini-requirements

1. `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` is the byte-exact output of `acceptance_record_v0107.py` on this slice's tree; the test's five parts pass, the golden values hold at the build's Start sha, and every refusal fires.
2. Every number in the changed texts comes from the record or from a committed file the proof names, one row per number.
3. Section 3's searches find no new F19 sentence and no commit id; the whole-tree list is in the proof, every hit classified.
4. No text claims more than the record's counts (11 of 12 TSs, 10 of 11 molecules) or more about a return than §3 allows.
5. Every paper relied on is in README References and cited again in its tutorial or `SOURCES.md`; `test_references.py` passes. The Roadmap's Built entry keeps its citations.
6. Every `ACCEPTANCE_RESULT.json` before v0.10.7, every fixture and every ADR is byte-identical (`git diff <Start> -- '*ACCEPTANCE_RESULT.json' tests/fixtures lore` shows only the new record).
7. `eta_rxncat.__version__` is "0.10.7" and `src/` differs from Start in that line only.
8. The suites pass with counts equal to slice 10's plus the new test module's tests, and no new skip.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [x] Re-measure the golden values at Start (`changed_rows` counts, outcomes, marks), read-only.
- [x] The record script and its test; write the record; commit nothing yet.
- [x] The texts, from the record. The version. (version deferred to slice 12 by the lead's ruling of 2026-12-31)
- [x] The three searches of section 3.
- [x] The suites through the host line at 4096 MiB (SR-2): with the SI, without the SI, and the no-extras suite, as slice 10's audit ran them. `test_references.py` and `tests/e2e/test_acceptance_record_v0107.py` in them. The gates below. Commit named files.
- [x] Updater once; proof; scrub again; private guard on the range (needs a clean tree: run on the proof commit, result in the handoff); progress `executed`; hand back. **Don't push, don't tag.**

## 4. The Negative Space (Constraints)

- **DO NOT** tag v0.10.7, change the README badge, or add a release link.
- **DO NOT** write that a licence question is settled, that our structures are numerically the same as the old results, or that they are different structures; state the measured numbers.
- **DO NOT** write that eta built all its structures, or a count other than the record's.
- **DO NOT** describe or rely on a check that isn't in the repository, or claim that any check refuses every return.
- **DO NOT** edit an older release's record, a fixture, an ADR, an older mission or a proof of this mission.
- **DO NOT** change `src/` beyond the version string, or an existing record script, `own_plans.py` or `five_tier.py`.
- **DO NOT** edit an existing "as of this date" sentence; list it.
- **DO NOT** stage `docs/ROADMAP.md` (untracked, a skeleton with no Pd line) or `tests/test_hacf_readme.py`.
- **DO NOT** cite a queue id or a commit id in a tracked document; cite rulings by date and proofs by file and heading.

## Proof contract

- [x] The record: the script's command and exit, `cmp` with the committed file, the test's five parts and each refusal, and the golden values at Start beside the red team's at `151905d`.
- [x] Each changed number and the committed file it comes from, one row per number, including the structure counts, the three marked values with their quantities, and the Tier 5 UMA report-only values.
- [x] The three searches of section 3: commands and results, every hit classified; the whole-tree "as of this date" list with file and line.
- [x] Every sentence about a return of the removed files, and the §3 rule it follows.
- [x] The reference sweep of §1: every hit and what was done; `test_references.py` passing.
- [x] The suites against slice 10 (with SI, without SI, no-extras): passed, skipped and deselected. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit. `git diff <Start> -- src` shows the version line only.

**The final gate is the lead's:** GitHub green on the branch, then main. Then the rewrite's own plan takes over, and TJ's go.

## Source material

- The mission SPEC (T-8 to T-28, F19, F20), `NOTES.md`; slices 02, 04, 05, 06, 08, 10, 13 and 14's proofs; slice 04's SPEC (the expected misses).
- `tests/e2e/acceptance_record_v0100.py` and its test; `tests/e2e/acceptance_record_v080.py` (`Candidates`); `tests/e2e/own_plans.py` (`changed_rows`, `classify_row`); `tests/e2e/five_tier.py` (`NO_O13_ROWS`); `tests/e2e/own_structures.py` (`MARK_KCAL_MOL`).
- `CHANGELOG.md` and `README.md` as v0.10.6 left them, for the shape.
- Tree counts come from slice 10's committed proof (242 `FILES.csv` rows: 216 gone, 23 new contents, 3 rows removed; 212 withdrawn entries). Nothing from the private rewrite folder (RT-F11).

## Intent visual

N/A. Documents and one record.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 10 (OPR.0.10.7.10), audited.
