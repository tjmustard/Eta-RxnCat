---
id: OPR.0.10.7.11
slice: 11-documents
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-31 against scaffold (hyper_scope slice create)"
created: "2026-12-31"
intent: "The documents say what v0.10.7 contains and where its structures come from, every number in them comes from a committed file, and the version and a release record derived from the promoted files are ready, with nothing written that the history rewrite would make false."
depends_on: [OPR.0.10.7.10]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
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

### 1. What changes

| File | Change |
|---|---|
| `tests/e2e/acceptance_record_v0107.py` (new) | Derives the release record from committed files only (§2) |
| `tests/e2e/test_acceptance_record_v0107.py` (new) | Runs the script on the committed inputs and compares bytes with the committed record; refuses a missing input (§2) |
| `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` (new) | The script's output, written first. Every text below takes its numbers from it or from a file named in §2's table |
| `CHANGELOG.md` | `## [Unreleased]` becomes `## [0.10.7] - <the day of this slice's commit>`, keeps its three `### Removed` bullets as they are, and gains the release's sections in v0.10.6's shape: summary paragraph, results, TJ's review, expected against actual, stop-and-report events and rulings, known limits, Added, Changed, Fixed, Documentation. An empty `## [Unreleased]` stays above it. Slice 12 sets the tag's day if it differs |
| `README.md` | (a) A v0.10.7 bullet in the intro list and a v0.10.7 release section under Features, in v0.10.6's shape (§4). (b) The current-tense sentences that say a structure is Liu's or Cheong's (today lines 225–226, 247 and 401–402; a citation that only names the source of a number, such as line 330's, stays) are corrected in place or each gets one clause "(eta's own structures since v0.10.7)"; earlier release sections otherwise stay as they were written. (c) References: Liu's and Cheong's "Used for" become their printed energies, barrier references and selectivities, with the structures named as eta's own since v0.10.7 (`tests/e2e/data/structures/RECIPE.md`). (d) Roadmap: a v0.10.7 Built entry that keeps every citation it relies on; Pd's Planned row loses "v0.10.7" (§4); the backlog line "a study of a better TS acceptance metric, for v0.10.7" says "for the next release". **The badge on line 31 and every release link stay** (§3) |
| `docs/licence-inventory.md` | Two new rows, Liu 2013 and Cheong 2004, in the Paton row's shape: **no coordinates**; the printed energies, barrier references and selectivities only; the supporting files are CC BY-NC 4.0 on ACS's figshare records 2366077 (Liu) and 3317755 (Cheong), read 2026-12-14, records only; our structures replace them (ADR-0112); Where: the `e2e5`, `e2e8` and `e2e9` `SOURCES.md` and `RECIPE.md`. No clause about old tags or old releases (§3) |
| `tests/e2e/data/e2e5/SOURCES.md` | Its tables of the removed files go. It says where the structures come from now (`RECIPE.md`, `docs/prd/v0.10.7/structures/`, the promoted fixtures) and keeps the Liu citation for the printed numbers. The three files still in `e2e5/xyz/` keep their rows. The Paton sentence about tags (today lines 62–66) stays word for word and is listed (§3) |
| `tests/e2e/data/e2e8/SOURCES.md` | The Tier 3 and 4 structures are eta's own since v0.10.7; the Liu citation stays for its numbers |
| `tests/e2e/data/e2e9/SOURCES.md` | Only lines 186–187: the Tier 1–3 species are eta's own, not "the e2e5 fixtures' (Liu…)" |
| `docs/tutorials/openconf-conformers.md` | Only wording that says a structure comes from the paper (the Tier 1 diene, today lines 46–48; `N_Anti_12`, today lines 120–122): the structure is eta's own, the paper stays cited for the name and the chemistry. No `tutorial-e2e` block changes |
| `docs/case-studies/POLICY.md` | One paragraph: a test or tutorial that only needs a structure of some kind uses one that eta builds, with its record, and a structure whose source doesn't allow sharing is replaced or read from the user's copy (ADR-0112, next to the external-SI paragraph that cites ADR-0099) |
| `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, `tests/unit/test_package.py` | `0.10.6` to `0.10.7`, the four lines v0.10.6's bump changed (pyproject line 7, `__version__`, the lock's eta-rxncat `version`, the test's docstring and assert). Nothing else in `src/` |

Any other sentence the builder finds that the papers' structures are still in the tree (search `ja408437u`, `ja0464746`, "Liu's", "Cheong's", "SI structure" over README, `docs/**/*.md` and every `SOURCES.md`, excluding `docs/prd/v*/design/`) is a finding for the lead, not a silent extra edit; the proof lists every hit and what was done.

### 2. The release record (R37)

`acceptance_record_v0107.py <repo> <out.json>` reads only committed files and writes sorted-key JSON with a final newline. It imports from `acceptance_record_v0100.py`, `acceptance_record_v080.py`, `own_plans.py` and `five_tier.py` what fits; it changes none of them. It fails closed (`RecordError`) on a missing or extra input, on a row status outside the four, and on a fail that isn't pre-ruled.

| Block | From |
|---|---|
| `version` "0.10.7", `citations` (Liu, Cheong, Grimme 2012, as v0.10.0's record cites them) | constants |
| `tiers.<tier>.<engine>`: every `assertions.json` row as it stands (id, kind, status, value, bound, unit, note), the tier's status and its `failed_rows` | `tests/fixtures/v0.10.7/t{1..5}.{gfn2,uma}/assertions.json` |
| `pre_ruled`: the two UMA Tier 5 fails with their recorded reason | `own_plans.PRE_RULED_UMA_ROWS`, `five_tier.NO_O13_ROWS` |
| `changed_rows`: same, value changed, status changed, pre-ruled, with counts | `own_plans.changed_rows(tests/fixtures/v0.10.0, tests/fixtures/v0.10.7)` |
| `ts_review`: per run, member counts and the review rows | `runs/*/ts_review.json` of t3 to t5 and `crest_t5.uma` (as `review_rows` reads them) |
| `structures`: per TS, molecule and graft, its outcome; for a TS its `energy_vs_old_result` (compared, difference, marked, quantity); O_Anti_10's `recovered` | `docs/prd/v0.10.7/structures/*.json` |
| `inputs`: repo path → sha256 of every file read | the files themselves |

**Not in the record:** a commit id, a date, a wall time (the promoted files hold none), and anything that lives only in prose. TJ's confirm of the 11 gated TSs, the two tetrazine TS3a rows (T-20), O_13's drop, the five `test_v080_dft` runs of slices 13 and 14 and the CPA skips live in the mission SPEC, `NOTES.md` and the slice proofs; the CHANGELOG cites each by file and date, never by queue id or commit id.

The test runs the script into a temp file and requires `cmp` equality with the committed record; it also runs it on a copy with one input removed and with one `assertions.json` row's status changed to `fail`, and requires `RecordError` both times. It needs no engine, no SI and no GPU, and it is collected by default.

### 3. What this slice must not write (F19)

The rewrite will change these, so they wait for slice 12:

| Not here | Why |
|---|---|
| That old releases or old tags still hold the files, or that they've lost them | The first stops being true, the second isn't true yet |
| That the old contents of the 26 paths slice 10 kept with new contents (23 FILES.csv paths and the three text files) are still reachable anywhere, or that they're gone | The same |
| Anything about old commit ids | The translation table doesn't exist yet |
| A badge, link or sentence that points to a v0.10.7 tag or a v0.10.7 release page | There's no such tag |
| A new commit id in running text or in the record | It changes in the rewrite. A proof's `candidate_sha` header stays: slice 12 updates it |
| The design export (`docs/prd/v0.10.7/design/`) | It would carry text about the rewrite into the tree; slice 12 or the lead decides it |

**Existing "as of this date" sentences stay word for word.** The proof lists every one with file and line at this slice's commit, so that slice 12 finds them: today `CHANGELOG.md` 15, 21–22 and 30–31; `README.md` 1050–1052; `docs/licence-inventory.md` 27 and 31; `tests/e2e/data/e2e5/SOURCES.md` 62–66. The builder rebuilds the list with the search below rather than trusting these line numbers.

**The search** (run on the lines this slice adds, `git diff <Start> HEAD -U0 -- . ':!missions' | grep '^+'`): case-insensitive `v0\.10\.7.*(tag|badge|releases/)`, `old (tags|releases)`, `earlier tags`, `still hold`, `tags v0\.`, `reachable`, `no longer (exist|available)`; and every hex token of 7 to 40 characters. Every hit is listed in the proof and classified; none may be a new F19 sentence or a commit id (a sha256 or its named prefix is allowed).

### 4. What the release notes say plainly (R38, as amended by T-9 and F19)

- **Our structures:** eta built its own 12 TSs and 11 molecules from SMILES and a committed recipe (`RECIPE.md`, ADR-0112), searched by the same method as before; the old results keep their numbers and lost their geometry (D2). The energy comparison is the measured one: how many compared structures are within `MARK_KCAL_MOL` (0.1 kcal/mol) of the old result, and the three marked: TS4a −3.05, `N_14_prime` +5.78, `N_Anti_12` +4.17 kcal/mol (values from the record). Not "numerically the same", and not "different structures".
- **Searches against expected:** two were expected to fail. O_13 wasn't found and was dropped (TJ 12-21: likely needs DFT); dimethyltetrazine kept an imaginary mode and is a flagged exception, so our TS3a has no barrier; O_Anti_10 was recovered from a try that stalled twice (TJ 12-22) and O_Syn_11 was found. TJ confirmed all 11 gated TSs (12-22).
- **Gated rows:** per tier and engine from the record; the two UMA `TS_dma_O` rows read fail by decision (T-10, "DMA test without gate: FINE"); `test_t3_tetrazine`'s two UMA TS3a rows are a recorded known fail (T-20).
- **`N_14`** is our own rotamer, not claimed to be the paper's N-14 (T-8).
- **CPA:** which tests GitHub no longer runs (slice 02's proof list, by name or by count with the list's path) and how to run them with the SI (the tutorial's "Obtaining the SI").
- **Old results:** which values are no longer recomputed, only compared (slice 06's list), and the hydrogen-relabelling examples dropped (T-15).
- **Slice 13** (ADR-0113): within `G_TIE_WINDOW_HARTREE` = 1e-5 Eh a TS ensemble keeps and refines the lower member index. **Slice 14** (ADR-0114, an exception to ADR-0033): on `pyscf_gpu_cpu` levels a P-RFO step with predicted and actual changes both under `ENERGY_NOISE_FLOOR_HARTREE` = 5e-6 Eh is judged by the gradient norm; only the DFT `ts_opt` stage key moves. The five `test_v080_dft` runs and how many decisions the band changed, from slice 14's proof. **Slice 07** (T-21): `moved_atom` of an exact duplicate pair is now fork-independent.
- **Pd** moves out of v0.10.7. Its Planned row takes the release number the lead names before the build; without one it reads "a later release". Its citations stay.
- Every ΔG‡ or ΔΔG‡ shown cites Grimme 2012 (SR-6).

## Covers

US3, US5

## 1. The Confidence Mandate

**Score: 9/10.** It follows twelve audited slices of this release and v0.10.6's release slice. The new parts are a record script in v0.10.0's pattern over files that are all committed, and section 3, which is checked by a search. The one open input is Pd's release number, which has a stated default.

## Mini-requirements

1. `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json` is the byte-exact output of `acceptance_record_v0107.py` on this slice's tree; its test passes and its refusals fire.
2. Every number in the changed texts comes from the record or from a committed file the proof names, one row per number.
3. Section 3's search finds no new F19 sentence and no commit id; the "as of this date" list is in the proof.
4. Every paper relied on is in README References and cited again in its tutorial or `SOURCES.md`; `test_references.py` passes. The Roadmap's Built entry keeps its citations.
5. Every `ACCEPTANCE_RESULT.json` before v0.10.7, every fixture and every ADR is byte-identical (`git diff <Start> -- '*ACCEPTANCE_RESULT.json' tests/fixtures lore` shows only the new record).
6. `eta_rxncat.__version__` is "0.10.7" and `src/` differs from Start in that line only.
7. The suites pass with counts equal to slice 10's plus the new test module's tests, and no new skip.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [ ] The record script and its test; write the record; commit nothing yet.
- [ ] The texts, from the record. The version.
- [ ] The search of section 3 and the "as of this date" list.
- [ ] The suites through the host line at 4096 MiB (SR-2): with the SI, without the SI, and the no-extras suite, as slice 10's audit ran them. `test_references.py` and `tests/e2e/test_acceptance_record_v0107.py` in them. The gates below. Commit named files.
- [ ] Updater once; proof; scrub again; private guard on the range; progress `executed`; hand back. **Don't push, don't tag.**

## 4. The Negative Space (Constraints)

- **DO NOT** tag v0.10.7, change the README badge, or add a release link.
- **DO NOT** write that a licence question is settled, that our structures are numerically the same as the old results, or that they are different structures; state the measured numbers.
- **DO NOT** edit an older release's record, a fixture, an ADR, an older mission or a proof of this mission.
- **DO NOT** change `src/` beyond the version string, or an existing record script, `own_plans.py` or `five_tier.py`.
- **DO NOT** edit an existing "as of this date" sentence; list it.
- **DO NOT** stage `docs/ROADMAP.md` (untracked, a skeleton with no Pd line) or `tests/test_hacf_readme.py`.
- **DO NOT** cite a queue id or a commit id in a tracked document; cite rulings by date.

## Proof contract

- [ ] The record: the script's command and exit, `cmp` with the committed file, the test's result, and the two refusals.
- [ ] Each changed number and the committed file it comes from, one row per number.
- [ ] The search of section 3: command and result, every hit classified. The list of "as of this date" sentences with file and line.
- [ ] The reference sweep of §1: every hit and what was done; `test_references.py` passing.
- [ ] The suites against slice 10 (with SI, without SI, no-extras): passed, skipped and deselected. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit. `git diff <Start> -- src` shows the version line only.

**The final gate is the lead's:** GitHub green on the branch, then main. Then the rewrite's own plan takes over, and TJ's go.

## Source material

- The mission SPEC (T-8 to T-26, F19, F20), `NOTES.md`; slices 02, 04, 05, 06, 08, 10, 13 and 14's proofs.
- `tests/e2e/acceptance_record_v0100.py` and its test; `tests/e2e/own_plans.py` (`changed_rows`, `PRE_RULED_UMA_ROWS`); `tests/e2e/five_tier.py` (`NO_O13_ROWS`).
- `CHANGELOG.md` and `README.md` as v0.10.6 left them, for the shape.
- The rewrite plan's counts (`<planning>/v0.10.7-rewrite/COUNTS.md`), paths and counts only.

## Intent visual

N/A. Documents and one record.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 10 (OPR.0.10.7.10), audited.
