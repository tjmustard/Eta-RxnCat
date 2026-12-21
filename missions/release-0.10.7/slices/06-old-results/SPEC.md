---
id: OPR.0.10.7.6
slice: 06-old-results
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "The 97 fixtures of v0.3.0 to v0.9.0 stop holding geometry from Liu 2013 or Cheong 2004 while what they proved stays readable as numbers, and every test that read one still checks what it checked or the proof names what it no longer recomputes."
depends_on: [OPR.0.10.7.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/fixtures/v0.3.0/**", "tests/fixtures/v0.4.0/**", "tests/fixtures/v0.5.0/**", "tests/fixtures/v0.6.0/**", "tests/fixtures/v0.7.0/**", "tests/fixtures/v0.8.0/**", "tests/fixtures/v0.9.0/**", "tests/data/**", "tests/e2e/*.py", "tests/unit/**/*.py"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: old results, v0.3.0 to v0.9.0

`depends_on`: slice 05 (OPR.0.10.7.5), audited, and TJ's promotion commit of v0.10.7's fixtures. Node: `eta_rxncat_species_runner`. No `src/` change. CPU only.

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

## Covers

US1, US3, US7, US8

## 1. The Confidence Mandate

**Score: 9/10.** The scope is measured, not estimated: 25 modules by name. The route per module is a reading of each, and each route has a precedent (Paton in v0.10.6 slice 10, NHC's synthetic inputs).

**Not known:** how many of the 120 failures are on values that become "compared, not recomputed". The list in the proof is what makes that visible.

## Mini-requirements

1. All 97 files are accounted for: gone, `.numbers.json`, or kept for 07 to 09 with the slice named.
2. No `ACCEPTANCE_RESULT.json` changes.
3. The 25 modules pass. No other module changes.
4. Every synthetic file says it is invented, and its script is committed.
5. The "no longer recomputed" list is complete per release.
6. No limit, window or tolerance moves.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha. The sha256s of the 97 before any change. The hidden-97 run at the Start sha, in a throwaway clone through the host line: its module list against the 25.
- [ ] The synthetic files and their script. The `.numbers.json` files. The removals.
- [ ] The 25 modules, route by route. The counts.
- [ ] Hide the files kept for 07 to 09 in a throwaway clone and run the suite: only the modules on slice 07 to 09's lists may fail.
- [ ] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** reuse an old file name for new contents.
- **DO NOT** list a file in `withdrawn.sha256` here.
- **DO NOT** loosen a limit, window or tolerance (R30).
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/`, an `ACCEPTANCE_RESULT.json` or an older mission.

## Proof contract

- [ ] The hidden-97 run at the Start sha: command, exit, totals, and its module list against the 25.
- [ ] The account of the 97 files.
- [ ] The 25 modules: route, tests before and after.
- [ ] The "no longer recomputed" list, per release.
- [ ] The synthetic files: names, script, sha256s.
- [ ] Each count that moved, old and new, with its reason.
- [ ] The hidden-file run. Both suites against slice 05. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- The resolve seat's measurement (mission SPEC, "What was measured"); v0.10.6 slice 10's SPEC; F6, F7, F17 in the mission SPEC.

## Intent visual

N/A. Files and tests.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 05 (OPR.0.10.7.5), audited; TJ's promotion commit.
