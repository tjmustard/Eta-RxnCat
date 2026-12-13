---
id: OPR.0.10.6.3
slice: 03-ir-case-data-tutorial
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The Ir case (Faiges 2021) ships offline: four structures, a three-TS UMA plan with V1 as its only gate, the measured record of L1_R with V2 and V3 shown from it, and a tutorial that runs verbatim on the fake engine."
depends_on: [OPR.0.10.6.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/**", docs/tutorials/ir-ps-hydrogenation-faiges2021.md, tests/unit/casestudy/test_ir_case.py, tests/unit/casestudy/test_ir_tutorial.py, tests/unit/casestudy/test_case_dump_pins.py, tests/unit/test_dump_stability.py, tests/unit/orchestrator/test_shipped_plan_keys_v0106.py, README.md, docs/licence-inventory.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0040, ADR-0093, ADR-0094, ADR-0102, ADR-0103, ADR-0109]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the Ir case: data, plan, L1_R's record and the tutorial (offline)

`depends_on`: slice 01 (OPR.0.10.6.1), audited. Node: `eta_rxncat_species_runner`, which owns the case files and the
plan-key pins. The tests touch `eta_rxncat_casestudy` and the docs touch `eta_rxncat_scaffold`. No `src/` change. CPU
only: no engine run and no heavy job.

## Intent

A user runs the Ir tutorial and sees eta's ΔΔE‡ for the Ir/L2 pair beside the value derived from the paper's SI
energies, and the paper's own final figure. They can tell what Faiges 2021 reports from what we derived. They also read
how L1_R was found and why nothing gates on it. This slice ships everything but the real runs, which are slice 04's.

**State (12-13):** built, then failed its audit, 1 of 5. The code, data and numbers are right; three statements about the
paper were wrong, and this spec caused them. The text below is corrected. The work left is "Fix round 1" in §3.

**The science.** Migratory insertion, the step that sets the product's hand in the Ir-catalysed hydrogenation of a
trisubstituted olefin, (E)-1-(but-2-en-2-yl)-4-methoxybenzene. All four TSs are C56H65IrO4PS, 128 atoms,
charge +1, singlet. One hydride moves from Ir to carbon. Source: Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. *Organometallics* **2021**,
*40*, 3424–3435, DOI 10.1021/acs.organomet.1c00450.

**What TJ decided (mission SPEC, "TJ decisions").**
- V1, the Ir/L2 pair, gates on [2.4, 4.6] kcal/mol (Q-L3). It is the only gate (Q-L6).
- The checks are 0.45 (signed overlap) and 0.15 (bond score) for L2_S, L2_R and L1_S (Q-L1).
- L1_R is reported, not gated (Q-L6).

### The case directory

`tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/`, `family: rh_ir`:

| Path | Content |
|---|---|
| `case.yaml` | Four structures, V1 to V3 as cited values, one comparison |
| `SOURCES.md` | Licence, attribution, transcription, what changed, the two attempts in short |
| `graph/ir.graph.yaml`, `plans/uma.plan.yaml` | Three TSs: L2_S, L2_R, L1_S |
| `xyz/*.xyz` | The four SI structures |
| `measurements/V1.json` | V1's gate basis |
| `measurements/L1_R.json` | L1_R's record, and V2 and V3 |
| `measurements/L1_R/` | `scan.json`, `verdict.json`, `start.xyz`, `saddle.xyz` |

**Inputs.** Resolve put them in `<planning>/slice03-inputs/`, with `SHA256SUMS`. Run `sha256sum -c` first; a mismatch is a
stop. `prototype/` holds resolve's throwaway case, plan and graph. They bind and check clean, but their text fields are
placeholders. Copy the plan and the graph; write `case.yaml` properly.

### Structures (0-based, SI order)

| Id | SI name | Product | SI energy (hartree) | Forming | Breaking | Core | xyz sha256 starts |
|---|---|---|---|---|---|---|---|
| L2_S | TSL2/re+/MIA/SulfurR | S | −3318.44791578 | 51–95 | 48–51 | 48, 49, 50, 51, 90, 95, 96 | `5a54dcab` |
| L2_R | TSL2/si-/MIA/SulfurR | R | −3318.44114612 | 51–95 | 48–51 | the same | `d0a424a5` |
| L1_S | TSL1/re-/MIB/SulfurS | S | −3318.43427745 | 96–97 | 92–97 | 92, 93, 94, 95, 96, 97, 98 | `ff13bba2` |
| L1_R | TSL1/si+/MIB/SulfurS | R | −3318.43623051 | 96–97 | 92–97 | 92, 93, 94, 95, 96, 97, 126 | `a6120933` |

- **The core rule, written in `SOURCES.md`:** Ir, the moving H, every H perceived bonded to Ir, the carbon that receives
  H, and the olefin's other Ir-bonded carbon. A test computes it from each structure and compares.
- The SI's energy level is inferred, not printed beside the values: B3LYP-D3/6-31G*/LANL2DZ(Ir) with PCM
  (dichloromethane), electronic energy. Say "inferred".
- The energies were transcribed twice by you, independently, from the SI text (SR-7; the SI stays outside the repo).
- All four structures are in `case.yaml`. **L1_R is in no plan and no comparison** (lead ruling, 12-13).

### What the paper reports, and what we derived

Positive means S is favoured.

| ΔΔE‡ or ΔΔG‡, R − S, kcal/mol | L1 | L2 | Whose number |
|---|---|---|---|
| ΔΔG‡, the paper's final level, as the article prints it (Table 1, p. 3425) | 0.1 | 0.9 | Reported |
| The same level in the SI (Tables S4 and S6, second column) | 0.0 | 1.2 | Reported |
| ΔΔG‡, B3LYP-D3 (the same tables, first column) | −1.7 | +3.2 | Reported |
| ΔΔE‡, B3LYP-D3, electronic | −1.226 (V2) | +4.248 (V1) | **Derived:** our subtraction of the SI geometry file's energies |
| ee, calculated (article Scheme 1, p. 3426; SI Tables S5 and S7) | 3% S | 70% S | Reported |
| ee, experiment (the same places) | 2% S | 63% S | Reported |

- The paper concludes S for both ligands and reports no reversal between them.
- The sign for L1 depends on the level. The SI's electronic energies, the paper's own B3LYP-D3 free energies and UMA
  favour R. The paper's final level and its experiment give S, by very little. Never write that the sign change is only
  in the electronic energies.
- The final level is PBE-D2/6-311G* single points on B3LYP-D3/6-31G* geometries, quasi-harmonic, 298.15 K. The SI's 0.0
  for L1 has a footnote: 0.01. Give the article's 0.1 and 0.9 as the paper's final figures, and the SI's beside them.
- The paper's tables list each TS relative to the lowest one. R − S is read from the rows of our four TSs: `L1_R` is
  TSL1/si+, `L1_S` TSL1/re−, `L2_R` TSL2/si−, `L2_S` TSL2/re+.
- The reported figures go in as cited text with their locators, not as case values (T-12). `case.yaml` doesn't change.

### Derived values and the one comparison

These three are ours, by subtracting the SI geometry file's electronic energies. The paper prints none of them.

| Literature id | ΔΔE‡ (R − S), kcal/mol | From | Confirmation |
|---|---|---|---|
| V1 | +4.248 | L2_R − L2_S | confirmed 2026-12-13, ref `Q-L3` |
| V2 | −1.226 | L1_R − L1_S | unconfirmed |
| V3 | +5.474 | V1 − V2 | unconfirmed |

- One comparison, id `V1`: plan `uma`, `node_difference` from L2_S to L2_R at level `uma`, `energy: e`, a window
  gate [2.4, 4.6] with margin 1.0 and basis `measurements/V1.json`.
- The basis holds eta's own two values, +3.567 (at the paper's geometry) and +3.492 (relaxed), with their stored
  energies. A test recomputes both.
- **No comparison row for V2 or V3.** A row on a node the plan lacks passes `case check` and then always reads
  `missing`. A test asserts that the comparison ids are exactly `V1` and that none names L1_R.

### The plan

`prototype/uma.plan.yaml` as it stands:
- Level `uma`: `uma_direct`, `uma-s-1p2p1`, high-precision, `cuda`, P-RFO at its defaults (`optimizer_options: {}`).
- Level `gfn2_alpb_ch2cl2`: a GFN2/ALPB(CH₂Cl₂) single point, report-only.
- Seeds only, `topology_policy: report`, `expected_face: null`, no orientation centres, no reactants.
- 0.45 and 0.15 on each of the three TSs.

Plan comment:
- The thresholds are a regression guard from eta's own modes (ADR-0103), not evidence for the paper.
- L1_R is left out because no check value is valid for it; see `measurements/L1_R.json`.

### L1_R's record (`measurements/L1_R.json`)

One JSON file with plain-text notes beside the numbers. It holds:

1. **What it is.** "Measured once, on 12-13. Not re-run by this case." eta `18a65a4`, UMA `uma-s-1p2p1`. The sha256 of
   every source file, and of the scripts that made the start (from `<planning>/m1b/SHA256SUMS`). The scripts are not
   committed.
2. **Attempt 1 (12-12), failed.** From the paper's geometry, with a looser first pick (0.30) and 300 steps:
   `seed:ts_search_failed:mode_lost` after 75 recorded frames. The highest frame was 218.2 kcal/mol above the start and the
   last 139.0. At default settings the paper's geometry gives `no_reaction_mode` (best pick 0.347). Add the L-2 line: the
   rule asked for the picked mode's eigenvalue and overlap and the runner-up's; the failure record holds none of
   them; the verdict rests on item 1 and stands.
3. **Attempt 2 (12-13), passed, 14 of 14.**
   - **The start was made by eta,** because the paper's geometry has no reaction mode on UMA. The forming C96–H97 was
     stretched from 1.25 to 1.90 Å in steps of 0.05, out and back, relaxing everything else on UMA (restraint 1.0
     hartree/bohr²). All 28 points converged. The search started from the top of the outward sweep (C–H 1.40 Å,
     overlap 0.677). The hump is about 0.8 kcal/mol, which is not a barrier height.
   - **The result:** 8 steps, one imaginary mode at −244.2 cm⁻¹, bond scores 0.478 (C–H) and 0.217 (Ir–H), 0.092 Å
     from the paper's geometry, the paper's face, no spectator bond changed.
   - **The rule was written before the run.** Two kinds of limit were looser than in attempt 1. The three distance bands
     reached further: C–H by 0.065 Å, Ir–H by 0.023, H–H by 0.027. And "every other mode ≤ 0.42" became "0.08 below the
     reaction mode". Three checks were new: the core RMSD, Ir–C and the face. The saddle found also meets attempt 1's
     limits on both; a test shows it.
   - The control on L2_S passed first, 9 of 9.
4. **Why it has no check value.** Signed overlap 0.4737715. The next real mode, an Ir–H stretch at 1977 cm⁻¹, has 0.3937682.
   The gap is 0.0800033 against the 0.08 needed, and run-to-run noise is about 0.00004. ADR-0094 item 2 allows 0.423768 to
   0.423772. Its rounding rule gives 0.40, which breaks its own 0.03 side. eta's default 0.50 refuses it.
5. **Two modes recorded but not counted (ADR-0109).** The "at least 0.03 above" limit counts only geometries with
   exactly one imaginary mode.
   - L1_R at the paper's geometry: 0.538 at 1517 cm⁻¹. Not counted: no imaginary mode there.
   - L1_S at the paper's geometry: 0.399 at 2063 cm⁻¹. Not counted: two imaginary modes there (−444 and −145 cm⁻¹).
6. **What it does not show.** The insertion mode is not clearly separate from the Ir–H stretch. Nobody followed the path to the
   two minima. ADR-0040 wants the paper's geometry to pass the mode check, and L1_R's does not.
7. **TJ's verdict on the modes,** dated 12-13, with his words: "All 4 Ir TSs look great. Even L1_R". Label it a visual
   verdict on the modes, not a Phase 3 answer.
8. **V2 and V3,** with the stored energies behind them:

| ΔΔE‡ (R − S), kcal/mol | Derived from the SI's electronic energies | UMA at the paper's geometry | UMA relaxed |
|---|---|---|---|
| V2 | −1.226 | −1.399 | −0.788 |
| V3 | +5.474 | +4.966 | +4.280 |

The JSON key of the first value column is `derived_from_si_electronic_energies`, never `paper`.

`pm1.<id>.result.json` holds the energies at the paper's geometry (`structures.<id>.mult1.E_hartree`).
`m1.summary.json` holds the three relaxed ones (`runs[0].node_energies`), and `verdict.json`'s run gave L1_R's:
−3317.680854729714 hartree.

### Licence (SR-7)

- The article is CC BY 4.0 (Crossref and OpenAlex, read by the architect on 2026-12-04 and 2026-12-12). The article
  prints only "© 2021 The Authors", and the SI states no licence. `SOURCES.md` says all three. Re-read the Crossref record
  yourself before you copy a coordinate, and record it in the proof.
- **Duties:** attribution, the licence link and a note of changes. The change note says:
  - 4 of 67 structures extracted, line endings changed from CRLF to LF, header lines normalised;
  - `start.xyz` and `saddle.xyz` are adapted from the paper's L1_R geometry, by relaxation on UMA.
- `docs/licence-inventory.md`, "Third-party data": add the Ir row and the missing Parthiban 2001 row.

### The tutorial (`docs/tutorials/ir-ps-hydrogenation-faiges2021.md`)

The shape is `charged-sn2.md`'s: five runnable blocks (check, run, summary, compare, bundle), run verbatim by an
offline test. It also says, in plain words:
- **What V1 covers:** ΔΔE‡ between two TSs the paper names, for one ligand. The window comes from eta's own values, so a
  pass is a regression check, not agreement with the paper. It is not an ee.
- **What the paper reports, and what we derived.** The table above, with its locators, and the DOI and Grimme 2012 cited
  beside the free energies. It says that +4.248 is our subtraction of electronic energies, that the paper's own final
  figure for the same pair is 0.9, and that 0.9 is a free energy at another level and lies outside V1's window.
- **The ligand effect is not a tested gate.** The paper concludes S for both ligands, more strongly for L2. On UMA's
  electronic energies, measured once, L1 favours R (V2 −0.788) and L2 favours S (V1 +3.492). The SI's electronic energies
  and the paper's B3LYP-D3 free energies show the same signs; its final level and its experiment don't. A table gives V2
  and V3, labelled "measured once, not re-run by this case", with V3 described as our number.
- **L1_R's story:** every attempt and how it ended, the start eta made, how close the two modes are, and the record's path.
- What the GFN2 single point is for, and that it gates nothing.
- The two refusals a user may meet: `charged_ts_sampling_not_supported_v0105` and `open_shell_run_not_supported_v0105`.

## 1. The Confidence Mandate

**Score: 9/10.**

- Resolve bound the three-TS plan and ran `check_case` on a throwaway case with this shape: no finding (12-13).
- Resolve recomputed every V value from the stored energies, and the 0.538, 0.399 and 0.3938 with their frequencies from the
  stored Hessians.
- The pattern has shipped four times.

Residual: the pins listed below are from reading, not from a run.

## Mini-requirements

1. The case directory as above. `eta-rxncat case check` exits 0.
2. `measurements/L1_R.json` holds all eight points. `measurements/V1.json` is the gate's basis.
3. The plan binds at charge +1 with three TSs, and L1_R is in no plan and no comparison.
4. The tutorial, run verbatim offline with exit 0 and every row present.
5. README References holds Faiges 2021, and the licence inventory has both rows.
6. The new pins, and no existing pin moved.
7. The tutorial and `SOURCES.md` separate what the paper reports from what we derived, and both give its final figures, 0.9
   (L2) and 0.1 (L1), beside +4.248 and −1.226. No shipped text says the paper finds a reversal, labels V1 to V3 as the
   paper's, or calls the olefin tetrasubstituted.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha; `sha256sum -c` on the inputs.
- [x] Re-read the Crossref licence record. Then copy the structures; write `SOURCES.md`.
- [x] `case.yaml`, graph, plan, `measurements/`; `case check` exit 0.
- [x] `tests/unit/casestudy/test_ir_case.py`:
  - the sha256 of each structure, and the core rule computed from each;
  - the three paper values from the SI energies, and the six UMA values from the stored energies (to 0.001);
  - V1's window, margin and confirmation; V2 and V3 unconfirmed with no comparison row; L1_R in no plan;
  - the plan binds at +1; a sampled plan and a triplet plan are refused with the two codes above;
  - L1_R's allowed range has no multiple of 0.05, and the saddle's C–H, Ir–H and H–H, measured from `saddle.xyz`, are
    within 0.15 Å of `xyz/L1_R.xyz`'s;
  - the label "measured once, not re-run by this case" is in the record and the tutorial.
- [x] The tutorial and `tests/unit/casestudy/test_ir_tutorial.py` (models: `test_ru_tutorial.py`, `test_sn2_tutorial.py`).
- [x] New pins, additions only: `CASE_DUMP_SHA256` (`test_case_dump_pins.py`); a `PLAN_SHA256_V0106` inside
  `LATER_PLAN_SHA256` (`test_dump_stability.py`); one row in `PINS` (`test_shipped_plan_keys_v0106.py`, which reads
  every plan under `tests/e2e/data`).
- [x] README References; the two licence-inventory rows.
- [x] Oracle (CPU suites through the line, 4096 MiB); commit named files; updater once; proof; hand back.

### Fix round 1 (audit FAIL 1 of 5, 12-13): text and tests only

- [ ] Progress `executing`, with the new Start sha. Read each reported figure in the article and the SI yourself before you
  write it, and record what you read, with its locator, in the new proof. Resolve's reading is the table above.
- [ ] The tutorial, `docs/tutorials/ir-ps-hydrogenation-faiges2021.md` (lines at `798cb34`). Leave the five runnable blocks as
  they are.
  - Line 8: the olefin is trisubstituted. Name it.
  - Lines 37 to 40: replace the reversal paragraph with the two bullets above ("What the paper reports", "The ligand
    effect").
  - Line 42: the column "Paper" becomes "Derived from the SI's electronic energies".
  - Line 116: +4.248 is derived from the SI's electronic energies; add the paper's own 0.9 in the same paragraph.
  - Lines 229 to 230, "Electronic energies only": give the paper's final figures, 0.9 and 0.1.
- [ ] `SOURCES.md`.
  - Line 3: the olefin is trisubstituted.
  - "The energies": head the value table as derived by us, and add the reported figures with their locators.
  - Lines 65 to 66: name the final level and give 0.9 and 0.1.
- [ ] `measurements/L1_R.json` point 8: rename the key `paper` to `derived_from_si_electronic_energies`. No number changes.
- [ ] `tests/unit/casestudy/test_ir_case.py`:
  - rename `test_the_paper_values_are_the_si_energies_differences`, and its docstring, to say "derived";
  - the new key holds `case.yaml`'s V2 and V3, and the key `paper` is gone;
  - the tutorial and `SOURCES.md` each hold the two final figures in the L1 and L2 cells of one table row naming Table 1, hold
    "trisubstituted", and hold neither "tetrasubstituted" nor "opposite hands";
  - optional, one assert each: `L1_R.json`'s −244.2 against `verdict.json`'s `freq_cm1`, and the label beside both the V2/V3
    table and the L1_R section of the tutorial.
- [ ] Sweep the case directory, the tutorial, the README and the licence inventory for "the paper's" beside a derived value.
- [ ] Oracle; commit named files; updater once; a new proof file (leave `proof/01-builder.md` as it is), with V1 to V3 called
  derived; progress `executed`; hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** run an engine, or search for L1_R again.
- **DO NOT** put L1_R in a plan or a comparison, or give it a check value. **DO NOT** gate V2 or V3.
- **DO NOT** re-pin an existing plan, case or key. An old pin that moves is a stop.
- **DO NOT** commit the SI, its file name, its prose, a figure or a PDF. **DO NOT** commit the scan scripts.
- **DO NOT** write "enantioselectivity" for V1, or say the case tests the ligand effect.
- **DO NOT** call V1, V2 or V3 the paper's values, or say the paper finds that the ligands prefer opposite hands.
- **DO NOT** change `case.yaml`, the plan, the graph, the window or a number in the fix round. `CASE_DUMP_SHA256` and the
  plan pins must not move.
- **DO NOT** change `src/`, `COUNTS`, the README status or the Roadmap (slice 05).
- **DO NOT** put a queue id or a home path in a file. Cite TJ by date.

## Proof contract

- [x] The input check, and the licence record as read (URL, date, the field).
- [x] `case check`: command and exit.
- [x] The table of nine V values: recomputed against stated.
- [x] The pins added, and the diff showing no existing pin changed.
- [x] The offline tutorial test's result.
- [x] ruff, the ruff format oracle, mypy, pytest and the scrub, each with command and exit.
- [ ] Fix round 1: each reported figure as the builder read it, with its locator; the sweep's result; no pin moved; the
  oracle again, each with command and exit.

## Source material

- Mission SPEC: "L1_R: found, but with no valid check value", §5 and §6. ADR-0040, 0093, 0094, 0103, 0109.
- `<planning>/slice03-inputs/`, `<planning>/M1B_PLAN.md`, `<planning>/M1_VERDICT.md`, `<planning>/IR_GE_VALUES.md`.
- `docs/case-studies/POLICY.md`; the S_N2 and Ru case directories and their tests.

## Intent visual

N/A. The page is slice 04's, built by the advisor.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 01 (OPR.0.10.6.1), audited.
