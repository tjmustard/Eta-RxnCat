---
id: OPR.0.10.6
mission: release-0.10.6
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope mission create)"
created: "2026-12-13"
intent: "eta v0.10.6: the Ir case study (Faiges 2021, four +1 migratory-insertion TSs, one UMA gate on the Ir/L2 pair), plus two promised fixes: the face check that refused the correct GFN2 S_N2 saddle, and a dedup pre-filter that skips pairs and stays a proof."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0014, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0042, ADR-0044, ADR-0047, ADR-0050, ADR-0094, ADR-0095, ADR-0097, ADR-0098, ADR-0102, ADR-0103, ADR-0106, ADR-0107]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.6 — the Ir case (Faiges 2021), the face-check fix and the dedup pre-filter

## Intent

eta v0.10.6 does three things:
- It ships the Ir case study: four cationic (+1), closed-shell, 128-atom migratory-insertion TSs from Faiges 2021,
  with a tutorial, an E2E that runs it, and a review page. One energy gate: V1, the Ir/L2 pair.
- It fixes the TS face check, which refused the correct GFN2 S_N2 saddle, and runs the GFN2 barrier again
  (report-only).
- It revisits the dedup pre-filter, which skips no pair today: replace it with a bound that is a proof, or drop it.

Compiled by resolve on 2026-12-12 local time (12-13 UTC, the clock of the lead rulings cited below) from:
- `spec/active/Draft_PRD.md` rev 2 (sha256 `7d2cbb97c9206a39b6c4a7a03ebeec3cce46e6805f511cf636d29ba4a9453c67`);
- `spec/active/RedTeam_Report.md` (sha256 `a7b88dcc999a6c9dde580bf46c0f6d7357943e615e9088bc3bd40ab1a2a72fe2`;
  0 blockers, 1 high, 6 medium, 6 low).

Base: `18a65a4`. Code facts were read there. If a builder finds the code differs, the code wins and the difference
is a finding.

**Compiled in two batches (R17).** Batch 1 is this spec and slice 01. Batch 2 is slices 02 to 05, compiled by a
fresh resolve session once TJ has answered the open questions below. Until then, every value marked OPEN is a
recommendation, not a decision.

### TJ decisions (binding). Cite by date, never by queue id.

| Id | Text | Effect |
|---|---|---|
| Q-K1 A | Ir, TS-only, 4 TSs, seeds-only, +1 | The case's shape |
| Q-K2 A | V1 and V3 as sign gates | V1 stays a gate; V3 falls under Q-K4 |
| Q-K4 | "Measure, then decide (Rec)" | Measured 12-12 and failed: V2 and V3 are report-only, V1 is the only gate |
| Q-K5 B | Rh is its own release | Out (v0.10.10) |
| Q-K6 | "Ir + all Ir–H + C=C (Rec)" | The seven-atom core, as a written rule |
| Q-T2 C | "Per-TS (Ru rule)" | TJ approves Ir's check values before slice 03 compiles (Q-L1) |
| G: A (12-10) | The face fix is a committed v0.10.6 item; re-run the GFN2 barrier | Slices 01 and 04 |
| 12-11 | "B: approve + revisit item (Rec)" | Slice 02: drop the pre-filter or tighten it; a tighter one stays a proof |
| Standing | One release per case. Cite every paper, verified DOIs only. Citations move from Planned to Built with the item. Phase 3 on a page, one confirm/reject line per TS. Licence before code or data | Every slice |

### Open questions (with TJ; not answered at this compile)

| Id | Question | Recommended | Blocks |
|---|---|---|---|
| Q-L1 | Ir's TS check values: one pair (0.45 overlap, 0.15 bond score) on all four TSs, per-TS values, or the default check | A, the one pair | Slice 03 |
| Q-L2 | The pre-filter: A the exact RMSD bound, B drop it, C leave it | A | Slice 02 only |
| Q-L3 | V1's window (A: 2.4 to 4.6, B: 1.9 to 5.1, C: sign only), and TJ's confirmation of the paper's +4.248 kcal/mol | A, plus "confirm" | Slice 03 |
| Q-L4 | Two known limits of the face fix (R-7 and R-8 in §7) | Accept both | Nothing |

## 1. Introduction & Goals

**Problem.**
- No shipped case tests eta on iridium, and no shipped E2E runs a charged metal TS.
- `seed:face_undetermined` refuses the correct GFN2 S_N2 saddle, because the leaving Cl sits inside the bond cutoff
  and is read as a face reference. v0.10.5 shipped without a GFN2 number for that reason.
- The v0.10.5 moments pre-filter skips 0 pairs on every case.

**What the Ir measurement found (12-12, one search on UMA, through eta's pipeline at `18a65a4`).** The rule was
written first.
- **L1_R gave no TS:** `seed:ts_search_failed:mode_lost` after 75 recorded frames. The highest frame was 218.2
  kcal/mol above the start and the last was 139.0. It is not run again. One failed search does not prove that UMA has
  no such saddle.
- The other three TSs converged in 12 to 18 steps and passed every check.
- That run used looser search options than the release plan (first pick 0.30, 300 steps), no GFN2 level and no case
  files. **The release plan has been bound, not run.**

### Goals (each gated in §8)

1. A declared breaking partner inside the bond cutoff no longer refuses a TS's face. No shipped key moves.
2. The pre-filter follows TJ's answer to Q-L2, with no merge changed.
3. A user runs the Ir tutorial and sees eta's ΔΔE‡ beside the paper's for one ligand pair, with L1_R's failure shown
   and explained.
4. The S_N2 GFN2 plan gives a barrier, and its UMA plan is unchanged.

**What V1 can and cannot show.** A pass shows that the code, the model and the settings still give these saddles,
with S below R for L2 by the expected amount. V1's window comes from eta's own two UMA values, so a pass is a
regression check. It does not show agreement with the paper, and it does not test the paper's ligand effect, the
L1/L2 sign reversal, because one L1 TS was not found.

**Audience.** A computational chemist running eta from a source checkout. No new actor, service, credential or
permission.

## 2. Confidence Mandate

**Score: 9/10 for batch 1** (this spec and slice 01). Slices 02 to 05 are not scored until they compile.

**Settled:**
- Every red-team finding has a disposition (§5).
- The face defect and its fix were reproduced on the two committed saddles at `18a65a4`: GFN2 refused → −1, UMA −1 →
  −1 (resolve, 12-12).
- No shipped plan's face or frozen atoms move: the red team's probe, re-run by resolve, covers all four templates that
  declare breaking bonds.

**The questions that would make batch 2 a 9:** Q-L1, Q-L2 and Q-L3 above.

**Still open, not blocking:** the GFN2 S_N2 result is predicted, not run (slice 04).

## 3. Scope

### In scope

| Item | Slice |
|---|---|
| The face check and the frozen atoms leave out a declared breaking partner | 01 |
| The pre-filter, by TJ's answer to Q-L2 | 02 (batch 2) |
| The Ir case directory, plan, tutorial and offline tests; the missing Parthiban 2001 row in the licence inventory | 03 (batch 2) |
| The heavy runs: the Ir E2E and the S_N2 case again (both plans), and one Phase 3 page | 04 (batch 2) |
| The verdict: version, CHANGELOG, README, tutorials | 05 (batch 2) |

### Out of scope

- Any second search for L1_R, or another R-leading Ir/L1 TS in its place.
- Any minimum, ΔG‡ or Boltzmann ee for Ir. Four TSs out of 30 per ligand cannot give an ee.
- A separate GFN2 TS-search plan for Ir. The UMA plan adds a report-only GFN2/ALPB(CH₂Cl₂) single point instead.
- The orientation check at a centre with a leaving atom, and a face rule for planar centres (R-7, R-8).
- Rh (v0.10.10), the labile metal-bond declaration (v0.10.7), and the single-atom optimiser skip.
- **Lead backlog, not in this release:**
  - the stale "PROPOSED" at `models.py:38`, `test_charged_v0105.py:3`, the pinned S_N2 plan comments and
    `architecture.yml:557`;
  - the slice 06 doc generator of v0.10.5; mixed-halogen CX₄; the 4-bond pin and its docstring;
  - the unreachable `except DedupCappedError`; the `run_species` and `max_automorphisms` docstrings;
  - the perceiver docstring at `mapping/report.py:22` (an H can take two bonds near a metal); A6; O2.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Slice |
|---|---|---|---|
| US-001 | As a user of a form/break TS, I want the **face check** not to refuse me because the leaving atom sits inside the bond cutoff | The GFN2 S_N2 saddle gets a face, and the same one as the UMA saddle. The orientation check is not covered (R-8) | 01 |
| US-002 | As a maintainer, I want shipped plans unchanged | Every shipped plan keeps its `plan_sha256`, its frozen atoms and every stage key | 01 |
| US-003 | As a user of conformer ensembles, I want the same merges in less time, or the same code with one unused filter removed | By Q-L2. Merges byte-identical on the three replayed cases | 02 |
| US-004 | As a computational chemist, I want to run the Ir tutorial and see eta's ΔΔE‡ beside the paper's | The tutorial runs verbatim and exits 0, with the difference shown | 03, 04 |
| US-005 | As a reader, I want to see that one of the four TSs was not found on UMA, and why | L1_R has a row with its reason. The tutorial states both results: eta declines to start at its default, and the one looser search failed | 03, 04 |
| US-006 | As TJ, I want to confirm or reject every TS on one page | One line for each of the four Ir TSs and the two S_N2 TSs | 04 |

## 5. Technical Specifications

### Finding dispositions (red team 0B/1H/6M/6L)

The lead accepted each finding's "Closes it" text as the default (12-13). Departures are named.

| Id | Decision | What changes | Slice |
|---|---|---|---|
| H-1 | **Resolved**, pending Q-L3 | TJ confirms the paper's value and approves the window **before** slice 03 compiles, not at Phase 3. Slice 04 requires V1's row to read `pass`; `unconfirmed_not_gated` is a failure. The draft's reason for a 1.5 margin was false: S_N2's K2 uses 1.0 and Ru and CPA use 1.5 | 03, 04 |
| M-1 | **Resolved** | The bound is computed with `numpy.linalg.svd(centred, compute_uv=False)` on the kept atoms, and the XᵀX eigenvalue form is forbidden. The property test has a nearly flat boundary pair, with the eigenvalue form as its mutation. The slice and its ADR say so. Applies only if Q-L2 is A | 02 |
| M-2 | **Accepted** (R-7), raised with TJ (Q-L4) | The rule stays. The claim that the fix never turns a readable face into a refusal is dropped. A test states the planar outcome. The ADR, R-7 and the README backlog name it | 01, 05 |
| M-3 | **Accepted** (R-8), raised with TJ (Q-L4) | User story 3 of the draft is narrowed to the face check (US-001). The ADR, R-8 and the README backlog name the orientation check as a known limit. The slice is not widened | 01, 05 |
| M-4 | **Resolved** | Slice 04 expects L1_R to fail with exactly `seed:ts_search_failed:no_reaction_mode`; anything else, a member included, is stop-and-report. The tutorial and the page state both results. The draft's "the whole Ir run has been done once" is corrected in §1 | 03, 04 |
| M-5 | **Resolved** | §1 says what V1 shows. The tutorial, the README line and the page say "one ligand pair; the L1/L2 reversal is not tested, because one L1 TS was not found". `SOURCES.md` and the plan comment call the thresholds a regression guard | 03, 04, 05 |
| M-6 | **Resolved**, pending Q-L1 | The plan comment says "L1_R: copied from the other three, not measured, never reached". If L1_R ever gives a member, its value goes back to TJ | 03 |
| L-1 | **Resolved** | The peak is 218.2 kcal/mol, not 208 (§1). The tutorial uses it | 03 |
| L-2 | **Resolved** | One line in the basis under `measurements/`: the rule asked for the picked mode's eigenvalue and overlap and the runner-up's; the failure record holds none of them; the verdict rests on item 1 and stands | 03 |
| L-3 | **Resolved** | Slice 02 pre-rules the tests that move (`test_no_embedding_plan.py`, `test_dedup_sites_ts.py`, `test_dedup_prefilter.py`, `test_dedup_prefilter_ts.py`) and states the count identity with `pairs_refused` | 02 |
| L-4 | **Resolved** | If Q-L2 is unanswered when 03 closes, 02 leaves the release and 04 runs without it (lead ruling, 12-13) | 02, 04 |
| L-5 | **Resolved** | `--ram-mb 11776` for slice 04 (lead ruling, 12-13). It needs 13,824 MB free, so expect exit 75, or 3 from the in-slot check. Resubmit; never lower the number | 04 |
| L-6 | **Resolved** | Slice 04 runs both S_N2 plans on a fresh store. `frozen_atoms` at `ts_fallback.py:292` is on slice 01's list: a grafted template declares no breaking bonds, so it passes none | 01, 04 |

**Points raised only in the section analyses:**

| Section | Point | Decision |
|---|---|---|
| §6.1 | Core is missing from slice 01's nodes | **Resolved.** The docstring edit in `core/run_plan_models.py` touches `eta_rxncat_core`; the blast radius below is re-measured |
| §6.2 | A user plan with both `expected_face` and breaking bonds can flip sign and be refused `face_mismatch_pathway` | **Resolved.** The ADR says it, and slice 05's CHANGELOG warns. No shipped plan does this |
| §6.3 | Is it worth an ADR? | **Resolved.** Yes: dropping the filter needs a lore change too |
| §6.3 | Tighten the old mass-weighted bound instead | **Out of scope.** It skips 0.1 / 17.9 / 0.8 % of sampler pairs (CPA / Ru / NHC) |
| §6.4 | A later model update moves L2_R's overlaps by 0.011 | **Resolved.** Slice 04's stop rule covers it (R-1) |
| §6.5 | The old GFN2 fixture will not go red, though TJ's 12-10 note expected it to | **Resolved.** Only the dump-stability test reads it. Slice 04's Phase 3 row tells TJ |
| §6.6–§8 | Three constraints to add | **Resolved.** In §6 |
| §10 | Rev 1's M-7 is partly fixed, not fixed | **Resolved.** §1 says the release plan has not run |

### Resolved trade-off log

| # | Trade-off | Decision | By |
|---|---|---|---|
| T-1 | When a breaking partner leaves the face | Only when at least two other neighbours remain; otherwise it stays, as today. The choice reads the graph, never the geometry, so a seed and its members always use the same reference atoms. A geometric test (keep the partner when the rest is flat) was rejected: near the limit it would give the seed and a member different references | TJ G: A (12-10) for the fix; resolve for the rule |
| T-2 | One rule or two for the face and the frozen atoms | One. `frozen_atoms` freezes the atoms the face reads | Draft §6.2 |
| T-3 | Planar centres and the orientation check | Known limits, not fixed here | Lead ruling, 12-13; raised with TJ (Q-L4) |
| T-4 | Slice order | 01 first: it changes code that the heavy slice runs | Draft §6.1 |

Batch 2 continues this numbering.

### Slices

| # | Slice | Heavy | Depends on | State |
|---|---|---|---|---|
| 01 | face-breaking-partner | no | — | compiled |
| 02 | dedup-exact-bound | replay only | 01 (same package) | waits for Q-L2 |
| 03 | ir-case-data-tutorial | no | 01 | waits for Q-L1 and Q-L3 |
| 04 | e2e-phase3 (Ir, and the S_N2 case again) | yes | 01, 03, and 02 if it stays | batch 2 |
| 05 | verdict | no | 04 and TJ's Phase 3 | batch 2 |

### Blast radius (measured, `hyper_ledger.py impact --files`, `18a65a4`)

Slice 01's seven `src/` files:
- **Nodes:** `eta_rxncat_conformers`, `eta_rxncat_core`, `eta_rxncat_scheduler`, `eta_rxncat_selectivity`,
  `eta_rxncat_species_runner`.
- **Reached:** 20 of 22 nodes, because core is touched. Core's change is one docstring.
- **Unmapped:** none.

Batch 2 measures its own.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.**
  - `python3 tools/publish_scrub.py` exits 0 before each commit, and again after the proof is written. No baseline
    raise without a lead ruling.
  - Proofs use `<home>`, `<seat>`, `<queue-item>`, `<scratch>` and `<planning>`. No queue ids, seat addresses or home
    paths in tracked files or commits.
  - No PDF, SI file name, SI prose, figure or download stamp.
- **SR-2 Heavy runs** (slice 04, slice 02's replays, and audit re-runs only).
  - The line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash
    -c '<host check> && <command>'`, with the host check first and blocking in the slot.
  - **Reservations:** 11776 for slice 04; 4096 for GFN2 alone, CPU suites and replays.
  - No `--gpu`. `--wait-s` ≤ 3600.
  - **Exit 75 or 3 means resubmit, never a verdict.** Never lower a reservation to get in.
  - A timeout, cap kill or OOM is stop-and-report.
  - Environment: `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E silently
    skips), `-m e2e` in every E2E pytest command, `uv run --no-sync` in the main checkout.
  - Record each `job run` line, its exit, its wall and its peak RSS.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha.
  Candidates are committed alone. Only TJ promotes.
- **SR-4 Pins.**
  - Every new field is omitted at its default. Count the byte pins and the fresh-run snapshot tests before building:
    `test_dump_stability`, `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan`,
    `test_stage_keys_v060` and the `assert_json_close` users.
  - A pin or an existing test that moves and is not pre-ruled in the slice SPEC is a stop, not a re-pin.
  - 0-based indices everywhere. Doc claims are derived from records.
- **SR-5 Process.**
  - `hyper_codegraph.py index` first; the updater once, after the commit. Never edit `architecture.yml` by hand, and
    never list it in `hacf_touches`.
  - The ruff format oracle uses `--extend-exclude spec/archive --extend-exclude spec/process`.
  - Stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md` unless the slice names it).
  - No push, tag or promote. Never touch older missions or `PRDs/`. No new dependency.
  - Commits under this machine's git identity, ending with exactly the two footer lines (`Agentic-Assistant`,
    `Agentic-Framework` from `.agents/hacf-manifest.json`). No co-author trailer. Never `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012. Every paper relied on is in README References
  and cited again in the tutorials. Verified DOIs only. `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMap. Read the licence before any
  third-party code or data, and record the check in the proof.
- **SR-8 Never re-run for a better result.** A run with no value because of a bug may run again after the fix, under
  the same stop rules.

### Contracts

| Contract | Slice |
|---|---|
| `breaking_bonds`, an optional argument (default empty) of `forming_bond_configuration`, `frozen_atoms` and `search_ts_samples` | 01 |

No new field, code, outcome or plan key in slice 01. Batch 2 adds its own rows.

**Reused:** `TSTemplateBinding.breaking_bonds` (ADR-0095), G-E (ADR-0103), charged closed-shell runs (ADR-0102), the
case harness.

### Lore (PROPOSED by resolve; only TJ approves)

| ADR | Decision | Slice | Relates |
|---|---|---|---|
| ADR-0107 | A declared breaking partner is not a face reference when at least two other neighbours remain; frozen atoms follow | 01 | amends ADR-0042 |
| Batch 2 | The exact RMSD lower bound by SVD (Q-L2 A), or retiring the filter (B) | 02 | supersedes ADR-0106; amends ADR-0098 decisions 4 and 7 |

Two field notes on iridium are in `NOTES.md`. The push waits on TJ's approval of every ADR this release adds.

**Binding lore this mission obeys:** ADR-0003, 0014, 0019, 0027, 0035, 0036, 0040, 0042, 0044, 0047, 0050, 0094, 0095,
0097, 0098, 0102, 0103 and 0106 (until a batch 2 ADR replaces it).

### Dependencies

- Runtime unchanged; no new dependency. Engines: `uma_direct` and `xtb_subprocess` GFN2.
- Citations:
  - Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. *Organometallics* **2021**, *40*,
    3424–3435, DOI 10.1021/acs.organomet.1c00450. Licence CC BY 4.0, read by the architect on 2026-12-04 and
    2026-12-12 at Crossref and OpenAlex. Duties: attribution, the licence link and a note of changes.
  - Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI 10.1002/chem.201200497.
  - Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895–904, DOI
    10.1021/jp0031000.
  - If Q-L2 is A: Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI 10.1093/qmath/11.1.50.

## 6. Negative Constraints

- **DO NOT** run L1_R's search again with other options, starts or thresholds.
- **DO NOT** gate V2, V3, any GFN2 value, any ee or any ΔG.
- **DO NOT** start slice 04 before TJ has confirmed V1's paper value and approved its window.
- **DO NOT** change a threshold or a window after seeing an E2E result.
- **DO NOT** call V1 "enantioselectivity", or describe it as testing the ligand effect. It is "ΔΔE‡ between the
  paper's named TS pair" for one ligand.
- **DO NOT** write a value of Q-L1 or Q-L3 into a plan or a case file before TJ answers.
- **DO NOT** compute the RMSD bound from XᵀX. **DO NOT** let the pre-filter change a merge or read an energy.
- **DO NOT** change any shipped plan's `plan_sha256` or stage key, `perceive_bonds`, `optimize/prfo.py` or
  thermochemistry.
- **DO NOT** widen slice 01 to the orientation check.
- **DO NOT** commit a PDF, SI prose, or a PDF or SI file name. **DO NOT** add a dependency.
- **DO NOT** promote a fixture, approve lore, push or tag. **DO NOT** read `spec/archive/` or
  `tests/candidate_outputs/`.

## 7. Risks & Mitigation

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | A re-run shifts L2_R's overlaps and breaks the two-sided rule (slack 0.014 and 0.010 at 0.45) | Low: two runs agree to 0.001 | The check's basis | Stop and report. The check itself has 0.060 to spare |
| R-2 | The fixed GFN2 S_N2 run is refused for another reason | Low | No GFN2 number again | The saddle's other checks passed in v0.10.5. Slice 01's fake-engine run covers the path first |
| R-3 | TJ does not answer Q-L2, or rejects its ADR | Medium | Slice 02 | It drops out cleanly (L-4) |
| R-4 | V1 leaves its window | Very low | The gate | Two runs gave 3.492. Stop and report, never re-tune |
| R-5 | A reader takes L1_R's failure for a defect in the paper | Medium | Reputation | The tutorial says one UMA search failed, and that the paper's TS is a B3LYP-D3/PCM one |
| R-6 | A user plan with `expected_face` and breaking bonds is refused `face_mismatch_pathway` after the upgrade | Low: no shipped plan sets both | One plan to re-declare | The ADR and the CHANGELOG warn |
| R-7 | **Accepted (M-2).** At a planar centre the two remaining neighbours can lie in a plane with the centre and the forming partner. The face is then refused, or its sign is noise close to the plane, where today the breaking partner gives a steady sign. Trigger: an sp² reacting centre with a declared leaving group | None today: no shipped plan and no Ir TS. Likely in later metal cases | A correct TS or member is refused (`face_undetermined`, `face_mismatch`). No route to accepting a wrong face was found | A test states the outcome; the ADR and the README backlog name it. Raised with TJ (Q-L4) |
| R-8 | **Accepted (M-3).** The orientation check has the same defect. `_orientation_volumes` reads the three lowest-index neighbours, so a declared centre that holds a leaving atom inside the cutoff can be refused `seed:orientation_ambiguous`. Trigger: `orientation_centers` at a reacting carbon, as a chiral S_N2 needs | None today: S_N2 declares none, and CPA's centres do not touch its breaking pair | A correct TS is refused | The face rule does not carry over: a plain S_N2 carbon is flat at the saddle without the partner. The ADR and the README backlog name it. Raised with TJ (Q-L4) |

## 8. Success Metrics

| Slice | Gate |
|---|---|
| 01 | The GFN2 S_N2 saddle gets face −1, as the UMA saddle does. Every shipped plan keeps its `plan_sha256`, frozen atoms and stage keys. Each call site's mutation is caught. Suites green |
| 02 | By Q-L2. Merges byte-identical on the three replayed cases; if A, no wrong skip |
| 03 | `case check` exits 0; the offline tutorial run, with L1_R failing, exits 0 and has every row |
| 04 | V1's row reads `pass` inside its approved window. L2_S, L2_R and L1_S each give one TS. L1_R fails with `seed:ts_search_failed:no_reaction_mode`. The S_N2 GFN2 plan gives a barrier, and on a fresh store its UMA plan gives 14.202 kcal/mol and −439.2 cm⁻¹ |
| 05 | TJ has confirmed or rejected every TS on the page; version, CHANGELOG and README done; `publish_scrub.py` exits 0 |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.6.1 | slices/01-face-breaking-partner | The TS face check and the frozen atoms leave out a declared breaking partner when at least two other neighbours remain, so the correct GFN2 S_N2 saddle gets a face; no shipped plan's face, frozen atoms or key moves. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
