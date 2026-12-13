---
id: OPR.0.10.6.6
slice: 06-l1r-gated
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The shipped Ir plan holds all four TSs: L1_R starts from the geometry eta made and is checked at 0.40 / 0.15 under ADR-0110, V2 and V3 become rows without a gate, and V1 stays the only gate."
depends_on: [OPR.0.10.6.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/**", docs/tutorials/ir-ps-hydrogenation-faiges2021.md, docs/tutorials/ru-metathesis-martinez2022.md, tests/unit/casestudy/test_ir_case.py, tests/unit/casestudy/test_ir_tutorial.py, tests/unit/casestudy/test_case_dump_pins.py, tests/unit/test_dump_stability.py, tests/unit/orchestrator/test_shipped_plan_keys_v0106.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0040, ADR-0094, ADR-0103, ADR-0109, ADR-0110]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: L1_R in the shipped Ir plan, checked at 0.40 (offline)

`depends_on`: slice 03 (OPR.0.10.6.3), audited. Runs before slice 04. Node: `eta_rxncat_species_runner`, which owns the case files and
the plan-key pins. The tests touch `eta_rxncat_casestudy` and the docs touch `eta_rxncat_scaffold`. No `src/` change. CPU only: no
engine run and no heavy job.

## Intent

The shipped Ir plan holds all four TSs of the case. L1_R starts from the geometry eta made on 12-13 and is checked at 0.40 / 0.15. V2 and
V3 become comparison rows that gate nothing. V1 stays the only gate. The case, its record and both tutorials say why, in plain words.

**Why now.** TJ moved the 12-08 rule into v0.10.6 ("B: 12-08 rule into v0.10.6", 12-13). ADR-0110 drops ADR-0094's "at least 0.03 above"
limit, so L1_R has a valid value.

**What TJ decided (12-13; mission SPEC, "TJ decisions").**
- L1_R is a checked TS at 0.40 (signed overlap) and 0.15 (bond score), from eta's start: "A: yes to both (Rec)".
- With the scan-point numbers shown, scan points still don't count: "A: no, 0.40 stands (Rec)".
- ADR-0040's exception names L1_R and L1_S: "A: yes, both L1 TSs (Rec)".
- +4.248 stays, labelled derived: "A: keep, label derived (Rec)".

**What this slice doesn't show.** The four-TS plan has been bound, not run. One search found L1_R, once. Slice 04 runs the plan.

**Inputs.** `<plan-b>` is the lead's folder `drafts/v0.10.6-planB/`. Check both sha256s first; a mismatch is a stop.

| File | sha256 | What |
|---|---|---|
| `<plan-b>/evidence/check_values.json` | `e492e6850db9741ea3bdcaeeb3bb3e149b57335934d7f707f92649fc6ab7f575` | The paper geometry and the UMA saddle of each TS: modes, overlap, bond scores, counted or not |
| `<plan-b>/evidence/scan_points.json` | `1804da787194b4dc8312e92634aa3d8ae42eb4fbe4725683471ced2b8d82f733` | The twelve scan points with a Hessian: ten with one imaginary mode, two with none |

### 1. Graph and plan

| Field | L1_R's node and binding |
|---|---|
| Coordinates | `measurements/L1_R/start.xyz`, exactly, in its own symbol order (it differs from L1_S's) |
| Charge, multiplicity | +1, 1 |
| `constrained_core` | 92, 93, 94, 95, 96, 97, 126 |
| `forming_bonds`, `breaking_bonds` | 96–97, 92–97 |
| `min_forming_stretch_overlap`, `min_bond_motion_score` | 0.40, 0.15 |
| The rest | As for the other three: `expected_face: null`, no orientation centre, no reactants |

- L1_R goes last in both files. **The other three nodes and bindings don't change by a byte.**
- **Plan comment:** L1_R starts from a geometry eta made, because the paper's has no reaction mode on UMA. Its 0.40 is its own saddle's
  0.4738 minus 0.05, rounded down. The values are a regression guard from eta's own modes, not evidence for the paper. The line "L1_R
  is left out" goes.
- **Graph comment:** three nodes hold the paper's coordinates. L1_R's are adapted from them by relaxation on UMA.

### 2. `case.yaml`

- The structure `L1_R` stays the paper's geometry, because the SI energy behind V2 belongs to it. **Never attach that energy to
  `start.xyz`.**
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

**`measurements/L1_R.json`.** The four raw files in `measurements/L1_R/` stay byte for byte. Still eight points:

| Point | Change |
|---|---|
| 1 | Label: "Measured on 12-13, before this plan existed. The shipped plan runs it again." "It is in no plan and no comparison" goes |
| 2, 3 | None |
| 4 | Becomes the check value: 0.4738 − 0.05, rounded down to 0.05, is 0.40 (ADR-0110). The 0.3938 at 1977 cm⁻¹ stays, recorded and not limiting. Keep TJ's 12-08 sentence. Keep the old allowed range, 0.423768 to 0.423772, as the reason the limit had to be decided |
| 5 | Becomes every measured geometry that isn't counted, each with its reason: L1_R at the paper's geometry (no imaginary mode; 0.538 at 1517 cm⁻¹), L1_S at the paper's (two: −444 at 0.581 and −145 at 0.027; highest positive mode 0.399 at 2063), and all twelve scan rows from the input, with both sha256s each |
| 6 | None: the mode is not clearly separate from the Ir–H stretch, nobody followed the path to the minima, and the paper's geometry fails the mode check. Add that ADR-0110 makes the exception to ADR-0040, for L1_R and L1_S |
| 7 | None |
| 8 | Label: these are the 12-13 values. The shipped plan computes both again, and neither gates. No number changes |

Point 5 also says two things in words:
- The definition that leaves scan points out was written after their overlaps were known, and TJ kept it with the numbers shown.
- `scan.json` gives other overlaps for the same points (0.518 where point 5 has 0.410) because it uses P-RFO's Hessian, without mass
  weighting.

Don't commit a Hessian.

### 4. `SOURCES.md` and the Ir tutorial

Every "in no plan" sentence goes: `SOURCES.md` line 111, the tutorial's table and its line 211 (lines at `9c65128`). Then:

- **The plan:** four TSs. Say which start is the paper's and which is eta's, and why.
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
- **L1_R's section** gets a new heading, and the table's link follows it. It keeps both attempts. "Why it has no check value" becomes how
  0.40 was set, what wasn't counted, and that the definition came after the numbers.
- "What this does not show" stays. Slice 03's reported and derived table stays as it is.
- "That rule needs its own ADR and isn't part of v0.10.6" goes. Say what v0.10.6 takes from the 12-08 rule, and that the per-bond score
  and the global cutoff come later.
- Leave the five runnable blocks as they are.

### 5. The Ru tutorial

`docs/tutorials/ru-metathesis-martinez2022.md`, lines 247 to 252, states the two-sided rule as current. Say how 0.35 was set (at least 0.05
below the reaction mode, and at that time at least 0.03 above the other modes), and that v0.10.6 dropped the second limit (ADR-0110).
0.35 doesn't change. Leave the 12-08 history at line 346.

### Pins

Three move. All are this case's rows, all were added by slice 03, and nothing released holds them.

| Pin | File |
|---|---|
| `CASE_DUMP_SHA256`, the Ir row | `tests/unit/casestudy/test_case_dump_pins.py` |
| `PLAN_SHA256_V0106`, the Ir row | `tests/unit/test_dump_stability.py` |
| `PINS`, the Ir row (all three digests) | `tests/unit/orchestrator/test_shipped_plan_keys_v0106.py` |

**This list is from reading, not from a run.** Any other pin that moves is a stop. `COUNTS` doesn't move.

## 1. The Confidence Mandate

**Score: 9/10.**

- On a throwaway copy, resolve built the four-TS case. `check_case` returned no finding, four TSs bound, and the other three kept their
  frozen atoms. The red team repeated the check with its own edits.
- On the stored energies the rows read V1 +3.492 `pass`, V2 −0.788 and V3 +4.280 `reported`.
- `start.xyz`, the paper's geometry and the saddle have the same 137 perceived bonds, the same core and the same face, (1,).
- The acceptance recorder and the tutorial runner accept rows without a gate. CPA, NHC, Ru and S_N2 ship some.

Residual: the unit tests haven't run on the four-TS case, because the host line was busy. So the pin list and the test list below can
each be incomplete. A test of this case that isn't listed and fails only because the plan now has four TSs is yours to update: name
it in the proof. Anything else is a stop.

## Mini-requirements

1. The plan binds at charge +1 with four TSs. L1_R starts from `start.xyz` at 0.40 / 0.15. The other three are unchanged.
2. `case check` exits 0. V1 is the only comparison with a gate; V2 and V3 are rows without one.
3. Each value in the plan is at most the lowest counted measurement minus 0.05, and a test reads both sides from files.
4. `L1_R.json` holds the new points 1, 4, 5 and 8, with all twelve scan rows and their sha256s.
5. The tutorial runs verbatim offline with exit 0 and three rows. It and `SOURCES.md` say nowhere that L1_R is in no plan.
6. The compare step warns about all three derived values.
7. The Ru tutorial no longer gives the second limit as current.
8. Only the three pins above move.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; record the Start sha; check the two input sha256s.
- [ ] Graph, plan, `case.yaml`; `case check` exit 0.
- [ ] `measurements/check_values.json` and `measurements/L1_R.json`.
- [ ] `tests/unit/casestudy/test_ir_case.py`:

| Test | Change |
|---|---|
| `test_l1_r_is_in_no_plan_and_no_comparison` | Four nodes, in order; V2 and V3 are the comparisons that name L1_R |
| `test_v1_is_the_only_comparison_and_the_gate` | Three comparisons, with the selectors above; V1 alone has a gate |
| `test_the_plan_binds_charged_seeds_only_with_the_check_values` | 0.40 for L1_R, 0.45 for the others, 0.15 for all |
| `test_l1_r_has_no_valid_check_value` | For all four TSs and both limits: the value **read from the plan** is at most the lowest counted measurement in `check_values.json` minus 0.05. Counted means one imaginary mode, below −50 cm⁻¹. L1_R's row also matches `verdict.json` to 1e-4 |
| `test_the_l1_r_saddle_also_meets_attempt_1s_limits` | Kept as history. Its docstring says that "0.42 at most" was attempt 1's limit and is no rule now |
| `LABEL` and the label tests | The new label, still checked in the record and in both tutorial sections |
| New | The graph's L1_R coordinates and symbols equal `start.xyz` |
| New | `start.xyz` and `xyz/L1_R.xyz` have the same perceived bonds and the same `forming_bond_configuration` |
| New | The core rule on `start.xyz` gives the seven atoms of the plan |
| New | Point 5 lists the ten scan points with one imaginary mode, each with two sha256s |
| New | The tutorial's compare step holds 0.9, 0.1 and "no counterpart" beside the three ids |

- [ ] `tests/unit/casestudy/test_ir_tutorial.py`: four nodes and three rows, with each row's node ids.
- [ ] `SOURCES.md`, both tutorials, and the module docstrings that say L1_R is in no plan.
- [ ] The three pins.
- [ ] Sweep the case directory, the tutorials and the two test files for "no plan", "no check value" and "not re-run".
- [ ] Oracle (CPU suites through the line, 4096 MiB); commit named files; updater once; proof; progress `executed`; hand back.

**For the audit.** The ledger's description of `eta_rxncat_species_runner` says "3 TSs, V1 gate, L1_R measured, in no plan". This slice
makes that false, so the audit updates it (limit 2000 characters). The builder doesn't touch it.

## 4. The Negative Space (Constraints)

- **DO NOT** run an engine, or search for L1_R again.
- **DO NOT** change 0.40, 0.45, 0.15, V1's window or any measured number. **DO NOT** gate V2 or V3.
- **DO NOT** change the node, binding or structure of L2_S, L2_R or L1_S, or the paper's `xyz/L1_R.xyz`.
- **DO NOT** re-pin anything but the three rows above.
- **DO NOT** change `src/`, `COUNTS`, the README or the CHANGELOG (slice 05), or slice 03's SPEC and proofs.
- **DO NOT** call V1, V2 or V3 the paper's values, or say that the paper finds a reversal or that the case tests the ligand effect.
- **DO NOT** write ADR-0110 as approved. Its state is in `lore/MAP.md`.
- **DO NOT** commit a Hessian or a scan script, or put a queue id or a home path in a file. Cite TJ by date.

## Proof contract

- [ ] The two input sha256s.
- [ ] `case check`: command and exit.
- [ ] The diff of the graph and the plan, showing three nodes and bindings untouched.
- [ ] The table of eight values against the lowest counted measurement.
- [ ] Every pin and test that changed, and the sentence that no other pin did.
- [ ] The offline tutorial test, and the sweep's result.
- [ ] ruff, the ruff format oracle, mypy, pytest (both suite forks) and the scrub, each with command and exit.

## Source material

- ADR-0110, and ADR-0040, 0094 and 0103, which it changes or excepts.
- Mission SPEC: "L1_R: checked at 0.40", T-13 to T-18.
- `<plan-b>/REPLAN_DRAFT.md`, `<plan-b>/evidence/`.
- Slice 03's case directory and proofs.

## Intent visual

N/A. The page is slice 04's, built by the advisor.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 03 (OPR.0.10.6.3), audited.
