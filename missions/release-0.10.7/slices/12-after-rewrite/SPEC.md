---
id: OPR.0.10.7.12
slice: 12-after-rewrite
mission: release-0.10.7
status: active
stage: wip
verified: "2027-01-01 against 4328028 (replan after the history rewrite, T-29)"
created: "2027-01-01"
intent: "On the rewritten history v0.10.7 becomes releasable: the version is 0.10.7, the README and CHANGELOG say what shipped and what the rewrite changed, the slice 11 audit's carry items are closed, TJ's point-release rule is written down, and the audit covers the lead's header commit 4328028 too."
depends_on: [OPR.0.10.7.11]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, tests/unit/test_package.py, README.md, CHANGELOG.md, tests/e2e/data/e2e5/SOURCES.md, tests/e2e/data/e2e8/SOURCES.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: after the rewrite, the version, the release text and the carry items

`depends_on`: slice 11 (OPR.0.10.7.11), audited, and the history rewrite of 2027-01-01, done and public (main at `4328028`, the lead's
header commit). Node: `eta_rxncat_scaffold`. No `src/` change except the version string. CPU only.

## Intent

On the rewritten history, v0.10.7 becomes releasable. The version is 0.10.7. The README and the CHANGELOG say what shipped and what the
rewrite changed. The slice 11 audit's carry items are closed, and TJ's point-release rule is written down. The audit covers the lead's
header commit `4328028` as well as the builder's commits, so everything between v0.10.7's last audited commit and its tag is audited
(F20). **The tag isn't set here.**

### 1. What changed since the held draft

The held draft (`<planning>/v0.10.7-precompile/SPEC_12_after-rewrite.md`) had this slice build the translation table and the header lines.
**The lead did both** in `4328028`: `docs/history-rewrite-2027-01-01.md` (main, the 17 tags and the 974 cited commits, old to new) and 277
`candidate_sha`/`swimlane_sha` lines in 270 proof files. This slice does **not** redo them. Its audit checks them (§4).

### 2. What the builder writes

| File | Change |
|---|---|
| `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, `tests/unit/test_package.py` | `0.10.6` to `0.10.7`: the four lines v0.10.6's bump changed (pyproject line 7, `__version__`, the lock's eta-rxncat `version`, the test's docstring and assert). Nothing else in `src/` |
| `README.md` | (a) The badge `badge/release-v0.10.6` becomes `release-v0.10.7` (line 31). (b) The three entries of `<planning>/v0.10.7-s12-carry/README_entries.md` (sha256 `9614f737425485738d9570ce6d08272774e65cc2c4538595940937137dee0d5c`), placed where that file says: the intro pitch bullet last (the v0.10.6 bullet's final "." becomes ";"), the Features subsection before "## Installation", and the Built bullet after v0.10.6's. Word for word, except as §3 rules. (c) After the as-of sentence at 1052–1053, the correcting line of §2a |
| `CHANGELOG.md` | (a) `## [0.10.7] - 2026-12-31` takes the date of this slice's commit, which is the commit the tag goes on. (b) **F-a:** the `### Changed` bullet "Version 0.10.7 in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`" (line 196 at `4328028`) also names `tests/unit/test_package.py`, and is true after the bump. (c) A `### History rewrite` subsection in 0.10.7 (§2b). (d) After each as-of sentence at 215, 221–222 and 230–231, the correcting line of §2a. (e) The point-release rule in the preamble (§2c) |
| `tests/e2e/data/e2e5/SOURCES.md` | After the sentence at line 34 ("The release tags v0.5.0 to v0.10.6 still hold the files."), the correcting line of §2a. The rest of the Paton paragraph stays word for word |
| `tests/e2e/data/e2e8/SOURCES.md` | **F-e:** the wording at line 6 that says the seeds or templates are paths under `tests/fixtures/v0.10.7/structures/` is corrected to what the plans do. The builder reads this from the e2e8 plans and the e2e5 files: the plans embed the seeds, and the source fixtures are under e2e5. Lines 37 and 55 are corrected only if the same reading shows them wrong. The proof quotes the plan field that settles each one |

**2a. The correcting line.** Each as-of sentence that slice 11 listed (its `proof/01-guard.md` §4) stays word for word. Directly after it
comes one line, the same at each place up to the grammar, for example: "Since the history rewrite of 2027-01-01 they don't: old releases keep
their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids." `docs/licence-inventory.md:27` and `:31`
are read dates and need none. **F-c:** `docs/licence-inventory.md:28` (the NHC row, "not in the repository or its history") stays true. It is checked,
listed in the proof, and not edited.

**2b. The History rewrite subsection** says, as the F19 rules allow once the rewrite is done:
- that on 2027-01-01 the history was rewritten so that no commit holds a structure from Liu 2013, Cheong 2004, Paton 2011 or the CPA paper
  (Falcone 2021), nor anything calculated from them;
- that main's files didn't change;
- that old releases v0.3.0 to v0.10.6 keep their code but lose that test data, so their tests fail if checked out;
- that old commit ids stop working, and the table translates them, with a link to `docs/history-rewrite-2027-01-01.md`;
- that it is the third rewrite, with links to the 12-08 and 12-14 records.

Each fact is taken from the table file's own text. No commit id appears in running text.

**2c. The point-release rule**, in the CHANGELOG preamble after the Semantic Versioning sentence, dated, with no queue id or seat name:
> From 2027-01-01 (TJ): "We should start implementing point releases so that we're not moving by a zero point x, we're moving by a zero
> point x dot y For these minor changes". The test: a change that only fixes or adjusts something that already exists is a point release
> (0.x.y); a change that adds something new a user would use or see is the next 0.x; an internal rewrite with nothing new to use counts as
> small. It applies going forward: releases already made or already announced keep their numbers.

The builder may set the wording to the CHANGELOG's style. It must keep TJ's sentence verbatim in quotes, the three-way test, the date and
"going forward". It applies to every project except those with their own milestone numbering; that clause is for the lead's records, not for
eta's CHANGELOG.

### 3. Pre-ruled, and what stops

- **Numbers in the README entries** must agree with the committed record (`docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`, the structure records, the
  proofs they cite), as slice 11's rule "every number comes from a committed file" requires. A disagreement is a stop to the lead, not an edit.
- **Citations (SR-6):** every DOI in the entries is in README References and matches it. `test_references.py` stays green.
- **Pins that may move:** `tests/unit/test_package.py` (the version), and any README or CHANGELOG text test that pins the badge, the
  intro list or the 0.10.7 heading's date. Each moved pin is named in the proof with its old and new value. Any other moved pin is a stop
  (SR-4).
- **The F19 sweep is rerun** over the added lines with slice 11's patterns (its SPEC §3). **F-b:** slice 11's pathspec `':!docs/prd/v*/design'`
  didn't exclude the design files. Use a pathspec that does, for example `':(exclude,glob)docs/prd/v*/design/**'`, and show the file count with and
  without the exclude. Now that the rewrite is done, the only allowed hits are the §2a lines, §2b and the badge. Every hit is classified.
- **Dev 6:** the sweep hits `docs/prd/v0.8.0/REFERENCES_SOURCES.md:84` and `docs/prd/v0.9.0/E2E_FIVE_TIER.md` (19, 45, 106, 112). These are old
  release records. They stay unedited, and the proof says so (lead ruling).
- **Commit ids:** every 7–40-hex token in the added prose is resolved with `git rev-parse -q --verify '<tok>^{commit}'`. None may resolve.

### 4. The audit covers `4328028` as well

The auditor audits the range from `88e8a03` (slice 11's audit, rewritten) to the builder's last commit. That range includes the lead's header
commit `4328028`. For `4328028` the audit checks:
1. It changes only `docs/history-rewrite-2027-01-01.md` (new) and `candidate_sha`/`swimlane_sha` header lines in `missions/**/proof/*.md`:
   277 lines in 270 files, and no other line (`git show --numstat` and a diff filter, with the counts).
2. Every new id in the table and in those 277 lines resolves to a commit in the rewritten history. Every ref row (main and the 17 tags)
   matches `git rev-parse` of that tag.
3. For a sample of at least 50 table rows, drawn by a fixed seed and including the first and last, the old id's title equals the new id's
   title. The old ids are read from the pre-rewrite copy the lead names (`<scratch>/rw20270101/mirror.git`), which is never pushed.
4. The mission check (`hyper_spec.py lint --mission missions/release-0.10.7`) gives no error at `4328028` that it didn't give at `4328028^`.
5. The scrub and the private guard are clean at `4328028`.

## Covers

none: a release-engineering slice. The mission's user stories were delivered by slices 01 to 11. This slice writes the version, the release
text and the rewrite record's checks.

## 1. The Confidence Mandate

**Score: 9/10.** Everything this slice writes is text that is already drafted (the README entries, the carry file) or a four-line bump
that v0.10.6 did the same way. The rewrite it waited for is done and its checks passed. The 1 is F-e, whose correct wording the builder has
to read from the plans.

## Mini-requirements

1. `eta_rxncat.__version__` is "0.10.7", and `git diff 4328028 -- src` shows that line only.
2. The README has the v0.10.7 badge and the three entries at their places. Every number agrees with a committed record, and every DOI
   is in References.
3. The CHANGELOG's 0.10.7 heading has this commit's date. The `### Changed` version bullet is true and names `test_package.py`. The History
   rewrite subsection states §2b's five facts. The point-release rule and its test are in the preamble, dated.
4. Each as-of sentence of slice 11's list is unchanged and followed by the §2a line. `licence-inventory.md:28` is checked and left as it is.
5. e2e8 `SOURCES.md` says where the seeds and source fixtures really are, as the plans show.
6. The F19 sweep, with a pathspec that excludes the design files, finds only the allowed hits. No added token resolves to a commit.
7. `4328028` passes §4's five checks.
8. The suites pass against slice 11: with SI, without SI, and no-extras. The no-extras venv is re-pointed first.

## 3. Implementation Plan (Task List)

- [ ] A worktree from main at this SPEC's compile commit, the child of `4328028` (the builder's Yu pilot worktree is separate; don't share it). `hyper_codegraph.py index`; progress `executing`; Start = the compile commit
- [ ] Check the sha256 of `README_entries.md` and `AUDIT_S11_CARRY.md` (`273aaec4398dd28b3f2577206b269b1be7946fb6d37b0df266258b2499d710f0`). A mismatch is a stop
- [ ] The version bump; `uv lock` only if the lock line can't be changed alone (say which)
- [ ] README: badge, three entries, the §2a line; check the numbers against the records, and the DOIs against References
- [ ] CHANGELOG: date, F-a, History rewrite, §2a lines, the rule
- [ ] e2e5 and e2e8 `SOURCES.md`
- [ ] The F19 sweep and the commit-id check
- [ ] Re-point the no-extras venv: `uv pip install --no-deps -e <worktree>` into `<scratch>/audit0107s04/noextras` (it still points at the removed `audit0107s11/wt`)
- [ ] The suites on the SR-2 line at 4096 MiB: with SI, without SI, no-extras. ruff, the ruff format oracle, mypy, `hyper_lore.py validate`, the scrub
- [ ] Commit named files. The private guard: `python3 <planning>/v0.10.7-s03-guard/own_structures_guard.py tree <repo> --whole-tree <ref> --fingerprint-repo <scratch>/rw20270101/mirror.git`, on the commit and on the range from `88e8a03`. The repo no longer holds the fingerprint blobs, so a run without `--fingerprint-repo` checks nothing
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push, don't tag**

## 4. The Negative Space (Constraints)

- **DO NOT** put a structure coordinate from Liu 2013, Cheong 2004, Paton 2011, the CPA paper (Falcone 2021), Ir or NHC in any file, log,
  proof or message.
- **DO NOT** edit the translation table, a header line, a proof's body or an as-of sentence. The correcting line goes after the sentence.
- **DO NOT** edit `docs/prd/v0.8.0/` or `docs/prd/v0.9.0/` (Dev 6), or any old release record.
- **DO NOT** put a commit id in running text or a queue id anywhere.
- **DO NOT** run, repeat or undo any part of the rewrite. Don't delete backups, expire a reflog or run `git gc`.
- **DO NOT** push, tag or touch GitHub. The lead pushes after the audit, and TJ's go for the v0.10.7 tag and push is on record.
- **DO NOT** stage `docs/ROADMAP.md` or `tests/test_hacf_readme.py`.
- **DO NOT** work in the main checkout or in the Yu pilot's worktree.

## Proof contract

- [ ] The version lines before and after; `git diff 4328028 -- src` shows one line.
- [ ] The README and CHANGELOG diffs. Each number in the README entries with the record it comes from. Each DOI with its References row.
- [ ] The as-of table: file, line, the unchanged sentence and the added line; `licence-inventory.md:28` checked.
- [ ] e2e8's corrected wording, with the plan field that settles it.
- [ ] The F19 sweep with the new pathspec (file counts with and without the exclude), every hit classified, the Dev 6 hits named as left unedited, and the commit-id tokens resolved to none.
- [ ] `4328028`'s five checks (§4), with commands and counts. The auditor runs them; the builder runs checks 1 and 2 as well.
- [ ] Every moved pin with its old and new value.
- [ ] The three suites against slice 11: passed, skipped and deselected. ruff, the format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.
- [ ] The private guard with `--fingerprint-repo` on the commit and the range: 0 hits, with the fingerprint counts.

## Source material

- `<planning>/v0.10.7-s12-carry/README_entries.md` and `AUDIT_S11_CARRY.md` (sha256s above).
- Slice 11's SPEC §3 (F19 patterns) and `proof/01-guard.md` §4 (the as-of list).
- `docs/history-rewrite-2027-01-01.md`; the mission SPEC (F19, F20, T-29).
- The held draft `<planning>/v0.10.7-precompile/SPEC_12_after-rewrite.md`, for context only.

## Intent visual

N/A. Documents.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim. For SR-1's private guard, add `--fingerprint-repo <scratch>/rw20270101/mirror.git`.

## Status

- compiled

## Dependencies

- Slice 11 (OPR.0.10.7.11), audited. The history rewrite of 2027-01-01, done and public; main at `4328028`.
