---
intent: 'eta v0.10.2: the NHC catalyst-family case study on the released v0.10.1 case-study harness. The case is the stereo-determining Michael addition of Wang, Qu, Wei & Lan 2020 (homoenolate M4 + aminochalcone R2 -> TS5RR / TS5SS; 104-atom neutral TSs). It ships as case data, a tutorial, an E2E that runs the tutorial and a review page, with two small test-side tools and no src change.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
---

# SuperPRD: eta v0.10.2 — NHC Case Study (homoenolate Michael addition, Wang et al. 2020)

**Draft rev 1, architect, 2026-12-04.** Queue row `<queue-item>`. Rev 0 (2026-12-01, sha256 `077edc1a…`)
was written on *planned* v0.10.1 contracts and a stacked base. Two releases have shipped since. This
revision maps every rev 0 assumption onto the released code, folds in the rev 0 red team (0C/3H/7M/6L)
and the lead's rulings, and adds what the 12-02 precompute records show. Every change from rev 0, with its
reason, is in `CONFLICTS_rev1.md` beside this file.

- **Base:** `main` = `origin/main` = tag `v0.10.1^{}` = **`d3df4ca`**. Not stacked. Branch
  `feature/eta-rxncat-v0.10.2` from `d3df4ca`. Every code fact below was read at `d3df4ca` with
  `git show d3df4ca:<path>`. Resolve re-derives each cited symbol at compile; where code differs, the code
  wins and the difference is a finding.
- **Version:** 0.10.1 → **0.10.2**.
- **Compile timing:** any time now. v0.10.1 is pushed, so a mission compile on a new branch from `d3df4ca`
  collides with nothing. TJ's answers to Q-E5 and Q-E7 are needed before slice 01's gate and barrier rows;
  Q-E6 is needed before slice 03.
- **Lore** (`hyper_lore.py list --json`, 2026-12-04): 90 nodes: 49 CANON, 35 PROPOSED, 5 SUPERSEDED,
  1 RETIRED. Every `lore_refs` node is CANON. Context only (PROPOSED): ADR-0074 (topology audit), ADR-0078
  (frozen atoms), ADR-0085 (identity = heavy-atom graph + H counts), ADR-0089 (literature-value policy),
  ADR-0090 (a case study is a seeds-only case directory). The draft obeys all of them anyway.
- **What did not change:** the case (Q-E1 A), the data-use default (Q-E2 A), the gate rule (Q-E3 A), and
  the 12-04 seed verdicts. TJ reviewed the four seeds on a page. Every v0.10.2 line was "unsure", with the
  note "Geometry looks good but needs vibrations to be sure". That is a provisional accept
  (`tj-seed-verdicts-v0102-0106.json` sha256 `58a8bfb5…`; seed data sha256 `8dd8eacd…`). The TS OPT + FREQ
  this release runs is what TJ's Phase 3 settles (Checklist 4).

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Plan ahead | lead brief 12-04 | "In parallel, can we start planning out the other point versions of ETA?" | This rev 1; v0.10.2 first, alone. |
| Q-E1 | 12-01 | "A: JOC 2020, 4 structures (Rec)" | Case = M4, R2, TS5RR, TS5SS. |
| Q-E2 | 12-01 | "A: Apply default (Rec)" | The v0.10.1 Q-D2 A data rule (coordinates + cited printed energies) applies to this © ACS paper. |
| Q-E3 | 12-01 | "A: Only ddG‡ (Recommended)" | Only ΔΔG‡(SS − RR) on UMA may gate: sign gate when the measurements agree; a window only if it clears the 1 kcal/mol margin; anchor L4. |
| Seeds | 12-04 page | "Geometry looks good but needs vibrations to be sure." (all 9 v0.10.2 lines `unsure`) | Provisional accept; Phase 3 shows each TS's imaginary frequency and mode (Q-C8). |
| Q-C8 | v0.10.0 | every Phase 3 row lists each gated TS: id, imaginary frequency, bond-distance changes along the mode, xyz/mode paths, an empty confirm/reject column | Checklist 4. |
| Citations | TJ 12-04 | when an item moves Planned → Built in the README, its citations move with it (authors, journal, year, volume, pages, DOI link), citing the papers actually used | Checklist 7; slice 03 acceptance. |
| Standing | culture | core MIT/BSD only, engines may be copyleft; `PRDs/` read-only; verified DOIs only; any ΔG cites Grimme 2012 (DOI 10.1002/chem.201200497); never commit PDFs; publish scrub gate; Phase 3 is TJ's, never promote; clean room (never open Eta_Scripts/nMap); never read `spec/archive/` or `tests/candidate_outputs/` | SR-1…SR-7. |
| Host | lead 12-04 | UMA reserves `--ram-mb 7168` (the v0.10.0 T5 peak was 6770 MiB); GFN2 `--ram-mb 4096` under `MemoryMax=3G`; CPU suites `--ram-mb 4096`; no `--gpu` | SR-2. |

### TJ questions opened by rev 1 (one row each to the advisor, tag `question-for-tj`; ids in the hand-off)

These are literature and scope questions, so they are TJ's, not the advisor's.

| Id | Decision | Options | Recommended | Needed by |
|---|---|---|---|---|
| **Q-E5** | In UMA (gas phase), the optimised TS5RR moves R2's sulfonamide proton H86 from the developing enolate O69 back to N85 (O69–H86 1.089 → 1.693 Å; N85–H86 1.382 → 1.039 Å). The paper's PCM TS5RR has it on O. TS5SS keeps it on N. Does the gated ΔΔG‡(SS − RR) compare eta's relaxed pair? | **A:** yes. Gate the sign on eta's relaxed TS5RR / TS5SS, and show the proton move on the Phase 3 page and in the tutorial. **B:** make ΔΔG‡ report-only, so v0.10.2 gates nothing. **C:** hold H86 on O69 during the UMA search to copy the paper's PCM structure. That needs a new constraint feature (+1 src slice), and the result is not a gas-phase saddle. | **A.** Identity rests on the C3–C71 mode (ADR-0035). It passes A2 at both geometries (overlap 0.67–0.86; H86 carries ≤ 5.5 % of the mode's kinetic energy at the SI geometry and ≤ 0.4 % after UMA). Both measurements favour RR, as the paper does (+0.49 at the SI geometries, +3.55 relaxed). TJ's Phase 3 confirm/reject of each TS settles whether the relaxed TS5RR is still "TS5RR". | slice 01 (K1 gate row) |
| **Q-E6** | When v0.10.2 moves to Built, the README Roadmap cites only the papers used (TJ 12-04). Yu et al. 2025 (JPCA) is on today's Planned v0.10.2 line but is not used (Q-E1 A). Where does it go? | **A:** drop it from the Roadmap. SOURCES.md records "considered, not used" and why. **B:** keep it as a Planned item: "a possible second NHC case (an ion-cluster TS with charged follow-on steps), after v0.10.4 lands charged species". **C:** keep it on the v0.10.2 Built line, marked "considered, not used". | **B.** The Built line still cites only the papers used, and a vetted candidate stays visible for when eta can run it. (A loses it; C breaks the rule.) | slice 03 |
| **Q-E7** | Neither the article nor the SI prints a temperature or a standard state. The report-only bimolecular barrier L6 (ΔG‡(M4 + R2 → TS5RR) = 7.183 at L1) must be shifted to eta's 1 M with `standard_state_shift`, which needs a temperature on the row. | **A:** assume Gaussian 09's defaults (298.15 K, 1 atm), labelled "assumed, not printed" in SOURCES and the tutorial. L6′ = 5.289 (1 M) is report-only. **B:** drop L6 and L6′; keep only L7 (ΔE‡, no standard state). **C:** show L6 at 1 atm, with eta's 1 M value beside it and the 1.894 kcal/mol shift in words. | **A.** It is report-only and the defaults are standard. The label keeps it honest, and the gate is untouched. (C breaks the rule against showing 1 atm beside 1 M without the shift.) | slice 01 (L6′ row) |

## 1. Introduction & Goals

**Problem.** The roadmap promises one catalyst-family case study per point release, each with a tutorial,
an E2E that runs it, and a review page. v0.10.1 built the harness and ran the first family (CPA). v0.10.2
is the second family, and the first to *only use* the harness. It shows what the harness still lacks for
a bimolecular step and for the Q-C8 TS table.

**Solution.**
1. Case directory `tests/e2e/data/cases/nhc-michael-wang2020/`: four dual-transcribed SI structures,
   `case.yaml`, `graph/`, UMA and GFN2 seeds-only plans, SOURCES, and a PM record that is the gate basis.
2. Tutorial `docs/tutorials/nhc-michael-wang2020.md`. The existing parametrized case E2E runs it (no new
   E2E file).
3. Two test-side tools: a generalized `derive_case_pm.py` and a case TS-review helper that feeds Q-C8.
4. One heavy slice with TJ's Phase 3 row, then the verdict.

**Audience.** TJ, the v0.10.3–v0.10.6 planners (whatever the second family still needs, the next four
need too), and users following the tutorial.

### Goals (each gated in §8)

- **G1 Data + tutorial (slice 01).** `eta-rxncat case check` exits 0 on the case. The four XYZ equal
  resolve's pins. L4–L7 recompute through the harness. Both plans bind offline. The offline fake-engine
  tutorial run passes. The TS-review helper is proven offline.
- **G2 Heavy E2E + Phase 3 (slice 02).** The UMA tutorial E2E and the GFN2 plan run with skips = 0. K1 is
  present (and passes, or TJ rules at Phase 3). `ACCEPTANCE_RESULT.json` is fail-closed. Phase 3 body with
  the Q-C8 TS table.
- **G3 Verdict (slice 03).** 0.10.2 everywhere, CHANGELOG, README (Case studies, References, Roadmap
  citations per Checklist 7), DISCREPANCIES, scrubbed design export with 0 PDF names, suites green.

## 2. Confidence Mandate

**Score: 8/10** (rev 0: 7). The measurements that rev 0 could only plan now exist. The 12-02 precompute ran
PM1, PM2 and PM3 on the architect's 12-01 transcription at eta `e946532`: UMA SP + FD Hessian at the four
SI geometries, UMA minima of M4 and R2, a UMA P-RFO from each TS, a GFN2 P-RFO from TS5RR, and GFN2 gas/ALPB
single points. This revision reads them offline (Checklist 2, "Measured"):

1. **Size and time fit.** A UMA P-RFO from TS5RR converged in 176 s, and from TS5SS in 215 s. Peak VRAM was
   0.51 GB. The minima took 15 s each.
2. **A2 passes with the default C–C window** for both TSs at both geometries. eta's own
   `validate_transition_state` ran on the stored Hessians. No per-node window (v0.10.1 R24) is needed.
3. **The gate sign holds, but the margin does not.** UMA ΔΔG‡(SS − RR) is +0.49 at the SI geometries and
   +3.55 after optimisation, against L4 +5.34. A window cannot clear the 1 kcal/mol margin, so Q-E3 A
   gives a **sign** gate.
4. **The red team's H-1 risk is real.** UMA moves the TS5RR proton O → N. Under the released code it
   neither excludes the member nor shows anywhere (Checklist 2, G-2). Q-E5 asks TJ.

What holds the score down: UMA's electronic ΔΔE‡ at the SI geometries has the **opposite** sign (−1.06
vs the SI-derived +4.35). The thermal part decides the sign there, and the gap the paper reports comes from
PCM. Q-E5, Q-E7, and the resolve re-check that its transcription is coordinate-identical to the precompute
inputs.

## 3. Scope

### In scope

1. **Slice 01 (offline):** transcription, the case directory, the PM record and the generalized
   `derive_case_pm.py`, `tests/unit/casestudy/test_nhc_case.py`, the case TS-review helper
   `tests/e2e/case_ts_review.py` with its offline test, the tutorial and its offline run, README
   References, the licence-inventory rows, and the early transcription row body.
2. **Slice 02 (heavy):** TJ's early-row confirmations first, then the UMA tutorial E2E, the GFN2 plan, the TS
   review, candidates, the bundle, the acceptance record and the Phase 3 body.
3. **Slice 03 (verdict):** release files, the README Roadmap citation move (and the v0.10.1 Built-line fix),
   the design export and the suites.

### Out of scope

- Any `src/` change except the version. Every contract the case needs exists at `d3df4ca` (Checklist 2).
- Yu 2025 (JPCA) data of any kind (Q-E1 A); its Roadmap place is Q-E6.
- The rest of the JOC cycle, TS5RS and TS5SR, the chemoselectivity, the ω/N indices, and the SI conformer
  table (Table S1). Seeds-only: no conformer search, no openconf, ETKDG or CREST on any node.
- Implicit solvent on UMA, DFT, charged or open-shell runs, the GUI, and HTE/C.
- A product fix that audits a seeds-only TS member against its start geometry. That is a note to the lead
  for v0.11.0 (option C), not this release (Checklist 2, G-2).
- The pinned-bounds ETKDG fix. TJ dropped it (v0.10.0 Q6 = A); rev 0 never relied on it.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a planner, I want the second family to be data, a tutorial and a page. | No `src/` change but the version. New Python is test-side only: `test_nhc_case.py` (the `test_cpa_case.py` precedent), `case_ts_review.py`, and the `derive_case_pm.py` generalization. Each is reusable by v0.10.3–v0.10.6 except the per-case test. | P0 |
| US-002 | As TJ, I want each NHC number traceable, dual-transcribed and confirmed by me. | R2–R3: page-range locators, verbatim one-line quotes, equal transcription pairs, the early transcription row. | P0 |
| US-003 | As TJ, I want each TS's vibrations shown before I confirm it. | Checklist 4: the Phase 3 page lists each TS with its imaginary frequency, its mode (xyz + mode file, bond-distance changes along it) and the proton record. | P0 |
| US-004 | As a user, I want a tutorial that explains why eta's number differs from the paper's. | R7: L1 vs L2 level, PCM vs gas, 1 atm vs 1 M, the proton move, the C2 known mismatch, and the experiment gap. | P0 |
| US-005 | As the lead, I want the fewest auditable slices. | 3 slices (Checklist 6), ADR-0027's record/gate/verdict split kept. | P0 |
| US-006 | As TJ, I want the Roadmap to cite what was used. | Checklist 7, in slice 03's acceptance. | P0 |

## 5. Technical Specifications

---

### Checklist 1 — The case: step, species, literature values and provenance

**Paper.** Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. Unveiling the Chemo- and Stereoselectivities of
NHC-Catalyzed Reactions of an Aliphatic Ester with Aminochalcone. *J. Org. Chem.* **2020**, *85*,
8437–8446. DOI 10.1021/acs.joc.0c00769. The DOI, title, authors, volume, issue 13 and pages were verified
at api.crossref.org on 2026-12-04. TJ's copy is the ASAP version: 10 letter pages A–J, sha256 `0395d286…`.
Its SI is 94 pages, sha256 `4fe1bd17…`. The final page numbers come from Crossref and are never mapped to
the letter pages. Committed text names the copies only as "TJ's copy of the article / SI", never by file
name (SR-1).

**Experiment.** The 94 % ee is printed in the JOC article (p. B, "(94% ee, Scheme 2)"), quoting its
ref. 9e: Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*,
6506–6510. DOI **10.1002/anie.201402620**. That DOI was verified at api.crossref.org on 2026-12-04: the
authors, journal, volume and pages match. Crossref's title reads "Access to Oxoquinoline Heterocycles by
N-Heterocyclic Carbene Catalyzed Ester Activation for Selective Reaction with an Enone", while the JOC
reference list prints a slightly different wording. This closes red team M-7. No number is taken from Chi
2014. It is cited as the experiment's source.

**Step.** This is the stereo-determining Michael addition. The NHC-bound homoenolate **M4** adds to the
aminochalcone **R2**, forming C3–C71, through **TS5RR** (leading to the RR product, the major one) or
**TS5SS**. It is bimolecular: M4 + R2 → TS5. There is no printed pre-reaction complex. Each TS's atoms are
M4's 58 (0–57) followed by R2's 46 (58–103), element by element (red team L-4). So C3 is M4 atom 3, and
C71 is R2 atom 13. Level "L1" = M06-2X/6-31G(d,p)/IEF-PCM(toluene) (geometries, frequencies, G). The
article's "L2" = M06-2X-D3/6-311++G(2df,2pd) single points. L2 is not printed per structure.

**Structures** (SI page ranges: the red team's independent bbox extraction, confirmed by this revision's
label/energy scan; resolve pins them; SI page N = SI PDF page N; values as printed, Eh):

| Id | Role | SI pages | Atoms | Formula | G (sum) | G corr | Imag. (cm⁻¹) | Precompute input sha256 (12-01 transcription) |
|---|---|---|---|---|---|---|---|---|
| M4 | minimum | S34–S35 | 58 | C25H29N3O | −1208.640337 | 0.439969 | — | `3b1b3b1b…4497` |
| R2 | minimum | S21 | 46 | C22H19NO3S | −1527.548986 | 0.307852 | — | `df2eb14c…bb21` |
| TS5RR | ts | S35–S36 | 104 | C47H48N4O4S | −2736.177876 | 0.778213 | −254.83 | `2492f678…cc29` |
| TS5SS | ts | S39–S40 | 104 | C47H48N4O4S | −2736.169367 | 0.779786 | −330.71 | `3e3de257…79ad` |

The printed per-structure lines are "Sum of electronic and thermal Free Energies=", "Thermal correction to
Gibbs Free Energy=" and "Imaginary frequency=". `SIEnergy.quantity` is `g_opt` and `g_corr` respectively.
E_opt is derived as `e_opt_from_g`, because the SI prints no E line. TS5 = M4 + R2 exactly: the G sum is
−2736.189323.

**Key geometry (SI order, 0-based; this revision's measurement):** forming C3–C71 is 2.291 Å (RR) and
2.205 Å (SS). The sulfonamide proton H86: TS5RR O69–H86 1.089, N85–H86 1.382 (on O). TS5SS O69–H86 1.839,
N85–H86 1.033 (on N). M1 at the SI geometries (RDKit `DetermineBonds(charge=0)`): M4 is one neutral
component, the dienol with the O–H on the carbinol O. R2 is one neutral component. Both pass. Each TS
perceives as two components at C3–C71 > the cutoff.

**Literature values** (the A1 formula table of v0.10.1; `HARTREE_KCAL_MOL` 627.5094740631; each `value`
string fixes its own tolerance as half its last digit; recomputed here with eta's constants):

| Id | Quantity | Value (string) | Class | Source / derivation | Locator | Use |
|---|---|---|---|---|---|---|
| L1 | ddG_dagger (SS − RR), L2//L1, PCM | `4.6` | reported | quote: the printed line holding "4.6 kcal/mol" (§2.2.2) | article p. F | report |
| L2 | ddG_dagger (SS − RR) | `4.4` | reported; **known_mismatch**, `recomputed_value: "4.6"` | quote: "4.4 kcal/mol (18480 J/mol), …" | SI p. S13 | never gates; TJ confirms in the early row |
| L3rr | dG_dagger TS5RR (Fig. 2 zero) | `6.9` | reported | the printed line "TS5SR, and TS5SS were 6.9, 10.4, 16.5, and 11.5 kcal/mol," (token 6.9) | article p. D | display |
| L3ss | dG_dagger TS5SS | `11.5` | reported | the same line (token 11.5) | article p. D | display |
| C1 | check of L1 | `4.6` | derived, `check_only_bool`, `checks_id: L1` | `difference` [L3rr, L3ss] = 4.6 | article p. D | match |
| C2 | check of L2 | `4.6` | derived, `check_only_bool`, `checks_id: L2` | `difference` [L3rr, L3ss] | article p. D | makes L2 a known mismatch (the SI's own subtraction slip, red team M-1) |
| **L4** | ddG_dagger (SS − RR), L1 | `5.3395` | derived | `hartree_to_kcal_mol`(`difference` [TS5RR.g_opt, TS5SS.g_opt]) = 5.339478 | SI S35–S36, S39–S40 | **K1 anchor (sign)** |
| L5 | ddE_dagger (SS − RR), L1 | `4.3524` | derived | `hartree_to_kcal_mol`(`difference` [`e_opt_from_g`(RR), `e_opt_from_g`(SS)]) = 4.352406 | same | report |
| L6 | dG_dagger M4 + R2 → TS5RR, L1, 1 atm | `7.1831` | derived | `hartree_to_kcal_mol`(`difference` [R2.g_opt, `difference` [M4.g_opt, TS5RR.g_opt]]) = 7.183101 | SI S21, S34–S36 | report (Q-E7) |
| L6p | the same, 1 M | `5.2888` | derived | `standard_state_shift`(L6), Δn = −1, T 298.15 K (Q-E7 A) = 5.288773 | same | report (Q-E7) |
| L7 | dE_dagger M4 + R2 → TS5RR, L1 | `-11.8882` | derived | nested `difference` of `e_opt_from_g` rows = −11.888167 | same | report |
| L8 | ee (RR) | `94` (`percent`) | experimental | the printed line holding "(94% ee, Scheme 2)"; experiment by Chi 2014 | article p. B | report; no temperature printed, so no `er_to_ddg` |

- The released formula set has **no `sum`**. A bimolecular quantity is written as a nested `difference`:
  `difference [R2, difference [M4, TS]]` = (TS − M4) − R2. Both inputs are in hartree, which A1 allows.
  Resolve proves it with `case check` on its scratch case (M-R4).
- Every L1-level value is labelled "M06-2X/6-31G(d,p)/IEF-PCM(toluene), at the SI's TS5RR/TS5SS
  conformers". It is never called "the gas-phase value". SI Table S1 shows other TS5 conformers within
  0.7 kcal/mol, with no coordinates printed. That sentence goes in SOURCES (red team L-6).
- The paper's own ΔΔG‡ (4.6, and 5.34 at L1) is well above the gap that 94 % ee implies (≈ 2.1 kcal/mol at
  298.15 K). The tutorial and the page say so and do not repeat "close to" (red team M-3).
- Quotes are the extracted line, NFC, with ligatures and "×" kept as extracted (red team M-4). The article
  prints "ﬁ" ligatures and "M06-2×". The SI's imaginary line extracts as "cm -1".

**Comparisons** (`case.yaml`; plan `uma` role `tutorial`, plan `gfn2` role `harness`; pathways `rr` and
`ss`, exactly two, lowercase, so the signed key is `ss_vs_rr` = G_ss − G_rr, `selectivity.py:146-148`):

| Id | Plan | Selector | Literature | Gate |
|---|---|---|---|---|
| **K1** | uma | `selectivity` `signed_ddG_dagger_kcal_mol` key `ss_vs_rr` | L4 | **`sign`**, basis `docs/prd/v0.10.2/measurements/PM.json` (`values_kcal_mol.K1` = [PM1 +0.487, PM2 +3.548]; Q-E5 A) |
| K3 | uma | `node_difference` uma [M4, R2] → [TS5RR] | L6p | report (Q-E7) |
| K4 | uma | `node_difference` `gfn2_alpb_toluene` [TS5RR] → [TS5SS] | L4 | report (ADR-0047; PM3 hints at a negative sign) |
| K1g, K3g | gfn2 | as K1 / K3 at level `gfn2` | L4 / L6p | report |

There is no K2. L5 and L7 (ΔE) are **literature-only rows**: `summary.json` has no E (v0.10.1 DV-02), so
the tutorial shows PM1's UMA ΔΔE‡ / ΔE‡ beside them, as the CPA tutorial does for its L9/L10. L1 (4.6),
L2 (4.4), L3, L8 and C1/C2 show beside the K-rows on the page and in the tutorial.

---

### Checklist 2 — What eta must gain beyond released v0.10.0 + v0.10.1

**Every rev 0 harness assumption, mapped to what shipped at `d3df4ca`:**

| Rev 0 assumption | Released | Status for v0.10.2 |
|---|---|---|
| H-1 `g_corr` + `e_opt_from_g` | `SIEnergy.quantity` `g_corr`; A1 formula `e_opt_from_g` | taken by v0.10.1; none |
| H-2 `standard_state_shift` | A1 formula, Δn on `Derivation.delta_n` | taken; none (Q-E7 sets its temperature) |
| H-3 `identity` check formula | dropped (red team M-1) | dropped; C1/C2 use `difference` |
| H-4 column-aware transcription | POLICY.md R6 (`pdftotext -bbox`, mid-x split) | taken; none |
| H-5 parametrized E2E + recorder | `tests/e2e/test_case_studies.py` (one id per `cases/*/case.yaml`), `acceptance_record_case.py --case --version` | taken; none. The NHC case adds an E2E id with no new file |
| seeds-only (Q-S2 A) | `seeds_only_bool` on species and `ensemble_options`; records `sampler_used: seeds_only` (v0.10.1 rebase ruling) | none |
| `known_mismatch`, signed selector, list `node_difference` | A1 G2; `selectivity` selector; lists ≥ 1 | none |
| case page, RunData `case`, tutorial runner, `sh eta-run` fence | `review/bundle.py` case section; `tests/e2e/tutorial_runner.py` | none |
| per-TS forming window (R24) | `TSTemplateBinding.forming_window_angstrom` | **not used**: A2 passes at the default [1.90, 2.90] (C3–C71 2.18–2.29 Å) |
| `family: nhc` | in the closed enum | none |
| PM scripts reusable (rev 0 §contracts) | `tests/e2e/derive_case_pm.py` is **CPA-only** (STRUCTURES, K1/K2 and the projection keys are hard-coded) | **G-1** |
| "case page needs no new code" + Q-C8 TS table | `ts_review` exists in `tests/e2e/five_tier.py:1971` (imaginary ν, pairs along the mode, xyz + mode files, empty `tj_verdict`). The case path never calls it | **G-3** |
| "stacked on v0.10.1; merge before the verdict" | v0.10.1 released; base `d3df4ca` | dropped |
| stall budget/cap set in the plans | no plan field (v0.10.1 DV-03) | dropped |
| 12 GiB UMA floor | 8 GiB floor, `--ram-mb 7168` | updated (SR-2) |

**Gaps, named precisely:**

| Id | Gap | Evidence at `d3df4ca` | Fix | Slice |
|---|---|---|---|---|
| **G-1** | `derive_case_pm.py` derives only the CPA record | `STRUCTURES = ("A-1", …)`; K1/K2 and the `TS-1-*` keys are literal; `ETA_SHA_PREFIX = "e946532"` (the NHC precompute ran at the same commit) | Generalize, test-side: `--structures M4,R2,TS5RR,TS5SS` and `--basis <id>=<to ids>:<from ids>` (K1 = `TS5SS:TS5RR`), the PM1 projection and the PM2 full-pipeline value per basis entry, and the proton distances given by `--distances O69-H86,N85-H86,C3-C71` (SI 0-based). A regression test: the committed CPA `PM.json` re-derives **byte-equal** with the CPA arguments | 01 |
| **G-2** | A seeds-only TS member's start → end bond change is recorded nowhere. TS5RR's proton move would be invisible | `ts_ensemble.py:817` skips the `seed` sample in the audited loop; `seed_bonds = perceive_bonds(seed_final)` (`:707`) is the *optimised* seed's graph; `seed_checks` is False on the scheduler path (`scheduler.py:1094`, `ts_ensemble.py:631`) | **Report, no src change:** G-3's helper audits each TS member against the SI start with `audit_structure(perceive_bonds(SI xyz), final, active_atom_indices=…, allowed_changes=[(3, 71)])`. A product fix goes to the lead's v0.11.0 list | 01 (tool), 02 (run) |
| **G-3** | No Q-C8 TS table for a case run | see above | `tests/e2e/case_ts_review.py CASE_YAML PLAN SCHEDULER_RUN STORE --out DIR`. It calls `five_tier.ts_review` and adds G-2's `start_vs_end` audit per TS, plus the proton distances at start and end. It is generic over cases (TS files, active atoms and forming bonds come from `case.yaml`). An offline test runs it on the slice-01 fake-engine tutorial store. If the fake engine stores no Hessian rows, the test asserts `mode_unavailable` is listed, never skipped, and slice 02 is where the mode rows are first real | 01 |
| — | No `sum` formula for a bimolecular barrier | A1 table | Nested `difference` (Checklist 1); none | — |
| — | Plausibility check is vacuous (no `e_opt` row) | `check.py:120-125` runs only on `e_opt` rows | None: a known limit, written in SOURCES. `test_nhc_case.py` cross-checks E = G − G corr against its own two-route arithmetic | — |
| — | TS σ hits the 100 000-automorphism cap | PM1/PM2: TS `sigma_source: fallback_1`; full-graph automorphisms > 100 000 (M4 41 472, R2 48); heavy-atom 192 (no `dedup_capped` risk) | None: v0.10.0 R12 records `sigma_provisional_reason`. It cancels in ΔΔG‡ (both TSs σ = 1) and is reported on the barrier rows. The tutorial says so | — |

**Carry-ins rev 0 asked of v0.10.1 that v0.10.1 did not take:** only H-3. It is dropped, and C1/C2 replace
it. Nothing else moves into v0.10.2's scope.

**Measured (the 12-02 precompute, read offline here; inputs = the architect's 12-01 transcription;
records under `<home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/`;
summary `<home>/.cache/eta-rxncat-tmp/v0102-arch/pm_summary.json`, A2 `a2_check.json`, M1 `m1_check.json`):**

| | PM1 UMA at SI geometries (qRRHO, 1 M) | PM2 UMA optimised (qRRHO, 1 M) | GFN2 (PM3 / PM2) |
|---|---|---|---|
| ΔΔG‡ (SS − RR) | **+0.487** (RRHO +0.483) | **+3.548** (RRHO +3.715) | — |
| ΔΔE‡ (SS − RR) | **−1.061** | +3.404 | gas −1.019; ALPB(toluene) −0.568 (SP at SI geometries) |
| ΔG‡ M4 + R2 → TS5RR | 6.414 | 3.089 (TS5SS 6.637) | — |
| ΔE‡ M4 + R2 → TS5RR | −9.461 | −15.752 | gas −17.294; ALPB −15.281 |
| TS5RR ν; C3–C71; H86 | −392.2; 2.291; on O69 | −484.8; 2.182; **on N85** (bonds formed (85, 86), broken (69, 86)) | P-RFO `wall_time_exceeded` at 1697 s (81 steps); best frame C3–C71 2.370, H86 on O69 |
| TS5SS ν; C3–C71; H86 | −460.2; 2.205; on N85 | −445.9; 2.182; on N85 (no bond change) | not run |
| A2 (default window; active set below) | pass: KE 0.86 / 0.88, overlap 0.667 / 0.861 | pass: KE 0.89 / 0.88, overlap 0.832 / 0.854 | — |
| H86 share of the mode KE (RR / SS) | 0.055 / 0.005 | 0.004 / 0.003 | — |
| Minima | M4, R2: 0 modes < −20 cm⁻¹; \|F\|max 0.010 / 0.028 | converged, 22 / 25 steps, no bond change | — |
| Walls, VRAM | 23–35 s per job, ≤ 0.50 GB | TS 176 / 215 s search (197 / 236 s slot), min 15 s; ≤ 0.51 GB | TS5RR 1697 s (CPU), RSS 0.71 GB |

The DFT single points of the 12-02 batch were skipped by lead ruling (the VRAM guard predicted CPU,
15–148 GB). None is needed.

**TS active set and frozen atoms.** `active_atoms` = [3, 69, 71, 85, 86] (C3, O69, C71, N85, H86; SI order,
0-based): the forming pair plus the proton triad (red team H-1). `forming_bonds` = [[3, 71]]; no breaking
bond. `constrained_core` = the same five. The binder adds the face closure (ADR-0078) for the frozen set;
it is inert under seeds-only, because no pre-relax or sampler runs. The A2 numbers above use this set.

---

### Checklist 3 — Licence and data-use check (re-verified 2026-12-04; nothing copied from rev 0)

| Paper | What it is used for | Licence as found | Data use |
|---|---|---|---|
| Wang, Qu, Wei & Lan, JOC 2020 (10.1021/acs.joc.0c00769) | The case: the four structures, their printed G / G corr / imaginary lines, and the quotes for L1, L3, L8 | Article (TJ's ASAP copy, p. A): "© XXXX American Chemical Society", and no open-access or Creative Commons statement anywhere in the text. SI: no licence or copyright statement (a full-text search). Crossref `license`: only the STM text-and-data-mining policy URLs (Crossref prefix `10.15223`, policy-029, -037 and -045), with no CC licence | Under **Q-E2 A** (TJ, 12-01), commit exactly the four XYZ files and the cited printed lines (one quote per number, v0.10.1 M-5) plus eta's own derived records. Never commit a PDF, a PDF file name, SI prose, a figure or the copy's download stamp line (red team L-3). SOURCES.md and `docs/licence-inventory.md` "Third-party data" record: the DOI, page ranges, "© American Chemical Society; SI: none stated", what is committed, and the date read |
| Fu, Jiang, Zhu, Torres & Chi, ACIE 2014 (10.1002/anie.201402620) | A citation for the experimental 94 % ee, which is printed in JOC 2020 | Not opened. No copy is in TJ's folder | Nothing is taken from it. It is a citation only, in README References and the tutorial |
| Grimme 2012 (10.1002/chem.201200497) | qRRHO; every ΔG | already in README References | citation only |
| UMA, OMol25, GFN2-xTB, ALPB, M06-2X, 6-31G(d,p), IEF-PCM | methods | already in README References (`d3df4ca`) | citation only |
| Yu et al. 2025 (JPCA) | **not used** (Q-E1 A) | — | nothing; Q-E6 |

Software: no new dependency, Python or JS (ADR-0010/0014). Every engine is unchanged (`uma_direct`,
`xtb_subprocess`).

---

### Checklist 4 — Tutorial, E2E and review-page plan

**Tutorial** `docs/tutorials/nhc-michael-wang2020.md` follows the CPA tutorial's structure (first block "from
a source checkout", `$ETA_CASES`; fences exactly ```` ```sh eta-run ````):

1. `eta-rxncat case check "$ETA_CASES/nhc-michael-wang2020/case.yaml"`.
2. `eta-rxncat run …/plans/uma.plan.yaml --store nhc.sqlite --out run-uma`.
3. `eta-rxncat summary run-uma/scheduler_run.json --plan … --out summary-uma`.
4. `eta-rxncat case compare … summary-uma/summary.json --out comparison`.
5. The bundle block, the same Python pattern as the CPA tutorial (`export_scheduler_run(…,
   case_comparison=…)`, `write_review_bundle`).

It covers:
- the reaction (a Michael addition, not a cross-benzoin), and why one step and four structures;
- L1 vs L2 level; PCM vs gas; 1 atm vs 1 M with the assumed defaults (Q-E7);
- **the proton:** RR's H86 sits on O in the paper's PCM TS, and eta's gas-phase UMA TS puts it on N (Q-E5);
- why only the ΔΔG‡ sign gates (UMA reproduces the sign, not the size; UMA's ΔΔE‡ at the SI geometries is
  opposite in sign);
- the C2 known mismatch (the SI's 4.4 is its own subtraction of 6.9 from 11.5);
- the experiment gap (94 % ee ≈ 2.1 kcal/mol, against 4.6–5.3 computed);
- σ provisional on the TSs;
- citations: JOC 2020, Chi 2014, UMA, OMol25, GFN2-xTB, ALPB, and Grimme 2012 on every ΔG.

**E2E.** No new file. `tests/e2e/test_case_studies.py` gains the id `nhc-michael-wang2020` automatically,
marked `mlip_uma` (the tutorial plan's engine) and also `xtb` (the ALPB refinement level). Under
`ETA_RXNCAT_ACCEPTANCE=1` a skip fails. It asserts every comparison row is present and K1 `pass`. Slice 01
proves the tutorial offline with a fake-engine plan (the `tests/unit/test_tutorial_runner.py` pattern).

**Review page (TJ's Phase 3, built by the advisor; the repo bundle carries the case section).** One page,
one row per item, each with an empty confirm/reject column:
- **Each TS (Q-C8)**, from `case_ts_review.py` (G-3): the id `TS5RR.t1.uma.m0` etc., the imaginary
  frequency, the mode count, the bond-distance changes along the mode (0-based), the xyz + mode file paths
  for the rotatable 3D view with the animated mode, and G-2's start → end record (the proton O69 → N85 on
  TS5RR, with distances). Rows are for UMA and for GFN2 where a member exists; a GFN2 TS with no member is
  listed with its failure reason.
- **Each minimum:** M4, R2, with the lowest frequencies (no imaginary mode) and the topology audit.
- **The comparison table** (K-rows, the gate verdict, the literature beside it), the C2 known mismatch,
  and any unconfirmed transcription.
- **TJ's 12-04 seed lines** are shown as "unsure, provisional", so the Phase 3 verdict replaces them.

The repo bundle's case section needs no code: `review/bundle.py`'s "Case study" section, fed this
case's comparison. Its "eta favours the minor TS" wording reads correctly because every dd row is SS − RR.

---

### Checklist 5 — Rough cost

| Work | Engine | Estimate | Reservation | Seat |
|---|---|---|---|---|
| Resolve: transcription, coordinate check vs the precompute inputs, `case check` / `bind_plan` on scratch | none | < 1 h, offline | — | spec-resolve |
| Resolve, **only if** its transcription is not coordinate-identical to the 12-01 inputs: re-run PM1 + PM2 | UMA | ~10 min GPU (4 SP+Hessian ≈ 2 min, 2 minima ≈ 1 min, 2 P-RFO ≈ 7 min) | `--ram-mb 7168` | spec-resolve |
| Slice 01 (offline) | none | CPU suites ~30–45 min | `--ram-mb 4096` | build-execute, build-audit |
| Slice 02 UMA tutorial E2E | UMA | ~10 min GPU wall (PM2 slot walls 27 + 25 + 197 + 236 s, plus FD Hessians and ALPB SPs). Timeout 2 × 485 s = 970 s (floor 900). Peak VRAM ≈ 0.5 GB, against a 7168 MiB reservation | `--ram-mb 7168` | build-execute |
| Slice 02 GFN2 plan | xtb, CPU | ≤ ~1.1 h: 2 TS P-RFO at the 1800 s default `max_wall_time_s` (TS5RR did not converge in 1697 s), plus 2 minima. Timeout 5400 s (the ceiling) | `--ram-mb 4096`, `MemoryMax=3G` | build-execute |
| Slice 02 TS review, bundle, record | CPU | minutes | — | build-execute |
| Audits 01–03 (re-runs in a worktree) | CPU (+ an optional UMA E2E re-run, ~10 min) | ~1–1.5 h CPU | per SR-2 | build-audit |
| Slice 03 verdict suites | CPU | ~45 min | `--ram-mb 4096` | build-execute |
| Phase 3 page | none | — | — | advisor-lead (builds), TJ (reviews) |
| DV rows, close-out | none | — | — | desk-scribe |

**Totals: GPU ≈ 0.3–0.5 h** (UMA only; no DFT). **CPU ≈ 4–5 h** across slices and audits. Optional
measurement M-R6 (GFN2 minima + GFN2 TS5SS P-RFO, ≤ 40 min CPU) only sharpens slice 02's GFN2 timeout. I
recommend skipping it.

---

### Checklist 6 — Dependencies, order and base

- **Base: `main` `d3df4ca`** (v0.10.1 released). Not stacked; no merge step. The red team's H-2 and the
  lead's stacked-base ruling no longer apply.
- **Before compile:** resolve's transcription (R2) and M-R1…M-R5 below.
- **TJ:** Q-E5 and Q-E7 before slice 01 writes K1 and L6′; Q-E6 before slice 03. The early transcription
  row (written by slice 01) does not block until slice 02 applies its answer.
- **Slices (recommended: 3):**

| Slice | Name | Heavy? | Depends on | TJ |
|---|---|---|---|---|
| 01 | nhc-case-data-tutorial | no | compile; Q-E5, Q-E7 | writes the early transcription row (E1 values, E2 structures + index lists) |
| 02 | nhc-e2e-phase3 | **yes** (only heavy slice) | 01 audited; early row answered | writes the Phase 3 body; audited before TJ's wait |
| 03 | verdict | no | 02 audited + TJ Phase 3; Q-E6 | — |

  **Critical path:** compile → 01 → audit → 02 → audit → TJ Phase 3 → 03 → audit → push.
- **Why 3, not the lead's rev 0 ruling of 4.** The lead's 4 slices rested on red team H-3 (ADR-0027: a
  record slice, then the gate, then a verdict slice) and H-2 (the stacked merge belonged in slice 04).
  ADR-0027 still holds with 3: slice 02 is the record slice, audited before the wait, and slice 03 is the
  verdict. H-2 is gone. With no `src/` work, data and tutorial are one offline slice of test-side files,
  docs and data. That is the v0.10.1 slices 04 + 05 shape without its RunData/bundle code. **If the lead
  prefers v0.10.1's audit granularity**, split 01 into 01 data (case directory, PM, G-1, the per-case
  test) and 02 tutorial (tutorial, G-3 helper, offline run). That makes 4.

---

### Checklist 7 — Roadmap citation rule (TJ 12-04) in the verdict slice's acceptance

Slice 03 acceptance includes, verbatim as gates:

1. README Roadmap: v0.10.2 moves from "Planned" to "Built". Its line carries the citations of the papers
   **actually used**: "Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446,
   DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769)", plus the experiment source
   "Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506–6510,
   DOI: [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620)" (authors, journal, year,
   volume, pages, DOI link). Yu 2025 is placed per Q-E6.
2. The **v0.10.1 Built line** gains its missing citation: "Falcone, B. N.; Grayson, M. N. *Org. Biomol.
   Chem.* **2021**, *19*, 3656–3664, DOI: [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)".
3. README `### References` holds JOC 2020 and Chi 2014. (Slice 01 adds them, because `case check`'s
   `doi_not_in_readme` needs them in place first; slice 03 verifies.)
4. `tests/unit/test_references.py` is green after the design export (v0.10.1 field note: it scans the
   exported design docs).
5. Proof: the README diff of the Roadmap block, quoted in PROOF.

(This is TJ's citation standard. It is not eta's ADR-0074, which is the topology audit.)

---

### Requirements (by slice)

**Slice 01 — data, tools, tutorial (offline)**

- **R1 Directory.** `tests/e2e/data/cases/nhc-michael-wang2020/`: `case.yaml` (`family: nhc`),
  `xyz/{M4,R2,TS5RR,TS5SS}.xyz`, `graph/nhc.graph.yaml` (ReactionGraph schema 1: M4 and R2 `reactant`,
  priority 1, templates in AddHs(SMILES) order; TS5RR / TS5SS `transition_state` in SI order, `pathway:
  rr` / `ss`; edges M4 → TS, R2 → TS; thermo qRRHO, 298.15 K, 1 M), `plans/uma.plan.yaml`,
  `plans/gfn2.plan.yaml`, `SOURCES.md`. PM record `docs/prd/v0.10.2/measurements/PM.json` from G-1.
- **R2 Transcription (POLICY R6).** Resolve transcribes first and pins it in the mission: each XYZ sha256
  in the v0.10.1 XYZ format (`N` / a comment line / `<El> <x> <y> <z>`, SI digit strings verbatim, single
  spaces, LF, final LF), page ranges, the G / G corr / imaginary lines, and the article quotes. Slice 01
  re-transcribes without reading resolve's files and must match byte for byte; a mismatch is
  stop-and-report.
- **R3 Literature values and comparisons** as in Checklist 1. `confirmation: unconfirmed` until the early
  row returns (L2 carries `known_mismatch` per Q-S1 A).
- **R4 Plans.** `uma.plan.yaml`: level `uma` (`uma_direct` uma-s-1p2p1, geomeTRIC; P-RFO for TSs) and a
  refine level `gfn2_alpb_toluene` (single points, report-only). `seeds_only_bool: true` on both species
  bindings and on `ensemble_options`. TS bindings `forming_bonds [[3, 71]]`, `constrained_core [3, 69, 71,
  85, 86]`, `reactant_node_ids [M4, R2]`, no `forming_window_angstrom`. `selectivity_kind: ee`.
  `topology_policy` stays at its default `gate` (minima only; PM2 shows no bond change on M4 / R2).
  `gfn2.plan.yaml`: the same graph on `xtb_subprocess` GFN2, level `gfn2`, P-RFO `max_wall_time_s` at its
  1800 s default. Both bind offline (`bind_plan`).
- **R5 M1.** The declared SMILES of M4 and R2 come from the SI geometry (`DetermineBonds(charge=0)`,
  `AssignStereochemistryFrom3D`) and are checked against `perceive_bonds`. Expected: this revision's
  `m1_check.json` (M4 neutral dienol, one stereocentre; R2 neutral). A mismatch is stop-and-report; never
  hand-edit.
- **R6 G-1** `derive_case_pm.py` generalized, with the CPA byte-equal regression test.
- **R7 G-3** `tests/e2e/case_ts_review.py` with its offline test (G-2's start → end record included).
- **R8 Per-case test** `tests/unit/casestudy/test_nhc_case.py`, after `test_cpa_case.py`: pins, one element
  order, M4 ⧺ R2 = each TS's element sequence (L-4), index lists named `si`, transcription hashes = the
  quote bytes, confirmations, M1, the gate = the PM record, `bind_plan` on both plans, the seeds-only pool
  is exactly the seed.
- **R9 Tutorial** (Checklist 4) and its offline fake-engine run.
- **R10 Citations / licence rows.** README References gain JOC 2020 and Chi 2014 (Crossref-verified
  DOIs). `docs/licence-inventory.md` "Third-party data" gains the JOC rows (Checklist 3). SOURCES records
  the Table S1 0.7 kcal/mol note, the plausibility limit, the σ note and the Q-E7 label.
- **R11 Early transcription row body** (to TJ via the lead): E1 = every printed value; E2 = the four
  structures, their index lists and the active set.

**Slice 02 — heavy E2E, TS review, Phase 3 body**

- **R12 First:** apply TJ's early-row answer to `confirmation` blocks only. `case check` exits 0; commit
  `case.yaml` alone before any engine run (the v0.10.1 slice 06 pattern).
- **R13 Runs** (SR-2), UMA first: `test_case_studies.py -k nhc-michael-wang2020` with
  `ETA_RXNCAT_ACCEPTANCE=1`, `--basetemp <scratch>` (keeps the store), and the junit out; then
  `eta-rxncat run` + `summary` + `case compare` on `plans/gfn2.plan.yaml`. Expected (do not tune): UMA K1
  `pass` if the pipeline matches PM2 (+3.55), with TS5RR's proton on N; GFN2 TSs may end
  `ts_search_failed:wall_time_exceeded` or `seed:ts_search_failed:no_reaction_mode` (the CPA field note):
  rows `missing`, report-only, a Known issue.
- **R14 TS review:** `case_ts_review.py` on the UMA run (and on the GFN2 run where members exist) →
  `ts_review.json`, xyz and mode files.
- **R15 Candidates, bundle, record:** candidates to `tests/candidate_outputs/v0.10.2/<case>.<engine>/`
  (including `ts_review/`), committed alone. One bundle with the case page; verify the manifest. Replace
  the junit `hostname` (v0.10.1 field note). `acceptance_record_case.py --case nhc-michael-wang2020
  --version 0.10.2` → `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`, fail-closed.
- **R16 Phase 3 body** from the slice's own scratch outputs (Checklist 4 content); ΔG values re-cite
  Grimme 2012.

**Slice 03 — verdict (after TJ's Phase 3 answer)**

- **R17 Release files:** 0.10.2 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; CHANGELOG
  `[0.10.2]` with Known issues (GFN2 TS outcome, σ provisional, the proton move, G-2's product gap);
  README pitch/Features, a "Case studies" entry for the NHC tutorial, and Checklist 7; DISCREPANCIES
  marked; verdict block from real suite runs (counts, skips; the record's E2E skips = 0).
- **R18 Design export:** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and
  RedTeam_Report into `docs/prd/v0.10.2/design/`, one call per file; then sweep the exported copies for
  `\.pdf\b` and replace each hit with its citation (lead ruling M-6); record the count; scrub gate exit 0.

### Measurements for resolve (pre-compile; offline unless noted; every heavy one through the host line)

- **M-R1 Transcription equality.** Transcribe per POLICY R6 into `<scratch>/xyz/`, then compare the
  element order and coordinates with the 12-01 precompute inputs (sha256 above). Write
  `<scratch>/coord_equal.py` with the Write tool (no heredocs), then run `python3 <scratch>/coord_equal.py
  <scratch>/xyz `<home>`/.cache/eta-rxncat-tmp/precompute-v010/inputs/v0.10.2`.
  If the coordinates are identical (max |Δ| 0.0 Å), the PM records apply to the pins. Otherwise re-run
  PM1 + PM2 (UMA, `hacf-host.py job run --job v0102-pm --rig eta-rxncat-hacf --ram-mb 7168 -- bash -c
  '<host check> && <runner command>'`, ~10 min).
- **M-R2 A2 / proton / M1 re-check on the pins** (seconds, offline): `uv run --no-sync python -I
  `<home>`/.cache/eta-rxncat-tmp/v0102-arch/a2_check.py` and `… m1_check.py` with `INPUTS` pointed at the
  pinned files.
- **M-R3 Binding:** `uv run --no-sync python -c "from eta_rxncat.orchestrator.run_plan import
  load_run_plan, bind_plan; [bind_plan(load_run_plan(p)) for p in ('<scratch>/case/plans/uma.plan.yaml',
  '<scratch>/case/plans/gfn2.plan.yaml')]"`. This proves the bimolecular `reactant_node_ids` and the seeds.
- **M-R4 `case check` on the scratch case** (nested-`difference` ΔG‡, C1/C2, the sign gate basis):
  `uv run --no-sync eta-rxncat case check <scratch>/case/case.yaml --readme <scratch>/README.md`. The
  scratch README carries the two new References entries.
- **M-R5 Basis values** recomputed from the records: K1 = [PM1 qRRHO +0.487, PM2 qRRHO +3.548]; both
  `> 0` with L4's sign (`check.py:263-266`).
- **M-R6 (optional; I recommend skipping it):** GFN2 minima of M4 and R2 and a GFN2 P-RFO of TS5SS
  (`--ram-mb 4096`, `MemoryMax=3G`, ≤ 40 min CPU), only to sharpen the GFN2 timeout.
- **Blast radius:** `python3 .agents/scripts/hyper_ledger.py impact --files tests/e2e/derive_case_pm.py
  tests/e2e/case_ts_review.py tests/unit/casestudy/test_nhc_case.py docs/tutorials/nhc-michael-wang2020.md`
  at `d3df4ca` (not run here: the brief keeps planning off the graph).

### Slice rules (every slice SPEC carries these; as v0.10.1, updated)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exit 0, with no baseline raise without a lead
  ruling. Placeholders `<home>`/`<seat>`/`<queue-item>`/`<planning>` in proofs. No queue ids, seat
  addresses or home paths in commits. No PDF, no PDF file name, no SI prose, no download stamp; a quote is
  the one printed line holding the number.
- **SR-2 Heavy runs** (slice 02, resolve's optional PMs, and any audit re-run only): `python3
  `<home>`/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb
  <N> -- bash -c '<host check> && <command>'`. **UMA `--ram-mb 7168`** (8 GiB floor); GFN2 `--ram-mb
  4096` under `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` (6 GiB floor); CPU suites
  `--ram-mb 4096`. No `--gpu`. Exit 75 means re-submit and is never a verdict. A cap kill or timeout is
  stop-and-report. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, and `ETA_RXNCAT_XTB` set (without
  it the xtb E2E silently skips).
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`. Candidates are committed
  alone; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free lists; measured tolerances; doc claims derived from
  records; atom indices SI 0-based everywhere (the runner's 1-based labels are converted in one place, a
  v0.10.1 field note); `uv run --no-sync`.
- **SR-5 Process.** `hyper_codegraph.py index` first; the updater once after the commit; the ruff format
  oracle `--extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal
  `rm -f`; stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag
  or promote; never touch older missions or `PRDs/`; commits under the machine's git identity with the two
  footer lines (`Agentic-Assistant`, `Agentic-Framework` from `.agents/hacf-manifest.json`), no co-author
  trailer, never `--no-verify`.
- **SR-6 Citations.** Every ΔG cites Grimme 2012; every paper relied on is in README References and is
  re-cited in the tutorial and E2E docs; verified DOIs only; `test_references` green.
- **SR-7 Clean room.** Never open Eta_Scripts/nMap.

### Blast radius (hypothesis; resolve measures it, see above)

| Area | Files | Change | Slice |
|---|---|---|---|
| case data | `tests/e2e/data/cases/nhc-michael-wang2020/**`, `docs/prd/v0.10.2/measurements/PM.json` | new | 01 |
| test tools | `tests/e2e/derive_case_pm.py` (generalized), `tests/e2e/case_ts_review.py` (new), `tests/unit/casestudy/test_nhc_case.py` (new), their unit tests | test-side | 01 |
| docs | `docs/tutorials/nhc-michael-wang2020.md`, `docs/licence-inventory.md`, README References | new / additive | 01 |
| heavy | `docs/prd/v0.10.2/{ACCEPTANCE_RESULT.json,…}`, candidates | run | 02 |
| release | `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, README, CHANGELOG, DISCREPANCIES, `docs/prd/v0.10.2/design/**` | verdict | 03 |

No new graph node. No `src/` file changes except the version.

### Proposed lore (for TJ via `/hyper-lore-approve`; seats never approve)

- **Field note:** "A UMA TS search from a PCM literature TS can move a proton held only by a short,
  strong H-bond. With seeds-only, nothing records it: audit the final TS against the SI start in the case
  review."
- **Field note:** "A paper whose SI prints only opt-level PCM energies gives eta no reproducible printed
  barrier. Gate only the Δn = 0 sign, anchored on the SI-derived value."

### Dependencies

Runtime unchanged. Engines: `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 + ALPB. Inputs: the v0.10.1
harness at `d3df4ca`, the 12-02 precompute records, Wang et al. 2020 (TJ's copies of the article and SI,
never committed).

## 6. Negative Constraints

- **DO NOT** gate any printed value (L1, L2, L3), C1/C2, the experimental ee, any GFN2 or ALPB value, any
  barrier or ΔΔE row, or any unconfirmed transcription.
- **DO NOT** gate a window on K1: PM1 (+0.49) does not clear the 1 kcal/mol margin (Q-E3 A → sign).
- **DO NOT** call an L1/PCM value "the gas-phase value", or show a 1 atm value beside eta's 1 M one
  without the shift.
- **DO NOT** hide or "fix" the TS5RR proton move: report it (Q-E5). Never hand-edit a SMILES, a proton
  position, an index list or a window; stop and report.
- **DO NOT** add a `src/` change except the version; the G-2 product fix is a note to the lead.
- **DO NOT** transcribe anything from Yu 2025 or any JOC structure beyond the four.
- **DO NOT** commit a PDF, a PDF file name, SI prose, a figure or the download stamp.
- **DO NOT** run a conformer search, openconf, ETKDG or CREST on the four nodes (seeds-only).
- **DO NOT** name the TS pathways other than `rr` / `ss`.
- **DO NOT** run heavy commands outside slice 02, resolve's optional PMs and audit re-runs; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote; never open
  Eta_Scripts/nMap; never edit `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| TJ answers Q-E5 B or C | low–medium | B: no gate; C: +1 src slice | B is a data change in slice 01; C is replanned before compile |
| UMA run's TS5RR differs from PM2 (another proton or C–C outcome) | low | K1 value moves | The sign gate has a 3.5 kcal/mol cushion on PM2; a `fail` is reported at Phase 3, never tuned |
| Resolve's transcription not coordinate-identical to the precompute inputs | low | PM records do not apply | M-R1; ~10 min UMA re-run |
| `ts_review` gives `mode_unavailable` on a seeds-only member | low | Q-C8 row lacks a mode | G-3 offline test; the row lists it, never skips; the store is kept with `--basetemp` |
| GFN2 TSs do not converge | high | GFN2 TS rows `missing` | report-only, Known issue |
| The nested-`difference` ΔG‡ trips a unit check | low | L6 / L7 rows | M-R4 before compile |
| Q-E7 answered B | medium | L6/L6′/K3 dropped | data-only change |
| σ provisional misread on the barrier rows | medium | confusion | tutorial + SOURCES note; ΔΔG‡ unaffected |
| Scrub catches a PDF name or home path in the design export | medium | push blocked | SR-1 + R18 sweep; this draft names no PDF file |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | `eta-rxncat case check tests/e2e/data/cases/nhc-michael-wang2020/case.yaml` exits 0. The four XYZ equal the pins. L4–L7 and C1/C2 recompute within half their last digit. Both plans bind. `test_nhc_case.py` is green. The CPA `PM.json` re-derives byte-equal. `case_ts_review.py`'s offline test is green. The offline tutorial run passes. `test_references` is green. |
| G2 | UMA tutorial E2E and GFN2 plan: skips = 0. K1 present and `pass` (or TJ's Phase 3 ruling). `ts_review.json` lists TS5RR and TS5SS with ν and mode files and the start → end record. `ACCEPTANCE_RESULT.json` is fail-closed. Phase 3 body written. |
| G3 | 0.10.2 everywhere; CHANGELOG; Checklist 7's five gates; DISCREPANCIES; design export with 0 `\.pdf` names; `publish_scrub.py` exit 0; suites green. |
