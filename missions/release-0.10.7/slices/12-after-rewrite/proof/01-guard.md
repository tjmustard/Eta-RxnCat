---
slice: OPR.0.10.7.12
candidate_sha: 138a6ac3ab6665062df607969d81959298993ebf
artifact_type: guard
verdict: PASS
money_evidence: "Suites exit 0 at 138a6ac3: 6434/1, 6297/138, 6294/141 (equal to slice 11); private guards exit 0, 0 unexpected hits; one moved pin (test_package); scrub 0 violations"
---


# Slice 12 (OPR.0.10.7.12): after the rewrite, the version, the release text and the carry items

Start `0f50094` (the compile commit, a child of `4328028`). Code commit `138a6ac3` (8 files, 79 insertions, 12 deletions), on branch `swimlane/release-0.10.7-s12` in a worktree at `<scratch>/s12/wt`. The feature branch is checked out in the main checkout, which this slice forbids me to use, so the lead can fast-forward it. `src/` changed by one line. Nothing pushed, nothing tagged. HACF v0.6.18. Git identity: `Thomas J. L. Mustard Ph.D.` / the machine's configured email. Every pytest run was a host-line job at 4096 MiB.

## 1. The version lines, before and after

- `pyproject.toml` line 7: 0.10.6 to 0.10.7. `src/eta_rxncat/__init__.py` `__version__`: the same. `uv.lock`, the `eta-rxncat` package entry: the same. `tests/unit/test_package.py`: docstring and assert, the same.
- `uv lock` was not needed: the lock line was changed alone.
- `git diff 4328028 -- src`: one file, one insertion and one deletion (`__version__`).

## 2. README and CHANGELOG

- README: badge `release-v0.10.6-blue` to `v0.10.7`; the intro bullet; the Features subsection `### Structures of our own (v0.10.7)` (all 35 entry lines of `README_entries.md` are present verbatim, checked by script); the Built bullet; the correcting line after "v0.10.6 still hold them.".
- Numbers against `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`: 12 TS and 11 molecules; 11 of 12 TS found (O_13 stop); 10 of 11 molecules count (dimethyltetrazine stop); 7 compared: four within 0.1 kcal/mol, three differ (TS4a, N_14_prime, N_Anti_12); N_14 not compared; TS3a has no barrier; proline gap and span as printed in the record; 2 UMA rows pre-ruled fail; the constants 1e-5 (`G_TIE_WINDOW_HARTREE`) and 5e-6 (`ENERGY_NOISE_FLOOR_HARTREE`) are in the source.
- DOIs (Liu 2013, Cheong 2004, Falcone 2021, Grimme 2012): each is in README References with the same volume and pages.
- CHANGELOG: heading `## [0.10.7] - 2027-01-01` (this commit's date, where the tag goes); the Changed bullet names `tests/unit/test_package.py`; a new `### History rewrite` subsection with the five facts of §2b (no commit holds those structures; main's files did not change; old releases v0.3.0 to v0.10.6 keep code but lose that test data; old commit ids stop working, with a link to the table; the third rewrite, with links to the 12-08 and 12-14 records); the correcting line after the three as-of sentences; the dated "Point releases (from 2027-01-01)" paragraph, with TJ's sentence verbatim, the three-way test and "going forward". No commit id in running text.

## 3. The as-of sentences

| File | Sentence (unchanged) | Added line |
|---|---|---|
| `README.md` ~1093 | "...v0.10.6 still hold them." | "Since the history rewrite of 2027-01-01 they don't: old releases keep their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids." |
| `CHANGELOG.md` ~221, ~228-229, ~238-239 | the three as-of sentences | the same line after each |
| `tests/e2e/data/e2e5/SOURCES.md` | "release tags v0.5.0 to v0.10.6 still hold the files." | the same line, before "`tests/withdrawn.sha256` refuses their return." |

`docs/licence-inventory.md:28` is the NHC row and says the files are "not in the repository or its history". It is true, so it is checked and left unedited. The translation table, every header line, every proof body and the as-of sentences themselves are unedited.

## 4. e2e8 `SOURCES.md`

Lines 6-7 now say that the plans embed the seeds (`species[].seed_geometries`) and the graph's templates (`graph.nodes[].templates[].components[].state`) as coordinates. The source fixtures under `../e2e5/` hold the paths (`seed_xyz`, `start_xyz`, `xyz`) into `tests/fixtures/v0.10.7/structures/`, which `tests/e2e/plans.py` reads in place when it makes the plans. Lines 37 and 55 only name where the source fixtures come from, so they are left unchanged.

## 5. The F19 sweep

- Added lines: 79; pattern hits among them: 17. They are the five §2a lines, the §2b subsection, the badge, the fixtures-path line, the CHANGELOG rule text on the "internal rewrite" and the re-wrapped e2e5 sentence. All are allowed.
- Commit-id tokens in the added lines: one (`201200497`, the tail of the Grimme DOI); none resolves to a commit.
- Whole tree, old pathspec `':!docs/prd/v*/design'`: 631 hit lines in 150 files, with 33 design files. It excludes nothing.
- Whole tree, new pathspec `':(exclude,glob)docs/prd/v*/design/**'`: 511 hit lines in 117 files, 0 design files.
- The reference sweep (`ja408437u|ja0464746|Liu's|Cheong's|SI structure`) lists the Dev 6 hits, left unedited: `docs/prd/v0.8.0/REFERENCES_SOURCES.md:84` and `docs/prd/v0.9.0/E2E_FIVE_TIER.md` lines 19, 45, 106 and 112.

## 6. The five checks on `4328028` (§4)

The builder runs checks 1 and 2 (`<scratch>/s12/check43.py`); the auditor runs the rest.

1. The commit's files are the new table document (1021 added lines) plus 270 proof files: 271 in all. In `missions/`, 277 lines are added and 277 deleted, all `candidate_sha`/`swimlane_sha` header lines, and no other line changed.
2. The table has 974 rows and 974 distinct new ids; the proof headers hold 274 distinct old ids; 0 are unresolved; the 17 tags match `rev-parse`; the `main` row equals the parent of `4328028` (so it differs from today's main, as it should).

## 7. Moved pins

One: `tests/unit/test_package.py`, the version from "0.10.6" to "0.10.7" (docstring and assert). No other pin moved, and no suite's passed/skipped count changed against slice 11.

## 8. The suites against slice 11

Worktree at `138a6ac3`, clean. Host-line jobs, 4096 MiB each (`<scratch>/s12/chain8.log`). Each waited behind the R364 run-alone hold; the first no-SI submission waited the full hour and exited 75, and was resubmitted (never a verdict). The no-extras venv was re-pointed first (`uv pip install --no-deps -e <scratch>/s12/wt`; it reports 0.10.7).

| Host job | Result | Slice 11 | Held | Peak RSS |
|---|---|---|---|---|
| `s0107-12-lint` | exit 0 | exit 0 | 16.9 s | 284 MB |
| `s0107-12-si` (with SI) | exit 0: 6434 passed, 1 skipped, 259 deselected, 1256 s | 6434 / 1 / 259 | 1258.8 s | 2783 MB |
| `s0107-12-nosi` (without SI) | exit 0: 6297 passed, 138 skipped, 259 deselected, 1230 s | 6297 / 138 / 259 | 1232.6 s | 2659 MB |
| `s0107-12-noextras` | exit 0: 6294 passed, 141 skipped, 259 deselected, 1040 s | 6294 / 141 / 259 | 1041.7 s | 1835 MB |

The counts equal slice 11's. The lint job runs `ruff check .`, the ruff format oracle with the two `--extend-exclude` paths (`spec/archive`, `spec/process`), `mypy`, `python3 .agents/scripts/hyper_lore.py validate` and `python3 tools/publish_scrub.py`: exit 0. I also ran `ruff check` and `ruff format --check` on the two changed `.py` files by hand (exit 0), because the commit hook skipped ruff in the worktree (no `.venv` there).

## 9. The private guards with `--fingerprint-repo`

All four with `--fingerprint-repo <scratch>/rw20270101/mirror.git`, on `138a6ac3`:

| Command | Exit | Result |
|---|---|---|
| `own_structures_guard.py tree <repo> --whole-tree` | 0 | 4710 files, 0 unexpected hits (expected path hits: Cheong 7, Liu 19) |
| `own_structures_guard.py range --whole-tree 138a6ac3 88e8a03` | 0 | 287 files in range, 0 unexpected |
| `content_only_guard.py tree` | 0 | 0 unexpected |
| `content_only_guard.py range` | 0 | 0 unexpected |

Fingerprint counts printed: Paton 4 files, 4 ids, 220 atom rows; CPA 36 files, 31 ids, 136,937 atom rows; 23 paper files for the distance scan.

## 10. Ledger and updater

- `spec/compiled/architecture.yml` is tracked (`git ls-files --error-unmatch` exit 0), so it is staged.
- `hyper_ledger.py ensure-node --from-spec missions/release-0.10.7/slices/12-after-rewrite/SPEC.md`: exit 0. Node `eta_rxncat_scaffold`: "no change", 58 files before and after (`<scratch>/s12/node-before.txt`, `node-after.txt`, identical). The two SOURCES.md files were skipped because `eta_rxncat_species_runner` owns them.
- `hyper_codegraph.py index`: ok.
- `hypergraph_updater.py --from-diff 0f50094ac39c3b5f5021d5dafae258b35b477b64 --apply --slice OPR.0.10.7.12 --json`: exit 0, run once. Nodes `eta_rxncat_cli`, `eta_rxncat_scaffold`, `eta_rxncat_species_runner`; blast radius casestudy, cli, integration, reporting, review, scaffold, scheduler, selectivity, species_runner. Unmapped: the three `missions/release-0.10.7/` progress and spec files. `lore_stale_candidates`: empty, so no stale mark to record.
- Field note written with `hyper_lore.py note` (the F19 pathspec finding).

## 11. Deviations and residue

- The work is on the new branch `swimlane/release-0.10.7-s12`, not on `feature/eta-rxncat-v0.10.6` (see the top).
- The commit hook skipped ruff in the worktree; I ran ruff by hand (§8).
- The `PROGRESS.md` files and the task ticks are committed separately from the code commit, with this proof.
- e2e8 lines 37 and 55 and `licence-inventory.md:28` are checked and left unchanged, with the reasons in §3 and §4.
- The Dev 6 hits are named and left unedited (§5).
- The auditor runs checks 3 to 5 of `4328028` (§6).
- Nothing was pushed or tagged. The CHANGELOG date is that of this slice's commit, for the lead's tag.
