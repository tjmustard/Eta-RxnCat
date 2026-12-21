---
id: OPR.0.10.7.9
slice: 09-cheong-e2e
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "The committed plans and fixtures for Cheong 2004 become ours (the three Tier 5 plans and the 14 files in tests/data/), so hiding Cheong 2004's files breaks no test."
depends_on: [OPR.0.10.7.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/**", "tests/data/**", "tests/fixtures/v0.10.7/**", "tests/unit/**/*.py"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Cheong 2004: Tier 5, its plans and the test inputs

`depends_on`: slice 08 (OPR.0.10.7.8), audited. Node: `eta_rxncat_species_runner`. No `src/` change. CPU for the suites; the by-hand modules as their own SPEC rows say.

## Intent

The committed plans and fixtures for Cheong 2004 become ours: the three Tier 5 plans and the 14 files in `tests/data/` (three CREST, 11 relabelling), replaced by slice 05's. After this slice, hiding Cheong 2004's files breaks no test.

### 1. Scope (measured, R28)

Of the 104 modules that fail without the 23 files, 23 are in `tests/e2e/`. This slice takes `test_e2e9_tier5_data` and any module slice 08 moved here with its reason. The proof maps every one of the 23 to slice 08 or 09, and none is left.

**The modules that read the 14 files in `tests/data/`** are a second list, outside the 104 (the hidden-23 run kept those files). Resolve's collection at 529e666 with the 23 and the 14 hidden shows one more import failure, `tests/unit/conformers/test_ts_frozen_drift.py`. Reading code adds `test_crest_wiring`, `test_h_relabel`, `test_loose_pucker_diagnostic` and the e2e `test_crest_stage`, which read them at run time. The builder hides the 14 at the Start sha, runs the suite, and takes every module that fails; a module that isn't on this list goes to the lead.

### 2. The plans (R31, F8)

- The committed plans take slice 05's rendered plans. **Compare by plan digest and stage keys against slice 05's `SHA256SUMS`, not by bytes** (F8): the rendered text may differ in layout.
- The plan digests and their stage keys move once. **All other plan pins stay**, and so do the frozen-atom lists of these plans.
- The fixtures come from TJ's promotion commit, not from a new run.

### 3. Tests

- Numbers measured on the old geometry (R30): listed with old value, new value and reason. **A limit, window or tolerance doesn't move;** if a test passes only with a looser one, stop.
- Printed energies come from the table of cited numbers that slice 07 made (R29).
- **The relabelling inputs:** each replacement shows the hydrogen swap that slice 05's record names. A test whose swap isn't shown by ours stops the slice; none is made by hand.

### 4. The modules GitHub never runs (R32)

Each by-hand module that this slice switches is run once, through the host line, with a result line each. Their candidates go to a scratch folder, never `tests/candidate_outputs/`. **A module that fails because of our structures stops the slice.** A module may be retired only by name, with a reason, and the lead's word.

**The list** (resolve, 12-21, as in slice 08): `test_crest_stage`, and the Tier 5 tests of `test_e2e9_five_tier`. Neither fails at import with the files hidden.

## Covers

US1, US3

## 1. The Confidence Mandate

**Score: 9/10.** The plans and fixtures exist from slice 05 and TJ's promotion; this slice points the tests at them. The scope is measured.

**Not known:** whether every by-hand module passes on our structures. It has a stop rule.

## Mini-requirements

1. With Cheong 2004's files hidden (its xyz files and the 14 in `tests/data/`), the suite passes.
2. Plan digests and stage keys equal slice 05's; other plan pins hold.
3. Every by-hand module switched here has a result line.
4. No limit, window or tolerance moved.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [ ] Plans; fixtures; modules; the digest and key comparison.
- [ ] The by-hand modules, one host-line job each.
- [ ] The hidden-file run in a throwaway clone.
- [ ] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** run a plan again to get a fixture; use the promoted one.
- **DO NOT** loosen a limit, window or tolerance, or skip a test to pass.
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/`, or a pin outside R31.

## Proof contract

- [ ] The hidden-14 run at the Start sha: command, exit, failing modules against the list above.
- [ ] The module map: each e2e module, its slice, tests before and after.
- [ ] Digests and stage keys, old, new and slice 05's.
- [ ] The R30 list.
- [ ] Each by-hand module: job line, exit, result.
- [ ] The hidden-file run. Both suites against the previous slice. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- Slice 05's records and `SHA256SUMS`; TJ's promotion commit; Cheong 2004, DOI `10.1021/ja0464746`.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 08 (OPR.0.10.7.8), audited.
