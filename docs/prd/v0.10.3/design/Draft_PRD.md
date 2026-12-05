---
intent: 'eta v0.10.3: the Ru catalyst-family case study on the released v0.10.1 harness (stacked on v0.10.2). The case is the [2+2] cycloaddition step of Martínez & Trzaskowski 2022: the ethene π complex 4atrans, the bottom-bound TS 5a‡trans and the side-bound TS 5a‡cis (100-atom neutral singlets). The metal-species groundwork (GW-1) already shipped in v0.10.0, so the release needs only three small additive case contracts, the case data, a tutorial, one heavy E2E with the Phase 3 page, and the verdict.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
---

# SuperPRD: eta v0.10.3 — Ru Case Study ([2+2] cycloaddition, Martínez & Trzaskowski 2022)

**Draft rev 1, architect, 2026-12-04.** Queue row `<queue-item>`. This document **replaces** the 12-01 set
(Draft_PRD `8a43d1f9…8290`, amendment 1 `fcc2cd74…a9ad5`, amendment 2 `a18d986f…d988`) and folds in their
red team (`d7801f77…307e`, 1C/4H/5M/5L) and the lead's README rulings. It stands alone; resolve compiles
from this file. Every change from the 12-01 set, with its reason, is in `CONFLICTS_rev1.md` beside it.

- **Base:** stacked on v0.10.2 HEAD; final base = the v0.10.2 release sha, merged in by the lead before the
  verdict. Every code fact below was read at **`d3df4ca`** (`main` = `origin/main` = tag `v0.10.1^{}`) with
  `git show d3df4ca:<path>`. v0.10.2 adds no `src/` change (its rev 1, Checklist 2), so the `src/` facts
  hold at v0.10.2 HEAD. Resolve re-derives each cited symbol at the real base; where code differs, the
  code wins and the difference is a finding.
- **Version:** 0.10.2 → **0.10.3**.
- **Compile timing:** after the v0.10.2 compile, on the stacked branch (a mission compile edits the root
  `SPEC.md`). TJ's answers to Q-F4 and Q-F5 are needed before compile, because Q-F5 decides whether slice
  01 carries a third contract.
- **Lore:** `lore_refs` are all CANON. Context only (PROPOSED, not binding): ADR-0074 (topology audit),
  ADR-0078 (frozen atoms), ADR-0085 (identity = heavy-atom graph + H counts), ADR-0089 (literature-value
  policy), ADR-0090 (a case study is a seeds-only case directory). The draft obeys them anyway.
- **What did not change from 12-01:** the paper, the three structures, Q-F1 B (a fuller case, with the
  minimum and the 18.9 barrier), Q-U1 A (no perception change; the metal bond rule is v0.10.4's), the
  neutral-singlet model, and Peschek 2019 as kinetics-only background.

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Plan ahead | lead brief 12-04 | "In parallel, can we start planning out the other point versions of ETA?" | This rev 1. v0.10.2 is built first, alone. |
| Q-F1 | 12-01 | **"B: Groundwork + fuller case"** | 4atrans joins as a minimum; the 4atrans → TS_trans barrier gates. The groundwork turned out to be already built (Checklist 2). |
| Q-F2 | 12-01 | **"B: Both ddG and ddE (Rec)"** | ΔΔG‡ gates. ΔΔE‡ cannot gate on the released harness (no E in `summary.json`, v0.10.1 DV-02), so **Q-F4** re-asks it. |
| Q-F3 | 12-01 | "A: Layered metal rule (Rec)" | **Superseded** by Q-U1 A. |
| Q-U1 | 12-01 (red team) | **"A: No change now (Rec)"** | No `perceive_bonds` change in v0.10.3; GW-2 → v0.10.4. |
| Seeds | 12-04 page | "Geometry looks good but needs vibrations to be sure." (all 8 v0.10.3 lines `unsure`) | Provisional accept. The Phase 3 page shows each TS's imaginary frequency and mode (Q-C8). |
| Q-C8 | v0.10.0 | every Phase 3 row lists each gated TS: id, imaginary frequency, bond-distance changes along the mode, xyz/mode paths, an empty confirm/reject column | Checklist 4. |
| Citations | TJ 12-04 | when an item moves Planned → Built in the README, its citations move with it (authors, journal, year, volume, pages, DOI link), citing the papers actually used | Checklist 7. |
| Q-E6 (v0.10.2) | TJ 12-04 | "Keep as future Planned item (Rec)" | The precedent for a considered-but-unused paper. Peschek 2019 is different: it **is** cited (tutorial background), so it stays in References and is not a Built-line citation (Checklist 7). |
| Standing | culture | core MIT/BSD only, engines may be copyleft; `PRDs/` read-only; verified DOIs only; any ΔG cites Grimme 2012 (DOI 10.1002/chem.201200497); never commit PDFs or PDF file names; publish scrub gate; Phase 3 is TJ's, never promote; clean room (never open Eta_Scripts/nMap); never read `spec/archive/` or `tests/candidate_outputs/` | SR-1…SR-7. |
| Host | lead 12-04 | UMA reserves `--ram-mb 7168`; GFN2 `--ram-mb 4096` under `MemoryMax=3G`; CPU suites `--ram-mb 4096`; no `--gpu` | SR-2. |

### TJ questions opened by rev 1 (one row each to the advisor, tag `question-for-tj`; ids in the hand-off)

Both are scope or lore (an ADR-0035 exception) and so are TJ's, not the advisor's. They continue after
the highest id in the planning folder (Q-F3, Q-U1).

| Id | Decision | Options | Recommended | Needed by |
|---|---|---|---|---|
| **Q-F4** | TJ chose Q-F2 B ("Both ddG and ddE") on 12-01, when the harness was only planned. The released `case compare` reads only G from `summary.json`; there is no electronic energy anywhere in a run's summary (v0.10.1 DV-02; `casestudy/compare.py:146-151`). How should the gas ΔΔE‡ (L2, 10.777) be treated? | **A:** report-only. The tutorial and the page show the measured UMA ΔΔE‡ beside 10.777, as v0.10.1 and v0.10.2 do for their ΔE rows. No `src/` work; the gates are ΔΔG‡ and the 18.9 barrier. **B:** build it: `summary.json` node rows gain an electronic energy and `node_difference` gains `energy: g \| e` (additive; slice 01 grows by one contract and its digest tests). L2 gates. **C:** drop L2 from the case entirely. | **A.** It is the v0.10.1/v0.10.2 pattern. B changes the summary file every case and tier writes; that is a cross-cutting contract and belongs in a release that needs E gates broadly, not in a stretch case. | compile |
| **Q-F5** | ADR-0035's identity check needs the imaginary mode to overlap the forming C–C stretch by ≥ 0.50. Measured with eta's own `validate_transition_state` on the 12-02 UMA Hessians: **TS_trans 0.474 at the SI geometry and 0.420 after UMA optimisation (fail); TS_cis 0.511 (pass, barely).** The mode is a real [2+2] motion: the alkylidene C moves toward the whole ethene (C1–C94 stretch component +0.67, C1–C95 +0.36), which caps a one-pair overlap below 0.50. Under seeds-only, a failed check leaves TS_trans with no member, so the 18.9 barrier and ΔΔG‡ rows go missing, and a missing gated row is a fail. | **A:** a per-TS threshold, `min_forming_stretch_overlap` on the TS template binding (additive; default = the global 0.50; plan digests unchanged). It is set to **0.35** on both Ru TSs by a written rule: the lowest measured overlap (0.420), minus a 0.05 cushion, rounded down to 0.05. This is the v0.10.1 Q-V1 per-TS forming-window precedent. The Phase 3 page shows each TS's overlap and threshold. **B:** a global rule: TSs that contain a d-block metal use 0.40. That amends ADR-0035 for v0.10.4–v0.10.6 too, on one family's evidence, with a 0.02 margin on TS_trans. **C:** hold the Ru case. v0.10.3 ships only the contracts and the case data, report-only, and the metal TS identity rule is designed in v0.10.4 with GW-2 against the Pd/Ir/Ni TSs. | **A.** It is per node, measured, written down and visible, and it changes no organic default. B generalises from one family; C gives TJ no Ru result before v0.10.4. | compile (it decides whether slice 01 carries G-C) |

The four Ru lines of TJ's 12-04 seed page (Q1–Q4, all "unsure") are answered by evidence here, so no row is
reopened: Q1 (forming bond C1–C94 / C1–C95) is measured and leads to Q-F5; Q2 (charge 0, singlet) stays on
the early row, now with the measured UMA singlet–triplet gaps; Q3 (GW-1, record-only audit) is
already built (Checklist 2); Q4 (empty `selectivity_atoms`) is inert under seeds-only, because no sampler
runs.

## 1. Introduction & Goals

**Problem.** The roadmap promises one catalyst-family case study per point release. v0.10.3 is the first
metal family. On 12-01 eta could not bind a Ru minimum, and the plan built the groundwork itself (GW-1).
**v0.10.0 built that groundwork** (`d1f03c8`, slice 04 "metal-species"): `identity: perceived_graph`
species, the capped-σ policy, heavy-atom dedup for metals and a record-only audit for metal graph
species. It also ran a Cu minimum and a Cu TS on UMA. What remains is narrower: the v0.10.1 case schema
cannot describe a minimum without a SMILES, nor an SI energy printed in kcal/mol, and the ADR-0035
identity check fails the Ru TS_trans mode (Q-F5).

**Solution.**
1. **Slice 01 (`src/`, offline):** two or three small additive case contracts, digest-neutral (G-A, G-B,
   and G-C under Q-F5 A).
2. **Slice 02 (offline):** case directory `tests/e2e/data/cases/ru-metathesis-martinez2022/` (three SI
   structures, `case.yaml`, graph, UMA and GFN2 seeds-only plans, SOURCES, the PM record), its per-case
   test, the tutorial and its offline run, README References, and the licence rows.
3. **Slice 03 (heavy):** the UMA tutorial E2E and the GFN2 plan, the TS review, the candidates, the bundle,
   the acceptance record and the Phase 3 body.
4. **Slice 04:** the verdict, after TJ's Phase 3 answer.

**Audience.** TJ; the v0.10.4–v0.10.6 planners (Pd, Ir, Ni are metals and reuse G-A/G-B/G-C); users
following the tutorial.

### Goals (each gated in §8)

- **G1 Contracts (slice 01).** G-A, G-B (and G-C) exist. Every committed plan's `plan_sha256`, and the CPA
  and NHC `case.yaml` loads, are byte-equal to the base. `case check` on the committed cases still exits 0.
- **G2 Data + tutorial (slice 02).** `eta-rxncat case check` exits 0 on the Ru case. The three XYZ equal
  resolve's pins. L1, L2, L3d, L6, L7 and C3 recompute. Both plans bind offline. The offline fake-engine
  tutorial run passes. `test_references` is green.
- **G3 Heavy E2E + Phase 3 (slice 03).** The UMA tutorial E2E and the GFN2 plan run with skips = 0. Every
  gated row is present (absent = fail) and `pass`, or TJ rules at Phase 3. `ACCEPTANCE_RESULT.json` is
  fail-closed. The Phase 3 body carries the Q-C8 TS table.
- **G4 Verdict (slice 04).** 0.10.3 everywhere, CHANGELOG, README (Case studies, References, the Roadmap
  move per Checklist 7), DISCREPANCIES, the scrubbed design export with 0 PDF or SI file names, and green
  suites.

## 2. Confidence Mandate

**Score: 6/10** (12-01: 5/10 with GW-1 as the long pole). GW-1 is gone from the critical path: it shipped
in v0.10.0, and this revision bound a 3-node Ru plan on the released code offline (Checklist 2,
"Measured"). The 12-02 precompute ran UMA on all three structures, and every number below is from those
records, read offline.

What holds the score up:
1. **The plan binds.** `load_run_plan` + `bind_plan` at `d3df4ca` accept `identity: perceived_graph`,
   seeds-only, one seed, for 4atrans. There are 32 heavy-atom automorphisms, so no `dedup_capped`. Ru's
   perceived neighbours are C1, C24, S73, C94, C95 (SI 0-based) at all three geometries.
2. **UMA reproduces every sign and a barrier close to the paper's.** At the SI geometries: ΔΔG‡ +8.58
   (L1 12.594), ΔΔE‡ +6.90 (L2 10.777), ΔG‡(4atrans → TS_trans) 18.49 (L3d 18.936). After optimisation the
   barrier is 15.91.
3. **The minimum is clean.** UMA optimises 4atrans in 39 steps with no bond change (Ru–S73 kept) and no
   mode below −20 cm⁻¹. The singlet is below the triplet at all three geometries.
4. **Both carry items are fixed** (Checklist 2).

What holds it down:
1. **Q-F5.** ADR-0035's overlap check fails TS_trans (0.420–0.474 < 0.50). Without TJ's answer there is no
   TS_trans member and no gate.
2. **TS_cis did not converge in the 12-02 UMA P-RFO:** `ts_search_failed:max_steps` after 100 steps, with
   the best frame at max gradient 1.1e-4 Eh/bohr (threshold 4.5e-4; the step criteria did not settle).
   The plan can raise the budget without code (Checklist 2, G-D); M-R4 must show it converges.
3. **UMA's ΔΔ values are 4 kcal/mol below the paper's.** A window tests eta's reproducibility, not
   agreement (POLICY.md). The tutorial says so.
4. **The model is unusual chemistry:** a predictive study of a hypothetical catalyst, computed neutral
   with a neutral bis-thione in place of two Cl⁻. TS_cis's UMA singlet–triplet gap is only 6.9 kcal/mol.

## 3. Scope

### In scope

1. Slice 01: the G-A and G-B contracts (and G-C under Q-F5 A), with digest and byte-equal tests.
2. Slice 02: transcription, the case directory, the PM record (via v0.10.2's generalized
   `derive_case_pm.py`), `tests/unit/casestudy/test_ru_case.py`, the tutorial and its offline run, README
   References, licence-inventory rows, and the early transcription row body.
3. Slice 03: TJ's early-row answers first, then the UMA E2E, the GFN2 plan, the TS review (v0.10.2's
   `case_ts_review.py`), candidates, the bundle, the acceptance record and the Phase 3 body.
4. Slice 04: the release files, the Roadmap citation move, and the design export.

### Out of scope

- Any `perceive_bonds` or topology-audit change (Q-U1 A; GW-2 and the docstring's wrong "covFactor 1.3"
  go to v0.10.4).
- Every other Ru structure: 1a, 3a, 4acis, 6a (MCB), 7a‡, 9a, paths b–f, 2a‡ (16.61i), and the
  propagation and E/Z study. 4acis stays out (red team §3): L7 is labelled as a reference, not a paper
  quantity.
- Peschek 2019 data of any kind. It is UV/vis kinetics of real HG complexes with ethene at 303 K, with no
  DFT and no coordinates. It is cited as background only (Checklist 3).
- An electronic-energy column in `summary.json` (Q-F4 A). An ADR-0035 change for organic TSs.
- DFT of any kind (the 12-02 M06/def2-SVP single points were skipped: the VRAM guard predicted 98 GB on
  CPU). Implicit solvent on UMA; charged or open-shell runs; the GUI; HTE/C.
- Conformer search: seeds-only on all three nodes. The `transition_metal` openconf preset is not needed.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want the first metal case to run eta's real species path, not a TS-only shortcut. | 4atrans binds as a `perceived_graph` minimum; the barrier and ΔΔG‡ come from one run. | P0 |
| US-002 | As TJ, I want each Ru number traceable, dual-transcribed and confirmed by me. | R2–R3: page/column locators, one-line quotes, equal transcription pairs, the early row. | P0 |
| US-003 | As TJ, I want each TS's vibrations shown before I confirm it. | Checklist 4: the page lists each TS with ν, the mode (xyz + mode file, distance changes), its overlap against its threshold, and the start → end record. | P0 |
| US-004 | As a later-family planner, I want metal case contracts that Pd/Ir/Ni reuse. | G-A/G-B/G-C are additive, generic over metals, and digest-neutral. | P0 |
| US-005 | As a user, I want the tutorial to explain why eta's numbers differ from the paper's. | R9: gas UMA vs PBF M06//B3LYP, qRRHO vs RRHO, the hypothetical neutral model, the overlap threshold, provisional σ. | P0 |
| US-006 | As TJ, I want the Roadmap to cite what was used. | Checklist 7, in slice 04's acceptance. | P0 |

## 5. Technical Specifications

---

### Checklist 1 — The case: step, species, literature values and provenance

**Paper.** Martínez, J. P.; Trzaskowski, B. Olefin Metathesis Catalyzed by a Hoveyda–Grubbs-like Complex
Chelated to Bis(2-mercaptoimidazolyl) Methane: A Predictive DFT Study. *J. Phys. Chem. A* **2022**,
*126* (5), 720–732. DOI 10.1021/acs.jpca.1c09336. Authors, title, journal, volume, issue, pages and
licence were verified at api.crossref.org on 2026-12-04. TJ's copy of the article is 13 pages (sha256
`f8d2d449…f911`) and the SI 72 pages (`bb29b156…1410`). Committed text names them only as "TJ's copy of
the article / SI" (SR-1).

**Step.** The [2+2] cycloaddition of the initiation phase. The bottom-bound ethene π complex **4atrans**
closes to the metallacyclobutane through **5a‡trans** (ethene trans to SIMes). The side-bound **5a‡cis**
(ethene cis to SIMes) is the competing TS. All three have one composition, C40H50N6ORuS2 (100 atoms,
416 electrons), so every gated value has Δn = 0. Article p. 724: "The energy cost associated with the
2,2-cycloaddition step is 18.9 kcal/mol, which is estimated via the 5a‡trans transition state"; p. 725:
"the energy cost of 31.2 kcal/mol to reach the MCB via 5a‡cis" (from 4acis, not in the case).

**Levels** (article pp. 721–722). Geometries and analytic frequencies: B3LYP-D3/LACVP\*\* (Jaguar 9.5),
gas. G = M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\* electronic energy + PBF(toluene) single-point solvation +
ZPE + thermal + (−TS), at 298 K. That is plain RRHO; no quasi-harmonic treatment is named. SI Table S3
(p. S10) prints, per structure: ZPE, S, H, **Egas** (a.u., B3LYP-D3/LACVP\*\*, gas), Esolv and **G**
(kcal/mol, absolute).

**Structures** (SI XYZ pages, column-aware; the red team's independent parse; resolve pins them. SI atom
order; indices below are **SI 0-based**, with the SI's 1-based labels in brackets, red team M-1):

| Case / node id | SI label | Role | Table S3 / XYZ | Egas (a.u.) | G (kcal/mol) | Imag. (cm⁻¹) | 12-02 input sha256 |
|---|---|---|---|---|---|---|---|
| `int4atrans` | 4atrans | minimum, `perceived_graph`, seeds-only | S10 / S17 left | −2847.425848 | −1786323.645 | — | `1b33efb2…b7b0` |
| `TS_trans` | 5a‡trans | ts | S10 / S17 right | −2847.394068 | −1786304.709 | 275.02i | `d15ff13f…4440` |
| `TS_cis` | 5a‡cis | ts | S10 / S21 left | −2847.376893 | −1786292.115 | 419.84i | `cdda8e70…cc46` |

- **Node id:** the plan's node id is `int4atrans`, not `4atrans`. A `ReactionGraph` node id must match
  `^[A-Za-z][A-Za-z0-9_.-]*$` (found by this revision's bind probe), and amendment 1's `4atrans` fails
  it. The case structure id uses the same string, so there is one name everywhere; the SI label stays in
  the locators.
- **Ru = atom 0; alkylidene C1 [C2]; ethene C94 [C95], C95 [C96]; thione S73 [S74].**
  - TS_trans: forming C1–C94 2.181 Å, Ru–C95 2.110 Å.
  - TS_cis: forming C1–C95 2.091 Å, Ru–C94 2.126 Å.

  The ethene carbons swap roles (red team H-4). Both forming distances lie in the default C–C window
  [1.90, 2.90] Å, so no per-TS window is needed.
- **Transcription equality:** the red team's independent 12-01 parse and the 12-02 precompute inputs agree
  to 5e-9 Å (the same digit strings) on all three structures (this revision, `rev1_pm0_probe.py`). The
  12-02 PM records therefore apply to any transcription that reproduces those digits (M-R1).

**Literature values** (`HARTREE_KCAL_MOL` 627.5094740631; each value string fixes its tolerance as half
its last digit; temperature 298 K is printed on p. 722; standard state `n/a`, because every derived
value has Δn = 0):

| Id | Quantity | Value | Class | Derivation / quote | Locator | Use |
|---|---|---|---|---|---|---|
| L1 | ddG_dagger (cis − trans) | `12.594` | derived | `difference` [TS_trans.g, TS_cis.g] (kcal/mol; **needs G-B**) | SI S10 | **gate** (K1) |
| L2 | ddE_dagger (cis − trans), gas, B3LYP-D3/LACVP\*\* | `10.777` | derived | `hartree_to_kcal_mol`(`difference` [TS_trans.e_opt, TS_cis.e_opt]) = 10.7775 | SI S10 | report (**Q-F4 A**); a gate only under B |
| L3 | dG_dagger 4atrans → 5a‡trans | `18.9` | reported | quote: the p. 724 line holding "18.9 kcal/mol" | article p. 724 | display |
| C3 | check of L3 | `18.9` | derived, `check_only_bool`, `checks_id: L3` | `difference` [int4atrans.g, TS_trans.g] = 18.936 | SI S10 | match (Δ 0.036 < 0.05) |
| L3d | dG_dagger int4atrans → TS_trans | `18.936` | derived | as C3 | SI S10 | **gate** (K2) |
| L6 | dE_dagger int4atrans → TS_trans, gas | `19.942` | derived | `hartree_to_kcal_mol`(`difference` [int4atrans.e_opt, TS_trans.e_opt]) = 19.9423 | SI S10 | literature-only row (no E selector) |
| L7 | dG_dagger int4atrans → TS_cis | `31.530` | derived | `difference` [int4atrans.g, TS_cis.g] | SI S10 | report; labelled a **Curtin–Hammett reference, not a paper quantity** (red team L-2) |
| L4 | dG_dagger 4acis → 5a‡cis | `31.2` | reported | quote: the p. 725 line holding "31.2 kcal/mol" | article p. 725 | display (tutorial text) |

- **Imaginary frequencies (275.02i, 419.84i)** are not a case row: `LiteratureValue.unit` has no cm⁻¹.
  They are quoted in SOURCES, compared with eta's ν on the TS review page, and quoted in the tutorial.
- **C3** follows v0.10.2's C1 pattern: the check row carries the printed value (`18.9`, tolerance 0.05)
  and its derivation recomputes 18.936. Resolve confirms with `case check` on its scratch case.
- **No known_mismatch is expected.** Every printed value recomputes (red team: L1 12.594, L2 10.777,
  L3d 18.936 vs 18.9, L6 19.942, L7 31.530/30.720; L4 basis 31.150 vs the printed 31.2).
- Every value is labelled with its level. The Egas rows are the only gas-phase numbers; the G rows are
  "M06-D3//B3LYP-D3 + PBF(toluene), RRHO, 298 K" and are never called gas-phase.

**Comparisons** (`case.yaml`; plan `uma` role `tutorial`, plan `gfn2` role `harness`; gates per POLICY.md:
a window holds every basis value inside it by ≥ 1.0 kcal/mol, a sign gate needs every basis value non-zero
with the literature sign):

| Id | Plan | Selector | Literature | Gate |
|---|---|---|---|---|
| **K1** | uma | `node_difference` uma [TS_trans] → [TS_cis] | L1 | **sign** on basis [PM1 +8.583]; a **window** [min − 1.0, max + 1.0] only if M-R4 gives a PM2 value (then the basis is [PM1, PM2]), approved by TJ at Phase 3 |
| **K2** | uma | `node_difference` uma [int4atrans] → [TS_trans] | L3d | **window [14.9, 19.5]**, margin 1.0, basis [PM1 18.489, PM2 15.908] (qRRHO, 1 M = 1 atm at Δn = 0); approved by TJ at Phase 3; sign if TJ declines |
| K3 | uma | `node_difference` uma [int4atrans] → [TS_cis] | L7 | report |
| K4 | uma | `node_difference` `gfn2_alpb_toluene` [TS_trans] → [TS_cis] | L1 | report (ADR-0047) |
| K1g, K2g, K3g | gfn2 | as K1–K3 at level `gfn2` | L1 / L3d / L7 | report |

L2 and L6 (ΔE) are literature-only rows under Q-F4 A: the tutorial and the page show the PM-measured UMA
values beside them. L3, L4 and C3 show beside the K-rows.

---

### Checklist 2 — What eta must gain beyond v0.10.0, v0.10.1 and the planned v0.10.2

**The 12-01 plan's assumptions, mapped to the released code at `d3df4ca`:**

| 12-01 assumption | Released | Status for v0.10.3 |
|---|---|---|
| GW-1: `SpeciesBinding.identity: smiles \| perceived_graph` | `core/run_plan_models.py:143` (v0.10.0 R11, `d1f03c8`) | **built** |
| GW-1: `perceived_graph` requires a seed; seed check = graph isomorphism; closed codes | `orchestrator/run_plan.py:337-390`: `perceived_graph_needs_seed`, `seed_graph_mismatch`, `etkdg_needs_smiles` | **built** |
| GW-1: a metal species with `identity: smiles` is refused at bind | `run_plan.py:343-344` `metal_requires_perceived_graph` | **built** |
| GW-1 + seeds-only | `conformers/generate.py:388-405` `generate_graph`: with `seeds_only_bool` the pool is the seeds, `sampler_used: seeds_only` (v0.10.1) | **built** |
| GW-1: σ from bonds; g = 1; no mirror enumeration | `species.py:990-994, 1150-1156`; σ via `capped_sigma` (`thermo/rrho.py:165`) | **built** |
| GW-1: dedup automorphisms from the bond graph; red team H-2's 1000-match trap | `conformers/_rmsd.py:36-66`: a metal graph dedups over the H-suppressed graph; 4atrans has 32 automorphisms | **built**; the trap does not arise |
| Composition balance for a graph key (red team H-1) | the scheduler balances from `template.element_counts` (`run_plan.py:404-414`, `scheduler.py:1506-1511`); `BarrierSpec._check_smiles` is not on the scheduler path | **built** |
| Red team H-3: the audit reference of a graph minimum; 4atrans's Ru–S | `species.py:578-596`: the reference is the species' own bond graph, and **a metal graph species is always record-only** (v0.10.0 M-3) | **built**. `topology_policy: report` is kept in the plans, as Q-U1 A said; it is now redundant but harmless |
| GW-2 metal bond rule | not built (Q-U1 A) | out of scope → v0.10.4 |
| Case harness: `family: ru`, `node_difference`, gates, `check_only_bool`, `case check`/`compare`, the case page, tutorial runner, acceptance recorder | v0.10.1 (`casestudy/models.py`, `compare.py`, `review/bundle.py`, `tests/e2e/tutorial_runner.py`, `acceptance_record_case.py`) | **built** |
| Seeds-only TS nodes; `sampler_used: seeds_only` | v0.10.1; `conformers/ts_sampler.py:627-629` | **built** |
| Q-C8 TS table for a case run | `five_tier.ts_review` (v0.10.0); the case wrapper is v0.10.2's G-3 `case_ts_review.py` | **reuse v0.10.2 G-3** |
| PM record derivation | v0.10.2's G-1 generalized `derive_case_pm.py` (`--structures`, `--basis`, `--distances`) | **reuse v0.10.2 G-1** |
| A minimum in `case.yaml` | `CaseStructure` requires `smiles` on a minimum (`casestudy/models.py:128-132`) | **G-A** |
| SI G printed in kcal/mol | `SIEnergy` holds only `value_hartree` (`models.py:100-104`); `Quantity` has no absolute G | **G-B** |
| ΔΔE‡ gate (Q-F2 B) | no E in `summary.json` or `SchedulerRun` (v0.10.1 DV-02); `compare.py:146-151` reads `g_hartree` only | **Q-F4** (A: report-only) |
| ADR-0035 identity on a Ru TS | overlap 0.420–0.474 on TS_trans (fail) | **Q-F5 → G-C** |
| TS_cis P-RFO budget | `max_steps` 100 (`optimize/prfo.py:229`); a level with `optimizer: prfo` passes its `optimizer_options` to the TS search (`scheduler.py:945-951`) | **G-D, plan-only** |
| "eta has never run a transition metal" (12-01 §2) | v0.10.0 ran a Cu minimum and a Cu TS on UMA and GFN2 (`tests/e2e/data/openconf_cu/`) | false now; Ru is the first case-harness metal |

**CARRY items (README of the planning folder):**

| Carry | Status at `d3df4ca` | Evidence |
|---|---|---|
| σ hits the 100k-automorphism cap at 100+ atoms | **Fixed in v0.10.0** (`d1f03c8`): `capped_sigma` records σ = 1 with `sigma_provisional_reason` and propagates it to every barrier, selectivity and span row that uses it (`thermo/rrho.py:165-185`, `thermo/ts.py:235-243`, `core/run_plan_models.py:525-535, 806-840`; tests `test_sigma_provisional.py`, `test_sigma_propagation.py`). The 12-02 records (v0.9.0 code) already show `sigma_source: fallback_1` with the note on all three Ru structures. | For this case σ is provisional on all three nodes. True σ is 1 for these C1 structures, so the value is right and only the flag shows. The tutorial and SOURCES say so; no row is blocked (`casestudy/` reads no σ flag) |
| The TS sampler's `ConformerInputError` from the same cap, uncaught | **Fixed in v0.10.0** (`b56e386`): `DedupCappedError` (a `ConformerInputError`) is caught at `orchestrator/ts_ensemble.py:718-723` → the node outcome `dedup_capped`, and the plan continues; for species, `species.py:927-928` → `SpeciesEnsembleEmptyError([(0, "dedup_capped")])`. Metal graphs dedup on heavy atoms (`_rmsd.py:36-66`), so 4atrans has 32 automorphisms, not > 100k | Not reachable in this case: seeds-only calls no TS sampler (`ts_sampler.py:627-629`), and the heavy-atom count is far under the cap |

**Gaps, named precisely:**

| Id | Gap | Fix (additive; digest-neutral) | Size | Slice |
|---|---|---|---|---|
| **G-A** | A `minimum` `CaseStructure` must carry a `smiles` | `CaseStructure.identity: Literal["smiles", "perceived_graph"] = "smiles"` (dropped from dumps at its default). A `perceived_graph` minimum has no `smiles`, `index_order: si`, and records its `graph_key` (`graph:<sha256-12>`, from `conformers.species_graph.graph_key` over `perceive_bonds` of its XYZ), which `case check` recomputes. `perceived_graph` on a `ts` is refused. | ~40 lines + tests | 01 |
| **G-B** | Table S3 prints absolute G in kcal/mol; `SIEnergy` holds hartree only | `SIEnergy.value_kcal_mol: DecimalString \| None = None`, with exactly one of `value_hartree` / `value_kcal_mol` (`value_hartree` becomes optional, and every committed case keeps it). `CaseSpec.operands()` gives the matching unit; `difference` already accepts two kcal/mol operands (`derive.py`). `check.py:118-125`'s plausibility pass reads hartree rows only (kcal rows are skipped, which is a stated limit). The case page prints the unit. | ~30 lines + tests | 01 |
| **G-C** (Q-F5 A) | ADR-0035's 0.50 overlap fails the Ru TS_trans mode | `TSTemplateBinding.min_forming_stretch_overlap: float \| None = None` (0 < x ≤ 1; dropped at `None`). The TS path applies it to `TSValidationOptions` the way `with_forming_window` applies the per-TS window (`orchestrator/ts.py:110`). The member and the TS review record the threshold used. Under Q-F5 B it is a d-block rule instead; under C it is not built. | ~40 lines + tests | 01 |
| **G-D** | TS_cis needs more than 100 P-RFO steps | **Plan-only, no code:** the UMA level sets `optimizer: prfo`, `optimizer_options: {max_steps: <N>}` with N from M-R4 (default 300). It is a search budget, not a threshold; it is recorded in the plan and the stage key. The GFN2 level keeps the default and its 1800 s wall. | none | 02 (plans) |
| — | ΔE rows | Q-F4 A: literature-only rows | none | — |
| — | Reused from v0.10.2 | G-1 `derive_case_pm.py` (Ru arguments below); G-3 `case_ts_review.py` (its start → end audit gives the Ru–S73 and Ru–C distances at start and end) | none | 02, 03 |

**Digest neutrality (red team H-1, carried verbatim from v0.9.0's C-1 contract):** each new field is
dropped by a `model_serializer(mode="wrap")` at its default. A test pins, computed at the base before any
edit: every committed plan's `plan_sha256`; the `load_case` model dump of the CPA (and, at the stacked
base, NHC) `case.yaml`; and `case_comparison.json` of the committed v0.10.1 fixture comparison,
re-derived. `export` and `summary` still accept v0.8.0–v0.10.1 run + plan pairs.

**Measured (this revision; offline; records = the 12-02 precompute at eta `e946532` (= v0.9.0 code), on
the 12-01 transcription; scripts and outputs in `<home>/.cache/eta-rxncat-tmp/v0103-arch/`
`rev1_pm_summary.{py,json}`, `rev1_pm0_probe.py` + `rev1_pm0.json`, `rev1_a2_check.py` + `rev1_a2.json`,
`rev1_mode_probe.py` + `rev1_mode.json`):**

| | PM1 UMA at SI geometries | PM2 UMA optimised | GFN2 SP at SI geometries (PM3) |
|---|---|---|---|
| ΔΔG‡ (cis − trans), qRRHO / RRHO | **+8.583** / +9.202 | — (TS_cis not converged) | — |
| ΔΔE‡ (cis − trans) | **+6.902** | — | gas +12.146; ALPB(toluene) +12.785 |
| ΔG‡ int4atrans → TS_trans, qRRHO / RRHO | **18.489** / 17.727 | **15.908** / 14.578 | — |
| ΔE‡ int4atrans → TS_trans | 19.129 | 17.119 | gas 5.862; ALPB 6.037 |
| ΔG‡ / ΔE‡ int4atrans → TS_cis | 27.072 / 26.032 | — | — |
| Singlet − triplet gap (kcal/mol) | 4atrans 15.5; TS_trans 19.2; **TS_cis 6.9** (singlet lower everywhere) | — | — |
| TS_trans: ν; A2 overlap / KE (core {0,1,94,95}) | −334.9; **0.474** / 0.84 → **fail** (`forming_overlap_below_threshold`) | converged, 78 steps, 255 s; −347.3; C1–C94 2.085; **0.420** / 0.81 → **fail**; no bond change | — |
| TS_cis: ν; A2 overlap / KE | −521.8; **0.511** / 0.92 → pass | `ts_search_failed:max_steps` (100 steps, 265 s); best frame max gradient 1.1e-4 | — |
| A2 with {C–C, Ru–C} as the forming set | lower everywhere (0.39 / 0.47 / 0.33): the Ru–C pair does not help | | |
| int4atrans | 0 modes < −20 cm⁻¹; lowest 29.8 | converged, 39 steps, 22 s; no bond change; lowest 15.1 | GFN2 single point ran (xtb takes Ru) |
| Walls; peak VRAM | 34 s per SP + FD Hessian; **2.2 GB** | 255–273 s per P-RFO; 0.52 GB | 1.6 s for 6 SPs |
| σ | 1, `fallback_1`, provisional (cap) on all three | same | — |

Distances: TS_trans Ru–S73 2.723 Å at the SI geometry, 2.504 after UMA (the thione tightens); TS_cis
2.541. These go in the start → end record.

**Binding (offline, `rev1_pm0_probe.py` at `d3df4ca`):** a 3-node plan with `int4atrans` (`identity:
perceived_graph`, `seeds_only_bool`, one seed), two TS nodes (`reactant_node_ids: [int4atrans]`, forming
[[1, 94]] / [[1, 95]], core [0, 1, 94, 95]) and `topology_policy: report` binds. The species key is
`graph:04eb66afc835` (106 bonds). The node id `4atrans` is refused by the graph schema (above).

---

### Checklist 3 — Licence and data-use check (re-verified 2026-12-04; nothing copied from 12-01)

| Paper | Used for | Licence as found | Data use |
|---|---|---|---|
| Martínez & Trzaskowski, JPCA 2022 (10.1021/acs.jpca.1c09336) | The case: three XYZ blocks, their Table S3 Egas and G lines, the TS header imaginary frequencies, and the p. 724/725 quotes | Article: p. 720 "© 2022 The Authors. Published by American Chemical Society", and the PDF links `https://creativecommons.org/licenses/by/4.0/` (found in TJ's copy today). Crossref `license`: `https://creativecommons.org/licenses/by/4.0/`. SI: no licence or copyright statement (full-text search; no CC link in the SI PDF). | **CC BY 4.0** on the article; the SI states none. Under v0.10.1 Q-D2 A (the family default), commit exactly the three XYZ files and the cited printed lines (one quote per number). SOURCES.md and `docs/licence-inventory.md` "Third-party data" record: the DOI, page/column locators, "article © 2022 The Authors, CC BY 4.0 (Crossref + PDF link); SI: none stated", what is committed, the attribution (authors, title, journal, DOI, "changes: re-formatted to XYZ"), and the date read. No licence question is needed. |
| Peschek, Wannowius & Plenio, ACS Catal. 2019 (10.1021/acscatal.8b03445; 9 (2), 951–959, Crossref-verified) | **Background only:** the experimental initiation kinetics of Hoveyda–Grubbs complexes with ethene (UV/vis, toluene, 303 K) that motivate the DFT step. No number, structure or figure is taken. | TJ's copy: "© XXXX American Chemical Society" (ASAP), no CC statement; Crossref `license`: STM TDM policy URLs only. Its 44-page SI holds no DFT and no coordinates (re-checked). | Cited, never transcribed. README References entry and one tutorial sentence. Not a Built-line citation (Checklist 7). |
| Method references the case quotes (each verified at api.crossref.org, 2026-12-04) | Naming the paper's levels in SOURCES and the tutorial | — | citation only. **New to README References:** Hay, P. J.; Wadt, W. R. *J. Chem. Phys.* **1985**, *82*, 299–310, DOI 10.1063/1.448975 (LACVP); Goerigk, L.; Grimme, S. *Phys. Chem. Chem. Phys.* **2011**, *13*, 6670, DOI 10.1039/c0cp02984j (the paper's D3 citation); Tannor, D. J. et al. *J. Am. Chem. Soc.* **1994**, *116*, 11875–11882, DOI 10.1021/ja00105a030 and Marten, B. et al. *J. Phys. Chem.* **1996**, *100*, 11775–11788, DOI 10.1021/jp953087x (PBF); Bochevarov, A. D. et al. *Int. J. Quantum Chem.* **2013**, *113*, 2110–2142, DOI 10.1002/qua.24481 (Jaguar). **Already there:** B3LYP (Becke 1993; Lee, Yang & Parr 1988; Stephens 1994) and M06 (Zhao & Truhlar 2008, 10.1007/s00214-007-0310-x) |
| UMA / OMol25, GFN2-xTB, ALPB, Grimme 2012 | methods; every ΔG | already in README References (`d3df4ca`) | citation only |

Martínez 2022 moves from README's "Planned case studies" block into References proper (Checklist 7).
Software: no new dependency, Python or JS (ADR-0010/0014). Engines are unchanged.

---

### Checklist 4 — Tutorial, E2E and review-page plan

**Tutorial** `docs/tutorials/ru-metathesis-martinez2022.md`, the CPA tutorial's structure (first block
"from a source checkout", `$ETA_CASES`; fences exactly ```` ```sh eta-run ````):

1. `eta-rxncat case check "$ETA_CASES/ru-metathesis-martinez2022/case.yaml"`
2. `eta-rxncat run …/plans/uma.plan.yaml --store ru.sqlite --out run-uma`
3. `eta-rxncat summary run-uma/scheduler_run.json --plan … --out summary-uma`
4. `eta-rxncat case compare … summary-uma/summary.json --out comparison`
5. The bundle block (the CPA pattern: `export_scheduler_run(…, case_comparison=…)`,
   `write_review_bundle`).

It covers:
- the reaction: the dissociative initiation, then the [2+2] from the bottom-bound π complex; why three
  structures;
- **how eta runs a metal minimum:** `identity: perceived_graph`, seeds-only, the graph key, g = 1, and the
  record-only metal audit. The metal bond rule comes in v0.10.4;
- how to read the comparison:
  - gas UMA vs the paper's M06-D3//B3LYP-D3 + PBF(toluene) G (the solvent share: +0.44 on L3d,
    −0.12 on L1, red team M-4);
  - qRRHO vs the paper's RRHO (both PM numbers shown);
  - the ΔE rows as literature-only (Q-F4);
  - every window is eta's reproducibility, not agreement with the paper;
- **the TS identity threshold** (Q-F5): what the overlap measures, why a [2+2] mode spreads over the
  ethene, and the per-TS value;
- the hypothetical catalyst and the computed-neutral model; TS_cis's 6.9 kcal/mol singlet–triplet gap;
- σ provisional on all three nodes (the cap; true σ = 1);
- L7 as a Curtin–Hammett reference, not a paper value; L4 (31.2) is from 4acis;
- citations: Martínez 2022; Peschek 2019 (background); the method references; UMA/OMol25; GFN2-xTB;
  ALPB; Grimme 2012 on every ΔG.

**E2E.** No new file. `tests/e2e/test_case_studies.py` gains the id `ru-metathesis-martinez2022`
(markers `mlip_uma` and `xtb`). Under `ETA_RXNCAT_ACCEPTANCE=1` a skip fails. It asserts every comparison
row is present and K1/K2 `pass`. Slice 02 proves the tutorial offline with a fake-engine plan (the
`tests/unit/test_tutorial_runner.py` pattern), including a `perceived_graph` minimum in the fake run.

**Review page (TJ's Phase 3; the advisor builds it; TJ travels 12-06 → 12-12).** One page, one row per
item, each with an empty confirm/reject column:
- **Each TS (Q-C8)**, from `case_ts_review.py`: id (`TS_trans.t1.uma.m0`, …), the imaginary frequency
  beside the SI's (275.02i / 419.84i), the mode count, the bond-distance changes along the mode (SI 0-based
  with 1-based labels), **the forming-stretch overlap against its threshold**, the xyz + mode files for
  the rotating 3D view with the animated mode, and the start → end record (C1–C94/95, Ru–C, Ru–S73). GFN2
  rows where a member exists; otherwise the failure reason.
- **The minimum int4atrans:** its lowest frequencies, its graph key, and its audit record (start/end
  graphs; the Ru–S73 state).
- **The comparison table** (K-rows, the gate verdicts and windows for approval, the literature beside
  them, C3), the singlet–triplet gaps, and any unconfirmed transcription.
- **TJ's 12-04 seed lines**, shown as "unsure, provisional", so the Phase 3 verdict replaces them.

The repo bundle's case section needs no code (`review/bundle.py`, fed the case comparison). Its
"eta favours…" wording reads correctly because K1 is cis − trans (positive = bottom-bound favoured).

---

### Checklist 5 — Rough cost

| Work | Engine | Estimate | Reservation | Seat |
|---|---|---|---|---|
| Resolve: transcription, coordinate check, bind probe, A2 re-check, `case check` on a scratch case (after a G-A/G-B prototype in scratch, or deferred to slice 02's acceptance) | none | ~1 h, offline | — | spec-resolve |
| Resolve M-R4: UMA P-RFO continuation for TS_cis (+ its FD Hessian) | UMA | ≤ 30 min GPU (the 12-02 part ran 265 s per 100 steps) | `--ram-mb 7168` | spec-resolve |
| Slice 01 (src, offline) | none | CPU suites ~45 min | `--ram-mb 4096` | build-execute, build-audit |
| Slice 02 (offline) | none | CPU suites ~45 min | `--ram-mb 4096` | build-execute, build-audit |
| Slice 03 UMA tutorial E2E | UMA | ~15 min GPU wall: 3 × (FD Hessian ~35 s), the minimum ~40 s, 2 P-RFO ~270 s each (+ TS_cis's extra steps), GFN2-ALPB SPs ~2 s. Timeout 2 × the measured run (floor 1800 s). Peak VRAM 2.2 GB | `--ram-mb 7168` | build-execute |
| Slice 03 GFN2 plan | xtb, CPU | ≤ ~1.5 h: 2 TS P-RFO at the 1800 s `max_wall_time_s`, plus the minimum. Expect `no_reaction_mode` or `wall_time_exceeded` on the TSs (the CPA/NHC pattern). Timeout 5400 s | `--ram-mb 4096`, `MemoryMax=3G` | build-execute |
| Slice 03 TS review, bundle, record | CPU | minutes | — | build-execute |
| Audits 01–04 (worktree re-runs; optional UMA E2E re-run ~15 min) | CPU (+GPU) | ~2 h CPU | per SR-2 | build-audit |
| Slice 04 verdict suites | CPU | ~45 min | `--ram-mb 4096` | build-execute |
| Phase 3 page | none | — | — | advisor-lead (builds), TJ (reviews) |
| DV rows, close-out | none | — | — | desk-scribe |

**Totals: GPU ≈ 0.75–1 h** (UMA only; no DFT). **CPU ≈ 6–7 h** across slices and audits.

---

### Checklist 6 — Dependencies, order and base

- **Base:** stacked on v0.10.2 HEAD; final base = the v0.10.2 release sha, merged in by the lead before
  the verdict (slice 04).
- **Hard dependencies on v0.10.2:** its G-1 `derive_case_pm.py` (slice 02 derives the PM record with it)
  and its G-3 `case_ts_review.py` (slices 02–03). v0.10.2 slice 01 must be built before v0.10.3 slice 02.
- **Before compile:** TJ answers Q-F4 and Q-F5. Resolve's transcription (R2) and M-R1…M-R4.
- **Slices (4):**

| Slice | Name | Heavy? | Depends on | TJ |
|---|---|---|---|---|
| 01 | metal-case-contracts | no | compile; Q-F5 (G-C or not) | — (the G-C ADR stays PROPOSED) |
| 02 | ru-case-data-tutorial | no | 01; v0.10.2 slice 01 (G-1, G-3) | writes the early transcription row (values, the three structures, charge 0 / singlet with the measured gaps) |
| 03 | ru-e2e-phase3 | **yes** | 02 audited; early row answered | writes the Phase 3 body; audited before TJ's wait |
| 04 | verdict | no | 03 audited + TJ Phase 3; the v0.10.2 release sha merged in | — |

  **Critical path:** v0.10.2 compile → v0.10.3 compile on the stack → 01 → 02 → 03 → TJ Phase 3 → lead
  merges the v0.10.2 release → 04.
- **Why 4, not 3 (v0.10.2's shape).** v0.10.2 has no `src/` change. Slice 01 here changes the case schema
  and the TS validation path that every case and tier reads, and its proof is digest neutrality. Keeping
  that out of the data slice keeps each audit judging one kind of claim. If the lead prefers 3, fold 01
  into 02; the audit then judges contracts and data together.
- **Can groundwork be built earlier, or alongside v0.10.2?** GW-1 needs no build: it is in v0.10.0.
  Slice 01 touches only `src/eta_rxncat/casestudy/models.py`, `casestudy/check.py` (the G-B skip),
  `core/run_plan_models.py` and the TS validation hand-off in `orchestrator/` (G-C), and tests. v0.10.2
  touches none of these. **But the graph takes one writer, and the build and audit seats are v0.10.2's.**
  So: not in parallel. The free window is **v0.10.2's Phase 3 wait**. Once v0.10.2 slice 02 is audited and
  waits for TJ (who travels 12-06 → 12-12), no v0.10.2 slice is writing the ledger. v0.10.3 slices 01 and
  02 can be built and audited then, on the stacked branch, and v0.10.2's verdict follows when TJ answers.
  That is the lead's call. It needs the v0.10.3 compile to land after v0.10.2's compile and before that
  wait.

---

### Checklist 7 — Roadmap citation rule (TJ 12-04) in the verdict slice's acceptance

Slice 04 acceptance includes, verbatim, as gates:

1. README Roadmap: v0.10.3 moves from "Planned" to "Built". Its line carries the citation of the paper
   **actually used**: "Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI:
   [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336)" (authors, journal, year, volume,
   pages, DOI link). Peschek 2019 is **not** on the Built line: no data from it is used. It stays in README
   References as background, because the tutorial cites it.
2. README `### References` holds Martínez 2022 (moved out of "Planned case studies"), Peschek 2019, and the
   five new method references of Checklist 3. Slice 02 adds them, because `case check`'s
   `doi_not_in_readme` needs them in place first; slice 04 verifies.
3. `tests/unit/test_references.py` is green after the design export (it scans the exported design docs).
4. Proof: the README diff of the Roadmap block and the References block, quoted in PROOF.

---

### Checklist 8 — Charged species, and renumbering (lead scope add, 12-04 23:09Z)

**Does the Ru case need charged species? No.** All three structures are neutral closed-shell
C40H50N6ORuS2: no charged intermediate, no ion pair and no counter-ion.
- The paper's model replaces the two Cl⁻ of a Hoveyda–Grubbs catalyst with the neutral
  bis(2-mercaptoimidazolyl)methane chelator, which keeps both N–H. It computes the complex as one neutral
  molecule.
- The evidence (Checklist 1 and red team §Charge): 416 electrons; PBF(toluene) Esolv −1.3 to −4.5
  kcal/mol, where a dication would be about −60 (Born); UMA singlet below triplet at all three
  geometries.
- So the plan never meets `charged_run_not_supported_v080` (`run_plan.py`, `_check_neutral_closed_shell`).
  The early row still asks TJ to confirm charge 0 / singlet, because the SI prints neither.
- The only charge-adjacent fact is chemical: a real Hoveyda–Grubbs analogue with a neutral chelator in
  place of two chlorides would be a dication. The case reproduces the paper's neutral model as computed,
  and the tutorial says so. Charged support would not make the case more faithful to the paper.
- What would need charge: the paper's other paths or a real-catalyst variant. Both are out of scope
  (§3).

**Does the plan change if v0.10.3 is renumbered? Only in names, not in substance.** Nothing in the case,
the contracts or the gates depends on the number.
- **Version strings are parameters:** `0.10.3` in `pyproject.toml`/`__init__`/`uv.lock`, `docs/prd/v0.10.3/`,
  `tests/candidate_outputs/v0.10.3/`, `acceptance_record_case.py --version`, the CHANGELOG heading and the
  Roadmap line. Resolve substitutes the assigned number throughout.
- **Real dependencies are on content, not numbers:**
  1. v0.10.2's G-1 `derive_case_pm.py` and G-3 `case_ts_review.py` (slices 02–03 reuse them). If the Ru
     case moves ahead of v0.10.2, it must take those two test tools itself, and slice 02 grows by
     v0.10.2 rev 1's R6–R7 (test-side only).
  2. v0.10.0's GW-1 and v0.10.1's harness. Both are released, so this holds under any order.
- **The base line becomes:** "stacked on the HEAD of the release immediately before it; final base = that
  release's sha, merged in before the verdict".
- **Shared contracts with the later metal families.** G-A (a minimum without a SMILES in `case.yaml`) and
  G-B (an SI energy in kcal/mol) are generic, and Pd/Ir/Ni cases with metal minima will need G-A too.
  G-C (a per-TS overlap threshold) is needed by any family whose TS mode fails the 0.50 overlap. **Whichever
  metal family ships first builds them**, and the later ones reuse them, dropping slice 01 or shrinking
  it to what is still missing. If a charged family (Pd) moves ahead of Ru and builds G-A/G-B, the Ru
  release is 3 slices (02–04 here), and resolve maps the field names to what was built.
- **The step order inside the release** (contracts → data → heavy → verdict) does not change.

---

### Requirements (by slice)

**Slice 01 — metal case contracts (`src/`, offline)**

- **R1 G-A** as in Checklist 2: `CaseStructure.identity`, the graph key recomputed by `case check`, and
  closed messages for a `perceived_graph` `ts` or a `perceived_graph` minimum with a `smiles`.
- **R2 G-B:** `SIEnergy.value_kcal_mol`; exactly one value field; operand units; the case page prints the
  unit; the plausibility pass skips kcal rows (documented).
- **R3 G-C (Q-F5 A only):** `TSTemplateBinding.min_forming_stretch_overlap` → `TSValidationOptions` for that
  node; it is recorded on the TS member, on the TS unit record and in `ts_review`. `None` gives today's
  bytes.
- **R4 Digest neutrality** (Checklist 2): pinned `plan_sha256`s, case dumps and a re-derived committed
  comparison; old run + plan pairs still export.
- **R5 Tests:** unit tests for each field, its refusals and its default path; a fake-engine run proving
  G-C applies only to its node.

**Slice 02 — Ru case data, tools, tutorial (offline)**

- **R6 Directory.** `tests/e2e/data/cases/ru-metathesis-martinez2022/`: `case.yaml` (`family: ru`),
  `xyz/{int4atrans,TS_trans,TS_cis}.xyz`, `graph/ru.graph.yaml` (ReactionGraph schema 1: `int4atrans`
  `reactant`, priority 1; TS_trans/TS_cis `transition_state` in SI order, `active_atom_indices` [0, 1, 94,
  95]; edges int4atrans → each TS; thermo qRRHO, 298.15 K, 1 M), `plans/uma.plan.yaml`,
  `plans/gfn2.plan.yaml`, `SOURCES.md`. PM record `docs/prd/v0.10.3/measurements/PM.json` via v0.10.2's
  `derive_case_pm.py --structures int4atrans,TS_trans,TS_cis --basis K1=TS_cis:TS_trans --basis
  K2=TS_trans:int4atrans --distances C1-C94,C1-C95,Ru0-C94,Ru0-C95,Ru0-S73` (0-based), from the 12-02
  records and M-R4's TS_cis part.
- **R7 Transcription (POLICY R6 + red team L-1, M-3).** Resolve transcribes first, column-aware (`pdftotext
  -bbox`, mid-x split, lines grouped by word centre with a 3 pt tolerance, because ‡ sits above the
  baseline), and pins each XYZ by **(page, column, label, sha256)**, never by label alone (labels repeat
  in the SI). XYZ format as v0.10.1 (`N` / comment / `<El> <x> <y> <z>`, SI digit strings verbatim, single
  spaces, LF, final LF). Egas and G come from Table S3's row, never the XYZ header; the imaginary
  frequency is cross-checked against the header. U+2212 is normalised only in parsed numbers. Slice 02
  re-transcribes without reading resolve's files, and the two must match byte for byte; a mismatch is
  stop-and-report.
- **R8 Literature values, comparisons and plans** as in Checklist 1. `confirmation: unconfirmed` until the
  early row returns.
  - `uma.plan.yaml`: level `uma` (`uma_direct` uma-s-1p2p1, geomeTRIC for the minimum; `optimizer: prfo`
    with `optimizer_options: {max_steps: <M-R4>}` for the TSs, G-D); refine level `gfn2_alpb_toluene`
    (single points, report-only); `int4atrans` `identity: perceived_graph`, `seeds_only_bool: true`, one
    seed; `ensemble_options: {seeds_only_bool: true}`; TS bindings `forming_bonds` [[1, 94]] / [[1, 95]],
    `constrained_core` [0, 1, 94, 95], `reactant_node_ids: [int4atrans]`, no `forming_window_angstrom`,
    `min_forming_stretch_overlap: 0.35` (Q-F5 A); `topology_policy: report`; no `selectivity_kind`.
  - `gfn2.plan.yaml`: the same graph on `xtb_subprocess` GFN2, level `gfn2`, P-RFO `max_wall_time_s` at
    its 1800 s default.
  - Both bind offline.
- **R9 Tutorial** (Checklist 4) and its offline fake-engine run.
- **R10 Per-case test** `tests/unit/casestudy/test_ru_case.py`, after `test_cpa_case.py`: pins; one element
  order across the three files; the graph key of each structure; index lists named `si`; transcription
  hashes equal the quote bytes; confirmations; the gate equals the PM record; `bind_plan` on both plans;
  the seeds-only pool is exactly the seed.
- **R11 Citations and licence rows** (Checklists 3 and 7). SOURCES records: the charge/spin inference
  (the SI prints neither; the formula keeps both chelator N–H; Esolv −1.3 to −4.5 kcal/mol fits a neutral
  species; UMA singlet below triplet everywhere), the σ note, the plausibility limit for kcal rows, and
  the L7 label.
- **R12 Early transcription row body** (to TJ via the lead): E1 = every printed value; E2 = the three
  structures, their index lists, charge 0 / singlet with the measured singlet–triplet gaps (red team
  L-4).

**Slice 03 — heavy E2E, TS review, Phase 3 body**

- **R13 First:** apply TJ's early-row answer to `confirmation` blocks only. `case check` exits 0; commit
  `case.yaml` alone before any engine run.
- **R14 Runs** (SR-2), UMA first: `test_case_studies.py -k ru-metathesis-martinez2022` with
  `ETA_RXNCAT_ACCEPTANCE=1`, `--basetemp <scratch>` (keeps the store) and the junit out; then
  `eta-rxncat run` + `summary` + `case compare` on `plans/gfn2.plan.yaml`. Expected (do not tune): K1 and
  K2 present; TS_trans passes identity at its per-TS threshold; int4atrans keeps Ru–S73. Stop-and-report
  if int4atrans fails to converge, gains an imaginary mode it cannot shed, or loses ethene (Ru–C94/95 and
  C94–C95 against the SI's), or if a TS fails identity at its threshold.
- **R15 TS review:** `case_ts_review.py` on the UMA run (and the GFN2 run where members exist) →
  `ts_review.json`, xyz and mode files.
- **R16 Candidates, bundle, record:** candidates to `tests/candidate_outputs/v0.10.3/<case>.<engine>/`
  (with `ts_review/`), committed alone. One bundle with the case page; verify the manifest; replace the
  junit `hostname`. `acceptance_record_case.py --case ru-metathesis-martinez2022 --version 0.10.3` →
  `docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`, fail-closed.
- **R17 Phase 3 body** from the slice's own scratch outputs (Checklist 4); ΔG values re-cite Grimme 2012.

**Slice 04 — verdict (after TJ's Phase 3 answer)**

- **R18 Release files:** 0.10.3 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; CHANGELOG
  `[0.10.3]` with Known issues (GFN2 TS outcomes; σ provisional; the per-TS identity threshold; ΔE rows
  literature-only; the metal bond rule deferred to v0.10.4); README pitch/Features, a "Case studies"
  entry for the Ru tutorial, and Checklist 7; DISCREPANCIES marked; the verdict block from real suite
  runs (counts and skips; the record's E2E skips = 0).
- **R19 Design export:** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and
  RedTeam_Report into `docs/prd/v0.10.3/design/`, one call per file. Then sweep the exported copies for
  `\.pdf\b`, `\.xyz\b`, `\.zip\b` and `_si_` names (red team M-2; v0.10.2 M-6) and replace each with its
  citation. Record the count; scrub gate exit 0.

### Measurements for resolve (pre-compile; offline unless noted; each heavy one through the host line)

- **M-R1 Transcription equality.** Transcribe per R7 into `<scratch>/xyz/`, then compare element order and
  coordinates with the 12-02 inputs: write `<scratch>/coord_equal.py` with the Write tool and run
  `python3 <scratch>/coord_equal.py <scratch>/xyz <home>/.cache/eta-rxncat-tmp/precompute-v010/inputs/v0.10.3`.
  If max |Δ| = 0.0 Å, the PM records apply to the pins; otherwise re-run PM1 + PM2 (UMA, ~15 min).
- **M-R2 Bind, A2 and mode, on the pins** (seconds): `uv run --no-sync python -I
  `<home>`/.cache/eta-rxncat-tmp/v0103-arch/rev1_pm0_probe.py <scratch>/xyz <scratch>/pm0` (rename the
  inputs `4atrans.xyz` → as the script expects), then `rev1_a2_check.py` and `rev1_mode_probe.py` with
  `INPUTS` pointed at the pins. Expected: bind ok, 32 automorphisms; overlaps 0.474 / 0.511.
- **M-R3 Window rule:** recompute K2's window from the PM record: [min(basis) − 1.0, max(basis) + 1.0]
  rounded outward to 0.1 = [14.9, 19.5]; L3d 18.936 lies inside (shown, not required).
- **M-R4 TS_cis convergence (heavy, UMA):** the precompute runner's part 2 for `v0103-uma-pm2-prfo-TS_cis`,
  seeded from its `continuation_seed.xyz` (the runner's continuation rule), under `hacf-host.py job run
  --job v0103-pm2-tscis-p2 --rig eta-rxncat-hacf --ram-mb 7168 -- bash -c '<host check> && <the part-1
  command with --part 2 and the part2 out dir>'` (≤ 30 min). Then, offline, `rev1_a2_check.py` on its final
  Hessian. **Decides:** G-D's `max_steps` (the steps used, rounded up to 100, plus 100) and K1's second
  basis value. If it does not converge within 3 parts, stop and tell the lead and TJ: K1 stays a sign
  gate, and slice 03 has a real risk of a missing K1 (a fail).
- **Blast radius:** `python3 .agents/scripts/hyper_ledger.py impact --files
  src/eta_rxncat/casestudy/models.py src/eta_rxncat/casestudy/check.py src/eta_rxncat/core/run_plan_models.py
  src/eta_rxncat/orchestrator/ts.py src/eta_rxncat/orchestrator/ts_ensemble.py` at the stacked base (not run
  here: the brief keeps planning off the graph).

### Slice rules (every slice SPEC carries these; as v0.10.2 rev 1)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exit 0, with no baseline raise without a lead ruling.
  Placeholders `<home>`/`<seat>`/`<queue-item>`/`<planning>` in proofs. No queue ids, seat addresses or home
  paths in commits. No PDF, PDF file name, SI file name, SI prose or download stamp; a quote is the one
  printed line holding the number.
- **SR-2 Heavy runs** (slice 03, resolve's M-R4, and audit re-runs only): `python3
  `<home>`/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N>
  -- bash -c '<host check> && <command>'`. UMA `--ram-mb 7168` (8 GiB floor); GFN2 `--ram-mb 4096` under
  `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` (6 GiB floor); CPU suites `--ram-mb
  4096`. No `--gpu`. Exit 75 means re-submit and is never a verdict. A cap kill or timeout is
  stop-and-report. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`. Candidates are committed
  alone; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free lists; measured tolerances; doc claims derived from
  records; atom indices SI 0-based everywhere, with 1-based SI labels named as such; `uv run --no-sync`.
- **SR-5 Process.** `hyper_codegraph.py index` first; the updater once after the commit; the ruff format
  oracle `--extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal
  `rm -f`; stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag
  or promote; never touch older missions or `PRDs/`; commits under the machine's git identity with the two
  footer lines (`Agentic-Assistant`, `Agentic-Framework` from `.agents/hacf-manifest.json`), no co-author
  trailer, never `--no-verify`. Slice 01 also carries the digest test (R4).
- **SR-6 Citations.** Every ΔG cites Grimme 2012; every paper relied on is in README References and is
  re-cited in the tutorial and E2E docs; verified DOIs only; `test_references` green.
- **SR-7 Clean room.** Never open Eta_Scripts/nMap.

### Blast radius (hypothesis; resolve measures it)

| Area | Files | Change | Slice |
|---|---|---|---|
| contracts | `casestudy/models.py`, `casestudy/check.py`, `core/run_plan_models.py`, the TS validation hand-off (`orchestrator/ts.py`, `ts_ensemble.py`), `review/bundle.py` (unit label) + unit tests | additive | 01 |
| case data | `tests/e2e/data/cases/ru-metathesis-martinez2022/**`, `docs/prd/v0.10.3/measurements/PM.json` | new | 02 |
| tests | `tests/unit/casestudy/test_ru_case.py` | new | 02 |
| docs | `docs/tutorials/ru-metathesis-martinez2022.md`, `docs/licence-inventory.md`, README References | new / additive | 02 |
| heavy | `docs/prd/v0.10.3/{ACCEPTANCE_RESULT.json,…}`, candidates | run | 03 |
| release | `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`, README, CHANGELOG, DISCREPANCIES, `docs/prd/v0.10.3/design/**` | verdict | 04 |

### Contracts

New (slice 01): `CaseStructure.identity` (+ `graph_key`), `SIEnergy.value_kcal_mol`, and under Q-F5 A
`TSTemplateBinding.min_forming_stretch_overlap`. All are additive and dropped at their defaults. Reused by
name: `SpeciesBinding.identity` (v0.10.0), `CaseSpec` (`family: ru`), `LiteratureValue`,
`CaseComparison`/`NodeDifference`/`Gate`, `case_comparison.json` schema 1, RunData `case`, the `sh eta-run`
fence, and v0.10.2's `derive_case_pm.py` and `case_ts_review.py`.

### Proposed lore (for TJ via `/hyper-lore-approve`; seats never approve)

- **ADR (new, slice 01, under Q-F5 A):** "A TS's identity overlap threshold may be set per TS template from
  measured overlaps by a written rule; the global 0.50 (ADR-0035) stays the default." PROPOSED, for TJ's
  lore review; not a release gate.
- **Field note:** "A metal [2+2] reaction mode spreads over the whole olefin, so a one-pair forming-stretch
  overlap stays below 0.50 even at a real saddle (Ru TS_trans 0.42–0.47)."
- **Field note** (amendment 2's, kept): "RDKit DetermineBonds has no valences for d-block metals; metal
  species need `identity: perceived_graph`." It is already enforced by `metal_requires_perceived_graph`.
- The 12-01 cutoff field note stays withdrawn (the ×1.3 model was wrong). The `perceive_bonds` docstring
  and ADR-0074's "covFactor 1.3" text are a note to the lead for v0.10.4, not this diff.

### Dependencies

Runtime unchanged. Engines: `uma_direct` uma-s-1p2p1 (ADR-0020) and `xtb_subprocess` GFN2 + ALPB
(ADR-0021). Inputs: v0.10.2 HEAD (its G-1 and G-3 tools), the 12-02 precompute records, Martínez 2022
(TJ's copies of the article and SI, never committed).

## 6. Negative Constraints

- **DO NOT** change `perceive_bonds`, the topology audit, ADR-0035's global threshold or any organic
  default.
- **DO NOT** hand-write a SMILES for a metal complex, or put a graph key in any `smiles` field.
- **DO NOT** gate L2/L6 (ΔE, under Q-F4 A), L3, L4, L7, C3, any GFN2 or ALPB value, or any unconfirmed
  transcription.
- **DO NOT** tune a window, an overlap threshold or a step budget to make a run pass. Each comes from its
  written rule and measured basis; a miss is reported at Phase 3.
- **DO NOT** call a G row gas-phase; only the Egas rows are.
- **DO NOT** transcribe anything from Peschek 2019, or any structure beyond the three.
- **DO NOT** reimplement the perceiver's cutoff in a measurement script (red team §6).
- **DO NOT** commit a PDF, a PDF or SI file name, SI prose, a figure or the download stamp.
- **DO NOT** add a dependency, JS, a CSP change, or a digest-changing field.
- **DO NOT** run a conformer search, openconf, ETKDG or CREST on the three nodes.
- **DO NOT** run heavy commands outside slice 03, M-R4 and audit re-runs; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote; never open
  Eta_Scripts/nMap; never edit `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| TJ answers Q-F5 C | low–medium | no Ru gate in v0.10.3 | slices 01–02 still ship; 03–04 report-only, or move to v0.10.4 |
| TS_cis does not converge even with more steps | medium | K1 missing = fail | M-R4 before compile; stop and tell the lead and TJ |
| TS_trans's E2E overlap falls below 0.35 | low (measured 0.420–0.474) | K2/K1 missing | stop-and-report; never retune |
| int4atrans loses Ru–S or ethene in the E2E | low (PM2 kept both) | the barrier is meaningless | R14 stop-and-report checks |
| UMA ΔΔG‡ far from the paper's (8.6 vs 12.6) | certain | a reader misreads it | windows = reproducibility; the tutorial explains |
| The digest test misses a dump path | low | committed plans or cases change bytes | R4 pins every committed plan and case; the audit mutates each serializer |
| GFN2 TSs fail | high | GFN2 TS rows missing | report-only; Known issue |
| TJ rejects charge 0 / singlet at the early row | low | the case stops | stop before slice 03; re-plan with the lead |
| The scrub catches an SI file name or home path in the design export | medium | push blocked | SR-1 and the R19 sweep; this draft names no PDF file |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | G-A, G-B (and G-C) unit tests green. Every committed `plan_sha256` and case dump is byte-equal to the base. `case check` exits 0 on the committed cases. |
| G2 | `eta-rxncat case check tests/e2e/data/cases/ru-metathesis-martinez2022/case.yaml` exits 0. The three XYZ equal the pins. L1, L2, L3d, L6, L7 and C3 recompute within half their last digit. Both plans bind. `test_ru_case.py` green. The offline tutorial run passes. `test_references` green. |
| G3 | The UMA tutorial E2E and the GFN2 plan: skips = 0. K1 and K2 present and `pass` (or TJ's Phase 3 ruling); absent = fail. `ts_review.json` lists both TSs with ν, overlap vs threshold, mode files and the start → end record. `ACCEPTANCE_RESULT.json` is fail-closed. The Phase 3 body is written. |
| G4 | 0.10.3 everywhere; CHANGELOG; Checklist 7's four gates; DISCREPANCIES; the design export with 0 `\.pdf`/`\.xyz`/`\.zip`/`_si_` names; `publish_scrub.py` exit 0; suites green. |
