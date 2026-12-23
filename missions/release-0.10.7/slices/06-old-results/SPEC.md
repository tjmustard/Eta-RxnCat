---
id: OPR.0.10.7.6
slice: 06-old-results
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-23 against e765d17 (replan after slice 05 and TJ's Phase 3 answers)"
created: "2026-12-21"
intent: "The 97 fixtures of v0.3.0 to v0.9.0 stop holding geometry from Liu 2013 or Cheong 2004 while what they proved stays readable as numbers, and every test that read one still checks what it checked or the proof names what it no longer recomputes."
depends_on: [OPR.0.10.7.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/fixtures/v0.3.0/**", "tests/fixtures/v0.4.0/**", "tests/fixtures/v0.5.0/**", "tests/fixtures/v0.6.0/**", "tests/fixtures/v0.7.0/**", "tests/fixtures/v0.8.0/**", "tests/fixtures/v0.9.0/**", "tests/data/**", "tests/e2e/*.py", "tests/unit/**/*.py", "missions/release-0.10.7/slices/05-plans-runs-page/proof/**", missions/release-0.10.7/slices/05-plans-runs-page/PROOF.md, docs/prd/v0.10.7/structures/O_Anti_10.try2_link.json]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: old results, v0.3.0 to v0.9.0

`depends_on`: slice 05 (OPR.0.10.7.5), audited, and TJ's promotion commit of v0.10.7's fixtures. Node: `eta_rxncat_species_runner`. No `src/` change. CPU only.

**Replanned 2026-12-23** (mission T-15 to T-17). Two jobs are added to the fixture work: the 11 relabelling examples leave under TJ's D2 answer (§4), and slice 05's proof is corrected in words (§5).

## Intent

The 97 fixtures of v0.3.0 to v0.9.0 stop holding geometry from Liu 2013 or Cheong 2004. What they proved stays readable: the numbers stay, the coordinates go. Every test that read one of them still checks what it checked, or the proof says by name what it no longer recomputes.

### 1. What was measured (resolve, 12-15)

On a clone at 2d4e405 without the 97 files: **120 failed, 17 errors, 5,767 passed, in 25 modules**, 12 in `tests/e2e/` and 13 elsewhere. The list is the slice's scope; nothing outside it may need a change. All 97 files are still tracked at 529e666, after slices 01 and 02. Those slices changed some of the 25 modules (`test_dump_stability` among them), so **the builder runs the measurement again at the Start sha, before any change**; a module that joins or leaves the list goes to the lead. Largest: `test_five_tier_harness` 37, `test_acceptance_record_v0100` 17, `test_reporting` 15, `test_v080_tier4_helpers` 10, `test_plans_e2e8` 10, `test_export_forming_window` 8, `test_acceptance_record_v050` 8.

### 2. The files (R23, R24)

| File holds | Then |
|---|---|
| Only geometry | It leaves |
| Numbers and geometry | It becomes `<name>.numbers.json`: the numbers, the original's name and sha256. **The old name isn't used again**, so slice 10's list can refuse it |
| A geometry a test needs as an **input** | It stays until slice 07, 08 or 09 replaces it (R26). The proof names each, with the slice that takes it |

Every `ACCEPTANCE_RESULT.json` is byte-identical. The record scripts mark the old names as withdrawn, as slice 10 of v0.10.6 did for Paton.

**22 of these files have the same bytes as v0.10.0 files that stay until slice 10.** They aren't listed in `tests/withdrawn.sha256` here (F17); slice 10 lists them.

### 3. The tests

Each of the 25 modules takes one of three routes, and the proof's table names the route per module:

| Route | When |
|---|---|
| **v0.10.7's fixtures** | The test needs a run of today's eta, not of an old release |
| **A synthetic old-format file** (F6) | The test proves that eta still loads an old format: `test_dump_stability`, `test_views_v090`, `test_export`, `test_seeds_only_window`, `test_seed_check_models`, `test_ts_models`. A few files, made by a committed script, with invented coordinates, each labelled as invented. The counts the tests assert change once, here, each with its reason. `COUNTS` at 529e666: 74 `plan.json`, 27 `run_data.json` (29 before slice 02), 89 `scheduler_run.json`, 31 `summary.json` |
| **Compare, not recompute** (R25) | A test that derived a verdict from old geometry now compares the stored numbers. The proof lists, per release, every value that is no longer recomputed. The test count won't show this, so the list is the check |

`COUNTS` in `test_dump_stability.py` and the counts of the promotion commit move here (F7): each change explained.

### 4. The 11 relabelling examples leave (TJ's D2 answer "a", T-15)

Slice 05 couldn't replace the 11 files in `tests/data/ts_h_relabel/`. They were made from Cheong's TSs, and our runs show no hydrogen swap: 51 exact, 1 `heavy_bonds_differ`, 0 `h_relabel`, 0 `h_count_differs` (slice 05's proof, "R20"). TJ chose on 2026-12-22: "D2 H-relabel examples: a". That means drop them now, and name the coverage each test loses.

- **Remove** the 11 `.xyz` files and the folder's `SOURCES.md`; nothing else reads them. At e765d17, `git grep ts_h_relabel` finds only `tests/unit/orchestrator/test_h_relabel.py` and release 0.10.0's mission records; those records stay unchanged (SR-5). The old names aren't used again.
- **Change the three tests that read them,** in `test_h_relabel.py`:
  - `test_the_fixtures_are_the_recorded_files` goes, because its files go.
  - `test_pm11_dedup_and_face_after_relabelling` goes. All three of its cases are O_13, which is dropped.
  - `test_pm11_accepts_and_rejects`: of its 11 cases, only the two `exact` ones are something ours cover, and both compare a file with itself.
    - The O_13 case goes.
    - The N_Anti_12 case may instead compare two of our N_Anti_12 geometries from `tests/fixtures/v0.10.7/` (TJ's promotion commit) that slice 05 found exact: for example, slice 04's TS and a gated member of the `t5.uma` run, with the same forming bond ignored and protected. If the promoted files don't hold two such geometries, the case goes.
    - The other nine cases go: 3 `h_relabel`, 2 `h_count_differs` and 4 `heavy_bonds_differ`.
    - The test reads our files where they are. Nothing is copied into `tests/data/`.
  - Helpers that no test uses any more (`DATA`, `FAMILIES`, `fixture_state`) go, and the module docstring stops naming the eleven geometries.
- **No swap is made by hand,** and no geometry is chosen, edited or made to show a swap (slice 05 §3 stands).
- **The proof names the coverage lost,** per test and per case: the rule or reason it checked, on which family, and with what real data. For each, it also names the test that still checks the same rule on invented data, or says there's none. Read those from the module: for example, `test_each_reason_is_closed_and_moves_nothing` (the two reasons) and `test_a_minimum_with_a_swapped_methyl_h_stays_intact` (`h_relabel`). The dedup-and-face case is the one most likely to have no real-data equivalent; say so if it doesn't.
- **The withdrawn list:** under the mission contract (F17, R34), this slice lists nothing in `tests/withdrawn.sha256`. Slice 10 lists every file removed in 06 to 09 whose path isn't used again, with sha256s from the commit before the removal. The proof gives the 11 sha256s and that commit, so that slice 10 can take them.
- **Later, not here:** a targeted run of ours to find real hydrogen-swap examples (page option b) is a backlog item (mission "Out of scope").

### 5. Slice 05's proof, corrected (T-16)

These corrections come from slice 05's audit (`02-qa.md`: findings 2 to 4, and "Disclosed deviations") and the advisor's page check. They change wording only: no number is derived again, and no run is repeated.

**Slice 05 is audited, so its `proof/01-guard.md` and `proof/02-qa.md` aren't edited.** The corrections go into a new file, `proof/03-corrections.md`, with the C1 header. Write it with `hyper_spec.py proof`, which also adds the line to `PROOF.md`; if that refuses an audited slice, write it by hand with the header. Each correction quotes the wording it corrects, gives the true statement, and names its source:
- **Runs:** 15 runs ran, and two plans were only bound. It isn't 17 runs.
- **TS_proline_O:** it was aborted by hand at 34 minutes; the rerun shows its constrained step takes about 20 minutes. It didn't "stall", and the stall counter was spent on it.
- **Candidates:** `2dced28` holds 260 candidate files. 309 is the `SHA256SUMS` total, which includes slice 04's 49.
- **Host rc:** for `s0107-05-uma-all` and `s0107-05-crest-blocks` it is 0, with inner exits 134 and 1. Two exit-1 jobs weren't listed: `s0107-05-unit1` (one test failing before C1) and `s0107-05-crest-tests` (the two old pins on the new data, the reason for the re-pin).
- **`own_plans.py`** rode in `cf1f5c9` too, not only in `2dced28`.

Two files outside the proof are corrected in place:
- **`tests/data/crest/SOURCES.md`:** the "From" column of the three replaced files names where they came from now: slice 05's two CREST blocks on our N_Anti_12 TS (job `s0107-05-crest-blocks2`). Write paths as `<scratch>`, never a home path. The sha256s don't change.
- **`docs/prd/v0.10.7/structures/O_Anti_10.try2_link.json`:** `info.note` says what `link_o_anti_10` writes, so that the script reproduces the file byte for byte. If slice 04's store copy is still there, check by running the script again on the CPU; if not, compare the note with the script's text. No other field changes.

The page itself is the advisor's and is outside git; the lead passes the TS_proline_O wording on.

## Covers

US1, US3, US7, US8

## 1. The Confidence Mandate

**Score: 9/10.** The scope is measured, not estimated: 25 modules by name. The route per module is a reading of each, and each route has a precedent (Paton in v0.10.6 slice 10, NHC's synthetic inputs).

**Not known:** how many of the 120 failures are on values that become "compared, not recomputed". The list in the proof is what makes that visible. Also not known: whether TJ's promotion holds two N_Anti_12 geometries for the one `exact` case that may stay (§4). If not, the case goes, and the proof says so.

## Mini-requirements

1. All 97 files are accounted for: gone, `.numbers.json`, or kept for 07 to 09 with the slice named.
2. No `ACCEPTANCE_RESULT.json` changes.
3. The 25 modules and `test_h_relabel` pass. No other module changes.
4. Every synthetic file says it is invented, and its script is committed.
5. The "no longer recomputed" list is complete per release.
6. No limit, window or tolerance moves.
7. `tests/data/ts_h_relabel/` is gone. The proof names, per removed test and case, the coverage lost and what still checks it, and gives the 11 sha256s for slice 10.
8. Slice 05's `proof/03-corrections.md` carries every correction of §5, its two audited proof files are unchanged, and `hyper_spec.py lint` of slice 05 exits 0. The CREST `SOURCES.md` and the link file are corrected in words only.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha. The sha256s of the 97 before any change. The hidden-97 run at the Start sha, in a throwaway clone through the host line: its module list against the 25.
- [ ] The synthetic files and their script. The `.numbers.json` files. The removals.
- [ ] The 25 modules, route by route. The counts.
- [ ] The relabelling examples out, `test_h_relabel` changed (§4).
- [ ] Slice 05's corrections file, the CREST `SOURCES.md` column, the link file's note (§5).
- [ ] Hide the files kept for 07 to 09 in a throwaway clone and run the suite: only the modules on slice 07 to 09's lists may fail.
- [ ] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** reuse an old file name for new contents.
- **DO NOT** list a file in `withdrawn.sha256` here.
- **DO NOT** loosen a limit, window or tolerance (R30).
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/`, an `ACCEPTANCE_RESULT.json` or an older mission.
- **DO NOT** make, edit or choose a geometry so that it shows a hydrogen swap.
- **DO NOT** edit slice 05's `proof/01-guard.md` or `proof/02-qa.md`, or derive a number of slice 05 again.

## Proof contract

- [ ] The hidden-97 run at the Start sha: command, exit, totals, and its module list against the 25.
- [ ] The account of the 97 files.
- [ ] The 25 modules: route, tests before and after.
- [ ] The "no longer recomputed" list, per release.
- [ ] The synthetic files: names, script, sha256s.
- [ ] Each count that moved, old and new, with its reason.
- [ ] The relabelling examples: the 11 files and their sha256s, the commit before their removal, `test_h_relabel` tests and cases before and after, and the coverage lost per case, with what still checks it.
- [ ] Slice 05's corrections file, with its lint exit; the `SOURCES.md` and link-file diffs.
- [ ] The hidden-file run. Both suites against slice 05. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- The resolve seat's measurement (mission SPEC, "What was measured"); v0.10.6 slice 10's SPEC; F6, F7, F17 in the mission SPEC.
- Slice 05's proof (`01-guard.md`, "R20") and audit (`02-qa.md`); TJ's Phase 3 answers of 2026-12-22 in the mission NOTES.

## Intent visual

N/A. Files and tests.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 05 (OPR.0.10.7.5), audited; TJ's promotion commit.
