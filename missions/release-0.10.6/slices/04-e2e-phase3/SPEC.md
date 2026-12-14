---
id: OPR.0.10.6.4
slice: 04-e2e-phase3
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The shipped Ir tutorial runs on UMA and V1 reads pass inside its window; both S_N2 plans run again on fresh stores, the GFN2 one now with a barrier; the candidates and the Phase 3 body go to TJ with one line per fresh TS."
depends_on: [OPR.0.10.6.1, OPR.0.10.6.2, OPR.0.10.6.3, OPR.0.10.6.6, OPR.0.10.6.7, OPR.0.10.6.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_integration
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.6/**", "docs/prd/v0.10.6/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0027, ADR-0040, ADR-0094, ADR-0099, ADR-0103, ADR-0107, ADR-0109, ADR-0110, ADR-0111]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the heavy runs (Ir, and the S_N2 case again) and the Phase 3 row

`depends_on`: slices 01, 02, 03, 06, 07 and 08 (OPR.0.10.6.1 to .3, and .6 to .8). Node: `eta_rxncat_integration`, for the E2E runs; the committed
record touches `eta_rxncat_scaffold` (`docs/prd/`). No `src/` change. Heavy: three engine runs through the host line
(SR-2).

## Intent

Run the shipped Ir tutorial on UMA for the first time, with all four TSs, and run both S_N2 plans again now that the face
check is fixed. Then give TJ what is needed to confirm or reject each new TS.

**For Ir, only numbers go into git.** The structures, modes, bundle and store stay in the private SI folder (below).

**One exact expected result per TS.** Anything else is stop-and-report.

| Run | TS | Expected |
|---|---|---|
| Ir, UMA | L2_S, L2_R, L1_S, L1_R | Exactly one member each |
| S_N2, GFN2 | `ts` | One member, with a barrier. v0.10.5 refused it `seed:face_undetermined` |
| S_N2, UMA | `ts` | 14.202 kcal/mol and −439.2 cm⁻¹, as in v0.10.5 |

**The Ir gate.** V1's row must read `pass` inside [2.4, 4.6] kcal/mol. The tutorial runner accepts
`unconfirmed_not_gated` as no problem, so check the verdict yourself: any other word than `pass` is a failure (H-1). eta's
earlier relaxed value is +3.492.

**V2 and V3 gate nothing.** Each must have a value and read `reported`. The 12-13 values are −0.788 and +4.280; they are not limits. If
L1_R fails, both read `missing`, and neither `case compare` nor the tutorial runner calls that a problem. **So check L1_R yourself.**

**The Ir values to expect** (12-12, and for L1_R two runs, 12-13 and 12-14 UTC; not tuned to):

| TS | Signed overlap | Highest other real mode | C–H / Ir–H scores | RMSD to SI (Å) | Frequency (cm⁻¹) |
|---|---|---|---|---|---|
| L2_S | 0.517 | 0.393 | 0.547 / 0.210 | 0.116 | −405.6 |
| L2_R | 0.510 | 0.406 | 0.533 / 0.208 | 0.126 | −388.9 |
| L1_S | 0.555 | 0.385 | 0.595 / 0.209 | 0.091 | −416.6 |
| L1_R | 0.474 | 0.394 | 0.478 / 0.217 | 0.092 | −244.3 |

**The S_N2 runs.** Use a fresh store for each plan, so nothing is read back from v0.10.5. The GFN2 number is report-only;
resolve's v0.10.5 prototype gave 10.60 kcal/mol.

### Stop and report

Report the numbers to the lead and change nothing:
1. Any of the four Ir TSs gives no member, or more than one.
2. V1's row is not `pass`.
3. A signed overlap or a bond score is less than 0.05 above its value (ADR-0110 item 4):

   | TS | Stop below, signed overlap | Stop below, each bond score | Least room expected |
   |---|---|---|---|
   | L2_S, L2_R, L1_S | 0.50 | 0.20 | L2_R: 0.010 and 0.008 |
   | L1_R | 0.45 | 0.20 | 0.024 and 0.017 |
   | S_N2 `ts`, UMA and GFN2 | 0.90 | 0.75 | GFN2: 0.005 and 0.034 |

   The room is small on L2_R and on the GFN2 S_N2. The stop stays at 0.05 as written (lead ruling, 12-13): loosening it because it is
   tight would fit the rule to the numbers. The old stop on another mode above 0.42 is gone. That number is still reported.
4. An Ir TS moved more than 0.25 Å RMSD from its paper structure, or more than 0.15 Å in C–H, Ir–H or H–H. For L1_R that is the paper's
   geometry as printed, not the start with the moved hydrogen. **Or its face differs** from its paper geometry's, by
   `forming_bond_configuration`: (−1,) for L2_S and L2_R,
   (1,) for L1_S and L1_R. The plan sets no `expected_face`, so nothing else checks it.
5. The S_N2 GFN2 `ts` is refused again, for any reason.
6. The S_N2 UMA barrier or frequency moves in the printed digits.
7. A timeout, a cap kill or an out-of-memory kill.

Never tune a value, and never run again for a better number (SR-8).

### If L1_R misses

0.40 doesn't move. V1 is judged on its own and its result stands.

| What happens | What it means | Next |
|---|---|---|
| Overlap from 0.40 to just under 0.45 | eta accepts the TS, but the value has lost its 0.05 | Stop. TJ decides with the numbers |
| A bond score from 0.15 to just under 0.20 | The same, for the floor | Stop. TJ decides with the numbers |
| Overlap below 0.40, a score below 0.15, or no member | eta refuses L1_R. V2 and V3 read `missing` | Stop. TJ chooses between (a) and (b) |
| It breaks rule 4 | A different saddle | Stop. The same choice |
| A crash, a kill or a timeout | No result | The lead decides on one resubmit under SR-8 |

- **(a), recommended:** ship L1_R as a record again, with the miss reported beside the two passes of 12-13 and 12-14. It is a replan. Slice
  06's plan and rows
  come out, V1 gets a run record for the three-TS plan, and ADR-0110 is corrected before TJ approves it.
- **(b)** Hold the release.

### The runs (SR-2)

- **Ir:** `--ram-mb 11776`. The host line wants 13,824 MB free for that, so expect exit 75, or 3 from the in-slot check.
  **Resubmit on either; never lower the number.** The 12-12 run of four searches took about 10 minutes. Timeout 2400 s.
- **S_N2 UMA:** `--ram-mb 11776`, the lead's number for this slice's UMA runs. **S_N2 GFN2:** `--ram-mb 4096`. Timeout 900 s
  each.
- Use `tests/e2e/test_case_studies.py -m e2e -k <case id>` for the tutorials, and `eta-rxncat run`, `summary` and
  `case compare` for the GFN2 plan, as v0.10.5's case slice did. Skips must be 0.
- **Order.** After each job read only its exit, wall and peak memory. Then run `case_ts_review.py` and write each TS's
  start → end record with a timestamp. Only then read the junit, the summary and the comparison.

### What leaves the private folder (Ir)

1. **The run writes outside the repository,** to `<local-runs>` = `$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021/local-runs/v0.10.6/`. Pass
   pytest a `--basetemp` there, so no copy is left in a temporary folder. The structures, the mode files, the review bundle and the store stay
   there, with a `SHA256SUMS`. Replace the junit's host name first. The acceptance record is derived there, because the recorder needs the
   bundle. The Phase 3 page is built from
   there, and it is private.
2. **Copy only these files to a staging folder, also outside the repository:** `case_comparison.json`, `comparison.csv`, `junit.xml`,
   `scheduler_run.json`, `tutorial_blocks.json`, `walls.json` if there is one, `summary/summary.json`, the nine `summary/*.csv`,
   `ts_review/ts_review.json`, `ACCEPTANCE_RESULT.ir-ps-hydrogenation-faiges2021.json` and a `SHA256SUMS` of these.
3. **Check it:** `staging_check.py <staging folder> <references>`. The references are the four paper structures; the 12-13 `start.xyz` and
   `saddle.xyz` (`local-fixtures/L1_R/`); L1_R's rule-made start, written as xyz from the graph into `<local-runs>`; and **every saddle of
   this run**. The script is `<ext-si>/evidence/staging_check.py`, sha256
   `da01836498c14681dec2fc3d694551eec0b8ff571d0280668e78859ff3fb17cb` (`<ext-si>` is the lead's folder `drafts/v0.10.6-ext-si/`).
4. **Exit 0:** copy the folder into the candidates folder, compare the sha256s, and commit it alone. The acceptance record goes to
   `docs/prd/v0.10.6/` instead. **Anything else is a stop.** Don't edit a file to make it pass.

The checker refused 15 of 15 planted copies of L1_R: rotated, in bohr, as strings, encoded. It isn't proof against every encoding, so the
list of names is the main guard.

### Candidates and the record

- Candidates go to `tests/candidate_outputs/v0.10.6/`, one directory per case and engine with its `ts_review/`, and are
  committed alone (SR-3). Replace the junit's host name. **The Ir directory holds only the files of the list above.**
- One review bundle per case, its manifest verified. Ir's stays private, and the proof gives its manifest's sha256.
- `acceptance_record_case.py` writes a fail-closed record for each case under `docs/prd/v0.10.6/`. The two records need
  different file names. `K1g` must now have a value.

### The Phase 3 row

Write the body for the lead; the advisor builds the page. It has:
- **Six confirm/reject lines:** L2_S, L2_R, L1_S, L1_R, S_N2 UMA `ts`, S_N2 GFN2 `ts`.
- **Columns for each:** both bond scores, the signed overlap with the highest other mode beside it, the share of the mode's
  energy in the declared core (all seven atoms) and in the three moving atoms (Ir, H, C), the distance moved from the start,
  and the frequency. `case_ts_review.py` measures from the paper's structure. For L1_R give the distance from its rule-made start too. For
  S_N2, give the core's share only.
- **Beside L1_R's line, four facts:** it started from the paper's geometry with one hydrogen moved by a rule; its value is 0.40, not 0.45;
  an Ir–H stretch comes
  within 0.08 of its mode; and its paper geometry has no imaginary mode on UMA. Beside L1_S's line: its paper geometry has two.
- **TJ's 12-13 words are not an answer here** ("All 4 Ir TSs look great. Even L1_R"). All four Ir TSs are fresh outputs and need their
  own lines.
- **What V1 covers:** one ligand pair. On UMA the sign differs between L1 and L2. That is not a tested gate, and it is not the
  paper's conclusion, which is S for both.
- **Whose number each one is.** +4.248, −1.226 and +5.474 (V1, V2, V3) are "derived from the SI's electronic energies", never
  "Paper" or "the paper's value". Give the paper's own final free-energy figures (article Table 1) beside all three rows:
  - V1: 0.9, which lies outside V1's window;
  - V2: 0.1, the **opposite sign** to −1.226;
  - V3: no counterpart in the paper.

  Copy the wording and the table from the tutorial.
- **The generated case page stays as it is.** Its column head is "Literature value", and the three rows read class `derived` with
  their locators. That is correct, but it shows none of the paper's own figures, so the Phase 3 page must. Don't change `src/` or edit
  a generated bundle.
- **The old GFN2 fixture does not go red.** TJ expected it to fail once the fix landed (12-10). Only the dump-stability
  test reads it, so it still passes. Say so, and ask whether to promote the new GFN2 output beside it.
- The S_N2 UMA candidates match v0.10.5's numbers, so ask whether to promote them at all.

## 1. The Confidence Mandate

**Score: 9/10.**

- L2_S, L2_R and L1_S converged on this code path on 12-12, in 12 to 18 steps, from the same seeds and thresholds.
- L1_R converged on 12-14 (UTC) in 12 steps, from the same start at default settings. It found the saddle that the 12-13 search found from
  another start.
- Slice 01's tests take the GFN2 S_N2 saddle through the fixed check with a fake engine.

Residuals: the Ir plan as shipped has been bound, not run. The room in stop rule 3 is small. The GFN2 single point has not run on these
structures. The stop rules cover all three.

## Mini-requirements

1. The Ir E2E: exit 0, skips 0, four members, V1 `pass`, V2 and V3 `reported` with a value.
2. Both S_N2 plans on fresh stores: GFN2 gives a barrier, and UMA gives v0.10.5's numbers.
3. Each TS's start → end record, written before any gate is read.
4. Candidates committed alone, the bundles, and the fail-closed records. For Ir: nothing but the listed files, and the check exits 0.
5. The Phase 3 body, with six lines and the warnings on all three derived rows.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha.
- [x] Set the environment (SR-2): `ETA_RXNCAT_XTB`, `ETA_RXNCAT_SI_DIR`, `TMPDIR`, `PYTHONFAULTHANDLER=1`. Without the SI variable the Ir
  E2E skips. Check that the GFN2 engine answers and that `case check` passes on the Ir case.
- [x] The Ir job; exit, wall and memory; TS review; records; then the gate.
- [x] The two S_N2 jobs, the same way.
- [x] Every stop rule checked by name, with its number.
- [x] Bundles; acceptance records; the Ir staging folder and its check; candidates commit; scrub.
- [x] The Phase 3 body. Commit named files; updater once; proof; hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** commit, print or log an Ir coordinate, a displacement, SI text or an SI file name, or let an Ir run write into the repository.
- **DO NOT** change a threshold, a window, a plan, a seed or a step budget.
- **DO NOT** search for L1_R outside the shipped plan, use another start, or gate V2, V3 or any GFN2 value.
- **DO NOT** call V1, V2 or V3 the paper's values, or say the paper finds a reversal between the ligands.
- **DO NOT** read the junit, the summary or the comparison before the start → end records exist.
- **DO NOT** lower a reservation, pass `--gpu`, or treat 75 or 3 as a verdict.
- **DO NOT** promote, or read `tests/candidate_outputs/` or `spec/archive/`. Check candidates by sha.
- **DO NOT** edit `tests/fixtures/`, or delete the old GFN2 fixture.

## Proof contract

- [ ] Each `job run` line with its exit, wall and peak memory, resubmits included.
- [ ] The start → end record per TS, with its timestamp.
- [ ] The seven stop rules, each with the number that cleared it.
- [ ] V1's value and verdict; V2's and V3's values; the four faces; the S_N2 barriers and frequencies against v0.10.5's.
- [ ] The staging check: its last line, its exit and the number of references. The list of Ir files committed.
- [ ] The suite with the SI: **the number of Ir and NHC skips, which is 0.**
- [ ] The candidates commit, the bundle manifests, the acceptance records and their sha256s.
- [ ] The Phase 3 body's path.
- [ ] ruff, the ruff format oracle, mypy, pytest and the scrub, each with command and exit.

## Source material

- Mission SPEC §5 (H-1, M-4, L-5, L-6; H-3 of the external-SI review) and §7 (R-1, R-2, R-4, R-10, R-11, R-13). ADR-0099, ADR-0110.
- `<ext-si>/L1R_RUN.md`, `<ext-si>/evidence/staging_check.py`.
- Slice 06: the four-TS plan and the tutorial's warnings.
- Slice 03's case directory and `measurements/`.
- `missions/release-0.10.3/slices/04-ru-e2e-phase3/` and `missions/release-0.10.5/slices/03-sn2-case-run/` (the shape).
- `tests/e2e/case_ts_review.py`, `tests/e2e/acceptance_record_case.py`.

## Intent visual

N/A. The advisor builds the Phase 3 page from this slice's body.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slices 01 and 02 (OPR.0.10.6.1, OPR.0.10.6.2), audited.
- Slice 03 (OPR.0.10.6.3): the case.
- Slice 06 (OPR.0.10.6.6): L1_R in the plan, V2 and V3 as rows.
- Slices 07 and 08 (OPR.0.10.6.7, OPR.0.10.6.8), audited: the external SI and the C–H window.
