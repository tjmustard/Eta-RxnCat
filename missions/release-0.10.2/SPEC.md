---
id: OPR.0.10.2
mission: release-0.10.2
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope mission create)"
created: "2026-12-04"
intent: "eta v0.10.2: the NHC catalyst-family case study on the released v0.10.1 case-study harness. The case is the stereo-determining Michael addition of Wang, Qu, Wei & Lan 2020 (homoenolate M4 + aminochalcone R2 -> TS5RR / TS5SS; 104-atom neutral TSs). It ships as case data, a tutorial, an E2E that runs the tutorial and a review page, with two small test-side tools and one small src fix (replan 1: a seeds-only TS ensemble builds no relabelling table)."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.2 — NHC Case Study (homoenolate Michael addition, Wang et al. 2020)

## Intent

eta v0.10.2: the NHC catalyst-family case study on the released v0.10.1 case-study harness. The case is
the stereo-determining Michael addition of Wang, Qu, Wei & Lan, *J. Org. Chem.* 2020 (homoenolate M4 +
aminochalcone R2 → TS5RR / TS5SS; 104-atom neutral TSs). It ships as case data, a tutorial, the existing
parametrized case E2E running that tutorial, and a review page, with test-side tools only and no `src/`
change except the version. **Replan 1 (2026-12-05, R19–R21, T8):** one ~10-line `src/` fix is added in slice
04 (TJ Q-H1 B), because the planned heavy run stopped on a product bug, not on the chemistry.

**Base.** `main` = `origin/main` = tag `v0.10.1^{}` = `d3df4ca`, branch `feature/eta-rxncat-v0.10.2`.
Not stacked. Version files say 0.10.1 at `d3df4ca`; slice 03 bumps them to 0.10.2. Every code fact below
was re-derived by resolve at `d3df4ca` (2026-12-04). Line numbers marked `~` drifted by a few lines from
the draft's; a slice that finds a cited line moved re-derives it from the file and says so in its proof.

**Inputs (sha256 checked by resolve before compile):**
- Draft_PRD rev 1 `8864bbed…f252` (architect, 2026-12-04; written under TJ's Q-E5 A, Q-E6 B, Q-E7 A);
- CONFLICTS_rev1 `df3763ad…2057` (every change from rev 0 and why);
- RedTeam_Report rev 1 `dec1fab9…7a11` (0C/1H/4M/8L; agrees with 3 slices);
- context only: rev 0 Draft `077edc1a…`, rev 0 red team `6b00ea98…`, and the lead's rev 0 rulings.
  Every rev 0 finding is closed or carried into rev 1 (red team table "Rev 0 findings").

The Draft and the rev 1 report are archived by this compile (NOTES.md names both paths and hashes). Slice 03
exports both (R18).

**Lore.** `hyper_lore.py list --json` (2026-12-04): 90 nodes, 49 CANON, 35 PROPOSED, 5 SUPERSEDED, 1
RETIRED. This mission obeys every CANON node. The ones it leans on are in `lore_refs`:
- ADR-0003 strict models; ADR-0010 / ADR-0014 no new core dependency;
- ADR-0019 engine markers, skip-to-fail; ADR-0026 thermo from eta's Hessians, qRRHO;
- ADR-0027 record slice, gate, verdict slice; candidates-only commits;
- ADR-0035 TS identity = imaginary-mode overlap, phase and forming distance;
- ADR-0036 one perceiver; ADR-0040 1 kcal/mol margin; ADR-0047 GFN2 gates no window; ADR-0049 RunData v1.

PROPOSED context only: ADR-0074 (topology audit), ADR-0078 (frozen atoms), ADR-0085 (identity rule),
ADR-0089 (literature-value policy), ADR-0090 (a case = a seeds-only case directory). The mission obeys
them anyway.

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Go | TJ 12-04 ~23:00Z; advisor under TJ's delegation, 22:42Z | "v0.10.2 stays first"; "Build v0.10.2 once rev1 passes red team." | This compile (the red team passed rev 1). |
| Q-E1 | 12-01 | "A: JOC 2020, 4 structures (Rec)" | Case = M4, R2, TS5RR, TS5SS. |
| Q-E2 | 12-01 | "A: Apply default (Rec)" | v0.10.1 Q-D2 A data rule: coordinates + cited printed lines only. |
| Q-E3 | 12-01 | "A: Only ddG‡ (Recommended)" | Only ΔΔG‡(SS − RR) on UMA may gate; a window only if it clears the 1 kcal/mol margin; anchor L4. |
| Q-E5 | 12-04 23:02Z | "Gate on relaxed pair (Rec)" | K1 sign gates on eta's relaxed TS5RR / TS5SS. The Phase 3 page gives the H86 O→N proton move its own clearly labelled panel, with both geometries and the distances. TJ reviews remotely 12-06 → 12-12. |
| Q-E6 | 12-04 23:02Z | "Keep as future Planned item (Rec)" | Yu et al., JPCA 2025 becomes a new Planned Roadmap line (a possible second NHC case, after v0.10.4's charged species). The v0.10.2 Built line cites only Wang 2020 and Fu…Chi, Angew 2014. |
| Q-E7 | 12-04 23:02Z | "Assume G09 defaults, labelled (Rec)" | 298.15 K and 1 atm, labelled "assumed, not printed" in SOURCES and the tutorial. L6′ 5.289 (1 M) is report-only. |
| Seeds | 12-04 page | "Geometry looks good but needs vibrations to be sure." (all v0.10.2 lines `unsure`) | Provisional accept; Phase 3 shows each TS's imaginary frequency and mode. |
| Q-C8 | v0.10.0 | every Phase 3 row lists each gated TS: id, imaginary frequency, bond-distance changes along the mode, xyz/mode paths, an empty confirm/reject column | R14, R16. |
| Citations | TJ 12-04 | when an item moves Planned → Built in the README, its citations move with it, citing the papers actually used | R17 (slice 03). |
| Standing | culture | core MIT/BSD only; `PRDs/` read-only; verified DOIs only; any ΔG cites Grimme 2012 (DOI 10.1002/chem.201200497); never commit PDFs; scrub gate; Phase 3 is TJ's, never promote; clean room; never read `spec/archive/` or `tests/candidate_outputs/` | SR-1…SR-7. |

| Q-H1 | 12-05 ~04:05Z (replan 1) | "B: small product fix (Rec)": build the relabelling table only when there is something to compare with the seed; a new audited slice with one high-symmetry unit test and no change to any value, plan or tolerance; slice 02 then reruns from its start under the same stop rules; the broader heavy-atoms-only fix goes to v0.11.0. "Agree: rerun is fine (Rec)": a run that produced no value because of a bug may be rerun once the bug is fixed, with the same stop rules; not to get a better chemistry result. TJ also asks that the scope change (~10 lines of product code) be recorded in the CHANGELOG. | R19–R21, T8; slices 04, 02, 03. |
| Phase 3 | 12-05 ~07:58Z (page db doc `verdicts/nhc-v0102-phase3` v4) | "NHC TS done": all three TSs confirmed (UMA TS5RR, UMA TS5SS, GFN2 TS5RR report-only); promotion A (all 43 candidates of `fc4a936`, committed as `048cffb`, `tests/fixtures/v0.10.2/`). | R22 (slice 03). |
| Q-O1 | 12-04 23:30Z | "Ru, charged, Ir, Pd, Yu, Ni (Rec)": v0.10.3 Ru, v0.10.4 charged-species support, v0.10.5 Ir, v0.10.6 Pd, v0.10.7 Yu 2025, v0.10.8 Ni (stretch). | R22 (slice 03, the Roadmap order). |
| Q-R1 | 12-05 00:02Z | "v0.10.9, full A/B/C (Rec)": Rh (Mustard, Wender & Cheong, *ACS Catal.* 2015) is v0.10.9, after Ni. | R22 (slice 03, a new Planned line). |
| Q-RM1 | 12-05 01:25Z | "In TS; eta imports later (Rec)": the TS-finding ideas live in the sister project Eta-TSOpt; eta's Roadmap gets one line. | R22 (slice 03, one unversioned Planned line). |

No new TJ question is opened by this compile, by replan 1 or by the amendment (R22).

## 1. Introduction & Goals

**Problem.** The roadmap promises one catalyst-family case study per point release. v0.10.1 built the
harness and ran the first family (CPA). v0.10.2 is the second family and the first to *only use* the
harness. It also shows what the harness lacks for a bimolecular step and for the Q-C8 TS table.

**Solution.**
1. Case directory `tests/e2e/data/cases/nhc-michael-wang2020/`: four SI structures (pinned below),
   `case.yaml`, `graph/`, UMA and GFN2 seeds-only plans, SOURCES; PM record `docs/prd/v0.10.2/measurements/PM.json`.
2. Tutorial `docs/tutorials/nhc-michael-wang2020.md`. The existing parametrized `tests/e2e/test_case_studies.py`
   runs it (no new E2E file), and an offline bimolecular tutorial test proves it without engines.
3. Test-side tools: a generalized `tests/e2e/derive_case_pm.py` (G-1) and a generic case TS-review helper
   `tests/e2e/case_ts_review.py` (G-3, with G-2's start → end audit).
4. One heavy record slice with TJ's Phase 3 body, then the verdict.

**Audience.** TJ; the v0.10.3–v0.10.6 planners (the tools are reusable); users following the tutorial.

### Goals (each gated in §8)

- **G1 Data, tools, tutorial (slice 01).** Pins byte-equal; L4–L7, C1, C2 recompute; both plans bind;
  `case check` reports exactly one finding, `known_mismatch_unconfirmed: L2`, until TJ's early row (R-1);
  generalized PM script proven; TS-review helper and bimolecular tutorial proven offline.
- **G2 Heavy E2E + Phase 3 (slice 02).** Early row applied, `case check` exits 0, then the UMA tutorial E2E
  and the GFN2 plan with skips = 0. K1 read together with TS5RR's start → end record (H-1 stop rule).
  `ACCEPTANCE_RESULT.json` fail-closed; Phase 3 body with the Q-C8 TS table and the proton panel.
- **G3 Verdict (slice 03).** 0.10.2 everywhere, CHANGELOG, README (Case studies, References, the Roadmap
  citation rule), DISCREPANCIES, scrubbed design export with 0 PDF names, suites green; no heavy re-run
  (L-6, the v0.10.1 slice 07 precedent).

## 2. Confidence Mandate

**Score: 9/10.** The draft scored 8; resolve's pre-compile measurements (§5 "Resolve measurements") settle
its open items:

1. **The transcription is coordinate-identical to the precompute inputs** (M-R1: element order equal, digit
   strings equal, max |Δ| 0.0 Å, all four). So the 12-02 PM records apply to the pins as they are; no UMA
   re-run was needed.
2. **A2, M1 and the proton positions reproduce on the pins** (M-R2: output equal to the architect's
   `a2_check.json` / `m1_check.json`).
3. **Both plans bind offline with the bimolecular reactant key** M4 + R2 (M-R3), and a scratch `case.yaml`
   with the nested-`difference` ΔG‡, the `standard_state_shift` row and the sign basis passes `check_case`
   (M-R4, M-R5) except for one finding the draft did not foresee (R-1, resolved below).

What holds it below 10 is the H-1 risk, which no offline check can settle: K1's pass depends on the d3df4ca
scheduler path reproducing the precompute's proton move (PM2 ran the standalone P-RFO runner at eta
`e946532`). Slice 02 carries a stop rule for it, and TJ settles TS5RR's identity at Phase 3.

## 3. Scope

### In scope

1. **Slice 01 (offline):** independent re-transcription against the pins; the case directory; M1; the
   plans; PM.json from the generalized `derive_case_pm.py` (G-1, M-2); `test_nhc_case.py`;
   `case_ts_review.py` (G-2, G-3, L-4) with its offline test; the bimolecular offline tutorial test (M-3);
   the tutorial; README References; licence-inventory rows; the early transcription row body.
2. **Slice 02 (heavy; the record slice):** the early row applied to `confirmation` blocks; the UMA tutorial
   E2E; the GFN2 plan; the TS review; candidates; the bundle; the acceptance record; the Phase 3 body.
3. **Slice 03 (verdict):** release files, the README Roadmap citation move (and the v0.10.1 Built-line
   fix), DISCREPANCIES, the design export, the suites.

### Out of scope

- Any `src/` change except the version and slice 04's fix (R19, replan 1). Every other contract the case
  needs exists at `d3df4ca`.
- The broader automorphism fix (heavy-atom-only permutations for large non-metal graphs, needed by a
  *sampled* ensemble of a 100+-atom TS) and the latent case where `search_ts_samples`' own table (forming
  bonds dropped, so at least as many automorphisms) raises `DedupCappedError` uncaught after the ensemble's
  table passed: v0.11.0, the lead's note (replan 1).
- Yu 2025 (JPCA) data of any kind (Q-E1 A). Its only appearance is the new Planned Roadmap line (Q-E6).
- TS5RS, TS5SR, the chemoselectivity, the ω/N indices and the SI conformer table (Table S1). Seeds-only: no
  conformer search, openconf, ETKDG or CREST on any node.
- Implicit solvent on UMA, DFT, charged or open-shell runs, the GUI, HTE/C.
- **Notes the lead carries (mentioned here only):**
  - the G-2 product fix for v0.11.0, worded per red team M-1: "record, never exclude, a bond change within
    the TS's declared active set (case: nhc-michael-wang2020 TS5RR, H86 O69→N85); the NHC E2E is its
    regression";
  - L-7: ADR-0089's title says "measured-window" while POLICY.md allows a sign gate, a lore note for TJ;
  - the GFN2 100+-atom TS 1800 s P-RFO wall, for the polish list.
- The pinned-bounds ETKDG fix (TJ dropped it, v0.10.0 Q6 = A).

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a planner, I want the second family to be data, a tutorial and a page. | No `src/` change but the version and slice 04's fix (R19, replan 1). New Python is test-side only: `test_nhc_case.py`, `test_nhc_tutorial.py` (M-3), `case_ts_review.py` and its test, the `derive_case_pm.py` generalization and its synthetic-fixture test. All but the two per-case tests are reusable by v0.10.3–v0.10.6. | P0 |
| US-002 | As TJ, I want each NHC number traceable, dual-transcribed and confirmed by me. | R2, R3: pins below; page locators; verbatim one-line quotes; equal transcription pairs; the early transcription row. | P0 |
| US-003 | As TJ, I want each TS's vibrations, and the proton move, shown before I confirm it. | R14, R16: the TS table (Q-C8) and the labelled proton panel (Q-E5 A, H-1 (4)). | P0 |
| US-004 | As a user, I want a tutorial that explains why eta's number differs from the paper's, and why the relaxed pair favours RR. | R9: L1 vs L2 level, PCM vs gas, 1 atm vs 1 M (assumed defaults), the proton move with the 8.91 / 4.44 relaxation split, the C2 known mismatch (L-3 wording), the experiment gap; never "UMA reproduces the paper's sign" (H-1). | P0 |
| US-005 | As the lead, I want the fewest auditable slices. | 3 slices; ADR-0027's record/gate/verdict split kept (red team agrees). | P0 |
| US-006 | As TJ, I want the Roadmap to cite what was used. | R17 (slice 03), the five citation gates. | P0 |

## 5. Technical Specifications

### Finding dispositions (red team rev 1: 0C/1H/4M/8L; all taken as written, lead ruling 2)

| Id | Sev | Disposition | Carried by |
|---|---|---|---|
| H-1 | H | (1) K1 is named "UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in both)"; the phrases "UMA reproduces the paper's sign" and "as the paper does" never appear in the tutorial, page, CHANGELOG, README or SOURCES; (a) and (b) are stated with numbers. (2) §7 re-rates "TS5RR differs from PM2" to low–medium. (3) Slice 02 stop rule: read G-2's start → end record **before** judging K1; a K1 `fail`, or H86 left on O69, is stop-and-report, never tuned, never re-run. (4) The proton panel shows the 8.91 / 4.44 kcal/mol relaxation split, PM1's ΔΔE‡ −1.06 and the force caveat (PM1 TS max force 0.020 / 0.021 Eh/bohr). (5) PM.json, SOURCES and the tutorial name PM2 "standalone P-RFO (precompute runner, eta `e946532`)", never "the full pipeline". | R3, R9, R13, R16, §6, §7; slices 01, 02 |
| M-1 | M | v0.11.0 note to the lead (§3 Out of scope); CHANGELOG Known issues names it. | slice 03 R17 |
| M-2 | M | (a) CPA byte-equality is a **proof command** (builder and auditor run it; source sha256 list, output sha256, committed `PM.json` sha256); the generalized logic is unit-tested on small synthetic `result.json` / `MANIFEST.json` fixtures committed under `tests/`; no skipping test. (b) Distances come from geometry files (precompute inputs for PM1, `*.final.xyz` for PM2), SI 0-based; a non-numeric distance in a record is a `ValueError`. (c) A window is written per basis entry only for a window gate; `test_nhc_case.py` asserts K1 has none. | R6 (slice 01) |
| M-3 | M | New `tests/unit/casestudy/test_nhc_tutorial.py`: a two-reactant toy (`reactant_node_ids: [M4, R2]`) runs the NHC tutorial blocks offline with the fake engine, leaving `test_tutorial_runner.py` (CPA) unchanged. Its store feeds G-3's offline test. | R9 (slice 01) |
| M-4 | M | SR-2: "Exit 75 (queue) or 3 (in-slot hostcheck refusal) means re-submit, never a verdict; a chain also re-submits on 3 and wakes the lead." | SR-2 |
| L-1 | L | M-R4 used `check_case(..., readme=Path(...))` (resolve, done). Slices use `eta-rxncat case check <case.yaml>` (the README default: the nearest README with `### References`). | §5 Resolve measurements |
| L-2 | L | L6: `temperature_k 298.15`, `standard_state "1 atm"`; L6p: `298.15`, `"1 M"`, `delta_n: -1`; both labelled per Q-E7 A (proved in M-R4). | R3 |
| L-3 | L | Tutorial and SOURCES: "the SI states 6.9 and 11.5 and then uses 4.4 (18480 J/mol); 11.5 − 6.9 = 4.6; the SI does not say where 4.4 comes from". C2 stays the `known_mismatch` check. SOURCES may record the ≈ 298.0 K back-solve as an inference supporting Q-E7 A, never as a printed value. | R9, R10 |
| L-4 | L | `case_ts_review.py` adds one row per failed TS unit (node, template, level, `failed_reason`, empty `tj_verdict`); it computes H86's share of the mode's kinetic energy from the stored Hessian when one exists. | R7 |
| L-5 | L | Pins use line 2 = the structure id (below); the precompute input sha256s are not pins; M-R1 compared coordinates. | R2 |
| L-6 | L | Confirmed by the lead (ruling 3): per the v0.10.1 slice 07 precedent, the acceptance run is slice 02's (skips = 0 in the record); slice 03 runs no heavy E2E. | slice 03 |
| L-7 | L | Not mission scope; the lead carries a lore note for TJ. | §3 |
| L-8 | L | The GFN2 plan runs; its TS rows are labelled "expected `missing`" in the Phase 3 row and CHANGELOG ahead of the run; a converged GFN2 TS is reported, never gated (ADR-0047). The rerun's actual outcome differs (GFN2 TS5RR converged); the CHANGELOG states expected vs actual (R22). | R13, R16, R17, R22 |
| **R-1** | resolve | **New (M-R4).** With L2 a `known_mismatch` whose confirmation is `unconfirmed` until TJ's early row (R3), `check_case` returns exactly `known_mismatch_unconfirmed: L2`, so `eta-rxncat case check` exits 1 in slice 01; with L2 confirmed it returns `[]`. The draft's G1 "`case check` exits 0" cannot hold before the early row. Ruling: slice 01's gate is "exactly one finding, `known_mismatch_unconfirmed` on L2" (asserted in `test_nhc_case.py`); slice 02 R12 applies TJ's answer and `case check` exits 0 before any engine run. The tutorial's first block is `case check`, so the E2E cannot run earlier anyway. | R3, R8, R12 |

### Resolved trade-off log

| # | Decision | Why |
|---|---|---|
| T1 | 3 slices (01 data + tutorial + tools offline; 02 heavy record + Phase 3 body; 03 verdict) | Lead ruling 1; the red team agrees; ADR-0027 kept. |
| T2 | K1 = `sign` gate on L4 (`5.3395`), basis `PM.json` `values_kcal_mol.K1` = [PM1 +0.487, PM2 +3.548] | Q-E3 A, Q-E5 A; PM1 is within 1 kcal/mol of 0, so no window clears ADR-0040's margin. |
| T3 | Active set [3, 69, 71, 85, 86]; forming [[3, 71]]; no breaking bond; no `forming_window_angstrom` | A2 passes at the default C–C window at both geometries (M-R2). |
| T4 | Bimolecular barrier = nested `difference` (no `sum` formula) | Released A1 set; proved by M-R4. |
| T5 | M-3 as a new per-case offline tutorial test, not a rewrite of the CPA test | Smallest change; the CPA test stays byte-identical; the red team allowed either. |
| T6 | R-1: slice 01 gates "exactly `known_mismatch_unconfirmed: L2`"; slice 02 brings `case check` to exit 0 | M-R4 measurement; no TJ decision needed (the early row already asks for L2's confirmation). |
| T7 | The verdict runs no heavy E2E | L-6; lead ruling 3; v0.10.1 slice 07 precedent. |
| T8 | **Replan 1.** A seeds-only TS ensemble skips the relabelling table; every sampled ensemble builds it where it does today (not lazily at the first comparison), in a new slice 04 before slice 02's rerun | TJ Q-H1 B. Keeping the build point for sampled ensembles keeps today's `dedup_capped` outcome: deferring it would let `search_ts_samples`' own table raise uncaught first. Smallest fix; raising the cap (the builder's option A) would hold ~1.7 GB of permutations on a 386 MiB memory margin. |

### Requirements

**Slice 01 — data, tools, tutorial (offline)**

- **R1 Directory.** `tests/e2e/data/cases/nhc-michael-wang2020/`: `case.yaml` (`family: nhc`),
  `xyz/{M4,R2,TS5RR,TS5SS}.xyz`, `graph/nhc.graph.yaml` (ReactionGraph schema 1: M4 and R2 `reactant`,
  priority 1, templates in AddHs(SMILES) order via `orchestrator.run_plan.smiles_ordered`; TS5RR / TS5SS
  `transition_state` in SI order, `active_atom_indices` [3, 69, 71, 85, 86], `pathway: rr` / `ss`; edges
  M4 → TS and R2 → TS for both TSs; thermo `grimme_qrrho`, 298.15 K, 1 atm, 1 M as the CPA graph),
  `plans/uma.plan.yaml`, `plans/gfn2.plan.yaml`, `SOURCES.md`. Every index list is named SI order, 0-based.
- **R2 Transcription (POLICY R6).** Slice 01 re-transcribes from TJ's copies with POLICY.md R6 (bbox,
  mid-x split, 2.0 pt line grouping, footer `^S\d+$` dropped; never `-layout`) **without reading resolve's
  files**, and must match the pins below byte for byte; a mismatch is stop-and-report.
- **R3 Literature values and comparisons** as §5 "Literature values" and "Comparisons". Every row
  `confirmation: unconfirmed` until TJ's early row, including L2 (`check_status: known_mismatch`,
  `recomputed_value: "4.6"`), so `case check` lists exactly `known_mismatch_unconfirmed: L2` (R-1). Level
  strings: L1, L2, L3rr, L3ss, C1, C2 at the article's L2//L1 ("M06-2X-D3/6-311++G(2df,2pd)//M06-2X/6-31G(d,p),
  IEF-PCM(toluene)"); every SI energy, L4–L7 at L1 ("M06-2X/6-31G(d,p)/IEF-PCM(toluene)") with `conformers`
  "M06-2X/6-31G(d,p)/IEF-PCM(toluene), at the SI's TS5RR/TS5SS conformers" (never "gas phase"). K1's
  description says "UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in both)" (H-1 (1)).
- **R4 Plans.** `uma.plan.yaml`: level `uma` (`uma_direct` uma-s-1p2p1, `inference_settings:
  high-precision`, device cuda, optimizer geomeTRIC; P-RFO for TSs) and refine level `gfn2_alpb_toluene`
  (`xtb_subprocess` GFN2, ALPB toluene, single points, report-only). `gfn2.plan.yaml`: level `gfn2` gas,
  optimizer geomeTRIC, P-RFO `max_wall_time_s` at its 1800 s default. Both: `seeds_only_bool: true` on each
  species binding's `conformer_options` and in `ensemble_options`; TS bindings `forming_bonds [[3, 71]]`,
  `constrained_core [3, 69, 71, 85, 86]`, `reactant_node_ids [M4, R2]`, no `forming_window_angstrom`;
  `selectivity_kind: ee`; `topology_policy` default `gate`; comments as the CPA plans (provenance, order).
  Both bind offline (`bind_plan`); M-R3 proved the shape.
- **R5 M1.** M4 and R2 SMILES from the pinned geometry (`DetermineBonds(charge=0)`,
  `AssignStereochemistryFrom3D`), checked against `perceive_bonds` and `_check_atom_order`. Expected (M-R2):
  M4 `CC(C)(C)C[C@H]1CCC2=NN(c3ccccc3)/C(=C(O)\C=C\c3ccccc3)N21` (neutral dienol, one stereocentre, one
  component); R2 `Cc1ccc(S(=O)(=O)Nc2ccccc2C(=O)/C=C/c2ccccc2)cc1` (neutral). At the SI geometries H86 is
  bonded to O69 in TS5RR and to N85 in TS5SS. A mismatch is stop-and-report; never hand-edit.
- **R6 G-1, generalized `tests/e2e/derive_case_pm.py`** (stdlib only), per red team M-2:
  - arguments `--structures M4,R2,TS5RR,TS5SS`, `--basis <id>=<to ids>:<from ids>` (K1 = `TS5SS:TS5RR`),
    `--distances O69-H86,N85-H86,C3-C71` (SI 0-based), the gate kind per basis entry;
  - distances computed from geometry files (PM1: the precompute inputs; PM2: `*.final.xyz`), never from the
    record's `named_distances_*` (they are error strings in the NHC records); a non-numeric distance in a
    record raises `ValueError`;
  - `windows_kcal_mol` only for window-gate entries; K1 has none;
  - PM2 is named "standalone P-RFO (precompute runner, eta `e946532`)" (H-1 (5));
  - the CPA `docs/prd/v0.10.1/measurements/PM.json` re-derives **byte-equal** with the CPA arguments as a
    **proof command** both the builder and the auditor run, recording the source sha256 list, the output
    sha256 and the committed PM.json sha256; the generalized logic is unit-tested on small synthetic
    `result.json` / `MANIFEST.json` fixtures committed under `tests/` (no skip, no `<home>` read).
  - Expected NHC values (resolve, from the records): K1 basis [+0.487, +3.548]; PM1 ΔΔE‡ −1.061;
    relaxation ΔE TS5RR −8.91, TS5SS −4.44 kcal/mol; PM1 TS max force 0.020 / 0.021 Eh/bohr.
- **R7 G-3 + G-2, `tests/e2e/case_ts_review.py CASE_YAML PLAN SCHEDULER_RUN STORE --out DIR`.** Calls
  `five_tier.ts_review` (`tests/e2e/five_tier.py:1971`) and adds, per TS member, G-2's `start_vs_end` audit
  (`audit_structure(perceive_bonds(SI xyz), final, active_atom_indices=…, allowed_changes=[(3, 71)])`) and
  the proton distances O69–H86, N85–H86 and C3–C71 at start and end; one row per failed TS unit with its
  `failed_reason` (L-4); H86's share of the mode's kinetic energy where a Hessian is stored. Generic over
  cases (TS files, active atoms, forming bonds from `case.yaml`). An offline test runs it on R9's fake-engine
  store; if that store has no Hessian rows the test asserts `mode_unavailable` is listed, never skipped.
- **R8 Per-case test `tests/unit/casestudy/test_nhc_case.py`** (after `test_cpa_case.py`): pins; one element
  order; M4 ⧺ R2 = each TS's element sequence; index lists named `si`; transcription hashes = the quote
  bytes; `check_case` = exactly `[known_mismatch_unconfirmed L2]` while L2 is unconfirmed, `[]` once
  confirmed (R-1; the test pins whichever state is committed); M1; the gate = the PM record; K1 has no
  window; `bind_plan` on both plans; the seeds-only pool is exactly the seed.
- **R9 Tutorial + offline run.** `docs/tutorials/nhc-michael-wang2020.md` follows `cpa-aza-cope.md` (first
  block "from a source checkout", `$ETA_CASES`, fences exactly ```` ```sh eta-run ````): case check; run the
  UMA plan; summary; case compare; the bundle block. Content per US-004 and H-1: the reaction (a Michael
  addition); L1 vs L2 level; PCM vs gas; 1 atm vs 1 M with "assumed, not printed" (Q-E7); the proton (RR's
  H86 on O in the paper's PCM TS, on N in eta's UMA TS; the 8.91 / 4.44 split; PM1's ΔΔE‡ −1.06 at the SI
  geometries and the non-stationary-point caveat); why only the sign gates; the C2 wording of L-3; the
  experiment gap (94 % ee ≈ 2.1 kcal/mol at 298.15 K vs 4.6–5.3 computed; never "close to"); σ provisional on
  the TSs; citations: JOC 2020, Chi 2014, UMA, OMol25, GFN2-xTB, ALPB, Grimme 2012 on every ΔG. Offline proof:
  `tests/unit/casestudy/test_nhc_tutorial.py` (M-3, T5), a two-reactant toy with the fake engine.
- **R10 Citations / licence rows.** README `### References` gains Wang 2020 (10.1021/acs.joc.0c00769) and Fu…Chi
  2014 (10.1002/anie.201402620), both Crossref-verified (red team table). `docs/licence-inventory.md` "Third-party
  data" gains the JOC rows: "© American Chemical Society; SI: none stated", what is committed, read 2026-12-04.
  SOURCES records the Table S1 0.7 kcal/mol note, the plausibility limit (no `e_opt` row), the σ note, the
  Q-E7 label, the L-3 sentence, and PM2's name (H-1 (5)). No PDF file name anywhere.
- **R11 Early transcription row body** (scratch; the lead sends it): E1 every printed value with quote and
  locator; E2 the four structures, their index lists and the active set; the explicit request to confirm L2
  as a known mismatch (R-1) and L4 (the K1 anchor); TJ's 12-04 seed lines shown as "unsure, provisional".

**Slice 02 — heavy E2E, TS review, Phase 3 body (the record slice)**

- **R12 First, offline:** apply TJ's early-row answer to `confirmation` blocks only (never a value, quote or
  index); `eta-rxncat case check` exits 0; commit `case.yaml` alone before any engine run (the v0.10.1 slice 06
  pattern). If the early row is unanswered, stop and report.
- **R13 Runs** (SR-2), UMA first: `pytest tests/e2e/test_case_studies.py -k nhc-michael-wang2020` with
  `ETA_RXNCAT_ACCEPTANCE=1`, `--basetemp <scratch>` (keeps the store), the junit out, `timeout` ≥ 970 s
  (2 × the PM2 slot walls; floor 900); then `eta-rxncat run` + `summary` + `case compare` on
  `plans/gfn2.plan.yaml` (timeout 5400 s; expected `missing` TS rows, L-8), giving `case compare` both
  summaries. **Stop rule (H-1 (3)):** read TS5RR's start → end record (R14) **before** judging K1. A K1 `fail`,
  or H86 ending on O69, is stop-and-report to the lead: a finding, never tuned, never re-run. Expected (do not
  tune): K1 `pass` with H86 on N85 in both TSs, UMA ΔΔG‡ near PM2's +3.55.
- **R14 TS review:** `case_ts_review.py` on the UMA run, and on the GFN2 run (failed units listed) →
  `ts_review.json`, xyz and mode files.
- **R15 Candidates, bundle, record:** candidates to `tests/candidate_outputs/v0.10.2/<case>.<engine>/`
  (including `ts_review/`), committed alone; replace the junit `hostname`. One bundle with the case page;
  verify its manifest. `acceptance_record_case.py --case nhc-michael-wang2020 --version 0.10.2` →
  `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`, fail-closed.
- **R16 Phase 3 body** from the slice's own scratch outputs: each TS (Q-C8 columns + G-2's record; GFN2
  failures with reasons); M4 and R2 (lowest frequencies, topology audit); the comparison table with the
  literature beside it; the C2 known mismatch; **the proton panel** (Q-E5 A, H-1 (4)): both geometries
  (SI start and eta's relaxed TS5RR), O69–H86 / N85–H86 / C3–C71 at each, the 8.91 / 4.44 kcal/mol
  relaxation split, PM1's ΔΔE‡ −1.06 and the force caveat; TJ's 12-04 seed lines as "unsure, provisional"; the
  GFN2 TS rows labelled "expected `missing`" (L-8). Every ΔG re-cites Grimme 2012.

**Slice 03 — verdict (after TJ's Phase 3 answer)**

- **R17 Release files:** 0.10.2 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; CHANGELOG
  `[0.10.2]` with Known issues (GFN2 TS outcome, σ provisional, the proton move, G-2's product gap with M-1's
  v0.11.0 wording); README pitch/Features and a "Case studies" entry; DISCREPANCIES marked; verdict block from
  real CPU suite runs, and the E2E skips read from slice 02's record (no heavy re-run, L-6). **The Roadmap
  citation gates (TJ 12-04; lead ruling 5):**
  1. v0.10.2 moves Planned → Built, its line citing "Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.*
     **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769)" and
     "Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506–6510,
     DOI: [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620)";
  2. Yu et al., JPCA 2025 gets its own **Planned** line: a possible second NHC case (an ion-cluster TS with
     charged follow-on steps), after v0.10.4 lands charged species (Q-E6 B); its citation is copied from
     today's README Planned v0.10.2 line, never re-typed from memory;
  3. the v0.10.1 Built line gains "Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*,
     3656–3664, DOI: [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)";
  4. README `### References` holds Wang 2020 and Fu…Chi 2014 (added in slice 01; verified here);
  5. `tests/unit/test_references.py` green after the design export; the README Roadmap diff quoted in PROOF.
- **R18 Design export:** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and RedTeam_Report
  (the paths in NOTES.md) into `docs/prd/v0.10.2/design/`, one call per file; sweep the exported copies for
  `\.pdf\b` and replace each hit with its citation (lead ruling M-6); record the count; scrub gate exit 0.

**Replan 1 (2026-12-05; slice 02 stopped at head `946cc86`, `HACF-Replan-Of: OPR.0.10.2.2`)**

- **R19 Slice 04, the lazy-permutation fix.** In `src/eta_rxncat/orchestrator/ts_ensemble.py`
  (`run_ts_ensemble_detailed`, ~718), the seed's `permutations_and_atoms` call is skipped when
  `options.seeds_only_bool` is true (nothing is compared with the seed: the seeds-only search returns only the
  seed, and the merge never compares a single candidate). Every sampled ensemble builds it at the same point as
  today, so a capped graph still fails `dedup_capped` before sampling. Cap and default unchanged. One new unit
  test (seeds-only, `max_automorphisms: 1`, premise asserted); the existing capped test stays unchanged; the
  auditor mutates both ways. CHANGELOG `[Unreleased]` Fixed + Changed lines (TJ's scope change). Checked and
  left alone: `ts_sampler.py` ~683 (not reached under seeds-only), `refine.py` `_merge_shapes` (returns below 2
  members), thermo symmetry (caps to σ = 1, provisional). Node `eta_rxncat_selectivity`. Lore: ADR-0092,
  PROPOSED (TJ approves with `/hyper-lore-approve`).
- **R20 Slice 02 reruns from its start** after slice 04 is audited, under every stop rule (TJ Q-H1 "rerun is
  fine"). R12 stays done (`cc38982`, `946cc86`); `case check` exits 0 at the start. The pytest command carries
  `-m e2e`. After the UMA job: exit and peak RSS only, then the TS review and TS5RR's start → end record, and
  only then the junit/log and K1 (the first run's order slipped because the E2E's own junit carries K1).
  `--ram-mb 7168` stays (first peak 6,782 MiB, before the dedup step); a peak above it is disclosed and
  stop-and-report. A new TS-node stop is stop-and-report, never a rerun.
- **R21 Slice 03 gains** the CHANGELOG/README record of the scope change (slice 04's lines kept word for word),
  the fix of the stale SOURCES.md:83 sentence, the v0.11.0 Known issue, and two `case_ts_review.py` polish
  notes recorded in its proof (no failed-unit distances or `start_vs_end`; untested `not_run` branch), not fixed
  (outside its touches).

The first run's record (stored rows): both TS seeds converged and passed the chemistry, member-gate and face
checks; TS5RR C3–C71 2.291 → 2.182, O69–H86 1.089 → 1.693, N85–H86 1.382 → 1.039 Å (O69–H86 broken, N85–H86
formed, both active); TS5SS no bond change; H86 on N85 in both. No ΔΔG‡ was computed from those rows.

**Amendment (2026-12-05, after slice 02's audit and TJ's Phase 3; slice 03 only, replan mode)**

- **R22 Slice 03 gains what was decided after replan 1.**
  - **GFN2, expected vs actual (L-8, report-only).** The CHANGELOG `[0.10.2]` Known issue no longer says
    "expected `missing`": it gives the expectation and slice 02's actual outcome. GFN2 TS5RR converged (ν
    −109.03 cm⁻¹, H86 on O69, the paper's protonation); TS5SS `missing` (`seed:ts_search_failed:max_steps`);
    K1g `missing`; K3g −1.90 kcal/mol reported (quasi-RRHO, Grimme 2012). The tutorial's "The GFN2 plan"
    section says the same.
  - **The K4 label.** Tutorial row `K4` is a ΔΔG‡ (TS5SS minus TS5RR): the GFN2-xTB ALPB(toluene) single-point
    energy plus UMA's quasi-RRHO free-energy correction (Grimme 2012), on the UMA structures (`refine.py`
    `single_point`: `G = E_ref + G_corr`); slice 02's record gives 2.87 kcal/mol. No G is labelled ΔE.
  - **The Phase 3 record.** TJ's three confirmations, "NHC TS done", the page db doc
    `verdicts/nhc-v0102-phase3` v4, the date 2026-12-05 and the promotion `048cffb` go in the CHANGELOG
    `[0.10.2]` and slice 03's proof.
  - **The Roadmap order (Q-O1, Q-R1, Q-RM1).** Planned v0.10.3 Ru, v0.10.4 charged-species support, v0.10.5
    Ir, v0.10.6 Pd, v0.10.7 Yu 2025, v0.10.8 Ni (stretch), v0.10.9 Rh, then v0.11.0, then one unversioned
    Eta-TSOpt line. Each Planned line keeps the citations it has at `d3df4ca`, copied, never re-typed; the
    Rh citation is the README's Acknowledgements entry, checked in Crossref (2026-12-05: Mustard, T. J. L.;
    Wender, P. A.; Cheong, P. H.-Y., *ACS Catalysis* 5, 1758–1763, 2015). Planned lines are narrowed to the
    papers actually used only when they move to Built (TJ's 12-04 rule).
  - **Polish notes** stay as R21 has them (proof only).

### Case pins (resolve's transcription, POLICY R6; slice 01 must match byte for byte)

Sources: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI
10.1021/acs.joc.0c00769. TJ's copy of the article (ASAP, letter pages A–J) sha256
`0395d2869c1fe5271757076cf9b90a68f184ba857a2caf29bf64faf014600795`; TJ's copy of the SI (94 pages) sha256
`4fe1bd17c3611907469da78cdfc2b6b1bd2f91e21252fcbf47127d26552f562c`. Extracted 2026-12-04 by resolve with R6;
SI page N = SI PDF page N; article letter page = PDF page (A = 1 … J = 10).

**XYZ format** (ASCII, `\n`, final newline; red team L-5): line 1 the atom count; line 2 the structure id
alone (`M4`, `R2`, `TS5RR`, `TS5SS`); then `<El> <x> <y> <z>`, single spaces, the SI's digit strings
verbatim, SI order.

| File (`xyz/`) | SI pages | Atoms | Formula | G sum (Eh) | G corr (Eh) | Imag. (cm⁻¹) | sha256 |
|---|---|---|---|---|---|---|---|
| `M4.xyz` | S34–S35 | 58 | C25H29N3O | −1208.640337 | 0.439969 | — | `22024f202ab58752116375f78123cb5176f3857fb1539a791cb911ab98ccfeef` |
| `R2.xyz` | S21 | 46 | C22H19NO3S | −1527.548986 | 0.307852 | — | `ba4f37a479525238a9432e00a4af392cdb18f51a4c843cbb679df2911fc3cb45` |
| `TS5RR.xyz` | S35–S36 | 104 | C47H48N4O4S | −2736.177876 | 0.778213 | −254.83 | `6d7e96a39d8362ee7b2053a429d7d9fd7a492fbd17876052d320cb48a1929577` |
| `TS5SS.xyz` | S39–S40 | 104 | C47H48N4O4S | −2736.169367 | 0.779786 | −330.71 | `e4add27b0feae32164eca41ebd1688f1dd561524f6405d5e71712c501b72a720` |

Each TS = M4's 58 atoms (0–57) then R2's 46 (58–103), element by element. The 12-01 precompute inputs have
other sha256s (`3b1b3b1b…4497`, `df2eb14c…bb21`, `2492f678…cc29`, `3e3de257…79ad`) because their comment
line differs; they are **not** pins.

**Printed lines and quotes (canonical NFC strings; sha256 of the NFC UTF-8 bytes = `sha256_a`):**

| Id | Locator | Quote | sha256 |
|---|---|---|---|
| M4.g_opt | SI p.S34 | `Sum of electronic and thermal Free Energies=-1208.640337` | `64fd74de195f167eb7174df00e900cde612e8acc4bd26bc6d726dfefa3408418` |
| M4.g_corr | SI p.S34 | `Thermal correction to Gibbs Free Energy=0.439969` | `aef161cd06440423c4584ceb219f85b6068c0a6db2baa5eaa20256531a63953e` |
| R2.g_opt | SI p.S21 | `Sum of electronic and thermal Free Energies=-1527.548986` | `7a895e920e0f07c045baa57c74ba699eaeea7643c4cad884d2a80bdc089ce68a` |
| R2.g_corr | SI p.S21 | `Thermal correction to Gibbs Free Energy=0.307852` | `dc7d3875bd9eb7e11e05d086ea9988feb64d143b7504d8c9aeadfcb32f8670eb` |
| TS5RR.g_opt | SI p.S35 | `Sum of electronic and thermal Free Energies=-2736.177876` | `4e73f045ddabe75adad41b1ab9f006d2949bd4a684273d1c3493a2150386ef21` |
| TS5RR.g_corr | SI p.S35 | `Thermal correction to Gibbs Free Energy=0.778213` | `198f29adc83143d2f60ae27ed11e33e7dab97fac758a7b9355f938732e1cac74` |
| TS5RR ν (no row; SOURCES) | SI p.S35 | `Imaginary frequency= -254.83 cm -1` | `3b72655b7dc46a74786db4df56ede37a4ac1d7b3d69e8d83cba72588559aea3d` |
| TS5SS.g_opt | SI p.S39 | `Sum of electronic and thermal Free Energies=-2736.169367` | `247611a76087fb412baeebc43c8079ee2f28f0e41e70143dadad643d7ccf541a` |
| TS5SS.g_corr | SI p.S39 | `Thermal correction to Gibbs Free Energy=0.779786` | `62f0cb0d484d31240a0dfa2361932a823d9faedb26c8cec29c4a214da4898b57` |
| TS5SS ν (no row; SOURCES) | SI p.S39 | `Imaginary frequency= -330.71 cm -1` | `15caa29774724a3e0ab33f22a65da909e6c7d7fca8e29768e03592848ef6b7d0` |
| L1 | article p. F | `to the RR-conﬁgured product was predicted to be 4.6 kcal/mol` | `3d670551ac2c5ffe5c82b2dc884aa27d6e945580458d3912b1ca693b9e911d3d` |
| L2 | SI p. S13 | `4.4 kcal/mol (18480 J/mol), the [TS5RR]/[TS5SS]` | `df7b739458a65fc62fd9c4d5bef750045d87c7d72acc82c3880643e39b8bca7a` |
| L3rr, L3ss | article p. D | `TS5SR, and TS5SS were 6.9, 10.4, 16.5, and 11.5 kcal/mol,` | `ddbe583d58a49a6390e48e4e70fe3866d084532f51a09da10db86bb6556abd2a` |
| L8 | article p. B | `product (94% ee, Scheme 2) was also observed experimentally,` | `9d8f5762945ad4fa93d064b12ebce97e70e2581faa705be486f9bef7a18be636` |
| licence | article p. A | `© XXXX American Chemical Society` | `9421250d801606fe4953e8d467ccf906698ac386f090491886511348e290c014` |

The L1 quote keeps the printed "ﬁ" ligature (NFC leaves it).
The SI's minus is ASCII `-` as extracted; the imaginary line extracts as `cm -1`.

### Literature values (kcal/mol; `HARTREE_KCAL_MOL`; recomputed by `check_case` in M-R4)

| Id | Quantity | Value | Class | Derivation / quote | Use |
|---|---|---|---|---|---|
| L1 | ddG_dagger (SS − RR), L2//L1 | `4.6` | reported | quote L1 | report |
| L2 | ddG_dagger | `4.4` | reported; `known_mismatch`, `recomputed_value: "4.6"` | quote L2 | never gates; TJ confirms in the early row (R-1) |
| L3rr | dG_dagger TS5RR | `6.9` | reported | quote L3 (token 6.9) | display |
| L3ss | dG_dagger TS5SS | `11.5` | reported | quote L3 (token 11.5) | display |
| C1 | check of L1 | `4.6` | derived, `check_only_bool`, `checks_id: L1` | `difference` [L3rr, L3ss] | match |
| C2 | check of L2 | `4.6` | derived, `check_only_bool`, `checks_id: L2` | `difference` [L3rr, L3ss] | makes L2 a known mismatch |
| **L4** | ddG_dagger (SS − RR), L1 | `5.3395` | derived | `hartree_to_kcal_mol`(`difference` [TS5RR.g_opt, TS5SS.g_opt]) = 5.339478 | **K1 anchor (sign)** |
| L5 | ddE_dagger (SS − RR), L1 | `4.3524` | derived | `hartree_to_kcal_mol`(`difference` [`e_opt_from_g`(TS5RR), `e_opt_from_g`(TS5SS)]) = 4.352406 | report |
| L6 | dG_dagger M4 + R2 → TS5RR, L1, 1 atm | `7.1831` | derived; `temperature_k 298.15`, `standard_state "1 atm"` (Q-E7 A, "assumed, not printed") | `hartree_to_kcal_mol`(`difference` [R2.g_opt, `difference` [M4.g_opt, TS5RR.g_opt]]) = 7.183101 | report |
| L6p | the same, 1 M | `5.2888` | derived; `298.15`, `"1 M"` | `standard_state_shift`([L6], `delta_n: -1`) = 5.288773 | report (K3) |
| L7 | dE_dagger M4 + R2 → TS5RR, L1 | `-11.8882` | derived | nested `difference` of `e_opt_from_g` rows = −11.888167 | report |
| L8 | ee (RR) | `94` (`percent`) | experimental; experiment by Fu…Chi 2014 | quote L8 | report; no temperature printed, no `er_to_ddg` |

`SIEnergy` ids `<structure>.g_opt` (quantity `g_opt`) and `<structure>.g_corr` (quantity `g_corr`); no `e_opt`
row (the SI prints none; the plausibility check is vacuous, a known limit in SOURCES). Citation keys: the JOC
paper and Fu…Chi 2014 (both DOIs in README References, R10).

### Comparisons (`case.yaml`; plan `uma` role `tutorial`, plan `gfn2` role `harness`)

| Id | Plan | Selector | Literature | Gate |
|---|---|---|---|---|
| **K1** | uma | `selectivity` `signed_ddG_dagger_kcal_mol` key `ss_vs_rr` (G_ss − G_rr, `selectivity.py:~148`) | L4 | **`sign`**, basis `docs/prd/v0.10.2/measurements/PM.json` (`values_kcal_mol.K1` = [PM1 +0.487, PM2 +3.548]) |
| K3 | uma | `node_difference` uma [M4, R2] → [TS5RR] | L6p | report |
| K4 | uma | `node_difference` `gfn2_alpb_toluene` [TS5RR] → [TS5SS] | L4 | report (ADR-0047) |
| K1g | gfn2 | as K1 | L4 | report |
| K3g | gfn2 | as K3 at level `gfn2` | L6p | report |

No K2. L5 and L7 are literature-only rows (`summary.json` has no E, v0.10.1 DV-02); the tutorial shows PM1's
UMA ΔΔE‡ / ΔE‡ beside them. L1, L2, L3, L8, C1, C2 show beside the K-rows.

### Resolve measurements (2026-12-04, before compile; scratch under `<home>/.cache/eta-rxncat-tmp/resolve-0102/`)

| Id | Command (offline unless noted) | Result |
|---|---|---|
| M-R1 | R6 extractor on SI pp. 20–41 → `xyz/`; `python3 -I coord_equal.py xyz <precompute inputs>` | All four: element order equal, digit strings equal, max \|Δ\| 0.0 Å. G, G corr, ν, pages, atom counts as the draft. No UMA re-run needed. |
| M-R2 | `uv run --no-sync python -I a2_check.py` / `m1_check.py` with `INPUTS` = the pins | Output JSON equal to the architect's. A2 (active set [3, 69, 71, 85, 86]): pass at SI and PM2 geometries (KE 0.86 / 0.88 SI, 0.89 / 0.88 PM2; overlap 0.667 / 0.861 SI, 0.832 / 0.854 PM2). H86 KE share 0.055 / 0.005 (SI), 0.004 / 0.003 (PM2). M1 as R5. Automorphisms: M4 41 472, R2 48, TSs > 100 000 (σ provisional), heavy 192. |
| M-R3 | scratch case: `load_reaction_graph`, `bind_plan(load_run_plan(…))` on both plans | Both bind; each TS's reactant key = {M4 SMILES: 1, R2 SMILES: 1}. |
| M-R4 | `check_case(<scratch>/case/case.yaml, readme=<scratch>/README.md)` (L-1) | L2 unconfirmed: exactly `known_mismatch_unconfirmed: L2` (R-1). L2 confirmed: `[]`. No `derivation_mismatch` (L4–L7, C1, C2 recompute), no gate finding. |
| M-R5 | K1 basis from the records (`pm_summary.json`) | [+0.487, +3.548], both > 0 with L4's sign; `check_case` accepts the sign gate. |
| — | `hyper_ledger.py impact --files <each file>` at `d3df4ca` | See "Blast radius". |
| M-R6 | GFN2 minima / TS5SS P-RFO | Skipped (the draft recommended skipping; L-8 labels the GFN2 TSs expected `missing`). |

Other records read (not run): PM2 TS5RR bonds formed (85, 86), broken (69, 86); PM2 TS5SS no bond change;
UMA relaxation ΔE TS5RR −8.91, TS5SS −4.44 kcal/mol; PM1 ΔΔE‡ −1.061, ΔΔG‡ thermal part +1.548; PM2 slot walls
197 / 236 s (TS), 15 s (minima); peak RSS 5.14 GiB (UMA), 0.67 GiB (GFN2 P-RFO); GFN2 TS5RR P-RFO
`wall_time_exceeded` at 1697 s.

### Blast radius (measured, `hyper_ledger.py impact --files`, `d3df4ca`)

| Files | Node | Slice |
|---|---|---|
| `tests/e2e/derive_case_pm.py`, `tests/e2e/case_ts_review.py`, `tests/e2e/data/cases/nhc-michael-wang2020/**` | `eta_rxncat_species_runner` (radius: casestudy, cli, integration, reporting, review, scheduler, selectivity) | 01 |
| `tests/unit/casestudy/test_nhc_case.py`, `test_nhc_tutorial.py`, tool tests | `eta_rxncat_casestudy` | 01 |
| `docs/tutorials/nhc-michael-wang2020.md`, `docs/licence-inventory.md`, `README.md`, `CHANGELOG.md`, `src/eta_rxncat/__init__.py`, `docs/prd/v0.10.2/**` | `eta_rxncat_scaffold` | 01, 02, 03 |
| `tests/candidate_outputs/v0.10.2/**`, `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json` | (the v0.10.1 slice 06 precedent: `eta_rxncat_integration`) | 02 |

No new graph node. No `src/` change except the version and slice 04's `src/eta_rxncat/orchestrator/ts_ensemble.py`
(node `eta_rxncat_selectivity`; radius casestudy, cli, integration, reporting, review, scheduler, selectivity;
`hyper_ledger.py impact` at `99c8bfd`). `tests/unit/test_tutorial_runner.py` is unmapped and stays unchanged (T5).

### Execution checklist (one slice at a time, each audited)

compile → 01 → audit → (TJ early row answered) → 02 (stopped, replan 1) → 04 → audit → 02 rerun → audit →
TJ Phase 3 → 03 → audit → push (standing grant, after TJ's Phase 3 page).

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a
  lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. No queue ids, seat addresses or home
  paths in commits. No PDF, PDF file name, SI prose, figure or download stamp; a quote is the one printed line
  holding the number.
- **SR-2 Heavy runs** (slice 02, and audit re-runs only): `python3
  <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> --
  bash -c '<host check> && <command>'`, the host check first and blocking inside the slot. UMA `--ram-mb 7168`
  (8 GiB floor); GFN2 `--ram-mb 4096` under `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`
  (6 GiB floor); CPU suites `--ram-mb 4096` (6 GiB floor). **No `--gpu`.** `--wait-s` at the default 3600 or
  below. **Exit 75 (queue) or 3 (in-slot hostcheck refusal) means re-submit, never a verdict; a chain also
  re-submits on 3 and wakes the lead** (M-4). A timeout, cap kill or OOM is stop-and-report; never retry larger,
  never lower a floor. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E
  silently skips). Record each `job run` line and its exit in the proof. A background run ends with a wake to
  the lead.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`. Candidates are committed alone;
  only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free lists; measured tolerances; doc claims derived from records;
  atom indices SI 0-based everywhere (the precompute's 1-based labels converted in one place); `uv run --no-sync`
  always in the main checkout; never uv in a worktree.
- **SR-5 Process.** `python3 .agents/scripts/hyper_codegraph.py index` first; `hypergraph_updater.py
  --from-diff <start> --apply` once after the commit; never edit `architecture.yml` by hand; ruff format oracle
  `--extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal `rm -f`;
  stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote;
  never touch older missions or `PRDs/`; no new dependency. Commits under this machine's git identity ending
  with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and `Agentic-Framework:
  HACF v<version> (OpenRig)` (version read from `.agents/hacf-manifest.json`); no co-author trailer; never
  `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012 (DOI 10.1002/chem.201200497); every paper
  relied on is in README `### References` and re-cited in the tutorial and E2E docs; verified DOIs only;
  `tests/unit/test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP.

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

- Decision: "A case gates only the sign of ΔΔG‡ when its measured basis cannot clear the 1 kcal/mol window
  margin, and the gate is read together with each TS's start → end bond record" (v0.10.2 T2 + H-1).

### Dependencies

Runtime unchanged. Engines `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 + ALPB. Inputs: the v0.10.1
harness at `d3df4ca`; the 12-02 precompute records (eta `e946532`); TJ's copies of the article and SI, never
committed.

## 6. Negative Constraints

- **DO NOT** gate any printed value (L1, L2, L3), C1/C2, the experimental ee, any GFN2 or ALPB value, any
  barrier or ΔΔE row, or any unconfirmed row.
- **DO NOT** gate a window on K1 (Q-E3 A → sign).
- **DO NOT** write that UMA reproduces the paper's sign, "as the paper does", or "close to" the experiment (H-1).
- **DO NOT** call an L1/PCM value "the gas-phase value", or show a 1 atm value beside eta's 1 M one without the
  shift.
- **DO NOT** hide or "fix" the TS5RR proton move: report it (Q-E5 A). Never hand-edit a SMILES, a proton
  position, an index list or a window.
- **DO NOT** re-run a heavy job to change a TS outcome; a K1 `fail` or an O-bound H86 is stop-and-report (H-1).
- **DO NOT** add a `src/` change except the version and slice 04's fix (R19); the G-2 product fix and the
  broader automorphism fix are the lead's v0.11.0 notes.
- **DO NOT** transcribe anything from Yu 2025 or any JOC structure beyond the four.
- **DO NOT** commit a PDF, a PDF file name, SI prose, a figure or the download stamp.
- **DO NOT** run a conformer search, openconf, ETKDG or CREST on the four nodes (seeds-only).
- **DO NOT** name the TS pathways other than `rr` / `ss`.
- **DO NOT** run heavy commands outside slice 02 and audit re-runs; no DFT; no `--gpu`.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote; never open Eta_Scripts/nMap;
  never edit `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The d3df4ca scheduler path leaves TS5RR's H86 on O69 (PM2 ran the standalone runner at `e946532`) | **low–medium** (H-1) | K1 may flip; the 3.5 kcal/mol cushion holds only if the proton moves | R13 stop rule: read the start → end record first; a K1 fail or O-bound H86 is stop-and-report; TJ rules at Phase 3 |
| TJ's early row is late (TJ away 12-06 → 12-12, reviewing remotely) | medium | slice 02 waits | R12 stops and reports; slice 01 and its audit do not wait |
| TJ rejects TS5RR's relaxed geometry at Phase 3 | low–medium | K1's meaning changes | Q-E5 A stands; the proton panel informs the verdict; replan if TJ rules otherwise |
| `ts_review` gives `mode_unavailable` on a seeds-only member | low | a Q-C8 row lacks a mode | R7 offline test; listed, never skipped; store kept with `--basetemp` |
| GFN2 TSs do not converge | high | GFN2 TS rows `missing` | report-only, labelled ahead (L-8) |
| v0.11.0's G-2 fix excludes TS5RR and turns the NHC E2E red | medium (future) | regression | M-1 wording in the lead's note and CHANGELOG |
| Scrub catches a PDF name or home path in the design export | medium | push blocked | SR-1 + R18 sweep |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | The four XYZ equal the pins. `eta-rxncat case check …/nhc-michael-wang2020/case.yaml` prints exactly `known_mismatch_unconfirmed` (stderr `known_mismatch_unconfirmed: L2`) and nothing else (R-1). Both plans bind. `test_nhc_case.py`, `test_nhc_tutorial.py`, the G-1 synthetic-fixture test and `case_ts_review.py`'s offline test are green. The CPA `PM.json` re-derives byte-equal (proof command, M-2 (a)). `test_references` green. CPU suites green. |
| G2 | After R12, `case check` exits 0. UMA tutorial E2E and GFN2 plan: skips = 0. `ts_review.json` lists TS5RR and TS5SS with ν, mode files and the start → end record, read **with** K1's verdict (H-1 (3)). `ACCEPTANCE_RESULT.json` fail-closed. Phase 3 body with the TS table and the proton panel. |
| G3 | 0.10.2 everywhere; CHANGELOG with Known issues (GFN2 expected vs actual) and the Phase 3 record; R17's five Roadmap gates and R22's Roadmap order; DISCREPANCIES; design export with 0 `\.pdf` names; `publish_scrub.py` exit 0; CPU suites green; no heavy re-run (L-6). |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.2.1 | slices/01-nhc-case-data-tutorial | Re-transcribe the four Wang et al. 2020 SI structures byte-equal to the mission pins and build the NHC case directory, seeds-only plans, PM record from a generalized derive_case_pm.py, the case TS-review helper, the per-case and offline tutorial tests, the tutorial, README References, licence rows and the early TJ transcription row body, all offline. |
| OPR.0.10.2.2 | slices/02-nhc-e2e-phase3 | Apply the early-row confirmations, run the NHC tutorial on UMA and the GFN2 harness plan as the only heavy work, read TS5RR start-to-end record before judging K1, run the case TS review, commit candidates alone, build the bundle, write the acceptance record fail-closed and the Phase 3 body with the TS table and proton panel. |
| OPR.0.10.2.3 | slices/03-verdict | After TJ Phase 3 answer, set version 0.10.2, write the CHANGELOG with Known issues, the README case-study entry and the Roadmap citation moves, mark DISCREPANCIES, export the scrubbed design documents and close on a verdict from CPU suites and slice 02 record with no heavy re-run. |
| OPR.0.10.2.4 | slices/04-lazy-ts-permutations | Build the TS ensemble's automorphism relabelling table only when a candidate can be compared with the seed, so a seeds-only ensemble never fails dedup_capped, with one high-symmetry unit test, the CHANGELOG scope-change line and no value, plan or tolerance change. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
