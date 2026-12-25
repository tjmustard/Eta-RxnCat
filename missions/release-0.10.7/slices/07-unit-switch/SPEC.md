---
id: OPR.0.10.7.7
slice: 07-unit-switch
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-24 against 021178b (replan in fix round 1: one src fix in pairing.py)"
created: "2026-12-21"
intent: "Every unit and integration test that reads one of the 23 old structures reads ours instead, so hiding the 23 files breaks no test outside tests/e2e/."
depends_on: [OPR.0.10.7.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/unit/**/*.py", "tests/integration/**/*.py", tests/conftest.py, tests/our_structures.py, "tests/unit/orchestrator/data/*.json", src/eta_rxncat/conformers/pairing.py, "tests/e2e/*.py", "tests/e2e/data/**", tests/fixtures/v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the unit and integration tests switch to our structures

`depends_on`: slice 06 (OPR.0.10.7.6), audited. Node: `eta_rxncat_species_runner`; the one `src/` change (§5) is in `eta_rxncat_conformers`. CPU only.

## Intent

Every unit and integration test that reads one of the 23 old structures reads ours instead. After this slice, hiding the 23 files breaks no test outside `tests/e2e/`.

**Replanned 2026-12-23, facts only** (mission T-19): this slice also removes one of the three old files that slice 06 kept as inputs (§4).

**Replanned 2026-12-24 in fix round 1** (mission T-21, lead's decision): this slice takes one `src/` fix, in `pairing.py`, because it can't pass without it (§5).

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

### 4. The kept run record leaves here (T-19)

Slice 06 removed 94 old files and kept three because tests still read them (slice 06's `proof/01-guard.md` §1, `02-guard.md`, `03-qa.md`). One is this slice's: **`tests/fixtures/v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json`**. The two `m1_relaxed` files are slice 08's.

- **Why here.** Its readers, from the hidden-kept run (`03-qa.md`, "Suites"; `02-guard.md`): `test_ts_fallback_seed_checks` (2, reads its species), `test_export` (a count of v0.7.0 run records) and `test_v070_stalls` (the same count). The first two are this slice's unit scope, and slice 06's proof already sends the file here.
- **What changes.** The file is removed (`git rm`). Its numbers file `v070_enum_ethyl_endo_xtb.runrecord.numbers.json` is already there from slice 06 (`numbers_of`, `original_sha256` `cfc1b9a6…`); the builder checks that its `original_sha256` equals the file's sha256 at the Start sha, and stops if not. The name and sha256 join the v0.7.0 entry of `REMOVED` in `tests/e2e/removed_originals.py`, so a returning copy is refused, and the docstring stops calling it kept. A pinned count of removed files that moves is listed (R30).
- **Its readers.** `test_ts_fallback_seed_checks` reads its species from our structures or from one of slice 06's synthetic old-format files (`tests/data/old_format/v0.7.0/`, invented coordinates), which it doesn't change. The count tests count what remains. **`test_v070_stalls` is an e2e module that this file forces to change**: the one exception to the Negative Space rule on e2e modules, listed in the proof.
- **Done-check.** The hidden-file run (§3) hides this file too, and none of its failures come from it. Of the hidden-kept measure at slice 06 (61 failed, 17 errors in 13 modules), the modules above go to 0; the other 10 read `m1_relaxed` and stay for slice 08.

### 5. One src fix: `moved_atom` of a round-off pair (T-21)

**The defect** (builder's job `s0107-07-pair`, both numpy forks). `pair_rmsd` in `src/eta_rxncat/conformers/pairing.py` ends with `moved = int(np.argmax(moves))` over the per-atom displacements. For an exact duplicate pair (RMSD about 6e-16 Å) every displacement is round-off, so `moved_atom` is the argmax of noise: atom 13 under numpy 2.4.6, atom 8 under 2.5.5. It lands in `ensemble.merges[].moved_atom`, so a run record isn't the same across the two locked forks. Our TS1a_n stub makes the openconf sampler return a member identical to the seed, which exposed it; Liu's structure never did. The refused-pair fit in the same file (`moved = int(np.argmax(moves))` after `_fit`) is the second site.

**The fix, at both sites:**
- `MOVED_ATOM_FLOOR_ANGSTROM = 1e-9`, a module constant.
- `moved_atom` is the **lowest index** whose displacement is within the floor of the largest: `min(i for i in range(n) if moves[i] >= moves.max() - floor)`.
- When every displacement is below the floor (an exact duplicate), that rule gives **atom 0**, the fixed value; no second branch is needed.
- `max_displacement` stays `moves.max()`, the value it reports today. Only the index changes, and only within the floor.
- Why 1e-9 Å: the round-off seen is about 6e-16 Å, six orders below it. The smallest distance eta acts on in deduplication is 0.125 Å (`rmsd_dedup_angstrom`, `pre_dedup_rmsd_angstrom`), eight orders above. Two displacements closer than 1e-9 Å are equal for anything eta reports.

**Unchanged elsewhere.** A pair whose largest displacement leads the next by more than the floor gets the same `moved_atom` as before. The proof shows it in two ways:
- Every committed record and snapshot that holds `moved_atom` passes its Start pins unchanged, on both forks (the Start suite's own pins).
- The proof counts the committed merges whose `max_displacement` is below the floor (the only ones the new rule can record as 0) and lists each with its record; a committed record whose `moved_atom` would change goes to the lead.

**If the two forks still differ** for the duplicate pair after the fix, in `rmsd` or `max_displacement` (noise in the value, not the index), stop and report: that fix isn't in this slice.

**Tests** (in `tests/unit/`): an exact duplicate pair gives the same `moved_atom` (0) under two different noise orderings; a pair with one clear largest displacement still names that atom; the same two for the refused-pair fit. **Mutation both ways:** putting back `argmax` fails the duplicate test, and a floor large enough to swallow a real displacement (or a constant 0) fails the clear-largest test.

**Other sites.** The builder lists every other `argmax`, `argmin` or sort over a displacement or an RMSD in `src/eta_rxncat/conformers/` that can see an exact tie, with a verdict each. A fix beyond the two sites above goes to the lead, not into this slice.

**Decision record.** None proposed: the floor is a tie-break inside ADR-0098's pair result, recorded here and in T-21. If the site list finds more ties, the lead decides whether a record is needed.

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
6. The kept run record is removed, listed in `REMOVED`, and refused if it returns; its numbers file's `original_sha256` matches; with it hidden, none of its readers fails.
7. `moved_atom` is the same on both numpy forks for an exact duplicate pair, at both sites; every pair clear of the floor keeps its `moved_atom`; the tests catch both mutations.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [x] The helper; the constant; the 81 modules; the yaml; the table of cited numbers.
- [x] The hidden-file run in a throwaway clone, through the host line.
- [x] The three never-run modules, one host-line job each, candidates to a scratch folder.
- [x] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [x] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** loosen a limit, window or tolerance, or skip a test to pass.
- **DO NOT** change an e2e module beyond what a shared helper forces, or what removing the kept run record forces (`test_v070_stalls`, Intent §4); list any such change.
- **DO NOT** remove `m1_relaxed.{xtb,uma}.json` (slice 08).
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/` beyond the one fix in `pairing.py` (§5, T-21): no other file in `src/`, and no other behaviour in that one.

## Proof contract

- [x] The 81 modules: tests before and after.
- [x] The R30 list: value, old, new, reason.
- [x] The hidden-23 run at the Start sha: its module list against the 81.
- [x] The hidden-file run: command, exit, the failing modules (e2e only).
- [x] The three never-run modules: job line, exit, result.
- [x] The kept run record: sha256 at the Start sha against its numbers file, the `REMOVED` entry, a returning-copy refusal, and its readers before and after.
- [x] Both suites against slice 06. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.
- [x] The `pairing.py` fix: the diff, the floor and its reason, the fork run of the duplicate pair before and after, the tests and both mutations, the committed merges below the floor, and the list of other sites with a verdict each.
- [x] From fix round 1 on, the no-extras suite on numpy 2.5.5 is part of the close-out, beside the two suites above.
- [ ] Ledger: `hypergraph_updater.py` once after the fix (it reaches `eta_rxncat_conformers`), then `apply-review` at audit.

## Source material

- The measured list (mission SPEC, "What was measured"); slice 06's proof and audit (the three kept inputs, the hidden-kept run); slice 04's records; Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 06 (OPR.0.10.7.6), audited.
