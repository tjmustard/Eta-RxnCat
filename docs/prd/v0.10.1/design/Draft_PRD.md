---
intent: 'eta v0.10.1: the reusable case-study harness (a case manifest, literature-value records and the eta-rxncat case check/compare commands), the literature-value policy (dual transcription, page-cited, TJ-confirmed, measured tolerances), and the first catalyst-family case study, the CPA-catalysed 2-aza-Cope of Falcone & Grayson 2021, shipped as a tutorial, an E2E that runs the tutorial and a review page.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
---

# SuperPRD: eta v0.10.1 — Case-Study Harness, Literature-Value Policy & the Organocatalysis Case (CPA 2-aza-Cope)

**Draft rev 1, architect, 2026-12-01.** Queue row `<queue-item>` (plan ahead: v0.8.0 is finishing and
v0.9.0 is drafted and red-teamed but not compiled). TJ's go (advisor relay `<queue-item>`): "build as
many of the versions as possible before the end of the week usage reset".

- **Base:** v0.9.0 release sha (TBD). Code facts were read at `feature/eta-rxncat-v0.8.0` HEAD
  `9702c28`. Everything v0.9.0 delivers is cited from its draft (`<planning>/v0.9.0-precompile/
  Draft_PRD.md`, sha256 `7391d163…3bd1`), Amendment 1 (`6c631e1a…5f94`) and its RedTeam_Report
  (`b6240303…d239`; 1C/5H/8M/6L), **as resolve is expected to fold them**. Resolve for v0.10.1
  re-derives every cited symbol at the real v0.9.0 release sha. Where v0.9.0's compiled contract
  differs from what is cited here, the compiled contract wins and the difference is a finding.
- **Version:** 0.9.0 → **0.10.1**. The README roadmap names v0.10.1 as the first v0.10.x release and
  no v0.10.0 exists in the README or `PRDs/`. This draft assumes no 0.10.0 tag; the lead confirms.
- **Compile timing:** after the v0.9.0 push (compiling a mission edits the root `SPEC.md`).
- **Lore:** `hyper_lore.py list --json` (2026-12-01): 51 CANON (binding), 20 PROPOSED, all
  `origin: agent` (context only), 1 RETIRED, 1 SUPERSEDED. The draft obeys every CANON node. The
  ones it leans on are in `lore_refs`:
  - ADR-0040: a TS window needs a pre-build UMA go/no-go (UMA ΔE‡ + UMA qRRHO at the literature
    geometries, A2 met at each literature TS) with a 1 kcal/mol margin (PM1).
  - ADR-0047: GFN2 gates convergence, mode count and the TS identity core; UMA gates those plus
    windows. The literature-value policy (R6) is built on it.
  - ADR-0035 / ADR-0036: TS identity from the imaginary mode, sigma from the perceived graph.
  - ADR-0026: thermochemistry from eta's stored Hessians (qRRHO, Grimme 2012), never the paper's.
  - ADR-0049: RunData v1, additive optional sections keep the version (R12).
  - ADR-0027: candidates-only commits, read by no seat; only TJ promotes.
  - ADR-0003: strict models, `extra=forbid` (the case manifest models, R2).
  - ADR-0010 / ADR-0014: no new core dependency; copyleft only as unmodified engine transitive deps.
  - ADR-0019: engine markers, the acceptance env and the skip-to-fail switch (R15).

### TJ decisions (verbatim; binding)

| Id | Row | Text (verbatim) | Effect |
|---|---|---|---|
| Go | `<queue-item>` | "build as many of the versions as possible before the end of the week usage reset" + "Plan next while building" | This draft; few slices, one heavy slice, late (§5 Execution checklist). |
| Roadmap | README `v0.10.x` / `v0.10.1` lines | "catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page" … "v0.10.1: organocatalysis, plus the case-study harness and the literature-value policy" | Scope (§3). Case chosen from Wang 2020 and Falcone 2021 only. |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." + "It's fine that the engine MACE pulls in ASE just not the core." | `eta_rxncat.casestudy` uses pydantic, pyyaml, numpy and the stdlib only. No new dependency. |
| PRDs / Phase 3 / Clean room | standing | culture | `PRDs/` is read only. Only TJ promotes candidates. Never open Eta_Scripts/nMap. |
| Citations | standing | cite every paper in README References and again in the integration/E2E docs and tutorials; verified DOIs only; any ΔG cites Grimme 2012 (DOI 10.1002/chem.201200497) | R9, R18, R21. |
| PDFs | standing | never commit PDFs | SR-1; SOURCES name DOI + SI page, never a file name. |
| Publish rule | 12-01 | `python3 tools/publish_scrub.py` exits 0, no baseline raise without a lead ruling; proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`; commit messages carry no queue ids, seat addresses or home paths; the verdict exports a scrubbed Draft_PRD + RedTeam_Report into `docs/prd/v0.10.1/design/` | SR-1 in every slice; R21. |
| Heavy-run rule | standing + 12-01 | blocking host check in its own call; UMA at a strict 12 GiB floor; DFT in `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0` with an 8 GiB floor; GFN2 at `MemoryMax=3G` with a 6 GiB floor; a cap kill is stop-and-report; never lower a floor; heavy runs announced before and after | SR-2. No DFT in this release. |

### OPEN TJ questions (do not block the draft; resolve folds the answers in)

Each is one row to the advisor, tagged `question-for-tj`, with one option marked Recommended. Row
ids are in the hand-off to the lead.

| Id | Decision | Recommended | Who answers |
|---|---|---|---|
| Q-D1 | Which case (Falcone full / Falcone model / Wang) | A: Falcone 2021 full system, four SI structures (+ an addendum note: the gas-phase selectivity has the opposite sign, so selectivity is report-only) | TJ (scope) |
| Q-D2 | What may be committed from the SI (licence) | A: transcribed XYZ + printed energies of the four structures, with citation and licence facts in SOURCES | TJ (licence) |
| Q-D3 | When a literature value may gate | A: three value classes; sign and magnitude gate on UMA only with PM1 support and a TJ-approved window; experimental and GFN2 never gate | TJ (policy) |
| Q-D4 | When TJ confirms transcriptions | A: an early non-blocking row at the data slice's close; unconfirmed values are report-only | TJ (Phase 3) |
| Q-D5 | Where the harness lives | A: library module `eta_rxncat.casestudy` + `eta-rxncat case` commands; data in `tests/e2e/data/cases/<id>/`; tutorials in `docs/tutorials/` | advisor (routine) |

## 1. Introduction & Goals

**Problem.**
- **Literature numbers enter eta ad hoc.** Each tier has its own transcription path and loader: TJ's
  builder literals (`tests/e2e/data/e2e5/SOURCES.md`), the v0.5.0 HF-1 dual transcription, the v0.4.0
  `reference_values` schema 1 (`tests/e2e/reference_values.py`, a closed `QUANTITIES` set for HF-1/HF-2
  only), and v0.9.0's `TierAssertion` rows (`tests/e2e/five_tier.py`, test-side). None of these are
  reusable by a user, none separates "printed" from "derived" from "experimental", and the
  confirmation and tolerance rules live in mission prose, not in data.
- **There is no case study a user can follow.** eta has no tutorial (no `docs/tutorials/`, nothing
  under `docs/` but the PRD tree and the licence inventory). The roadmap requires five more families
  (v0.10.2–v0.10.6), each with a tutorial, an E2E that runs it, and a review page. Without a harness
  each would repeat v0.9.0 Tier 5's bespoke data slice.
- **eta has never been checked against an organocatalyst at real size.** Tier 5 (v0.9.0) is a
  37-atom proline TS. A chiral phosphoric acid (CPA) ion-pair TS is 123 atoms.

**Solution.**
1. `eta_rxncat.casestudy`: a strict case manifest (`case.yaml`, schema 1), literature-value records,
   SI-energy records, a closed set of derivation formulas, and the comparison engine.
2. `eta-rxncat case check CASE` (validate the manifest, the file sha256s, the printed-energy
   consistency checks) and `eta-rxncat case compare CASE RUN_JSON... --out DIR` (comparison JSON +
   CSV), both offline.
3. The literature-value policy (R5–R9) as code-enforced rules plus `docs/case-studies/POLICY.md`.
4. The organocatalysis case `cpa-aza-cope-falcone2021` (Q-D1 A): four SI structures, its plans, its
   literature values, and `docs/tutorials/cpa-aza-cope.md`.
5. An E2E that runs the tutorial's shell blocks verbatim, and a review-bundle "case" page built from
   an additive RunData `case` section.
6. One heavy slice, one Phase 3 review for TJ, then the verdict.

**Audience.** TJ (a tutorial he can follow and a page that shows eta against the paper, row by row);
the v0.10.2–v0.10.6 planners (a new family should be a case directory, a tutorial and a page); users
(`eta-rxncat case compare` on their own runs).

### Goals (each gated in §8)

- **G1 Harness.** `case.yaml` schema 1 loads strictly; `case check` and `case compare` are
  deterministic and offline; a synthetic case proves every rule can fail (R1–R4).
- **G2 Policy.** Each literature value carries its class, source locator, verbatim quote,
  transcription pair, confirmation state and (if gated) a measured window basis; the code refuses a
  gate that lacks any of them (R5–R9).
- **G3 Case data.** Four structures dual-transcribed byte-equal; every printed energy re-checked;
  the derived values reproduce the paper's reported ones to printed precision (R10–R13).
- **G4 Tutorial + page.** The tutorial's blocks run verbatim in the E2E; the case page renders
  under the unchanged CSP (R14–R17).
- **G5 Heavy E2E + Phase 3.** One heavy slice runs the tutorial on UMA and the case plan on GFN2,
  produces candidates, a bundle and `ACCEPTANCE_RESULT.json`; TJ's Phase 3 row is written (R18–R20).
- **G6 Verdict.** 0.10.1, CHANGELOG, README, DISCREPANCIES, scrubbed design export (R21–R22).

## 2. Confidence Mandate

**Score: 6/10.** The harness and the policy are plain data plumbing on top of v0.9.0 and are well
grounded. The score is held down by the case:

1. **The case's selectivity does not exist in the gas phase.** From the SI's printed energies
   (S74, S139): M06-2X/6-31G* G(TS-1-major) −8270.650848, G(TS-1-minor) −8270.651163 Eh, so in the
   gas phase the *minor* TS is 0.20 kcal/mol lower (ΔE: 0.52 lower). The paper's ΔΔG‡ 1.26 (dibutyl
   ether) and 1.21 (toluene) appear only after the M06-2X/def2-TZVPP-SMD single points. I recomputed
   both from the SI (1.259, 1.213), so the transcription is consistent. UMA has no implicit solvent.
   So the enantioselectivity is **reported, never gated** (R8); the case gates the barrier and the
   step energy instead. GFN2 ALPB(toluene) gives eta a solvated single point to report beside it.
2. **Size.** 123 atoms (C63H52Br2NO4P), 3.3× Tier 5. P-RFO needs Hessians; the UMA FD Hessian at
   123 atoms (738 gradients) and the GFN2 Hessian are unmeasured here. PM2 measures them before
   compile; the Q-D1 B model system (59 atoms) is the fallback if they don't fit.
3. **UMA at the windows (PM1, ADR-0040).** Unknown until measured. The literature barrier ΔG‡(A→TS-1)
   is 22.0 solvated and 21.3 gas (6-31G*); ΔG(A→B) is −11.0 solvated, −11.7 gas. Δn = 0 for both
   (one complex throughout), so no standard-state conversion is needed.
4. **qRRHO vs RRHO in a floppy 123-atom complex.** eta uses Grimme's qRRHO (ADR-0026); the paper's G
   is Gaussian RRHO. A-1's lowest mode is 7.1 cm⁻¹ (S206). The RRHO/qRRHO gap can be several kcal/mol
   for such complexes. PM1 reports UMA ΔE‡ and ΔG‡ separately so the gap is visible.
5. **Proton location in the ion pair.** The TSs are iminium–phosphate ion pairs (article p. 3657).
   Deriving a declared graph for A-1/B-1 (RDKit `DetermineBonds`, total charge 0) on a zwitterionic
   complex may fail or put the proton on the wrong atom; the v0.9.0 topology audit compares against
   that graph. M1 (in-slice, offline) settles it before any plan is written.

## 3. Scope

### In scope

1. Starter-free graph room, DISCREPANCIES, `eta_rxncat.casestudy` models, loader, derivations,
   `case check`, `case compare`, the policy enforcement and its unit tests (slice 01).
2. The case data: transcription (resolve first, slice 02 second), `case.yaml`, plans for UMA and
   GFN2, SOURCES, README References, the early transcription row body (slice 02).
3. The tutorial, the tutorial runner, the RunData `case` section and the bundle case page, an offline
   fake-engine run of the tutorial (slice 03).
4. The heavy E2E, candidates, the bundle, the acceptance record, the Phase 3 row body (slice 04).
5. Verdict (slice 05).

### Out of scope

- The other families (NHC v0.10.2, Ru v0.10.3, Pd v0.10.4, Rh/Ir v0.10.5, Ni v0.10.6) and any of
  their papers; charged species and open-shell runs (v0.10.4 Pd). The case is neutral and
  closed-shell; a component with charge ≠ 0 still fails `charged_run_not_supported_v080`.
- The v1.1.x GUI (`eta ui`), desktop packaging (v1.2.0), HTE/C (parked, post v1.x).
- Falcone's conformational search (MacroModel/OPLS3, 63 A/B and 63 TS conformers) and their
  activation-mode survey (model TS-A…TS-I). eta optimizes the four transcribed structures as single
  seeded members; it does not search the complex's conformers. A CPA–substrate complex conformer
  search is a later feature.
- Imine formation, free catalyst/imine and product release (the SI has no free species energies), so
  no catalytic cycle and no `analyze_cycle` call. The case is one step: A → TS → B, plus the
  enantioselectivity at TS-1.
- Implicit solvent for UMA; DFT of any kind (no GPU4PySCF in this release); any solvated value
  gated. The GFN2 ALPB(toluene) single point is reported only.
- Wang 2020 data of any kind (it is cited in the README already; nothing is transcribed from it).
- Any change to ReactionGraph schema 1, existing RunPlan fields, stage keys, cache payloads, the TS
  gates, `score_selectivity`, P-RFO, the sampler, the topology audit's rules or the summary columns.
  Only additive optional fields, digest-neutral (v0.9.0 C-1).
- A new Python or JS dependency.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a planner of v0.10.2+, I want a new family to be data, a tutorial and a page. | R1–R4: a case directory with `case.yaml`, XYZ files, plans and SOURCES is loaded and checked by `eta-rxncat case check`; no family-specific Python. A second synthetic case in the unit tests uses only data. | P0 |
| US-002 | As TJ, I want every literature number traceable to a page and a verbatim quote, transcribed twice and confirmed by me. | R5–R7: each `LiteratureValue` has `source.doi`, `source.locator`, `source.quote`, `transcription` (two sha256s, equal), `confirmation`; `case check` fails on any missing field or unequal pair. | P0 |
| US-003 | As TJ, I want tolerances measured, not guessed. | R8: a value with `gate` set must name a window, a margin ≥ 1.0 kcal/mol and a `basis` that is a committed measurement record; `case check` refuses a gate without it; GFN2 and experimental values cannot gate. | P0 |
| US-004 | As a user, I want eta's numbers next to the paper's. | R4: `eta-rxncat case compare` writes `case_comparison.json` + `comparison.csv`, byte-deterministic, unit-suffixed, with a verdict per row (`pass`, `fail`, `reported`, `missing`). | P0 |
| US-005 | As TJ, I want the CPA case built from checked structures. | R10–R13: four XYZ files, formula C63H52Br2NO4P, connectivity, printed energies pinned, derived values reproduce the reported ones to printed precision, active atoms declared. | P0 |
| US-006 | As a user, I want a tutorial that is known to work. | R14–R15: `docs/tutorials/cpa-aza-cope.md`; the E2E runs every `eta-run` block verbatim in a scratch dir; a changed command breaks the test. | P0 |
| US-007 | As TJ, I want a page per case. | R16–R17: the bundle's case page shows the comparison table, the citation, the licence facts, and links to each structure's existing views; 0 CSP violations. | P1 |
| US-008 | As the lead, I want one heavy slice and one TJ review. | R18–R20: one slice runs everything heavy; one bundle; one Phase 3 row. | P0 |
| US-009 | As the lead, I want a verdict that gates on real outcomes. | R21–R22: suite counts and skips (E2E skips = 0), version 0.10.1, the design export passes the scrub gate. | P0 |

## 5. Technical Specifications

### Case choice (Q-D1 Recommended A) and what was verified

| | Falcone & Grayson 2021 (chosen) | Wang et al. 2020 |
|---|---|---|
| Citation | *Org. Biomol. Chem.* **2021**, *19*, 3656–3664, DOI 10.1039/d0ob02458a | *Nat. Commun.* **2020**, *11*, 5527, DOI 10.1038/s41467-020-19294-8 |
| Article licence (verbatim) | p. 3656 banner: "Licensed under CC-BY 3.0" | p. 12: "Open Access This article is licensed under a Creative Commons Attribution 4.0 International License …" |
| SI licence | none stated; SI p. 1 "This journal is © The Royal Society of Chemistry 2021" | none stated in the SI PDF, the peer-review file or the coordinate docx |
| Chemistry | CPA (H8-BINOL, 3,3′-di(2-naphthyl)) 2-aza-Cope; iminium–phosphate ion-pair TS | CPA (H8-BINOL B2 / SPINOL C1) oxazolone + 1,3-enyne → allenes |
| Size of the selectivity TSs | 123 atoms, C63H52Br2NO4P | 135 (C1) / 150 (B2) atoms |
| Energies with coordinates | yes: 6-31G* E and G, SMD single points, imaginary count | no (coordinates only, 60 structures) |
| Minima | A-1…A-63, B-1…B-63 | INT/Pro sets; no free oxazolone or catalyst energies |
| Level | M06-2X/6-31G* (gas) // M06-2X/def2-TZVPP-SMD | M06-2X/6-31G(d) // 6-311++G(d,p)-SMD(CCl4) |
| Experiment | 97:3 er (2j, MTBE); temperature not stated | dr/ee per catalyst (Table 2) |

The licences were read on 2026-12-01 from TJ's copies of the files. Whether the publishers apply the
article CC licence to the ESI was **not** verified (the files don't say): Q-D2.

**Chosen structures** (SI page, printed energies in Eh; all 123 atoms, neutral, singlet by
formula; the transcription pins these values, R11):

| Id | SI page | E 6-31G* | G 6-31G* | E TZVPP-SMD(dibutyl ether) | E TZVPP-SMD(toluene) | Imag. |
|---|---|---|---|---|---|---|
| A-1 | S206 | −8271.56668124 | −8270.684820 | −8277.54512916 | (not printed) | lowest 7.1455 |
| TS-1-major | S74 | −8271.53713845 | −8270.650848 | −8277.51448188 | −8277.52146070 | 1, 200.9430i |
| TS-1-minor | S139 | −8271.53796019 | −8270.651163 | −8277.51298199 | −8277.52003464 | 1 (resolve reads the value) |
| B-1 | S335 | −8271.58987569 | −8270.703401 | −8277.56731784 | (not printed) | lowest 13.4590 |

**Literature values for the case** (`reported` = printed; `derived` = computed by the harness from
the rows above with formula `g_sp_plus_corr`: G = E_sp + (G_opt − E_opt); kcal/mol at 627.509474):

| Id | Quantity | Value | Class | Source |
|---|---|---|---|---|
| L1 | ΔΔG‡(minor − major), dibutyl ether | 1.26 | reported | article p. 3658 |
| L2 | ΔΔG‡(minor − major), toluene | 1.21 | reported | article p. 3658 |
| L3 | ΔG‡(A-1 → TS-1-major), solvated | 21.9 | reported | SI Fig. S1, p. S2 |
| L4 | ΔG(A-1 → B-1), solvated | −11.0 | reported | SI Fig. S1, p. S2 |
| L5 | ΔΔG‡ gas, M06-2X/6-31G* | −0.20 | derived (G rows) | S74, S139 |
| L6 | ΔG‡ gas, 6-31G* | 21.3 | derived | S206, S74 |
| L7 | ΔG(A→B) gas, 6-31G* | −11.7 | derived | S206, S335 |
| L8 | er (2j, MTBE) | 97:3 | experimental | article Table 1, p. 3657 |
| C1–C3 | consistency: L1, L3, L4 recomputed from the SI rows | 1.259, 22.01, −11.03 | derived, `check_only` | — |

The derived values above are this architect's arithmetic from the printed numbers. Resolve's
transcription recomputes them through the harness, never by hand, and the C-rows become `case check`
assertions (R13).

### Resolved trade-off log

| # | Item | Decision | Why |
|---|---|---|---|
| T1 | Case | Falcone full system, four structures (Q-D1 A) | Printed E and G check every transcription; an experimental anchor; a one-step case needs no cycle data the SI lacks. Wang's TSs are larger and carry no energies. |
| T2 | What gates | Barrier and step energy on UMA (windows from PM1, Q-D3 A); selectivity reported only | The gas-phase selectivity has the opposite sign (§2.1). Gating it would test the solvent model eta does not run on UMA. |
| T3 | Seeding | Every node is seeded from its SI geometry: minima as single seeded members (`seed_xyz`), TSs through v0.9.0's unmapped-from-SI TS binding (Tier 5's pattern) | ETKDG on a 123-atom non-covalent complex would scatter the fragments; the case is "eta at the paper's structures", not a conformer search. |
| T4 | Harness home | `eta_rxncat.casestudy` in the library + `eta-rxncat case` (Q-D5 A); data in `tests/e2e/data/cases/<id>/` | A tutorial must teach commands a user can run. v0.9.0's `TierAssertion` stays test-side; the case comparison is its user-facing sibling. |
| T5 | Comparison input | `summary.json` from v0.9.0's `eta-rxncat summary` (+ the case manifest), never the store | v0.9.0 T5: reproducible from committed records. The case page and the CSV derive from one JSON. |
| T6 | Tutorial ↔ E2E | The E2E extracts fenced blocks tagged `eta-run` from the tutorial and runs them verbatim | The tutorial cannot drift from what is tested; no second copy of the commands. |
| T7 | Literature format | One generalised record (`LiteratureValue`) replacing ad hoc rows for new cases; v0.4.0 `reference_values` and v0.9.0 `TierAssertion` are left as they are | No rewrite of promoted tiers; v0.10.2+ use only the new record. Convergence is a later cleanup (§3). |
| T8 | Slices | 5, with one heavy slice (04) | TJ's speed ask; each slice one audit pass. |

### Requirements

**Harness (slice 01)**

- **R1 Case manifest.** `eta_rxncat.casestudy.models`: `CaseSpec` (schema 1, frozen,
  `extra=forbid`, ADR-0003) with the fields named in §Contracts. `load_case(path) -> CaseSpec`
  resolves every relative path against the manifest's directory, refuses duplicate keys (the project
  YAML loader), refuses unknown fields, and embeds nothing (paths stay paths; each file is checked by
  sha256).
- **R2 Structures.** Each `CaseStructure` names its XYZ file, its pinned sha256, its SI locator, its
  formula, charge, multiplicity, role (`minimum` | `ts`), its declared SMILES (minima; R12) or its
  active atoms and forming/breaking bonds (TS), and its printed energies (`SIEnergy` rows).
- **R3 `eta-rxncat case check CASE`.** Offline; exits 0 only if: the manifest loads; every file's
  sha256 matches; each XYZ parses, its element multiset equals the formula, its charge parity is
  valid; every `transcription` pair is present and equal (R6); every derived value recomputes from its
  inputs through a closed formula set (R7) and matches its stated value to the printed precision;
  every `check_only` row matches its reported value to the reported precision; every gate satisfies
  R8. Failures print closed codes (§Contracts), one per line, and exit 1.
- **R4 `eta-rxncat case compare CASE SUMMARY_JSON... --out DIR`.** For each `CaseComparison` row in
  the manifest: look up the eta quantity in the v0.9.0 `summary.json` by a closed selector
  (§Contracts), compute the delta to the literature value, and assign a verdict: `pass`/`fail` only
  for a gated row (R8); `reported` otherwise; `missing` if the eta quantity is absent (a gated
  `missing` is a fail). Writes `case_comparison.json` (canonical, sorted keys, `report_text` floats,
  NaN refused) and `comparison.csv` (stdlib `csv`, `lineterminator="\n"`, fixed columns). Exit 0 when
  no gated row fails, 1 otherwise. Byte-equal across two writes. The JSON carries a `references` list:
  the case citations and Grimme 2012 whenever a ΔG row is present.

**Policy (slice 01; text in `docs/case-studies/POLICY.md`, enforced by R3)**

- **R5 Classes.** `reported` (printed in the article or SI), `derived` (computed by the harness from
  `reported`/SI rows by a named formula), `experimental` (measured, as printed). No other class; no
  value from memory; no value from a paper not listed in the manifest's `citations`.
- **R6 Transcription.** Every structure file and every literature value is transcribed twice,
  independently (pattern: v0.5.0 HF-1; v0.9.0 H-2): first by resolve (`pdftotext -f N -l N -layout` per
  page plus a fixed regex, strings copied verbatim), then by the data slice's builder, without reading
  the first. Each pair's sha256 (of the XYZ bytes, or of the value's canonical JSON) is written in
  `transcription` and must be equal. The value's `source.quote` is the verbatim printed string.
- **R7 Derivations.** A closed formula set in code: `difference` (b − a), `g_sp_plus_corr`
  (E_sp + (G_opt − E_opt)), `er_to_ddg` (RT ln(major/minor), only when the source prints a
  temperature), `hartree_to_kcal_mol`. A derived value records `formula`, its input ids and the
  constants' source (`eta_rxncat.thermo`, ADR-0026). The harness, not a person, computes it.
- **R8 Gates and tolerances (Q-D3 A).** A row may gate only if all of these hold, else `case check`
  refuses it with a code:
  - its literature value is `reported` or `derived` (never `experimental`);
  - its `confirmation.status` is `confirmed` (Q-D4) — an unconfirmed gated row is downgraded to
    `reported` at compare time with the code `unconfirmed_not_gated`, never failed;
  - `engine_scope` is `uma` (ADR-0047); a GFN2 row is always `reported`;
  - for a `sign` gate, the PM1 record shows the same sign at the literature geometries;
  - for a `window` gate, `window` [lo, hi] in kcal/mol, `margin_kcal_mol ≥ 1.0`, and `basis` naming a
    committed measurement record (`docs/prd/v0.10.1/measurements/PM1.json`, its sha256 pinned) whose
    projected value lies inside the window by at least the margin (ADR-0040). The window itself is
    TJ-approved (listed in the Phase 3 row). No tolerance is typed by hand without a basis.
- **R9 Citation.** Every case citation is in README References and in the tutorial; the case page and
  `case_comparison.json` re-cite them; every ΔG adds Grimme 2012. `test_references` checks that each
  manifest DOI appears in README References. DOIs come from the paper's own first page (both verified
  above); method DOIs not printed in the paper (M06-2X, def2-TZVPP, SMD) are cited only if resolve
  verifies them against the publisher, else cited without a DOI.

**Case data (slice 02)**

- **R10 Directory.** `tests/e2e/data/cases/cpa-aza-cope-falcone2021/`: `case.yaml`, `xyz/A-1.xyz`,
  `xyz/TS-1-major.xyz`, `xyz/TS-1-minor.xyz`, `xyz/B-1.xyz`, `plans/uma.plan.yaml`,
  `plans/gfn2.plan.yaml`, `SOURCES.md`, `measurements/` (empty until slice 04; PM1's record is
  `docs/prd/v0.10.1/measurements/`). Under Q-D2 A only these XYZ and the printed energies are committed.
- **R11 Transcription pins.** Resolve's transcription (R6, first pass) pins each file's sha256, SI
  page, the four energy rows and the imaginary-frequency lines in the mission. Slice 02 re-transcribes
  and must match byte for byte; a mismatch is stop-and-report. The checker compares against the
  mission's pins, never against the file's own comment line (v0.9.0 H-2).
- **R12 Declared graphs (M1).** For A-1 and B-1, the declared SMILES comes from the SI geometry (RDKit
  `DetermineBonds(charge=0)`, then `AssignStereochemistryFrom3D`), and M1 records whether the proton
  sits on N (iminium) or O (acid) in each. If `DetermineBonds` fails or the proton position differs
  between the derived SMILES and the perceived bonds (`perceive_bonds`, v0.9.0 audit), the builder
  stops and reports; nothing is hand-edited. For the TSs: active atoms = the six atoms of the
  [3,3] chair plus the N–H proton and the phosphate O it bonds to (v0.9.0 M-2); forming C–C and
  breaking C–C bonds by index. All indices go into the early TJ row (Q-D4).
- **R13 Plans.** `uma.plan.yaml`: nodes A-1, TS-1-major, TS-1-minor, B-1; `uma_direct` opt + FD
  frequency; TS-1-major and TS-1-minor are two pathways (`major`, `minor`) from A-1, so
  `score_selectivity` runs; step A-1 → TS-1-major → B-1 gives ΔG‡ and ΔG_r in `summary.json`; a GFN2
  ALPB(toluene) single-point refinement level on all four nodes (report-only). `gfn2.plan.yaml`: the
  same graph on `xtb_subprocess` GFN2. Smallest sizes: one seeded member per minimum, TS samples per
  PM2. Both plans set v0.8.0's stall budget/cap (v0.9.0 M-8a).

**Tutorial and page (slice 03)**

- **R14 Tutorial.** `docs/tutorials/cpa-aza-cope.md`: what the reaction is; why the case is one step
  and four structures; the commands (`case check`, `run` for UMA, `summary`, `case compare`, `bundle`);
  how to read the comparison, including why the selectivity is reported (§2.1); the citations and
  Grimme 2012. Shell blocks that the E2E runs are fenced as ```` ```sh eta-run ````; any other block is
  prose. Paths in the blocks are relative to a scratch dir with `$ETA_CASES` set to the case root.
- **R15 Tutorial runner.** `tests/e2e/tutorial_runner.py`: `extract_blocks(md) -> list[str]` (order
  kept, refuses an unterminated fence) and `run_blocks(blocks, cwd, env)` (`subprocess.run(["bash",
  "-euo", "pipefail", "-c", block])`, each exit code recorded). `tests/e2e/test_case_cpa_aza_cope.py`
  runs it under the engine markers (ADR-0019), with `ETA_RXNCAT_ACCEPTANCE=1` making skips fail, then
  asserts `case_comparison.json` (every gated row `pass`; every reported row present). An offline
  test (`tests/unit/test_tutorial_runner.py`) runs a fixture tutorial with a fake engine plan and
  proves that a changed command, a non-zero exit and a gated `fail` each fail the test.
- **R16 RunData `case` section.** Optional `case: CaseView` (`case_id`, `title`, `citations`,
  `licence_note`, `rows`: the comparison rows with atoms/structures linked by node id). Additive,
  schema version stays 1 (ADR-0049); the lenient reader reads v0.7.0–v0.9.0 documents unchanged.
  `export_scheduler_run` gains an optional `case_comparison` argument; absent → no section.
- **R17 Case page.** `index.html` gains a Python-rendered "Case study" section: the comparison table
  (quantity, eta value, literature value, class, source locator, gate, verdict; ΔG rows carry the
  Grimme 2012 note), the citations and licence facts, and links to each node's existing structure,
  frequency (v0.9.0) and topology views. No new JS; CSP byte-equal; render check in slice 04.

**Heavy E2E + Phase 3 (slice 04)**

- **R18 One heavy slice.** Runs `test_case_cpa_aza_cope.py` (the tutorial, UMA) and the GFN2 plan
  through the same runner, under SR-2, one engine per command, timeouts at 2× PM2's measured walls.
  UMA first (the one most likely to need TJ). Candidates to `tests/candidate_outputs/v0.10.1/`,
  committed alone (ADR-0027).
- **R19 Record + bundle.** `tests/e2e/acceptance_record_v0101.py` writes
  `docs/prd/v0.10.1/ACCEPTANCE_RESULT.json` from the junit and the comparison JSONs, fail-closed. One
  review bundle with the case page; the render check runs on it before the candidates-only commit.
- **R20 Phase 3 row.** The slice writes the body of TJ's Phase 3 row from its own scratch outputs and
  the acceptance record, before the candidates-only commit (v0.9.0 M-7): the comparison table, the
  windows for TJ's approval, any unconfirmed transcriptions, topology-audit records for the four
  structures, GFN2 reported values, and the ALPB(toluene) selectivity beside the paper's 1.21. ΔG
  values re-cite Grimme 2012.

**Verdict (slice 05), after TJ's Phase 3 answer**

- **R21 Release files.** 0.10.1 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; README
  pitch/Features/Built line, a "Case studies" section linking the tutorial, References (Falcone 2021
  is only in the roadmap line at HEAD `9702c28`, README:523, so slice 02 adds it to References; plus
  any method references resolve verified); CHANGELOG `[0.10.1]` with Known issues;
  DISCREPANCIES rows marked; verdict block from real suite runs (counts, skips; E2E skips = 0).
- **R22 Design export.** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and
  RedTeam_Report into `docs/prd/v0.10.1/design/` (one call per file); scrub gate exit 0.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** Committed files pass `python3 tools/publish_scrub.py` (exit 0; no baseline raise
  without a lead ruling). Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
  carry no queue ids, seat addresses or home paths. No PDF, no SI text, no PDF file name.
- **SR-2 Heavy runs.** A blocking host check in its own call, output kept in the proof. UMA: strict
  12 GiB floor. GFN2: `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`, 6 GiB floor.
  (DFT: `MemoryMax=6G`, 8 GiB floor — not used here.) A cap kill or timeout is stop-and-report;
  never lower a floor, never retry larger. The seat tells the eta lead before and after; the eta lead
  tells the HACF lead (roles only, no addresses in slice text). `TMPDIR` on disk, a scratch cwd.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates
  committed alone and checked with `git show --stat`; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free compared lists; tolerances measured (R8); doc
  claims derived from records; host-check output retained; digest-neutral additive plan fields
  (v0.9.0 C-1); contracts named field by field here and slice text kept in step.
- **SR-5 Process.** Task 1 `python3 .agents/scripts/hyper_codegraph.py index`; the updater once after
  the commit; ruff format oracle with `--extend-exclude spec/archive --extend-exclude spec/process`;
  edits via Write/Edit; plain literal `rm -f`; no new dependency; clean room.

### v0.9.0 contracts v0.10.1 depends on

| v0.9.0 contract (draft ref) | Used by | If v0.9.0 compiles it differently |
|---|---|---|
| `eta-rxncat summary` + `summary.json` (SUMMARY_SCHEMA 1; R9, M-4) incl. `nodes`, `selectivity` tables | R4 selectors | R4's selector table follows the compiled columns; a missing quantity is a finding for resolve |
| Digest-neutral additive plan fields (C-1) | R13, R16 | none expected; it is a v0.9.0 Critical fix |
| Topology audit records in `SchedulerRun` (R1–R7; H-4: minima vs the declared SMILES graph; M-2: ≥ 1 active atom ⇒ `active_*`) | R12, R20 | M1 is re-run against the compiled rule |
| Seeded TS from an SI geometry, unmapped (Tier 5 R14, Q-C3 A) | T3, R13 | resolve names the exact binding at the release sha |
| Frequency view (Amendment 1, H-5) and topology view (R12) | R17 links | links drop to the views that exist |
| Dual-transcription procedure (H-2) | R6, R11 | v0.10.1 makes it policy regardless |
| `TierAssertion` (R17) | not used (T7) | — |
| Acceptance-record pattern (`acceptance_record_v090.py`) | R19 | follows the compiled shape |

### Measurements

**For resolve, pre-build (after v0.9.0 releases the host; heavy, under SR-2):**

- **PM1 UMA go/no-go (ADR-0040).** At the four SI geometries: UMA single points; UMA FD Hessians and
  qRRHO G at each; A2 at each literature TS (one mode below −50 cm⁻¹, forming-bond overlap ≥ 0.60).
  Report ΔE‡, ΔG‡(A-1→TS-1-major), ΔG(A-1→B-1) and ΔΔG‡ (both TSs) with the RRHO and qRRHO G
  separately, against L3/L4 (solvated) and L6/L7 (gas). The windows and margins for R8 come from this
  record; resolve proposes them and TJ approves them in Q-D3's follow-up or at Phase 3. Command:
  resolve writes `<scratch>/pm1_case_uma.py` against the species/TS validation APIs at the base sha and
  runs `timeout 5400 python3 <scratch>/pm1_case_uma.py --case tests/e2e/data/cases/cpa-aza-cope-falcone2021
  --out <scratch>/pm1` after its own host check (12 GiB floor). The record is committed in slice 02 as
  `docs/prd/v0.10.1/measurements/PM1.json`. A failed A2 at a literature TS goes to TJ before compile.
- **PM2 Size and wall time.** One UMA P-RFO from TS-1-major (FD Hessian at 123 atoms: wall, peak
  VRAM, peak RSS), one GFN2 P-RFO from TS-1-major under `MemoryMax=3G`, and one UMA and one GFN2
  minimum optimization from A-1. Command: `timeout 5400 python3 <scratch>/pm2_case_timing.py --out
  <scratch>/pm2` (UMA), then the GFN2 half under the GFN2 scope, each after its own host check. Sets
  slice 04's timeouts (2× measured) and decides Q-D1's fallback: if one UMA TS optimization exceeds
  60 min or a cap kills it, resolve reports to the lead and TJ with the numbers before compile.
- **PM3 GFN2 ALPB(toluene) solvation SP.** On the four SI geometries: the ALPB(toluene) − gas
  difference per node (cheap; inside PM2's GFN2 call). Tells TJ, before the run, what eta's
  report-only solvated selectivity will look like next to L2.

**In-slice (offline):** M1 (slice 02, R12): declared graphs and proton positions for A-1 and B-1.

### Blast radius

Hypothesis, to be measured by resolve with `python3 .agents/scripts/hyper_ledger.py impact --files
<paths>` at the base sha (not run here: the brief forbids touching the graph):

| Area | Files | Change |
|---|---|---|
| casestudy (new) | `src/eta_rxncat/casestudy/{__init__,models,derive,check,compare}.py` | new module |
| cli | `cli.py` (`case check`, `case compare`) | new subcommand group |
| review | `review/run_data.py` (`case` section), `review/export.py` (optional argument), `review/bundle.py` (case page) | additive |
| tests | `tests/unit/casestudy/**`, `tests/unit/test_tutorial_runner.py`, `tests/e2e/tutorial_runner.py`, `tests/e2e/test_case_cpa_aza_cope.py`, `tests/e2e/acceptance_record_v0101.py`, `tests/e2e/data/cases/**`, `tests/unit/test_references.py` | new / extended |
| docs | `docs/tutorials/cpa-aza-cope.md`, `docs/case-studies/POLICY.md`, `docs/prd/v0.10.1/**`, README, CHANGELOG | new / release |

New graph node (slice 01, through `hyper_ledger.py ensure-node` before code): `eta_rxncat_casestudy`
(`depends_on` core, thermo, review). Ledger description caps apply (≤ 1500 new, apply-review ≤ 2000).

### Execution checklist (build order)

| Slice | Name | Heavy? | Depends on | TJ needed |
|---|---|---|---|---|
| 01 | graph-casestudy-harness-policy | no | v0.9.0 release | Q-D3, Q-D5 |
| 02 | cpa-case-data | no | 01, PM1–PM3, resolve's first transcription | Q-D1, Q-D2; writes the early transcription row (Q-D4) |
| 03 | tutorial-case-page | no | 01 (02 for real data; can start on the synthetic case) | — |
| 04 | case-e2e-phase3 | **yes** (only heavy slice) | 02, 03 | writes the Phase 3 row |
| 05 | verdict | no | 04 + TJ Phase 3 answer | Phase 3 |

**Critical path:** v0.9.0 push → compile → 01 → 02 → 03 → 04 → TJ Phase 3 → 05. PM1–PM3 run in
parallel with slice 01 (offline), not before compile; only slice 02's gate rows depend on PM1
(v0.9.0 M-5's lesson). Q-D1 and Q-D2 must be answered by slice 02's start; that is the earliest TJ
dependency.

**TJ batch for the lead:** before compile — Q-D1, Q-D2, Q-D3, Q-D4 (Q-D5 advisor); at slice 02's
close — the early transcription row; at the end — one Phase 3 review (windows, comparison, topology
records) and the lore proposals below.

### Contracts (slices cite these by name)

- **`CaseSpec`** (`casestudy/models.py`, frozen, `extra=forbid`): `schema_version` (1), `case_id`
  (slug), `family` (`organocatalysis|nhc|ru|pd|rh_ir|ni`), `title`, `citations`
  (list[`Citation`]), `licence` (`LicenceNote`), `structures` (list[`CaseStructure`]),
  `literature` (list[`LiteratureValue`]), `comparisons` (list[`CaseComparison`]), `plans`
  (list[`CasePlan`]), `tutorial` (path).
- **`Citation`**: `key`, `text` (as for README), `doi` (verified; required).
- **`LicenceNote`**: `article` (verbatim licence line), `article_locator`, `si` (verbatim statement or
  `"none stated"`), `verified_on` (date), `committed` (list of what is committed, Q-D2).
- **`CaseStructure`**: `id`, `file`, `sha256`, `role` (`minimum|ts`), `formula`, `charge`,
  `multiplicity`, `si_locator`, `smiles` (minimum; R12), `active_atoms` (ts; sorted ints),
  `forming_bonds`/`breaking_bonds` (ts; sorted pairs), `si_energies` (list[`SIEnergy`]).
- **`SIEnergy`**: `id`, `quantity` (`e_opt|g_opt|e_sp`), `level` (verbatim), `solvent` (verbatim or
  null), `value_hartree`, `quote` (verbatim printed string), `locator`.
- **`LiteratureValue`**: `id`, `quantity` (`dG_dagger|ddG_dagger|dG_r|dE_dagger|ddE_dagger|er|ee|dr`),
  `value`, `unit` (`kcal_mol|ratio|percent`), `class` (`reported|derived|experimental`), `level`
  (verbatim or null), `solvent`, `temperature_k` (float or null), `standard_state`
  (`1 atm|1 M|n/a`), `source` (`Source`: `citation_key`, `locator`, `quote`), `derivation`
  (`formula`, `inputs` list of ids; derived only), `check_only_bool`, `transcription`
  (`sha256_a`, `sha256_b`), `confirmation` (`status`: `unconfirmed|confirmed`, `confirmed_on`,
  `confirmation_ref` — a Phase 3 item label, never a queue id).
- **`CaseComparison`**: `id`, `literature_id`, `selector` (`Selector`: `table`
  (`nodes|selectivity|steps`), `key` fields, `column`), `engine_scope` (`uma|gfn2`), `gate`
  (null | `Gate`: `kind` (`sign|window`), `window_kcal_mol` [lo, hi], `margin_kcal_mol`, `basis`
  (path + sha256)).
- **`CasePlan`**: `engine` (`uma|gfn2`), `path`, `role` (`tutorial|harness`).
- **Codes** (closed): `sha256_mismatch`, `formula_mismatch`, `transcription_unequal`,
  `transcription_missing`, `derivation_mismatch`, `check_mismatch`, `gate_without_basis`,
  `gate_on_experimental`, `gate_on_gfn2`, `margin_below_1`, `basis_outside_window`,
  `unconfirmed_not_gated` (compare-time downgrade), `quantity_missing`, `doi_not_in_readme`.
- **`case_comparison.json`** (`CASE_COMPARISON_SCHEMA = 1`): `schema_version`, `eta_version`,
  `case_id`, `case_sha256` (of `case.yaml` bytes), `summary_sha256s` (sorted), `rows` (sorted by `id`:
  `id`, `quantity`, `engine_scope`, `eta_value_kcal_mol`, `literature_value`, `literature_unit`,
  `delta_kcal_mol`, `class`, `locator`, `gate_kind`, `verdict`, `code`), `references`.
- **`comparison.csv`** columns (fixed): `id, quantity, engine_scope, eta_value_kcal_mol,
  literature_value, literature_unit, delta_kcal_mol, class, locator, gate_kind, verdict, code`.
- **RunData `case`** (optional): `CaseView` = `case_id`, `title`, `citations`, `licence_note`, `rows`
  (the comparison rows plus `node_ids`).
- **Tutorial fence:** info string exactly `sh eta-run`; the runner refuses any other `eta-run` form.

### Proposed lore (for TJ via `/hyper-lore-approve`; seats never approve)

- **ADR (new):** "Literature values enter eta only as `LiteratureValue` records of class reported,
  derived or experimental, each dual-transcribed with a verbatim quote and locator, and TJ-confirmed;
  only confirmed reported/derived values gate, only on UMA, only with a measured window basis and a
  ≥ 1 kcal/mol margin."
- **ADR (new):** "A catalyst-family case study is a case directory (manifest schema 1, structures,
  plans, SOURCES), a tutorial whose `sh eta-run` blocks the E2E runs verbatim, and a case page from
  the RunData `case` section."
- **Master plan (PROPOSED edit for TJ, not made):** a v0.10.x block with the six family releases.

### Dependencies

Runtime: unchanged. Engines used: `uma_direct` uma-s-1p2p1 (ADR-0020) and `xtb_subprocess` GFN2 with
ALPB (ADR-0021). Inputs: v0.9.0's summary, topology audit, seeded TS binding, views and acceptance
pattern; the v0.8.0 scheduler and selectivity; Falcone & Grayson 2021 (article + SI, planning inbox,
never committed).

## 6. Negative Constraints

- **DO NOT** gate the enantioselectivity (gas-phase sign opposite to the reported value, §2.1).
- **DO NOT** gate any experimental value, any GFN2 value, or any unconfirmed transcription.
- **DO NOT** type a tolerance without a committed measurement basis; never tune a window to pass.
- **DO NOT** take a number from memory, from a paper outside the manifest, or from Wang 2020.
- **DO NOT** commit a PDF, SI text, a PDF file name, or any SI structure beyond the four (Q-D2).
- **DO NOT** hand-edit a declared SMILES or a proton position to make M1 pass; stop and report.
- **DO NOT** run a conformer search of the CPA complex, or embed it with ETKDG.
- **DO NOT** add a dependency, JS, a CSP change, or a non-additive/digest-changing plan or RunData field.
- **DO NOT** change v0.4.0 `reference_values` or v0.9.0 `TierAssertion`; leave them as they are.
- **DO NOT** run any heavy command outside slice 04 and the resolve measurements; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote a candidate.
- **DO NOT** open Eta_Scripts/nMap; **DO NOT** edit `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| 123-atom TS optimization too slow or OOM on this GPU | medium | case cannot run in one slice | PM2 before compile; Q-D1 B (59-atom model) as named fallback; one member per command |
| UMA barrier outside any window with 1 kcal/mol margin | medium | nothing gates but convergence/identity | PM1 first; Q-D3 A then reports the magnitude; no silent window change |
| qRRHO vs RRHO gap in the floppy complex dominates the comparison | medium–high | misleading deltas | PM1 reports ΔE and both G; the case page shows ΔE beside ΔG |
| Ion-pair proton perceived inconsistently (A-1/B-1) | medium | topology audit excludes the only member | M1 before plans; stop-and-report; v0.9.0 `topology_policy: report` exists for the node |
| ESI licence not CC (Q-D2) | low–medium | data slice blocked | Q-D2 B/C named; harness slices 01/03 proceed on the synthetic case |
| Tutorial blocks brittle (paths, env) | medium | E2E red for doc reasons | R15 offline runner test; one scratch dir; `$ETA_CASES` only |
| v0.9.0 contracts compile differently | medium | R4 selectors, R12 audit rule shift | dependency table above; resolve re-derives at the v0.9.0 sha |
| Scrub gate catches SI names or home paths | medium | push blocked | SR-1; SOURCES cite DOI + page only |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | Unit tests: a synthetic case loads; each closed code is produced by one mutated manifest; `case compare` output byte-identical across two writes. |
| G2 | `case check` refuses each of: a gate without basis, a gate on experimental, a gate on GFN2, margin < 1, basis outside window, unequal transcription; compare downgrades an unconfirmed gate. |
| G3 | `eta-rxncat case check tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml` exits 0; the two transcriptions equal the mission's pins; C1–C3 match 1.26 / 21.9 / −11.0 to the printed precision; `test_references` green. |
| G4 | Offline tutorial-runner tests pass (changed command, non-zero exit and gated fail each fail); v0.7.0–v0.9.0 RunData read unchanged; render check 0 CSP violations. |
| G5 | Slice 04: the tutorial E2E on UMA and the GFN2 plan run with skips = 0; every gated row `pass` or TJ's PM1 ruling applies; `ACCEPTANCE_RESULT.json` fail-closed; Phase 3 row body written. |
| G6 | Version 0.10.1 everywhere; CHANGELOG; DISCREPANCIES marked; `publish_scrub.py` exit 0; design export present. |
