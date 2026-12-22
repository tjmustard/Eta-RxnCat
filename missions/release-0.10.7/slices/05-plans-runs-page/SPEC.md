---
id: OPR.0.10.7.5
slice: 05-plans-runs-page
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-22 against d0fbb13 (replan after slice 04's results)"
created: "2026-12-21"
intent: "The 17 run plans get our structures, 15 of them run, and TJ sees one page with every transition state, its mode and every changed result, while no committed plan or fixture is replaced."
depends_on: [OPR.0.10.7.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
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

**Replanned 2026-12-22** after slice 04's results and TJ's decisions of 2026-12-21 and 2026-12-22 (mission T-9 to T-14). The changes are in §1 "What slice 04 found", §4, §5, §6, §7, the mini-requirements, the constraints and the proof contract.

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
- **Nothing else in a plan changes,** except the proton moves below and the removed `TS_dma_O` node (next part): windows, levels, options, forming bonds and held atoms are compared field by field with today's plans, and the frozen-atom lists are equal.
- **The proton moves.** The proline rows of the three Tier 5 plans declare `allowed_h_moves`: N_Anti_12 `[4, 3, 11]`, O_Anti_10 `[18, 20, 17]`, O_Syn_11 `[20, 19, 17]`. These plans have no candidate, so they run without `seed_checks`, and the moves bind because their atoms are already active (read in the code).

#### What slice 04 found, and what the plans take (T-10 to T-12)

The 17 plans hold 10 TS templates: TS1a_n, TS1a_x, TS1b_n and TS1b_x in Tiers 3 and 4, and the six proline and dimethylamine TSs in Tier 5. Slice 04 found 9 of them; O_13 is dropped.

- **Every template is our chosen result** (`result.xyz`), matched by sha256 with slice 04's record. That includes O_Syn_11, found on its second try, and O_Anti_10, whose saddle was recovered from a second try that stalled twice. TJ counted that saddle on 2026-12-22. No plan takes a relaxed start in place of a TS. N_14 was found, so its node stays.
- **O_13 is dropped** (TJ, 2026-12-21: "It likely needs DFT level of theory to capture this TS."). It is the only template of node `TS_dma_O` in `t5.gfn2`, `t5.uma` and `t5.crest.uma`, so that node is removed from those three plans. Two places name the node (read at d0fbb13): its graph node and its `ts` entry. Nothing else in the plans names it.
  - The three plans still run, so the counts stay: 17 plans bind, 15 run.
  - No O_13 search runs, inside a plan or outside one.
  - If a plan doesn't bind without the node, stop and tell the lead. Don't edit `five_tier.py` or a row.
- **Three rows read `TS_dma_O`,** and they lose their value through TJ's decision, not through a run:
  - `dma_O13_ts_gate` and `dma_gap_negative` are gated on UMA;
  - `dma_gap_literature` is a report row.
  - eta's evaluator reads the missing node as `no_node:TS_dma_O`. On GFN2 the three rows are not computable. On UMA (`t5.uma`, `t5.crest.uma`) the two gated rows read **fail**.
  - Those UMA fails are ruled here in advance: they don't stop the slice (§4). They go on TJ's page under "Decided and flagged" with their old outcome, not as a lost pass. `spectator_rings_intact` reads one TS node fewer and is judged like any other row.
- **TS3a and TS4a are in none of the 17 plans,** and neither are dimethyltetrazine and bis_cf3_tetrazine. The `e2e5` inputs that use them belong to slice 08. So TS3a's flagged status changes no plan; it reaches only TJ's page (§5).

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
| is gated and goes from pass to fail | **Stop.** No window moves. The one exception is the two `TS_dma_O` rows on UMA, which fail because O_13 was dropped (§1): they go on TJ's page |
| changes in any other way: not computable to a value, a value to not computable, reported numbers, a report row that loses `TS_dma_O` | On TJ's page, with old and new |

A wiring row that could not be computed before and now **fails** isn't a pass that was lost, so it doesn't stop the slice. Example: Tier 5 expects `O_Anti_10` as the rate-determining TS, and a run that finds O_Syn_11 first would fail there. Such a row (lead, 2026-12-21):
- goes on TJ's page under "Changed results", with old "not computable", new "fail" and the paper's number, marked **new fail**;
- is listed in the builder's hand-back to the lead **before** the advisor builds the page. The lead decides whether the page goes out or the run is looked at first;
- moves no window, and nothing is rerun for a better result (SR-8).

### 5. The page for TJ

One page, built by the advisor seat from what this slice hands over. One question row per decision:

| Part | Content |
|---|---|
| Transition states | One line each, with the structure, its mode, and old and new energy. That is up to 9 on UMA (the plans' 10 without O_13), the Tier 3 and 4 ones that GFN2 also finds, and TS3a and TS4a from slice 04's records, which no plan runs. O_Anti_10's line says "recovered". **Confirm or reject** |
| Both grafts for TS1b_n | With the check that the search from the graft and the search from our own start reach the same saddle. If not, both are shown |
| Molecules | 11 on one sheet |
| Changed results | Old number, new number, the paper's number |
| Marked | More than 0.1 kcal/mol from the old energy, including slice 04's three; rows that pass only by the proton rule; results that were reflected |
| Decided and flagged | One line each, with TJ's decision and its date (T-10, T-11):<br>- **dimethyltetrazine** doesn't count: UMA's lowest mode is -31.8 cm-1, 92% hydrogen motion (a methyl twist), and eta's cut-off is -20. TJ accepted it as a flagged exception (2026-12-22).<br>- **TS3a** was found (-461.1 cm-1) with that reactant, so eta gives it no barrier, and the page shows none.<br>- **bis_cf3_tetrazine** counts at -19.1 cm-1, close to the cut-off.<br>- **O_13** is dropped (2026-12-21): it wasn't found from our own starts in two tries. TJ: "It likely needs DFT level of theory to capture this TS." The line names the two UMA-gated rows and the report row that it takes with it, each with its old outcome.<br>- **O_Anti_10** is counted (2026-12-22): its saddle was recovered from a try that stalled twice. -343.5 cm-1, ΔG‡ 29.14 kcal/mol at 1 M (Grimme 2012).<br>- **O_Anti_10 and O_Syn_11** were both found, though the recipe expected no TS |

**What the page says about the old results** (T-9). Our structures come from eta's own method: the same engine, levels and settings as the old results. Only their origin is new. The page doesn't say that they're numerically the same.
- Slice 04's records compare 7 TSs with the old stored energies. TS1a_n, TS1a_x, TS1b_n and TS1b_x agree to 0.00 kcal/mol.
- Three differ, and the page lists them under "Marked": TS4a by -3.05, N_14_prime by +5.78 and N_Anti_12 by +4.17 kcal/mol.
- TS3a, O_Anti_10 and O_Syn_11 have no stored node energy to compare. `N_14` is our own rotamer and isn't compared.
- This slice's runs may change more results. "Changed results" shows each one with its numbers.

**If TJ rejects a TS,** that is a miss under slice 04's rule. A small new slice runs only that TS and the plans that contain it, after slice 06 is audited (F9). TS1a_n also feeds both grafts of TS1b_n, TS1a_x feeds TS1b_x, and TS3a feeds TS4a's by-hand start.

**Only TJ promotes.** The operator copies the confirmed structures to `tests/fixtures/v0.10.7/structures/` and the runs to `tests/fixtures/v0.10.7/`. **That commit isn't pushed alone** (F7): new `plan.json`, `run_data.json`, `scheduler_run.json` and `summary.json` files change the counts in `test_dump_stability.py`, and the next slice updates them.

### 6. O_Anti_10's second try, linked (T-13)

Slice 04's record of O_Anti_10's second try has no `plan_digest`, `plan_sha256` or `stage_keys`. The link from the relaxed start to the result exists only in the store of that try, where the auditor followed it (2026-12-22).

Slice 04 is audited, so its record isn't edited. This slice writes the link beside it, in `docs/prd/v0.10.7/structures/O_Anti_10.try2_link.json`:
- the try's plan, re-rendered offline by `render_plan`, with its sha256 and digest;
- the stage keys of that store's rows that lead to the chosen saddle, each with the sha256 of its payload.

The work is CPU only, read from slice 04's run folder, with no engine call. If that store is gone, write no file and say so in the proof. Never run the try again.

### 7. GPU time and stalls (T-14)

- **Every UMA job** is booked with `--gpu` and 16384 MiB, as slice 04 ended (lead rulings, 2026-12-21 07:14Z and 07:19Z). For UMA in this slice, these replace SR-2's 14336 and its "no `--gpu`". GFN2 alone and the CPU suites stay at 4096.
- **The GPU limit is 1.5 hours** of GPU-lane time held by the engine jobs: the plan runs, CREST and the runs that make the 14 replacements. That is about four times what v0.10.0's runs took (16.4 and 5.8 minutes). The proof lists suites booked with `--gpu`, but they don't count toward the limit. When the total passes 1.5 hours, start no further job: stop and tell the lead.
- **Every engine job has a 48-minute abort timer**, `timeout -s ABRT 48m`, with `PYTHONFAULTHANDLER=1` (exit 124).
  - A job that hits the timer is an engine failure, not a result (SR-2, SR-8). It may run once more, unchanged.
  - If it stalls again, there's no third run. Stop and report to the lead with the stack (eta frames only) and the lane time.

## Covers

US2, US3

## 1. The Confidence Mandate

**Score: 9/10.** For the build: the runs repeat what v0.10.0 ran, on plans that differ only in their structures and the proton rule. They took 16.4 minutes then, and CREST 5.8.

**Not known:** whether our relabelling examples show every swap, whether a gated row changes, and whether the Tier 5 plans bind without `TS_dma_O`. The evaluator's handling of the missing node was read in the code; the binder hasn't been run on it. Each has a stop rule. A slow UMA search in slice 04 stalled twice; §7 bounds that.

## Mini-requirements

1. 17 plans bind, 15 run. No scan hit in any plan or result.
2. Each plan's structures have the sha256s of slice 04's records.
3. The field-by-field comparison shows only structures, the proton moves and the removed `TS_dma_O` node.
4. No gated row goes from pass to fail, other than the two `TS_dma_O` rows on UMA (§1), or the slice stopped.
5. The table of changed rows is complete: built from both `assertions.json` files, and no row is missing from it.
6. The proton limit is checked and tested.
7. Candidates are committed alone, and no seat read them afterwards.
8. The page's inputs carry the "Decided and flagged" lines and slice 04's three marked differences. Nothing says that our structures are numerically the same as the old results.
9. O_Anti_10's link file exists, and each of its keys is a row of that try's store. Or the proof says why there's no file.
10. The engine jobs hold at most 1.5 hours of GPU-lane time, and none runs a third time after a stall. Or the slice stopped and reported.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha; match slice 04's sha256s.
- [ ] The record script with the proton check, and its test. Both suites. Commit (C1).
- [ ] Render the 17 plans, with `TS_dma_O` removed from the three Tier 5 plans. Compare, bind and scan them.
- [ ] O_Anti_10's link file (§6), CPU only.
- [ ] The runs through the host line (SR-2, §7), fresh store, in scratch. One job per tier and engine, each with its 48-minute timer. Keep the GPU-lane total.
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
- **DO NOT** write that our structures are numerically the same as eta's old results: three differ (§5).
- **DO NOT** run an O_13 search, in a plan or outside one.
- **DO NOT** edit slice 04's records, or show a barrier for TS3a.

## Proof contract

- [ ] The 17 digests, old and new, and the field comparison, with the removed `TS_dma_O` node and the rows it takes.
- [ ] Each `job run` line with its exit, wall and peak RSS. The GPU-lane table: each job's held time, the engine total against 1.5 hours, and any timer exit.
- [ ] O_Anti_10's link file and its check against the store, or why there's none.
- [ ] The table of changed rows, and the sentence that no gated row went from pass to fail.
- [ ] Every proline member: who holds the proton, both distances, counted or refused.
- [ ] The 14 replacements, with the swap each shows and the tests that use it.
- [ ] The scans: fingerprint counts, files scanned, 0 hits.
- [ ] The candidates commit: names, count, sha256s equal to the run folder's.
- [ ] Both suites against slice 04. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- `tests/e2e/five_tier.py`, `tests/e2e/plans.py`, `tests/e2e/data/e2e8/SOURCES.md`, `tests/e2e/data/e2e9/SOURCES.md` (their numbers only).
- ADR-0027, ADR-0047, the ADR on structures of our own.
- Slice 04's proof (`01-guard.md`, `02-qa.md`) and records (`docs/prd/v0.10.7/structures/`); TJ's decisions of 2026-12-21 and 2026-12-22 in the mission NOTES.
- Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`; Grimme 2012, DOI `10.1002/chem.201200497`.

## Intent visual

N/A. The page is the visual.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 04 (OPR.0.10.7.4), audited.
