---
id: OPR.0.10.7.5
slice: 05-plans-runs-page
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "The 17 run plans get our structures, 15 of them run, and TJ sees one page with every transition state, its mode and every changed result, while no committed plan or fixture is replaced."
depends_on: [OPR.0.10.7.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/*.py", "tests/unit/**/*.py", "docs/prd/v0.10.7/**", "tests/candidate_outputs/v0.10.7/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the new plans, their runs and TJ's page

`depends_on`: slice 04 (OPR.0.10.7.4), audited. Node: `eta_rxncat_species_runner`. No `src/` change. GPU: UMA, GFN2 and CREST. Not pushed before TJ's answer.

## Intent

The 17 run plans get our structures, 15 of them run, and TJ sees one page: every transition state with its mode, and every result that changed. Nothing here replaces a committed plan or fixture. It produces candidates.

### 1. The plans (R19, F1)

| Plans | Where | Run? |
|---|---|---|
| Tiers 1 to 5 on GFN2 and UMA | 4 in `e2e8`, 10 in `e2e9` | **Yes, 14** |
| Tier 5 with CREST | `e2e9/t5.crest.uma` | **Yes, 1** |
| `t3_ts1a_n_dft`, `hf13_ts1b_x_graft` | `e2e8` | Rendered and bound, not run |

- Render them with the existing generators (`five_tier.py`, `plans.py`) from the files of slice 04's run folder, matched by sha256. The committed plans aren't touched.
- **TS1b_n starts from our graft** in `t3.gfn2`, `t3.uma` and both `t4_mapped_selectivity_pruned` plans, on the plan's own engine. TS1b_x's start is grafted at run time, from our TS1a_x and our cyclobutene.
- **Before any plan runs, scan all 17** with the private scans. A plan that holds a structure made from one of the 23 files is never rendered or run.
- If a TS was dropped or not found in slice 04, the plans follow its rule there: O_Anti_10 and O_Syn_11 keep our relaxed start, and N_14's node disappears.
- **Nothing else in a plan changes,** except the next point: windows, levels, options, forming bonds and held atoms are compared field by field with today's plans, and the frozen-atom lists are equal.
- **The proton moves.** The proline rows of the three Tier 5 plans declare `allowed_h_moves`: N_Anti_12 `[4, 3, 11]`, O_Anti_10 `[18, 20, 17]`, O_Syn_11 `[20, 19, 17]`. These plans have no candidate, so they run without `seed_checks`, and the moves bind because their atoms are already active (read in the code).

### 2. The 2.2 Å limit

eta has no plan field for it. The record script measures, for each proline member, which atom holds the acid proton and how far the other is. **A member over 2.2 Å doesn't count, whatever eta's gate says**, and the row reads as refused with that reason. A unit test covers 2.1 Å (counts), 2.3 Å (refused) and a moved proton (counts, and is named).

**The declaration loosens an identity rule.** The record and TJ's page name every row that passes only because of it. eta's verdict lists the moved proton (`h_move`).

### 3. The replacements for the test inputs (R20)

The 14 files in `tests/data/` that come from Cheong's TSs get replacements made from ours: three for CREST, 11 for relabelling. One needs a CREST run.
- The relabelling files are there because they show particular hydrogen swaps. Take them from the members of this slice's runs and list which swap each one shows.
- **If ours don't show a swap that a test needs, stop,** and list the tests that would lose their example. Don't make a swap by hand.

### 4. What stops the slice (F5)

| A row that | Then |
|---|---|
| is gated and goes from pass to fail | **Stop.** No window moves |
| changes in any other way: not computable to a value, a value to not computable, reported numbers, a row that disappears with N_14 | On TJ's page, with old and new |

A wiring row that could not be computed before and now **fails** isn't a pass that was lost, so it doesn't stop the slice. Example: Tier 5 expects `O_Anti_10` as the rate-determining TS, and a run that finds O_Syn_11 first would fail there. Such a row (lead, 2026-12-21):
- goes on TJ's page under "Changed results", with old "not computable", new "fail" and the paper's number, marked **new fail**;
- is listed in the builder's hand-back to the lead **before** the advisor builds the page. The lead decides whether the page goes out or the run is looked at first;
- moves no window, and nothing is rerun for a better result (SR-8).

### 5. The page for TJ

One page, built by the advisor seat from what this slice hands over. One question row per decision:

| Part | Content |
|---|---|
| Transition states | One line each, with the structure, its mode, and old and new energy: up to 10 on UMA, and the Tier 3 and 4 ones that GFN2 also finds. **Confirm or reject** |
| Both grafts for TS1b_n | With the check that the search from the graft and the search from our own start reach the same saddle. If not, both are shown |
| Molecules | 11 on one sheet |
| Changed results | Old number, new number, the paper's number |
| Marked | More than 0.1 kcal/mol from the old energy; rows that pass only by the proton rule; results that were reflected |

The page says that our structures are numerically the same as eta's old results and that only their origin differs, and that `N_14` is our own rotamer.

**If TJ rejects a TS,** that is a miss under slice 04's rule. A small new slice runs only that TS and the plans that contain it, after slice 06 is audited (F9). TS1a_n also feeds both grafts of TS1b_n, TS1a_x feeds TS1b_x, and TS3a feeds TS4a's by-hand start.

**Only TJ promotes.** The operator copies the confirmed structures to `tests/fixtures/v0.10.7/structures/` and the runs to `tests/fixtures/v0.10.7/`. **That commit isn't pushed alone** (F7): new `plan.json`, `run_data.json`, `scheduler_run.json` and `summary.json` files change the counts in `test_dump_stability.py`, and the next slice updates them.

## Covers

US2, US3

## 1. The Confidence Mandate

**Score: 9/10.** For the build: the runs repeat what v0.10.0 ran, on plans that differ only in their structures and the proton rule. They took 16.4 minutes then, and CREST 5.8.

**Not known:** whether our relabelling examples show every swap, and whether a gated row changes. Both have a stop rule.

## Mini-requirements

1. 17 plans bind, 15 run. No scan hit in any plan or result.
2. Each plan's structures have the sha256s of slice 04's records.
3. The field-by-field comparison shows only structures, the proton moves and a dropped N_14.
4. No gated row goes from pass to fail, or the slice stopped.
5. The table of changed rows is complete: built from both `assertions.json` files, and no row is missing from it.
6. The proton limit is checked and tested.
7. Candidates are committed alone, and no seat read them afterwards.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha; match slice 04's sha256s.
- [ ] The record script with the proton check, and its test. Both suites. Commit (C1).
- [ ] Render, compare, bind and scan the 17 plans.
- [ ] The runs through the host line (SR-2), fresh store, in scratch. One job per tier and engine.
- [ ] The 14 replacements.
- [ ] Scans on every result. The table of changed rows. The page's inputs.
- [ ] Candidates, alone, in `tests/candidate_outputs/v0.10.7/`. Keep the same bytes in the run folder, with `SHA256SUMS`: slices 08 and 09 compare against them.
- [ ] The gates below. Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** render or run a plan that holds a structure made from one of the 23 files.
- **DO NOT** change a committed plan, fixture, pin, window, limit or `src/`.
- **DO NOT** run again for a better result (SR-8).
- **DO NOT** promote, or write TJ's answer.
- **DO NOT** print or log a coordinate. Don't read `tests/candidate_outputs/`.
- **DO NOT** write that our structures differ from eta's old results.

## Proof contract

- [ ] The 17 digests, old and new, and the field comparison.
- [ ] Each `job run` line with its exit, wall and peak RSS.
- [ ] The table of changed rows, and the sentence that no gated row went from pass to fail.
- [ ] Every proline member: who holds the proton, both distances, counted or refused.
- [ ] The 14 replacements, with the swap each shows and the tests that use it.
- [ ] The scans: fingerprint counts, files scanned, 0 hits.
- [ ] The candidates commit: names, count, sha256s equal to the run folder's.
- [ ] Both suites against slice 04. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- `tests/e2e/five_tier.py`, `tests/e2e/plans.py`, `tests/e2e/data/e2e8/SOURCES.md`, `tests/e2e/data/e2e9/SOURCES.md` (their numbers only).
- ADR-0027, ADR-0047, the ADR on structures of our own.
- Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`; Grimme 2012, DOI `10.1002/chem.201200497`.

## Intent visual

N/A. The page is the visual.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 04 (OPR.0.10.7.4), audited.
