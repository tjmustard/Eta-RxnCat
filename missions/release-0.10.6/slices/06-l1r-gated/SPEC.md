---
id: OPR.0.10.6.6
slice: 06-l1r-gated
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The shipped Ir plan holds all four TSs: L1_R starts from the paper's geometry with one hydrogen moved by a fixed rule and is checked at 0.40 / 0.15 under ADR-0110, V2 and V3 become rows without a gate, and V1 stays the only gate."
depends_on: [OPR.0.10.6.3, OPR.0.10.6.7, OPR.0.10.6.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/**", tests/e2e/build_case_graph.py, tests/unit/casestudy/test_build_case_graph.py, docs/tutorials/ir-ps-hydrogenation-faiges2021.md, docs/tutorials/ru-metathesis-martinez2022.md, tests/unit/casestudy/test_ir_case.py, tests/unit/casestudy/test_ir_tutorial.py, tests/unit/casestudy/test_case_dump_pins.py, tests/unit/test_dump_stability.py, tests/unit/orchestrator/test_shipped_plan_keys_v0106.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0040, ADR-0094, ADR-0099, ADR-0103, ADR-0109, ADR-0110]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: L1_R in the shipped Ir plan, checked at 0.40 (offline)

`depends_on`: slices 03, 07 and 08 (OPR.0.10.6.3, .7 and .8), all audited. Runs before slice 04. Node: `eta_rxncat_species_runner`, which
owns the case files and the plan-key pins. The tests touch `eta_rxncat_casestudy`, and the docs and the graph builder touch
`eta_rxncat_scaffold`. No `src/` change. CPU only: no engine run and no heavy job.

**Old shas.** The branch was rewritten on 12-14. Look up any older sha in `docs/history-rewrite-2026-12-14.md`.

## Intent

The shipped Ir plan holds all four TSs of the case. L1_R starts from the paper's geometry with one hydrogen moved by a fixed rule, and is
checked at 0.40 / 0.15. V2 and V3 become comparison rows that gate nothing. V1 stays the only gate. The case, its record and both tutorials
say why, in plain words.

**Why now.** TJ moved the 12-08 rule into v0.10.6 ("B: 12-08 rule into v0.10.6", 12-13). ADR-0110 drops ADR-0094's "at least 0.03 above"
limit, so L1_R has a valid value.

**What TJ decided (12-13; mission SPEC, "TJ decisions").**
- L1_R is a checked TS at 0.40 (signed overlap) and 0.15 (bond score): "A: yes to both (Rec)".
- Its start comes from a rule, because the start eta made first can't be shipped: "A: rule-moved H, 1-2 tries (Rec)". One try was used, and
  it passed. The search is over.
- With the scan-point numbers shown, scan points still don't count: "A: no, 0.40 stands (Rec)".
- ADR-0040's exception names L1_R and L1_S: "A: yes, both L1 TSs (Rec)".
- +4.248 stays, labelled derived: "A: keep, label derived (Rec)".

**What this slice doesn't show.** The four-TS plan has been bound, not run. Two searches, from two starts, found the same L1_R saddle, each
in a run of its own. Slice 04 runs the plan.

**Inputs.** `<plan-b>` is the lead's folder `drafts/v0.10.6-planB/` and `<ext-si>` is `drafts/v0.10.6-ext-si/`. Check the sha256s first; a
mismatch is a stop. `<private>` is resolve's folder of L1_R starts. **It holds Ir structures and stays private.**

| File | sha256 | What |
|---|---|---|
| `<plan-b>/evidence/check_values.json` | `e492e6850db9741ea3bdcaeeb3bb3e149b57335934d7f707f92649fc6ab7f575` | The paper geometry and the 12-12 or 12-13 UMA saddle of each TS: modes, overlap, bond scores, counted or not |
| `<plan-b>/evidence/scan_points.json` | `1804da787194b4dc8312e92634aa3d8ae42eb4fbe4725683471ced2b8d82f733` | The twelve scan points with a Hessian: ten with one imaginary mode, two with none |
| `<ext-si>/evidence/l1r_run/start1.record.json` | `a9922b855d160df2cf03c5616c8f3fd102955bc200ce04287f1fba814a7e1085` | The 12-14 run: start → end, written before any overlap was read |
| `<ext-si>/evidence/l1r_run/start1.judge.json` | `774c6960c92921704fa4377e41c51dd58da40c4d076e5fa3b039de7d7aa0fcd0` | The same run: each number against its limit |
| `<private>/start1/start.xyz` | `cd953ac7d03e47057a442b74cc1fe523677937fea40127314e98662ceed9e35c` | The start that ran. Used once, to compare with the graph. Never copied into the repository |

### 1. Graph and plan

| Field | L1_R's node and binding |
|---|---|
| Coordinates, in the skeleton | `si_source: {file: xyz/L1_R.xyz, order: [0, …, 127], stretch: {from: 96, move: 97, angstrom: 1.40}}` |
| Symbols | The order of `xyz/L1_R.xyz`, which differs from L1_S's |
| Charge, multiplicity | +1, 1 |
| `constrained_core` | 92, 93, 94, 95, 96, 97, 126 |
| `forming_bonds`, `breaking_bonds` | 96–97, 92–97 |
| `min_forming_stretch_overlap`, `min_bond_motion_score` | 0.40, 0.15 |
| The rest | As for the other three: `expected_face: null`, no orientation centre, no reactants |

- L1_R goes last in both files. **The other three skeleton entries and bindings don't change by a byte.**
- **The rule, in words:** H97 moves along the line from C96 through H97 until C–H is 1.40 Å. No other atom moves. 1.40 Å is where L1_R's own
  scan on UMA had its top.
- **Plan and skeleton comments:** why L1_R doesn't start from the paper's geometry (UMA has no reaction mode there), and the rule. The plan
  comment also says that 0.40 is its own saddle's 0.474 minus 0.05, rounded down, and that the values are a regression guard from eta's own
  modes, not evidence for the paper. The line "L1_R is left out" goes, and "Three transition states" becomes four.

**The builder.** `tests/e2e/build_case_graph.py` learns `stretch`, an optional key of `si_source`:
- It works on the rounded coordinates: `move` is placed on the line from `from` through `move`, at `angstrom` from `from`. The result is
  rounded to 6 decimals again. The indices are the template's, 0-based, after `order`.
- It refuses, as a bad skeleton (exit 2, nothing written): `from` equal to `move`, an index out of range or not an integer, a distance
  that isn't a positive finite number, two atoms at the same place, and an unknown or missing key in `stretch`.
- **Without `stretch` its output doesn't change by a byte.** NHC's graph keeps its pin.
- Its docstring explains the key. It still prints no coordinate.

**The pin.**
1. Build the graph into a scratch SI folder. L1_R's 128 rows must equal `<private>/start1/start.xyz`, number for number at 6 decimals.
   Report the count of differing numbers (0), never a coordinate. Anything else is a stop.
2. Then pin the graph's new sha256 in `si.sha256` and in `SOURCES.md`'s table. The four xyz pins don't change.
3. A user who built the old graph runs the build command again. The tool replaces a file that doesn't match the pin. `SOURCES.md` and the
   tutorial's "Obtaining the SI" say so in one sentence.
4. Run the build command on this machine's SI folder too. Otherwise every Ir test fails on the old graph.

### 2. `case.yaml`

- The structure `L1_R` stays the paper's geometry, because the SI energy behind V2 belongs to it. **Never attach that energy to the
  start.**
- Two new comparisons, both plan `uma`, `node_difference`, level `uma`, `energy: e`, **`gate: null`**:

| Id | From | To | 12-13 value on UMA, relaxed |
|---|---|---|---|
| V2 | L1_S | L1_R | −0.788 |
| V3 | L2_S, L1_R | L2_R, L1_S | +4.280 |

- V2 and V3 stay `derived` and `unconfirmed`. V1, its window, its basis and its confirmation don't change.
- The head comment's "L1_R is in no plan and no comparison" goes.

### 3. The records

**New: `measurements/check_values.json`,** a copy of the input. It holds the numbers behind all eight check values, so a test can
compare the plan with them.

**New: `measurements/L1_R/start_check.json`,** from the two 12-14 files. Numbers and sha256s only:
- the date, the model, the rule, the settings (default), and the code's sha: `bcfa810`, which was `8c21552` when it ran;
- the sha256 of the start that ran, and of the second start that was prepared and **not run**
  (`130563374c9905078b4e4cfded2d1521a1ae50e567b7978ebbe2ec89d4510d1b`);
- each row of the verdict with its limit, and the sha256 of both input files.

**`measurements/L1_R.json`.** `scan.json` and `verdict.json` stay byte for byte. The 12-13 `start.xyz` and `saddle.xyz` stay outside git,
where slice 07 put them. Still eight points:

| Point | Change |
|---|---|
| 1 | Label: "Measured on 12-13, before this plan existed. The shipped plan runs it again." "It is in no plan and no comparison" goes. Add the third search, 12-14 (UTC): it passed, and **its start is the one that ships**. `source_sha256` gets `L1_R/start_check.json` |
| 2, 3 | None |
| 4 | Becomes the check value: 0.4738 − 0.05, rounded down to 0.05, is 0.40 (ADR-0110). The 0.3938 at 1977 cm⁻¹ stays, recorded and not limiting. Keep TJ's 12-08 sentence. Keep the old allowed range, 0.423768 to 0.423772, as the reason the limit had to be decided. Add the second measured overlap, 0.4737 (12-14): the lowest counted one, and 0.40 stands |
| 5 | Becomes every measured geometry that isn't counted, each with its reason: L1_R at the paper's geometry (no imaginary mode; 0.538 at 1517 cm⁻¹), L1_S at the paper's (two: −444 at 0.581 and −145 at 0.027; highest positive mode 0.399 at 2063), and all twelve scan rows from the input, with both sha256s each |
| 6 | Stays: the mode is not clearly separate from the Ir–H stretch, nobody followed the path to the minima, and the paper's geometry fails the mode check. Add that ADR-0110 makes the exception to ADR-0040, for L1_R and L1_S. Add that on 12-14 the gap to the Ir–H stretch was 0.07995, so attempt 2's own limit of 0.08 would have missed it by 0.00005. That limit isn't in the shipped plan |
| 7 | None |
| 8 | Label: these are the 12-13 values. The shipped plan computes both again, and neither gates. No number changes |

Point 5 also says two things in words:
- The definition that leaves scan points out was written after their overlaps were known, and TJ kept it with the numbers shown.
- `scan.json` gives other overlaps for the same points (0.518 where point 5 has 0.410) because it uses P-RFO's Hessian, without mass
  weighting.

Don't commit a Hessian or a geometry.

### 4. `SOURCES.md` and the Ir tutorial

Every "in no plan" sentence goes, in both files. Search for the text; earlier line numbers are out of date. Then:

- **The plan:** four TSs. Three start from the paper's geometry. L1_R starts from the paper's geometry with one hydrogen moved by the rule,
  and the text says why.
- **`SOURCES.md`, "What is not in the repository":** it says the graph holds all four of the paper's geometries. After this slice it holds
  three of the paper's geometries and L1_R with H97 moved. The user's two
  commands make it. The graph builder changes that one atom; the converter changes none.
- **The three searches for L1_R,** in both texts: 12-12 failed, from the paper's geometry. 12-13 passed, from a start made by a scan. 12-14
  (UTC) passed, from the one-hydrogen start, and found the same saddle (0.00002 Å, 0.00005 kcal/mol). That start ships.
- **The values:** 0.45 for three TSs and 0.40 for L1_R, 0.15 for all. 0.40 is lower because L1_R's mode is weaker, 0.474 against 0.510
  and up. An Ir–H stretch comes within 0.08 of it. No rule requires a gap any more. Cite ADR-0110.
- **Step 4, the compare step:** three rows. V1 gates. V2 and V3 are reported and gate nothing. Warn about the column
  "Literature value", because all three numbers in it are derived by us:

| Row | Shown there | What the paper itself gives (article Table 1) |
|---|---|---|
| V1 | +4.248 | 0.9 |
| V2 | −1.226 | 0.1, the **opposite sign** |
| V3 | +5.474 | No counterpart |

- **The V2/V3 table** keeps the 12-13 values under the new label. "The case has no comparison row for either" goes.
- **The ligand effect is still not a tested gate.** The two bullets on what the paper concludes stay.
- **L1_R's section** gets a new heading, and the table's link follows it. It holds the three searches. "Why it has no check value" becomes how
  0.40 was set, what wasn't counted, and that the definition came after the numbers.
- "What this does not show" stays. Slice 03's reported and derived table stays as it is.
- "That rule needs its own ADR and isn't part of v0.10.6" goes. Say what v0.10.6 takes from the 12-08 rule, and that the per-bond score
  and the global cutoff come later.
- Leave the five runnable blocks as they are.

### 5. The Ru tutorial

`docs/tutorials/ru-metathesis-martinez2022.md`, "The transition-state identity threshold", second paragraph, states the two-sided rule
as current. Say how 0.35 was set (at least 0.05 below the reaction mode, and at that time at least 0.03 above the other modes), and that
v0.10.6 dropped the second limit (ADR-0110).
0.35 doesn't change. Leave the tutorial's other text on the 12-08 decision as it is.

### Pins

Three test pins move, and the graph's line in `si.sha256`. All are this case's, and nothing released holds them.

| Pin | File |
|---|---|
| `CASE_DUMP_SHA256`, the Ir row | `tests/unit/casestudy/test_case_dump_pins.py` |
| `PLAN_SHA256_V0106`, the Ir row | `tests/unit/test_dump_stability.py` |
| `IR_PINS` (all three digests), under `requires_ir` since slice 07; its docstring says why they moved | `tests/unit/orchestrator/test_shipped_plan_keys_v0106.py` |

**This list is from reading, not from a run.** Any other pin that moves is a stop. `COUNTS`, `PINS` and NHC's `si.sha256` don't move.

## 1. The Confidence Mandate

**Score: 9/10.**

- On a throwaway copy, resolve built the four-TS case. `check_case` returned no finding, four TSs bound, and the other three kept their
  frozen atoms. The red team repeated the check with its own edits.
- On the stored energies the rows read V1 +3.492 `pass`, V2 −0.788 and V3 +4.280 `reported`.
- The rule-made start ran on UMA on 12-14 at default settings: first pick 0.668, 12 steps, one imaginary mode at −244.3 cm⁻¹, signed overlap
  0.4737, scores 0.478 and 0.217. It found the 12-13 saddle.
- The start, the paper's geometry and the saddle have the same 137 perceived bonds and the same face, (1,).
- "Round, move, round", the builder's order, gives the start that ran, number for number.
- The acceptance recorder and the tutorial runner accept rows without a gate. CPA, NHC, Ru and S_N2 ship some.

Residual: the unit tests haven't run on the four-TS case. So the pin list and the test list below can each be incomplete. A test of this
case that isn't listed and fails only because the plan now has four TSs is yours to update: name it in the proof. Anything else is a stop.

## Mini-requirements

1. The plan binds at charge +1 with four TSs. L1_R starts from the rule-made geometry at 0.40 / 0.15. The other three are unchanged.
2. `case check` exits 0. V1 is the only comparison with a gate; V2 and V3 are rows without one.
3. Each value in the plan is at most the lowest counted measurement minus 0.05, and a test reads both sides from files.
4. `L1_R.json` holds the new points 1, 4, 5 and 8, with all twelve scan rows and their sha256s.
5. The tutorial runs verbatim offline with exit 0 and three rows. It and `SOURCES.md` say nowhere that L1_R is in no plan.
6. The compare step warns about all three derived values.
7. The Ru tutorial no longer gives the second limit as current.
8. Only the pins above move.
9. From the published SI, the two documented commands make the case, the start included. NHC's graph still builds to its own pin.
10. No tracked file holds an Ir geometry. The skeleton has no number with three or more decimals.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha; check the five input sha256s.
- [x] The builder's tests, then `stretch`.
- [x] Skeleton; build in scratch; compare with the start that ran; pin; build in the SI folder.
- [x] Plan, `case.yaml`; `case check` exit 0.
- [x] `measurements/check_values.json`, `measurements/L1_R/start_check.json` and `measurements/L1_R.json`.
- [x] `tests/unit/casestudy/test_build_case_graph.py`, new, on a made-up case of a few atoms: only the named atom moves, and to the right
  distance; each refusal, with nothing written; without `stretch`, the old bytes. Under `requires_nhc`: NHC's graph renders to its pin.
- [x] `tests/unit/casestudy/test_ir_case.py`. Tests that read bonds, faces or coordinates carry `requires_ir`; the rest run everywhere:

| Test | Change |
|---|---|
| `test_l1_r_is_in_no_plan_and_no_comparison` | Four nodes, in order; V2 and V3 are the comparisons that name L1_R |
| `test_v1_is_the_only_comparison_and_the_gate` | Three comparisons, with the selectors above; V1 alone has a gate |
| `test_the_plan_binds_charged_seeds_only_with_the_check_values` | 0.40 for L1_R, 0.45 for the others, 0.15 for all |
| `test_l1_r_has_no_valid_check_value`, renamed | For all four TSs and both limits: the value **read from the plan** is at most the lowest counted measurement minus 0.05. Read the plan as YAML, so the test runs without the SI. The measurements are those in `check_values.json`, and for L1_R also `start_check.json`, which holds its lowest. Counted means one imaginary mode, below −50 cm⁻¹. L1_R's 12-13 row also matches `verdict.json` to 1e-4 |
| `test_the_l1_r_saddle_also_meets_attempt_1s_limits` | Kept as history. Its docstring says that "0.42 at most" was attempt 1's limit and is no rule now |
| `LABEL` and the label tests | The new label, still checked in the record and in both tutorial sections |
| New | The graph's L1_R equals the paper's geometry at 6 decimals in every atom but 97, with the same symbols. Its C–H is 1.40 Å, to 0.00001 |
| New | The graph's L1_R and `xyz/L1_R.xyz` have the same perceived bonds and the same `forming_bond_configuration` |
| New | The core rule on the graph's L1_R gives the seven atoms of the plan |
| New | Point 5 lists the ten scan points with one imaginary mode, each with two sha256s |
| New | The tutorial's compare step holds 0.9, 0.1 and "no counterpart" beside the three ids |

- [x] `tests/unit/casestudy/test_ir_tutorial.py`: four nodes and three rows, with each row's node ids. The toy plan gets L1_R too.
- [x] `SOURCES.md`, both tutorials, and the module docstrings that say L1_R is in no plan.
- [x] The three test pins.
- [x] Sweep the case directory, the tutorials and the two test files for "no plan", "no check value" and "not re-run".
- [x] Stage the new files. Oracle: the suites with the SI and without it (through the line, 4096 MiB); scrub.
- [x] Commit named files; updater once; proof; scrub again; progress `executed`; hand back.

**For the audit.** The ledger's description of `eta_rxncat_species_runner` says "3 TSs, V1 gate, L1_R measured, in no plan", or words to that effect.
This slice makes that false, so the audit updates it (limit 2000 characters). The builder doesn't touch it.

## 4. The Negative Space (Constraints)

- **DO NOT** run an engine, or search for L1_R again. **DO NOT** use the second start, or another distance than 1.40 Å.
- **DO NOT** commit, print or log an Ir coordinate, SI text or an SI file name. `start1/start.xyz` never enters the repository or the SI folder.
- **DO NOT** change 0.40, 0.45, 0.15, V1's window or any measured number. **DO NOT** gate V2 or V3.
- **DO NOT** change the node, binding or structure of L2_S, L2_R or L1_S, or the paper's `xyz/L1_R.xyz`.
- **DO NOT** re-pin anything but the rows above.
- **DO NOT** say which of the two licence records is right.
- **DO NOT** change `src/`, `COUNTS`, the README, the CHANGELOG, `POLICY.md` or the licence inventory
  (slice 05), or the SPECs and proofs of slices 03, 07 and 08.
- **DO NOT** call V1, V2 or V3 the paper's values, or say that the paper finds a reversal or that the case tests the ligand effect.
- **DO NOT** write ADR-0110 as approved. Its state is in `lore/MAP.md`.
- **DO NOT** commit a Hessian, a scan script or the run's scripts, or put a queue id or a home path in a file. Cite TJ by date.

## Proof contract

- [ ] The five input sha256s.
- [ ] The comparison of the built L1_R with the start that ran: the count of differing numbers, 0.
- [ ] The graph's old and new sha256, and NHC's graph rendered to its unchanged pin.
- [ ] `case check`: command and exit.
- [ ] The diff of the skeleton and the plan, showing three nodes and bindings untouched.
- [ ] The table of eight values against the lowest counted measurement.
- [ ] Every pin and test that changed, and the sentence that no other pin did.
- [ ] The offline tutorial test, and the sweep's result.
- [ ] Both suite states: command, exit, totals. With the SI: **the number of Ir and NHC skips, which is 0.**
- [ ] ruff, the ruff format oracle, mypy, pytest (both suite forks) and the scrub, each with command and exit.

## Source material

- ADR-0110, and ADR-0040, 0094 and 0103, which it changes or excepts.
- Mission SPEC: "L1_R: checked at 0.40", T-13 to T-19.
- `<plan-b>/REPLAN_DRAFT.md`, `<plan-b>/evidence/`.
- `<ext-si>/L1R_RUN.md` (the 12-14 run) and `<ext-si>/L1R_START.md` (its rules, frozen before it ran).
- The case directory as slices 03 and 07 left it, with their proofs.

## Intent visual

N/A. The page is slice 04's, built by the advisor.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 03 (OPR.0.10.6.3), slice 07 (OPR.0.10.6.7) and slice 08 (OPR.0.10.6.8), audited.
