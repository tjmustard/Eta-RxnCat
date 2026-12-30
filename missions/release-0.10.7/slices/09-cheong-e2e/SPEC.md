---
id: OPR.0.10.7.9
slice: 09-cheong-e2e
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-23 against 919f65e (facts-only replan after slices 05 and 06)"
created: "2026-12-21"
intent: "The committed plans and fixtures for Cheong 2004 become ours (the three Tier 5 plans and their fixtures), so hiding Cheong 2004's files breaks no test."
depends_on: [OPR.0.10.7.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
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

The committed plans and fixtures for Cheong 2004 become ours: the three Tier 5 plans and their fixtures, from slice 05's runs and TJ's promotion. After this slice, hiding Cheong 2004's files breaks no test.

**Replanned 2026-12-23, facts only** (mission T-18). Since this slice was compiled, three facts have changed:
- slice 05 replaced the three CREST inputs in `tests/data/crest/`;
- slice 06 removes the 11 relabelling examples (TJ's D2 answer "a");
- TJ dropped O_13 (2026-12-21), so `TS_dma_O` is gone from the Tier 5 plans.

TJ confirmed all 11 gated TSs on 2026-12-22, and the promotion commit lands before slice 06 is built.

### 1. Scope (measured, R28)

Of the 104 modules that fail without the 23 files, 23 are in `tests/e2e/`. This slice takes `test_e2e9_tier5_data` and any module slice 08 moved here with its reason. The proof maps every one of the 23 to slice 08 or 09, and none is left.

**The 14 files in `tests/data/` that came from Cheong's TSs aren't this slice's work any more.** The three CREST inputs have been ours since slice 05. The 11 relabelling examples leave in slice 06, which changes `test_h_relabel`. This slice only checks by sha256 that none of the 14 old files is in the tree at its Start sha. If one is, stop and tell the lead.

### 1a. `TS_dma_O` and the two UMA rows (T-10)

O_13 was the only template of `TS_dma_O`, so slice 05 removed that node from the three Tier 5 plans. In the promoted UMA runs, `dma_O13_ts_gate` and `dma_gap_negative` read **fail** (`no_node:TS_dma_O`). That was ruled in advance in slice 05 as not a stop, and TJ said on 2026-12-22: "DMA test without gate: FINE".
- A test that expects those two rows to pass, or that reads `TS_dma_O` or O_13, takes the recorded outcome or goes, by name, with that reason. Each such test is on the R30 list.
- This isn't a lost pass. No window moves, and no other row is treated this way.

### 2. The plans (R31, F8)

- The committed plans take slice 05's rendered plans. **Compare by plan digest and stage keys against slice 05's `SHA256SUMS`, not by bytes** (F8): the rendered text may differ in layout.
- The plan digests and their stage keys move once. **All other plan pins stay**, and so do the frozen-atom lists of these plans.
- The fixtures come from TJ's promotion commit, not from a new run.

### 3. Tests

- Numbers measured on the old geometry (R30): listed with old value, new value and reason. **A limit, window or tolerance doesn't move;** if a test passes only with a looser one, stop.
- Printed energies come from the table of cited numbers that slice 07 made (R29).
- **The relabelling examples** aren't replaced here: slice 06 removes them and names the coverage lost. None is made by hand.

### 4. The modules GitHub never runs (R32)

Each by-hand module that this slice switches is run once, through the host line, with a result line each. Their candidates go to a scratch folder, never `tests/candidate_outputs/`. **A module that fails because of our structures stops the slice.** A module may be retired only by name, with a reason, and the lead's word.

**The list** (resolve, 12-21, as in slice 08): `test_crest_stage`, and the Tier 5 tests of `test_e2e9_five_tier`. Neither fails at import with the files hidden.

## Covers

US1, US3

## 1. The Confidence Mandate

**Score: 9/10.** The plans and fixtures exist from slice 05 and TJ's promotion; this slice points the tests at them. The scope is measured.

**Not known:** whether every by-hand module passes on our structures. It has a stop rule.

## Mini-requirements

1. With Cheong 2004's xyz files hidden, the suite passes. None of the 14 old `tests/data/` files is in the tree, by sha256.
2. Plan digests and stage keys equal slice 05's; other plan pins hold.
3. Every by-hand module switched here has a result line.
4. No limit, window or tolerance moved.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha.
- [x] Plans; fixtures; modules; the digest and key comparison.
- [x] The by-hand modules, one host-line job each.
- [x] The hidden-file run in a throwaway clone.
- [x] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [x] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** run a plan again to get a fixture; use the promoted one.
- **DO NOT** loosen a limit, window or tolerance, or skip a test to pass.
- **DO NOT** print a coordinate, or read `tests/candidate_outputs/`.
- **DO NOT** change `src/`, or a pin outside R31.

## Proof contract

- [x] The sha256 check of the 14 old `tests/data/` files at the Start sha: none present.
- [x] Each test changed or removed for `TS_dma_O` (§1a), by name, with its old and new outcome.
- [x] The module map: each e2e module, its slice, tests before and after.
- [x] Digests and stage keys, old, new and slice 05's.
- [x] The R30 list.
- [x] Each by-hand module: job line, exit, result.
- [x] The hidden-file run. Both suites against the previous slice. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- Slice 05's records and `SHA256SUMS`; TJ's promotion commit; Cheong 2004, DOI `10.1021/ja0464746`.
- Slice 05's proof (the two pre-ruled rows) and slice 06's SPEC §4; TJ's answers of 2026-12-21 and 2026-12-22 in the mission NOTES.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 08 (OPR.0.10.7.8), audited.
