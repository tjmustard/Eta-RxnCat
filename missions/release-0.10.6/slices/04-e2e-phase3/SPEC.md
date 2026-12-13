---
id: OPR.0.10.6.4
slice: 04-e2e-phase3
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The shipped Ir tutorial runs on UMA and V1 reads pass inside its window; both S_N2 plans run again on fresh stores, the GFN2 one now with a barrier; the candidates and the Phase 3 body go to TJ with one line per fresh TS."
depends_on: [OPR.0.10.6.1, OPR.0.10.6.2, OPR.0.10.6.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_integration
parent: null
hacf_touches: ["tests/candidate_outputs/v0.10.6/**", "docs/prd/v0.10.6/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0027, ADR-0094, ADR-0103, ADR-0107, ADR-0109]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the heavy runs (Ir, and the S_N2 case again) and the Phase 3 row

`depends_on`: slices 01, 02 and 03 (OPR.0.10.6.1 to .3). Node: `eta_rxncat_integration`, for the E2E runs; the committed
record touches `eta_rxncat_scaffold` (`docs/prd/`). No `src/` change. Heavy: three engine runs through the host line
(SR-2).

## Intent

Run the shipped Ir tutorial on UMA for the first time, and run both S_N2 plans again now that the face check is fixed.
Then give TJ what he needs to confirm or reject each new TS.

**One exact expected result per TS.** Anything else is stop-and-report.

| Run | TS | Expected |
|---|---|---|
| Ir, UMA | L2_S, L2_R, L1_S | Exactly one member each |
| Ir, UMA | L1_R | Not in the plan. No node, no outcome |
| S_N2, GFN2 | `ts` | One member, with a barrier. v0.10.5 refused it `seed:face_undetermined` |
| S_N2, UMA | `ts` | 14.202 kcal/mol and −439.2 cm⁻¹, as in v0.10.5 |

**The Ir gate.** V1's row must read `pass` inside [2.4, 4.6] kcal/mol. The tutorial runner accepts
`unconfirmed_not_gated` as no problem, so check the verdict yourself: any other word than `pass` is a failure (H-1). eta's
earlier relaxed value is +3.492.

**The Ir values to expect** (12-12, not tuned to):

| TS | Signed overlap | Highest other real mode | C–H / Ir–H scores | RMSD to SI (Å) | Frequency (cm⁻¹) |
|---|---|---|---|---|---|
| L2_S | 0.517 | 0.393 | 0.547 / 0.210 | 0.116 | −405.6 |
| L2_R | 0.510 | 0.406 | 0.533 / 0.208 | 0.126 | −388.9 |
| L1_S | 0.555 | 0.385 | 0.595 / 0.209 | 0.091 | −416.6 |

**The S_N2 runs.** Use a fresh store for each plan, so nothing is read back from v0.10.5. The GFN2 number is report-only;
resolve's v0.10.5 prototype gave 10.60 kcal/mol.

### Stop and report

Report the numbers to the lead and change nothing:
1. An Ir TS gives no member, or more than one.
2. V1's row is not `pass`.
3. An Ir TS has a signed overlap below 0.50, a bond score below 0.15, or another real mode above 0.42. The check itself is 0.45;
   outside 0.42 to 0.50 it loses its basis (ADR-0094 item 2, R-1). L2_R has the least room, 0.010 and 0.014.
4. An Ir TS moved more than 0.25 Å RMSD from its SI structure, or more than 0.15 Å in C–H, Ir–H or H–H.
5. The S_N2 GFN2 `ts` is refused again, for any reason.
6. The S_N2 UMA barrier or frequency moves in the printed digits.
7. A timeout, a cap kill or an out-of-memory kill.

Never tune a value, and never run again for a better number (SR-8).

### The runs (SR-2)

- **Ir:** `--ram-mb 11776`. The host line wants 13,824 MB free for that, so expect exit 75, or 3 from the in-slot check.
  **Resubmit on either; never lower the number.** The 12-12 run of four searches took about 10 minutes. Timeout 2400 s.
- **S_N2 UMA:** `--ram-mb 11776`, the lead's number for this slice's UMA runs. **S_N2 GFN2:** `--ram-mb 4096`. Timeout 900 s
  each.
- Use `tests/e2e/test_case_studies.py -m e2e -k <case id>` for the tutorials, and `eta-rxncat run`, `summary` and
  `case compare` for the GFN2 plan, as v0.10.5's case slice did. Skips must be 0.
- **Order.** After each job read only its exit, wall and peak memory. Then run `case_ts_review.py` and write each TS's
  start → end record with a timestamp. Only then read the junit, the summary and the comparison.

### Candidates and the record

- Candidates go to `tests/candidate_outputs/v0.10.6/`, one directory per case and engine with its `ts_review/`, and are
  committed alone (SR-3). Replace the junit's host name.
- One review bundle per case, its manifest verified.
- `acceptance_record_case.py` writes a fail-closed record for each case under `docs/prd/v0.10.6/`. The two records need
  different file names. `K1g` must now have a value.

### The Phase 3 row

Write the body for the lead; the advisor builds the page. It has:
- **Five confirm/reject lines:** L2_S, L2_R, L1_S, S_N2 UMA `ts`, S_N2 GFN2 `ts`.
- **Columns for each:** both bond scores, the signed overlap with the highest other mode beside it, the share of the mode's
  energy in the declared core (all seven atoms) and in the three moving atoms (Ir, H, C), the distance moved from the start,
  and the frequency. For S_N2, give the core's share only.
- **L1_R, shown but with no line.** Show it from `measurements/L1_R.json`, labelled "measured on 12-13, not a fresh output",
  with TJ's words of that day: "All 4 Ir TSs look great. Even L1_R". Show V2 and V3 there too, labelled "measured once, not re-run
  by this case".
- **TJ's 12-13 words are not an answer here.** The three Ir TSs are fresh outputs and need their own lines.
- **What V1 covers:** one ligand pair. On UMA the sign differs between L1 and L2. That was measured once, is not a tested
  gate, and is not the paper's conclusion, which is S for both.
- **Whose number each one is.** +4.248, −1.226 and +5.474 (V1, V2, V3) are "derived from the SI's electronic energies", never
  "Paper" or "the paper's value". Beside V1 give the paper's own final free-energy figures: 0.9 for L2 and 0.1 for L1
  (article Table 1), and say that 0.9 lies outside V1's window. Copy the wording and the table from slice 03's tutorial.
- **The generated case page stays as it is.** Its column head is "Literature value", and V1's row reads class `derived` with
  the locator `SI geometry list: E(L2_R) - E(L2_S)`. That is correct, but it doesn't show the 0.9, so the Phase 3 page must.
  Don't change `src/` or edit a generated bundle.
- **The old GFN2 fixture does not go red.** TJ expected it to fail once the fix landed (12-10). Only the dump-stability
  test reads it, so it still passes. Say so, and ask whether to promote the new GFN2 output beside it.
- The S_N2 UMA candidates match v0.10.5's numbers, so ask whether he wants them promoted at all.

## 1. The Confidence Mandate

**Score: 9/10.**

- The three Ir TSs converged on this code path on 12-12, in 12 to 18 steps, from the same seeds and thresholds.
- Slice 01's tests take the GFN2 S_N2 saddle through the fixed check with a fake engine.

Residuals: the Ir plan as shipped has been bound, not run. Its GFN2 single point has not run on these structures.
The stop rules cover both.

## Mini-requirements

1. The Ir E2E: exit 0, skips 0, three members, V1 `pass`.
2. Both S_N2 plans on fresh stores: GFN2 gives a barrier, and UMA gives v0.10.5's numbers.
3. Each TS's start → end record, written before any gate is read.
4. Candidates committed alone, the bundles, and the fail-closed records.
5. The Phase 3 body, with five lines and L1_R from its record.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; record the Start sha.
- [ ] Set the environment (SR-2): `ETA_RXNCAT_XTB`, `TMPDIR`, `PYTHONFAULTHANDLER=1`. Check that the GFN2 engine answers.
- [ ] The Ir job; exit, wall and memory; TS review; records; then the gate.
- [ ] The two S_N2 jobs, the same way.
- [ ] Every stop rule checked by name, with its number.
- [ ] Candidates commit; bundles; acceptance records; scrub.
- [ ] The Phase 3 body. Commit named files; updater once; proof; hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** change a threshold, a window, a plan, a seed or a step budget.
- **DO NOT** run L1_R, or gate V2, V3 or any GFN2 value.
- **DO NOT** call V1, V2 or V3 the paper's values, or say the paper finds a reversal between the ligands.
- **DO NOT** read the junit, the summary or the comparison before the start → end records exist.
- **DO NOT** lower a reservation, pass `--gpu`, or treat 75 or 3 as a verdict.
- **DO NOT** promote, or read `tests/candidate_outputs/` or `spec/archive/`. Check candidates by sha.
- **DO NOT** edit `tests/fixtures/`, or delete the old GFN2 fixture.

## Proof contract

- [ ] Each `job run` line with its exit, wall and peak memory, resubmits included.
- [ ] The start → end record per TS, with its timestamp.
- [ ] The seven stop rules, each with the number that cleared it.
- [ ] V1's value and verdict; the S_N2 barriers and frequencies against v0.10.5's.
- [ ] The candidates commit, the bundle manifests, the acceptance records and their sha256s.
- [ ] The Phase 3 body's path.
- [ ] ruff, the ruff format oracle, mypy, pytest and the scrub, each with command and exit.

## Source material

- Mission SPEC §5 (H-1, M-4, L-5, L-6) and §7 (R-1, R-2, R-4, R-10).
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
