---
id: OPR.0.10.5
mission: release-0.10.5
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope mission create)"
created: "2026-12-10"
intent: "eta v0.10.5: charged closed-shell species run end to end (open-shell stays refused), proven by a gas-phase Cl- + CH3Cl identity S_N2 E2E gated against a verified benchmark; the signed bond-motion TS identity check (G-E) that the S_N2 and the next metal cases need; and the v0.10.4 dedup follow-ups (mirror check on the pairing, pairing hard cases II, a pre-filter for dedup runtime, an import ban)."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0001, ADR-0003, ADR-0010, ADR-0014, ADR-0016, ADR-0019, ADR-0025, ADR-0027, ADR-0034, ADR-0035, ADR-0036, ADR-0044, ADR-0047, ADR-0050, ADR-0093, ADR-0094, ADR-0095, ADR-0097, ADR-0098, ADR-0101, ADR-0102, ADR-0103, ADR-0104, ADR-0105, ADR-0106]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.5 — charged closed-shell species, G-E, and the v0.10.4 dedup follow-ups

## Intent

eta v0.10.5 does four things:
- It lifts the bind refusal for charged closed-shell species. Open shells, neutral-only engines, charged sampling
  and charged candidates stay refused at bind.
- It builds G-E, the signed bond-motion TS check of ADR-0094 item 4, in its own opt-in module, with TJ's per-bond
  score.
- It proves both on a gas-phase Cl⁻ + CH₃Cl identity S_N2 (charge −1), gated against Parthiban 2001's central
  barrier.
- It ships the v0.10.4 dedup follow-ups: the mirror check on the pairing (with `PairingError` caught once), the
  pairing hard cases II, the CX₃ free-rotor extension, the import ban, and a moments pre-filter plus a profiled
  pairing.

Compiled by resolve on 2026-12-10 from:
- `spec/active/Draft_PRD.md` (sha256 `35ef3343948f6e45859f9c0e8bc49c09ea71c35fa2f06b8299b22cb7507a805a`);
- `spec/active/RedTeam_Report.md` (sha256 `3b628032551d9bd0b5b72b8bcba17b8ffe639259d2aa672c34cd9069ffd69849`;
  0C/2H/8M/7L/2I);
- resolve's Phase A dispositions and measurements (PM-C1, PM-D1, PM-D2);
- TJ's answers below.

The base is `ee61631`, on branch `feature/eta-rxncat-v0.10.5`. Code facts were read at `ee61631`, and where a
builder finds the code differs, the code wins and the difference is a finding.

**Compiled in two batches (R17).** Batch 1 is this spec and slices 01–05. Batch 2 (slices 06–07) is compiled by a
fresh resolve session from this spec, the ledger, and resolve's Phase A notes (`<planning>/v0.10.5-charged/resolve/`).

### TJ decisions (verbatim; binding). Cite by date and time, never by queue id.

| Id | When | Text | Effect |
|---|---|---|---|
| Q-J1 | 12-01/12-04 | "A: Neutral case gates (Rec)" | Charged closed-shell support lands in core; open shell stays refused |
| Q-X1 | 12-04 | "A: Gas-phase SN2 (Rec)" | The charged E2E is a gas-phase S_N2 with a verified benchmark |
| Q-J6 | 12-04 | A: Parthiban 2001, printed numbers only | The benchmark |
| Q-J4 / Q-T1 / Q-T2 | 12-04 | A; "Each bond must move right (Rec)"; C "Per-TS (Ru rule)" | G-E's content (ADR-0094 item 4) |
| Q-D3 | 12-04 | "B: move it too" | The mirror check moves onto the pairing, own ADR |
| 12-08 TS rule | 12-08 ~15:00Z | "We should be scoring all bonds and in the correct coordinate system" | G-E's per-bond score is the 12-08 score (below) |
| v0.10.4 Phase 3 | 12-09 ~16:45Z | "NHC accepted; search cap is fine, is it hard coded?" | Search-cap coverage is out |
| **Q-K1** | 12-10 ~04:20–04:40Z | "A as drafted (Rec)" | G-E is built here (slice 02), in its own opt-in module (red team H-1 fix) |
| **Q-K2** | 12-10 ~04:20–04:40Z | "A + C (Rec)" | Moments pre-filter at 2× tolerance, plus profiling and speeding up the pairing (slice 06) |
| **Q-K3** | 12-10 ~04:20–04:40Z | "±3.0 kcal/mol (Rec)" | S_N2 gate: sign + \|ΔE‡(UMA) − 13.61\| ≤ 3.0 kcal/mol, ΔE with no ZPE; GFN2 report-only |
| **Q-K4** | 12-10 ~04:20–04:40Z | "A: with Pd v0.10.7 (Rec)" | The labile metal-bond declaration moves to v0.10.7; the CHANGELOG says so |
| **Q-K5** | 12-10 ~04:20–04:40Z | "B: yes" (against the recommendation) | The free-rotor rule extends to CX₃ (X = F, Cl), with a strict contact test (slice 05) |
| **S_N2 page** | 12-10 ~03:50Z | "1A 2A 3A 4A" | (1) gate values 0.85 / 0.70 / 0.02; (2) per-bond score in Cartesian coordinates; (3) gate the complex and TS only (barrier from the complex); (4) the mirror g check drops all guard singletons |

On the S_N2 page, the lead corrected item 4's wording ("metal-guard" → all guard singletons) to TJ through the
advisor, and TJ did not object. The advisor's four page notes are folded in, per the lead's ruling, in §5 and the
slices:
- the marked thresholds are a regression guard, and the Q-K3 energy check is the independent test;
- the noise band may rise when re-measured on a non-symmetric saddle, and a raised value goes to TJ first;
- skipping the optimiser for a single-atom species is backlog;
- the PM-D2 coverage gap is stated.

On Q-K5, the advisor told TJ this risk, and the CX₃ ADR records it: merging 60° CF₃ rotamers can hide a distinct,
lower conformer, because F makes real contacts (an H-bond acceptor, or an ion pair as in CPA).

## 1. Introduction & Goals

**Problem.**
- eta refuses every charged node at bind (`orchestrator/run_plan.py` ~245 → `_check_neutral_closed_shell`
  ~398-404, `charged_run_not_supported_v080`), although the engines below already carry charge.
- Form/break TSs (the S_N2 here, then Ir, Pd and Ni) need a TS check that also sees the breaking bond (G-E). It is
  not built: `breaking_bonds` feeds only the identity exemption (ADR-0095).
- v0.10.4 left five dedup follow-ups (README Roadmap):
  - the mirror check on the old automorphism RMSD;
  - pairing hard cases;
  - the dedup share of a job's wall time (14.9 % NHC, 29.7 % CPA);
  - an import ban on copyleft RMSD tools;
  - and, found by the red team (M-4), an uncaught `PairingError` at every pairing site.

### Goals (each gated in §8)

1. Charged closed-shell plans bind and run, and every not-yet-safe charged path is refused at bind with a closed
   code.
2. G-E is built as an opt-in module and judges a form/break TS on the signed vector and on each declared bond's
   direction and per-bond score. No shipped key or record moves.
3. The S_N2 central barrier on UMA passes TJ's window against 13.61 kcal/mol, with G-E passing at the TJ-marked
   values.
4. The mirror check runs on the pairing with zero changed decisions on the replayed records. `PairingError` becomes
   a recorded fail-safe outcome.
5. The pairing hard cases II and the CX₃ rotor rule are pinned by tests, and copyleft and dev-only RMSD imports are
   banned from `src/`.
6. Dedup costs less: the moments pre-filter (merge lists byte-identical) plus a profiled pairing. The measured
   shares are reported, never tuned.

## 2. Confidence Mandate

**Score: 9/10.**

**Settled:**
- TJ answered every open row (Q-K1…Q-K5) and marked the S_N2 page.
- Every red-team finding has a disposition (§5 table).
- **PM-C1** measured the S_N2 at both levels. Every pick converges to one D₃ₕ saddle, and G-E passes with margin.
  - Step 0 of Q-K3 is unsealed and passes: UMA ΔE‡_cent = **14.20 kcal/mol** (|Δ| 0.59 ≤ 3.0).
- **PM-D2:** the new mirror check, without guard singletons in the g check, changes 0 of 362 decisions on 162
  replayed entries.
- **PM-D1:** the moments filter skips no merged pair on six blocks and 40 ensemble merges.

**Still open (not blocking):**
- The noise band's re-measure on a non-symmetric saddle (slice 02; a raise goes to TJ).
- The CX₃ replay result (slice 05; any change goes to TJ's Phase 3 page).
- Whether the pairing speedup brings NHC and CPA under 10 % (slice 06; reported either way).

## 3. Scope

### In scope

| Item | Source | Slice |
|---|---|---|
| Charged closed-shell bind and refusals C-1…C-8; bind-time `charged_run_not_supported_v070` (L-1); `seed:no_anchor` falls through (L-2) | Q-J1 A; red team L-1, L-2 | 01 |
| G-E in `optimize/prfo_bond_motion.py`: signed pick, signed overlap, per-bond score, three-state direction, opt-in records, precedence with `single_negative` | Q-K1 A; ADR-0094 item 4; H-1, H-2, M-1, M-2, M-7, L-3 | 02 |
| The S_N2 E2E: case dir (`cpx` + `ts` only), seed script, plans, SOURCES, tutorial, UMA + GFN2 runs, `ACCEPTANCE_RESULT.json`, Phase 3 row | Q-X1 A; Q-K3 A; page 1A–3A | 03 |
| The mirror check on the pairing; `PairingError` caught once in `EnsemblePairing` (all six sites) | Q-D3 B; page 4A; M-3, M-4 | 04 |
| Pairing hard cases II (unit tests); the CX₃ free-rotor extension (ADR amending ADR-0098); the import ban (AST) | Roadmap; Q-K5 B; M-5, L-5 | 05 |
| The moments pre-filter (2× tolerance) plus profiling and speeding up the pairing | Q-K2 A + C; M-6 | 06 (batch 2) |
| Verdict: versions, CHANGELOG (Q-K4 move noted), README, scrub | — | 07 (batch 2) |

### Out of scope (notes only)

- **Search-cap coverage (RT-10).** TJ closed it 12-09: "search cap is fine". `max_research` is plan-settable.
- **Capped σ.** Built in v0.10.0.
- **The metal bond rule** (labile declaration). It moves to v0.10.7 with Pd (Q-K4 A), and slice 07's CHANGELOG
  says so.
- **The SI extractor (T12).** Backlog.
- **Open-shell runs, charged sampled TSs, charged graph-species sampling, charged enumeration, implicit solvent.**
  Each is refused with a closed code.
- **Mirror degeneracy for `perceived_graph` species.** g = 1, a known limit stated in the mirror ADR.
- **G-E weighting for three-centre steps (Ni).** Decided at Ni's planning.
- **The separated S_N2 reactants** (`[Cl-]`, CH₃Cl) and the complexation and overall rows, per page 3A.
  - **Backlog:** skip the optimiser for a single-atom species. PM-C1 found geomeTRIC fails on one atom, while the
    Hessian, modes and thermo run.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Slice |
|---|---|---|---|
| US-001 | As a user, I want a plan with charged closed-shell nodes to bind and run | A charge −1 and +1, multiplicity-1 plan binds and runs on fake engines. The species and TS paths, the barrier composition and the reports carry the charge | 01 |
| US-002 | As a user, I want what eta cannot yet do with charge refused before any engine call | Each refusal of C-1…C-6 fires in `bind_plan` with its closed code | 01 |
| US-003 | As a maintainer, I want neutral plans unchanged | The v0.9.0 digest-pin set and every shipped case plan keep `plan_sha256` and every stage key. `sha256(optimize/prfo.py)` equals the base. No byte pin moves unless pre-ruled | 01, 02 |
| US-004 | As a user, I want a form/break TS judged on each declared bond | An opted-in TS is picked and validated on the signed vector, with each bond's direction and per-bond score. CPA's `breaking_bonds [0, 1]` (not opted in) is byte-unchanged | 02 |
| US-005 | As TJ, I want each per-TS value marked by me before anything compiles on it | The S_N2 values are 0.85 / 0.70 / 0.02 (page 1A, 12-10 ~03:50Z). A raised noise band goes back to TJ | 02, 03 |
| US-006 | As a user, I want charged chemistry proven against literature | UMA ΔE‡_cent(cpx → ts) has the right sign and lies within ±3.0 of 13.61 kcal/mol. GFN2 is report-only | 03 |
| US-007 | As TJ, I want the mirror check on the same pairing as the dedup | The mirror check runs on the pairing, with the g check built without guard singletons. Zero changed decisions on the 162 replayed entries. `PairingError` is a recorded outcome | 04 |
| US-008 | As a maintainer, I want the pairing's hard shapes pinned | Five unit tests, with expectations computed from ADR-0098's numbers first | 05 |
| US-009 | As TJ, I want CF₃/CCl₃ rotamers treated like methyls unless in contact | The CX₃ rule with a strict contact test. Every merge the rule changes on the stored blocks goes to TJ's page | 05 |
| US-010 | As a maintainer, I want copyleft and dev-only RMSD tools kept out of `src/` | An AST import test, plus a negative test that the oracle's subprocess use passes | 05 |
| US-011 | As a user, I want dedup to cost less, with merges unchanged | Byte-identical merge lists; the share reported as measured | 06 |
| US-012 | As a user, I want a TS sampler fault on one node not to crash the plan | `_anchor`'s `ConformerInputError` → the recorded outcome `seed:no_anchor`, which falls through | 01 |

## 5. Technical Specifications

### Finding dispositions (red team 0C/2H/8M/7L/2I; resolve Phase A, accepted by the lead 12-10)

| Id | Disposition | Slice |
|---|---|---|
| H-1 | Accept. G-E lives in `optimize/prfo_bond_motion.py` on ADR-0101's pattern, and `prfo.py` stays byte-unchanged. The switch is keyed (`opt.initial_mode` + module sha) only when opted in. **Precedence:** the seed search and refine use the signed pick; an ensemble re-search with `single_negative` applies ADR-0101 first and falls back to the signed pick | 02 |
| H-2 | Accept. The share **is** TJ's 12-08 per-bond score (R-2 below). The two-sided rule stays (ADR-0094 item 2 CANON) | 02 |
| M-1 | Accept. Four explicit stop conditions (R-3) | 02, 03 |
| M-2 | Accept. G-E fields are recorded only on opted-in templates | 02 |
| M-3 | Accept. Changes are classified by cause; the reference graph is `_rmsd.smiles_graph` | 04 |
| M-4 | In. `PairingError` is caught once in `EnsemblePairing` | 04 |
| M-5 | Accept. Hard-case expectations are computed from ADR-0098's numbers before the tests | 05 |
| M-6 | Accept. No runtime guard; the offline replay; an ADR amending ADR-0098 decisions 4/7 | 06 |
| M-7 | Accept. A2 basis, a measured noise band, the sign fixed by the whole declared set | 02 |
| M-8 | Moot (TJ chose A + C; energy is never a skip) | — |
| L-1 | Accept. Bind-time `charged_run_not_supported_v070` | 01 |
| L-2 | Accept. `seed:no_anchor` joins `_FALL_THROUGH_REASONS` (ADR-0050 amendment) | 01 |
| L-3 | Accept. Key the switch, never the values | 02 |
| L-4 | Done in PM-C1 (a lone `[Cl-]` fails optimisation, so separated nodes are out per page 3A) | 03 |
| L-5 | Accept. An AST scan and a negative test | 05 |
| L-6 | Accept. The file list is below | all |
| L-7 | Done. Every measurement imported a worktree at `ee61631` | — |

### Resolved trade-off log

| # | Trade-off | Decision | By |
|---|---|---|---|
| R-1 | Where G-E lives | Its own module, opt-in, keyed only when declared; `prfo.py` unchanged | TJ Q-K1 A + H-1 |
| R-2 | G-E's per-bond unit | Score_i = s_i · (d_j − d_i)·u_ij / √2: d is A2's imaginary normal mode as a unit Cartesian displacement, u_ij the unit i→j vector, and s_i is −1 for forming, +1 for breaking. The mode's sign is fixed so Σ_i s_i (d_j − d_i)·u_ij > 0. For one bond, this equals that bond's signed forming-stretch overlap (ADR-0035's measure, made signed and per bond). It is TJ's 12-08 per-bond score in Cartesian coordinates (page 2A). Recorded beside it: the max-normalised share, the mass-weighted signed cosine and the P-RFO-basis values. **Remaining difference for v0.11.0:** the 12-08 rule adds one global cutoff with per-TS overrides and drops the positive-mode (two-sided) side; v0.10.5 keeps per-TS values and ADR-0094 item 2's two-sided rule | Resolve, TJ page 2A |
| R-3 | Stop conditions for G-E's per-TS values | Any one is a stop-and-report, never a re-tune: P-RFO step-0 signed overlap < 0.60 at either level; the two-sided margin broken; any declared bond `undetermined` or wrong-signed; not exactly one imaginary mode | Red team M-1 |
| R-4 | The noise band | 0.02 (page 1A). Slice 02 re-measures FD noise on a stored non-symmetric saddle; a value that requires a band above 0.02 is stop-and-report to TJ before the build continues, and the measurement never lowers it | Page 1A + advisor note |
| R-5 | The S_N2 case's nodes | `cpx` and `ts` only. The barrier comes from the complex; no separated reactants | Page 3A |
| R-6 | The mirror g check and the guard | The g check (conformer vs its own mirror image) builds its pairing **without guard singletons**: a structure and its mirror image have identical interatomic distances, so perception cannot differ. The partner check keeps the ensemble guard (ADR-0098 decision 5) | Page 4A |
| R-7 | `PairingError` | Caught in `EnsemblePairing.compare`/`.build`. A refused pair counts as not the same (both kept); a refused build compares nothing. `pairs_refused` is recorded (omitted at 0). The mirror path's refusal gives g = 1, keeps partners and records `mirror_pairing_refused` | M-4 |
| R-8 | CX₃ free rotors | A CX₃ (X = F or Cl; three X bonded only to the centre carbon, one other non-H substituent) leaves the comparison like a CH₃ unless the strict contact test refuses it. The test refuses it if any X has an atom closer than the sum of the two atoms' van der Waals radii (RDKit `GetRvdw`, Bondi-type values; Bondi 1964) in any structure, excluding atoms within three bonds of that X | TJ Q-K5 B |
| R-9 | The pre-filter | Rotational-constant (principal-moment) filter at tolerance = 2 × the largest relative difference over every merged pair in the measured set (PM-D1: 0.0306 → 0.061), plus profiling and speeding up the pairing. Energy is never a skip (ADR-0097, ADR-0044). Shares are reported as measured | TJ Q-K2 A + C |
| R-10 | The metal bond rule | Moves to v0.10.7 | TJ Q-K4 A |
| R-11 | The search-cap / `seed:no_anchor` | Search cap out (TJ 12-09). `seed:no_anchor` falls through, like `seed:no_embedding` | TJ 12-09; L-2 |
| R-12 | Replan of slice 03 (OPR.0.10.5.3): the GFN2 S_N2 `ts` is refused `seed:face_undetermined` | At GFN2's C–Cl 2.211 Å (under the 2.23 Å cutoff), the breaking partner Cl0 perceives as bonded to C1 and is the collinear "other" in `forming_bond_configuration`, so the volume is 0; the saddle is right (−432.0 cm⁻¹, D₃ₕ). GFN2 is report-only (Q-K3), so the refusal is an accepted, recorded finding, reported on the Phase 3 page for TJ's confirm/reject; UMA keeps every requirement. No `src` fix in v0.10.5 (the face descriptor is on every shipped case's seed path): slice 07 records it as a known issue and flags it for v0.10.6 (Ir) planning | Lead ruling 12-10 12:05Z, option A |
| R-13 | Replan of slice 03 (OPR.0.10.5.3): TJ's Phase 3 verdict | Both S_N2 TSs confirmed (UMA −439.2 cm⁻¹, GFN2 −432.0 cm⁻¹, both D₃ₕ). All 38 candidates at `30d2fec` promoted to `tests/fixtures/v0.10.5/` (lead commit `40ac927`); slice 03 records it, the auditor judges its outputs against the fixtures, and the builder updates `test_dump_stability.py` `COUNTS` (summary 27→29, scheduler_run 85→87, run_data 28→29). R-12's GFN2 refusal accepted **for v0.10.5 only**: the CHANGELOG calls it a defect that removed the report-only GFN2 number (slice 07); the fix is a committed v0.10.6 item with the GFN2 barrier re-run then; the promoted GFN2 fixture records the refusal and is expected to fail once the fix lands, forcing a new Phase 3 review | TJ 12-10 (advisor relay ~16:24Z): "1 confirm · 2 confirm · P: A · G: A" |

### Requirements

**Charged closed-shell support (slice 01).** C-1…C-8 as drafted, amended:
- **C-1.** `bind_plan` accepts charge ≠ 0 at multiplicity 1. Multiplicity ≠ 1 →
  `open_shell_run_not_supported_v0105:<node>`. `charged_run_not_supported_v080` is no longer raised by `bind_plan`
  but stays a listed, readable closed code (`tests/unit/review/test_lenient_v070.py` ~28).
- **C-2.** A level whose engine cannot represent a node's charge → `level_engine_neutral_only:<level>:<engine>:<node>`.
  The neutral-only engines are `mace` and `rdkit_ff`. The capability is a frozen set beside the engine registry and
  enters no key and no digest.
- **C-3.** A charged TS node that would run any TS sampler → `charged_ts_sampling_not_supported_v0105:<node>`.
  Seeds-only charged TSs are allowed.
- **C-4.** A charged `perceived_graph` species whose sampler is not seeds-only →
  `charged_graph_sampling_not_supported_v0105:<node>`. Charged SMILES species keep their formal charges through
  openconf and ETKDG (a test).
- **C-5 (L-1).** A plan with a `candidate` and any charged node → a new `bind_plan` check raising
  `PlanBindingError("charged_run_not_supported_v070", …)`. The fallback's run-time check stays, and the closed-code
  list `tests/unit/orchestrator/test_run_plan.py` ~32 is updated.
- **C-6.** The same `graph_key` with different charges → `graph_key_charge_conflict:<node>:<node>`. The key's
  digest never changes.
- **C-7.** Reports and the review export show each node's charge and multiplicity. Fields are additive and omitted
  where they equal 0 / 1, so no pin moves.
- **C-8 (L-2).** `_anchor`'s `ConformerInputError` in a TS ensemble → that template's outcome `seed:no_anchor`,
  added to `_FALL_THROUGH_REASONS` (ADR-0050 allow-list amendment).

**G-E (slice 02).** ADR-0094 item 4 is the specification, with R-1…R-4 and these rules:
- **Opt-in:** a template declares `breaking_bonds` and sets both `min_forming_stretch_overlap` and the new
  `min_bond_motion_score` (0 < x ≤ 1, omitted at `None`).
- **Pick:** P-RFO's first step uses the signed vector (forming pairs contract, breaking pairs extend, unit per pair,
  equal weight).
- **Overlap:** A2's overlap uses the same signed vector. The distance window and `forming_bonds_in_phase` stay
  forming-only.
- **Per bond:** each declared bond gets its direction and per-bond score (R-2), three-state against the noise band:
  `ok`, `wrong_direction` or `undetermined`, each with its own identity reason. If |Σ s_i Δr_i| lies inside the band,
  the whole TS is `undetermined`.
- **Keys:** the switch only (L-3); values are verdict-only.
- **Records:** the G-E fields appear only on opted-in TS members, unit records and `ts_review` rows (M-2).
- **GFN2:** the identity core (`scheduler.py` ~238) reads the same options.

**The S_N2 E2E (slice 03).** The case dir is `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/`, charge −1:
- `cpx`: `identity: smiles` `ClC.[Cl-]`, seeds-only.
- `ts`: forming C1–Cl2, breaking Cl0–C1, core [0, 1, 2], opted into G-E at 0.85 / 0.70.
- The gate row is ΔE‡_cent(cpx → ts) on UMA, `energy: e`: sign, then within ±3.0 of 13.61.
- GFN2 is report-only. Any ΔG cites Grimme 2012.

**Mirror on the pairing (slice 04).** R-6 and R-7. `graph_achiral` is unchanged, and `perceived_graph` species
keep g = 1. The run record names the mirror method (omitted at default if old records must keep their bytes,
otherwise the pin moves are pre-ruled in the slice).

**Hard cases II, CX₃, import ban (slice 05).** M-5, R-8, L-5.

**Pre-filter + speedup and verdict (slices 06, 07).** Batch 2 (R-9, R-10).

### Resolve measurements (2026-12-10, worktree at `ee61631`; scratch `<home>/.cache/eta-rxncat-tmp/r0105/`)

Every job ran through the host line with a blocking host check.

| Id | What | Result |
|---|---|---|
| PM-C1 | S_N2 on UMA and GFN2, charge −1 (`pmc1.py` sha256 `610c47b3…`); jobs `eta-pmc1-gfn2` (6.5 s, 148 MiB), `eta-pmc1-uma` (40 s, **6,634 MiB**), `eta-pmc1-gfn2-r2` (6.0 s) | One D₃ₕ saddle from every pick (UMA −439.2 / GFN2 −432.0 cm⁻¹; C–Cl 2.320 / 2.211 Å). P-RFO step 0: forming-only 0.863 / 0.859, signed 0.996 / 0.992. A2 today passes (forming-only 0.805 / 0.784). G-E: signed 0.929 / 0.905; per-bond 0.805 / 0.784 (both bonds); non-reaction ≤ 0.016; FD noise ≤ 2.3e-5 (a symmetric saddle under-reads it). `cpx` a minimum, C₃ᵥ, no drift. A lone `[Cl-]`: geomeTRIC fails, Hessian/thermo run |
| Q-K3 unseal | 12-10, after TJ's answer; sealed files' sha256 checked first (UMA `0a0c1ab3…`, GFN2 `218d8f36…`) | ΔE‡_cent UMA **14.20** kcal/mol (−13.61 → +0.59, inside ±3.0, sign right). GFN2 10.60 (report-only) |
| PM-D2 | Old vs new mirror check, 162 of 181 stored entries (13 no store, 6 `perceived_graph`) | Old reproduces every stored decision. New (guard singletons in g) changes 22 g (6 distinct, Tier t2/t4 only); without them (R-6): **0 changes**. New is cheaper (123 atoms: 0.064 s per pair, against 1.1–2.6 s) |
| PM-D1 | Moments on the six v0.10.4 sampler blocks and 40 ensemble merges (`eta-pmd1`) | All six blocks reproduce the record. Largest merged-pair relative moment difference 0.0306; 2× = 0.061 skips no merged pair. Projected shares at 0.061: Ru 2.5 %, NHC 12.0 %, CPA 17.4 % (the pairing costs 23–49 ms per pair, which is C's target) |

### Blast radius (measured, `hyper_ledger.py impact --files`, `ee61631`)

- **Nodes:** `eta_rxncat_conformers`, `_core`, `_openconf_sampler`, `_optimize`, `_scheduler`, `_selectivity`,
  `_species_runner`, `_thermo`.
- **Blast radius adds:** `_casestudy`, `_cli`, `_crest_sampler`, `_energetic_span`, `_engines`, `_enumerator`,
  `_integration`, `_mapping`, `_reporting`, `_review`, `_store`, `_topology_audit`. Unmapped: none.
- **Files (L-6):**
  - `orchestrator/{run_plan,ts_fallback,ts,ts_ensemble,scheduler,refine,species}.py`;
  - `core/{models,run_plan_models,ts_models,ensemble_models}.py`;
  - `conformers/{ts_sampler,openconf_sampler,generate,degeneracy,pairing,_rmsd,dedup}.py`;
  - `optimize/prfo_single_negative.py` (read) and the new `optimize/prfo_bond_motion.py`;
  - `thermo/ts.py`;
  - the review export;
  - `tests/unit/test_package.py`.

### Execution checklist (one slice at a time, each audited)

compile batch 1 → compile batch 2 → 01 → audit (ADRs: charged support, the ADR-0050 amendment) → 02 → audit (G-E
ADR) → 03 → audit → 04 → audit (mirror ADR) → 05 → audit (CX₃ ADR) → 06 → audit (ADR-0098 decisions 4/7) → 07 →
audit → TJ Phase 3 + the lore approvals → push (by the person's go).

- 04–06 need nothing from 01–03. The lead may run them first.
- 03's Phase 3 row goes to TJ when 03 is audited.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.**
  - `python3 tools/publish_scrub.py` exits 0 before each commit. No baseline raise without a lead ruling.
  - Proofs use `<home>`, `<seat>`, `<queue-item>` and `<planning>`. No queue ids, seat addresses or home paths in
    tracked files or commits.
  - No PDF, SI file name, SI prose, figure or download stamp. A quote is the one printed line.
- **SR-2 Heavy runs** (slice 02's two GFN2 noise Hessians, slice 03's E2E, the replays of slices 04, 05 and 06, and audit re-runs only).
  - The line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash
    -c '<host check> && <command>'`, with the host check first and blocking in the slot. It reads
    `job status --json` and excludes `cooperating_pids`.
  - **Reservations:**

    | Kind | `--ram-mb` | Notes |
    |---|---|---|
    | UMA, any size | max(7168, measured peak + 1 GiB) | PM-C1: 6 atoms peaked at 6,634 MiB |
    | GFN2 | 4096 | `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` |
    | CPU suites and replays | 4096 | |

  - **No `--gpu`.** `--wait-s` ≤ 3600.
  - **Exit 75 or 3 means re-submit, never a verdict.** A chain re-submits on 3 too and wakes the lead.
  - A timeout, cap kill or OOM is stop-and-report. Never retry larger; never lower a floor.
  - Environment: `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E silently
    skips), `-m e2e` in every E2E pytest command, `uv run --no-sync` in the main checkout.
  - Record each `job run` line, its exit, its wall and its peak RSS. A background run ends with a wake to the lead.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha.
  Candidates are committed alone; only TJ promotes; the operator copies, and the lead blob-checks and commits.
- **SR-4 Lessons.**
  - Unit-suffixed keys, order-free lists, measured tolerances, doc claims derived from records.
  - 0-based indices everywhere.
  - Every new field is omitted at its default. Count the byte pins and the fresh-run snapshot tests before
    building: `test_dump_stability`, `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan`, and
    the `assert_json_close` users (`tests/json_close.py`,
    `tests/unit/orchestrator/{test_no_embedding_plan,test_plan_compat_v090}.py`, `tests/unit/thermo/test_ts.py`,
    `tests/unit/utils/test_json_close.py`).
  - A pin not pre-ruled in the slice SPEC that moves is a stop, not a re-pin. A new plan file is pinned.
  - Read the start → end record before the junit.
- **SR-5 Process.**
  - `hyper_codegraph.py index` first; the updater once after the commit. Never edit `architecture.yml` by hand,
    and never list it in `hacf_touches`.
  - ruff format oracle with `--extend-exclude spec/archive --extend-exclude spec/process`.
  - Edits via Write/Edit; plain literal `rm -f`; stage named files only (never `tests/test_hacf_readme.py` or
    `docs/ROADMAP.md` unless the slice names it).
  - No push, tag or promote. Never touch older missions or `PRDs/`. No new dependency.
  - Commits under this machine's git identity, ending with exactly the two footer lines (`Agentic-Assistant`,
    `Agentic-Framework` from `.agents/hacf-manifest.json`). No co-author trailer. Never `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012. Every paper relied on is in README
  References and re-cited in the tutorials. Verified DOIs only. `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP. Licence before any third-party code
  or data, read first and recorded in the proof (package, version, licence, how read).
- **SR-8 Never re-run.** A run without a value because of a bug may re-run after the fix, under the same stop
  rules; never for a better chemistry result.

### Contracts

**New:**

| Contract | Slice |
|---|---|
| Closed codes `open_shell_run_not_supported_v0105`, `level_engine_neutral_only`, `charged_ts_sampling_not_supported_v0105`, `charged_graph_sampling_not_supported_v0105`, `graph_key_charge_conflict`; bind-time `charged_run_not_supported_v070`; outcome `seed:no_anchor` | 01 |
| The engine-capability set; report/export charge and multiplicity fields | 01 |
| `TSTemplateBinding.min_bond_motion_score`; `optimize/prfo_bond_motion.py`; G-E record fields and identity reasons (`bond_wrong_direction`, `bond_score_below_threshold`, `bond_motion_undetermined`) | 02 |
| Case `sn2-cl-identity-parthiban2001` | 03 |
| `DedupPairingRecord.pairs_refused`; outcome `mirror_pairing_refused`; the run record's mirror-method field | 04 |
| CX₃ free rotors (`ROTOR_CENTRES` handling for CX₃; `RotorRefusal` reason `vdw_contact`) | 05 |
| `pairs_prefiltered` and the pre-filter record (batch 2) | 06 |

All are additive and dropped at their defaults.

**Reused:** `breaking_bonds`, `min_forming_stretch_overlap` (ADR-0094), node E (ADR-0093), the pairing (ADR-0098),
the case harness, `case_ts_review.py`, `prfo_single_negative.py` (ADR-0101).

### Lore (PROPOSED by resolve at compile, 2026-12-10; only TJ approves)

| ADR | Decision | Slice | Relates |
|---|---|---|---|
| ADR-0102 | Charged closed-shell runs are supported; what is not charge-safe is refused at bind; `seed:no_anchor` joins ADR-0050's allow-list | 01 | amends ADR-0050 |
| ADR-0103 | G-E: the signed bond-motion pick and per-bond score in its own opt-in module | 02 (03 uses it) | builds ADR-0094 item 4; ADR-0034, ADR-0035, ADR-0101 |
| ADR-0104 | The mirror check on the pairing; `PairingError` a recorded fail-safe | 04 | amends ADR-0098 decision 6 |
| ADR-0105 | CF₃/CCl₃ free rotors with a strict vdW contact test | 05 | amends ADR-0098 decision 8 |
| ADR-0106 | The principal-moment pre-filter at 2× the measured merged-pair spread | 06 | amends ADR-0098 decisions 4 and 7 |

The push waits on TJ's approval of all five.

### Dependencies

- Runtime unchanged; no new dependency. Engines: `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 (gas phase for
  the S_N2).
- Citations, verified at Crossref:
  - Parthiban, de Oliveira & Martin, *J. Phys. Chem. A* **2001**, 105, 895–904, doi 10.1021/jp0031000;
  - Grimme, *Chem. Eur. J.* **2012**, 18, 9955–9964, doi 10.1002/chem.201200497;
  - Bondi, *J. Phys. Chem.* **1964**, 68, 441–451, doi 10.1021/j100785a001.

## 6. Negative Constraints

- **DO NOT** lift the open-shell refusal, allow charged sampled TSs or charged graph-species sampling, or change
  the enumeration path's run-time charged refusal.
- **DO NOT** edit `optimize/prfo.py` by one byte, or change any neutral plan's `plan_sha256` or any shipped stage
  key, the global 0.50 overlap, P-RFO's global `min_initial_overlap`, `perceive_bonds`, or thermochemistry.
- **DO NOT** turn G-E on for a TS that does not set both its threshold and its per-bond score. CPA's
  `breaking_bonds` stays identity-only.
- **DO NOT** set or change a per-TS value except by TJ's mark. A raised noise band goes to TJ first.
- **DO NOT** use CREST energies in any eta decision (ADR-0097), or gate or skip a merge on energy (ADR-0044).
- **DO NOT** let the pre-filter, the mirror move or the CX₃ rule change a merge, a g or a partner decision without
  TJ's page.
- **DO NOT** gate ΔG, ΔH or any GFN2 value against Parthiban. Compare ΔE only. **DO NOT** take coordinates, prose
  or figures from the paper, and never commit a PDF or a PDF file name.
- **DO NOT** import `irmsd`, `molalignlib`, `spyrmsd`, `rustworkx` or `networkx` in `src/`. No runtime dependency,
  JS or CSP change.
- **DO NOT** run engines outside slice 02's noise Hessians, slice 03's E2E and audit re-runs, or any job outside the host queue. No DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`. Never promote; never edit `PRDs/`.

## 7. Risks & Mitigation

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | The noise band re-measure exceeds 0.02 | medium | G-E values re-marked | stop-and-report to TJ before slice 02 continues (R-4) |
| R-2 | The S_N2 E2E's UMA barrier moves from PM-C1's 14.20 | low | gate | the same seeds and code; a miss is stop-and-report, never re-tuned |
| R-3 | G-E's equal-weight vector fails Ni's three-centre RE | medium (v0.10.9) | redesign later | the forming-only overlap is recorded beside the signed one |
| R-4 | The mirror move changes a decision outside the 162 replayed entries | low | 0.41 kcal/mol | slice 04 re-proves the replay; the 19 uncovered entries are stated |
| R-5 | The CX₃ rule merges a distinct, lower CF₃ rotamer in contact | medium | a lost conformer | the strict vdW contact test; the stored-block replay; every change goes to TJ (Q-K5 risk) |
| R-6 | The pre-filter + speedup leave NHC/CPA above 10 % | high (A alone measured 12 / 17 %) | a target missed | the shares are reported, not tuned |
| R-7 | Record pins move for new fields | medium | slice churn | fields omitted at default; pre-ruled moves only |
| R-8 | A `prfo.py`-keyed cache invalidates | low | every case recomputes | `prfo.py` sha gate (slice 02) |

## 8. Success Metrics

| Slice | Gate |
|---|---|
| 01 | Charged plans bind and run on fake engines; each refusal fires with its code; the digest-pin set and every shipped plan are byte-equal; suites green |
| 02 | `sha256(prfo.py)` and every shipped stage key equal; the G-E fixtures pass and fail as specified; CPA records byte-unchanged; GFN2 core reads the options; the noise band re-measured (≤ 0.02, or stopped to TJ); suites green |
| 03 | `case check` exit 0; the UMA and GFN2 runs complete; the UMA TS passes G-E at 0.85 / 0.70 / 0.02; a GFN2 `ts` refused `seed:face_undetermined` at the cutoff is a recorded finding (R-12); UMA ΔE‡_cent passes sign + ±3.0 of 13.61; `ACCEPTANCE_RESULT.json` fails closed; the Phase 3 row carries the TS table |
| 04 | Zero changed decisions on the 162 replayed entries; `PairingError` tests at all six sites; suites green |
| 05 | The five hard-case tests and the CX₃ tests; the CX₃ stored-block replay reported (every changed merge to TJ); the import tests; suites green |
| 06 | Byte-identical merge lists; the profile written; the shares reported |
| 07 | Version everywhere; CHANGELOG (Q-K4 move, known issues); README Planned → Built with verified citations; `publish_scrub.py` exit 0 |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.5.1 | slices/01-charged-closed-shell | Charged closed-shell plans bind and run; open shell, neutral-only engines, charged sampling, charged candidates and graph-key charge conflicts are refused at bind; seed:no_anchor falls through. |
| OPR.0.10.5.2 | slices/02-signed-bond-motion | G-E, the signed bond-motion TS check, in its own opt-in module prfo_bond_motion.py with TJ's per-bond score; prfo.py byte-unchanged and no shipped key moves. |
| OPR.0.10.5.3 | slices/03-sn2-case-run | The charged S_N2 E2E: Cl- + CH3Cl identity reaction (complex and TS), run on UMA and GFN2, gated on UMA central barrier sign and within 3.0 kcal/mol of Parthiban 2001's 13.61, with G-E at TJ's marked values. |
| OPR.0.10.5.4 | slices/04-mirror-on-pairing | The mirror check (g without guard singletons, partners with the guard) moves onto the pairing, and PairingError is caught once in EnsemblePairing as a recorded fail-safe; zero changed decisions on the 162 replayed entries. |
| OPR.0.10.5.5 | slices/05-pairing-hard-cases-cx3-import-ban | Pairing hard cases II as unit tests, the CX3 free-rotor rule with a strict vdW contact test and a stored-block replay for TJ, and an AST import ban on copyleft and dev-only RMSD tools in src. |
| OPR.0.10.5.6 | slices/06-dedup-prefilter | A principal-moment pre-filter at 0.061 (2x PM-D1's largest merged-pair spread) in front of the exact pairing, plus a profiled, bit-identical speedup of the pairing; merge lists byte-identical on the replayed blocks and the dedup shares reported as measured (TJ Q-K2 A + C). |
| OPR.0.10.5.7 | slices/07-verdict | After TJ's Phase 3 answer, set version 0.10.5, write the CHANGELOG with expected vs actual per slice (the Q-K4 metal-bond move to v0.10.7, the single-atom optimiser backlog, the 162/181 mirror coverage gap, the dedup shares as measured), move v0.10.5 to Built in the README with verified citations, export the design documents, and hand back for the push gated on TJ's approval of ADR-0102..0106. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
