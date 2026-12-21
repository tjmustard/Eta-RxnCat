---
id: OPR.0.10.7.7
slice: 07-unit-switch
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "Every unit and integration test that reads one of the 23 old structures reads ours instead, so hiding the 23 files breaks no test outside tests/e2e/."
depends_on: [OPR.0.10.7.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/unit/**/*.py", "tests/integration/**/*.py", tests/conftest.py, "tests/e2e/*.py", "tests/e2e/data/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the unit and integration tests switch to our structures

`depends_on`: slice 06 (OPR.0.10.7.6), audited. Node: `eta_rxncat_species_runner`. No `src/` change. CPU only.

## Intent

Every unit and integration test that reads one of the 23 old structures reads ours instead. After this slice, hiding the 23 files breaks no test outside `tests/e2e/`.

### 1. What was measured (resolve, 12-15; R27)

On a clone at 2d4e405 without the 23 files: 290 failed and 129 errors in **104 modules, 81 of them outside `tests/e2e/`**. **75 modules fail at collection:** they read a structure at import (for example `test_barrier.py` line 187 reads `e2e5/xyz/1_cyclopentadiene.xyz` with its own `read_xyz`). Only 2 of the 104 name the folder in their code, so a search for the path misses almost all of them. **The measured list is the scope.** The 23 files are still tracked at 529e666; the builder runs the hidden-23 measurement again at the Start sha, and a module that joins or leaves the 81 goes to the lead.

**Three modules outside `tests/e2e/` that GitHub never runs** read our kind of structure (resolve, 12-21, collection at 529e666 and a reading of their code): `tests/integration/test_seams_selectivity_gfn2.py`, `tests/integration/test_seams_ts_gfn2.py`, `tests/unit/optimize/test_geometric_worker_gfn2.py`. None fails at import with the files hidden, so the measured run can't see them. They switch here and run once by hand (R32), as slices 08 and 09 do for theirs.

### 2. How

- **One shared helper.** A module that needs "a molecule" at import reads it through one function in the test tree, which names our file by role (`TS1a_n`, `cyclopentadiene`, …). Each switched module calls it. The 383 functions that lead back to the `TS1a_n.xyz` constant change by changing that constant's target.
- **`m1_ts1a_n_to_ts1b_n.yaml`:** the template, fragment and reference names change to ours.
- **Numbers measured on the old geometry (R30):** each pinned value that moves is listed with old value, new value and reason, and measured again. **A limit, window or tolerance doesn't move.** If a test passes only with a looser one, stop.
- **Printed energies (R29):** a test that read a paper's energy from an xyz comment line reads it from a table of cited numbers with the DOI. Our files carry no paper value.

### 3. When it's done

Hide the 23 files in a throwaway clone and run the suite: **no module outside `tests/e2e/` fails.** The e2e modules are slices 08 and 09.

## Covers

US1, US3

## 1. The Confidence Mandate

**Score: 9/10.** The scope is measured by module. The change per module is mechanical: a path, through one helper.

**Not known:** for the 75 modules that fail at import, how many tests hold a number measured on the old geometry. R30's stop rule covers it, and the proof's list shows it.

## Mini-requirements

1. The 81 modules pass on our structures; no module outside the list changes.
2. With the 23 hidden, no module outside `tests/e2e/` fails.
3. Every moved number listed; no limit, window or tolerance moved.
4. Plan pins outside R31 hold.
5. The three never-run modules each have a result line; one that fails because of our structures stops the slice.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [ ] The helper; the constant; the 81 modules; the yaml; the table of cited numbers.
- [ ] The hidden-file run in a throwaway clone, through the host line.
- [ ] The three never-run modules, one host-line job each, candidates to a scratch folder.
- [ ] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** loosen a limit, window or tolerance, or skip a test to pass.
- **DO NOT** change an e2e module beyond what a shared helper forces; list any such change.
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/`.

## Proof contract

- [ ] The 81 modules: tests before and after.
- [ ] The R30 list: value, old, new, reason.
- [ ] The hidden-23 run at the Start sha: its module list against the 81.
- [ ] The hidden-file run: command, exit, the failing modules (e2e only).
- [ ] The three never-run modules: job line, exit, result.
- [ ] Both suites against slice 06. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- The measured list (mission SPEC, "What was measured"); slice 04's records; Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 06 (OPR.0.10.7.6), audited.
