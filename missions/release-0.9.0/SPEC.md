---
id: OPR.0.9.0
mission: release-0.9.0
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope mission create)"
created: "2026-12-01"
intent: "eta v0.9.0: a covalent topology audit on every optimized structure (spectator and ligand bonds diffed against the start), deterministic CSV/JSON summary reports with candidate ranking and an eta-rxncat summary command, topology and conformer views in the review bundle, the Tier 5 proline aminoxylation fixtures with an eta-computed cycle, and one five-tier E2E harness that re-runs Tiers 1-5 through the v0.8.0 scheduler."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0007, ADR-0013, ADR-0014, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.9.0 — Covalent Topology Audit, Summary Reports, Bundle Views & the Five-Tier Human-Fixture E2E Harness

## Intent

eta v0.9.0: a covalent topology audit on every optimized structure (minima gated per conformer member
against the declared SMILES graph, TS samples recorded only), deterministic `summary.json` + CSV
reports with a stated candidate ranking and an `eta-rxncat summary` command, topology, conformer and
frequency mode-table views in the review bundle, the Tier 5 proline α-aminoxylation fixtures
(dual-transcribed from the Cheong & Houk 2004 SI) with eta's first computed (minimal one-pair)
catalytic cycle, and one five-tier E2E harness that re-runs Tiers 1–5 through the v0.8.0 scheduler.

**Base (stacked versions, TJ 12-01 "B: Stacked versions (Rec)").** Stacked on v0.8.0 `35175bb`
(`feature/eta-rxncat-v0.8.0` HEAD; every v0.8.0 slice except 17 audited). **Final base = the v0.8.0
release sha, merged into `feature/eta-rxncat-v0.9.0` by the lead (merge, never rebase) before
v0.9.0's verdict (slice 07).** Slice 07 refuses to start until `git merge-base --is-ancestor
<v0.8.0 release sha> HEAD` exits 0 and v0.8.0 is on `origin/main`. Every code fact below was
re-verified at `35175bb` (resolve, 2026-12-01); a slice that finds a cited line moved re-derives it
from the file and says so in its proof. Version files at `35175bb` say 0.7.1; v0.8.0's slice 17 bumps
them to 0.8.0 and they arrive here with the merge, so slice 07 bumps from 0.8.0.

**Inputs (sha256 checked by resolve before compile):** Draft_PRD `7391d163…3bd1` (architect, rev 1);
RedTeam_Report `b6240303…d239` (1C/5H/8M/6L); amendment 1 `6c631e1a…5f94` (TJ's Q-C1..Q-C7);
amendment 2 `96a35912…051d` (TJ's Q-R1, Q-R2); amendment 3 (lead addendum on the resolve row, TJ's
v0.8.0 batch Part C). The Draft and Red Team report are archived by this compile; the design export of
both is slice 07's (R27).

**Lore.** `hyper_lore.py list --json` (2026-12-01): 73 nodes. CANON binds; PROPOSED (all
`origin: agent`) is context. This mission obeys every CANON node; the ones it leans on are in
`lore_refs`: ADR-0003, ADR-0007, ADR-0013, ADR-0014, ADR-0019, ADR-0027, ADR-0035 (TS identity is the
imaginary mode, not perceived connectivity, so the audit never gates a TS), ADR-0036 (one perceiver),
ADR-0040 (pre-build UMA go/no-go: projected ΔG‡ = UMA ΔE‡ + UMA quasi-RRHO, 1 kcal/mol margin, A2 at
the literature TS), ADR-0047 (GFN2 gates convergence/modes/identity; UMA also the windows), ADR-0049
(RunData v1, additive keys keep the version).

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Go | advisor relay `<queue-item>` | "Let me know how we can accelerate the ETA work. I'd like to build as many of the versions as possible before the end of the week usage reset" + "Plan next while building" | Few, large slices; one heavy slice, late. |
| Stacked | `<queue-item>` (12-01) | "B: Stacked versions (Rec)" | Base paragraph above; slice 07's merge gate. |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." | No new dependency (RDKit, numpy, stdlib `csv`/`json` only). |
| Q-E1 = A | 11-23 | "Q1. A" | Each tier's physics in its own version; the harness runs all five at v0.9.0. |
| Q-E3 = B | 11-23 | "Q3. B, but these may need updating as we define the YAML/JSON format." | Tier 5 written in graph schema 1 + RunPlan schema 1; TJ's builder YAML is reference only. |
| Q-E4 = A | 11-23 | "Q4. A but the files attached can be used as reference." | Index fixes `[1,2,3,5]` and `[0,1,3,5,11]` stand; 37-atom TSs from the SI. |
| Q-E5 = C | 11-23 | "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become standard." | Literature windows gate UMA, not GFN2 (ADR-0047). |
| Q-B2 = A | v0.8.0 | "…The computed cycle waits for v0.9.0." | Tier 5 is eta's first computed cycle (R15, M-1 wording). |
| Q-C1 = B | `<queue-item>` | "B: eta computes it (Recommended)" | R15: eta computes the closing minima. |
| Q-C2 = B | `<queue-item>` | "B: Leave it out (Recommended)" | The PhNO-dimer pathway is out of scope. |
| Q-C3 = A | `<queue-item>` | "A: Run unmapped (Recommended)" | Dimethylamine enamine + TS O-13/N-14 in Tier 5, unmapped; Tier 5 also asserts the N-major inversion (UMA only). |
| Q-C4 = A | `<queue-item>` (advisor, delegated) | A | Minima gated per conformer member (R3). |
| Q-C5 = B | `<queue-item>` | "B: All three" | Topology, conformer **and** frequency views; narrowed by Q-R2. |
| Q-C6 = A | `<queue-item>` (advisor, delegated) | A | Ranking by declared objective (R10, defined per M-4d and T11). |
| Q-C7 = A | `<queue-item>` | "A: GFN2 + UMA, all 5 (Recommended)" | Ten tier × engine runs (R18, R19, R23). |
| Q-R1 = A | `<queue-item>` | "A: Check direction only (Recommended)" | If PM1 projects a gap inside the margin, the UMA row asserts only the direction (O-major proline, N-major dimethylamine); sizes reported beside literature 2.5 and −3.7, ungated, Grimme 2012 cited. If PM1 clears the margin, the window stands (R19). |
| Q-R2 = C | `<queue-item>` | "C: Table only for now" | **Mode table only**; no spectrum or stick plot in v0.9.0 (eta stores no intensities). |
| Part C (amendment 3) | v0.8.0 batch, `<queue-item>` | "A: Keep it (Recommended)" | Keep the stalled-conformer retry (a conformer whose `reoptimize` stalled is retried by a later `single_point` level; stalls are not cached); **doc note only**, slice 07 (R28). |
| Tier 5 early row | `<queue-item>` (12-01) | Decision 1 "C: Run both"; Decision 2 "A: All correct (Rec)" | N-14 runs as a fifth TS node, reported only; N-14′ stays the N pathway. Slice 05 writes it into the t5 plans; slice 06 runs it. Transcription, active sets, forming bonds, the H 34 → 36 remap and the 37-atom O-Anti file are confirmed (R31 closed). |
| Tier 5 PM1, Decision 2 | `<queue-item>` (12-01) | "A: Default per element pair (Rec)" | Slice 08: a core default forming-distance window per forming-bond element pair (T14). Decision 1 (proline on UMA): see the next row. |
| Tier 5 Decision 1 | `<queue-item>` (12-02, after the O-Anti-10 DFT result) | "A: Report-only (Rec)" | Proline O/N is reported, never gated, on UMA (and GFN2); the dimethylamine pair stays gated on UMA (T16, R19 T5). |
| Citations | standing | cite every paper in README References and again in the integration/E2E docs and tutorials; verified DOIs only; any ΔG shown cites Grimme 2012 (DOI 10.1002/chem.201200497) | R16, R26, SR-6. |
| Publish rule | 12-01 | committed files pass `python3 tools/publish_scrub.py` (exit 0, no baseline raise without a lead ruling); proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`; commit messages carry no queue ids, seat addresses or home paths; the verdict exports a scrubbed Draft_PRD + RedTeam_Report into `docs/prd/v0.9.0/design/` | SR-1, R27. |
| Heavy-run rule | standing + 12-01 | blocking host check in its own call; UMA 12 GiB floor; GFN2 `MemoryMax=3G`, 6 GiB floor; DFT `MemoryMax=6G`, 8 GiB floor; a cap kill is stop-and-report; never lower a floor; eta gets the host first; announce each heavy run | SR-2. No DFT in this release. |

## 1. Introduction & Goals

**Problem.**
- **No topology check on minima.** TS samples already have whole-graph gates (`connectivity_changed`
  `orchestrator/ts_ensemble.py:606-607`, `bond_changed:ts` `:599`, `bond_changed:pre_relax` `:575`,
  `seed:bond_changed:ts` `:482`; `seed:bond_changed:pre_relax` `orchestrator/ts_fallback.py:385`). The
  species path (`orchestrator/species.py`) never compares an optimized member's graph with its
  declared graph, so a dissociated ligand, an opened ring or a proton shift can feed ΔG_r, ΔG‡ and the
  energetic span.
- **No summary a person can sort.** eta writes canonical JSON and an HTML bundle; nothing in `src`
  imports `csv`; no cross-run comparison, no candidate ranking (deferred here by v0.8.0).
- **No Tier 5, and Tiers 1–4 never ran as one suite.** eta has never computed a catalytic cycle on
  real structures.

**Solution.**
1. `eta_rxncat.orchestrator.topology_audit` with the one perceiver (`mapping/report.py:17`
   `perceive_bonds`, RDKit `DetermineConnectivity` defaults, covFactor 1.3); minima audited against
   the SMILES graph right after `optimize` and after each push; TS samples recorded only (slice 01).
2. Tier 5 data, dual-transcribed and pinned (slice 02), with an early, non-blocking TJ
   confirmation row.
3. `eta_rxncat.orchestrator.reporting` + `eta-rxncat summary` (slice 03).
4. RunData `topology`/`conformers` sections and the topology, conformer and frequency mode-table
   views (slice 04).
5. The five-tier harness (slice 05), its one heavy run with candidates, bundle, acceptance record
   and Phase 3 row body (slice 06), then the verdict (slice 07).

**Audience.** TJ (an audit he can read in the bundle, a CSV he can sort), the v0.10.x catalyst-family
work (organometallic ligands dissociate; the audit is its guard), the build and audit seats (one
harness instead of five loaders).

### Goals (each gated in §8)

- **G1 Audit.** Every optimized species member, TS sample and refined TS has a topology audit record;
  a minimum member with a changed graph is dropped `topology_changed:<kind>` before dedup and the
  energy window; TS gates, exclusions and results unchanged; existing projections unchanged where no
  exclusion fires (R1–R8).
- **G2 Reports.** `eta-rxncat summary` writes byte-deterministic `summary.json` + CSVs from real
  `scheduler_run.json` files paired with their plans by recomputed `plan_sha256`; unit-suffixed
  headers; ranking stated and unit-tested (R9, R10).
- **G3 Views + compatibility.** RunData gains optional `topology` and `conformers`; the bundle renders
  topology, conformer and frequency mode tables under the unchanged CSP; every committed v0.8.0 plan
  keeps its `plan_sha256`, and `export` still accepts a v0.8.0 run + plan pair (C-1; R11, R12, R29).
- **G4 Tier 5 data.** Nine SI structures byte-equal to the pinned sha256s; checker green; SOURCES and
  README References carry the verified DOI (R13–R16).
- **G5 Harness.** Five tier plans through one harness; every assertion row shown to fail on a mutated
  record, plus one physics mutation per tier (R17–R22).
- **G6 E2E + Phase 3.** One heavy slice: ten tier × engine runs with skips = 0, candidates, a review
  bundle, `ACCEPTANCE_RESULT.json` fail-closed, the Phase 3 row body (R23–R25).
- **G7 Verdict.** Stacked merge confirmed; 0.9.0; CHANGELOG, README, DISCREPANCIES; amendment-3 doc
  note; scrubbed design export; gate exit 0 (R26–R28).

## 2. Confidence Mandate

**Score: 9/10** (mission). Raised from the draft's 7 by: the C-1 digest-neutral contract (verified:
`scheduler.py:1391` at `35175bb`, `:1500` after the v0.8.0 merge, digests `plan.model_dump(mode="json")` with defaults, and `export.py:1194-1196`
refuses a mismatch); a runnable M1 against the declared graph (H-3); the audit's insertion point fixed
at `species.py:794` before `dedup`/`energy_window` (`:805-808`) (H-4); the Tier 5 transcription done
and pinned by resolve (H-2, §5 Tier 5 pins); TJ's Q-R1/Q-R2 answers folding both fallbacks in.

What stays open, and where it is caught:
1. **PM1 (UMA at the Tier 5 windows).** Runs after this compile, in parallel with slices 01–04
   (M-5). Its verdict picks R19's T5 row form (window vs direction-only, Q-R1 A). A PM1 **fail
   outright** (UMA cannot reproduce O-major for proline or N-major for dimethylamine, or A2 fails at a
   literature TS) goes to TJ before slice 05 starts.
2. **The Tier 5 cycle's composition.** Proline and water enter and leave the cycle. Slice 02 proves
   offline (fake energies) that the `CycleSpec` binds and `analyze_cycle`'s mass balance passes; if
   the v0.8.0 contract cannot express it, slice 02 stops and resolve replans (R15).
3. **Perceiver behaviour at TS geometries** (measured by resolve, §5 Tier 5 pins): at the SI TSs the
   forming C–N bond of N-Anti-12 (1.831 Å) and the forming C–O of O-13 (1.681 Å) and C–N of
   N-14/N-14′ (1.750/1.775 Å) are perceived as bonds; the O-Anti-10 forming C–O (2.163 Å) is not; in
   both proline O-TSs the acid proton already sits on the PhNO nitrogen. TS records are record-only
   with the M-2 classification, so this cannot exclude anything, but slice 01's M1 reports it.

## 3. Scope

### In scope

1. **Slice 01** — starter as reference, DISCREPANCIES, the audit module, its RunPlan fields
   (digest-neutral), species/TS/refine wiring, `SchedulerRun.topology_audits`, M1.
2. **Slice 02** — Tier 5 data: re-transcription byte-equal to the pins, checker, SOURCES, graph +
   RunPlans, the minimal one-pair cycle, the early TJ confirmation row body.
3. **Slice 03** — `reporting`, `eta-rxncat summary`, ranking.
4. **Slice 04** — RunData `topology`/`conformers`; topology, conformer and frequency mode-table views.
5. **Slice 05** — the five-tier harness, tier table, plans for Tiers 1–3 and 5, offline harness tests.
6. **Slice 06** — the heavy five-tier E2E (GFN2 + UMA), candidates, bundle, acceptance record,
   `docs/prd/v0.9.0/E2E_FIVE_TIER.md`, the Phase 3 row body.
7. **Slice 07** — verdict: merge gate, 0.9.0, CHANGELOG, README, DISCREPANCIES, amendment-3 doc
   note, design export.

### Out of scope

- v0.10.x catalyst families; charged/open-shell engine runs (v0.10.4). Tier 5 is neutral, closed-shell.
- The v1.1.x GUI (`eta ui`), desktop packaging, HTE/C.
- `eta-rxncat enumerate`, `validate` changes, `cache-status` (v1.0.0).
- DFT runs of any kind; no GPU4PySCF in this release.
- Implicit solvation for UMA; a solvated Tier 5 span. Literature solvated values are compared as
  reported, never re-gated by a solvent model.
- **The PhNO-dimer pathway** (Q-C2 B; L-5), and the zwitterionic TSs (O-16 etc.).
- **IR intensities and any spectrum or stick plot** (Q-R2 C; H-5). eta stores none
  (`grep -rn intensit src/eta_rxncat` is empty).
- Any change to `ReactionGraph` schema 1, existing RunPlan fields, stage keys, cache payloads,
  `score_selectivity`, `graft`, the P-RFO algorithm, the sampler, `analyze_cycle`'s conventions, or
  the TS gates and identity rule.
- An IRC. Branched or multi-cycle energetic span.
- A new Python or JS dependency (networkx, pandas, ase, any CSV or charting library); new JS in
  `eta-view.js` (L-2: no 3Dmol bond highlight).
- The v0.8.0 carry-forwards with no v0.9.0 placement (R44 scanner residuals, multi-site forming
  bonds, the R14 MACE import-order limit, `PotentialResult` floats, the red frequency box, CSP
  tightening, FD Hessian grid response, promoting private helpers): they stay in CHANGELOG Known
  issues.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority | Slice |
|---|---|---|---|---|
| US-001 | As TJ, I want every optimized minimum checked for broken or formed bonds against its SMILES graph, so a dissociated ligand never feeds an energy. | R1–R3: each species member is audited right after `optimize` and after each push; a changed member is dropped `topology_changed:<kind>` before dedup and the energy window; no intact member → the node fails with the existing empty-ensemble path carrying those codes; unit tests: Pd–P dissociation, ring opening, proton shift, intact, declared ring. | P0 | 01 |
| US-002 | As a builder, I want the audit to reuse the one perceiver and leave TS gates alone. | R1, R5: `perceive_bonds` only; identical bond sets to the TS gates on the same geometry; existing TS suites pass with identical exclusion sets; e2e8 projections unchanged where nothing is excluded. | P0 | 01 |
| US-003 | As a maintainer, I want v0.8.0 plans and runs to stay readable. | R29 (C-1): every committed plan's `plan_sha256` unchanged; `export` accepts a v0.8.0 run + plan pair; `topology_audits` omitted when empty and outside `result_projection`. | P0 | 01 |
| US-004 | As TJ, I want Tier 5 built from complete, cited, independently transcribed structures. | R13–R16, H-2: nine files byte-equal to the pins; checker asserts pinned sha256s, SI energies, formula, connectivity, TJ indices, the transferring H in each TS active set; SOURCES with verified DOI; early TJ confirmation row body. | P0 | 02 |
| US-005 | As TJ, I want a CSV I can sort and a JSON I can diff. | R9 + M-4: `eta-rxncat summary RUN_JSON... --plan PLAN... --out DIR`; byte-equal across two writes and across argument order; pairing by recomputed `plan_sha256`; unit-suffixed headers; `Infinity` per the `SchedulerRun` serializer; `csv_columns` + `references` in `summary.json`. | P0 | 03 |
| US-006 | As TJ, I want enumerated candidates ranked by a stated objective. | R10: key `ddG_dagger_kcal_mol` desc, then `candidate_id` (T11); stated in `summary.json`; proven by unit tests on synthetic multi-run records (no committed plan carries a candidate). | P1 | 03 |
| US-007 | As TJ, I want to see which bonds changed, which conformers carry the weight, and each structure's modes. | R11, R12: RunData `topology` + `conformers`; three Python-rendered tables (topology, conformer, frequency mode table for the lowest member per species and each chosen TS, linking the v0.7.0 animation); 0 CSP violations; v0.7.0/v0.8.0 documents read unchanged. | P1 | 04 |
| US-008 | As a builder, I want all five tiers driven by one harness. | R17–R22: one parametrized E2E over the tier table; table-driven rows; offline proof that each row and one physics mutation per tier fails. | P0 | 05 |
| US-009 | As TJ, I want Tier 5's minimal one-pair cycle computed by eta. | R15, R19 T5: span gated (UMA, converted to 1 M), gaps per Q-R1, topology intact; TDI/TDTS/TOF rows labelled wiring checks; GFN2 `not_exergonic` reported, not failed. | P0 | 05, 06 |
| US-010 | As the lead, I want one heavy slice and one TJ review. | R23–R25: one slice runs everything heavy, Tier 5 UMA first; one bundle; one Phase 3 row body derived before the candidates-only commit. | P0 | 06 |
| US-011 | As the lead, I want a verdict on real outcomes over the merged v0.8.0 release. | R26–R28: merge gate; suite counts, E2E skips = 0; 0.9.0; design export; amendment-3 note; gate exit 0. | P0 | 07 |

## 5. Technical Specifications

### Finding dispositions (red team, 1C/5H/8M/6L)

| Id | Decision | Resolution (folded into) |
|---|---|---|
| C-1 | **accept** | `topology_policy` and `spectator_rings` are digest-neutral: a `model_serializer(mode="wrap")` drops each at its default (the `SchedulerRun._omit_empty_review_lists` pattern, `core/run_plan_models.py:667-673`). Tests: every committed plan under `tests/e2e/data/e2e8/*.plan.yaml` keeps the `plan_sha256` it has at `35175bb` (pinned in the test, computed at the base by the builder before any edit); `export` accepts a v0.8.0 run + plan pair; a plan with a non-default value round-trips. `review/export.py` joins the blast radius. R29, §Contracts, N-1. |
| H-1 | **accept** | PM1 = ADR-0040 in full: UMA ΔE + UMA quasi-RRHO (FD Hessian) at every SI structure, projected span and both signed gaps with the 1 kcal/mol margin, A2 at every TS. Runs after compile (M-5); Q-R1 A answers the margin fallback. §Measurements. |
| H-2 | **accept** | Resolve transcribed first (done; pins below); slice 02 re-transcribes independently and must match byte for byte; the checker asserts the pinned sha256s and the SI energies from this SPEC (not the comment line); slice 02 writes a non-blocking early TJ confirmation row body. SOURCES says TJ's builder O-Anti literal has 35 atoms. Data lives in `tests/e2e/data/e2e9/`, never `tests/fixtures/`. |
| H-3 | **accept** | M1 = perceived geometry vs **declared graph**: species states vs their SMILES graph (RDKit `AddHs`, pool atom order); TS geometries vs the declared reactant graph, forming/active changes listed separately. Inputs: every state in promoted runrecords under `tests/fixtures/v0.*/` and every XYZ under `tests/e2e/data/e2e5/xyz/`, `e2e8`, `e2e9`. Stop-and-report unchanged. R8. |
| H-4 | **accept** | Reference = the SMILES graph; insertion right after `runner.optimize` (`species.py:794`), before `dedup`/`energy_window` (`:805-808`), and after each push (inside `_frequency_and_thermo`, before `_dedup_after_push` `:823`), through the existing `dropped` list. `build_ensemble` weights the survivors; no special re-weighting. Species refine is covered via `run_species` (`refine.py:283`). CHANGELOG states the new `gate` default; slice 06's Phase 3 body lists every Tier 1–4 member it excludes. R3. |
| H-5 | **modify** (Q-R2 C) | Mode table only — index, frequency (cm⁻¹), imaginary yes/no, link to the v0.7.0 animation — for the lowest member per species and each chosen TS; built from `FrequencyCompleted.frequencies_cm1` (`review/run_data.py:402`), no new RunData field for the frequencies themselves (T16: slice 04's fix round added one optional reference, `ConformerMember.frequency_id`, into the existing list; see Contracts); no plot. R12. |
| M-1 | **accept** | "Minimal one-pair cycle (span = ΔG‡ vs separated enamine + PhNO)" in docs and the Phase 3 row; TDI/TDTS/TOF rows labelled wiring checks; the span row states the 1 atm → 1 M conversion (Δn = −1); a GFN2 `not_exergonic` (`energetic_span.py:253-254`) is reported, not failed. R15, R19. |
| M-2 | **accept** | A changed bond with ≥ 1 active atom is `active_*`; slice 02's checker asserts the transferring H is in each proline TS's active set (resolve measured: H18 in O-Anti-10, H4 in N-Anti-12; both in TJ's sets). Perceiver kept at covFactor 1.3. R2. |
| M-3 | **accept** | `topology_audits` omitted when empty; **outside** `result_projection` (`orchestrator/scheduler.py:152-184`); records store changes, bond counts and fragment counts, not full bond lists. R7. |
| M-4 | **accept** | (a) runs sorted by `(plan_sha256, eta_version, run_file_sha256)`; (b) pairing by recomputed `plan_sha256`, refusing unmatched or duplicate; (c) ranking proven on synthetic records (no committed plan carries a candidate: every e2e8 plan has `candidate: null`); (d) key defined in R10; (e) `ranking_value_kcal_mol`; (f) `Infinity` per the existing `SchedulerRun` serializer, cited as code; (g) `;`-joined sorted kinds; (h) `csv_columns` per table in `summary.json`. R9, R10. |
| M-5 | **accept** | Compiled now; PM1–PM3 in GPU gaps beside slices 01–04 (offline); PM1 gates slice 05's T5 rows. Draft slice 02 split into 03 (reports) and 04 (views); Tier 5 data moved to 02 so TJ's confirmation row lands early. |
| M-6 | **accept** | DOI verified by resolve: Cheong & Houk, *J. Am. Chem. Soc.* 2004, 126(43), 13912–13913, **DOI 10.1021/ja0464746** (Crossref record checked 2026-12-01: title "Origins of Selectivities in Proline-Catalyzed α-Aminoxylations"). `E2E_FIVE_TIER.md` (slice 06) re-cites every tier's paper and Grimme 2012; `summary.json` carries `references`. R16, R24, SR-6. |
| M-7 | **accept** | Slice 06 derives the Phase 3 body from its own scratch outputs and `ACCEPTANCE_RESULT.json` before the candidates-only commit, and says so in its proof. R25. |
| M-8 | **accept** | Harness plans keep v0.8.0's stall budget/cap; stalls counted in the record; PM2 adds PM3's GFN2 TS timing and PM1's UMA TS timing; per-command `timeout` = 2 × measured, capped at 5400; Tier 5 UMA runs first. R23. |
| L-1 | **accept** | Roles only in slice text: the seat tells the eta lead before and after; the eta lead tells the HACF lead. SR-2. |
| L-2 | **accept** | 3Dmol bond highlight dropped; no new JS. |
| L-3 | **accept** | R4 shrinks to the TS record in `refine.py` (`refine_ts_ensemble`, `:538`, per-member `:584`), proven by a fake-engine unit test. |
| L-4 | **accept** | Re-derived at `35175bb` (this SPEC); final base by merge. |
| L-5 | **accept** | Dimer pathway listed out of scope. |
| L-6 | **accept** | No re-ask; slice 06's Phase 3 body lists `gate` exclusions. |

### Resolved trade-off log

| # | Item | Decision | Why |
|---|---|---|---|
| T1 | Perceiver | `perceive_bonds` (RDKit defaults, covFactor 1.3) | One graph for all gates (ADR-0036). The starter's 1.25 radii table would disagree with `connectivity_changed`. |
| T2 | Audit reference | Minima: the declared SMILES graph. TS: the sample's seed graph (what `connectivity_changed` compares), allowed = forming bonds | H-4; the TS half stays consistent with the existing gate. |
| T3 | TS samples | Record only | ADR-0035; double gating would move v0.8.0 numbers. |
| T4 | Minima policy | Gate per conformer member, before dedup and the energy window (Q-C4 A, H-4) | A changed lowest member must not evict legitimate members through the window. |
| T5 | Plan fields | Additive and digest-neutral (C-1) | v0.8.0 records stay exportable and summarizable. |
| T6 | Reports input | `scheduler_run.json` + plan, never the store | Reproducible from committed records. |
| T7 | CSV | stdlib `csv`, `lineterminator="\n"`, fixed columns, floats via `report_text`'s rule | Determinism, no dependency. |
| T8 | Frequency view | Mode table only (Q-R2 C) | No intensities exist. |
| T9 | Tier 5 transcription | Dual, pinned (H-2) | v0.5.0 HF-1 precedent. |
| T10 | Slices | 7: six offline + one heavy (06) | M-5 split; one audit pass each. |
| T11 | Ranking key (replan of slice 03, lead ruling A, 12-01) | `ddG_dagger_kcal_mol` descending, then `candidate_id`; the second key (the major pathway's `dG_dagger_kcal_mol`) is dropped | `SchedulerRun.selectivity.per_pathway` holds `PathwaySelectivity` (`core/selectivity_models.py:316`: `G_pathway_hartree`, `n_members`, `n_excluded`, `fraction`), with no ΔG‡; ΔG‡ exists only in the review export, which reads the store (`review/export.py:651`), and deriving it needs a reference energy R9 forbids. TJ's Q-C6 A asked only for a declared key. Seed change: slice 03 Intent "Ranking" bullet and requirement 4. |
| T12 | Conformer data source (replan of slice 04, lead ruling A, 12-01) | Record at the source: new `SchedulerRun.species_conformers` (Contracts), digest-neutral and outside `result_projection`; slice 04's export reads it | The runner's `ConformerEnsemble` was discarded after `run_species` (`SchedulerRun`/`SpeciesUnitRecord` hold no G or weight), so the view had no source. Re-deriving in the exporter (B) would duplicate the runner without its inputs and could disagree with the run; narrowing the view (C) would cut US-007. Records written before the change read as "weights not recorded". Seed change: slice 04 Intent, touches, requirements, proof. |
| T13 | Contract sweep of slices 05–07 (replan, lead addendum, 12-01) | Mechanical fixes: derived ΔG‡/ΔG_r computed by the harness from `g_hartree_by_level` (no new record field); T2 cache rows read task `status` and `len(stage_keys)`; windows labelled 1 M never re-converted; TDTS by node id + `template_id_used`; both TOFs; stall budget/cap are code constants; slice 05 depends on 04; R27's N1 fix is already in; R28 points at `README.md:312` | The sweep checked every name slices 05–07 cite against the code at `e43705d`. Design choices it found (T2 ΔG_r/solvated ΔG source, T2's solvation level since UMA refuses solvation, T1 imaginary-mode source, structures for excluded members, what counts as a CSP violation) go to the lead and are not decided here. Seed change: slice 05 depends_on, harness context, results location; slice 07 R27/R28 text. Lead ruled D1–D5 = A (12-01 23:09Z): T2 ΔG_r and solvated ΔG derived from node G at both levels (D1); T2's SP level is xtb GFN2 ALPB(dioxane) in both plans, per TJ's Tier 2 spec (D2); T1's imaginary-mode check reads the kept frequency disposition (D3); excluded-member structures from slice 06's scratch store (D4); render check = `csp_gate` + the M12 smoke (D5). Seed change: R18, R19 T1/T2, R24, R25; slices 05 and 06. |
| T14 | Tier 5 PM1 and the forming-distance window (replan, TJ Decision 2 A, 12-01) | PM1 FAILS: UMA puts the proline gap at −3.10 kcal/mol (wrong sign; literature +2.5), A2 fails at O-Anti-10/O-Syn-11 (−34/−36 cm⁻¹), and UMA P-RFO from O-Anti-10 stops `no_reaction_mode`. N-Anti-12 converges on UMA (−422.8 cm⁻¹). The span (24.76) and the dimethylamine gap (−6.75) clear their margins. Q-R1's direction-only fallback fails too (wrong sign). New slice 08: a core default window per forming-bond element pair (C–N/C–O [1.55, 2.55] Å, pending TJ's confirmation; C–C unchanged; X–H left to v0.10.5, which measures it) | Tier 5's forming C–N/C–O bonds (1.68–1.83 Å) fail the 1.90 Å identity minimum, which no plan can change. TJ chose a core default per element pair over a per-template field. Every committed plan **outside Tier 5** forms only C–C bonds (64 bonds measured; v0.5.0 cases C–C per HF-2), so no existing validation changes. Distance only: it does not fix the proline sign or the soft O-TS modes. TJ's Decision 1 (proline on UMA) is open; slice 05 waits for it. Seed change: new slice 08; slice 05 depends on 08. |
| T15 | Conformer ↔ frequency join (replan for slice 04's audit FAIL U1/U2, lead rulings, 12-02) | `ConformerMemberRecord.frequency_key` (from the runner's `freq_key`, exposed additively as `SpeciesResult.frequency_keys`); mode rows chosen per (species, level) by `members[lowest_index].frequency_key`; every species (products too) gets its lowest member's row in the existing RunData `frequencies` list | Order-based joining was not provably exact and breaks on any multi-level run, where there is one conformer set per level (the committed v0.8.0 `dft_ts1a_n` record has species units at `uma` and `m062x`). Every earlier test had a single member at `lowest_index` 0. Products got no mode row, against the SPEC's "lowest member of each species". The runner already knew the key (`species.py:910`) but did not return it, so slice 04 now touches `species.py` additively; no result changes. Seed change: Contracts; slice 04 fix-round text, touches, requirement 6, constraints, proof; slice 05 T1 join; R19 T1. |
| T16 | Tier 5 replan (TJ Decision 1 = A, 12-02 ~05:30Z; lead 05:27Z) | R19 T5: the proline O/N pair (gap, span, per-node outcomes) is REPORTED, never gated, on UMA and GFN2; the dimethylamine pair (O-13, N-14′) stays gated on UMA in window form; the cycle wiring rows run on whichever engine converges the O-TS, else "not computable"; N-14 is a fifth TS node, reported only; T5 ensemble UMA 10+10, GFN2 5+5 (one TS node per command on GFN2 if needed); `ConformerMember.frequency_id` named in Contracts | PM1 FAILED on the proline sign (−3.10 vs +2.5) and UMA/GFN2 found no O-attack saddle from the SI O-Anti-10 (PM1b/PM3). The DFT diagnostic (B3LYP/6-31G(d), FD of GPU gradients, eta e946532) shows why: the SI O-Anti-10 is a stationary point (E within 0.014 mEh of the SI, max force 1.8×10⁻⁴ Eh/Bohr) whose only imaginary mode (−61.7 cm⁻¹) is not the C–O formation (forming-bond overlap 0.33, proton transfer 0.13). So the printed structure is not the O-attack TS, a data finding for TJ rather than an engine fault. PM2 measured GFN2 T5 searches up to ~136 s each, so 10+10 could exceed the 5400 s cap. Slice 04's re-audit (3b3f931) accepted `frequency_id`, which the old "(no new RunData field)" text contradicted. Seed change: R18, R19 T5, R24, R25, Contracts, the TJ table, the checklist; slices 05, 06, 07. |
| T17 | Unembeddable TS samples (replan, lead ruling A, 12-02 06:42Z, after slice 06's first UMA Tier 5 run) | New slice 09, built before slice 06 resumes UMA Tier 5. The catch goes in `run_ts_ensemble_detailed` and returns a failed ensemble with `seed:no_embedding`, which falls through to the next template. Not a seed-only ensemble. Harness shows the attempt reason. Seat rule: never a bare `uv sync` | Slice 06's UMA Tier 5 run died in 473 s on `EmbeddingFailedError` (`ts_sampler.py:349`): a C–N forming TS, fragment with atom 0, n_embed 10. Nothing caught it, so `run_plan` wrote no `scheduler_run.json`. v0.8.0 turned the other sampling failures into recorded reasons, and every caller already reads `failed_reason`, so one catch at the ensemble covers all four paths.<br>**Why `seed:` and not the lead's sketch `ts_search_failed:no_embedding`:** that family carries the optimizer's closed `TSSearchFailureReason` set, and embedding runs after a successful seed search. Like `seed:seed_clash`, this one is a property of the template's geometry, so it falls through.<br>**Rejected: keep the seed (and any perturbation samples) as a smaller ensemble.** It would silently shrink the R18 ensemble sizes and change G_pathway's meaning; that is TJ's call, not a bug fix.<br>**Lead rulings, 12-02 06:47Z:** `generate()` (minima) propagated the same way and is now included: `no_embedding` is caught in `run_species_node` and in refinement, as a template fault. The sampler's `ConformerInputError` (the automorphism cap at 100+-atom metals) is deferred to v0.10.x and carried in the lead's v0.10.3/4/5 drafts. Slice 09 builds after slice 06's running T1–T4 and GFN2 per-node runs.<br>The main `.venv` lost its extras on 12-02 to a bare `uv sync`. Seed change: R32, Contracts, SR-5, the checklist; new slice 09. |
| T18 | Tier 4 exo start (replan, lead rulings, 12-02 14:47Z, after slice 06's t4-gfn2 run) | New slice 10, harness-only: the five-tier harness relaxes the exo graft on each run's engine with `t4.grafted_exo_start` (core `[1, 2, 3, 5]`, `maxiter` 200) and builds the pruned plan from that state, as v0.8.0's `test_t4_pruned` did; `exo_start.json` records it. Rows unchanged and strict. Tier 5 unchanged | `t4.ts_topology_records_allowed_forming` failed on GFN2: TS1b_x (pruned) failed at the seed, `seed:ts_search_failed:no_reaction_mode`, 0.0 s, so it had no audits. TJ's promoted v0.8.0 `t4_pruned.xtb` has it `computed`. `five_tier.py` loaded the e2e8 pruned yaml as-is, and that yaml holds the **pure graft**, which e2e8's `SOURCES.md` says is not the start to run. `no_reaction_mode` is a property of the start geometry (`prfo.py:_choose_mode`); no v0.9.0 product commit touches the seed path, and slice 08's window applies after optimisation. Only the pruned plans carry TS1b_x; the unmapped ones are unchanged.<br>**Rejected: restrict the row to computed nodes.** It would turn the row green and hide a failed node (lead: the row stays strict).<br>**Rejected: commit a relaxed start per engine to the yaml.** It is engine output that would need TJ promotion, and v0.8.0 made it at run time.<br>**Tier 5 `TS_proline_O` (same seed reason on GFN2) stays a D1 report row:** Tier 5 starts are the SI structures with no relaxation step in any version, and T16 already found the SI O-Anti-10's imaginary mode is not the C–O formation (overlap 0.33). The builder's overlap measurement may reopen this; the lead decides. Seed change: R33, Contracts, the checklist; new slice 10. |
| T19 | Fork-sensitive pins (replan, lead ruling, 12-02 15:18Z, after slice 09's full suite) | New slice 11, tests only. The suite must pass in **both** `uv.lock` numpy forks: extras (SR-5, numpy 2.4.6; every engine/E2E run) and no extras (user install, numpy 2.5.5). Float-output pins become a snapshot whose sha256 equals the unchanged pin, compared at `rel_tol=1e-12`. The geometric test accepts the documented ladder prefix | 6 pins fail with extras and pass without; slice 09's 2 new pins do the reverse (full no-extras suite at `c30047c`: 2 failed, 4237 passed). **The cause is numpy alone:** the no-extras venv with only numpy swapped to 2.4.6 (no torch) fails the same 6, and its dumped values are byte-equal to the extras env's. The projection and thermo differ only in float tails (relative ≤ 2.6e-14 on `g_hartree_by_level`, frequencies, entropy). Keys, statuses and Gibbs energies are equal. Under 2.4.6 geomeTRIC's first `tric` step fails and `tric_tight_trust` converges, both with \|φ\| ≤ 0.01°. The `GeometricOptimizer` docstring already documents that sensitivity.<br>**Rejected: re-pin to this env.** That only moves the failure to the other fork.<br>**Rejected: pin per fork.** It doubles the pins and still breaks on the next numpy.<br>**Rejected: hash floats rounded to 12 significant digits.** Values 1e-14 apart straddle a rounding boundary often enough to flake.<br>**Rejected: unify the forks in `uv.lock`.** That is a dependency change, out of scope for a release fix.<br>**Not fixed here:** the T1 constrained case reaches two different minima (0.0160 vs 0.0224 Eh) depending on numpy's last bits. This is documented optimizer behaviour; whether it needs product work is the lead's call. Seed change: R34, the checklist; new slice 11. |
| T20 | Engine scope of a not-computable row (replan of slice 06, lead ruling, 12-02 18:25Z, after slice 06's t5-gfn2 assemble) | Amend slice 06 (no new slice): `evaluate_row` in `tests/e2e/five_tier.py` checks the row's engine scope before it turns a `NotComputable` into `fail`. Outside the row's scope it is `not_computable` (ungated); on its gating engine it stays `fail`. Report and wiring rows unchanged | The t5-gfn2 assemble stopped on `t5.dma_gap_negative` (`scope="uma"`): `not computable: no_energy:TS_dma_N@gfn2`. `evaluate_row` (`five_tier.py:1534-1539`) returned `fail` for every non-report, non-wiring row before the scope check at `:1544`, so a UMA-gated row failed on GFN2 whenever GFN2 could not compute it. That contradicts ADR-0047 and R19/T16 (gated on UMA, reported on GFN2). No golden or mutation test covered a UMA-scoped row that GFN2 cannot compute.<br>**Why amend 06 rather than add slice 12:** 06 is unfinished and this blocks its T5 GFN2 assemble. The fix is one branch in one harness function plus its tests. A separate slice would add a build, an audit and an ordering constraint around a heavy slice that is mid-run, with nothing to gain: the change touches no product code, no record and no other row function.<br>**Rejected: drop the row's scope or make it a report row.** That would ungate it on UMA too, against T16. Seed change: R35, the checklist; slice 06 touches, intent, requirement 7, proof. |
| T21 | Terminal forming end and perceived forming bonds (replan, lead rulings, 12-02 19:05Z, after slice 06's UMA Tier 5 run) | New slice 12, product code plus tests. (1) A forming-bond end with fewer than two other neighbours has no handedness. The bond takes the defined end's sign (`sign V_i · sign V_j` when both ends are defined, as today), and `FaceDescriptorError` is raised only when neither end is defined. (2) The sampler and the face descriptor drop forming pairs from `bonds`, as both docstrings already say. The ensemble's `connectivity_changed` check compares graphs with the forming pairs removed from both sides, as `bond_changes` does. `seed_bonds` and every reason string, gate and row are unchanged. Byte-neutral wherever no forming pair is perceived and every end has two others: measured at the start sha, stop if a pinned case differs. Slice 06 then reruns Tier 5 on both engines | Both defects come from one v0.6.0 assumption (R1, ADR-0042): that `perceive_bonds` never sees a forming bond at a TS. That held for C–C at ~2.2 Å. It fails for slice 08's C–N/C–O pairs at 1.69–1.82 Å, inside Rcov sum + 0.45 Å, perceived at all four UMA TSs that ran. **Defect 1:** UMA's TS_dma_O is sane (C–O 1.694 Å, one imaginary mode −504.8 cm⁻¹, seed gates passed). It fails `seed:face_undetermined` because the nitroso O13 has only N14 besides its partner, so `t5.dma_O13_ts_gate` FAILS and `t5.dma_gap_negative` is not computable. This is deterministic for every terminal-O attack, and present since `f58a8bf` (v0.7.0). **Defect 2:** TS_proline_N records `seed:no_embedding` because the perceived C8–N10 bond makes the complex one 37-atom fragment. Every face comparison is tuple equality on this one function's output, so one rule there is consistent at all of them (seed, members, fallback start, refinement, dedup, `expected_face`). Tier 5 templates have `expected_face: null`. A one-end sign is that end's own handedness, which a reflection flips. That is enough inside an ensemble, where the core never moves.<br>**Rejected: relax `t5.dma_O13_ts_gate`.** The TS is real; the code, not the physics, fails.<br>**Rejected: ungate O-attack.** That hides a product defect behind a row change (lead: rows stay strict).<br>**Rejected: a 0 entry for an undefined bond.** The face validators allow only ±1, so this would be a schema change.<br>**Rejected: a terminal end's sign from its neighbour's substituents.** That is a dihedral about N=O, a conformation, so same-TS conformers would be excluded `face_mismatch`.<br>**Rejected: drop the forming pairs from `seed_bonds` in the ensemble (the diagnosis's sketch).** The strict `perceive_bonds(final) != seed_bonds` check would then exclude every member whose forming bond is perceived, and orientation, automorphisms, audits and refinement would all change. The strip goes in the two functions whose contracts promise it. Seed change: R36, Contracts, §6, the checklist and critical path; new slice 12; slice 06's Tier 5 reruns (its touches unchanged). |

### Requirements

**Audit (slice 01)**

- **R1 Perceiver.** `topology_audit.audit_structure(reference_bonds, end, *, active_atom_indices,
  allowed_changes=(), spectator_rings=()) -> TopologyAudit` calls `mapping.report.perceive_bonds` on
  `end` (and, for the start check, on the start). No second radii table. A helper
  `declared_bonds_from_smiles(smiles, symbols) -> list[tuple[int,int]]` builds the SMILES graph in
  pool atom order (RDKit `AddHs`); if the member's symbols do not match that order the helper raises,
  and the slice stops and reports (no silent remap).
- **R2 Classification.** Bonds compared as sorted `(i, j)` pairs, order-free. A change is
  `active_broken|active_formed` when ≥ 1 atom is in the active set (M-2), else
  `spectator_broken|spectator_formed`. A missing bond of a declared spectator ring is
  `spectator_broken` even when its atoms are active (R6). Fragment counts recorded. `intact_bool` is
  true when no change remains after removing `allowed_changes`.
- **R3 Minima.** In `orchestrator/species.py`, audit each member right after `runner.optimize`
  (`:794`) and again after each imaginary-mode push (before `_dedup_after_push`). The active set is
  empty. Under `topology_policy: gate` a changed member is appended to `dropped` with
  `topology_changed:<first kind>` and does not reach `dedup`/`energy_window`; under `report` it is
  kept and its record says so. No intact member → the existing `SpeciesEnsembleEmptyError` path with
  those codes. The start's perception vs the declared graph is recorded (`start_matches_declared_bool`)
  and never gates.
- **R4 Refine (TS record).** `refine_ts_ensemble` records a TS audit for each refined member; species
  refinement is covered by R3 through `run_species`. Fake-engine unit test.
- **R5 TS record-only.** TS samples get a record with `allowed_changes` = the template's forming bonds;
  no TS gate, exclusion, code or result changes. A test asserts identical exclusion sets on the
  existing TS suites, and that the audit's perceived bonds equal the TS gate's on the same geometry.
- **R6 Declared rings.** `SpeciesBinding.spectator_rings` and `TSTemplateBinding.spectator_rings`
  (`list[list[int]]`, default empty, digest-neutral). Each ring's bonds must be present at the end.
- **R7 Records.** `SchedulerRun.topology_audits: list[TopologyAuditRecord]`, sorted by `(node_id,
  template_id, component_index, level_id, stage_kind, member_index, check)`, omitted when empty,
  outside `result_projection`.
- **R8 M1 (H-3).** Before any gate code, the slice runs the audit over every promoted runrecord state
  (`tests/fixtures/v0.*/`) against its SMILES graph and every committed XYZ (`tests/e2e/data/e2e5/xyz`,
  `e2e8`, and `e2e9` once slice 02 lands — for slice 01, resolve's pinned list below suffices as a
  measured note) against its declared graph. The proof reports the count of differing structures and
  each differing pair with its distance. Any differing minimum that is intact by inspection is
  stop-and-report; the factor is never tuned.
- **R29 Compatibility (C-1).** Digest-neutral fields; pinned-sha256 test for every committed
  `tests/e2e/data/e2e8/*.plan.yaml`; `export` acceptance test on a v0.8.0 run + plan pair; e2e8
  projections unchanged (no exclusion fires on them, else stop-and-report).

**Tier 5 data (slice 02)**

- **R13 Source.** Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913,
  DOI 10.1021/ja0464746, Supporting Information. The SI file is in the planning inbox; its name never
  appears in a committed file (the scrub gate fails on PDF names); cite DOI and SI page only.
- **R14 Geometries.** Re-transcribe (half-page `pdftotext -layout` crops at x = 0 and x = 306 of the
  612-pt page, reading order page N left then right, atom regex
  `^\s*([A-Z][a-z]?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$`, coordinate strings verbatim)
  into `tests/e2e/data/e2e9/xyz/` in the **exact file format** of §Tier 5 pins. Each file must equal
  its pinned sha256 byte for byte; a mismatch is stop-and-report (resolve's copy is not shared, by
  design). Checker `tests/e2e/test_e2e9_tier5_data.py` (offline, engine-free) asserts: pinned sha256s;
  SCF E and G(corr) equal the SI values pinned below; formula; every H degree 1, every C degree ≥ 3;
  fragment counts as pinned; TJ's active sets (O-Anti-10 `[1,2,3,17,18,19,20]`, N-Anti-12
  `[6,7,8,3,4,10,11]`) and the transferring H in each (M-2); pyrrolidine `[0,1,3,5,11]` in the
  enamine and the SSSR rings pinned below.
- **R15 Cycle (minimal one-pair).** I0 = proline enamine + PhNO, T0 = (R)-O-Anti-10; overall
  reactants propanal + PhNO; overall product 2-(phenylaminooxy)propanal. Propanal, the product,
  proline and water (whichever the `CycleSpec` free-species bookkeeping needs) are SMILES-bound
  species eta computes (Q-C1 B). Slice 02 proves offline, with a fake-energy run, that the plan binds
  and `analyze_cycle`'s mass balance passes; if `CycleSpec` cannot express it, stop and report
  (replan). ΔG_r reported, never gated against literature.
- **R16 SOURCES.** `tests/e2e/data/e2e9/SOURCES.md`: citation, verified DOI, SI page, transcribers
  ("team: spec-resolve, then slice 02"), sha256, SI energies, the note that TJ's builder O-Anti
  literal has 35 atoms (the SI has 37), and the N-14/N-14′ note. README References gains the paper;
  `test_references` passes.
- **R30 Plans.** `tests/e2e/data/e2e9/t5.<engine>.plan.yaml` (gfn2, uma): proline O vs N pathways
  (O-Anti-10 vs N-Anti-12, unmapped from the SI TSs; O-Syn-11 as a second O template or member, the
  builder's choice, stated) and the dimethylamine variant (O-13 vs **N-14′**, unmapped, Q-C3 A), with
  `spectator_rings` (pyrrolidine and phenyl rings) and the cycle. Every plan binds offline.
- **R31 Early TJ row.** Slice 02's proof holds the body of a non-blocking `question-for-tj` row (the
  lead sends it): the transcription confirmations, the N-Anti-12 H remap (TJ's 34 → SI 36), the
  derived SMILES, and **which dimethylamine N TS is the paper's N-14** (Recommended: N-14′, the lower
  one; see pins). A correction lands before slice 06.

**Embedding that fails, TS or species (slice 09; replan T17)**

- **R32 No crash when TS samples or species conformers cannot embed.** `run_ts_ensemble_detailed` catches the
  `EmbeddingFailedError` that `sample_ts_conformers` raises (`orchestrator/ts_ensemble.py:563`;
  `conformers/ts_sampler.py:349`). It returns a failed ensemble with `failed_reason` =
  `seed:no_embedding` through its existing `fail(...)` path, and keeps the seed's keys and result.
  - `seed:no_embedding` joins the fall-through allow-list (`orchestrator/ts_fallback.py:62`), like
    `seed:seed_clash`: the next template is tried; with none left, the node fails
    `all_templates_failed` with the attempt reason recorded.
  - The plan continues with its other nodes, and `scheduler_run.json` is written. One catch covers all
    four callers (`Scheduler.run_ts_node`, `run_ts_with_fallback`, the selectivity runner and
    `run_ts_ensemble`), which already read `failed_reason`.
  - Runs whose sampling embeds keep byte-equal records and projections, with no plan field.
  - **Minima (lead ruling, 12-02 06:47Z):** `generate()`'s `EmbeddingFailedError`
    (`conformers/generate.py:220`) is caught where the failure reasons are already listed:
    - in `Scheduler.run_species_node`, as `no_embedding`, a template fault, so it falls through;
    - in the refinement runner, as `failed_reason` `no_embedding`.

    `SPECIES_REASONS` gains `"no_embedding": "template"`. `run_species`, `generate` and the selectivity
    runner's downstream species call are unchanged.
  - The Tier 5 harness shows the attempt reason when a node's own reason is `all_templates_failed`. A
    gated dimethylamine node that cannot embed is a FAIL of its gate row; a proline or N-14 node is a
    report row (T16).

**Tier 4's exo start (slice 10; replan T18)**

- **R33 The pruned run starts TS1b_x from the engine-relaxed graft.** For each Tier 4 × engine run,
  the harness (`tests/e2e/five_tier.py`) calls `t4.grafted_exo_start(fixture, recipe_for(
  ENGINE_NAMES[engine]))` once, in its own scratch cwd, before the pruned command.
  - It builds the pruned plan with `plans.harness_to_plan(MAPPED_YAML, engine, starts={endo: the
    promoted fixture start, exo: the relaxed state}, conformer_options={"P1b_x": P1B_OPTIONS})`, as
    v0.8.0's `test_t4_pruned` did.
  - The pure graft in the committed yaml is never run. No relaxed start is committed.
  - `<tier dir>/exo_start.json` holds the state, `grafted_exo_start`'s summary and the wall.
  - The unmapped command, every row (`t4.ts_topology_records_allowed_forming` stays strict: a failed
    TS node fails it), every other tier and all product code are unchanged.

**Both numpy forks (slice 11; replan T19)**

- **R34 The default suite passes in both `uv.lock` numpy forks.** Extras (SR-5 env, numpy 2.4.6) and
  no extras (a user install, numpy 2.5.5 on Python ≥ 3.12) both report 0 failed.
  - A pin on float output is a committed snapshot whose sha256 equals the unchanged pin. The live
    output must match it exactly on every non-float field and within `rel_tol=1e-12`,
    `abs_tol=1e-15` on floats. This covers `test_plan_compat_v090` (3), thermo
    `test_minimum_path_output_unchanged_since_start` (2) and `test_no_embedding_plan` (2).
  - `test_planar_t1_dihedral_constraint` accepts any non-empty prefix of the documented recovery
    ladder that starts with `tric`. The 0.1° bound and the constraint string are unchanged.
  - Tests only. No pin value, product code, lock or dependency changes.

**Engine scope of a not-computable row (slice 06; replan T20)**

- **R35 A row outside its engine scope is never failed for being not computable.** In
  `tests/e2e/five_tier.py`, `evaluate_row` gives a row whose observer raises `NotComputable`:
  - `not_computable` (ungated, the note names the reason and the gating engine) when the row's
    `engine_scope` is not `"all"` and differs from the evidence's engine (a `scope="uma"` row on
    GFN2);
  - `fail` on its gating engine (`"all"`, or the engine it names), as before;
  - unchanged for report rows and wiring rows (both `not_computable`, as before).
  - The module docstring's "Row outcomes" paragraph says so. Every other function in
    `five_tier.py` is byte-identical, so slice 10's `ROW_FUNCTION_DIGESTS` still pass. No product
    code, record, row or bound changes.

**Terminal forming end and forming bonds that are not bonds (slice 12; replan T21)**

- **R36 A forming bond to a terminal atom has a face, and a perceived forming bond is never a bond.**
  - `forming_bond_configuration`: an end with at least two other neighbours (forming pairs and the
    partner excluded) is defined. A defined end with \|V\| < 1e-6 Å³ still raises. Both ends defined:
    `sign V_i · sign V_j`, as today. One defined: that end's `sign V_c`. Neither defined:
    `FaceDescriptorError` (`need 2`).
  - `sample_ts_conformers` drops every forming pair from `bonds` at entry and uses that set for the
    face, components, anchors, fragment molecules and automorphisms.
  - `run_ts_ensemble_detailed`'s `connectivity_changed` check compares `perceive_bonds(final)` with
    `seed_bonds`, the forming pairs removed from both. `seed_bonds` is otherwise unchanged.
  - Digest-neutral: where no forming pair is perceived and every end has two others, every face,
    sample, record and projection is byte-equal. This is measured at the start sha; a pinned case
    that differs is stop-and-report.
  - Offline replay on the stored UMA Tier 5 seeds: all four judged faces, and all four sample sets
    non-empty with no `ConformerInputError`.
  - No reason string, gate, row, record field, plan field, validator or perceiver change.
  - After slice 12 is audited, slice 06 reruns Tier 5 on both engines (all five TS nodes each) and
    both assembles.

**Reports (slice 03)**

- **R9 Summary.** `reporting.summarize(pairs) -> SummaryReport`, `reporting.write_summary(report,
  out_dir) -> list[Path]`; CLI `eta-rxncat summary RUN_JSON [RUN_JSON...] --plan PLAN [--plan
  PLAN...] --out DIR`, registered beside `run` in `cli.py`. Pairing and ordering per M-4(a)(b).
  Relative energies only as the records hold them (per-cycle `g_rel`, selectivity ΔG‡/ΔΔG‡); no new
  network-wide reference.
- **R10 Ranking.** `candidates.csv`: one row per (run, candidate) with `rank`; key
  `ddG_dagger_kcal_mol` descending, then `candidate_id` (T11; the earlier second key is dropped);
  `ranking_key`/`ranking_direction` in `summary.json`. Runs without a candidate
  contribute no row.

**Views (slice 04)**

- **R11 RunData.** Optional `topology: list[TopologyEntry]` and `conformers: list[ConformerSet]`;
  `SCHEMA_VERSION` stays 1 (`review/run_data.py:44`); `read_run_data` (`:953`) reads v0.7.0 and v0.8.0
  documents unchanged.
- **R12 Bundle views.** Python-rendered tables: topology per structure (changed bonds as symbol+index,
  allowed changes marked), conformer per species, **frequency mode table** per R12/H-5. CSP
  (`review/bundle.py:44-47`) unchanged; no new JS; stays inside the export budget
  (`ExportBudgetError`, `review/export.py:118`).

**Harness (slice 05)**

- **R17 Tier table.** `tests/e2e/five_tier.py`: one `TierCase` per tier; each assertion a named row
  (target, op, bound, unit, engine scope, source). Bounds are TJ's windows; a bound stated at 1 atm is
  converted to 1 M (Δn·RT ln 24.46 at 298.15 K) where Δn ≠ 0, conversion written in the row. A window
  the committed data already labels 1 M (e.g. `window_dG_r_1M_kcal_mol`, `window_dG_dagger_1M_kcal_mol`
  in `tests/e2e/data/e2e5/*.yaml`) is used as-is and **never converted again** (T13).
- **R18 Plans.** `tests/e2e/data/e2e9/`: `t1`, `t2` (gas, then one `single_point` refine level on
  `xtb_subprocess` GFN2 with `Solvation(model="alpb", solvent="dioxane")`, in both the GFN2 and the
  UMA plan, because UMA refuses implicit solvent; TJ's Tier 2 spec, lead D2 A), `t3` (TS1a_n unmapped +
  TS1b_n mapped), `t4` (the e2e8 Tier 4 plans by reference, not copy), `t5` (slice 02). Tier 3's
  tetrazine and N4 cases stay in their v0.5.0 tests. **T5 plan amendments, written by slice 05 (T16):**
  - add the N-14 TS node, reported only;
  - set the T5 ensemble sizes from PM2: UMA `n_embed` 10 / `n_perturb` 10 (unchanged), GFN2 `n_embed`
    5 / `n_perturb` 5 (TJ Q-C7 A "small sizes"), because GFN2 searches run up to ~136 s each and the
    10+10 plan could exceed the 5400 s per-command cap;
  - slice 06 runs T5 on GFN2 one TS node per command if a single command would still exceed 5400 s.
  The t5 plans are slice 02's files: slice 05 amends them and keeps slice 02's checker and binding
  tests green. Stall budget and cap are v0.8.0's code constants
  (`_geometric_worker.py:61,64`; `FALLBACK_MAX_PRE_RELAX_TIMEOUTS`, `orchestrator/ts_fallback.py:48`),
  unchanged; the harness counts stalls from `SchedulerRun.stalls` (M-8a).
- **Derived values (T13).** A ΔG‡ or ΔG_r the record does not hold as a field is computed by the
  harness, never stored: G(node) from `GraphNodeResult.g_hartree_by_level[level]` (1 M quasi-RRHO,
  Grimme 2012), ΔG‡ = G(TS node) − Σ G(its reactant nodes), × 627.5094740631. The proline gap is
  `SelectivityResult.signed_ddG_dagger_kcal_mol` (the pathway-labelled pair); the dimethylamine gap,
  whose TSs carry no pathway label (one selectivity per plan), is G(N-14′ TS node) − G(O-13 TS node)
  at the energy level.
- **R19 Assertions per tier.**
  - T1: ≥ 2 conformers; 0 imaginary modes at the lowest, read from the record as: the
    `SpeciesUnitRecord.frequency_dispositions` row at the same (species, level) whose `frequency_key`
    equals `members[lowest_index].frequency_key` has kind `kept` (joined by key, never by order, T15; a kept row has no
    mode below −imag_tol by construction; its `n_imaginary` is shown in slice 06's mode table; lead D3
    A); weights sum to 1 (±1e-12); G_BA ≤ G_low
    (G_BA = `SpeciesConformerRecord.ensemble_gibbs_hartree`, G_low = `members[lowest_index].g_hartree`,
    slice 04); topology intact for every kept member (join the audit's `member_index`, a source id, to
    `ConformerMemberRecord.source_ids`).
  - T2: ΔG_r present, derived per T13 as G(P1a_n) − G(Cp) − G(cyclopropene) from
    `g_hartree_by_level` at the gas level, and again at the SP level for the solvated ΔG reported
    beside it (no cycle; the v0.5.0 precedent, `test_e2e5_tier2_cp_cyclopropene.py:130`; lead D1 A);
    second run (gas-only plan first, then the gas + SP plan on the same store): every
    gas-level task of every node has `status: cached` (0 engine calls, 0 rows; `scheduler.py:629`),
    with `len(stage_keys)` reported beside it as the per-task hit count (the record has no per-member
    counter); every SP task has `status: computed` with `rows_created` > 0; gas-stage replays under the
    SP level id also show `cached` and are expected (`scheduler.py:1219-1233`); solvated ΔG beside gas
    ΔG; UMA window [−42, −20] kcal/mol, already at 1 M (`t2_cp_cyclopropene.yaml:32`, no conversion).
  - T3: TS gates pass (ADR-0047); ΔG‡ windows on UMA (`window_dG_dagger_1M_kcal_mol`, already 1 M;
    ΔG‡ derived per T13); topology record present with allowed changes = forming bonds.
  - T4: as v0.8.0 slice 14 (major = endo; ΔΔG‡ > 0.5; `downstream_exo_minor` pruning when the rule
    fires).
  - T5, TJ Decision 1 = A ("A: Report-only (Rec)", mission T16):
    - **Gated on UMA:**
      - the dimethylamine pair (O-13 and N-14′) passes its TS gates, with the C–N/C–O identity window
        from slice 08;
      - the dimethylamine gap ΔΔG‡(N-14′ − O-13) < 0, in window form: PM1 met the 1 kcal/mol margin at
        −6.75 vs the literature −3.7;
      - spectator rings intact on every kept member.
    - **Reported, never gated, on UMA and GFN2:**
      - the proline O/N pair: the gap (`SelectivityResult.signed_ddG_dagger_kcal_mol` when both
        pathways have a TS; else the outcome of each TS node);
      - the span (vs separated enamine + PhNO, 1 M);
      - each proline TS node's outcome, including a `ts_search_failed:no_reaction_mode` at O-Anti-10
        (UMA's "no O-attack saddle" finding, PM1/PM1b/PM3, T14);
      - all of these beside the literature +2.5 and 22.2 kcal/mol, with Grimme 2012 cited.
    - **N-14 (fifth TS node, TJ's early row "C: Run both"):** run and reported only. N-14′ is the
      dimethylamine N pathway.
  - T5 wiring checks (labelled so): TDI = the enamine state's node, TDTS = node `TS_proline_O` with
    `GraphNodeResult.template_id_used == "O_Anti_10"`, `tof_span_per_s` > 0 and `tof_sos_per_s` > 0,
    `delta_g_rxn_kcal_mol` finite.
    - They run on whichever engine converges the proline O-TS node.
    - If no engine does, they are recorded as "not computable: no O-attack TS converged" (expected on
      UMA, T14); that is not a failure.
    - On GFN2 a `not_exergonic` refusal is reported, not failed (M-1).
- **R20 Summary in the harness.** Each tier writes `summary.json`/CSVs via `eta-rxncat summary` and
  asserts its row from them.
- **R21 Offline proof.** `tests/unit/test_five_tier_harness.py`: on a fake-engine plan each assertion
  row fails on one mutated record, plus one physics mutation per tier (e.g. swapped O/N TS energies
  flip the gap sign assertion).
- **R22 Engine scope.** GFN2: convergence, mode counts, TS identity, topology; UMA: those plus every
  window (ADR-0047). A GFN2 window miss is reported in the acceptance record, never a failure.

**Heavy E2E + Phase 3 (slice 06)**

- **R23 One heavy slice.** `-m "e2e and (xtb or mlip_uma)"` on `test_e2e9_five_tier.py`,
  `ETA_RXNCAT_ACCEPTANCE=1` (skips fail), `ETA_RXNCAT_XTB` set, SR-2; one tier × engine per command;
  **Tier 5 UMA first** (M-8c); `timeout` from PM2 (2 × measured, ≤ 5400). Candidates to
  `tests/candidate_outputs/v0.9.0/`, committed alone.
- **R24 Bundle + record.** One review bundle over all runs (topology, conformer, mode-table views);
  `tests/e2e/acceptance_record_v090.py` writes `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json` fail-closed;
  render check on the real bundle before the candidates commit, defined as `review_v070.csp_gate`
  passing (`tests/e2e/review_v070.py:636`, as `review_v080.py:612` uses it) plus the M12 browser smoke
  as v0.8.0 slice 16 ran it, console errors = 0, recorded (lead D5 A). The record carries, under
  Tier 5 (T16):
  - the proline report-only values (gap, span, per-node outcomes per engine);
  - UMA's "no O-attack saddle" finding;
  - the DFT diagnostic facts (T16);
  - the window source of every TS identity verdict (slice 08).
  `docs/prd/v0.9.0/E2E_FIVE_TIER.md` re-cites every tier's paper and Grimme 2012 (M-6).
- **R25 Phase 3 row body.** From the slice's own scratch outputs and the record, before the
  candidates-only commit (M-7): Tier 5 transcription confirmations still open after R31, the cycle
  numbers vs literature ("minimal one-pair cycle"), GFN2 reported misses, the audit's exclusions
  across Tiers 1–5 with structures (L-6; the structures come from the slice's own scratch store
  through the run's optimisation stage keys for that node, level and source id, since
  `TopologyAuditRecord` carries no geometry by design; lead D4 A), v0.8.0 Phase 3 notes it can answer. ΔG values re-cite
  Grimme 2012. Tier 5 (T16):
  - the proline O/N pair is report-only on UMA (TJ D1 A): give the run's values beside the literature
    and UMA's "no O-attack saddle" finding;
  - cite the DFT diagnostic: at B3LYP/6-31G(d) the SI O-Anti-10 is a stationary point (E within 0.014
    mEh of the SI, max force 1.8×10⁻⁴ Eh/Bohr) whose one imaginary mode (−61.7 cm⁻¹) is not the C–O
    formation (forming-bond overlap 0.33). The N-Anti-12 DFT result is in the resolve PM notes when
    it lands. The open question for TJ: the SI geometry under that label is not the O-attack TS.

**Verdict (slice 07), after TJ's Phase 3 answer and the v0.8.0 merge**

- **R26 Release files.** Merge gate (base paragraph). 0.9.0 in `pyproject.toml`,
  `src/eta_rxncat/__init__.py`, `uv.lock`, README pitch/Features/Built line and References (TJ's
  README standard, `tests/unit/test_identity.py`); CHANGELOG `[0.9.0]` with the `gate` default
  (H-4c) and Known issues; DISCREPANCIES rows marked; verdict block from real suite runs (counts,
  skips; E2E skips = 0).
- **R27 Design export.** `python3 tools/publish_scrub.py export SRC DEST` twice (one file per call)
  for the archived Draft_PRD and RedTeam_Report into `docs/prd/v0.9.0/design/`. v0.8.0's N1
  placeholder fix arrived with the merge (`github_safe`, `tools/publish_scrub.py:265`, used by `export`
  at `:688`); slice 07 confirms the exported files carry no bare `<seat>`/`<home>`/`<queue-item>`, and
  stops and asks the lead only if they do (the tool belongs to its owner, not this mission). Gate
  exit 0.
- **R28 Amendment 3 (doc only).** Where the refinement chain is documented after the merge (the README
  passage on refinement levels, `README.md:312` after `d14af12`), add a short note: after a `reoptimize` level, a conformer whose re-optimisation stalled is retried by
  a later `single_point` level, because stalls are not cached (eta's existing retry rule; TJ kept it).
  CHANGELOG `[0.9.0]` Documentation entry. No code change.

### Contracts (slice 01 owns the audit contracts, 03 the summary, 04 RunData; slices cite by name)

- **`BondChange`** (`orchestrator/topology_audit.py`, frozen, extra=forbid): `atoms` (tuple[int,int],
  i<j), `kind` (`spectator_broken|spectator_formed|active_broken|active_formed`),
  `distance_start_angstrom`, `distance_end_angstrom`.
- **`TopologyAudit`**: `n_bonds_reference`, `n_bonds_end`, `changes` (list[`BondChange`], sorted by
  atoms), `allowed_changes` (sorted pairs), `fragments_reference`, `fragments_end`, `intact_bool`.
  (M-3c: no full bond lists.)
- **`TopologyAuditRecord`** (`core/run_plan_models.py`): `node_id`, `template_id` (None for species),
  `component_index` (None for TS), `level_id`, `stage_kind`, `member_index`, `check`
  (`after_optimize|after_push|ts_sample|refined_ts`), `role` (`species_member|ts_sample|refined_member`),
  `start_matches_declared_bool` (None for TS), `audit`, `disposition` (`kept|excluded|recorded`),
  `reason_code` (str | None).
- **`SchedulerRun.topology_audits`**: list, default empty, omitted when empty, outside
  `result_projection`.
- **`RunPlan.topology_policy`**: `Literal["gate","report"]`, default `"gate"`, **omitted from the dump
  at its default**. **`SpeciesBinding.spectator_rings`**, **`TSTemplateBinding.spectator_rings`**:
  `list[list[int]]`, default empty, **omitted at default**. Every committed plan's `plan_sha256` is
  unchanged (R29).
- **`FORMING_DISTANCE_WINDOWS_ANGSTROM`** (T14; `core/ts_models.py`, slice 08): sorted element pair →
  `(min, max)` Å; ships C–N (1.55, 2.55) and C–O (1.55, 2.55), pending TJ's confirmation; no C–C entry
  (the global default [1.90, 2.90] applies); X–H added by v0.10.5. Envelope: min ≥ 1.0, max ≤ 3.5,
  max − min ≤ 1.0. `validate_transition_state` checks each forming bond against its pair's entry, else
  the options' default. **`TSValidation`** gains `forming_windows_angstrom` (`"i-j"` → (min, max)) and
  `forming_window_sources` (`"i-j"` → `default|element_pair`), both omitted when every bond used the
  default.
- **Reason codes:** `topology_changed:spectator_broken`, `topology_changed:spectator_formed`,
  `topology_changed:active_broken`, `topology_changed:active_formed` (snake_case like the existing
  `dropped` codes, `species.py:792`).
- **`summary.json`** (`reporting.SUMMARY_SCHEMA = 1`): `schema_version`, `eta_version`,
  `ranking_key`, `ranking_direction`, `csv_columns` (table → column list), `references` (list of
  `{citation, doi}`; Grimme 2012 whenever a ΔG column is written), `runs` (sorted per M-4a; each:
  `plan_sha256`, `run_file_sha256`, `nodes`, `cycles`, `selectivity`, `topology`, `candidates`).
  Canonical: sorted keys, `report_text` floats, NaN refused, `Infinity` as the `SchedulerRun`
  serializer writes it.
- **CSV columns** (fixed order; `;`-joined sorted lists):
  - `nodes.csv`: `plan_sha256, node_id, status, template_id_used, level_id, g_hartree, reason_code`.
  - `cycles.csv`: `plan_sha256, cycle_id, energy_level_id, temperature_k, delta_g_rxn_kcal_mol,
    energetic_span_kcal_mol, tdi_node_id, tdts_node_id, tdts_before_tdi_bool, tof_span_per_s,
    tof_sos_per_s, refused_reason`.
  - `selectivity.csv`: `plan_sha256, kind, major_pathway, ddG_dagger_kcal_mol,
    signed_ddG_dagger_kcal_mol, ratio, selectivity_percent, temperature_k`.
  - `topology.csv`: `plan_sha256, node_id, template_id, component_index, level_id, stage_kind,
    member_index, check, role, intact_bool, n_changes, change_kinds, disposition, reason_code`.
  - `candidates.csv`: `rank, plan_sha256, candidate_id, ranking_value_kcal_mol, status`.
- **`SchedulerRun.species_conformers`** (T12; `core/run_plan_models.py`, slice 04):
  `list[SpeciesConformerRecord]`, default empty, **omitted when empty** (added to
  `_omit_empty_review_lists`), **outside `result_projection`**, sorted by `(node_id, template_id,
  component_index, level_id)`. One record per `SpeciesUnitRecord` (same key), written by the scheduler
  where it appends that unit (`orchestrator/scheduler.py:744`) from the `SpeciesResult` that
  `run_species` already returns (`ensemble`, `dropped`); no re-derivation anywhere.
  - **`SpeciesConformerRecord`**: `node_id`, `template_id`, `component_index`, `level_id`,
    `temperature_k` (the ensemble's), `ensemble_gibbs_hartree`, `lowest_index`, `members`
    (list[`ConformerMemberRecord`], in ensemble order), `dropped` (list[`DroppedConformerRecord`],
    sorted by `source_id`).
  - **`ConformerMemberRecord`** (kept conformers): `member_index` (index in the ensemble),
    `source_ids` (sorted), `g_hartree`, `g_rel_kcal_mol` (vs the ensemble's lowest member, ×
    627.5094740631), `degeneracy` (1 | 2), `boltzmann_weight`, `frequency_key` (str; T15: the stage key
    of the `frequency` row the runner used for this record. The runner's `freq_key` dict,
    `orchestrator/species.py:910`, keyed by the record's `source_ids`, is exposed additively as
    `SpeciesResult.frequency_keys` (in-memory, kept records only, copied at `:928-933`; no result
    changes). The scheduler copies it here. It equals the key of that record's `kept` row in
    `SpeciesUnitRecord.frequency_dispositions` at the same level).
  - **`DroppedConformerRecord`**: `source_id`, `reason_code` (the runner's code verbatim:
    `energy_window`, `duplicate_after_push`, `mirror_partner`, `not_a_minimum`, `optimizer_stall`,
    `topology_changed:<kind>`, …). "Superseded by push" stays on `SpeciesUnitRecord.frequency_dispositions`.
- **RunData additions** (optional): `topology: list[TopologyEntry]` (record fields, atoms named
  symbol+index), `conformers: list[ConformerSet]` (`species_id`, `level_id`, `temperature_k`,
  `weights_recorded_bool`, members: `member_index`, `g_rel_kcal_mol`, `boltzmann_weight`,
  `disposition` (`kept` or the dropped `reason_code`)). Filled only from
  `SchedulerRun.species_conformers`; a record without it (v0.8.0 and earlier) gives
  `weights_recorded_bool: false` and members from the frequency dispositions with
  `g_rel_kcal_mol`/`boltzmann_weight` null, shown as "weights not recorded", never an error.
  - **`ConformerMember.frequency_id`** (T15/T16; `review/run_data.py:856`, `Name | None`, default None,
    optional; accepted by slice 04's re-audit, 3b3f931): a reference into the existing RunData
    `frequencies` list. It is set on the lowest member only, from
    `members[lowest_index].frequency_key`; `SCHEMA_VERSION` stays 1.
  - The mode table reads `FrequencyCompleted` through that reference: rows are chosen per (species,
    **level**) by key, never by kept-row order (T15).
  - Every species gets its lowest member's row, products and other non-TS-reactant species included:
    the export adds any such row missing from the existing `frequencies` list. No frequency data is
    duplicated; the only new RunData field is `frequency_id`.
- **TS-ensemble reason `seed:no_embedding`** (T17, R32; slice 09): `TSEnsemble.failed_reason` (free
  `str`, `core/selectivity_models.py:254`) gains this value. It is a member of `_FALL_THROUGH_REASONS`
  (`orchestrator/ts_fallback.py`) and appears verbatim in the fallback attempt records and in the
  failed ensemble of the node's `ts_units`. The node's own `reason_code` stays `all_templates_failed`
  (or `stopped:…`) as today. No new record field, no plan field.
- **Species reason `no_embedding`** (T17, R32; slice 09): a new key of `SPECIES_REASONS`
  (`orchestrator/scheduler.py:122`), class `template`. It appears in a species node's fallback attempts
  and as a refinement `failed_reason`.
- **Face descriptor `forming_bond_configuration`** (T21, R36; slice 12;
  `conformers/ts_sampler.py`): one ±1 per forming bond, in sorted order. Neighbours come from
  `bonds` with every forming pair removed. A bond with two defined ends is `sign V_i · sign V_j`
  (ADR-0042, reflection-invariant). A bond with one defined end (the other has fewer than two other
  neighbours, e.g. a nitroso O) is that end's `sign V_c`. That sign is the end's own handedness in
  the template's atom order, so a reflection flips it, and an `expected_face` entry for such a bond
  means that sign. `FaceDescriptorError` is raised when neither end is defined, or when a defined
  end's \|V\| < 1e-6 Å³. Reason strings (`face_undetermined`, `seed:face_undetermined`,
  `face_mismatch`, `seed:face_mismatch_pathway`) and the ±1 validators are unchanged.
- **Forming pairs are not bonds** (T21, R36; slice 12): `sample_ts_conformers` and
  `forming_bond_configuration` ignore any forming pair in `bonds`. The ensemble's `connectivity_changed`
  compares perceived graphs with the forming pairs removed from both sides, as `bond_changes` does.
  `perceive_bonds` and `seed_bonds` are unchanged.
- **`exo_start.json`** (T18, R33; slice 10): written in the Tier 4 tier × engine directory. It holds
  the relaxed TS1b_x start (a `MolecularState`), `t4.grafted_exo_start`'s summary dict as returned,
  and the relaxation wall in seconds. `walls.json` keeps its shape.
- **`TierCase`** (`tests/e2e/five_tier.py`): `tier`, `plan_paths` (per engine), `engines`,
  `assertions` (list of `TierAssertion`: `id`, `target`, `op`, `bound`, `unit`, `engine_scope`
  (`all|uma`), `kind` (`physics|wiring`), `source`).

### Tier 5 pins (resolve's transcription, H-2; slice 02 must match byte for byte)

Source: the Cheong & Houk 2004 SI (11 pages, sha256 `637a0c0b6f6de6bf72beb71626699a19a628cab08147351968d6f11198b51e5a`),
extracted 2026-12-01 by spec-resolve with the R14 procedure. **File format** (UTF-8, `\n` line ends,
trailing newline): line 1 the atom count; line 2
`<Label> - Cheong & Houk JACS 2004 SI p.<page or first-last> - SCF E = <scf> ZPE = <zpe> H(corr) = <h> G(corr) = <g> Hartree`
(values as printed; the SI prints thermal corrections, not totals, and states no level of theory);
then one line per atom `<El> <x> <y> <z>` with single spaces and the SI's coordinate strings verbatim.
Labels: `Proline enamine of propanal (anti, E)`, `Nitrosobenzene monomer`, `TS (R)-O-Anti-10`,
`TS (R)-N-Anti-12`, `TS (R)-O-Syn-11`, `Dimethylamine enamine of propanal (E)`, `TS O-13`, `TS N-14`,
`TS N-14'` (ASCII apostrophe).

| File (`tests/e2e/data/e2e9/xyz/`) | SI page | Atoms / formula | SCF E (Eh) | G(corr) (Eh) | Perceived fragments, SSSR rings | sha256 |
|---|---|---|---|---|---|---|
| `proline_enamine.xyz` | 10–11 | 24, C8H13NO2 | −517.868176899 | 0.169482 | 1; `[0,1,3,5,11]` | `03d92e7812a5cf79aa34cd51fc2c6bfd8a7e53c9e51e5f59fba15cf6a6efb386` |
| `nitrosobenzene.xyz` | 11 | 13, C6H5NO | −361.539779377 | 0.067192 | 1; `[2..7]` | `a67a13c8ce5b6d23c82b360a3b131219ffd482a5a20444a7a2860669456bce7d` |
| `O_Anti_10.xyz` | 1 | 37, C14H18N2O3 | −879.400303424 | 0.258334 | 2; `[3,4,5,6,7]`, `[24..29]` | `2cd7d2049e5f22a449131957639376e5c79ec29ab8020002b5ee27bcc23c363d` |
| `N_Anti_12.xyz` | 5 | 37, C14H18N2O3 | −879.397947055 | 0.262614 | 1; `[0,6,23,26,29]`, `[12,13,15,17,19,21]` | `8409539283a881a74e85c7045e707a79d4286a53aa29f5089cc6419b2041508e` |
| `O_Syn_11.xyz` | 2–3 | 37, C14H18N2O3 | −879.394276680 | 0.257437 | 2; `[3,4,5,6,7]`, `[21..26]` | `37b8745e9a9478cefff0799588adef9aebdc791fc3e923d0a17815b6033b9d4a` |
| `dimethylamine_enamine.xyz` | 11 | 17, C5H11N | −251.879305004 | 0.123352 | 1; none | `c5a0d7307043e7b567e9a24d0965fff8d4ba233379478feb3052634a4fede2ab` |
| `O_13.xyz` | 10 | 30, C11H16N2O | −613.392845232 | 0.213138 | 1; `[15..20]` | `e1c85604ba71b1a89752a0b24a0a6fd9599f0e1489e1f1ec42282cc958830319` |
| `N_14.xyz` | 10 | 30, C11H16N2O | −613.369373235 | 0.212086 | 1; `[8..13]` | `d8654c8696079b53314bf3f5dc1288cd891869b12c75c0f61781f54992a9a21d` |
| `N_14_prime.xyz` | 10 | 30, C11H16N2O | −613.399741147 | 0.214511 | 1; `[8..13]` | `0988c3cd15dc9c913823544e752881ebb837d08c947de30866111bcd311174cf` |

All nine pass formula and connectivity (every H degree 1, every C degree ≥ 3). Measured facts
(resolve, `perceive_bonds` at the SI geometries): O-Anti-10 forming C1…O19 2.163 Å (not perceived),
acid proton H18 on N20 (1.085 Å; O17…H18 1.505 Å); N-Anti-12 forming C8–N10 1.831 Å (perceived),
H4 on O3 (1.012 Å; O11…H4 1.675 Å); O-13 forming C11–O13 1.681 Å, N-14 C2–N4 1.750 Å, N-14′ C2–N4
1.775 Å (all perceived). Gas-phase header arithmetic (1 atm, kcal/mol, 627.5094740631 per Eh): proline
ΔE(N−O) 1.48, ΔG(N−O) 4.16; span ΔG(O-Anti-10 − enamine − PhNO) 18.39 (1 M: 16.50); dimethylamine
ΔG(N-14′ − O-13) −3.47, ΔG(N-14 − O-13) +14.07. **N-14 as labelled lies 14 kcal/mol above O-13; N-14′
reproduces the paper's N-major sign**, so the plan uses N-14′ for the N pathway and TJ confirms (R31).

### Measurements

**For resolve, after this compile, in GPU gaps beside slices 01–04 (heavy, SR-2):**

- **PM1 Tier 5 UMA go/no-go (ADR-0040, H-1).** At the nine SI geometries: UMA ΔE + UMA quasi-RRHO
  (FD Hessian; TS imaginary mode excluded; σ from the perceived graph; 1 M, 298.15 K). Projected:
  the span vs [16, 28] and the proline gap vs > 1.0 and the dimethylamine gap vs < 0, each with the 1
  kcal/mol margin; A2 at each TS (one mode below −50 cm⁻¹, forming-bond overlap ≥ 0.60). Also a UMA
  TS-ensemble timing at O-Anti-10 (M-8b). Verdict per gap: **window** (margin met) or
  **direction-only** (Q-R1 A); a wrong sign or an A2 failure is a **fail** and goes to TJ before
  slice 05.
- **PM2 Harness wall time.** From v0.8.0 slice 14/15 proofs and its acceptance record walls (read),
  plus one GFN2 Tier 1 run: per tier × engine wall; sets slice 06's `timeout`s (2 × measured,
  ≤ 5400) and confirms the total fits one slice.
- **PM3 Tier 5 GFN2 smoke.** One GFN2 TS optimisation from O-Anti-10 (`MemoryMax=3G`, 6 GiB floor),
  with its wall (feeds PM2).

The PM results go to the lead on a row; slice 05 records the PM1 verdict it applies.

**In-slice (offline):** M1 (slice 01, R8).

### Blast radius (measured: `hyper_ledger.py impact --files` at `35175bb`)

Start nodes: `eta_rxncat_cli`, `eta_rxncat_core`, `eta_rxncat_review`, `eta_rxncat_scheduler`,
`eta_rxncat_selectivity`, `eta_rxncat_species_runner` (files `orchestrator/species.py`, `refine.py`,
`ts_ensemble.py`, `scheduler.py`, `core/run_plan_models.py`, `review/run_data.py`,
**`review/export.py`** (C-1), `review/bundle.py`, `cli.py`). Blast radius: those plus
`eta_rxncat_conformers`, `eta_rxncat_energetic_span`, `eta_rxncat_engines`, `eta_rxncat_enumerator`,
`eta_rxncat_integration`, `eta_rxncat_mapping`, `eta_rxncat_optimize`, `eta_rxncat_store`,
`eta_rxncat_thermo`. Unmapped: none.

New nodes (added at compile with `hyper_ledger.py ensure-node`): `eta_rxncat_topology_audit`
(`src/eta_rxncat/orchestrator/topology_audit.py`, its unit tests), `eta_rxncat_reporting`
(`src/eta_rxncat/orchestrator/reporting.py`, its unit tests).

| Area | Files | Change | Slice |
|---|---|---|---|
| orchestrator | `topology_audit.py` (new), `species.py`, `refine.py`, `ts_ensemble.py` (record only), `scheduler.py` (collect) | audit | 01 |
| core | `run_plan_models.py` (records, plan fields, serializers) | additive, digest-neutral | 01 |
| review | `export.py` (C-1 test only; records carried) | none or carry | 01 |
| tests/e2e data | `tests/e2e/data/e2e9/**`, `test_e2e9_tier5_data.py` | Tier 5 | 02 |
| orchestrator, cli | `reporting.py` (new), `cli.py` (`summary`) | reports | 03 |
| review | `run_data.py`, `export.py`, `bundle.py` | sections, views | 04 |
| tests | `tests/e2e/five_tier.py`, `test_e2e9_five_tier.py`, `tests/unit/test_five_tier_harness.py` | harness | 05 |
| tests/docs | `tests/e2e/acceptance_record_v090.py`, `docs/prd/v0.9.0/**` | heavy run, record | 06 |
| release | `pyproject.toml`, `__init__.py`, `uv.lock`, README, CHANGELOG, DISCREPANCIES | verdict | 07 |
| conformers, orchestrator | `conformers/ts_sampler.py` (face rule, forming pairs stripped), `orchestrator/ts_ensemble.py` (connectivity compare), `tests/unit/**` | product fix, digest-neutral (T21) | 12 |

### Execution checklist (build order; one slice at a time, each separately audited)

| Slice | Name | Heavy? | Depends on | TJ needed |
|---|---|---|---|---|
| 01 | starter-topology-audit | no | — | — |
| 02 | tier5-data-cycle | no | 01 | early row R31 (non-blocking) |
| 03 | summary-reports | no | 01 | — |
| 04 | bundle-views | no | 01 | — |
| 08 | pair-forming-window | no | 01 | C–N/C–O values pending TJ's confirmation |
| 05 | five-tier-harness | no | 02, 03, 04 (T1 reads `species_conformers`), 08; PM1 (FAIL) and TJ's Decision 1 (A) are both in hand | — |
| 09 | ts-no-embedding-outcome | no | 05 (its harness), 08; builds only after slice 06's running T1–T4 and GFN2 per-node runs finish | — |
| 10 | t4-relaxed-exo-start | no | 05 (its harness); built after 09's commit (same files, no logical dependency) | — |
| 11 | fork-proof-pins | no | 09 (its pin test); built after 10's audit, before 06's audit and 07 (files disjoint from 10 and 06) | — |
| 12 | terminal-face-forming-bonds | no | 09, 11; built now, while no engine runs on the main checkout; audited before slice 06's Tier 5 reruns | — |
| 06 | five-tier-e2e-phase3 | **yes** (only heavy slice) | 04, 05, PM2, PM3; **09 before its UMA Tier 5 run resumes** (T17; T1–T4 may run first, the lead's order); **10 audited before t4-gfn2 and t4-uma rerun** (T18); its own R35 harness fix (T20) committed before both T5 assembles rerun; **12 audited, then Tier 5 rerun on BOTH engines (all five TS nodes each) and both T5 assembles, then 06 finishes** (T21) | writes the Phase 3 row body |
| 07 | verdict | no | 06 + TJ Phase 3 + v0.8.0 merged | Phase 3 |

**Critical path:** compile → 01 → 02 → 03 → 04 → 08 → 05 → 09 → 10 → 06 → TJ Phase 3 (+ v0.8.0 merge) → 07
(slice 08 added in replan, T14; it builds before 05). PM1 landed (FAIL on the proline sign, T14) and
TJ answered Decision 1 = A (T16), so slice 05 may start once 08 is audited. Slice 09 (T17) was added
when slice 06's first UMA Tier 5 run crashed on an unembeddable TS sample set. It builds and is
audited before slice 06 resumes UMA Tier 5. Slice 10 (T18) was added when slice 06's t4-gfn2 run
showed the harness feeding TS1b_x the unrelaxed exo graft. Order after it: 09 and 10 built and
audited, then t4-gfn2 and t4-uma rerun, then UMA Tier 5, then slice 06's audit, then 07. Slice 11
(T19) was added when slice 09's full suite showed 8 float pins that hold in only one `uv.lock` numpy
fork. It builds after 10's audit, may build while slice 06's heavy runs are in progress (tests only),
and is audited before slice 06's audit and 07. T20 added no slice: slice 06's t5-gfn2 assemble
failed a UMA-scoped row GFN2 could not compute, so slice 06 itself fixes `evaluate_row` (R35) and
reruns both T5 assembles after the fix (engine runs do not use `evaluate_row`). Slice 12 (T21) was
added when slice 06's UMA Tier 5 run failed TS_dma_O on `seed:face_undetermined` (a terminal nitroso
O) and TS_proline_N on `seed:no_embedding` (a perceived forming bond). Order now: 12 built and
audited → slice 06 reruns Tier 5 on GFN2 and UMA (all five TS nodes each; GFN2's TS_dma_O/N outcomes
may also have been this defect) and both T5 assembles → slice 06's audit → TJ Phase 3 → 07.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
  without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
  carry no queue ids, seat addresses or home paths.
- **SR-2 Heavy runs** (slice 06, resolve's PMs, and their audits only). A blocking host check in its
  own call (or a loop that exits non-zero), output kept in the proof; never echo-then-run. UMA:
  strict 12 GiB `MemAvailable` floor. GFN2: `systemd-run --user --scope -p MemoryMax=3G -p
  MemorySwapMax=0`, 6 GiB floor. (DFT: `MemoryMax=6G`, 8 GiB floor — not used.) A cap kill or timeout
  is stop-and-report; never lower a floor, never retry larger. **Since TJ's host-queue rule (12-01
  ~20:45Z; T16), which replaces "eta gets the host first" and the before/after announcements,** every
  heavy command goes through the shared first-come line:
  `hacf-host.py job run --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`.
  - No `--gpu` flag; the in-slot host check covers the GPU.
  - The host check runs first INSIDE the slot, with the floors above; a refusal is reported, not
    looped on.
  - Exit 75 means busy: re-submit; it is never a verdict.
  - A lower UMA floor measured for resolve's overnight precompute applies to that runner only, never
    here.
  `TMPDIR` on disk (the lead's brief
  names it), scratch cwd, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (without it the xtb
  E2E silently skips).
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates committed
  alone and checked with `git show --stat`; only TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free compared lists; re-dedup after any geometry change;
  real test outcomes; tolerances measured, not guessed; doc claims derived from records; host-check
  output retained; contracts named field by field here and slice text kept in step.
- **SR-5 Process.** Task 1 `python3 .agents/scripts/hyper_codegraph.py index` (prints `index: ok`);
  `hypergraph_updater.py --from-diff <start> --apply` **once** after the commit (re-index first; a
  rerun needs `git restore spec/compiled/architecture.yml` and a disclosure); ruff format oracle only
  `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`; edits via
  Write/Edit; plain literal `rm -f`; no new dependency; never edit `architecture.yml` by hand; stage
  named files only; no push, tag or promote; never touch older missions or `PRDs/`; commits under the
  machine's git identity with the two footer lines (`Agentic-Assistant: OpenRig (Claude Code harness)
  · model <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)`, version from
  `.agents/hacf-manifest.json`), no co-author trailer, never `--no-verify`. Ledger description cap
  2000 chars (compress first above 1700). **Never run a bare `uv sync` on the main checkout** (it
  strips the extras; T17). The only allowed form is `uv sync --extra gpu --extra mlip-uma --extra
  opt-geometric` (`mlip-mace` is exclusive with `mlip-uma`, ADR-0010).
- **SR-6 Citations.** Any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497; every
  paper relied on is in README `### References` and re-cited in the E2E docs; verified DOIs only;
  `tests/unit/test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a black
  box through eta's wrapper.

### Starter and plan discrepancies (slice 01's `docs/prd/v0.9.0/DISCREPANCIES.md`)

Zip `PRDs/Eta-RxnCat-v0.9.0.zip` (sha256 as `docs/prd/PLAN_DISCREPANCIES.md` records it) is reference
only, unzipped byte-identical to `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/` with the starter `.ruff.toml`
gate inside it (ADR-0007).

| Id | Zip / plan | Real code | Resolution |
|---|---|---|---|
| DV-01 | `topology_audit.py` hardcodes covalent radii, factor 1.25 | `perceive_bonds`, covFactor 1.3 | R1 (T1) |
| DV-02 | `TopologyDiffReport` with free-text `warnings` | code-only reasons | R2, Contracts |
| DV-03 | audits only edges touching a non-active atom | whole-graph diff vs declared graph, then classify | R2, H-4 |
| DV-04 | `reporting.py` CSV only | JSON + CSV | R9 |
| DV-05 | `WorkflowExecutionReport`, `GraphOrchestrator` | `SchedulerRun`, `run_plan` | R9, R17 |
| DV-06 | columns `delta_g_dagger_kcal`, `ddg_dagger_kcal`, `ee_percent`, `tof_s_inv`, `cache_misses` | `ddG_dagger_kcal_mol`, `selectivity_percent`, `tof_span_per_s`; no `cache_misses` | Contracts |
| DV-07 | `MolecularState(name=…)`, `coords_array()` | no such field/method | real model |
| DV-08 | fixture YAML: `node_id`, `template_id`, `stage:`, engines `uma`/`pyscf`, `concentration_mol_l` | schema 1 (`id`, `kind:`, `uma_direct`, `standard_state_mol_l`) | R30, R18 |
| DV-09 | harness: one `e2e` marker, `tests/e2e/fixtures/`, no tiers | `e2e`+`slow`+engine markers; `tests/e2e/data/` | R17, R18 |
| DV-10 | zip pyproject: `geometric` core, one `mlip` extra, version 0.9.0 | `opt-geometric` extra, `mlip-mace ⟂ mlip-uma` (ADR-0010) | not adopted |
| DV-11 | plan PR #16 names both modules under `orchestrator` | same | adopted |
| DV-12 | PD-011/PD-012: zips put Tier 5 at v0.8.0 | plan puts it at v0.9.0 (Q-E1 A) | this release |
| DV-13 | TJ builder's O-Anti TS literal: 35 atoms | SI: 37 atoms (C14H18N2O3) | R14, SOURCES |

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

- **Topology audit:** one perceiver; minima vs the SMILES graph right after optimize and after each
  push, gated per member before dedup/window; TS samples record-only; plan fields digest-neutral.
- **Summary reports:** derived only from `scheduler_run.json` + plan; schema 1; fixed CSV columns;
  pairing by recomputed `plan_sha256`; ranking key stated.
- **Frequency view scope:** mode table only until eta stores intensities (Q-R2 C).
- **Master plan (PROPOSED edit for TJ, not made):** v0.9.0 gains "topology, conformer and frequency
  mode-table views" and "first eta-computed (minimal one-pair) catalytic cycle (Tier 5)".

### Dependencies

Runtime unchanged (numpy, scipy, pydantic, pyyaml, rdkit, pyscf core; engine extras as v0.8.0).
Engines: `xtb_subprocess` GFN2 (ADR-0021), `uma_direct` uma-s-1p2p1 (ADR-0020). Inputs: the v0.8.0
scheduler, RunPlan, `analyze_cycle`, RunData v1 + network/cycles sections, the review bundle; the SIs
(planning inbox, never committed).

## 6. Negative Constraints

- **DO NOT** add a covalent-radii table or a second bond perceiver.
- **DO NOT** change any TS gate, exclusion code, identity rule (ADR-0035) or v0.8.0 TS result.
  (R36 changes only *when* `face_undetermined` and `connectivity_changed` fire: for a terminal forming
  end, or a forming pair the perceiver sees. No code string and no existing result changes.)
- **DO NOT** change the `plan_sha256` of any existing plan or the `result_projection` of any existing
  run (C-1, M-3).
- **DO NOT** tune the perceiver factor in-slice; a spurious diff is stop-and-report (R8).
- **DO NOT** compute summaries from the store, or invent a network-wide energy reference.
- **DO NOT** plot intensities eta did not compute; no spectrum or stick plot in v0.9.0 (Q-R2 C).
- **DO NOT** add networkx, pandas, ase or any dependency; no new JS.
- **DO NOT** change graph schema 1, existing RunPlan fields, stage keys or cache payloads.
- **DO NOT** commit TJ's builder script, his YAMLs, or any SI file; never write a PDF file name.
- **DO NOT** gate GFN2 on a literature window (ADR-0047).
- **DO NOT** run any heavy command outside slice 06 and resolve's PMs; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote a candidate.
- **DO NOT** open Eta_Scripts/nMap; geomeTRIC stays a black box.
- **DO NOT** edit `PRDs/`; plan changes are PROPOSED.
- **DO NOT** start slice 07 before v0.8.0 is released and merged into this branch.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Digest break makes v0.8.0 records unexportable (C-1) | high if unmitigated | G3 fails | Digest-neutral fields + pinned-sha256 and export tests (R29) |
| UMA misses Tier 5's solvated windows in gas phase | medium | T5 UMA red | PM1 before slice 05; Q-R1 A direction-only fallback; a sign fail goes to TJ |
| Perceiver flips on stretched/dative bonds → false exclusions | medium | minima lost | M1 vs declared graph first; `report` policy; TS untouched |
| `gate` default changes earlier tiers' results | low | regressions | e2e8 projection test (R29); Phase 3 body lists every exclusion |
| Tier 5 cycle not expressible in `CycleSpec` (proline, water) | low–medium | T5 cycle rows | slice 02 offline proof; replan if not |
| SI label ambiguity (N-14 vs N-14′) | measured | wrong N pathway | N-14′ used; early TJ row R31 |
| 37-atom TS fails to converge on GFN2 | low–medium | T5 GFN2 red | PM3; GFN2 windows report-only |
| UMA graft stall in Tier 3 (M-8a) | medium | slice 06 stalls | v0.8.0 stall cap; Tier 5 UMA first |
| Harness too long for one slice | medium | slips | PM2 sizing; one tier × engine per command |
| Merge of v0.8.0 conflicts (root SPEC.md, lore ids, README) | medium | verdict delay | lead merges before 07; lore ids re-checked at the merge |
| Publish scrub catches SI names or home paths | medium | push blocked | SR-1; SOURCES cite DOI + page only |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | Audit unit tests (dissociation, ring opening, proton shift, intact, declared ring, push path) pass; TS suites pass with identical exclusion sets; M1 table in proof. |
| G2 | `eta-rxncat summary` on two real committed `scheduler_run.json` + plan pairs: byte-identical across two writes and both argument orders; header, pairing-refusal and ranking tests. |
| G3 | v0.7.0 and v0.8.0 RunData documents read unchanged; pinned `plan_sha256` test and v0.8.0 export test pass; bundle render check 0 CSP violations. |
| G4 | `test_e2e9_tier5_data.py` passes on files byte-equal to the pins; `test_references` green. |
| G5 | Offline harness test shows every assertion row and one physics mutation per tier failing. |
| G6 | Slice 06: ten tier × engine runs with skips = 0; UMA rows pass in the form PM1 fixed; `ACCEPTANCE_RESULT.json` fail-closed; Phase 3 row body written. |
| G7 | Merge gate passed; 0.9.0 everywhere; CHANGELOG (incl. `gate` default and amendment-3 note); DISCREPANCIES marked; design export; `publish_scrub.py` exit 0. |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.9.0.1 | slices/01-starter-topology-audit | Log the v0.9.0 starter as reference only, measure the perceiver against declared graphs, then add the covalent topology audit that gates minima per member before dedup and the energy window and records TS samples, with digest-neutral plan fields and SchedulerRun.topology_audits outside result_projection. |
| OPR.0.9.0.2 | slices/02-tier5-data-cycle | Re-transcribe the nine Tier 5 structures from the Cheong and Houk 2004 SI byte-equal to the pinned sha256s, check and cite them, and write the Tier 5 plans with the minimal one-pair cycle and the early TJ confirmation row body. |
| OPR.0.9.0.3 | slices/03-summary-reports | Add orchestrator/reporting.py and eta-rxncat summary to derive a canonical summary.json and fixed-column CSVs from scheduler_run.json files paired with their plans by recomputed plan_sha256, with a stated candidate ranking. |
| OPR.0.9.0.4 | slices/04-bundle-views | Add optional topology and conformer sections to RunData v1 and render topology, conformer and frequency mode tables in the review bundle under the unchanged CSP with no new JS and no spectrum plot. |
| OPR.0.9.0.5 | slices/05-five-tier-harness | Build one parametrized five-tier E2E harness over a table of named assertion rows with plans for every tier and engine, each tier asserting physics, topology and its summary row, proven offline to fail on mutated records. |
| OPR.0.9.0.6 | slices/06-five-tier-e2e-phase3 | Run the five-tier harness on GFN2 and UMA as the release's only heavy slice, commit candidates alone, build the review bundle, generate the acceptance record fail-closed, write the cited E2E doc and the Phase 3 row body from this slice's own outputs. |
| OPR.0.9.0.7 | slices/07-verdict | After TJ's Phase 3 answer and the v0.8.0 merge, set version 0.9.0, write the CHANGELOG and README with the stalled-conformer retry note, export the scrubbed design documents and close on a verdict from real suite runs. |
| OPR.0.9.0.8 | slices/08-pair-forming-window | Make the TS validator's forming-distance identity check use a measured default window per forming-bond element pair (C-C unchanged; C-N and C-O pending TJ's confirmation), with no plan field, the window used recorded per bond, guards against widening, and every existing plan's validation and digest unchanged. |
| OPR.0.9.0.9 | slices/09-ts-no-embedding-outcome | Make a TS node whose sampler cannot embed a fragment (seed:no_embedding) or a species node whose conformer generation cannot embed (no_embedding) a recorded outcome that falls through to the next template instead of a crash, so the plan continues and writes scheduler_run.json, with successful runs byte-equal and the Tier 5 harness reporting the attempt reason. |
| OPR.0.9.0.10 | slices/10-t4-relaxed-exo-start | Make the five-tier harness run Tier 4's pruned plan with TS1b_x starting from the exo graft relaxed on that run's engine by t4.grafted_exo_start, exactly as v0.8.0 did, never the pure graft from the committed yaml, with the Tier 4 rows unchanged and strict. |
| OPR.0.9.0.11 | slices/11-fork-proof-pins | Make the full default suite pass in both uv.lock numpy forks (extras numpy 2.4.6, no extras numpy 2.5.5) by comparing the eight float-output pins to committed snapshots whose sha256 equals the unchanged pins at a 1e-12 relative tolerance, and the geomeTRIC dihedral test to its documented recovery ladder, with tests only and no re-pin. |
| OPR.0.9.0.12 | slices/12-terminal-face-forming-bonds | Make a forming bond with a terminal end take its face sign from the end that has two other neighbours, raising only when neither end can be judged, and make the TS sampler, the face descriptor and the ensemble's connectivity check ignore forming pairs in the perceived bonds as their contracts say, with every existing face, sample, record and projection byte-equal. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
