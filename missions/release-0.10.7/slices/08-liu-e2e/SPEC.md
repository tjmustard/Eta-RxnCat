---
id: OPR.0.10.7.8
slice: 08-liu-e2e
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-23 against 919f65e (facts-only replan after slices 05 and 06)"
created: "2026-12-21"
intent: "The committed plans and fixtures for Liu 2013 become ours (the e2e5 inputs, the 14 Tier 1 to 4 plans and v0.10.7's Tier 1 to 4 fixtures), so hiding Liu 2013's files breaks no test."
depends_on: [OPR.0.10.7.7]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/**", "tests/fixtures/v0.10.7/**", "tests/unit/**/*.py"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Liu 2013: the e2e modules, plans and Tiers 1 to 4

`depends_on`: slice 07 (OPR.0.10.7.7), audited. Node: `eta_rxncat_species_runner`. No `src/` change. CPU for the suites; the by-hand modules as their own SPEC rows say.

## Intent

The committed plans and fixtures for Liu 2013 become ours: the `e2e5` inputs, the 14 Tier 1 to 4 plans in `e2e8` and `e2e9`, and v0.10.7's fixtures for Tiers 1 to 4. After this slice, hiding Liu 2013's files breaks no test.

**Replanned 2026-12-23, facts only** (mission T-18). TJ confirmed all 11 gated TSs on 2026-12-22, and the promotion commit lands before slice 06 is built.

**Dimethyltetrazine and TS3a** (TJ, 2026-12-22; slice 04's records):
- Our dimethyltetrazine doesn't count: UMA's lowest mode is -31.8 cm-1, a methyl twist, past eta's -20 cut-off. TJ accepted it as a flagged exception, and it is the `e2e5` input that this slice gives the tetrazine pair. eta gives our TS3a (found, -461.1 cm-1) no barrier, because that reactant has no free energy.
- So in `test_t3_tetrazine` on UMA, two gated results can't pass on our structures: the TS3a ΔG‡ window [10.0, 24.0], and the ordering ΔG‡(TS4a) < ΔG‡(TS3a). Both need a TS3a barrier.
- TS4a's own window [0.7, 14.7] holds on slice 04's number: 11.55 kcal/mol (it was 14.60).
- The other TS3a checks (convergence, mode count, identity) aren't affected by this.
- **The stop rule of §4 stands:** a by-hand module that fails because of our structures stops the slice. These two rows are known in advance, so the lead rules on them before this slice is built. Without a ruling, the builder stops at them and reports. A test run by default that pins a TS3a barrier, or the ordering, is treated the same way.

### 1. Scope (measured, R28)

Of the 104 modules that fail without the 23 files, 23 are in `tests/e2e/`. This slice takes 22 of them; slice 09 takes `test_e2e9_tier5_data`. A module that turns out to need Tier 5 data moves to 09, with the reason. The proof maps every one of the 23 to slice 08 or 09, and none is left. The builder runs the hidden-23 measurement again at the Start sha.

The 22: `test_acceptance_record_v050`, `_v060`, `_v080`, `_v090`, `_v0100`; `test_m1_acceptance`, `test_m1_graft`; `test_plans`, `test_plans_e2e8`; `test_t3_gated_on`, `test_t3_helpers`, `test_t3_inputs`; `test_t4_flexible_helpers`, `test_t4_helpers`, `test_t4_inputs`, `test_t4_mapped_helpers`; `test_v070_inputs`, `test_v070_samples`, `test_v070_stalls`; `test_v080_dft`, `test_v080_tier4_helpers`, `test_v080_tier4_hf13`.

### 2. The plans (R31, F8)

- The committed plans take slice 05's rendered plans. **Compare by plan digest and stage keys against slice 05's `SHA256SUMS`, not by bytes** (F8): the rendered text may differ in layout.
- The plan digests and their stage keys move once. **All other plan pins stay**, and so do the frozen-atom lists of these plans.
- The fixtures come from TJ's promotion commit, not from a new run.

### 3. Tests

- Numbers measured on the old geometry (R30): listed with old value, new value and reason. **A limit, window or tolerance doesn't move;** if a test passes only with a looser one, stop.
- Printed energies come from the table of cited numbers that slice 07 made (R29).


### 4. The modules GitHub never runs (R32)

Each by-hand module that this slice switches is run once, through the host line, with a result line each. Their candidates go to a scratch folder, never `tests/candidate_outputs/`. **A module that fails because of our structures stops the slice.** A module may be retired only by name, with a reason, and the lead's word.

**The list** (resolve, 12-21: collection at 529e666 finds 40 modules whose every test the default `-m` deselects; reading their code, these name a Liu input, directly or through a helper in `tests/e2e/`). None fails at import with the files hidden, so only this list finds them:
- `test_accept_v030`, `_v040`, `_v050`, `_v060`; `test_review_v070`;
- `test_e2e5_smiles_candidate`, `test_e2e5_tier1_dimethoxybutadiene`, `test_e2e5_tier2_cp_cyclopropene`; `test_hf1_butane`, `test_hf2_diels_alder`;
- `test_m1_relax`; `test_t3_cross_check`, `test_t3_diels_alder`, `test_t3_reproducibility`, `test_t3_tetrazine`;
- `test_t4_flexible`, `test_t4_mapped`, `test_t4_reproducibility`, `test_t4_unmapped`; `test_v070_enumeration`, `test_v070_fallback`, `test_v080_tier4`;
- the Tier 1 to 4 tests of `test_e2e9_five_tier` (its Tier 5 tests are slice 09's);
- the marked tests of `test_t3_inputs` (6), `test_v080_dft` (3) and `test_v080_tier4_hf13` (13), which the default run deselects.

The match is by name and is an upper bound: `test_hf1_butane` and `test_hf2_diels_alder` match only through shared helpers. A module the builder finds doesn't read a Liu input is listed with the line that shows it, and isn't run. The Draft PRD counted 22 such modules over the whole mission, by reading code. The collection finds 27: the 22 whole modules here, `test_e2e9_five_tier` (shared with 09), slice 07's three, and `test_crest_stage` (09).

## Covers

US1, US3

## 1. The Confidence Mandate

**Score: 9/10.** The plans and fixtures exist from slice 05 and TJ's promotion; this slice points the tests at them. The scope is measured.

**Not known:** whether every by-hand module passes on our structures. It has a stop rule.

## Mini-requirements

1. With Liu 2013's files hidden, the suite passes.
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

- [ ] The hidden-23 run at the Start sha: its e2e module list against the 23.
- [ ] The module map: each e2e module, its slice, tests before and after.
- [ ] Digests and stage keys, old, new and slice 05's.
- [ ] The R30 list.
- [ ] Each by-hand module: job line, exit, result.
- [ ] The hidden-file run. Both suites against the previous slice. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- Slice 05's records and `SHA256SUMS`; TJ's promotion commit; Liu 2013, DOI `10.1021/ja408437u`.
- Slice 04's records of dimethyltetrazine, TS3a and TS4a (`docs/prd/v0.10.7/structures/`); TJ's decision of 2026-12-22 in the mission NOTES.

## Intent visual

N/A.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 07 (OPR.0.10.7.7), audited.
