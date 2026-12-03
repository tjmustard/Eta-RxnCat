---
id: OPR.0.10.1
mission: release-0.10.1
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope mission create)"
created: "2026-12-03"
intent: "eta v0.10.1: the reusable case-study harness (a case manifest, literature-value records and the eta-rxncat case check/compare commands), the literature-value policy (dual transcription, page-cited, TJ-confirmed, measured tolerances), and the first catalyst-family case study, the CPA-catalysed 2-aza-Cope of Falcone & Grayson 2021, shipped as a tutorial, an E2E that runs the tutorial and a review page."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.1 — Case-Study Harness, Literature-Value Policy & the Organocatalysis Case (CPA 2-aza-Cope)

## Intent

eta v0.10.1: the reusable case-study harness (`eta_rxncat.casestudy`, a strict case manifest,
literature-value records and the `eta-rxncat case check` / `case compare` commands), the
literature-value policy (dual transcription, page-cited, TJ-confirmed, measured tolerances), an
opt-in seeds-only search and a per-TS-node forming window for the case plans, and the first
catalyst-family case study, the CPA-catalysed 2-aza-Cope of Falcone & Grayson 2021, shipped as a
tutorial, an E2E that runs the tutorial and a review page. One chore slice first moves
`spec/compiled/architecture.yml` out of five ledger nodes' `files:` (TJ C2).

**Base.** The v0.9.0 release sha `2f7b09c` (`origin/main` = tag `v0.9.0^{}`), on branch
`feature/eta-rxncat-v0.10.1`. Not stacked. Every code fact below was re-derived at `2f7b09c`
(resolve, 2026-12-03); a slice that finds a cited line moved re-derives it from the file and says so
in its proof. Version files at `2f7b09c` say 0.9.0 (`pyproject.toml:7`, `src/eta_rxncat/__init__.py:3`);
slice 07 bumps them to 0.10.1. No 0.10.0 exists.

**Inputs (sha256 checked by resolve before compile):** Draft_PRD `ce06a543…be98` (architect, rev 1);
RedTeam_Report `64d8dfd3…0657` (1C/4H/9M/6L); amendment 1 `aebde4c1…b26b0a` (TJ's Q-D1..Q-D4, Q-S1,
Q-S2, advisor Q-D5; all A; normative); the v0.10.2 red team's carry-in triage (its M-2); TJ's v0.9.0
batch answers C1–C3, A5b, A7 (12-03). The Draft and Red Team report are archived by this compile;
slice 07 exports both (R22).

**Lore.** `hyper_lore.py list --json` (2026-12-03): 77 nodes, 49 CANON (binding), 22 PROPOSED
(`origin: agent`, context only), 5 SUPERSEDED, 1 RETIRED. This mission obeys every CANON node; the
ones it leans on are in `lore_refs`: ADR-0003 (strict models), ADR-0010/ADR-0014 (no new core
dependency), ADR-0019 (engine markers, skip-to-fail), ADR-0026 (thermo from eta's Hessians, qRRHO),
ADR-0027 (candidates-only commits), ADR-0035 (TS identity = imaginary-mode overlap, phase and
forming distances), ADR-0036 (one perceiver; TS sigma from the perceived graph), ADR-0040 (pre-build
UMA go/no-go with a 1 kcal/mol margin), ADR-0047 (GFN2 gates convergence/modes/identity; UMA also
windows), ADR-0049 (RunData v1; additive optional sections keep the version). ADR-0077 (per
element-pair forming window) is PROPOSED: context for R24.

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Go | advisor relay `<queue-item>` | "build as many of the versions as possible before the end of the week usage reset" | Small slices; one heavy slice, late. |
| Roadmap | README `v0.10.x` / `v0.10.1` lines | "catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page" … "v0.10.1: organocatalysis, plus the case-study harness and the literature-value policy" | Scope (§3). |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." | `eta_rxncat.casestudy` uses pydantic, pyyaml, numpy and the stdlib only. |
| Q-D1 = A | `<queue-item>` | "A: Falcone 2021 full (Rec)" | T1; PM2 shows the full system fits (§5 Measurements). |
| Q-D2 = A | `<queue-item>` | "A: Coordinates + energies (Rec)" | R10; the default for v0.10.2–v0.10.6, written into POLICY.md; never a PDF, SI text or PDF file name. |
| Q-D3 = A | `<queue-item>` | "A: Three classes (Recommended)" | R5, R8. |
| Q-D4 = A | `<queue-item>` | "A: Early, non-blocking (Rec)" | R8 `unconfirmed_not_gated`; slice 04's early transcription row. |
| Q-D5 = A | advisor (delegated) | advisor A | T4. |
| Q-S1 = A | `<queue-item>` | "A: Known mismatch (Recommended)" | R3 tolerance rule, `check_status: known_mismatch`, L3′ (§5). |
| Q-S2 = A | `<queue-item>` | "A: Add 'seeds only' (Recommended)" | R23 (slice 03). |
| C1 = A | v0.9.0 batch, 12-03 | "A: 8 GiB from v0.10.1 (Rec)" (`--ram-mb 6144` for builds and E2E; a cap kill means stop and report) | SR-2: UMA floor 8 GiB (was 12). GFN2 and DFT floors unchanged. |
| C2 = A | v0.9.0 batch, 12-03 | "A: Small chore slice (Rec)": after the push, through the ledger writer, audited | Slice 01. |
| C3 = A | v0.9.0 batch, 12-03 | "A: v0.10.x polish list (Rec)" (viewer default trajectory: prefer the first with frames) | Not in this mission (T12). |
| A5b | v0.9.0 batch, 12-03 | "A: Ship, fix next release (Rec)"; fix direction CREST-plan Q0 = C, pinned-bounds ETKDG then CREST | Not in this mission; release numbering open with TJ (§3 Out of scope). |
| A7 | v0.9.0 batch, 12-03 | "A: Accept, log your calls (Rec)" | Out of scope (conformer-search work). |
| Publish / citations / PDFs / clean room | standing | scrub gate exit 0; placeholders in proofs; cite every paper in README References and again in E2E docs and tutorials; verified DOIs only; any ΔG cites Grimme 2012; never commit PDFs; never open Eta_Scripts/nMap; `PRDs/` read only | SR-1, SR-6, SR-7. |

### Questions for TJ opened by this compile (the lead relays; non-blocking for slices 01–03)

| Id | Decision | Recommended | Needed by |
|---|---|---|---|
| Q-V1 | The forming C5–C10 bond of both literature TSs is 1.81/1.77 Å (SI) and 1.73 Å after a UMA P-RFO, below the validator's default 1.90 Å minimum for C–C (no C–C element-pair entry, `core/ts_models.py:229`). ADR-0035 gates identity on the distance, so every case TS fails `forming_distance_out_of_window` as things stand (§5 Measurements, A2) | **A:** a per-TS-node forming window in the plan (R24, digest-neutral), set to [1.55, 2.55] Å for the case TSs (TJ's v0.9.0 A2 window for C–N/C–O). B: a global C–C element-pair entry (changes every C–C TS check; replan R24). C: no change; the case TSs fail identity and K1 can never pass | slice 04's plans (value); slice 06's run |

## 1. Introduction & Goals

**Problem.**
- Literature numbers enter eta ad hoc: TJ's builder literals (`tests/e2e/data/e2e5/SOURCES.md`),
  v0.4.0 `reference_values` (`tests/e2e/reference_values.py`), v0.9.0 `TierAssertion`
  (`tests/e2e/five_tier.py`). None is user-facing, none separates printed from derived from
  experimental, and the confirmation and tolerance rules live in mission prose.
- No case study a user can follow exists (no `docs/tutorials/`, no `docs/case-studies/`, no
  `tests/e2e/data/cases/` at `2f7b09c`). Five more families (v0.10.2–v0.10.6) each need a tutorial,
  an E2E that runs it and a review page.
- eta has never been checked against an organocatalyst at real size: Tier 5 is 37 atoms; a CPA
  ion-pair TS is 123.

**Solution.**
1. `eta_rxncat.casestudy`: strict case manifest (`case.yaml`, schema 1), literature-value and
   SI-energy records, a closed formula set, closed selectors, and the comparison engine; `eta-rxncat
   case check` and `eta-rxncat case compare` (slice 02).
2. The literature-value policy as code plus `docs/case-studies/POLICY.md` (slice 02).
3. An opt-in, digest-neutral seeds-only setting for species and TS searches and a per-TS-node
   forming window (slice 03).
4. The case `cpa-aza-cope-falcone2021`: four SI structures, plans, literature values, SOURCES, the
   PM records (slice 04).
5. `docs/tutorials/cpa-aza-cope.md`, a tutorial runner, one parametrized case E2E over every case
   directory, the RunData `case` section and the bundle's case page (slice 05).
6. One heavy slice, one Phase 3 review for TJ, then the verdict (slices 06, 07).
7. First, the C2 ledger chore (slice 01).

**Audience.** TJ (a tutorial and a page that show eta against the paper, row by row); the
v0.10.2–v0.10.6 planners (a family = a case directory, a tutorial and a page, no new Python); users
(`eta-rxncat case compare` on their own runs).

### Goals (each gated in §8)

- **G0 Ledger chore.** The five nodes no longer own `spec/compiled/architecture.yml`; a dry updater
  run over a ledger-only diff flags none of them (slice 01).
- **G1 Harness.** `case.yaml` schema 1 loads strictly; `case check` and `case compare` are
  deterministic and offline; a synthetic case proves every closed code can fire (R1–R4).
- **G2 Policy.** Each literature value carries class, locator, verbatim quote, transcription pair and
  method, confirmation; the code refuses a gate lacking any of them (R5–R9).
- **G3 Seeds-only and window.** Seeds-only runs embed nothing and return exactly the seeds; every
  committed plan's `plan_sha256` and existing stage keys are unchanged (R23, R24).
- **G4 Case data.** Four structures dual-transcribed byte-equal to the pins below; C-rows match or are
  TJ-confirmed `known_mismatch`; both plans bind offline (R10–R13).
- **G5 Tutorial + page.** The tutorial's blocks run verbatim in the E2E; the case page renders under
  the unchanged CSP (R14–R17).
- **G6 Heavy E2E + Phase 3.** The tutorial on UMA and the GFN2 plan run with skips = 0; every gated
  row present; candidates, a bundle and `ACCEPTANCE_RESULT.json`; TJ's Phase 3 row body (R18–R20).
- **G7 Verdict.** 0.10.1, CHANGELOG, README, DISCREPANCIES, scrubbed design export (R21–R22).

## 2. Confidence Mandate

**Score: 9/10.** The draft's 6/10 rested on the case. Resolve's measurements settle most of it:

1. **Size fits (PM2).** One UMA P-RFO from TS-1-major converges in 129 s (31 steps, 6 FD-Hessian
   refreshes, peak VRAM 0.57 GB, peak RSS 5.4 GB); the UMA A-1 minimum in 32 s. The 59-atom fallback
   (Q-D1 B) is not needed.
2. **A2 at the literature TSs (PM1 Hessians, offline).** Mode count, active-core fraction (0.94),
   overlap (0.71 / 0.65) and phase all pass; the forming distance fails the default C–C window only
   (1.81 / 1.77 Å < 1.90). Q-V1 carries this to TJ; R24 builds the mechanism with no value in code.
3. **The selectivity sign.** UMA at the SI geometries favours the major TS (ΔΔG‡ +2.64 qRRHO), the
   paper's SMD sign; M06-2X gas favours the minor (−0.20). Selectivity stays reported (T2).
4. **Open, measured in-mission:** B-1's proton (N7–H13 1.078, H13…O31 1.540) may move to O on
   optimisation (red team H-2). PM2b (UMA and GFN2 minimum of B-1, UMA P-RFO of TS-1-minor) is not
   yet run; slice 04 applies a pre-stated rule (T9). GFN2 P-RFO of TS-1-major did not converge in
   4 × ~1650 s; GFN2 rows are report-only (T10).
5. **Contract gaps the red team found are closed here:** no `steps` table and no E in `summary.json`
   (C-1 → `node_difference` on `nodes.g_hartree`); seeds-only did not exist (R23); `topology_policy`
   is plan-wide (H-2); no stall-budget plan fields exist (the draft's R13 sentence is dropped).

The residual 1 point: Q-V1 and PM2b are open; both are data, not design, for every slice before 04.

## 3. Scope

### In scope

1. Slice 01: the C2 ledger chore (five nodes, through `hyper_ledger.py`).
2. Slice 02: `eta_rxncat.casestudy` (models, loader, derivations, checks, compare), `eta-rxncat case
   check|compare`, `docs/case-studies/POLICY.md`, unit tests on synthetic cases; carry-ins
   `known_mismatch`, signed selectivity selector, list `node_difference`, column-aware transcription
   text (H-4), H-1 (`g_corr`, `e_opt_from_g`), H-2 (`standard_state_shift`), `kj_mol_to_kcal_mol`, the
   `cycles` selector.
3. Slice 03: seeds-only (R23) and the per-TS-node forming window (R24).
4. Slice 04: the case data, plans, SOURCES, licence inventory rows, README References, PM records,
   M1, the early transcription row body.
5. Slice 05: tutorial, tutorial runner, parametrized case E2E (H-5), RunData `case` section, case page.
6. Slice 06: the heavy E2E, candidates, bundle, acceptance record, Phase 3 row body.
7. Slice 07: verdict.

### Out of scope

- The other families (v0.10.2–v0.10.6) and their papers; charged and open-shell runs
  (`charged_run_not_supported_v080`, `orchestrator/run_plan.py:289-295`, still refuses).
- **A7 (TJ 12-03):** TS samples excluded as `connectivity_changed` that TJ judged good (TS_dma_O
  samples 6 and 10) are evidence for the conformer-search work, not this mission.
- **5b, the proline-enamine 5-anchor embed (TJ A5b):** fix direction pinned-bounds ETKDG then CREST;
  release numbering and the CREST plan's Q1–Q8 are open with TJ. Not here.
- **C3 (TJ 12-03):** the viewer's default trajectory (prefer the first with frames) is on the v0.10.x
  polish list. It needs `review/assets/eta-view.js:1244`; no slice here touches the viewer JS (T12).
- Falcone's conformational search and activation-mode survey; any conformer search or ETKDG embedding
  of the CPA complex (enforced by R23).
- Imine formation, free catalyst and product release, any catalytic cycle on this case.
- Implicit solvent on UMA; DFT of any kind (PM: a 123-atom M06-2X SP did not finish in 1800 s; the
  VRAM guard predicted CPU). Any solvated value gated. The GFN2 ALPB(toluene) values are reported only.
- Wang 2020 data of any kind.
- Boltzmann-averaged literature values, a seventh family (closed `family` enum): both need a schema
  bump (POLICY.md says so).
- Any change to ReactionGraph schema 1, existing RunPlan fields, stage keys at their defaults, cache
  payloads, the TS gates' defaults, `score_selectivity`, P-RFO, the topology audit's rules or the
  summary columns. Only additive optional fields, digest-neutral (v0.9.0 C-1).
- A new Python or JS dependency; any JS change.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-000 | As the lead, I want the ledger to stop flagging five nodes on every slice. | G0; slice 01. | P0 |
| US-001 | As a planner of v0.10.2+, I want a new family to be data, a tutorial and a page. | R1–R4, H-5: a case directory is loaded, checked, run and recorded with no family-specific Python; a second synthetic case in the unit tests uses only data. | P0 |
| US-002 | As TJ, I want every literature number traceable to a page and a verbatim quote, transcribed twice and confirmed by me. | R5–R7: each `LiteratureValue` has `source` (citation key, page-range locator, quote), `transcription` (method, two equal sha256s), `confirmation`; `case check` fails on any missing field or unequal pair. | P0 |
| US-003 | As TJ, I want tolerances measured, not guessed. | R8: a gate names a window on eta's value, a margin ≥ 1.0 kcal/mol and a committed basis record; GFN2, experimental, figure-only and `known_mismatch` values never gate. | P0 |
| US-004 | As a user, I want eta's numbers next to the paper's. | R4: `case_comparison.json` + `comparison.csv`, byte-deterministic, a verdict per row. | P0 |
| US-005 | As TJ, I want the case to run exactly the paper's four structures. | R23, R13: seeds-only on all nodes; zero embeddings; plan digests of every committed plan unchanged. | P0 |
| US-006 | As TJ, I want the CPA case built from checked structures. | R10–R13: pins below; formula C63H52Br2NO4P; proton positions recorded; index orders named. | P0 |
| US-007 | As a user, I want a tutorial known to work. | R14–R15: the E2E runs every `sh eta-run` block verbatim; a changed command breaks the test. | P0 |
| US-008 | As TJ, I want a page per case. | R16–R17: comparison table, citation, licence facts, links to each node's views; 0 CSP violations. | P1 |
| US-009 | As the lead, I want one heavy slice, one TJ review and a verdict on real outcomes. | R18–R22. | P0 |

## 5. Technical Specifications

### Finding dispositions (red team 1C/4H/9M/6L; v0.10.2 triage)

| Id | Disposition |
|---|---|
| C-1 | Adopted. Selector kind `node_difference` over `nodes.g_hartree` (lists; `reporting.py:47-55`); `steps` dropped; a gated `missing` is a fail (G1 test). |
| H-1 | Adopted via Q-S2 A: R23 (slice 03). |
| H-2 | Adopted. A-1 neutral (O31–H13 1.020), TSs and B-1 N7–H13 (pins below). Active set keeps N7, H13, O31. PM2b + rule T9. |
| H-3 | Adopted via Q-S1 A: L3 21.9 `reported` with a confirmed `known_mismatch` check C2; the gate uses L3′ 22.01. L4 is `method: figure`, never gated directly; cross-check C3. |
| H-4 | Done before compile: PM1–PM3 ran on the precompute runner (§5 Measurements). PM2b is still owed. |
| M-1 | Adopted. A window bounds eta's value; the POLICY, tutorial and page call it "UMA reproducibility at the paper's structures" and show the literature delta beside it. L9/L10 (ΔE) are literature-only rows: `summary.json` has no E (`reporting.py:47-55`), so PM1's UMA ΔE is shown beside them in the tutorial, not compared. |
| M-2 | Adopted (wording rule; §6). |
| M-3 | Adopted, with the column-aware procedure (H-4 carry-in) and resolve's measured page ranges (they differ from the red team's: S74–S76, S138–S141, S206–S208, S335–S337). Plausibility check runs on the quantities present. |
| M-4 | Adopted. `signed_ddG_dagger_kcal_mol["minor_vs_major"]` = G_minor − G_major (two pathways, sorted names, `orchestrator/selectivity.py:145-148`); v0.10.2 uses `ss_vs_rr` through the same selector. |
| M-5 | Adopted. "SI text" defined; a `quote` is the one printed line holding the number; a "Third-party data" table in `docs/licence-inventory.md` (slice 04). |
| M-6 | Adopted. The tutorial's first block says "from a source checkout" and sets `$ETA_CASES`. |
| M-7 | Adopted (H-2 `standard_state_shift`, `kj_mol_to_kcal_mol`, `cycles` selector, `transcription.method`); Boltzmann averages named as a schema bump. |
| M-8 | Measured (PM2): per-TS wall 129–153 s on UMA. No keyed `hessian_refresh_steps` change. |
| M-9 | Adopted. Minima templates in AddHs(SMILES) order (`orchestrator/run_plan.py:266-286`); XYZ files stay byte-identical; index order named beside every index list. `bind_plan` test on both plans. |
| L-1..L-6 | Adopted (L-1 corrections in SOURCES; L-2 tutorial re-cites UMA, GFN2-xTB, ALPB; L-3 `casestudy` never imports `review`; L-4 `ee` with single members; L-5 unmapped SI TS is a v0.8.0 pattern; L-6 enum kept, POLICY says so). |
| v0.10.2 M-2 | MANDATORY carry-ins taken: seeds-only, `known_mismatch`, signed selector, list `node_difference`, H-4. OPTIONAL: H-1, H-2 and H-5 all taken (small, offline; H-5 removes per-family Python). H-3 dropped. |

### Resolved trade-off log

| # | Item | Decision | Why |
|---|---|---|---|
| T1 | Case | Falcone & Grayson 2021 full system, A-1, TS-1-major, TS-1-minor, B-1 (Q-D1 A) | Printed E/G/E_sp rows check every transcription; PM2 fits. |
| T2 | What gates | K1 ΔG‡(A-1→TS-1-major) and K2 ΔG(A-1→B-1) on UMA, windows on eta's value (Q-D3 A, M-1); selectivity reported | M06-2X gas sign is opposite to the SMD one. |
| T3 | Seeding | Seeds-only on all four nodes (R23); minima seeded from the SI XYZ; TSs unmapped from the SI geometry (v0.8.0 pattern) | "eta at the paper's structures". |
| T4 | Harness home | `eta_rxncat.casestudy` + `eta-rxncat case`; data in `tests/e2e/data/cases/<id>/`; tutorials in `docs/tutorials/` (Q-D5 A) | User-facing commands. |
| T5 | Comparison input | `summary.json` (v0.9.0) + the case manifest; runs matched by recomputed `plan_sha256` of the case plan | Reproducible from committed records. |
| T6 | Tutorial ↔ E2E | fenced `sh eta-run` blocks run verbatim | No second copy of the commands. |
| T7 | Literature format | `LiteratureValue` for new cases; `reference_values` and `TierAssertion` untouched | No rewrite of promoted tiers. |
| T8 | Slices | 7: 01 chore, 02 harness, 03 seeds/window, 04 data, 05 tutorial/page, 06 heavy, 07 verdict | C2 adds 01; seeds-only + window are product changes in five nodes, audited apart from the harness. |
| T9 | B-1 proton (H-2) | PM2b decides before slice 04 closes: if B-1's N7–H13 bond breaks or O31–H13 forms on UMA or GFN2 optimisation (`perceive_bonds` before/after), the case plans set the plan-wide `topology_policy: report` and K2 becomes report-only, both named in the early row for TJ's confirmation; otherwise `gate` and K2 gated | All-members-excluded is a host-fault stop, not a fall-through (`scheduler.py:502-515`). |
| T10 | GFN2 TS | GFN2 P-RFO from TS-1-major did not converge in four ~1650 s parts. The GFN2 plan keeps P-RFO's `max_wall_time_s` 1800 default (`optimize/prfo.py:241`); a GFN2 `ts_search_failed:*` outcome is recorded, its rows are `missing` (report-only, never fail), and it is a Known issue | GFN2 is report-only for cases (ADR-0047 gates tiers, not case rows); no budget raise. |
| T11 | Windows (R8) | window = [min(basis) − 1.5, max(basis) + 1.5] kcal/mol, rounded outward to 0.1; basis = the PM1 projection at the SI geometries and the PM2/PM2b full-pipeline value; margin 1.5 ≥ 1.0; TJ approves at Phase 3 | PM2 shows a 3.4 kcal/mol relaxation shift a PM1-only window would miss. K1 proposed [21.9, 28.4]. |
| T12 | C3 default trajectory | Polish list; not here | Needs `eta-view.js`; no slice touches the viewer JS; §3 forbids a JS change. |
| T13 | Q-V1 mechanism | R24 per-TS-node window, value in the plan (data), not code | Value-agnostic code lets slices 01–03 run before TJ answers. |
| T14 | Optional carry-ins | H-1, H-2, H-5 taken | Each is small and offline; H-5 makes v0.10.2+ data-only. |

### Requirements

**Chore (slice 01)**

- **R0 Ledger chore (C2).** Remove `spec/compiled/architecture.yml` from the `files:` of
  `eta_rxncat_cli`, `eta_rxncat_core`, `eta_rxncat_hw_probe`, `eta_rxncat_scaffold` and
  `eta_rxncat_store` with `python3 .agents/scripts/hyper_ledger.py ensure-node --id <node> --files
  <the node's current list minus that one path> --allow-shared`, one call per node, never a hand edit.
  Each node's glob count drops by exactly one; no other field changes. Proof: the dry run
  `python3 .agents/scripts/hypergraph_updater.py --from-diff 2f7b09c~1..2f7b09c --json` (the v0.9.0
  closing commit, a ledger + mission-files diff) lists the five nodes before the edit and none of them
  after (both without `--apply`).

**Harness and policy (slice 02)**

- **R1 Case manifest.** `CaseSpec` (§Contracts; frozen, `extra=forbid`, ADR-0003). `load_case(path)`
  resolves relative paths against the manifest's directory, refuses duplicate keys (the project YAML
  loader) and unknown fields, and embeds nothing.
- **R2 Structures.** `CaseStructure` per §Contracts; index lists name their order (`si` or `smiles`).
- **R3 `eta-rxncat case check CASE`.** Offline; exit 0 only if: the manifest loads; every file's
  sha256 matches; each XYZ parses and its element multiset equals the formula; charge parity is
  valid; every transcription pair is present and equal; every derived value recomputes through the
  closed formula set (nested, A1 G1) and matches its stated value within half the last digit of its
  `value` string; every check row (`checks_id`, A1 G2) recomputes to within half the last digit of
  the value it checks (the matching token of that row's quote, A1 b; never typed, never widened) or
  the checked row is a confirmed `known_mismatch`; the
  plausibility check holds on the quantities present (`|e_sp − e_opt| / |e_opt| < 0.005` and
  `0 < g_opt − e_opt < 2` Eh); every gate satisfies R8; every citation DOI is in README References.
  Failures print closed codes, one per line, exit 1.
- **R4 `eta-rxncat case compare CASE SUMMARY_JSON... --out DIR`.** For each `CaseComparison`: find
  the run whose `plan_sha256` equals the recomputed digest of the row's case plan (the
  `reporting.py:209-211` rule; `load_run_plan` then digest), evaluate the selector, compute
  `delta_kcal_mol` = eta − literature, assign `pass`/`fail` (gated rows only), `reported`, or
  `missing` (a gated `missing` is a fail). Writes `case_comparison.json` (canonical, sorted keys,
  floats by `report_text`, NaN refused) and `comparison.csv` (stdlib `csv`, `lineterminator="\n"`,
  fixed columns). Exit 0 when no gated row fails, else 1. Byte-equal across two writes and any order
  of SUMMARY_JSON arguments. `references`: the case citations, plus Grimme 2012 (DOI
  10.1002/chem.201200497) whenever a ΔG row is present.
- **R5 Classes.** `reported`, `derived`, `experimental`; no other; no value from memory or from a
  paper outside `citations`.
- **R6 Transcription (column-aware, H-4).** Every structure file and every printed value (each
  `SIEnergy`, each `reported` or `experimental` literature value) is transcribed twice, independently
  (a `derived` value is recomputed, never transcribed; A1 a): first by resolve (pins below), then by slice 04's builder without reading the
  first. Procedure, also written into POLICY.md: `pdftotext -bbox -f P -l P` per page of the record's
  page range; split words at the page mid-x (width / 2) into a left and a right column; group each
  column's words into lines by `yMin` (tolerance 2.0 pt), words in a line sorted by `xMin` and joined
  by one space; left-column lines before right-column lines; drop footer lines matching `^S\d+$`;
  then fixed regexes. Never `-layout` (it interleaves columns). A number parsed from a printed string
  maps U+2212 to `-`; a `quote` keeps the printed string, NFC-normalised, and its sha256 is of the NFC
  UTF-8 bytes. `transcription.method` is `text` or `figure`; a figure value needs both transcribers to
  read the same raster and a derived cross-check row.
- **R7 Derivations.** Closed formula set: `difference` (b − a), `g_sp_plus_corr` (E_sp + (G_opt −
  E_opt)), `e_opt_from_g` (G_opt − G_corr; H-1), `hartree_to_kcal_mol`, `kj_mol_to_kcal_mol`,
  `standard_state_shift` (Δn·RT ln(c·RT/p) with `eta_rxncat.thermo.constants` and the
  `orchestrator/reaction.py:81-86` rule; H-2), `er_to_ddg` (RT ln(major/minor), only with a printed
  temperature). Hartree → kcal/mol uses `HARTREE_KCAL_MOL` (`engines/units.py:11`). Derivations nest;
  every formula's inputs (order, unit), result and sign convention are fixed by the A1 formula table
  below, which is normative.
- **R8 Gates.** A row may gate only if: its literature value is `reported` or `derived`, never
  `experimental`, never `method: figure`, never `check_status: known_mismatch`; its
  `confirmation.status` is `confirmed` (else compare downgrades it to `reported` with code
  `unconfirmed_not_gated`); `engine_scope` is `uma` and the selector's level is not a GFN2 level
  (A1 e); a `sign` gate has a `basis` whose every value is non-zero with the literature value's sign
  (else `basis_outside_window`), and null `window_kcal_mol` / `margin_kcal_mol` (A1 d);
  a `window` gate has `window_kcal_mol` [lo, hi] on **eta's value**, `margin_kcal_mol ≥ 1.0` and a
  `basis` (committed record path + sha256) whose every basis value lies inside the window by at least
  the margin (ADR-0040). The window is TJ-approved at Phase 3.
- **R9 Citation.** Every case DOI is in README References and in the tutorial; the case page and
  `case_comparison.json` re-cite them; every ΔG adds Grimme 2012. DOIs come from the paper's own first
  page. The method papers (M06-2X, def2-TZVPP, SMD) are named as the paper's methods, not cited as
  References entries.

**Seeds-only and window (slice 03)**

- **R23 Seeds-only (Q-S2 A).** `ConformerOptions.seeds_only_bool: bool = False`
  (`conformers/options.py`) and `TSEnsembleOptions.seeds_only_bool: bool = False`
  (`core/selectivity_models.py:109-118`, plan-wide `RunPlan.ensemble_options`, `:283`). When true:
  `generate()` runs no ETKDG pass and returns exactly the validated seeds (no `EmbeddingFailedError`
  for zero embeddings; `conformers/generate.py:213-220`); the TS sampler runs no fragment embedding
  and no perturbation, and the search runs on the seed alone (`conformers/ts_sampler.py:320-388`,
  `orchestrator/ts_ensemble.py:565-575`). A seeds-only species binding without `seed_xyz` is refused
  at bind time with `seeds_only_without_seed:<node>`. Both fields are omitted from every dump and
  every stage key at their default (the C-1 wrap-serializer pattern, `core/run_plan_models.py:290-297`),
  so every committed plan's `plan_sha256` (`tests/unit/orchestrator/test_plan_digest_pins.py`) and
  every existing stage key stay byte-equal. A seeds-only seed that fails to converge leaves the node
  without a member: reported, never a fallback to embedding.
- **R24 Per-TS-node forming window (Q-V1, mechanism only).** `TSTemplateBinding.forming_window_angstrom:
  tuple[PositiveFiniteFloat, PositiveFiniteFloat] | None = None` (lo < hi;
  `core/run_plan_models.py:162-167`), omitted at `None` (C-1). When set it becomes that TS node's
  `TSValidationOptions.forming_distance_min_angstrom` / `forming_distance_max_angstrom` in every
  validation of the node (direct `TSRecipe.validation_options`, `orchestrator/ts.py:106`, and the
  ensemble and fallback paths). An element-pair table entry (`core/ts_models.py:229`) still wins for
  its pair (`forming_window_for`, `:274-287`). The value is plan data (slice 04, TJ's Q-V1 answer).

**Case data (slice 04)**

- **R10 Directory.** `tests/e2e/data/cases/cpa-aza-cope-falcone2021/`: `case.yaml`,
  `xyz/{A-1,TS-1-major,TS-1-minor,B-1}.xyz`, `plans/uma.plan.yaml`, `plans/gfn2.plan.yaml`,
  `graph/` (the ReactionGraph the plans bind), `SOURCES.md`. PM records in
  `docs/prd/v0.10.1/measurements/PM.json` (derived by `tests/e2e/derive_case_pm.py`, stdlib, from
  the precompute `result.json` files with their sha256s). Only the four XYZ and the cited printed values
  are committed (Q-D2 A).
- **R11 Transcription pins.** Slice 04 re-transcribes with R6 and must match the pins below byte for
  byte; a mismatch is stop-and-report. The checker compares against the mission's pins, never against
  the file's comment line.
- **R12 Declared graphs (M1).** A-1 and B-1: one component each, dot-disconnected SMILES from the SI
  geometry (`DetermineBonds(charge=0)` then `AssignStereochemistryFrom3D`); A-1 neutral acid
  (O31–H13), B-1 zwitterion (N7–H13⁺ / P–O⁻); `_check_seed` (`conformers/generate.py:138-183`) and
  `_check_atom_order` must accept them. If `DetermineBonds` fails, or the perceived bonds differ
  from the SMILES graph, stop and report; never hand-edit. TSs: active atoms SI order
  `[0, 1, 2, 5, 7, 10, 13, 31]` (the [3,3] chair C0, C1, C2, C5, N7, C10 plus H13 and O31);
  forming bonds `[[5, 10]]` only (the breaking C0–C1 moves out of phase and would fail
  `forming_bonds_in_phase`); order named beside every index list.
- **R13 Plans.** `uma.plan.yaml`: nodes A-1, TS-1-major, TS-1-minor, B-1; level `uma` (`uma_direct`
  opt + FD frequency; P-RFO for TSs) and a refinement level `gfn2_alpb_toluene` (GFN2 ALPB(toluene)
  single points on all four nodes, report-only); pathways `major` (TS-1-major) and `minor`
  (TS-1-minor) from A-1, `kind: ee`, single members; `seeds_only_bool: true` on every species binding
  and in `ensemble_options`; each TS binding `forming_window_angstrom` per Q-V1; `topology_policy` per
  T9. `gfn2.plan.yaml`: the same graph on `xtb_subprocess` GFN2, level `gfn2`. Both bind offline.

**Tutorial and page (slice 05)**

- **R14 Tutorial.** `docs/tutorials/cpa-aza-cope.md`: the reaction; why one step and four
  structures; the commands (`case check`, `run` on UMA, `summary`, `case compare`, `bundle`); how to
  read the comparison (the window is UMA reproducibility; the selectivity is reported because the
  gas-phase sign differs at these structures, −0.20, and among the SI's gas-lowest TSs, −2.48; the
  21.9 vs 22.01 known mismatch); PM1's UMA ΔE‡ beside L9; the citations (Falcone 2021, UMA, GFN2-xTB,
  ALPB, Grimme 2012). First block: "from a source checkout", sets `$ETA_CASES`. Runnable blocks fenced
  exactly ```` ```sh eta-run ````.
- **R15 Tutorial runner + E2E (H-5).** `tests/e2e/tutorial_runner.py`: `extract_blocks(md)` (order
  kept; refuses an unterminated fence and any other `eta-run` form) and `run_blocks(blocks, cwd,
  env)` (`bash -euo pipefail -c`, each exit recorded; refuses a block that `cd`s outside the scratch
  dir). `tests/e2e/test_case_studies.py`: one test id per `tests/e2e/data/cases/*/case.yaml`, engine
  markers from the case's plans (ADR-0019), `ETA_RXNCAT_ACCEPTANCE=1` makes skips fail; it runs the
  case's tutorial, then asserts `case_comparison.json` (every gated row present and `pass`, every
  reported row present). `tests/unit/test_tutorial_runner.py` proves offline, with a fake-engine plan,
  that a changed command, a non-zero exit and a gated `fail` each fail.
- **R16 RunData `case` section.** Optional `case: CaseView | None` (`case_id`, `title`, `citations`,
  `licence_note`, `rows` with `node_ids`), omitted when None; schema version stays 1 (ADR-0049); the
  lenient reader reads v0.7.0–v0.9.0 documents unchanged. `export_scheduler_run` (`review/export.py:1323`)
  gains keyword `case_comparison: Mapping[str, Any] | None = None` (a plain mapping; `review` never
  imports `casestudy`, L-3).
- **R17 Case page.** `_index_html` (`review/bundle.py:674`) gains a Python-rendered "Case study"
  section: the comparison table (quantity, eta value, literature value, class, locator, gate,
  verdict; ΔG rows carry the Grimme 2012 note; "eta favours the minor TS" in words when the signed
  value is negative), citations, licence facts, links to each node's existing structure, frequency
  and topology views. No JS change; CSP (`review/bundle.py:46-49`) byte-equal.

**Heavy E2E + Phase 3 (slice 06)**

- **R18 One heavy slice.** Runs `test_case_studies.py` for this case (the tutorial, UMA) and the GFN2
  plan, under SR-2, one engine per command, timeouts 2 × the summed PM2/PM2b walls of that plan (floor
  900 s, ceiling 5400 s; the proof shows the arithmetic). UMA first. Candidates to
  `tests/candidate_outputs/v0.10.1/`, committed alone (ADR-0027).
- **R19 Record + bundle (H-5).** `tests/e2e/acceptance_record_case.py --case <id> --version <v>` writes
  `docs/prd/v0.10.1/ACCEPTANCE_RESULT.json` from the junit and the comparison JSONs, fail-closed (the
  `acceptance_record_v090.py` refusal rules). One review bundle with the case page; its manifest is
  verified before the candidates-only commit.
- **R20 Phase 3 row body.** From the slice's own scratch outputs and the record, before the
  candidates-only commit: the comparison table; the windows for TJ's approval (T11); Q-V1's applied
  value; unconfirmed transcriptions; topology records for the four structures; GFN2 reported values
  and outcomes (T10); the ALPB(toluene) ΔΔG‡ beside the paper's 1.21. ΔG values re-cite Grimme 2012.

**Verdict (slice 07), after TJ's Phase 3 answer**

- **R21 Release files.** 0.10.1 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; README
  pitch/Features/Built line, a "Case studies" section linking the tutorial, References; CHANGELOG
  `[0.10.1]` with Known issues (T10, any Q-V1 note); DISCREPANCIES rows marked; verdict block from real
  suite runs (counts, skips; E2E skips = 0).
- **R22 Design export.** `python3 tools/publish_scrub.py export SRC DEST` of the archived Draft_PRD and
  RedTeam_Report (the archive paths are in this mission's NOTES.md) into `docs/prd/v0.10.1/design/`,
  one call per file; any PDF file name in the exported copies is replaced by its citation; scrub gate
  exit 0.

### Contracts (slices cite these by name)

- **`CaseSpec`** (`casestudy/models.py`, frozen, `extra=forbid`): `schema_version` (1), `case_id`
  (slug), `family` (`organocatalysis|nhc|ru|pd|rh_ir|ni`), `title`, `citations` (list[`Citation`]),
  `licence` (`LicenceNote`), `structures` (list[`CaseStructure`]), `literature`
  (list[`LiteratureValue`]), `comparisons` (list[`CaseComparison`]), `plans` (list[`CasePlan`]),
  `tutorial` (path).
- **`Citation`**: `key`, `text`, `doi` (required).
- **`LicenceNote`**: `article` (verbatim licence line), `article_locator`, `si` (verbatim or
  `"none stated"`), `verified_on` (date), `committed` (list of str).
- **`CaseStructure`**: `id`, `file`, `sha256`, `role` (`minimum|ts`), `formula`, `charge`,
  `multiplicity`, `si_locator` (page range, e.g. `S74-S76`), `smiles` (minimum), `index_order`
  (`si|smiles`), `active_atoms` (ts; sorted ints), `forming_bonds` / `breaking_bonds` (ts; sorted
  pairs), `si_energies` (list[`SIEnergy`]).
- **`SIEnergy`**: `id`, `quantity` (`e_opt|g_opt|e_sp|g_corr`), `level` (verbatim), `solvent`
  (verbatim or null), `value_hartree` (decimal string, A1 c), `quote` (the printed line), `locator`,
  `transcription` (`Transcription`, A1 h).
- **`LiteratureValue`**: `id`, `quantity` (`dG_dagger|ddG_dagger|dG_r|dE_dagger|ddE_dagger|er|ee|dr`),
  `value` (string, A1 c: a decimal `^-?\d+(\.\d+)?$` with ASCII `-`; for `unit: ratio` the printed
  `M:m` form, e.g. `97:3`), `unit` (`kcal_mol|kj_mol|ratio|percent`), `class`
  (`reported|derived|experimental`), `level`, `solvent`, `temperature_k` (float|null),
  `standard_state` (`1 atm|1 M|n/a`), `conformers` (str|null: the structures a per-conformer value
  belongs to), `source` (`Source`: `citation_key`, `locator`, `quote`; `quote` null exactly when
  `derived`, A1 a), `derivation` (`Derivation`; required exactly when `derived`), `check_only_bool`
  (default false), `checks_id` (str|null; required exactly when `check_only_bool`, A1 G2),
  `check_status` (`match|known_mismatch`, default `match`), `recomputed_value` (decimal string|null;
  required exactly when `known_mismatch`), `transcription` (`Transcription`|null; null exactly when
  `derived`), `confirmation` (`status` `unconfirmed|confirmed`, `confirmed_on`, `confirmation_ref`: a
  Phase 3 or early-row item label, never a queue id; required on every row).
- **`Transcription`**: `method` (`text|figure`), `sha256_a`, `sha256_b`.
- **`Derivation`** (A1 G1, G3): `formula` (the closed set), `inputs` (list[str | `Derivation`]; a str
  is an `SIEnergy.id` or a non-check `LiteratureValue.id`), `constants_source` (str|null; required
  exactly for `hartree_to_kcal_mol`, `kj_mol_to_kcal_mol`, `standard_state_shift`, `er_to_ddg`: the
  dotted names of the constants used), `delta_n` (int|null; required exactly for
  `standard_state_shift`). Frozen, `extra=forbid`. Arity, input units and result unit per the A1
  formula table; only the outermost result is in the row's `unit`.
- **`CaseComparison`**: `id`, `literature_id` (a non-check row whose `unit` is `kcal_mol` or `kj_mol`,
  A1 f), `plan` (a `CasePlan.id`), `selector` (`Selector`), `gate` (null | `Gate`: `kind`
  `sign|window`, `window_kcal_mol` [lo, hi], `margin_kcal_mol`, `basis` (`path`, `sha256`); `window`
  needs all three, `sign` needs `basis` and null window and margin, A1 d). `engine_scope` is the plan's
  engine.
- **`Selector`** (closed kinds): `node_difference` (`level_id`, `from_node_ids` list ≥ 1,
  `to_node_ids` list ≥ 1; value = (Σ `g_hartree`(to) − Σ `g_hartree`(from)) × `HARTREE_KCAL_MOL` from
  the `nodes` table rows of that level; any absent row → `missing`); `selectivity` (`column`
  `signed_ddG_dagger_kcal_mol`, `key` e.g. `minor_vs_major`); `cycle` (`cycle_id`, `column`
  `delta_g_rxn_kcal_mol|energetic_span_kcal_mol`).
- **`CasePlan`**: `id`, `engine` (`uma|gfn2`), `path`, `role` (`tutorial|harness`).
- **Codes** (closed): `sha256_mismatch`, `formula_mismatch`, `parity_invalid`, `transcription_unequal`,
  `transcription_missing`, `derivation_mismatch`, `check_mismatch`, `known_mismatch_unconfirmed`,
  `implausible_energy`, `gate_without_basis`, `gate_on_experimental`, `gate_on_gfn2`,
  `gate_on_figure`, `gate_on_known_mismatch`, `margin_below_1`, `basis_outside_window`,
  `doi_not_in_readme`, `manifest_invalid` (A1 g), `unconfirmed_not_gated` (compare-time),
  `quantity_missing` (compare-time), `plan_run_missing` (compare-time).
- **`case_comparison.json`** (`CASE_COMPARISON_SCHEMA = 1`): `schema_version`, `eta_version`,
  `case_id`, `case_sha256`, `summary_sha256s` (sorted), `rows` (sorted by `id`: `id`, `quantity`,
  `engine_scope`, `eta_value_kcal_mol`, `literature_value`, `literature_unit`, `delta_kcal_mol`,
  `class`, `locator`, `gate_kind`, `window_kcal_mol`, `verdict`, `code`), `references`.
- **`comparison.csv`** columns (fixed): `id, quantity, engine_scope, eta_value_kcal_mol,
  literature_value, literature_unit, delta_kcal_mol, class, locator, gate_kind, verdict, code`.
- **RunData `case`** (optional): `CaseView` = `case_id`, `title`, `citations`, `licence_note`, `rows`
  (comparison rows + `node_ids`).
- **Tutorial fence:** info string exactly `sh eta-run`.
- **Plan fields (slice 03):** `ConformerOptions.seeds_only_bool`, `TSEnsembleOptions.seeds_only_bool`,
  `TSTemplateBinding.forming_window_angstrom`; bind code `seeds_only_without_seed:<node>`.

### Contract amendment A1 (2026-12-03; slice 02 halted before code on G1–G3; rulings normative)

Scope: `casestudy` models, check and compare only (slice 02's node); slice 04 writes its rows to it.
No TJ decision is reopened (Q-S1, Q-S2 stand); nothing here needs TJ.

**A1 formula table** (the closed set; a str input's unit is `hartree` for an `SIEnergy`, the row's
`unit` for a `LiteratureValue`; a nested input's unit is its result unit; any arity or unit mismatch
is `manifest_invalid`; arithmetic in float64 from the strings):

| `formula` | `inputs` (exact order) | Input unit | Result unit | Result and sign |
|---|---|---|---|---|
| `difference` | `[a, b]` | both the same: `hartree`, `kcal_mol` or `kj_mol` | that unit | b − a (the quantity from a to b) |
| `g_sp_plus_corr` | `[e_sp, e_opt, g_opt]` | `hartree` | `hartree` | e_sp + (g_opt − e_opt) |
| `e_opt_from_g` | `[g_opt, g_corr]` | `hartree` | `hartree` | g_opt − g_corr |
| `hartree_to_kcal_mol` | `[x]` | `hartree` | `kcal_mol` | x · `HARTREE_KCAL_MOL` (`engines/units.py:11`) |
| `kj_mol_to_kcal_mol` | `[x]` | `kj_mol` | `kcal_mol` | x / `CAL_J` (`thermo/constants.py:34`, 4.184) |
| `standard_state_shift` | `[id]`: one str, a `LiteratureValue` in `kcal_mol` with `standard_state` `1 atm` or `1 M` | `kcal_mol` | `kcal_mol` | x + s · Δn · RT ln(c·RT/p) |
| `er_to_ddg` | `[id]`: one str, a `ratio` row printed `M:m` | `ratio` | `kcal_mol` | RT ln(M/m) |

- **`standard_state_shift` (G3).** Δn = `derivation.delta_n` = moles of products − moles of reactants
  (the sign of `orchestrator/reaction.py` `delta_n`). from = the input row's `standard_state`, to = this
  row's; equal or `n/a` is `manifest_invalid`. s = +1 for `1 atm` → `1 M`, −1 for `1 M` → `1 atm`
  (`reaction.py:127`: ΔG(1 atm) = ΔG(1 M) − Δn·shift). T = this row's `temperature_k` (required, equal
  to the input's); c = 1 mol/L, p = 1 atm, `R_GAS`, `ATM_PA`; the shift is
  `standard_state_shift_kcal_mol` or its identical expression (1.8943 at 298.15 K; the shift for
  Δn = 1).
- **`er_to_ddg`.** T = this row's `temperature_k`, required and equal to the `er` row's
  `temperature_k`, which must be non-null (a printed temperature). Result ≥ 0 when M ≥ m, the same
  sign as the `minor_vs_major` selectivity key (G(minor) − G(major), `selectivity.py:179-188`).

**G1 (nested derivations): adopted as recommended.** `Derivation.inputs: list[str | Derivation]`; a
nested derivation is the intermediate step and has no id; the unit enum is unchanged; only the
outermost result is in the row's `unit`. L3′ in `case.yaml` (`SIEnergy` ids are
`<structure id>.<quantity>`, with `_dbe` / `_tol` on `e_sp` for SMD dibutylether / toluene):

```yaml
derivation:
  formula: hartree_to_kcal_mol
  constants_source: eta_rxncat.engines.units.HARTREE_KCAL_MOL
  inputs:
    - formula: difference
      inputs:
        - {formula: g_sp_plus_corr, inputs: [A-1.e_sp_dbe, A-1.e_opt, A-1.g_opt]}
        - {formula: g_sp_plus_corr, inputs: [TS-1-major.e_sp_dbe, TS-1-major.e_opt, TS-1-major.g_opt]}
```

**G2 (check rows): adopted, and placement fixed.** `checks_id` is required exactly when
`check_only_bool`; the check row is `class: derived`; it names one `reported` or `experimental`,
non-check row. `check_status`, `recomputed_value` and `confirmation` for a known mismatch sit on the
**checked (reported) row**; the check row carries only its `value`, `derivation`, `checks_id` and the
fields every row carries. `case check` recomputes the check row's derivation and compares the
**recomputed value** with the checked row's `value`, at half the last digit of that `value` (A1 b).
The checked row's `match` with a disagreement is `check_mismatch`. Its `known_mismatch` passes only
when exactly one check row names it, `recomputed_value` equals that check row's `value` string and
`confirmation.status` is `confirmed`; else `known_mismatch_unconfirmed`. A `known_mismatch` whose check
in fact agrees is `check_mismatch` (a stale declaration). `gate_on_known_mismatch` reads the
comparison's literature row. A comparison never names a check row (`manifest_invalid`). In this case:
C1 checks L1, C1b checks L2, C2 checks L3 (L3: `known_mismatch`, `recomputed_value: "22.011"`,
confirmed, `confirmation_ref: Q-S1`), C3 checks L4.

**G3 (Δn): adopted** as `Derivation.delta_n`, with the table's inputs and sign conventions for every
formula.

**Smaller points a–g (each ruled), and h (added):**

- **a. Derived rows: default replaced.** A `derived` row has `source.citation_key` (the paper its inputs
  come from), `source.locator` (its inputs' locators, e.g. `SI S74-S76, S206-S208`), `source.quote:
  null` and `transcription: null`: it has no printed line, and its inputs are the transcribed values.
  `confirmation` is required on every row. A `reported` or `experimental` row has a non-null quote and
  transcription (else `transcription_missing`).
- **b. Two-number quotes: default adopted, code changed.** Tokenise the NFC quote with U+2212 mapped to
  `-` by `-?\d+(?:\.\d+)?`; the tolerance comes from the token equal to the row's `value` string; no
  equal token is `transcription_unequal` (the value disagrees with its own quote; not
  `check_mismatch`). The same holds for `SIEnergy.value_hartree` against its quote.
- **c. Digits: default replaced.** `value`, `recomputed_value` and `value_hartree` are YAML strings;
  a YAML number there is `manifest_invalid` (strict `str`). The tolerance is half of 10^−(digits after
  the point) of the string, so "-11.660" gives 0.0005, never the 0.005 of a float's repr.
- **d. Sign gates: default adopted.** A `sign` gate needs `basis` (path + sha256; the same JSON as a
  window basis) whose every value is non-zero with the literature value's sign, else
  `basis_outside_window`; non-null `window_kcal_mol` or `margin_kcal_mol` on a sign gate is
  `manifest_invalid`; no basis is `gate_without_basis`.
- **e. GFN2 levels: default adopted.** `gate_on_gfn2` also fires when the level the selector reads has
  an xtb engine in the row's plan (`load_run_plan`): `node_difference` → its `level_id`;
  `selectivity` → the plan's `gate_level_id`; `cycle` → the plan's `energy_level_id`. So K6
  (`gfn2_alpb_toluene` on the UMA plan) can never gate.
- **f. Units: default adopted.** A comparison against a `ratio` or `percent` row is `manifest_invalid`;
  a `kj_mol` literature value is converted by `CAL_J` for `delta_kcal_mol`, and the JSON keeps the
  printed value and unit.
- **g. Broken references: default adopted, with a code.** Duplicate ids (across `SIEnergy` and
  `LiteratureValue`), an unknown input, `checks_id`, `literature_id` or plan id, an input cycle, and an
  unreadable XYZ are load-time validation errors. `case check` prints the single closed code
  `manifest_invalid` (with the message on stderr) and exits 1; `case compare` exits 1 likewise.
- **h. `SIEnergy` transcription (added; same gap as G1).** The SI energies feeding every derived value
  had no dual-transcription record, so `SIEnergy` gains `transcription` (`Transcription`, required);
  `transcription_missing` / `transcription_unequal` apply to it as to a literature row.

### Case pins (resolve's first transcription, R6/R11; slice 04 must match byte for byte)

Sources: Falcone & Grayson, *Org. Biomol. Chem.* **2021**, *19*, 3656–3664, DOI 10.1039/d0ob02458a.
ESI file sha256 `5c23ac330ae1c27af58d510feeec2a4a954fbbf3bfb31dab22847be315ffb288` (465 pages);
article sha256 `993f5facc7f5292de54ad06acfa62677001cade2654d5514cb056dd5a8e39db7` (9 pages). Extracted
2026-12-03 by resolve with R6. SI page N is ESI PDF page N.

**XYZ format** (ASCII, `\n` line ends, trailing newline): line 1 `123`; line 2
`<Id> - Falcone & Grayson OBC 2021 SI p.<first>-<last> - M06-2X/6-31G* E = <E> G = <G> Hartree`
(`<E>`, `<G>` as printed with U+2212 mapped to `-`); then one line per atom `<El> <x> <y> <z>`,
single spaces, the SI's coordinate strings verbatim, in SI order.

| File (`xyz/`) | SI pages | E 6-31G* | G 6-31G* | E_sp SMD(dibutylether) | E_sp SMD(toluene) | Imag. / lowest | sha256 |
|---|---|---|---|---|---|---|---|
| `A-1.xyz` | S206–S208 | −8271.56668124 | −8270.684820 | −8277.54512916 | not printed | lowest 7.1455 | `2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507` |
| `TS-1-major.xyz` | S74–S76 | −8271.53713845 | −8270.650848 | −8277.51448188 | −8277.52146070 | 1; 200.9430i | `6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c` |
| `TS-1-minor.xyz` | S138–S141 | −8271.53796019 | −8270.651163 | −8277.51298199 | −8277.52003464 | 1; 109.7759i | `23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21` |
| `B-1.xyz` | S335–S337 | −8271.58987569 | −8270.703401 | −8277.56731784 | not printed | lowest 13.4590 | `2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2` |

All four: 123 atoms, C63H52Br2NO4P, the same element order. The printed lines read
`M06-2X/6-31G* Energy = −…`, `M06-2X/6-31G* Free Energy = −…`,
`M06-2X/def2-TZVPP-SMD(dibutylether) Energy = −…`, `M06-2X/def2-TZVPP-SMD(toluene) Energy = −…`,
`Number of Imaginary Frequencies = 1`, `Lowest Frequency = …`. Next records: TS-1-major-2,
TS-1-minor-2, A-2, B-2 (TS-1-major-2 is a near-duplicate; SOURCES says TS-1-major is used).

**Measured at the SI geometries** (resolve, `perceive_bonds`, SI order, 0-based): breaking C0–C1
(bonded in A-1, absent in B-1; 1.677 / 1.705 Å in TS-1-major / TS-1-minor); forming C5–C10 (absent
in A-1, bonded in B-1; 1.813 / 1.770 Å); proton H13: A-1 O31–H13 1.020, H13…N7 1.676; TS-1-major
N7–H13 1.031, H13…O31 1.867; TS-1-minor 1.032 / 1.855; B-1 N7–H13 1.078, H13…O31 1.540. [3,3] chair:
C5–C2–C0–C1–N7–C10.

**Article and figure quotes (canonical strings, NFC, superscripts inline):**

| Id | Locator | Quote | Method |
|---|---|---|---|
| L1, L2 | article p. 3658 | `TS-1-major was found to be 1.21 kcal mol−1 and 1.26 kcal mol−1 lower in energy in toluene and dibutylether` | text |
| L3 | article p. 3658 | `obtained activation barrier of 21.9 kcal mol−1` | text |
| L4 | SI Fig. S1, p. S2 | `-11.0` (B, in the raster) | figure |
| L8 | article Table 1, p. 3657 | `3 2j 4j MTBE 75% 97 : 3` | text |
| licence | article p. 3656 | `Licensed under CC-BY 3.0` | text |

### Literature values for the case (kcal/mol; `HARTREE_KCAL_MOL`; resolve's arithmetic, which the harness recomputes)

| Id | Quantity | Value | Class | Conformers / level | Gate? |
|---|---|---|---|---|---|
| L1 | ΔΔG‡ (minor − major), SMD dibutylether | 1.26 | reported | M06-2X/def2-TZVPP-SMD//6-31G* | no (T2) |
| L2 | ΔΔG‡ (minor − major), SMD toluene | 1.21 | reported | same | no |
| L3 | ΔG‡ A-1 → TS-1-major | 21.9 | reported; `known_mismatch` (C2) | SMD dibutylether | never |
| L3′ | ΔG‡ A-1 → TS-1-major | 22.011 | derived, `g_sp_plus_corr` + `difference` | SMD dibutylether | K1 input |
| L4 | ΔG A-1 → B-1 | −11.0 | reported, `method: figure` | SMD dibutylether | never |
| L4′ | ΔG A-1 → B-1 | −11.029 | derived | SMD dibutylether | K2 input |
| L5 | ΔΔG‡ (minor − major), gas | −0.198 | derived | M06-2X/6-31G* gas at A-1/TS-1-major/TS-1-minor/B-1 | no |
| L6 | ΔG‡ gas | 21.318 | derived | same | no |
| L7 | ΔG A→B gas | −11.660 | derived | same | no |
| L8 | er (2j, MTBE) | 97:3 | experimental | temperature not printed: no `er_to_ddg` | never |
| L9 | ΔE‡ gas | 18.538 | derived, literature-only | same | no row |
| L10 | ΔΔE‡ (minor − major), gas | −0.516 | derived, literature-only | same | no row |
| C1 | check L1 | 1.2592 | check (tolerance 0.005) | match | — |
| C1b | check L2 | 1.2129 | check (0.005) | match | — |
| C2 | check L3 | 22.011 vs 21.9 | `known_mismatch`, TJ-confirmed (Q-S1) | — | — |
| C3 | check L4 | −11.029 | check (0.05) | match | — |

Each C row is `check_only_bool: true` with `checks_id` the L row it checks (A1 G2). Every `value` is
written as the string printed in this table (ASCII `-`; A1 c). Recomputed in float64 with the code's
constants at compile: L3′ 22.010830, L4′ −11.028623, C1 1.259179, C1b 1.212850 (inside its own
0.00005 by 3×10⁻⁷), all inside their stated digits.

**Comparisons:** K1 ΔG‡ `node_difference` uma [A-1] → [TS-1-major] vs L3′, `window` (T11; proposed
[21.9, 28.4]); K2 ΔG [A-1] → [B-1] vs L4′, `window` from PM2b by T11 (or report-only per T9); K3
`selectivity` `minor_vs_major` vs L1 and K3g vs L5 (reported); K4/K5 ΔG‡ / ΔG vs L6 / L7 (reported);
K6 ΔΔG‡ `node_difference` `gfn2_alpb_toluene` [TS-1-major] → [TS-1-minor] vs L2 (reported); G-rows
K1g–K5g on the GFN2 plan (reported).

### Measurements (pre-build; precompute runner, eta `e946532`, records under
`<home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/`)

Inputs: the runner's v0.10.1 XYZs are coordinate-identical to resolve's transcription (element
order equal, max |Δ| 0.0 Å on all four), so the records apply to the pins.

- **PM1 UMA at the SI geometries** (uma-s-1p2p1, FD Hessian, 1 M, 298.15 K): E (Eh) A-1
  −8277.254503, TS-1-major −8277.219739, TS-1-minor −8277.215744, B-1 −8277.271421. ΔE‡ 21.82, ΔG‡
  23.42 qRRHO / 23.32 RRHO; ΔΔ(minor − major) E +2.51, G +2.64 / +2.67; ΔE(A→B) −10.62, ΔG −9.10 /
  −8.71. Minima: no mode below −20 cm⁻¹ (lowest 17.3 / 20.7); |F|max ≈ 0.012 Eh/Bohr (not stationary
  on UMA). TSs: one mode below −50 (−281.4 / −236.9 cm⁻¹). Walls 36–48 s, peak VRAM ≤ 0.58 GB.
- **A2 at the literature TSs** (resolve, offline, `validate_transition_state` on the stored PM1
  Hessians; active `[0,1,2,5,7,10,13,31]`, forming `[[5,10]]`): TS-1-major KE fraction 0.943, overlap
  0.708, in phase, d 1.813 Å; TS-1-minor 0.937, 0.649, in phase, 1.770 Å. Both fail only
  `forming_distance_out_of_window` (default C–C [1.90, 2.90]) → Q-V1.
- **PM2 timing** (UMA): A-1 minimum converged, 61 steps, search 32.0 s, wall 55.7 s, peak VRAM
  597,849,088 B, max RSS 5.39 GB; perceived bonds unchanged, O31–H13 1.024 after. TS-1-major P-RFO
  converged, 31 steps, 38 gradients, 7 Hessians (6 refreshes), search 129.1 s, wall 153.0 s, VRAM
  571,610,112 B, RSS 5.37 GB; final ν −229.1 cm⁻¹, d(C5–C10) 1.725 Å, overlap 0.511, passes A2 with
  [1.55, 2.55]. Full-pipeline ΔG‡ (both optimised, qRRHO) **26.86**, ΔE‡ 25.31. GFN2: A-1 minimum
  converged (52 steps, wall 155 s, RSS 0.76 GB); TS-1-major P-RFO `ts_search_failed:wall_time_exceeded`
  in each of four ~1650 s parts (|g|max 1.7→1.2 × 10⁻⁴ Eh/Bohr), RSS 0.71 GB (T10).
- **PM3 GFN2 ALPB(toluene) − gas** at the SI geometries: TS-1-major −57.23, TS-1-minor −56.84, A-1
  −54.06, B-1 −58.49 kcal/mol; GFN2 ΔΔE(minor − major) gas +1.36, ALPB +1.75 (report-only, vs L2 1.21).
- **PM2b (owed; the lead queues it on the precompute runner):** UMA minimum of B-1 and GFN2 minimum of
  B-1 (each with `perceive_bonds` before/after and N7–H13 / O31–H13), UMA P-RFO of TS-1-minor (wall,
  VRAM, final ν, d(C5–C10)). Slice 04 commits PM1/PM2 (+PM2b) records and applies T9/T11; if PM2b has
  not landed when slice 04 is otherwise done, slice 04 stops and reports.

**In-slice (offline):** M1 (slice 04, R12).

### Blast radius (measured: `hyper_ledger.py impact --files` at `2f7b09c`)

Start nodes: `eta_rxncat_cli`, `eta_rxncat_conformers`, `eta_rxncat_core`, `eta_rxncat_review`,
`eta_rxncat_scheduler`, `eta_rxncat_selectivity`, `eta_rxncat_species_runner` (files `cli.py`,
`review/{run_data,export,bundle}.py`, `conformers/{options,generate,ts_sampler}.py`,
`core/{selectivity_models,run_plan_models,ts_models}.py`,
`orchestrator/{species,ts_ensemble,ts,scheduler,run_plan}.py`). Blast radius: those plus
`eta_rxncat_energetic_span`, `eta_rxncat_engines`, `eta_rxncat_enumerator`, `eta_rxncat_integration`,
`eta_rxncat_mapping`, `eta_rxncat_optimize`, `eta_rxncat_reporting`, `eta_rxncat_store`,
`eta_rxncat_thermo`, `eta_rxncat_topology_audit`. Unmapped: none.

New node (added at compile with `hyper_ledger.py ensure-node`): `eta_rxncat_casestudy`
(`src/eta_rxncat/casestudy/**`, `tests/unit/casestudy/**`; depends on core, engines, thermo,
reporting, scheduler). `review` does not depend on it (L-3).

| Area | Files | Change | Slice |
|---|---|---|---|
| ledger | `spec/compiled/architecture.yml` (five nodes' `files:`) | chore | 01 |
| casestudy, cli | `casestudy/{__init__,models,derive,check,compare}.py` (new), `cli.py` (`case`) | new | 02 |
| docs | `docs/case-studies/POLICY.md` | new | 02 |
| conformers, core, orchestrator | `conformers/{options,generate,ts_sampler}.py`, `core/{selectivity_models,run_plan_models}.py`, `orchestrator/{run_plan,species,ts_ensemble,ts,scheduler}.py` | additive, digest-neutral | 03 |
| case data | `tests/e2e/data/cases/cpa-aza-cope-falcone2021/**`, `docs/prd/v0.10.1/measurements/**`, `docs/licence-inventory.md`, README References | data | 04 |
| review, tests, docs | `review/{run_data,export,bundle}.py`, `review/schema/run_data.v1.schema.json`, `tests/e2e/{tutorial_runner,test_case_studies}.py`, `docs/tutorials/cpa-aza-cope.md` | additive | 05 |
| tests/docs | `tests/e2e/acceptance_record_case.py`, `docs/prd/v0.10.1/**`, candidates | heavy run | 06 |
| release | `pyproject.toml`, `__init__.py`, `uv.lock`, README, CHANGELOG, DISCREPANCIES, design export | verdict | 07 |

### Execution checklist (build order; one slice at a time, each separately audited)

| Slice | Name | Heavy? | Depends on | TJ needed |
|---|---|---|---|---|
| 01 | ledger-architecture-path-chore | no | — | — |
| 02 | casestudy-harness-policy | no | 01 | — |
| 03 | seeds-only-ts-window | no | 01 | — |
| 04 | cpa-case-data | no | 02, 03, PM2b | Q-V1 value; writes the early transcription row (Q-D4) |
| 05 | tutorial-case-page | no | 02, 04 | — |
| 06 | case-e2e-phase3 | **yes** (only heavy slice) | 04, 05, Q-V1 answered | writes the Phase 3 row body |
| 07 | verdict | no | 06 + TJ Phase 3 | Phase 3 |

**Critical path:** compile → 01 → 02 → 03 → 04 (PM2b + Q-V1) → 05 → 06 → TJ Phase 3 → 07.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
  without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
  carry no queue ids, seat addresses or home paths. No PDF, no PDF file name, no SI text: "SI text" is
  prose, tables beyond the cited rows, and figures; a `quote` is the one printed line holding the
  number.
- **SR-2 Heavy runs** (slice 06, resolve's PMs and their audits only). Every heavy command goes through
  the shared first-come line: `hacf-host.py job run --rig eta-rxncat-hacf --ram-mb <N> -- bash -c
  '<host check> && <command>'`. The host check runs first inside the slot; a refusal is reported, not
  looped on; exit 75 means busy, re-submit, never a verdict. **UMA: `--ram-mb 6144`, 8 GiB
  `MemAvailable` floor (TJ C1, from v0.10.1).** GFN2: `systemd-run --user --scope -p MemoryMax=3G -p
  MemorySwapMax=0`, 6 GiB floor. (DFT `MemoryMax=6G`, 8 GiB floor: not used.) A cap kill or timeout is
  stop-and-report; never lower a floor, never retry larger. `TMPDIR` on disk, scratch cwd,
  `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (without it the xtb E2E silently skips).
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates committed
  alone and checked with `git show --stat`; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free compared lists; tolerances measured (R8, T11); doc
  claims derived from records; host-check output retained; digest-neutral additive plan fields
  (v0.9.0 C-1); contracts exactly as §Contracts names them; `uv run --no-sync` for test runs.
- **SR-5 Process.** Task 1 `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`);
  `hypergraph_updater.py --from-diff <start> --apply` **once** after the commit (re-index first; a
  rerun needs `git restore spec/compiled/architecture.yml` and a disclosure); never edit
  `architecture.yml` by hand; ruff format oracle only `uv run ruff format --check . --extend-exclude
  spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named
  files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md`, TJ's open C4); no push, tag or
  promote; never touch older missions or `PRDs/`; no new dependency; never a bare `uv sync` on the
  main checkout (only `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`). Commit under the
  machine's git identity, ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) ·
  model <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (version from
  `.agents/hacf-manifest.json` at commit time); no co-author trailer; never `--no-verify`. Ledger
  description cap 2000 chars (compress above 1700).
- **SR-6 Citations.** Any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497; every
  paper relied on is in README `### References` and re-cited in the tutorial and E2E docs; verified DOIs
  only; `tests/unit/test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a black
  box through eta's wrapper.

### Discrepancies (slice 02's `docs/prd/v0.10.1/DISCREPANCIES.md`)

| Id | Draft / plan | Real code or data | Resolution |
|---|---|---|---|
| DV-01 | selector table `steps`; ΔG‡/ΔG_r "in summary.json" | tables `nodes, cycles, selectivity, topology, candidates` (`reporting.py:46-106`) | `node_difference` (C-1) |
| DV-02 | ΔE rows compared | no E in `summary.json` or `SchedulerRun` | L9/L10 literature-only; PM1 ΔE in the tutorial |
| DV-03 | "plans set v0.8.0's stall budget/cap" | no RunPlan field; module constants (`_geometric_worker.py:61,64`) | sentence dropped |
| DV-04 | `topology_policy: report` "for the node" | plan-wide `RunPlan.topology_policy` (`run_plan_models.py:288`) | T9 |
| DV-05 | constants "from `eta_rxncat.thermo`" | `HARTREE_KCAL_MOL` in `engines/units.py:11` | R7 cites it |
| DV-06 | SI pages S74, S139, S206, S335 (single) | S74–S76, S138–S141, S206–S208, S335–S337 | pins |
| DV-07 | "63 TS conformers" | article: 31 + 32 TSs located; SI: 9 + 8 full-system TS-1 records | SOURCES |
| DV-08 | `no_intact_member` | not in `src`; an all-excluded species raises `SpeciesEnsembleEmptyError` and stops the node (`scheduler.py:502-515`) | T9 |
| DV-09 | the C–C forming window | default [1.90, 2.90]; the case TSs are 1.73–1.81 Å | Q-V1, R24 |

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

- **Literature-value policy (ADR-0078, PROPOSED):** values enter only as `LiteratureValue` records of class reported,
  derived or experimental, dual-transcribed column-aware with a verbatim quote and page-range locator,
  TJ-confirmed; only confirmed text-method reported/derived values that are not known mismatches gate,
  only on UMA, only on eta's value with a measured window basis and a ≥ 1 kcal/mol margin.
- **Case-study shape (ADR-0079, PROPOSED):** a family is a case directory (manifest schema 1, structures, plans, SOURCES), a
  tutorial whose `sh eta-run` blocks one parametrized E2E runs verbatim, and a case page from the
  RunData `case` section; large catalyst complexes run seeds-only.

### Dependencies

Runtime unchanged. Engines: `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 with ALPB. Inputs:
v0.9.0's `summary.json`, topology audit, views and acceptance pattern; v0.8.0's scheduler and
selectivity; Falcone & Grayson 2021 (article + ESI, TJ's planning copies, never committed).

## 6. Negative Constraints

- **DO NOT** gate the enantioselectivity, any experimental value, any GFN2 value, any unconfirmed
  transcription, any `known_mismatch` value or any figure-only value.
- **DO NOT** type a tolerance without a committed measurement basis; never tune a window to pass.
- **DO NOT** call a conformer-specific gas value "the gas-phase" value.
- **DO NOT** take a number from memory, from a paper outside the manifest, or from Wang 2020.
- **DO NOT** commit a PDF, SI text, a PDF file name, a figure image, or any SI structure beyond the four.
- **DO NOT** hand-edit a declared SMILES, a proton position or an index list to make M1 pass.
- **DO NOT** run a conformer search of the CPA complex or embed it with ETKDG.
- **DO NOT** change an existing plan's digest or stage keys; seeds-only and the window are opt-in.
- **DO NOT** add a dependency, JS, a CSP change, or a non-additive RunData field.
- **DO NOT** change v0.4.0 `reference_values` or v0.9.0 `TierAssertion`.
- **DO NOT** run any heavy command outside slice 06 and resolve's measurements; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote a candidate.
- **DO NOT** open Eta_Scripts/nMap; **DO NOT** edit `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| TJ picks Q-V1 B or C | low | R24 replanned or K1 cannot pass | Replan before slice 04's plans; slices 01–03 unaffected except R24 |
| B-1's proton moves on optimisation (H-2) | medium | node stops under `gate` | PM2b + T9 rule |
| UMA-opt TS overlap 0.511 barely above 0.50 | medium | TS-1-major identity flaps | PM2b measures TS-1-minor; a failure is reported in Phase 3, never a threshold change |
| GFN2 TSs do not converge (T10) | high | GFN2 TS rows `missing` | report-only, Known issue |
| PM2b not run by slice 04 | medium | slice 04 stalls | the lead queues PM2b now (~10 min host time) |
| Seeds-only breaks a default path | low | digest or key drift | digest-pin and stage-key equality tests (G3) |
| Tutorial blocks brittle | medium | E2E red for doc reasons | R15 offline runner tests |
| Scrub gate catches SI names or home paths | medium | push blocked | SR-1; SOURCES cite DOI + page only |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G0 | The five nodes' `files:` lack `spec/compiled/architecture.yml`; glob counts −1 each; the dry updater run lists none of them after, all five before; `hyper_ledger.py validate` ok. |
| G1 | A synthetic case loads; each closed code fires from one mutated manifest; compare byte-identical across two writes and both argument orders; a gated `missing` fails; a Δn ≠ 0 row and a `cycle` row work. |
| G2 | `case check` refuses each gate violation (basis, experimental, gfn2, figure, known mismatch, margin, outside window) and unequal/missing transcriptions; compare downgrades an unconfirmed gate. |
| G3 | Seeds-only fake-engine runs make zero embedding calls and return exactly the seeds; every committed plan's digest unchanged; existing stage keys byte-equal; window override reaches every validation of the node. |
| G4 | `eta-rxncat case check tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml` exits 0; the transcriptions equal the pins; C1, C1b, C3 match within half the last printed digit; C2 a confirmed known mismatch (21.9 printed, 22.01 recomputed); both plans bind offline. |
| G5 | Offline tutorial-runner tests pass; v0.7.0–v0.9.0 RunData read unchanged; 0 CSP violations. |
| G6 | Slice 06: skips = 0; K1 (and K2 unless T9 made it report-only) present and `pass`, or TJ's Phase 3 ruling applies; `ACCEPTANCE_RESULT.json` fail-closed; Phase 3 row body written. |
| G7 | 0.10.1 everywhere; CHANGELOG; DISCREPANCIES marked; `publish_scrub.py` exit 0; design export present. |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.1.1 | slices/01-ledger-architecture-path-chore | Remove spec/compiled/architecture.yml from the files of the cli, core, hw_probe, scaffold and store ledger nodes through hyper_ledger.py ensure-node, and show with a dry updater run that a ledger-only diff no longer flags them. |
| OPR.0.10.1.2 | slices/02-casestudy-harness-policy | Add eta_rxncat.casestudy with the strict case.yaml schema 1 models, closed formulas and selectors, case check and case compare, the eta-rxncat case commands, POLICY.md and DISCREPANCIES.md, proven offline on synthetic cases. |
| OPR.0.10.1.3 | slices/03-seeds-only-ts-window | Add an opt-in digest-neutral seeds-only setting to the species conformer pool and the TS ensemble search and an optional per-TS-node forming-distance window that reaches every validation of the node, with every committed plan digest and default stage key unchanged. |
| OPR.0.10.1.4 | slices/04-cpa-case-data | Re-transcribe the four Falcone and Grayson 2021 SI structures and cited values byte-equal to the mission pins and build the case directory, seeds-only UMA and GFN2 plans, SOURCES, PM record, licence rows, README References and the early TJ transcription row body, with case check green. |
| OPR.0.10.1.5 | slices/05-tutorial-case-page | Write the CPA 2-aza-Cope tutorial, the tutorial runner and one parametrized case E2E over every case directory, and add the optional RunData case section and a Python-rendered case-study section in the review bundle, proven offline. |
| OPR.0.10.1.6 | slices/06-case-e2e-phase3 | Run the CPA case tutorial on UMA and the GFN2 case plan as the release's only heavy slice, commit candidates alone, build the review bundle with the case page, write the acceptance record fail-closed with the parametrized recorder, and write the Phase 3 row body from this slice's own outputs. |
| OPR.0.10.1.7 | slices/07-verdict | After TJ's Phase 3 answer, set version 0.10.1, write the CHANGELOG with Known issues and the README case-studies section and references, mark DISCREPANCIES, export the scrubbed design documents and close on a verdict from real suite runs. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
