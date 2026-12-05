---
id: OPR.0.10.3
mission: release-0.10.3
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope mission create)"
created: "2026-12-05"
intent: "eta v0.10.3: the first metal catalyst-family case study, the Ru [2+2] cycloaddition of Martinez & Trzaskowski 2022 (4atrans -> TS_trans / TS_cis, 100-atom neutral singlets), shipped as the node electronic energy in summary.json (TJ Q-F4 B), three additive case and TS contracts, the case data and tutorial, one heavy record slice with the Phase 3 body, and the verdict."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.3 — Ru Case Study ([2+2] cycloaddition, Martínez & Trzaskowski 2022)

## Intent

eta v0.10.3: the first metal catalyst-family case study, the [2+2] cycloaddition step of Martínez &
Trzaskowski, *J. Phys. Chem. A* 2022 (the ethene π complex 4atrans → the bottom-bound TS 5a‡trans, and the
side-bound TS 5a‡cis; 100-atom neutral singlets). It ships five slices: the node electronic energy in
`summary.json` (TJ Q-F4 B, first), three additive case and TS contracts, the case data and tutorial, one heavy
record slice with the Phase 3 body, and the verdict. The metal-species groundwork (GW-1) shipped in v0.10.0.

**Base.** `main` = `origin/main` = tag `v0.10.2^{}` = `cbd0671`, branch `feature/eta-rxncat-v0.10.3`. Not
stacked: v0.10.2 shipped before this compile (12-05 10:05Z), so the red team's two-ledger-writer hazard (M-5)
does not arise. Version files say 0.10.2; slice 05 bumps them to 0.10.3. Every cited code fact was re-derived by
resolve at `cbd0671` (2026-12-05). `~` marks a line that may drift; a slice that finds one moved re-derives it
and says so in its proof.

**Inputs (sha256 checked by resolve before compile):**
- Draft_PRD rev 1 `f6633151…4eca` (architect, 2026-12-04, written before TJ's Q-F4 B / Q-F5 A answers);
- CONFLICTS_rev1 `ca1a2cbe…42d5`;
- RedTeam_Report rev 1 `b329cab0…211d` (0C/5H/7M/8L; keep 5 slices);
- context only: the 12-01 round, and the v0.10.4-precompile Draft_PRD rev 1 §B (the node-E sizing; its file
  now hashes `7d09ceaa…0927`, not the `a41996dc…` the red team cited, so §B was re-read today).

The Draft and the report are archived by this compile (NOTES.md names paths and hashes). Slice 05 exports both.

**Lore.** `hyper_lore.py list --json` (2026-12-05): 92 nodes, 49 CANON, 37 PROPOSED, 5 SUPERSEDED, 1 RETIRED.
The mission obeys every CANON node, and amends two of them only through ADR-0094 once TJ approves it:
- ADR-0003 strict models; ADR-0010 / ADR-0014 no new core dependency; ADR-0019 engine markers, skip-to-fail;
- ADR-0026 thermo from eta's Hessians, qRRHO; ADR-0027 record slice, gate, verdict slice; candidates-only commits;
- ADR-0035 TS identity (amended by ADR-0094); ADR-0036 one perceiver; ADR-0040 1 kcal/mol margin;
- ADR-0047 GFN2 gates no window (amended by ADR-0094); ADR-0049 RunData v1.

PROPOSED context, obeyed: ADR-0074, ADR-0075 (amended by ADR-0093), ADR-0077, ADR-0078, ADR-0085, ADR-0089,
ADR-0090, ADR-0091 (sign gate read with each TS's bond record), ADR-0092 (seeds-only builds no relabelling table).

**Registered by this compile (PROPOSED; TJ approves with `/hyper-lore-approve`):**
- **ADR-0093** — a node's electronic energy in `summary.json` (Q-F4 B; amends ADR-0075).
- **ADR-0094** — the per-TS identity threshold with a two-sided stop rule, at every level, for Ru (Q-F5 A, Q-F6)
  and Pd (Q-J4 A, Q-T1, Q-T2); amends ADR-0035 and ADR-0047. **The v0.10.3 push waits on TJ's approval of
  ADR-0094** (red team H-1; TJ Q-F6).

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Q-F1 | 12-01 | "B: Groundwork + fuller case" | 4atrans joins as a minimum; the 4atrans → TS_trans barrier gates. |
| Q-F2 | 12-01 | "B: Both ddG and ddE (Rec)" | ΔΔG‡ and ΔΔE‡ both gate (made possible by Q-F4 B). |
| Q-U1 | 12-01 | "A: No change now (Rec)" | No `perceive_bonds` change; the metal bond rule is v0.10.4's. |
| Seeds | 12-04 page | "Geometry looks good but needs vibrations to be sure." (all Ru lines `unsure`) | Provisional; Phase 3 shows each TS's ν and mode (Q-C8). |
| By eye | 12-04 (advisor relay) | "Ru TS verdicts in. All good" | TJ confirmed 2 TSs + 1 minimum **at the SI geometries**. Not Phase 3: eta's E2E TSs still go through Phase 3. |
| Q-F4 | 12-04 23:25Z | **B** (not the Recommended A): build E into `summary.json` | Slice 01 at the front (~150–250 lines; count the byte-pinned tests first; E = the electronic energy of the lowest-G member per level; an ADR; plain words on the Phase 3 page). K5 gates L2. |
| Q-F4 (earlier cases) | 12-04 | "Keep them report-only (Rec)" | CPA and NHC ΔE rows stay report-only; each new case decides its own. |
| Q-F5 | 12-04 23:25Z | "Per-TS threshold 0.35 (Rec)" | G-C; 0.35 on both Ru TSs. |
| Q-F6 | 12-04 23:31Z | "All levels + stop rule (Rec)" | 0.35 at UMA and GFN2; two-sided stop rule (≥ 0.05 below every reaction-mode overlap, ≥ 0.03 above every non-reaction overlap; a break is stop-and-report, never re-tuned); one amending ADR; the push waits on TJ's approval. |
| Q-J4 | 12-04 23:29Z | A (Rec): Pd `breaking_bonds` + signed vector + per-TS 0.35 | Written into ADR-0094 now; built in v0.10.6. |
| Q-T1 / Q-T2 | 12-04 23:40Z / 23:56Z | "Each bond must move right (Rec)"; "Per-TS (Ru rule)" | Govern G-E (v0.10.4+), recorded in ADR-0094. Ru's [2+2] gates use the forming-only check. |
| Q-O1 | 12-04 23:30Z | "Ru, charged, Ir, Pd, Yu, Ni (Rec)" | The Roadmap's Planned order minus v0.10.3 (slice 05). |
| Q-C8 | v0.10.0 | every Phase 3 row lists each gated TS: id, ν, bond-distance changes along the mode, xyz/mode paths, an empty confirm/reject column | R17. |
| Citations | TJ 12-04 | when an item moves Planned → Built, its citations move with it, citing only the papers actually used | R20. |
| Standing | culture | core MIT/BSD only; `PRDs/` read-only; verified DOIs only; every ΔG cites Grimme 2012 (DOI 10.1002/chem.201200497); never commit PDFs or PDF/SI file names; scrub gate; Phase 3 is TJ's, never promote; clean room; never read `spec/archive/` or `tests/candidate_outputs/` | SR-1…SR-7. |

No new TJ question is opened by this compile (H-5 converged, so the K1 fallback question it would have needed was not opened).

## 1. Introduction & Goals

**Problem.** The roadmap promises one catalyst-family case study per point release. v0.10.3 is the first metal
family. v0.10.0 built the metal-species groundwork; what remains is narrower: the case schema cannot describe a
minimum without a SMILES or an SI energy printed in kcal/mol; ADR-0035's 0.50 overlap fails the Ru TS_trans
mode; and no electronic energy reaches `summary.json`, so TJ's ΔΔE‡ gate (Q-F2 B) cannot be built without
Q-F4 B's contract.

**Solution (5 slices, one at a time, each audited):**
1. **01 node-electronic-energy (`src/`, offline):** `e_hartree_by_level`, the `node_energies` summary table,
   `NodeDifference.energy`; byte-neutral on every committed record.
2. **02 metal-case-contracts (`src/`, offline):** G-A (a `perceived_graph` minimum in `case.yaml`), G-B (an SI
   energy in kcal/mol), G-C (the per-TS overlap threshold at every level); digest-neutral.
3. **03 ru-case-data-tutorial (offline):** the case directory, the PM record, the per-case test, the tutorial and
   its offline run, README References, licence rows, the early transcription row body.
4. **04 ru-e2e-phase3 (heavy; the record slice):** the UMA tutorial E2E, the GFN2 plan, the TS review,
   candidates, bundle, acceptance record, Phase 3 body.
5. **05 verdict:** after TJ's Phase 3 answer **and** TJ's approval of ADR-0094.

**Audience.** TJ; the v0.10.4–v0.10.9 planners (G-A/G-B/G-C and node E are reused); tutorial users.

### Goals (each gated in §8)

- **G1 Node E (01).** Committed run records and summaries re-dump byte-equal; a fresh run carries E equal to its
  lowest-G member's; `energy: e` computes ΔE; CPA/NHC case dumps and the committed comparison byte-equal.
- **G2 Contracts (02).** G-A, G-B, G-C exist; every committed `plan_sha256` and case dump byte-equal; G-C reaches
  the GFN2 gate too.
- **G3 Data + tutorial (03).** `case check` exits 0 with every row `unconfirmed` until TJ's early row (R-3), the
  pins byte-equal, L1/L2/L3d/L6/L7/C3 recompute, both plans bind, the offline tutorial run passes.
- **G4 Heavy + Phase 3 (04).** Skips = 0; K1, K2, K5 present; each TS's start → end record read before any gate;
  the two-sided stop rule holds; `ACCEPTANCE_RESULT.json` fail-closed; the Phase 3 body written.
- **G5 Verdict (05).** 0.10.3 everywhere; CHANGELOG expected vs actual; the Roadmap move; ADR-0094 approved by TJ
  before push.

## 2. Confidence Mandate

**Score: 9/10.** The draft scored 6/10; the red team agreed if H-1, H-2 and H-5 were resolved before compile.
- **H-1** is resolved by TJ's Q-F6 and ADR-0094 (registered here; the push waits on TJ's approval).
- **H-2** is a stop rule carried into slices 02 and 04 (R5, R16), with the TS_cis number measured by H-5 below.
- **H-5** was run before compile (§5 "Resolve measurements", M-R4): TS_cis converged in one uninterrupted UMA P-RFO through eta's own TS path at `cbd0671` (161 of 400 steps; ν −346.5 cm⁻¹; reaction overlap 0.519, highest non-reaction overlap 0.206; H79 stays on N75).
- The transcription, the graph key and the automorphism counts were re-measured on resolve's own pins (M-R1, M-R2,
  M-R5).

What keeps it below 10: the relaxed signs have smaller margins than PM1's (M-R4, mixed sources: ΔΔG‡ +5.36 vs +8.58, ΔΔE‡ +2.42 vs +6.90; red team H-4 d); TS_cis's
UMA singlet–triplet gap is only 6.9 kcal/mol (vertical); and the E2E is a different trajectory from any
measurement (it is the first full-pipeline Ru run), so its outcome is read under stop rules, never tuned.

## 3. Scope

### In scope
1. Slice 01: node E (Q-F4 B; red team M-7).
2. Slice 02: G-A, G-B, G-C (Q-F5 A, Q-F6), the digest test.
3. Slice 03: transcription against resolve's pins, the case directory, the PM record (with a small, default-off
   extension of `derive_case_pm.py`, R-2), `test_ru_case.py`, the tutorial and its offline run, README
   References, licence rows, the early row body.
4. Slice 04: the early row applied, the UMA E2E, the GFN2 plan, TS review, candidates, bundle, record, Phase 3 body.
5. Slice 05: release files, the Roadmap move (TJ 12-04 rule), DISCREPANCIES, the design export, the suites.

### Out of scope (mentioned only as notes)
- **G-E** (`breaking_bonds`, the signed reaction vector; Pd, Q-J4 A): v0.10.4+ (built where its first consumer
  lands). ADR-0094 records it so TJ approves once.
- **The metal bond rule (GW-2)** and any `perceive_bonds` / topology-audit change (Q-U1 A): v0.10.4.
- **Heavy-atom-only relabelling** for large non-metal graphs, and the narrow uncaught path where
  `search_ts_samples`' own table (forming bonds dropped) exceeds the cap after the ensemble's table passed
  (`conformers/ts_sampler.py` ~683, re-checked at `cbd0671`): v0.11.0, the lead's note.
- Every other Ru structure (1a, 3a, 4acis, 6a, 7a‡, 9a, paths b–f, 2a‡), the propagation and E/Z study.
- Peschek 2019 data of any kind (background citation only).
- DFT; implicit solvent on UMA; charged or open-shell runs; GUI; HTE/C; any conformer search (seeds-only).
- A gate on any GFN2 or ALPB value; K2g/K3g are dropped (H-3).
- The review export's E (it stays G-only).

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want the gas ΔΔE‡ to gate, not only be shown. | Slice 01 node E; K5 sign gate on L2 (R11). | P0 |
| US-002 | As TJ, I want the first metal case to run eta's real species path. | 4atrans binds as a `perceived_graph` minimum; the barrier and ΔΔG‡ come from one run. | P0 |
| US-003 | As TJ, I want each Ru number traceable, dual-transcribed and confirmed by me. | §5 pins; R8 (independent re-transcription); the early row. | P0 |
| US-004 | As TJ, I want each TS's vibrations and identity margins shown before I confirm it. | R17: ν, mode files, the reaction overlap, the threshold, the highest non-reaction overlap, the N75–H79 track, PM1's forces. | P0 |
| US-005 | As a later-family planner, I want metal contracts I can reuse. | G-A/G-B/G-C and node E are additive, metal-generic, digest-neutral; ADR-0094 covers Pd. | P0 |
| US-006 | As a user, I want the tutorial to say why eta's numbers differ from the paper's. | R12 with H-4/M-1/M-2/M-6 wording. | P0 |
| US-007 | As TJ, I want the Roadmap to cite what was used. | R20. | P0 |

## 5. Technical Specifications

### Finding dispositions (red team rev 1: 0C/5H/7M/8L; every resolution taken as written, lead ruling 1)

| Id | Sev | Disposition | Carried by |
|---|---|---|---|
| H-1 | H | ADR-0094 amends ADR-0035 and ADR-0047 by id and covers every level (Q-F6). The push waits on TJ's `/hyper-lore-approve` (slice 05 acceptance). The lead tells TJ, as an FYI through the advisor, that A also lowers GFN2's overlap gate on the two Ru TSs and that each TS shows its threshold beside its highest non-reaction overlap. ADR-0047 and ADR-0077 in the mission's lore. | ADR-0094; R5; R21 |
| H-2 | H | Two-sided **stop rule**, never a re-tune: 0.35 ≥ 0.05 below every measured reaction-mode overlap and ≥ 0.03 above every measured non-reaction real-mode overlap, over every measured Ru TS geometry including TS_cis after H-5 (M-R4) and the E2E. A break is stop-and-report to the lead and TJ. The page and `ts_review` show, per TS, the reaction overlap, the threshold and the highest non-reaction overlap. | R5, R16, R17 |
| H-3 | H | (1) The 12-03 GFN2 rows enter the Measured table (§5). (2) `N75-H79` and `Ru0-H79` join `--distances` and the start → end record on both engines; "the N75–H79 proton moves to Ru" joins R15's UMA stop rule. (3) **K2g and K3g are dropped** (the red team's recommendation): GFN2's minimum is a different species (N–H → Ru–H). K1g (TS–TS) stays, report-only. (4) The GFN2 TS rows are labelled "expected `missing`" before the run. | R9, R11, R15, R17 |
| H-4 | H | (1) No text says UMA reproduces the paper's barrier or is "close to the paper's"; K2 = "UMA's relaxed 4atrans → TS_trans barrier; the window spans the SI-geometry projection (non-stationary on UMA) and the relaxed value". (2) PM2 is named "standalone P-RFO (precompute runner, eta `e946532`)" in PM.json, SOURCES and the tutorial. (3) §7 risk: the relaxed sign margins (M-R4: ΔΔG‡ ~+5.4, ΔΔE‡ ~+2.4 kcal/mol). (4) The page shows PM1's max forces beside PM1's values. | R10, R12, R17, §7 |
| H-5 | H | Run before compile (M-R4), as the red team specified: one uninterrupted UMA P-RFO from the SI seed through eta's own TS path (a one-TS seeds-only plan via `eta-rxncat run`) at the release base `cbd0671`, `max_steps` 400. **Converged in 161 steps** (8 min 20 s slot wall). (2) N = 161 → 200 + 100 = **300**; 300 × 2.65 s = 795 s < the 1800 s wall (L-5). (3) The fallback question was not needed. The run is recorded in NOTES and SOURCES (L-8). | M-R4; R9 |
| M-1 | M | The overlap physics, everywhere it is explained (tutorial, ADR-0094, field note): "With one forming C–C pair, the light ethene H carry about 44 % of the Cartesian mode's norm, so a one-pair overlap is capped near √0.25–0.30 ≈ 0.50–0.55 even at a real saddle." | R12, ADR-0094 |
| M-2 | M | L2 and L6 operands are `e_sp`, level "M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\*", solvent `null`. The G rows use quantity `g_opt` (the composite solvated G, R-4). The −1.497 kcal/mol offset may be noted in SOURCES as an observation. | R10 |
| M-3 | M | M-R1 passes at max \|Δ\| ≤ 1e-8 Å (8 vs 9 decimals); pins keep the SI's 9-decimal strings. | M-R1 |
| M-4 | M | SR-2 carries exit 3. | SR-2 |
| M-5 | M | Moot: v0.10.2 shipped before this compile; one ledger writer. | — |
| M-6 | M | "Vertical UMA singlet–triplet gap (triplet single point at the singlet geometry)" in the early row, SOURCES and the tutorial; the electron count is never charge evidence (the PBF Esolv is). | R10, R12, R13 |
| M-7 | M | (a) ADR-0093 and the tutorial state both definitions; a two-member unit test shows they differ; ties → lowest member index. (b) Slice 01 acceptance: `test_dump_stability.py` green with no pin edit, plus a fresh fake-engine run carrying E. (c) ADR-0093 amends ADR-0075's table list. (d) **K5**: `node_difference` uma [TS_trans] → [TS_cis] with `energy: e` against L2, **sign** gate (window only if TJ approves at Phase 3). L6 stays report-only; the page shows the E2E's E-based value beside it. (e) Every Q-F4 A sentence of the draft is turned in this compile (§3, Checklists, tutorial, §6, R18's Known issue, Goals, the slice table). Re-runs of committed cases will show the new table in candidate-vs-fixture deltas; CHANGELOG calls it additive. | slices 01, 03, 04, 05 |
| L-1 | L | Carry row reworded: the TS seed path still computes heavy-atom automorphisms after the seed's search under a sampler; under seeds-only it builds no table (ADR-0092, v0.10.2), so `dedup_capped` cannot fire here (M-R5). | §5 |
| L-2 | L | R21's sweep replaces SI and PDF file names only, not repo paths (`xyz/int4atrans.xyz` …); both counts recorded. | R21 |
| L-3 | L | Slice 04 records peak RSS; above the reservation it is disclosed and stop-and-report; never retried larger. | R15 |
| L-4 | L | Superseded by Q-F4 B; the page shows the E2E ΔE‡ (L6) from the new table. | R17 |
| L-5 | L | G-D's N obeys N × 2.65 s < 1800 s (P-RFO's `max_wall_time_s` default), or the plan sets `max_wall_time_s` with N. | R9 |
| L-6 | L | Renumbering wording: "names, base and slice ownership change; the case, the gates and the contracts do not". | §3 note |
| L-7 | L | ADR-0094 item 7 fixes the "1.976 Å" text. | ADR-0094 |
| L-8 | L | TS_cis's relaxed record is H-5's pipeline record (M-R4), named with its sha256 in SOURCES; it is not a PM2 basis value (R-2). | R9, R10 |
| **R-1** | resolve | **New.** The released `derive_case_pm.py` writes a window as `[min − 1.5, max + 1.5]` rounded outward (`MARGIN_KCAL_MOL = 1.5`, v0.10.1 T11); the draft's K2 window [14.9, 19.5] assumed 1.0. Ruling: K2's window is the tool's, **[14.4, 20.0]** (basis PM1 18.489, PM2 15.908), which satisfies POLICY.md's "at least 1.0" margin; the tool is not changed. L3d 18.936 lies inside either way. | R9, R11 |
| **R-2** | resolve | **New.** The tool needs one converged PM2 at eta `e946532` for every structure of a basis entry and refuses otherwise; TS_cis has none (its 12-02 P-RFO hit `max_steps`), and H-5 ran the pipeline at `cbd0671`, a different code base. Ruling: slice 03 extends `tests/e2e/derive_case_pm.py` additively and default-off: (1) a **sign** basis entry may be PM1-only when a structure has no converged PM2, recorded with the reason (`pm2: null`); (2) an electronic-energy basis (`--basis-e ID=TO:FROM`, PM1 E) for K5. The CPA and NHC `PM.json` re-derive byte-equal (proof command, as v0.10.2 M-2). K1 basis = [PM1 +8.583]; K5 basis = [PM1 +6.902]; both sign gates. H-5's relaxed values are shown on the page and in SOURCES as context, never as basis. | R9 |
| **R-3** | resolve | **New (read in code, `casestudy/check.py` ~187-190 at `cbd0671`).** `check_case` reports an unconfirmed row only when it is a `known_mismatch`; Ru has none, so `case check` exits 0 in slice 03 with every row `unconfirmed`, and `case compare` reports each gated row `unconfirmed_not_gated` (`compare.py` ~178) until TJ's early row. Slice 03's gate: `case check` exit 0 and `test_ru_case.py` asserting every row `unconfirmed`; slice 04 applies the answers before any engine run, so the E2E's gates are live. A `known_mismatch` appearing in slice 03 is stop-and-report (none is expected). | R10, R11, R15 |
| **R-4** | resolve | **New.** `casestudy/models.py` `Energy = e_opt \| g_opt \| e_sp \| g_corr`. The SI's G is the composite M06//B3LYP + PBF + thermal G at the optimised structures, so its rows are `g_opt` with value in kcal/mol (G-B); `g_corr` is a thermal correction and does not fit. | R10 |

### Resolved trade-off log

| # | Decision | Why |
|---|---|---|
| T1 | 5 slices: 01 node E, 02 contracts, 03 data + tutorial, 04 heavy record + Phase 3, 05 verdict | Q-F4 B; red team "keep 5"; two `src/` slices kept apart (run-record byte neutrality vs case/plan digest neutrality); ADR-0027 kept. |
| T2 | K1 = sign gate on L1 (12.594), basis [PM1 +8.583] | Q-F2 B; a window only if TJ approves one at Phase 3 (R-2: no relaxed PM2 basis at `e946532`). |
| T3 | K2 = window [14.4, 20.0] on L3d (18.936), basis [PM1 18.489, PM2 15.908]; TJ approves at Phase 3; sign if TJ declines | R-1; POLICY.md; H-4 wording. |
| T4 | K5 = sign gate on L2 (10.777, `e_sp` M06), `energy: e`, basis [PM1 +6.902]; L6 report-only | Q-F4 B; M-7 (d). |
| T5 | G-C: `min_forming_stretch_overlap` 0.35 on both Ru TSs, every level, two-sided stop rule | Q-F5 A, Q-F6; H-1, H-2; ADR-0094. |
| T6 | GFN2: K2g, K3g dropped; K1g and K4 report-only | H-3; ADR-0047. |
| T7 | G-D: UMA TS `optimizer_options: {max_steps: N}`, N from H-5 (steps used rounded up to 100, + 100), within the 1800 s wall | H-5, L-5. |
| T8 | Node E = the lowest-G member's E; separate `node_energies` table; review export unchanged | Q-F4 B definition; M-7; ADR-0093. |
| T9 | Ru plans are seeds-only on all three nodes; the automorphism counts (M-R5) block nothing | Lead ruling 3; ADR-0092. |

### Requirements

**Slice 01 — node electronic energy (`src/`, offline; Q-F4 B)**

- **R1 Count first.** Before any edit, list every test that byte-pins or hashes a run record, a summary or a
  `case_comparison.json` (resolve's scan: `tests/unit/test_dump_stability.py` re-dumps every committed plan, run
  record and summary; `tests/unit/review/test_export_forming_window.py` `V090_SHA256`; `tests/unit/review/test_bundle.py`
  `V070_INDEX_SHA256`; `tests/e2e/acceptance_record_case.py` hashes produced files without pinning). Expected
  pin edits: **0**. Any pin that moves is stop-and-report.
- **R2 Contract** (ADR-0093): `GraphNodeResult.e_hartree_by_level: dict[str, FiniteFloat]` (`core/run_plan_models.py`
  ~533), omitted from the dump while empty; filled by the scheduler beside `g_hartree_by_level` (`scheduler.py`
  ~417) and by the refinement path (`orchestrator/refine.py` ~311-317) as the lowest-G member's E (count-summed;
  ties → lowest member index); `orchestrator/reporting.py` writes a `node_energies` table (`node_id`, `level_id`,
  `e_hartree`) and `node_energies.csv` only when non-empty; `NodeDifference.energy: Literal["g", "e"] = "g"`
  (`casestudy/models.py` ~243), dropped at its default; `casestudy/compare.py` `_node_energy` (~135) reads
  `e_hartree` from that table for `energy: e` (a missing E is `missing`, never 0). The review export is untouched.
- **R3 Tests:** old records → summaries byte-equal (`test_dump_stability.py` green, no pin edit); a fresh
  fake-engine run carries E equal to the lowest-G member's; a two-member node shows E ≠ the ensemble's E (M-7 a);
  an `energy: e` selector computes ΔE; the CPA/NHC `case.yaml` dumps and the committed v0.10.1 `case_comparison.json`
  re-derive byte-equal; plan digests unchanged.
- **R4 CHANGELOG** `## [Unreleased]` Added line (additive E; future candidate deltas show the new table).

**Slice 02 — metal case and TS contracts (`src/`, offline)**

- **R5 G-C** (ADR-0094): `TSTemplateBinding.min_forming_stretch_overlap: float | None = None` (0 < x ≤ 1;
  dropped at `None`; `core/run_plan_models.py` ~165). The TS path applies it to `TSValidationOptions` for that
  node the way `with_forming_window` applies the window (`orchestrator/ts.py` ~110), so **both** the UMA identity
  check (`thermo/ts.py` ~174-180) and the GFN2 core-only gate (`orchestrator/scheduler.py` ~229-233) read it.
  The TS member, the TS unit record and `ts_review` record the threshold used and the highest non-reaction
  overlap. `None` gives today's bytes.
- **R6 G-A:** `CaseStructure.identity: Literal["smiles", "perceived_graph"] = "smiles"` (dropped at default;
  `casestudy/models.py` ~109). A `perceived_graph` minimum has no `smiles`, `index_order: si`, and records its
  `graph_key` (`graph:<sha256-12>`, `conformers.species_graph.graph_key` over `perceive_bonds` of its XYZ), which
  `case check` recomputes. `perceived_graph` on a `ts`, or with a `smiles`, is refused with a closed message.
- **R7 G-B:** `SIEnergy.value_kcal_mol: DecimalString | None = None` (`casestudy/models.py` ~92), exactly one of
  `value_hartree` / `value_kcal_mol` (every committed case keeps hartree); `CaseSpec.operands()` gives the
  matching unit; `check.py`'s plausibility pass skips kcal rows (a stated limit); the case page prints the unit
  (`review/bundle.py`).
- **R8 Digest neutrality and tests:** a test pins, computed at the base before any edit, every committed plan's
  `plan_sha256`, the CPA and NHC `load_case` dumps and the committed v0.10.1 `case_comparison.json`, re-derived;
  each field's refusals and default path; a fake-engine run proving G-C applies only to its node **and at a GFN2
  level** (H-1). The auditor mutates each serializer.

**Slice 03 — Ru case data, tools, tutorial (offline)**

- **R9 Directory and PM.** `tests/e2e/data/cases/ru-metathesis-martinez2022/`: `case.yaml` (`family: ru`),
  `xyz/{int4atrans,TS_trans,TS_cis}.xyz` (byte-equal to §5's pins, re-transcribed independently per R8 of POLICY
  without reading resolve's files; a mismatch is stop-and-report), `graph/ru.graph.yaml` (ReactionGraph schema 1:
  `int4atrans` `reactant`, priority 1; TS_trans / TS_cis `transition_state` in SI order, `active_atom_indices`
  [0, 1, 94, 95]; edges int4atrans → each TS; thermo `grimme_qrrho`, 298.15 K, 1 atm, 1 M as the CPA graph),
  `plans/uma.plan.yaml`, `plans/gfn2.plan.yaml`, `SOURCES.md`.
  - **Plans.** `uma.plan.yaml`: level `uma` (`uma_direct` uma-s-1p2p1, `inference_settings: high-precision`,
    device cuda; geomeTRIC for the minimum, P-RFO for the TSs with `optimizer: prfo`, `optimizer_options: {max_steps: 300}` (the minimum keeps geomeTRIC at its defaults, `scheduler.py` ~935-951) (G-D,
    T7)); refine level `gfn2_alpb_toluene` (single points, report-only); `int4atrans` `identity: perceived_graph`,
    `conformer_options: {seeds_only_bool: true}`, one seed; `ensemble_options: {seeds_only_bool: true}`; TS bindings
    `forming_bonds` [[1, 94]] (TS_trans) / [[1, 95]] (TS_cis), `constrained_core` [0, 1, 94, 95],
    `reactant_node_ids: [int4atrans]`, no `forming_window_angstrom`, `min_forming_stretch_overlap: 0.35`;
    `topology_policy: report`; no `selectivity_kind`. `gfn2.plan.yaml`: the same graph on `xtb_subprocess` GFN2,
    level `gfn2`, P-RFO at its defaults (1800 s wall), the same 0.35. Both bind offline. Pin both new plans in
    `tests/unit/test_dump_stability.py` (v0.10.2 field note).
  - **PM record** `docs/prd/v0.10.3/measurements/PM.json` from the 12-02 records (eta `e946532`) via
    `tests/e2e/derive_case_pm.py` with R-2's additive extension: `--structures int4atrans,TS_trans,TS_cis
    --basis K1=TS_cis:TS_trans --gate K1=sign --basis K2=TS_trans:int4atrans --gate K2=window --basis-e
    K5=TS_cis:TS_trans --distances C1-C94,C1-C95,Ru0-C94,Ru0-C95,Ru0-S73,N75-H79,Ru0-H79 --pm2-label "standalone
    P-RFO (precompute runner, eta e946532)"` (SI 0-based). Expected (resolve, from the records): K1 [+8.583],
    K2 [18.489, 15.908] → window [14.4, 20.0], K5 [+6.902]. The CPA and NHC `PM.json` re-derive byte-equal (proof
    command: source sha256 list, output sha256, committed sha256); the extension is unit-tested on synthetic
    fixtures. The H-5 record is cited in SOURCES (M-R4: its `scheduler_run.json` sha256 and the store's TS rows)
    as context, never as basis (R-2, L-8).
- **R10 Literature values and comparisons** as §5 "Literature values" and "Comparisons". Every row
  `confirmation: unconfirmed` until TJ's early row (R-3). Level strings: Egas rows "M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\*",
  `e_sp`, solvent null (M-2); G rows `g_opt`, kcal/mol (G-B), "M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\* + PBF(toluene),
  RRHO, 298 K", never "gas-phase". The minimum `int4atrans` is `identity: perceived_graph` with its graph key.
- **R11 Per-case test** `tests/unit/casestudy/test_ru_case.py` (after `test_nhc_case.py`): pins; one element
  order across the three files; each structure's graph key (`graph:04eb66afc835`); index lists named `si`;
  quote hashes; `check_case` = `[]` (R-3) with the committed confirmation state asserted (the test pins the
  committed state); the gates equal PM.json (K2 window [14.4, 20.0]; K1, K5 no window); K2g/K3g absent (H-3);
  `bind_plan` on both plans; the seeds-only pool is exactly the seed; both TS bindings carry 0.35.
- **R12 Tutorial** `docs/tutorials/ru-metathesis-martinez2022.md` (the CPA tutorial's structure; its runnable
  fences are exactly ```` ```sh eta-run ````): case check; run the UMA plan; summary; case compare; the bundle block. Content: the
  reaction and why three structures; how eta runs a metal minimum (`perceived_graph`, seeds-only, graph key,
  g = 1, record-only audit; the bond rule is v0.10.4's); the comparison (gas UMA vs the paper's
  M06-D3//B3LYP-D3 + PBF(toluene) G, solvent shares +0.44 on L3d and −0.12 on L1; qRRHO vs RRHO; ΔE now gated
  as a sign through node E, with both E definitions (M-7 a); every window is reproducibility, not agreement;
  never "close to the paper's" (H-4)); the TS identity threshold with M-1's physics and the stop rule; the
  hypothetical neutral model (M-6, vertical gaps); σ provisional (true σ = 1); L7 a Curtin–Hammett reference;
  L4 from 4acis; GFN2's minimum moves the N–H proton to Ru (H-3); citations (Martínez 2022, Peschek 2019
  background, Hay & Wadt 1985, Goerigk & Grimme 2011, Tannor 1994, Marten 1996, Bochevarov 2013, UMA/OMol25,
  GFN2-xTB, ALPB, Grimme 2012 on every ΔG). Offline proof: a fake-engine run of the tutorial blocks with a
  `perceived_graph` minimum and node E (the `test_tutorial_runner.py` / `test_nhc_tutorial.py` pattern), as a new
  `tests/unit/casestudy/test_ru_tutorial.py`.
- **R13 Citations and licence rows.** README `### References` gains Martínez 2022 (moved out of "Planned case
  studies"), Peschek 2019, Hay & Wadt 1985, Goerigk & Grimme 2011, Tannor 1994, Marten 1996, Bochevarov 2013 (the
  DOIs in §5 "Citations"; all Crossref-verified by the red team, 2026-12-04). `docs/licence-inventory.md` "Third-party
  data": "article © 2022 The Authors, CC BY 4.0 (Crossref + PDF link); SI: none stated", what is committed, the
  attribution ("changes: re-formatted to XYZ"), read 2026-12-04. SOURCES: the charge/spin inference (M-6), the σ
  note, the kcal-row plausibility limit, the L7 label, the −1.497 offset observation (M-2), PM2's name, H-5's
  record.
- **R14 Early transcription row body** (scratch; the lead sends it): E1 every printed value with quote and
  locator; E2 the three structures, their index lists, the active set, charge 0 / singlet with the **vertical**
  UMA singlet–triplet gaps (M-6); TJ's 12-04 seed lines and by-eye check shown as "at the SI geometries, not
  Phase 3".

**Slice 04 — heavy E2E, TS review, Phase 3 body (the record slice)**

- **R15 First, offline:** apply TJ's early-row answer to `confirmation` blocks only; `case check` exits 0;
  commit `case.yaml` (and `test_ru_case.py`'s committed-state pin) alone before any engine run. If the early row is
  unanswered, stop and report.
- **R16 Runs** (SR-2), UMA first: `pytest tests/e2e/test_case_studies.py -m e2e -k ru-metathesis-martinez2022`
  with `ETA_RXNCAT_ACCEPTANCE=1`, `--basetemp <scratch>` (keeps the store), the junit out and pytest output in its
  own file; timeout = 2 × H-5's measured slot wall + the 12-02 walls, floor 1800 s; `--ram-mb` max(7168, the
  measured peak + 1 GiB) (= 7168: H-5 peaked at 5,271 MiB; PM1's FD Hessian at 6,814 MiB, L-3). Then `eta-rxncat run` + `summary` + `case compare` on `plans/gfn2.plan.yaml`
  (timeout 5400 s, `MemoryMax=3G`, `ETA_RXNCAT_XTB` set; check the GFN2 rows ran). **The order:** after the UMA
  job read only its exit, wall and peak RSS; then run the TS review and write each TS's start → end record
  (C1–C94/95, Ru–C94/95, Ru–S73, N75–H79, Ru0–H79, the reaction overlap, the threshold, the highest non-reaction
  overlap); only then read the junit, the summary and the comparison. **Stop rules (do not tune, do not re-run):**
  int4atrans fails to converge, keeps an imaginary mode, loses ethene (Ru–C94/95, C94–C95 vs the SI's) or moves
  H79 from N75 to Ru on UMA; a TS fails identity at 0.35; the two-sided rule breaks on any measured geometry
  (H-2); a K-row is `missing` or `fail`; peak RSS above the reservation (L-3).
- **R17 TS review, candidates, bundle, record:** `case_ts_review.py` on the UMA run and the GFN2 run (failed units
  listed) → `ts_review.json`, xyz and mode files; candidates to `tests/candidate_outputs/v0.10.3/<case>.<engine>/`
  (with `ts_review/`), committed alone; junit `hostname` replaced; one bundle with the case page, its manifest
  verified; `acceptance_record_case.py --case ru-metathesis-martinez2022 --version 0.10.3` →
  `docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`, fail-closed.
- **R18 Phase 3 body** from the slice's own scratch outputs: each TS (Q-C8 columns; ν beside the SI's 275.02i /
  419.84i; the reaction overlap, the threshold 0.35 and the highest non-reaction overlap; the start → end record
  with the N75–H79 track; PM1's max forces beside PM1's values (H-4)); GFN2 TS rows labelled "expected `missing`"
  ahead of the run, then the actual; int4atrans (lowest frequencies, graph key, audit record, Ru–S73); the
  comparison table with K1, K2 (window for approval), K5 and their literature, C3; the E2E ΔE‡ beside L6 (L-4);
  plain words on node E (Q-F4 B) and both E definitions; the vertical singlet–triplet gaps; TJ's 12-04 seed lines
  as "unsure, provisional" and the by-eye check as "at the SI geometries". Every ΔG cites Grimme 2012.

**Slice 05 — verdict (after TJ's Phase 3 answer)**

- **R19 Release files:** 0.10.3 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; CHANGELOG
  `[0.10.3]` (the `[Unreleased]` lines of slices 01–02 kept word for word) with every expected-vs-actual stated
  honestly (GFN2 TS outcomes; σ provisional; the per-TS threshold and its margins; node E additive; the metal
  bond rule deferred to v0.10.4; GFN2's N–H → Ru–H minimum); README pitch/Features and a "Case studies" entry;
  DISCREPANCIES marked; the verdict block from real CPU suite runs; E2E skips read from slice 04's record.
  Touches include `tests/unit/test_dump_stability.py` and `tests/unit/test_package.py` (a promotion moves counted
  records and the version pin; v0.10.2 field note).
- **R20 The Roadmap citation gates (TJ 12-04; lead ruling 6):**
  1. v0.10.3 moves Planned → Built; its line cites only "Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A*
     **2022**, *126*, 720–732, DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336)",
     **copied from README at `cbd0671`**, never re-typed. Peschek 2019 is not on the Built line (no data used).
  2. The Planned list keeps TJ's Q-O1 order minus v0.10.3 (v0.10.4 charged, v0.10.5 Ir, v0.10.6 Pd, v0.10.7 Yu,
     v0.10.8 Ni, v0.10.9 Rh, then v0.11.0, then the Eta-TSOpt line); no line is renumbered.
  3. README `### References` holds the slice 03 entries (verified here).
  4. `tests/unit/test_references.py` green after the design export; the Roadmap diff quoted in PROOF.
- **R21 Design export and lore gate:** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and
  RedTeam_Report (paths in NOTES.md) into `docs/prd/v0.10.3/design/`, one call per file; sweep the exported
  copies for `\.pdf\b`, `\.zip\b`, `_si_` and SI/PDF `\.xyz` file names (not repo paths, L-2), replace each with
  its citation, record both counts; scrub gate exit 0. **ADR-0094's status is CANON (TJ approved) before the
  slice hands back for the push** (H-1); if not, the slice stops at "ready, waiting on TJ's lore approval".

### Case pins (resolve's transcription, POLICY R6; slice 03 must match byte for byte)

Source: Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126* (5), 720–732, DOI
10.1021/acs.jpca.1c09336 (Crossref-verified 2026-12-04). TJ's copy of the article (13 pages) sha256
`f8d2d4496a6875d0c8204a3ba1c6663ad8e613553f3c6ce8ceb0ff809db8f911`; TJ's copy of the SI (72 pages) sha256
`bb29b156b371cfa60d895eb164d6034d98e3fc35c9654437c91275d21e681410`. Extracted 2026-12-05 by resolve with R6
(`pdftotext -bbox`, mid-x split, 3 pt line grouping by word centre, footers dropped); SI page N = PDF page N;
article p. 720 + k = PDF page k + 1. Each label occurs once in the SI, so (page, column, label) is unique.

**XYZ format:** ASCII, LF, final LF; line 1 the atom count; line 2 the structure id alone; then
`<El> <x> <y> <z>`, single spaces, the SI's 9-decimal digit strings verbatim, SI order, Ru = atom 0.

| File (`xyz/`) | SI page / column / label | Atoms | Formula | Egas (Eh) | Esolv | G (kcal/mol) | Imag. | sha256 |
|---|---|---|---|---|---|---|---|---|
| `int4atrans.xyz` | S17 / left / 4a trans | 100 | C40H50N6ORuS2 | −2847.425848 | −2.4487 | −1786323.645 | — | `0001cc22b6ba2acc0dd558a0f0ee6d4cac983293452d0da6b269273beca6429c` |
| `TS_trans.xyz` | S17 / right / 5a‡ trans | 100 | C40H50N6ORuS2 | −2847.394068 | −2.0104 | −1786304.709 | 275.02i | `f325eca08e8434d6805347dfeed09a6e879934513b953dc14d2863070f095469` |
| `TS_cis.xyz` | S21 / left / 5a‡ cis | 100 | C40H50N6ORuS2 | −2847.376893 | −2.1328 | −1786292.115 | 419.84i | `b4cea60998ba1b84615f33f4c2f7ca172cf3445ce6674c6b39fe5b1ac1dd4f54` |

Table S3 (p. S10) also prints ZPE / S / H: 522.232 / 297.407 / 33.437 (4atrans), 521.323 / 296.682 / 32.686
(5a‡trans), 522.550 / 295.490 / 33.042 (5a‡cis). The 12-02 precompute inputs carry 8 decimals and other
sha256s; they are not pins (M-R1 compares coordinates).

**Indices (SI 0-based; SI 1-based labels in brackets):** Ru0 [Ru1]; alkylidene C1 [C2]; ethene C94 [C95], C95
[C96]; thione S73 [S74]; chelator N75 [N76] and its H79 [H80]. TS_trans forms C1–C94, TS_cis forms C1–C95 (the
ethene carbons swap roles). Active set [0, 1, 94, 95].

**Printed lines (canonical NFC strings; sha256 of the NFC UTF-8 bytes):**

| Id | Locator | Quote | sha256 |
|---|---|---|---|
| S3 int4atrans | SI p. S10, Table S3, right half | `-2847.425848 -2.4487 -1786323.645` | `2b70bc34ff824a1b6e21d8a20b08b929816454b8805e1a2fce8d7ccee0672860` |
| S3 TS_trans | SI p. S10, Table S3, right half | `-2847.394068 -2.0104 -1786304.709` | `006b27a17c5d30696a0d653754a491a57026672e3ba995e548800d001c025441` |
| S3 TS_cis | SI p. S10, Table S3, right half | `-2847.376893 -2.1328 -1786292.115` | `c8d6cba53f1ba62ef6e827ecb9d35dcc05f4788642e4044c6a7cadd10fa4be0a` |
| TS_trans ν | SI p. S17, right | `5a ‡ (275.02i cm -1 )` | `1a3cbd2862af828127194fa7c6ef463e25b66aaeac030a6b59c49bb68a5e5d94` |
| TS_cis ν | SI p. S21, left | `5a ‡ (419.84i cm -1 )` | `e3a1f7a9c79756a6e46514970def28f6ace2c2c88e91a67b379b22d4aed779b8` |
| L3 | article p. 724, right | `step is 18.9 kcal/mol, which is estimated via the 5a trans transition` | `d0997eca1c3ede5ae1031a6e79a599c109b74990b10314e684570f80b6841a19` |
| L4 | article p. 725, right | `tion (ca. −6 kcal/mol), but the energy cost of 31.2 kcal/mol to` | `fa9dc5ee085b4893313495ab30b8c49bea442b9c07e2ca3e4989347569325001` |
| licence | article p. 720, left | `© 2022 The Authors. Published by` | `93c83703e8b1afa68b3c600af26910eef09557395214f4dbb9a37fa433a611fe` |

Extraction notes (slice 03 must reproduce them, not "fix" them): the article's ‡ sits more than 3 pt above its
line and extracts as its own line, so the L3 quote reads "5a trans"; the L4 quote keeps U+2212 (prose, not a
parsed number); Table S3 spans the page width, so the mid-x split cuts each row and the right half (Egas, Esolv,
G) is tied to its row through the unsplit row; in the SI headers the
subscript "trans"/"cis" lands on the next line. The article's extracted text names no licence; CC BY 4.0 rests on
Crossref's `license` field and the PDF's licence link (checked by the architect and the red team, 2026-12-04);
slice 03 re-checks Crossref and records both.

### Literature values (`HARTREE_KCAL_MOL` 627.5094740631; tolerance = half the value string's last digit; 298 K printed; standard state `n/a`, Δn = 0)

| Id | Quantity | Value | Class | Derivation / quote | Use |
|---|---|---|---|---|---|
| L1 | ddG_dagger (cis − trans) | `12.594` | derived | `difference` [TS_trans.g_opt, TS_cis.g_opt] (kcal/mol, G-B) | **gate K1** (sign) |
| L2 | ddE_dagger (cis − trans), gas, M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\* | `10.777` | derived | `hartree_to_kcal_mol`(`difference` [TS_trans.e_sp, TS_cis.e_sp]) = 10.777475 | **gate K5** (sign) |
| L3 | dG_dagger 4atrans → 5a‡trans | `18.9` | reported | quote L3 | display |
| C3 | check of L3 | `18.9` | derived, `check_only_bool`, `checks_id: L3` | `difference` [int4atrans.g_opt, TS_trans.g_opt] = 18.936 | match (Δ 0.036 < 0.05) |
| L3d | dG_dagger int4atrans → TS_trans | `18.936` | derived | as C3 | **gate K2** (window) |
| L6 | dE_dagger int4atrans → TS_trans, gas | `19.942` | derived | `hartree_to_kcal_mol`(`difference` [int4atrans.e_sp, TS_trans.e_sp]) = 19.942251 | report (K6) |
| L7 | dG_dagger int4atrans → TS_cis | `31.530` | derived | `difference` [int4atrans.g_opt, TS_cis.g_opt] | report (K3); a Curtin–Hammett reference, not a paper quantity |
| L4 | dG_dagger 4acis → 5a‡cis | `31.2` | reported | quote L4 | display (from 4acis, not in the case) |

`SIEnergy` ids `<structure>.e_sp` (hartree) and `<structure>.g_opt` (`value_kcal_mol`, G-B). The imaginary
frequencies are not a row (`LiteratureValue.unit` has no cm⁻¹); SOURCES quotes them and the page shows them.
No `known_mismatch` is expected: every value recomputes (resolve, M-R1).

### Citations (README `### References`; DOIs Crossref-verified by the red team, 2026-12-04)

Martínez & Trzaskowski 2022, 10.1021/acs.jpca.1c09336 (CC BY 4.0); Peschek, Wannowius & Plenio, *ACS Catal.*
2019, 9, 951–959, 10.1021/acscatal.8b03445 (background only); Hay & Wadt, *J. Chem. Phys.* 1985, 82, 299–310,
10.1063/1.448975; Goerigk & Grimme, *Phys. Chem. Chem. Phys.* 2011, 13, 6670, 10.1039/c0cp02984j; Tannor et al.,
*J. Am. Chem. Soc.* 1994, 116, 11875–11882, 10.1021/ja00105a030; Marten et al., *J. Phys. Chem.* 1996, 100,
11775–11788, 10.1021/jp953087x; Bochevarov et al., *Int. J. Quantum Chem.* 2013, 113, 2110–2142, 10.1002/qua.24481.
Already in README: B3LYP (Becke 1993; Lee, Yang & Parr 1988; Stephens 1994), M06 (Zhao & Truhlar 2008), UMA/OMol25,
GFN2-xTB, ALPB, Grimme 2012. Slice 03 copies each citation's authors, journal, year, volume and pages from
Crossref, never from memory.

### Comparisons (`case.yaml`; plan `uma` role `tutorial`, plan `gfn2` role `harness`; gates per POLICY.md)

| Id | Plan | Selector | Literature | Gate |
|---|---|---|---|---|
| **K1** | uma | `node_difference` uma [TS_trans] → [TS_cis] | L1 12.594 | **sign**, basis PM.json `K1` [PM1 +8.583] (T2) |
| **K2** | uma | `node_difference` uma [int4atrans] → [TS_trans] | L3d 18.936 | **window [14.4, 20.0]**, basis [PM1 18.489, PM2 15.908] (R-1); TJ approves at Phase 3; sign if TJ declines |
| **K5** | uma | `node_difference` uma [TS_trans] → [TS_cis], `energy: e` | L2 10.777 | **sign**, basis PM.json `K5` [PM1 +6.902] (T4) |
| K3 | uma | `node_difference` uma [int4atrans] → [TS_cis] | L7 | report |
| K4 | uma | `node_difference` `gfn2_alpb_toluene` [TS_trans] → [TS_cis] | L1 | report (ADR-0047) |
| K6 | uma | `node_difference` uma [int4atrans] → [TS_trans], `energy: e` | L6 19.942 | report (Q-F4: TJ's words cover ΔΔE‡ only) |
| K1g | gfn2 | as K1 at level `gfn2` | L1 | report; TS rows expected `missing` |

K2g and K3g are not defined (H-3). L3, L4 and C3 show beside the K-rows.

### Resolve measurements (2026-12-05, before compile; scratch `<home>/.cache/eta-rxncat-tmp/r0103/` and `resolve-0103/`)

| Id | Command (offline unless noted) | Result |
|---|---|---|
| M-R1 | R6 extractor on the SI and article → `resolve-0103/xyz/`; coordinate compare against the 12-02 precompute inputs | All three: element order equal, max \|Δ\| 5e-9 Å (≤ 1e-8, M-3), so the 12-02 PM records apply to the pins. Table S3, ν, pages, atom counts and formula as §5 pins; L1 12.594, L2 10.777475, L3d 18.936, L6 19.942251, L7 31.530 recompute. |
| M-R2 | `perceive_bonds` + `graph_key` on the pins (eta at `cbd0671`) | 106 bonds, `graph:04eb66afc835`, Ru neighbours C1, C24, S73, C94, C95 at all three geometries. Distances (SI): C1–C94 2.977 / 2.181 / 3.028; C1–C95 3.066 / 2.832 / 2.091; Ru0–S73 2.841 / 2.723 / 2.541; N75–H79 1.055 / 1.033 / 1.025; Ru0–H79 2.215 / 2.413 / 2.854 Å (int4atrans / TS_trans / TS_cis). |
| M-R3 | `check_case` behaviour read in code (`casestudy/check.py` ~187-190, `compare.py` ~178) | R-3. A scratch `case check` is not possible before slices 01–02 (G-A, G-B do not exist at `cbd0671`); slice 03 proves it. |
| **M-R4 (H-5, heavy)** | `hacf-host.py job run --job v0103-h5-tscis --rig eta-rxncat-hacf --ram-mb 7168 -- bash <slot>` (no `--gpu`; in-slot host check first and blocking: MemAvailable ≥ 8 GiB ok, no foreign heavy process, desktop GPU clients recorded); in the slot `timeout --signal=ABRT --kill-after=30 2400 .venv/bin/eta-rxncat run <one-TS seeds-only TS_cis plan> --store … --out …` under `/usr/bin/time -v`, `PYTHONFAULTHANDLER=1`, `TMPDIR` on disk. Plan: the 12-02 TS_cis input (sha256 `cdda8e70…cc46`, equal to the pin within 5e-9 Å), forming [[1, 95]], core [0, 1, 94, 95], level `uma` (uma-s-1p2p1, high-precision, cuda) with `optimizer: prfo`, `optimizer_options: {max_steps: 400}`; default 0.50 threshold | Queued 10:06Z behind another rig's holder; ran 10:10:22Z → 10:18:42Z. **Job exit 0, `eta-rxncat run` exit 0, wall 8:20, peak RSS 5,397,740 kB (5,271 MiB).** TS search **converged in 161 steps** (196 gradient calls, 35 exact Hessians, 3 rejected steps), final max gradient 4.5e-7 Eh/bohr, E −2849.223964 Eh. Frequency: one imaginary mode **ν −346.5 cm⁻¹** (SI 419.84i); lowest real 14.8 cm⁻¹. Validation passed at 0.50: **reaction overlap 0.519**, active-core KE 0.862, in phase, C1–C95 2.063 Å. **Highest non-reaction real-mode overlap 0.206** (600 cm⁻¹). SI → end: C1–C95 2.091 → 2.063, Ru0–C94 2.126 → 2.084, Ru0–S73 2.541 → 2.480, **N75–H79 1.025 → 1.017, Ru0–H79 2.854 → 2.787** (no proton move). G (qRRHO, 1 M, σ = 1 provisional, cap) −2848.464026 Eh. Record: `scheduler_run.json` sha256 `461c0647e8c02cb9386893cc021754031fdaf6c593e932e21da1a1969bc5e307`, plan sha256 `cfd70b51…a733`. |
| M-R4 relaxed values (mixed sources) | TS_cis from H-5 (`cbd0671`) minus TS_trans PM2 (12-02 runner, `e946532`; E −2849.227828, G −2848.472561 Eh) | **ΔΔE‡ +2.42, ΔΔG‡ (qRRHO) +5.36 kcal/mol** (PM1: +6.90, +8.58). Same sign as L2 and L1. Context only, never a gate basis (R-2): two code bases. |
| H-2 two-sided check | every measured Ru TS overlap | Reaction overlaps: TS_trans 0.474 (SI), 0.420 (PM2); TS_cis 0.511 (SI), **0.519 (H-5)** → 0.35 ≤ 0.420 − 0.05 = 0.370. Non-reaction: 0.148, 0.283, 0.313, **0.206 (H-5)** → 0.35 ≥ 0.313 + 0.03 = 0.343. Window [0.343, 0.370] unchanged: **0.35 passes**. |
| M-R5 automorphisms (lead ruling 3) | `automorphisms.py` on the three structures: eta's `permutations_and_atoms` (the dedup table) and the H-included bond graph (`perceive_bonds`), cap 100000 | eta's table (H-suppressed for a metal graph): **32** on all three. H-included: **1,719,926,784** (= 32 × Π n_H! = 32 × 53,747,712) on all three, over the cap (RDKit's own matcher confirms). Every Ru plan is seeds-only: since ADR-0092 (v0.10.2) a seeds-only TS ensemble builds no table, and a metal graph's table is heavy-atom-only anyway (32), so **no `dedup_capped`**; σ caps to 1 (provisional, `automorphism_cap`) on every node, as H-5's member shows. Ruling: record and move on (no compile block). |
| Carries (12-01 README) | read at `cbd0671` | **σ cap:** live and working as designed (`thermo/rrho.py` `capped_sigma`, `SIGMA_CAP_REASON`; σ = 1 provisional; true σ = 1 for these C1 structures). **Uncaught `ConformerInputError` from the sampler's own table:** closed for this case and for every seeds-only ensemble (`ts_sampler.py` returns the seed before its table at ~683); still live only as the narrow v0.11.0 note for a *sampled* ensemble (§3). |
| — | `hyper_ledger.py impact --files <each file>` at `cbd0671` | "Blast radius" below. |

Other records read (not run): the 12-02 PM1/PM2 values (§2 of the archived draft; K1 +8.583, K2 18.489 / 15.908,
K5 +6.902 at PM1); the 12-03 GFN2 PM2 of 4atrans (89 steps, `bonds_formed [[0, 79]]`, `bonds_broken [[75, 79]]`,
N75–H79 1.055 → 2.318, Ru–H79 2.215 → 1.485 Å: a Ru–H species, H-3) and GFN2 TS_trans P-RFO (`max_steps` at
1713 s).

### Blast radius (measured, `hyper_ledger.py impact --files`, `cbd0671`)

| Files | Node | Radius | Slice |
|---|---|---|---|
| `core/run_plan_models.py` | `eta_rxncat_core` | 20 nodes (casestudy … topology_audit) | 01, 02 |
| `orchestrator/scheduler.py`, `orchestrator/refine.py` | `eta_rxncat_scheduler` | casestudy, cli, integration, reporting, review, scheduler | 01, 02 |
| `orchestrator/reporting.py` | `eta_rxncat_reporting` | casestudy, cli, reporting | 01 |
| `casestudy/models.py`, `casestudy/compare.py`, `casestudy/check.py` | `eta_rxncat_casestudy` | casestudy, cli | 01, 02 |
| `orchestrator/ts.py` | `eta_rxncat_species_runner` | + selectivity, species_runner | 02 |
| `orchestrator/ts_ensemble.py` | `eta_rxncat_selectivity` | + selectivity | 02 (only if the threshold is passed there) |
| `review/bundle.py` | `eta_rxncat_review` | cli, integration, review | 02 |
| case data, PM, tests, tutorial, docs | `eta_rxncat_casestudy`, `eta_rxncat_scaffold`, `eta_rxncat_integration` | — | 03, 04, 05 |

No new graph node. `spec/compiled/architecture.yml` is never in `hacf_touches` (`ensure-node` adds it).

### Execution checklist (one slice at a time, each audited)

compile → 01 → audit → 02 → audit → 03 → audit → (TJ early row) → 04 → audit → TJ Phase 3 + ADR-0094 approval →
05 → audit → push (by the person's go).

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a lead
  ruling; `<home>`/`<seat>`/`<queue-item>`/`<planning>` in proofs; no queue ids, seat addresses or home paths in
  commits; no PDF, PDF or SI file name, SI prose, figure or download stamp; a quote is the one printed line.
- **SR-2 Heavy runs** (slice 04 and audit re-runs only): `python3 <rig spec>/bin/hacf-host.py job run --job <name>
  --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`, the host check first and blocking in
  the slot. UMA `--ram-mb` max(7168, measured peak + 1 GiB) (8 GiB floor); GFN2 `--ram-mb 4096` under
  `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` (6 GiB floor); CPU suites `--ram-mb 4096`
  (6 GiB floor). **No `--gpu`.** `--wait-s` ≤ 3600. **Exit 75 (queue) or 3 (in-slot host check refusal) means
  re-submit, never a verdict; a chain re-submits on 3 too and wakes the lead.** A timeout, cap kill or OOM is
  stop-and-report; never retry larger, never lower a floor. `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA,
  `ETA_RXNCAT_XTB` set (else the xtb E2E silently skips), `-m e2e` in every E2E pytest command. Record each
  `job run` line and its exit. A background run ends with a wake to the lead.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates committed alone; only
  TJ promotes.
- **SR-4 Lessons.** Unit-suffixed keys; order-free lists; measured tolerances; doc claims derived from records;
  SI 0-based indices everywhere (1-based SI labels named as such); `uv run --no-sync` in the main checkout; never
  uv in a worktree.
- **SR-5 Process.** `hyper_codegraph.py index` first; the updater once after the commit; never edit
  `architecture.yml` by hand and never list it in `hacf_touches`; ruff format oracle `--extend-exclude spec/archive
  --extend-exclude spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
  `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); a new case plan is pinned in `test_dump_stability.py`; no push,
  tag or promote; never touch older missions or `PRDs/`; no new dependency; commits under this machine's git
  identity ending with exactly the two footer lines (`Agentic-Assistant`, `Agentic-Framework` from
  `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012; every paper relied on is in README
  References and re-cited in the tutorial and E2E docs; verified DOIs only; `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP.

### Contracts

New: `GraphNodeResult.e_hartree_by_level`, the `node_energies` summary table, `NodeDifference.energy` (01);
`TSTemplateBinding.min_forming_stretch_overlap`, `CaseStructure.identity` (+ `graph_key`), `SIEnergy.value_kcal_mol`
(02). All additive, dropped at their defaults. Test-side: the `derive_case_pm.py` PM1-only sign basis and
`--basis-e` (03). Reused: `SpeciesBinding.identity` (v0.10.0), `CaseSpec` `family: ru`, `case_comparison.json`
schema 1, RunData v1, `case_ts_review.py`, the `sh eta-run` fence.

### Dependencies

Runtime unchanged. Engines `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 + ALPB. Inputs: `cbd0671`; the
12-02/12-03 precompute records (eta `e946532`); H-5's record (`cbd0671`); TJ's copies of the article and SI,
never committed.

## 6. Negative Constraints

- **DO NOT** change `perceive_bonds`, the topology audit, ADR-0035's global 0.50, or any organic default; the
  per-TS threshold enters only through ADR-0094's rule.
- **DO NOT** tune a window, an overlap threshold or a step budget to make a run pass; each comes from its rule
  and measured basis; a break is stop-and-report (H-2).
- **DO NOT** gate L3, L4, L6, L7, C3, any GFN2 or ALPB value, or any unconfirmed row; never define K2g/K3g.
- **DO NOT** report a GFN2 barrier from a minimum whose bonds changed (H-3).
- **DO NOT** write that UMA reproduces the paper's barrier or is "close to" it (H-4); never call a G row gas-phase.
- **DO NOT** hand-write a SMILES for a metal complex, or put a graph key in a `smiles` field.
- **DO NOT** change the review export for E, or any byte pin of a committed record.
- **DO NOT** use a H-5 value as a gate basis (R-2); it is context.
- **DO NOT** transcribe anything from Peschek 2019 or any structure beyond the three.
- **DO NOT** commit a PDF, a PDF or SI file name, SI prose, a figure or the download stamp.
- **DO NOT** add a dependency, JS, a CSP change, or a digest-changing field.
- **DO NOT** run a conformer search, openconf, ETKDG or CREST on the three nodes.
- **DO NOT** run heavy commands outside slice 04 and audit re-runs; no DFT; no `--gpu`.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote; never open Eta_Scripts/nMap; never
  edit `PRDs/`; never push before TJ approves ADR-0094.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The relaxed sign margins are smaller than PM1's: ΔΔG‡ ~+5.4, ΔΔE‡ ~+2.4 kcal/mol (M-R4, H-4 d) | certain | a reader overrates the agreement | the tutorial and page say so with numbers |
| TS_cis does not converge in the E2E (a different trajectory from H-5) | low–medium (H-5 converged in 161 of 400 steps on this path) | K1/K5 missing = fail | H-5's N; R16 stop-and-report; never re-run to change an outcome |
| The E2E overlap of a TS breaks the two-sided rule | low–medium | stop | H-2 stop rule; TJ decides |
| 0.35 lowers the GFN2 gate on the Ru TSs (H-1) | certain | GFN2 identity looser | ADR-0094 states it; the lead's FYI to TJ; GFN2 report-only |
| GFN2 4atrans moves N–H to Ru (H-3) | certain (12-03 record) | a GFN2 barrier would compare different species | K2g/K3g dropped; labelled on the page |
| A byte pin moves under node E | low | committed records change | R1 count first; any move is stop-and-report |
| The digest test misses a dump path | low | committed plans or cases change bytes | R8; the auditor mutates each serializer |
| TJ's early row or ADR-0094 approval is late (TJ away 12-06 → 12-12) | medium | slices 04/05 wait | 01–03 do not wait; 05 stops at "waiting on lore approval" |
| UMA peak RSS above the reservation (6.8 GiB measured vs 7168) | low–medium | under-reservation | R16 records it; stop-and-report |
| The scrub catches an SI file name in the design export | medium | push blocked | SR-1 + R21 sweep |

## 8. Success Metrics

| Goal | Gate |
|---|---|
| G1 | R1's count recorded with 0 pin edits; `test_dump_stability.py` green; the fresh-run E test, the two-member test, the `energy: e` test and the CPA/NHC/comparison byte tests green. |
| G2 | G-A/G-B/G-C tests green; every committed `plan_sha256` and case dump byte-equal; G-C proven at a GFN2 level; `case check` exits 0 on the committed cases. |
| G3 | The three XYZ equal the pins; `case check` exits 0 with every row `unconfirmed` (R-3); both plans bind; CPA/NHC PM.json re-derive byte-equal; `test_ru_case.py`, `test_ru_tutorial.py` and `test_references.py` green. |
| G4 | After R15, `case check` exits 0. UMA E2E and GFN2 plan: skips = 0. K1, K2, K5 present and `pass` (or TJ's Phase 3 ruling). Each TS's start → end record written before any gate is read. The two-sided rule holds on every measured geometry. `ACCEPTANCE_RESULT.json` fail-closed; the Phase 3 body written. |
| G5 | 0.10.3 everywhere; CHANGELOG expected vs actual; R20's four gates; DISCREPANCIES; the design export with 0 PDF/SI names; `publish_scrub.py` exit 0; suites green; ADR-0094 CANON before push. |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.3.1 | slices/01-node-electronic-energy | Carry each node's electronic energy per level (the lowest-G member's E) into the run record and a separate node_energies summary table, and let a case compare dE through NodeDifference.energy, without changing a byte of any committed run record, summary, plan or case (TJ Q-F4 B, ADR-0093). |
| OPR.0.10.3.2 | slices/02-metal-case-contracts | Add three additive, digest-neutral contracts: a perceived_graph minimum in case.yaml (G-A), an SI energy in kcal/mol (G-B), and a per-TS identity overlap threshold read by both the UMA identity check and the GFN2 core gate (G-C, TJ Q-F5 A and Q-F6, ADR-0094), with every committed plan and case dump byte-equal. |
| OPR.0.10.3.3 | slices/03-ru-case-data-tutorial | Re-transcribe the three Martinez 2022 SI structures byte-equal to the mission pins and build the Ru case directory, seeds-only UMA and GFN2 plans, the PM record from a default-off extension of derive_case_pm.py, the per-case and offline tutorial tests, the tutorial, README References and licence rows, and the early transcription row body, offline. |
| OPR.0.10.3.4 | slices/04-ru-e2e-phase3 | Apply TJ's early-row confirmations, run the Ru tutorial on UMA and the GFN2 harness plan as the release's only heavy work, write each TS's start-to-end record before reading any gate, run the case TS review, and commit the candidates, bundle, fail-closed acceptance record and Phase 3 body. |
| OPR.0.10.3.5 | slices/05-verdict | After TJ's Phase 3 answer, set version 0.10.3, write the CHANGELOG with every expected-vs-actual, add the README case-study entry and move v0.10.3 Planned to Built under TJ's citation rule, mark DISCREPANCIES, export the scrubbed design documents, run the suites, and hand back for the push only once TJ has approved ADR-0094. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
