---
id: OPR.0.10.4
mission: release-0.10.4
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope mission create)"
created: "2026-12-06"
intent: "eta v0.10.4: first a structure-identity gate that fails any undeclared X-H change in minima and TSs at every optimisation level (metal-heavy contacts recorded, never gated; breaking_bonds and allowed_h_moves in new plans), then CREST TS ensembles with an 8.7 kcal/mol pre-optimisation window for the shipped Ru, CPA and NHC cases, each gated value shown beside its shipped single-conformer value, in seven slices."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0003, ADR-0016, ADR-0025, ADR-0027, ADR-0035, ADR-0036, ADR-0042, ADR-0044, ADR-0047, ADR-0049, ADR-0050, ADR-0094]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.4 — Structure Identity Gate, then Conformer Ensembles

## Intent

eta v0.10.4 has two parts, in this order.

1. **A structure-identity gate.**
   - An undeclared X–H change in a minimum or a TS, at every optimisation level, fails with a named reason.
   - Metal–heavy contacts are recorded and shown, never gated.
   - `breaking_bonds` and `allowed_h_moves` reach new plans.
2. **Sampled conformer ensembles.**
   - CREST TS ensembles for the shipped Ru, CPA and NHC cases.
   - openconf minima where measurement showed that it works.
   - Each ensemble value is re-measured beside the shipped single-conformer value of v0.10.1–v0.10.3.

TJ's reasons, 12-05:
- ~21:15Z: "Many of the failed TSs were do to a hydrogen transfer … We need to ensure the chemical structure between the SI structures and the output structures are the same."
- ~21:05Z: "A missing conformer can make or break a energy berrier and/or selectivity".

The gate must exist first, because an ensemble multiplies the optimised structures and every one needs the same check.

**Base.**
- `main` = `origin/main` = tag `v0.10.3^{}` = `b438fcd`. Above the audited v0.10.3 release `c9ac49c` it adds only:
  - `b74bffb`, the HACF v0.6.11 install;
  - `b438fcd`, TJ's ADR-0094 approval (now CANON).
- Branch `feature/eta-rxncat-v0.10.4`. `src/`, `tests/` and `tests/e2e/data/cases/` are byte-identical to `c9ac49c` (`git diff --stat c9ac49c b438fcd`: empty).
- Every code fact here was re-derived by resolve at that tree (2026-12-06). `~` marks a line that may drift. A slice that finds one moved re-derives it and says so in its proof.
- The version files say 0.10.3; slice 07 bumps them.

**Inputs (sha256 checked by resolve before compile):**
- Draft_PRD rev 0 `cf192ccb…3d17` (architect, 2026-12-05);
- its README `60fdea2e…0554`;
- RedTeam_Report `705ce6ac…a6` (0C/2H/8M/5L/1I, RT-01…RT-16);
- resolve's Phase A report `d2131098…4da6` and its addendum `ef82c518…`.

The Draft and the red-team report are archived by this compile; NOTES.md names their paths and hashes. Resolve's measurement scratch is `<home>/.cache/eta-rxncat-tmp/v0104-resolve/` (§5 "Resolve measurements").

**Lore.** `hyper_lore.py list --json` (2026-12-06): 94 nodes, 50 CANON, 38 PROPOSED, 5 SUPERSEDED, 1 RETIRED.

Obeyed (CANON):

| ADR | What it holds |
|---|---|
| ADR-0003 | strict models |
| ADR-0016 | stage keys |
| ADR-0025 | two-pass ETKDGv3, own proper-rotation dedup, mirror degeneracy |
| ADR-0027 | record, gate and verdict slices; candidates-only commits |
| ADR-0035 | TS identity |
| ADR-0036 | one perceiver |
| ADR-0042 | ensemble members keep their seed's relative configuration (face) |
| ADR-0044 | TS ensemble dedup and Boltzmann sum |
| ADR-0047 | GFN2 gates |
| ADR-0049 | RunData v1 |
| ADR-0050 | TS seed fallback falls through only on an allow-list |
| **ADR-0094** | per-TS identity threshold and two-sided stop rule; **CANON since `b438fcd`** |

Context (PROPOSED, obeyed): ADR-0074 (topology audit), ADR-0078 (frozen atoms), ADR-0082 (openconf failure policy), ADR-0085 (`same_chemistry`), ADR-0087/0088 (CREST), ADR-0092 (seeds-only builds no table), ADR-0093 (node E).

**Registered by this compile (PROPOSED; TJ approves with `/hyper-lore-approve`; seats never approve):**

| Node | Decision | Amends | Approval row (the lead opens it) |
|---|---|---|---|
| **ADR-0095** (identity ADR) | structure identity gates X–H at every level; metal–heavy recorded | CANON ADR-0035 and ADR-0047; PROPOSED ADR-0074 and ADR-0085 | at slice 01's audit PASS |
| **ADR-0096** (dedup-fallback ADR) | heavy-only dedup fallback for an over-cap non-metal graph | CANON ADR-0044 | at slice 04's audit PASS |
| **ADR-0097** (pre-optimisation-window ADR) | TJ Q-I8 A: CREST `-ewin` 8.7 kcal/mol, CREST energies recorded as sampling-level provenance | PROPOSED ADR-0087's "never reported" | at slice 05's audit PASS |

- The identity ADR is ADR-0094's sibling. It quotes ADR-0094 item 4's CANON sentence verbatim (TJ's wording governs).
- **The v0.10.4 push waits on TJ's approval of all three.**

### TJ decisions (verbatim; binding). Cite by date and time, never by queue id.

| Id | When | Text (verbatim) | Effect here |
|---|---|---|---|
| H transfers | 12-05 ~21:15Z | "Many of the failed TSs were do to a hydrogen transfer. This is not part of the reaction. Some minima were also hydrogen transfers. We need to ensure the chemical structure between the SI structures and the output structures are the same." | Part 1 (R1–R9). |
| Q-S1 | 12-05 ~21:20Z | "It can be in V0.10.4 but it was also caught in minimum so not only transition states but minimum should be checked for this as well" | Minima **and** TSs, metal minima included. |
| Q-S2 | 12-05 ~21:20Z | "i: record, don't gate (Rec)" | Metal–heavy contacts are recorded and shown, never gated. |
| Q-S3 | 12-05 ~21:25Z | "This is a acidic proton transfer. It's kind of being stabilized by both the nitrogen and the oxygen. I don't think this transfer changes anything." | NHC TS5RR's H86 O69→N85 under UMA: v0.10.2 stands as shipped. |
| b1 | 12-05 ~21:05Z | "For more accurate delta and delta delta G energies we likely need more conformations." / "A missing conformer can make or break a energy berrier and/or selectivity" | Part 2 (R10–R20). |
| Q-I1 | 12-06 | "A" | `allowed_h_moves: [[H, X, Y]]` on a TS template, in **new plan files only** (RT-01). NHC declares `[86, 69, 85]` on both TSs. |
| Q-I2 | 12-06 | "A" | Ru + CPA + NHC ensembles, with the heavy-only dedup fallback (slice 04; amends ADR-0044). |
| Q-I3 | 12-06 | "B"; follow-up "A: keep B, measure first (Rec)" | ADR-0094's two-sided stop rule applies to **every searched member** at a gated level of a TS that sets a per-TS threshold (Ru), not to CPA/NHC at the global 0.50. Measured before compile: no break (§5). |
| Q-I4 | 12-06 | "A" | Keep the shipped verdicts. The verdict puts each ensemble value beside the single-conformer value. |
| Q-I5 | 12-06 | "A: record + show, no gate (Rec)" | Coverage records (R17). |
| Q-I6 | 12-06 | "A: ship the measurement (Rec)" | Ensemble rows are gated and shown. A failing ensemble row does not block the release; the release ships only if the single-conformer rows pass. The CHANGELOG and the tutorials state a failing ensemble verdict plainly. |
| Q-I7 | 12-06 | "A: one field, staged (Rec)" | One field, `breaking_bonds`, keyed in the `ts_opt` stage when non-empty. v0.10.4 reads it only in the identity exemption. ADR-0094 item 4 now reads (CANON): "for a TS that also sets its per-TS share and threshold". |
| Q-I8 | 12-06 ~03:25Z | "A: 8.7 kcal/mol (Rec)" | The pre-optimisation window, applied as CREST's `-ewin`, is **8.7 kcal/mol**: the largest measured GFN-FF→UMA re-ranking, 6.72, plus 2. CPA and NHC use it until their own gap is measured. A case whose measured gap exceeds 6.72 changes only on TJ's word. The 3.0 kcal/mol Boltzmann window stays. |
| Window rule | 12-06 ~02:50Z | "I would recommend a conservative window by increasing it by 1-2 kcal/mol above what is found. But it would be great if we can determine the window size by chemistry and level of theory difference. This would be something we do over time." | Basis, margin and result are recorded per case and level (R18). Deriving the window per chemistry and level gap is a roadmap item (R30). |
| Revisit | 12-06 ~03:30Z (relayed by the lead) | revisit the conformer window after research | A roadmap research item, "Revisit the pre-optimisation conformer window" (R30). 8.7 stands until then. |
| Q-I3-R | 12-08 15:06Z | "B: report with a note" | T14: Ru's measured Q-I3 break is reported with the table and a note; the Ru rows ship. |
| Q-L1 | 12-08 (relayed by the lead) | "c: purge history", then Plan B, delete and recreate the repository | NHC's SI and every geometry derived from it are purged from history. Slice 13 (T9–T13) makes the case run from outside the repo. |
| Open choices | 12-08 (relayed by the lead) | "I agree with all the recommendations on the open questions" | The graph is removed and rebuilt (T11); the v0.10.2 review bundle is purged, keeping `assets/` and its manifest; the new repository stays private until the checks pass; cited old shas stay and a map is added (T13); NHC is (i) (T16). |
| Memory | 12-08 15:50Z (relayed by the lead) | "Fix the over-budget memory declaration (v0104-s06-nhc-ens peaked at 15.1 GB against 7.9 GB declared) before rerunning that job." | T15. |
| ee-b | 12-09 ~02:00Z (relayed by the lead) | "(b) allow ee over ensembles" | T18: ee is scored over multi-member pathways, using the Boltzmann sum already shared with de and regio (slice 14, ADR-0100). |
| F8-A | 12-09 ~02:05Z (relayed by the lead) | "A: turn the existing check on" | T17: the absolute orientation check is declared in the CPA and NHC ensemble plans (slice 14). |
| ε | 12-09 ~02:15Z (via the advisor) | "A: absolute 0.5 Å³ (Rec)" | T17: the near-flat threshold, 0.5 Å³ at every orientation centre (slice 14 Mini-requirement 3; ADR-0100). |
| CPA TSs | 12-09 ~04:40Z (via the advisor) | "CPA TSs are all good." | TJ's structure review of every CPA start, mode and face sign found no scrambling: T19's hold is cleared for CPA. The recovered major members (slice 15) are added to his page before the push. |
| C | 12-09 ~04:41Z (via the advisor) | "C: fix now (~1 day)" | T20: an ensemble re-search follows the start's single negative mode (slice 15, ADR-0101). The lead and the advisor recommended D. TJ chose C knowing the push slips about a day and that v0.11.0 replaces the code. |
| Structures | 12-09 ~02:00Z (relayed by the lead) | "Show me the structures when they're ready so I can look at their vibrational modes and the faces that they are reacting on to determine if there's any scrambling of an antiomeric excess" | T19: TJ's review of every CPA and NHC TS member gates slice 06's PASS and the push. |

**Lead rulings (12-06; engineering, not TJ's):**
- Every Ru/CPA/NHC UMA ensemble job runs at `--ram-mb 7936`; the CPA reservation is re-set from slice 04's re-measure.
- CREST: timeout ≥ 3600 s, memory cap 256 MB.
- F-5: a chunked `min_rmsds` (slice 04).
- Frozen-drift ceiling 0.50 Å (slice 05).
- CPA minima are seeds-only.
- One CREST ensemble plan per case.
- RT-01…RT-16 and F-1…F-5 as resolve proposed.
- The CPA openconf-TS `ConformerInputError` (`ts_sampler._anchor`) is backlog, not this diff.

## 1. Introduction & Goals

v0.10.3 shipped the Ru case. TJ's Phase 3 found that several failed Ru structures, minima as well as TSs, had an unwanted hydrogen transfer, and that eta never compared its outputs with the SI structures' chemistry. He also asked for conformer ensembles. v0.10.4 does both, gate first.

### Goals (each gated in §8)

- **G1 Identity gate.**
  - Every optimised minimum and TS member, at every optimisation level, is compared with its SI structure's chemistry.
  - An undeclared X–H change fails with a named reason. Metal–heavy contacts are recorded and shown.
  - Declared forming and breaking bonds and declared allowed H moves are exempt.
- **G2 Shipped cases re-checked.**
  - The shipped seeds-only plans are re-run under the gate (slice 03).
  - Each shows exactly the expected change and no other.
- **G3 Ensembles.**
  - Ru, CPA and NHC run CREST TS ensembles at UMA, plus openconf minima where M-2 showed it works.
  - Every kept member passes the gate in-run and in an independent offline re-check.
  - Each gated value is shown beside its shipped single-conformer value.
- **G4 TJ's open questions answered.**
  - (i) How a single conformer can mislead (Q-I4).
  - (ii) Coverage as evidence (Q-I5).
  - (iii) The pre-optimisation window, its basis recorded (Q-I8).

## 2. Confidence Mandate

**Score: 9/10.** Every red-team finding has a ruling, all eight TJ rows are answered, and the risky unknowns were measured before compile (§5):
- CREST on all three cases' UMA saddles (M-1, M-6);
- openconf on every minimum (M-2) and as the TS sampler (M-3);
- eight UMA member searches from sampled Ru starts, with RSS (M-4);
- the dedup tables and the CPA pre-dedup cost (M-5, M-6);
- the GFN-FF→UMA level gap (M-7).

Part 1 reuses `same_chemistry` (ADR-0085), which already catches every named transfer. Part 2's open items are bounded, and each has a stop rule:
- run-time walls (projected from measured per-search walls);
- CPA's ensemble memory after chunking (slice 04 re-measures it);
- NHC's member searches (never run sampled; the TS seeds converged in v0.10.2).

## 3. Scope

### In scope

1. **Slice 01:** `identity_check`, wired into minima, TS seed vs SI, TS samples vs SI, re-optimising refine levels, and the CREST start check. Closed reason codes, records and the page panel.
2. **Slice 02:** `breaking_bonds` (Q-I7 A, keyed) and `allowed_h_moves` (Q-I1 A) on `TSTemplateBinding`, and `plan_bonds_differ` in `case check`. The NHC gate plan becomes NHC's tutorial plan, and `CasePlan.role` gains `superseded`, `gate_rerun` and `ensemble`.
3. **Slice 03:** the identity E2E. The shipped plans are re-run under the gate, and the candidates committed.
4. **Slice 04:** the heavy-only dedup fallback (Q-I2 A) and the chunked `min_rmsds` (F-5).
5. **Slice 05:**
   - the frozen-drift refusal;
   - CREST `-ewin` 8.7 with a `crest.impl` bump;
   - CREST energies kept;
   - window, re-ranking and coverage records;
   - one CREST ensemble plan per case, with mirrored comparison rows;
   - the case tooling.
6. **Slice 06:** the heavy ensemble E2E and the one Phase 3 batch.
7. **Slice 07:** the verdict.

### Out of scope (notes only)

- `perceive_bonds` and its cutoff. The metal bond rule is v0.10.5.
- Any signed-vector use of `breaking_bonds` (G-E, v0.10.7 per ADR-0094 item 4).
- GFN2-level ensembles (the GFN2 plans stay seeds-only and report-only).
- Charged species, new cases, any gate or Boltzmann window change, a coverage gate.
- Changing `tests/fixtures/v0.10.{1,2,3}/` or a shipped plan's bytes.
- The openconf TS sampler as a plan option for these cases (F-3).
- The CPA `ConformerInputError` in `ts_sampler._anchor` (lead backlog).

## 4. User Stories (Atomic)

- **US-001.** As TJ, when a minimum or a TS ends with a hydrogen on a different atom than in the SI structure, that structure fails with `identity_changed:<reason>` naming the moved H and both parents, and the page shows it.
- **US-002.** As TJ, when a ligand atom moves onto the metal, the page shows the contact with both distances, and nothing fails.
- **US-003.** As TJ, each gated quantity on the page shows three values side by side: the shipped single-conformer value, the v0.10.4 re-run value and the ensemble value, with the conformer count and whether the lowest member was the seed.
- **US-004.** As a case author, a TS template declares `breaking_bonds` and `allowed_h_moves` in a plan, and `case check` refuses a new plan whose bonds differ from the case's.
- **US-005.** As TJ, each ensemble records its pre-optimisation window (basis, margin and value) and, per member, how far it re-ranked between the sampling level and UMA.

## 5. Technical Specifications

### Finding dispositions (red team: 0C/2H/8M/5L/1I; lead 12-06: resolve's proposals accepted as written)

| Id | Ruling | Where |
|---|---|---|
| RT-01 (H) | `allowed_h_moves` only in **new** plan files, never in case.yaml. `plan_bonds_differ` does not compare it. NHC gains `plans/uma.gate.plan.yaml` (the shipped `uma.plan.yaml` plus the key on both TSs). | slice 02 |
| RT-02 (H) | Option (a): `CasePlan.role` gains `superseded`, `gate_rerun` and `ensemble`. The tutorial assertion and acceptance read `tutorial` plans and their rows only, and ensemble rows get their own acceptance block (Q-I6 A). The `CASE_DUMP_SHA256` moves are pre-ruled (R7, R24). | slices 02, 05 |
| RT-03 (M) | A failed search records `last_frame_identity: {reason, h_moved}` from its last stored frame, never gated. Slice 03 lists the expected verdict for every node, both Ru GFN2 TSs included. | slices 01, 03 |
| RT-04 (M) | Plan-time decision from M-2: CPA A-1/B-1 are seeds-only in the ensemble plan. A run-time sampler failure stays a node failure and is stop-and-report. | slice 05 |
| RT-05 (M) | Q-I7 A: one field `breaking_bonds`, keyed in `ts_opt` when non-empty (`orchestrator/ts.py` ~325), read only by the identity exemption. ADR-0094 item 4's CANON sentence is quoted in the identity ADR. | slices 01, 02 |
| RT-06 (M) | Every reader is in the touches (R2, R5). The old codes stay valid, and the new codes are added. | slices 01, 02 |
| RT-07 (M) | TS non-metal heavy bonds are gated against the SI graph, as an explicit clause of the identity ADR with its evidence (0 heavy differences on every shipped seed, all 850 Ru CREST starts and the 8 M-4 members). | slice 01 |
| RT-08 (M) | Three approval nodes and when their rows open: the lore table in the Intent. | lead |
| RT-09 (M) | Baseline = the shipped promoted value. The slice 03 re-run is a third column with its drift. A drift beyond the shipped tolerance is stop-and-report. | slices 03, 06, 07 |
| RT-10 (M) | Coverage counts identity exclusions by reason. The page flags a gated row whose ensemble kept ≤ 1 member or lost > half its searched members to identity. "A gated node with ≤ 1 kept member" is stop-and-report. | slices 05, 06 |
| RT-11 (L) | Done (M-4: no RSS creep over 3 searches). | — |
| RT-12 (L) | The NHC ensemble probes rotors outside the frozen core, not the proton site. | text |
| RT-13 (L) | A declared X–H pair (both exempt) still requires the H within the bound of at least one declared partner, else `h_not_single_parent`. **Amended by lead ruling 1 (12-06):** for a forming partner the bound is the forming-distance maximum the TS validator already applies to that TS (the template's `forming_window_angstrom` max when set, else the validator's window via `forming_window_for`); for any other declared partner it is the perceiver cutoff. The compiled wording (the perceiver cutoff for every partner) failed every forming H at a TS, e.g. the shipped Cu TS's H79–C81 at 1.667 Å vs the 1.52 Å C–H cutoff. | slice 01 |
| RT-14 (L) | Both NHC TSs declare `[86, 69, 85]`. The record notes TS5RR's SI 0.293 Å nearest-atom margin. | slice 02 |
| RT-15 (L) | The fallback only in `permutations_and_atoms` and the sampler table. The ADR states the heavy-only basis and keeps the > 0.05 kcal/mol merge flag. | slice 04 |
| RT-16 (I) | The automorphism count is recorded on the graph actually used. | slice 05 |
| F-1 | eta's frozen sets include the face closure. They are used everywhere (the table below). | all |
| F-3 | openconf's TS sampler gives no usable ensemble on these cases. CREST is the TS sampler for every case. | slice 05 |
| F-4 | Every CREST-started Ru saddle is +4.6–7.2 kcal/mol above the seed at UMA, so the Ru ensemble may be seed-dominated. That is a result, shown, never tuned. | slices 06, 07 |
| F-5 | CPA pre-dedup: 33 min, 10.1 GiB. Lead: chunked `min_rmsds` (slice 04). | slice 04 |
| NHC drift | 17 NHC CREST starts are placement artefacts (frozen drift 0.57–0.74 Å). Lead: `frozen_drift` ceiling **0.50 Å**. | slice 05 |

### Resolved trade-off log

| R | Decision | Basis |
|---|---|---|
| T1 | NHC's tutorial plan moves to `plans/uma.gate.plan.yaml`. The shipped `uma.plan.yaml` stays in case.yaml as role `superseded`, so the v0.10.2 records still tie to a plan in the tree, but no E2E runs it. | Under the gate, the shipped plan fails TS5RR (`h_count_differs`, Draft Checklist 2), so the NHC tutorial E2E would go red. RT-01 forbids editing the shipped plan. |
| T2 | NHC's comparison rows retarget from plan `uma` to `uma-gate`. The committed v0.10.2 `case_comparison.json` files are history and are not re-derived (no test re-derives them at `b438fcd`). | |
| T3 | The pre-optimisation window is CREST's `-ewin`, through `TSEnsembleOptions.crest_energy_window_kcal_mol` (keyed only when set; omitted means CREST's own 6.0, byte-identical). Every new ensemble plan sets 8.7. | TJ Q-I8 A. |
| T4 | CREST timeout and memory cap are run-time, unkeyed (`ETA_RXNCAT_CREST_TIMEOUT_S`, `ETA_RXNCAT_CREST_MEMORY_MAX_MB`, `crest_sampler.py` ~32-37; default 1800 s, no cap). The slice 06 job lines set 3600 and 256. | Lead 12-06; ADR-0016 (recorded, never keyed). |
| T5 | Q-I3 B is a **post-run check** in slice 06, read from the records ADR-0094 item 5 already writes. It is not a run-time stop: the run completes, and a break withholds the rows and is stop-and-report. | Red team on Q-I3: "the window is known only after every search". |
| T6 | `max_research` stays 10. Saturation is shown (Q-I5). | Distinct CREST starts measured: Ru 13 and 24, CPA 17. |
| T7 | The run records each CREST start's energy relative to its block's lowest (CREST's level). The re-ranking against the seed needs the seed's GFN-FF energy, which the run never computes. Slice 06 measures it offline by M-7's method (a constrained GFN-FF relaxation of the seed and of each searched start, compared with each member's UMA G) and commits it as a measurement file shown on the page. No xtb call is added to the run. | The 6.72 basis is seed-relative (M-7); a block-relative in-run number would not be comparable with it. |
| T8 | (Replan 12-08, slice 12.) A refined (single-point) CREST ensemble keeps `sampler_used: crest` without a CREST block. The export accepts that shape only at a plan refine level and stays fail-closed everywhere else. The run record does not change. Slice 06's Ru is re-exported from its kept record, not re-run. | The refine level ran no CREST, so a copied block would record a second search. Latent since v0.10.0 (`6688523`); first reached by slice 05's ensemble plans, the first CREST plans with a refine level. |
| T9 | (Replan 12-08, slice 13.) A case whose source does not allow redistribution is external-SI. A committed `si.sha256` lists its files. They are read only from `$ETA_RXNCAT_SI_DIR/<case>/<same relative path>`, sha-checked, through one resolver (`load_case` structures, `run_plan` `graph_path`/`seed_xyz`). Records keep case-relative paths. `case.yaml`, the plans and every dump and digest pin stay byte-identical. | TJ Q-L1 (purge) and choice 1a (12-08). The name follows `ETA_RXNCAT_XTB`/`_CREST` (ADR-0087). Mirroring the case layout leaves `graph_path` and the structure paths meaning the same thing, so no pin moves. |
| T10 | Slice 13 is built **after cutover**, on the rewritten branch. | The SI-absent gate is the tree's real state. The history map needs the cutover's own commit map. Nothing can re-add a purged blob. The cost, red NHC tests on the purged `main` in CI until v0.10.4 lands, is already accepted (purge REPORT §7). |
| T11 | `nhc.graph.yaml` is rebuilt by a CLI step (`tests/e2e/build_case_graph.py`) from a committed coordinate-free skeleton with explicit SI-row permutations. The step refuses unless the output equals the pre-purge sha256 `dbea2fd6…`. The four NHC plan digests are the hard gate. | Users need the graph before any NHC run or the tutorial. A fixture would write into the user's directory without being asked. An explicit permutation does not depend on RDKit's ordering. |
| T12 | `tests/e2e/si_to_xyz.py` reproduces the pinned xyz files from the publisher's SI PDF, by POLICY.md's transcription procedure (`pdftotext`, a user-installed subprocess, licence read first). It is separable: the lead may cut it. | The SI is a PDF. Pins alone let only a holder of TJ's files run NHC. |
| T13 | `docs/history-rewrite-2026-12-08.md` (TJ choice 4) is built in slice 13 from the cutover's commit map and a fresh citation scan. Cited old shas stay as they are. | TJ 12-08: "I agree with all the recommendations on the open questions". |
| T14 | TJ Q-I3-R, 12-08 15:06Z: "B: report with a note". Ru's measured Q-I3 break (6 excluded TS_cis UMA members, 0.334–0.338 > 0.32, one wrong-face saddle at ν ≈ −495 cm⁻¹ that the face check had already excluded) is reported with a note, and the Ru rows and candidates ship. For v0.10.4 only, this relaxes ADR-0094 item 2's "kept or not" wording on TJ's word; the ADR is not edited. Any other break is still stop-and-report. | Supersedes the lead's 14:12Z withhold ruling and amends T5. TJ replaces the rule in v0.11.0. |
| T15 | TJ 12-08 15:50Z: "Fix the over-budget memory declaration (v0104-s06-nhc-ens peaked at 15.1 GB against 7.9 GB declared) before rerunning that job." The line's tree peak sums per-process RSS. Two code causes inflate it: CREST's `preexec_fn` launch (a full fork of the run process) and the E2E's in-pytest UMA probe. Slice 13 removes both, and `--ram-mb` stays 7936. A tree peak over the declaration is now stop-and-report, and each job also records its cgroup `memory.peak`. | Overrides the lead's 11:50Z disclosure ruling. The measured 15,091 MB cannot be declared on this host (admission needs MemAvailable ≥ 18,432; it has been 10–12 GB). Evidence: slice 06's "Memory" item and resolve's fork probe. CREST is capped at 256 MB in its own scope, so capping its threads would not help. |
| T16 | NHC in v0.10.4 is (i). NHC runs stay local, reading the SI from outside the repo. Only numeric NHC files are committed, each fingerprint-scanned. The NHC review bundle stays local, for TJ's private page. The NHC identity record's local copy comes from the backup bundle. | TJ 12-08 (choice 5). Q-L2 B in effect. |
| T17 | (Replan 12-09, slice 14.) The CPA and NHC ensemble plans declare `orientation_centers`: CPA `[5, 10]`, NHC `[3, 71]` (the forming-bond ends). That turns on the existing per-member absolute check (`ts_ensemble.py` ~1133, `orientation_mismatch`). Only those two plan pins move, and no stage key changes. The check needs ≥ 3 seed neighbours per centre: CPA's centres have 4, because the forming bond is perceived at the SI seeds, so the lowest three form the frame. A near-flat volume, |V| < 0.5 Å³ (absolute, strict, at every centre; TJ ε, 12-09), gets an explicit, labelled outcome: `orientation_ambiguous` for a member, `seed:orientation_ambiguous` for the seed. Many members inside ε is reported as a finding, not tuned away. | TJ F8-A. Resolve's F8 reading (12-09, at `591cfb1`): the face check is reflection-invariant when both ends are defined (CPA's two SI seeds share face `(-1,)`); `orientation_centers` was empty and `expected_face` null in both plans; the identity gates are graph-only. CPA SI seed volumes: −2.35/−2.78 Å³ (major) and +2.29/+2.75 Å³ (minor). `_orientation_signs` has no dead-band today (`np.sign`, ~522-523). |
| T18 | (Replan 12-09, slice 14.) `kind="ee"` over a multi-member pathway is scored only when every scored pathway's chosen template declares orientation centres (`score_selectivity(..., orientation_checked=True)`, set by the scheduler). Otherwise it stays refused, with a message naming F8 and DV-08. Single-member ee is byte-identical, and no record field changes. | TJ ee-b, with F8-A as its cover. The no-centres refusal is resolve's ruling (the lead's lean): nothing else covers F8 there. The weighting is the existing `_pathway_free_energy_hartree`, so there is nothing ee-specific to reconcile. ADR-0100 (PROPOSED). |
| T19 | (Replan 12-09, slice 06.) CPA and NHC re-run from their cached stores after slice 14, at `--ram-mb 9216`. An engine call on a compute stage is stop-and-report. NHC's earlier single-member result is superseded. TJ's review of every CPA and NHC TS member (kept and excluded; modes, centre signs and |V|; NHC local only) gates slice 06's PASS and the push. If it finds scrambling the check missed, slice 14 is reworked first. | TJ Structures. |
| T20 | (Replan 12-09, slice 15.) On a TS re-search started from a converged seed's core, P-RFO's first step follows the start's single negative projected-Hessian mode (below −1.0e-3 Eh/Bohr², strict; exactly one) instead of the forming-only overlap pick. Zero or more than one fall back to that pick, failure included. The setting is opt-in (`TSEnsembleOptions.research_initial_mode`) and declared only in CPA's `uma.ens.plan.yaml`. It lives in a new module: `prfo.py` and its identity are untouched. It is keyed only into the re-search `ts_opt` key, so the seed, pre-relax, CREST and every other case's keys and pins are unchanged, except CPA's ensemble plan pin. Each search, member and exclusion records the pick and the overlap the old pick would have had. A2 and the orientation check still judge every result. Interim: v0.11.0's all-bonds TS rule replaces it. | TJ C, with the hold cleared by TJ's "CPA TSs" verdict. The architect's diagnosis (12-09): all 10 major re-searches start on the synchronous UMA seed core (C5–C10 1.725, C0–C1 1.728 Å), so the forming-only pick is 0.568 < 0.60 for each, while the seed Hessian has one negative eigenvalue (−0.0185; next +2.6e-5). Minor's crest:7 (86 %) flips the ensemble ee, so major must be searchable on equal terms. ADR-0101 (PROPOSED). |

### Requirements

**Slice 01 — identity rule, wiring and records (src, no engine).**

- **R1 `identity_check`.** One pure function in `orchestrator/topology_audit.py`, built on `same_chemistry`.
  - **Contract:** `identity_check(symbols, reference, found, *, forming, breaking, allowed_h_moves, protected) -> IdentityVerdict(passed, reason, h_moved, metal_contacts_formed, metal_contacts_lost, h_move)`.
  - **Steps, all of them:**
    1. The reference is always the **SI graph**: the SMILES graph for a SMILES minimum, the perceived graph for a `perceived_graph` minimum, and `perceive_bonds(template start)` for a TS. It is never the seed's end point. The seed end graph stays the reference for face, orientation and dedup.
    2. Forming and breaking pairs are removed from both graphs.
    3. Metal–heavy pairs (the `contains_metal` set) are removed from both graphs and listed with both distances. **Metal–H pairs are never exempt.**
    4. A non-metal heavy difference fails `heavy_bonds_differ`. The exception is a minimum under `topology_policy: report`, where it is recorded only. **TSs are always gated (RT-07).**
    5. `same_chemistry` on what remains: `exact` and `h_relabel` pass. `h_count_differs`, `h_not_single_parent` and `protected_h_moved` **fail whatever `topology_policy` says**.
    6. An H in a declared X–H forming or breaking pair is left out of the single-parent check and the H counts. It must still lie within the bound of at least one declared partner, else `h_not_single_parent` (RT-13, amended by lead ruling 1, 12-06). For a forming partner the bound is the TS validator's forming-distance maximum for that TS (the template's `forming_window_angstrom` max when set, else `forming_window_for`); for any other declared partner it is the perceiver cutoff. Code: `identity_check(..., forming_max=)` and `forming_distance_bounds` in `orchestrator/topology_audit.py`.
    7. Each declared `[H, X, Y]` (X, Y ∈ {N, O, S}, all three declared active atoms): H on X or Y counts as one state. H is relabelled to its reference parent, and the record names where it ended (`h_move`).
- **R2 Wiring.** Every comparison below uses `identity_check`:

  | Comparison | v0.10.4 behaviour |
  |---|---|
  | Minimum member, after optimise and after each push, every level | X–H **always** gates. The metal record-only branch (`orchestrator/species.py` ~594) narrows to metal–heavy only. |
  | TS seed vs SI, every opt level, on the **main** path | Today the check runs only under `seed_checks` (`ts_ensemble.py` ~700-706). A failure stops the seed as `seed:identity_changed:<reason>`. |
  | TS samples vs SI (pre-relax and final; `ts_ensemble.py` ~911-926) | The code becomes `identity_changed:<reason>`. |
  | CREST start check (`_crest_start_check`, `ts_ensemble.py` ~787) | vs SI, with metal–heavy exempt. |
  | Re-optimising refine levels (`orchestrator/refine.py` ~666-704) | The row is withheld with `identity_changed:<reason>`. Refine levels stay report-only (ADR-0047). A `single_point` refine inherits its member's verdict. |

  `ts_fallback.py` keeps `seed_checks=True` for its other checks.
- **R3 Codes (RT-06).**
  - Add `identity_changed:(h_count_differs|h_not_single_parent|protected_h_moved|heavy_bonds_differ)` and `seed:identity_changed:…`.
  - Keep every old code valid: `connectivity_changed`, `bond_changed:*`, `seed:bond_changed:ts`. This covers `_EXCLUSION_REASON` (`core/selectivity_models.py` ~39-44), `CrestStartRefusal` (`conformers/ts_sampler.py` ~134), `SeedCheckDetail` (`core/enumeration_models.py`) and `review/schema/run_data.v1.schema.json`.
- **R4 Records.** All omitted while empty, so every committed record re-dumps byte-equal.
  - `SpeciesAudit`, `TSSampleAudit` and the seed identity gain `identity_reason`, `h_moved: [[H, ref_parent, found_parent]]`, `metal_contacts_formed` / `metal_contacts_lost: [[i, j, d_ref_A, d_found_A]]` and `h_move`.
  - A failed search records `last_frame_identity: {reason, h_moved}` from its last stored frame (`orchestrator/ts.py` ~346-348; RT-03).
  - A new summary table `identity.csv` (`node_id, level_id, member_index, role, verdict, reason, h_moved, metal_contacts`) is written only when non-empty (the ADR-0093 pattern).
  - The RunData/page panel shows metal contacts and moved H per structure.
- **R5 Readers (grep at `b438fcd`).**
  - src: `orchestrator/{topology_audit,species,ts_ensemble,ts_fallback,refine,scheduler,reporting,ts}.py`, `core/{run_plan_models,selectivity_models,enumeration_models}.py`, `conformers/ts_sampler.py`, `review/{export,run_data,bundle}.py`, `review/schema/run_data.v1.schema.json`, `review/assets/eta-view.js`.
  - Tests asserting the old codes or the audit fields: 21 files (slice 01 SPEC lists them). Each assertion whose meaning changes is pre-ruled there.
- **R6 Lore.** The identity ADR (registered at compile). It amends ADR-0035/0047/0074/0085 and narrows v0.10.0 M-3.

**Slice 02 — plan fields, case check, NHC gate plan, case roles (src + data, no engine).**

- **R7 Plan fields.** On `TSTemplateBinding` (`core/run_plan_models.py` ~166-215), omitted at empty so every existing `plan_sha256` is unchanged:
  - `breaking_bonds: list[pair]`, validated like `forming_bonds` (sorted, in range, disjoint from forming) and keyed in `ts_opt` when non-empty (beside `opt.forming_bonds`, `orchestrator/ts.py` ~325);
  - `allowed_h_moves: list[[H, X, Y]]`, validated per R1 step 7.

  Both reach `TSSeedSpec` / `TSSpec` and the identity check.
- **R8 `plan_bonds_differ:<structure>`** in `casestudy/check.py`.
  - A TS's `forming_bonds` and `breaking_bonds` in case.yaml must equal its template's in every plan of the case that declares `breaking_bonds`, and in every **new** plan.
  - The shipped seeds-only plans are exempt. CPA's breaking-bond mismatch (case `[[0, 1]]`, plans none) becomes a DISCREPANCIES row, and SOURCES names the exemption.
- **R9 NHC gate plan.**
  - `tests/e2e/data/cases/nhc-michael-wang2020/plans/uma.gate.plan.yaml` = the shipped `uma.plan.yaml` + `allowed_h_moves: [[86, 69, 85]]` on TS5RR and TS5SS. It is pinned in a new `PLAN_SHA256_V0104` (`tests/unit/test_dump_stability.py`).
  - `CasePlan.role` gains `superseded`, `gate_rerun` and `ensemble`. NHC lists `uma-gate` (role `tutorial`), retargets its rows, and keeps `uma` as `superseded` (T1, T2).
  - `acceptance_record_case.py` and `test_case_studies.py` read the tutorial plan and its rows only. The "two plans of the case use the engine uma" check ignores `superseded` and `ensemble`.
  - **Pre-ruled pin move:** `CASE_DUMP_SHA256["nhc-michael-wang2020"]`, with the old value kept in the docstring.
  - The NHC tutorial and SOURCES name the new plan and why (TJ Q-S3, Q-I1).

**Slice 03 — identity E2E (heavy).**

- **R10 Re-runs.** Expected per node, with anything else stop-and-report:

  | Plan | Expected |
  |---|---|
  | CPA `uma.plan.yaml` | Values equal the shipped ones to the shipped tolerance. No identity failure. |
  | Ru `uma.plan.yaml` | Values equal the shipped ones. TS_cis records `metal_contacts_formed` Ru0–N25/C33/C40. |
  | Ru `gfn2.plan.yaml` | int4atrans excluded `identity_changed:h_count_differs` (N75–H79 → Ru0). TS_cis and TS_trans as shipped (`seed:ts_search_failed:mode_lost` / `max_steps`), each with its `last_frame_identity` stated plainly ("no H moved", or the moved H). |
  | NHC `uma.gate.plan.yaml` (tutorial) | TS5RR passes with `h_move` H86 O69→N85; TS5SS passes. K1 equals the shipped +3.48 to tolerance. |
  | NHC shipped `uma.plan.yaml` (evidence only; `eta-rxncat run` + `case compare`, no harness) | TS5RR `seed:identity_changed:h_count_differs`, K1 `missing`. This is the demonstration of T1. |

- **R11 Candidates.** Candidates go to `tests/candidate_outputs/v0.10.4/<case>.<engine>[.gate]/` in a candidates-only commit (ADR-0027). They join slice 06's Phase 3 batch.

**Slice 04 — dedup fallback and chunked RMSD (src, CPU).**

- **R12 Fallback.** In `conformers/_rmsd.permutations_and_atoms` and the sampler's table (`ts_sampler.py` ~683): a non-metal graph whose H-included count exceeds `max_automorphisms` uses the heavy-only path, recorded as `dedup_atoms: heavy_only_fallback`.
  - Any graph under the cap is unchanged.
  - NHC TS: 1,990,656 → 192 through the real path.
  - Lore: the dedup-fallback ADR (registered at compile).
- **R13 Chunked `min_rmsds`** (`conformers/_rmsd.py` ~134). The permutation axis is processed in chunks with bounded memory per call.
  - **Results must be byte-identical to today's**, tested on a fixed CPA and Ru set.
  - A memory-bound test is required.
  - Re-measure the CPA pre-dedup over resolve's M-6 block through the host line. Slice 06's CPA reservation = max(7936, that peak + 1 GiB).

**Slice 05 — ensemble options, records, plans and case tooling (src + data, no engine).**

- **R14 Frozen drift.**
  - A CREST start whose frozen-set drift exceeds **0.50 Å** is refused as `frozen_drift`. The check runs before the bond check, so the reason is honest.
  - Every start's drift is recorded, and the page shows it.
  - **Basis (measured):**

    | Starts | Frozen-set drift (Å) |
    |---|---|
    | Ru | max 0.294 (TS_cis) and 0.246 (TS_trans) |
    | CPA, 95 | max 0.121 |
    | NHC passing today, 148 | top 0.305–0.346, then 0.429, then 0.595 |
    | NHC refused today, 17 | 0.570–0.739 |

  - 0.50 sits in the gap 0.429–0.570, 0.21 Å above Ru's maximum. It also refuses the one 0.595 start that passes today: the same placement artefact (C2–H4 and C71–C74 broken by `place_and_reset`).
  - The frozen set does not gain H atoms.
- **R15 CREST window (T3).**
  - `TSEnsembleOptions.crest_energy_window_kcal_mol: float | None = None`, passed as `-ewin` and keyed only when set.
  - `CREST_IMPL` 1 → 2 (`conformers/crest_sampler.py` ~40), so cached blocks re-run.
  - `test_crest_cache.py`'s pinned `crest.impl` moves with it (pre-ruled).
- **R16 CREST energies kept.** `CrestOutput.energies_hartree` reaches each CREST sample (no `None` at `ts_sampler.py` ~679) as a sampling-level energy relative to the block's lowest, in kcal/mol, recorded on the sample.
  - It is never weighted, windowed by eta or thermo-used. ADR-0087 keeps everything but "never reported"; the pre-optimisation-window ADR amends that.
- **R17 Coverage records (Q-I5 A)** per node and level, additive and omitted at defaults:
  - `sampler_used`, pool size, CREST conformers, `frozen_drift` / identity / clash exclusions by reason;
  - eta-distinct starts, starts searched, `max_research_reached`;
  - members kept and in the window, `lowest_is_seed_bool`;
  - the automorphism count and the dedup basis on the graph used (RT-16).
- **R18 Window and re-ranking records (Q-I8).**
  - Per case and level: `pre_opt_window_basis_kcal_mol` (6.72), `pre_opt_window_margin_kcal_mol` (2), `pre_opt_window_kcal_mol` (8.7), the sampling level (`gfnff`) and the gated level (`uma`).
  - Per searched member: its sampling-level energy relative to its CREST block (in-run, R16).
  - Its re-ranking, (gated G − seed G) − (sampling E − seed sampling E), is measured offline in slice 06 (T7).
  - Both are shown on the page.
  - A case whose measured gap exceeds 6.72 is stop-and-report, and its window changes only on TJ's word.
- **R19 Ensemble plans**, one per case, `plans/uma.ens.plan.yaml`. Each is the case's tutorial plan (for NHC, the gate plan with `allowed_h_moves`) with:
  - `ensemble_options`: `sampler: crest`, `crest_method: gfnff`, `crest_energy_window_kcal_mol: 8.7`, `max_research: 10`, `seeds_only_bool: false`, windows and dedup at their defaults;
  - `breaking_bonds` declared to match case.yaml (CPA `[[0, 1]]`);
  - the species conformer options per the table below.

  | Case | Minima | TSs |
  |---|---|---|
  | Ru | int4atrans openconf (M-2: 8 sampled, all exact) | TS_cis, TS_trans CREST |
  | CPA | A-1, B-1 **seeds-only** (M-2: openconf overlaps the fragments; RT-04) | TS-1-major, TS-1-minor CREST |
  | NHC | M4, R2 openconf (M-2: all exact) | TS5RR, TS5SS CREST, `allowed_h_moves` `[86, 69, 85]` |

  Each plan file gets a `PLAN_SHA256_V0104` entry.
- **R20 Mirrored rows** (role `ensemble`): Ru K1e, K2e, K5e (K3e/K4e/K6e reported); CPA K1e, K2e; NHC K1e.
  - Each copies its row's literature value, gate kind and window **exactly**, enforced by a `case check` finding, `mirrored_gate_differs:<row>`.
  - Ensemble rows have their own acceptance block (Q-I6 A: recorded pass/fail, never red for a fail; red only for `missing`).
- **R21 Pre-ruled pin moves.**
  - `CASE_DUMP_SHA256` for Ru, CPA and NHC (NHC's second move after slice 02).
  - `test_node_energy_compare.py`'s CPA re-derive compares the shipped rows only (a filter by plan role).
  - The `test_cpa_case`, `test_nhc_case` and `test_ru_case` assertions on plan and row lists.
- **R22 Docs.** Tutorial sections per case with sampler, counts, window, coverage and a side-by-side table with blanks for slice 06. SOURCES and tutorials re-cite the README's existing, verified entries: CREST (Pracht et al., *J. Chem. Phys.* 2024, 160, 114110, `10.1063/5.0197592`), GFN-FF (Spicher & Grimme, *Angew. Chem. Int. Ed.* 2020, `10.1002/anie.202004239`) and openconf as already cited. No new paper.

**Slice 06 — heavy ensemble E2E and Phase 3.**

- **R23 Runs** (SR-2): one job per case, `--ram-mb 7936` (CPA: per R13), with `ETA_RXNCAT_CREST_TIMEOUT_S=3600` and `ETA_RXNCAT_CREST_MEMORY_MAX_MB=256`. Timeout = 2 × projection.

  | Case | Projection (measured per-search walls) | Timeout |
  |---|---|---|
  | Ru | CREST ≈ 2 × 1000 s + 20 searches × ~170 s (66–530 measured) + int4atrans 9 opt + Hessian ≈ 1600 s + the seed plan 768 s ≈ 7,800 s | ≈ 15,600 s |
  | NHC | CREST 2 × 750 s + 20 × ~360 s + minima (11 + 7) × ~120 s + 1,031 s ≈ 11,900 s | ≈ 23,800 s |
  | CPA | CREST 2 × 400 s + pre-dedup 2 × (R13's re-measured wall) + 20 × ~180 s + 498 s | 2 × that |

  The builder recomputes each projection from the slice 04/05 measurements and writes it in the proof. CPU CREST runs inside the UMA job.
- **R24 Checks.**
  - **Read the start → end record before the junit:** every kept member's identity, face, forming distance, overlaps, re-ranking and G.
  - **Independent offline identity re-check** of every kept member's final geometry (store and bundle). Expect 0 failures; a failure is stop-and-report.
  - **Q-I3 B** on Ru TS_cis and TS_trans: every searched member's reaction overlap ≥ 0.40 and non-reaction ≤ 0.32. A break withholds the rows and is stop-and-report, with numbers (T5).
- **R25 Stop-and-report** (lesson d; never re-tune, never re-run for a better number):
  - an ensemble row fails where its single-conformer row passed;
  - a gated value moves by more than its margin (CPA 1.5; sign rows: a flip);
  - a kept member fails the re-check;
  - a Q-I3 break;
  - a gated node with ≤ 1 kept member (RT-10);
  - a measured case gap > 6.72 kcal/mol (Q-I8);
  - a sampler failure on a metal;
  - a timeout, cap kill or OOM.

  Each goes to the lead with the numbers.
- **R26 Phase 3 batch** (one per version; structures on a page first; the advisor builds the page from this slice's body):
  - slice 03's identity panel;
  - per gated row, the shipped, re-run and ensemble values;
  - each gated TS's member list (ν, overlap vs threshold, metal contacts, `h_move`, re-ranking) with confirm/reject (Q-C8);
  - coverage flags and the window records;
  - promotion A/B/C.

**Slice 07 — verdict.**

- **R27** CHANGELOG `[0.10.4]`; version files to 0.10.4.
- **R28** README status and the README Roadmap. Planned → Built keeps its citations. `docs/ROADMAP.md` is untracked at `b438fcd` (a skeleton, never committed). It is written or staged only on the lead's ruling.
- **R29** Tutorials per Q-I4 A: the ensemble value beside each gated single-conformer value, a sentence on what moved, and any failing ensemble verdict stated plainly (Q-I6 A).
- **R30 Roadmap items, no new citation:**
  - "derive the pre-optimisation window per chemistry and level gap" beside v0.11.0's TS validation;
  - **"Revisit the pre-optimisation conformer window"**, a research item (TJ 12-06 ~03:30Z). Input: the per-case re-ranking, gap and window that v0.10.4 onward records. Output: a review page for TJ. 8.7 stands until then; no change without TJ's word.
- **R31** DISCREPANCIES (the CPA plan-bonds exemption, F-4, and the slice 06 findings); the proof; `test_dump_stability` COUNTS after the promotion.

### Frozen sets (F-1; eta's real `BoundTSTemplate.frozen_indices` = core + face closure + selectivity)

| Case | TS | Frozen indices (0-based) |
|---|---|---|
| Ru | TS_cis, TS_trans | `[0, 1, 2, 94, 95]` |
| NHC | TS5RR, TS5SS | `[2, 3, 5, 69, 70, 71, 73, 85, 86]` |
| CPA | TS-1-major, TS-1-minor | `[0, 1, 2, 5, 7, 10, 11, 13, 14, 31]` |

### Resolve measurements (2026-12-06, at `c9ac49c`; scratch `<home>/.cache/eta-rxncat-tmp/v0104-resolve/`)

- Every heavy job ran through the host line with the in-slot hostcheck `ok` (cooperating_pids excluded).
- Every job exited 0. No exit 75 or 3 occurred.
- Two jobs exceeded their own `--ram-mb` without a cap or OOM: M-5 (5,868 MiB of 4096) and M-6c (10,351 MiB of 7936). Both are disclosed, and both led to F-5.

| Id | Job (`--rig eta-rxncat-hacf`) | Result |
|---|---|---|
| M-1 | `v0104-m1-crest-ru` (4096); rerun `v0104-m1r-crest-TS_cis` (4096, cap 10800 s) | CREST 3.0.2 GFN-FF, 8 threads, MemoryMax 3072M. **TS_trans:** 947.5 s, 483 conformers, all exact vs SI, 13 distinct starts, drift ≤ 0.246 Å. **TS_cis:** timed out at 1500 s, then on the rerun 988.1 s, 367 conformers, all exact vs SI, 8 refused by today's seed-graph check (metal contacts), 24 distinct starts, drift ≤ 0.294 Å. CREST peak ~171 MiB. |
| M-2 | `v0104-m2-openconf` (4096) | openconf on minima. Ru int4atrans: 8, exact. NHC M4: 24, exact. NHC R2: 12, exact. **CPA A-1: 18 and B-1: 13, all `heavy_bonds_differ`** (fragments overlapped; centroid 0–4.4 Å vs seed 5.4/6.1). CPA A-1 peak 5,285 MiB. |
| M-3 | `v0104-m3-tsopenconf` (4096) | openconf TS sampler. Ru: 1 start per TS. NHC: `DedupCappedError`. CPA: `ConformerInputError` in the ETKDG fallback. |
| M-4 | `v0104-m4-uma-ru` + 3 × `v0104-m4x-*` (7168) | 8 UMA member searches from sampled Ru starts. All gates pass and all are exact vs SI with the seed's face. Reaction overlap: TS_cis 0.519–0.522, TS_trans 0.421–0.445. Non-reaction max 0.289. ΔG vs the shipped seed: CREST +4.57 to +7.21, openconf −0.00/+0.72. Wall 66–530 s per search. Job peak **6,798 MiB**. VmRSS 2.6–3.0 GB after each search (no creep). |
| M-5 | `v0104-m5-dedup` (4096) | CPA TS table 65,536 × 123, 0.54 s, 1.87 s per comparison. NHC TS H-included capped, heavy-only 192. Ru heavy-only TS_cis SI 32 / seed 8. |
| M-6 | `v0104-m6-crest-cpa`, `v0104-m6-crest-nhc` (4096); `v0104-m6-prededup-cpa` (7936) | CREST CPA TS-1-major: 396.6 s, 95 conformers, all exact, drift ≤ 0.121 Å. NHC TS5RR: 749.1 s, 165 conformers, 148 pass (`h_count_differs` vs SI = the known SI/seed proton site), 17 refused (placement artefacts, drift 0.57–0.74 Å). CPA pre-dedup over 95: **1,987 s, 10,351 MiB**, 17 distinct starts. |
| M-7 | `v0104-m7-gfnff` (4096, MemoryMax 3G) | GFN-FF (xtb 6.8.0) relative energies of the M-4 starts, frozen set held, vs their UMA G. **Largest re-ranking 6.72 kcal/mol** (TS_cis crest:0: −1.90 at GFN-FF → +4.82 at UMA). The TS_cis seed sits +2.06 above the GFN-FF minimum yet is the UMA minimum. CPA/NHC CREST blocks span 0–5.9 kcal/mol at GFN-FF (CREST's 6.0 cut). |

### Blast radius (measured, `hyper_ledger.py impact --files`, `b438fcd`)

- **Nodes touched:**
  - `eta_rxncat_topology_audit`, `eta_rxncat_species_runner` (`species.py`, `ts.py`);
  - `eta_rxncat_selectivity` (`ts_ensemble.py`, `ts_fallback.py`);
  - `eta_rxncat_scheduler` (`refine.py`, `scheduler.py`, `run_plan.py`);
  - `eta_rxncat_reporting`, `eta_rxncat_core`, `eta_rxncat_casestudy`, `eta_rxncat_review`;
  - `eta_rxncat_conformers` (`_rmsd.py`, `ts_sampler.py`), `eta_rxncat_crest_sampler`.
- **Blast radius:** those, plus `cli`, `energetic_span`, `engines`, `enumerator`, `integration`, `mapping`, `openconf_sampler`, `optimize`, `store` and `thermo`. Unmapped: none.

### Execution checklist (one slice at a time, each audited)

compile → 01 → audit (identity ADR row) → 02 → audit → 03 → audit → 04 → audit (dedup ADR row) → 05 → audit (window ADR row) → 06 → audit → TJ Phase 3 + the three approvals → 07 → audit → push (by the person's go).

**Amended 12-08 (replan, NHC purge):** … → 12 → audit → **cutover** (the lead: the working repo moves to the rewritten history, and the purged files move to the SI directory) → **13** → audit → 06 (resumes) → audit → TJ Phase 3 + the three approvals (the new SI-outside-the-repo ADR is also PROPOSED; whether the push waits on it is the lead's call) → 07 → audit → push. The push carries numeric NHC files only, and all three identity records still exist (T16).

**Amended 12-09 (replan, ee over ensembles):** … → 13 → audit → **14** (ε = 0.5 Å³ set by TJ 12-09; slice 14 amended) → audit → 06 (resumes: CPA and NHC from the cache) → audit → TJ Phase 3 and TJ's structure review (T19) → 07 → audit → push. **The push gate gains:** TJ's approval of ADR-0100 (slice 14), and TJ's structure verdict on the CPA and NHC members.

**Amended 12-09 (replan, TJ C):** … → 14 → audit → **15** (single negative mode on ensemble re-searches, CPA only) → audit → 06 (resumes: CPA reruns only its re-search stages, both pathways; NHC's rerun stands) → audit → TJ Phase 3 (CPA's structure hold is cleared by TJ 12-09 ~04:40Z; the advisor adds the recovered major members to his page) → 07 → audit → push. **The push gate gains:** TJ's approval of ADR-0101 (slice 15), alongside ADR-0100.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.**
  - `python3 tools/publish_scrub.py` exits 0 before each commit. No baseline raise without a lead ruling.
  - Proofs use `<home>`, `<seat>`, `<queue-item>` and `<planning>`. No queue ids, seat addresses or home paths in tracked files or commits.
  - No PDF, SI file name, SI prose, figure or download stamp. A quote is the one printed line.
- **SR-2 Heavy runs** (slices 03 and 06, and audit re-runs only).
  - The line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`, with the host check first and blocking in the slot. It reads `job status --json` and excludes `cooperating_pids`.
  - **Reservations:**

    | Kind | `--ram-mb` | Notes |
    |---|---|---|
    | UMA, single conformer | max(7168, measured peak + 1 GiB) | |
    | UMA ensemble | **7936** (CPA per R13) | |
    | GFN2 | 4096 | `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` |
    | CPU suites | 4096 | |

  - **No `--gpu`.** `--wait-s` ≤ 3600.
  - **Exit 75 or 3 means re-submit, never a verdict.** A chain re-submits on 3 too and wakes the lead.
  - A timeout, cap kill or OOM is stop-and-report. Never retry larger; never lower a floor.
  - Environment: `TMPDIR` on disk, `PYTHONFAULTHANDLER=1` for UMA, `ETA_RXNCAT_XTB` set (else the xtb E2E silently skips), `-m e2e` in every E2E pytest command, `uv run --no-sync` in the main checkout.
  - Record each `job run` line, its exit, its wall and its peak RSS. A background run ends with a wake to the lead.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha. Candidates are committed alone; only TJ promotes; the operator copies, and the lead blob-checks and commits.
- **SR-4 Lessons.**
  - Unit-suffixed keys, order-free lists, measured tolerances, doc claims derived from records.
  - SI 0-based indices everywhere.
  - Every new field is omitted at its default. Count the byte pins and the fresh-run snapshot tests before building: `test_dump_stability` (74/27/82/24), `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan`, and the `assert_json_close` users (`tests/json_close.py`, `tests/unit/orchestrator/{test_no_embedding_plan,test_plan_compat_v090}.py`, `tests/unit/thermo/test_ts.py`, `tests/unit/utils/test_json_close.py`).
  - A pin not pre-ruled in the slice SPEC that moves is a stop, not a re-pin. A new plan file is pinned.
  - Read the start → end record before the junit. A promotion's counts go in the verdict's touches.
- **SR-5 Process.**
  - `hyper_codegraph.py index` first; the updater once after the commit. Never edit `architecture.yml` by hand, and never list it in `hacf_touches`.
  - ruff format oracle with `--extend-exclude spec/archive --extend-exclude spec/process`.
  - Edits via Write/Edit; plain literal `rm -f`; stage named files only (never `tests/test_hacf_readme.py` or `docs/ROADMAP.md` unless the slice names it).
  - No push, tag or promote. Never touch older missions or `PRDs/`. No new dependency.
  - Commits under this machine's git identity, ending with exactly the two footer lines (`Agentic-Assistant`, `Agentic-Framework` from `.agents/hacf-manifest.json`). No co-author trailer. Never `--no-verify` or `--amend`.
- **SR-6 Citations.** Every ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012. Every paper relied on is in README References and re-cited in the tutorials. Verified DOIs only. `test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMAP.
- **SR-8 Never re-run.** A run without a value because of a bug may re-run after the fix, under the same stop rules; never for a better chemistry result.

### Contracts

**New:**

| Contract | Slice |
|---|---|
| `identity_check` and `IdentityVerdict` | 01 |
| the identity record fields and `identity.csv`; `last_frame_identity` | 01 |
| `TSTemplateBinding.breaking_bonds` (keyed when non-empty) and `.allowed_h_moves` | 02 |
| `CasePlan.role` `superseded`, `gate_rerun` and `ensemble`; `plan_bonds_differ` | 02 |
| `dedup_atoms`; the chunked `min_rmsds` (same results) | 04 |
| `frozen_drift`; `TSEnsembleOptions.crest_energy_window_kcal_mol`; `CREST_IMPL` 2; sampling-level energies; coverage, window and re-ranking records; `mirrored_gate_differs` | 05 |

All are additive and dropped at their defaults.

**Reused:** RunData v1 (the schema is extended additively), `case_comparison.json` schema 1, `case_ts_review.py`, the `sh eta-run` fence.

### Dependencies

- Runtime unchanged. Engines: `uma_direct` uma-s-1p2p1 and `xtb_subprocess` GFN2 + ALPB.
- CREST 3.0.2 (user-downloaded, `ETA_RXNCAT_CREST`; ADR-0087).
- Inputs: `b438fcd`; resolve's measurement records.

## 6. Negative Constraints

- Never gate a metal–heavy contact. Never exempt a metal–H pair.
- Never use the seed's end point as the identity reference.
- Never change `perceive_bonds`, a gate or Boltzmann window, ADR-0094's threshold, or the 8.7 window (TJ's word only).
- Never change a shipped fixture or a shipped plan's bytes. Never put `allowed_h_moves` in case.yaml.
- Never weight, window or thermo-use a CREST or openconf energy in eta. CREST's `-ewin` is CREST's own cut.
- Never let a sampled member into the Boltzmann sum without passing the identity rule.
- Never silently fall back from a failed metal sampler.
- Never tune or re-run for a better number. Never promote.
- No `--gpu`, no syncing `uv run`, never `--wait-s` above 3600.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| A new record field breaks a byte pin | SR-4 counts before the build; pre-ruled moves only. |
| A TS_trans member falls below 0.40 (measured margin 0.021) | Q-I3 B post-run check; stop-and-report with numbers (T5); never re-tuned. |
| Ru ensemble is seed-dominated (F-4) | A result, shown (`lowest_is_seed_bool`); the tutorials say so. |
| CPA pre-dedup time grows with the 8.7 window | Chunking bounds memory. Time is recorded; the timeout is 2 × projection. |
| NHC member searches unmeasured | The projection uses the draft's ~6 min; a timeout is stop-and-report. |
| CREST variance (one Ru timeout at 1500 s) | Timeout 3600 s; a CREST timeout is a recorded node outcome. |
| Three approvals gate the push | Rows open at each slice's PASS, in parallel with the later slices. |

## 8. Success Metrics

| Goal | Evidence |
|---|---|
| G1 | Unit tests for every reason and exemption; each guard mutated; `test_dump_stability` byte-equal; slice 03's Ru GFN2 exclusion and NHC TS5RR outcome. |
| G2 | Slice 03's re-run values equal the shipped ones except the named rows; the auditor reproduces them. |
| G3 | Ensemble rows for Ru, CPA and NHC; 0 kept members fail the offline re-check; the Q-I3 check passes or is reported; the side-by-side table on the Phase 3 page; TJ's verdicts. |
| G4 | Q-I4/Q-I5/Q-I8 applied: tutorials, coverage records, window records, roadmap items. |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.4.1 | slices/01-identity-gate | Add one structure-identity rule (identity_check) and apply it to minima, TS seeds, TS samples, CREST starts and re-optimising refine levels against the SI graph, so an undeclared X-H change fails with a named reason and metal-heavy contacts are recorded, never gated, with additive records and every committed byte unchanged. |
| OPR.0.10.4.2 | slices/02-plan-fields-case-roles | Carry breaking_bonds (keyed when non-empty) and allowed_h_moves from new plan files to the identity rule, add plan_bonds_differ to case check, give NHC a pinned gate plan with the allowed H86 O69-N85 move as its tutorial plan (the shipped plan kept as superseded), and widen CasePlan.role, with only the NHC case dump re-pinned. |
| OPR.0.10.4.3 | slices/03-identity-e2e | Re-run the shipped seeds-only plans (CPA UMA, Ru UMA, Ru GFN2, NHC's gate tutorial plan, and NHC's superseded plan as evidence) under the identity gate through the host line, show exactly the expected change per node and no other, and commit the candidates alone for TJ's one Phase 3 batch. |
| OPR.0.10.4.4 | slices/04-dedup-fallback-chunked-rmsd | Let an over-cap non-metal TS graph dedup on heavy atoms only (recorded as heavy_only_fallback; TJ Q-I2 A), chunk min_rmsds so its memory is bounded with byte-identical results (lead F-5), and re-measure the CPA pre-dedup through the host line to set slice 06's CPA reservation. |
| OPR.0.10.4.5 | slices/05-ensemble-plans-records | Add the 0.50 A frozen-drift refusal, CREST's keyed 8.7 kcal/mol pre-optimisation window with a crest.impl bump, CREST energies as sampling-level provenance, coverage and window records with page flags, one pinned CREST ensemble plan per case, and gate-equal mirrored rows with their own acceptance block, moving only the pre-ruled pins. |
| OPR.0.10.4.6 | slices/06-ensemble-e2e-phase3 | Run the Ru, NHC and CPA CREST ensemble plans through the host line one job per case, write each member's start-to-end record before any junit, re-check every kept member's identity offline, apply ADR-0094's stop rule to every searched Ru member (Q-I3 B), measure each case's GFN-FF-to-UMA re-ranking against the 6.72 basis, commit the candidates alone, and write TJ's one Phase 3 body. |
| OPR.0.10.4.7 | slices/07-verdict | After TJ's Phase 3 answer, set version 0.10.4, write the CHANGELOG with every expected-vs-actual and any failing ensemble verdict stated plainly, move v0.10.4 to Built with its citations and add the two pre-optimisation-window roadmap items, fill the tutorials' three-column tables, mark DISCREPANCIES, update the dump counts for promoted files, and hand back for the push once TJ has approved the three ADRs. |
| OPR.0.10.4.8 | slices/08-dedup-pairing | Build ADR-0098's exact graph-consistent pairing (HNA from the TJ-approved pseudocode only; proper rotations, all atoms, deterministic starts, fail-safe singleton guard) as an unwired pure module, prove it on NHC, Ru, a designed large OH rotamer pair and the metal hard cases (licence-checked route per case, plus int4atrans), measure D, B and B_H by TJ's rules and its cost against M-6c, and write the offline before/after body TJ approves the ADR on. |
| OPR.0.10.4.9 | slices/09-dedup-wiring-regression | Once ADR-0098 is CANON, wire the pairing into all five dedup sites (sampler pre-dedup, TS ensemble, refine, species dedup, generate pool pre-dedup) on one named reference graph with count-first and the fail-safe guard, record each merge's basis, delete ADR-0096's fallback code with the pre-ruled slice 04 test moves, and inventory every committed dedup result offline with no re-run. |
| OPR.0.10.4.10 | slices/10-dedup-frame-evidence | Add the rigid-frame hard cases (hydride at 15/30/45/90 degrees, the opened agostic H) and tests, compute the two ends and D = 0.781 A (TJ Q-D6 A) from committed scripts, and regenerate DEDUP_BODY_08.md so TJ approves ADR-0098 on audited evidence; no src change. |
| OPR.0.10.4.11 | slices/11-dedup-rotor-rule | Add ADR-0098 decision 8 (TJ b', 12-08): contact-free CH3/NH3/SiH3 rotor H leave the dedup comparison in pairing.py, unwired, with unit tests (methyl 60 deg merges; agostic, OH stay distinct; contact and fail-safe refusals), and re-measure DEDUP_BODY_08.md with the rule (NHC 51, CPA 17, Ru 24/13; D 0.781 kept). |
| OPR.0.10.4.12 | slices/12-refined-crest-export | Let the review export accept a refined (single-point) CREST ensemble that carries sampler_used crest without its own CREST block, only at a plan refine level and otherwise fail-closed, with no record change; prove it on a scheduler-built toy run that fails before the fix and on a copy of Ru's kept slice 06 record; make the ensemble E2E report a failing block before it reads the comparison; and make slice 09's join test reach site 2. |
| OPR.0.10.4.13 | slices/13-nhc-si-outside-repo | After cutover, make the NHC case run from a user-supplied SI directory outside the repo (ETA_RXNCAT_SI_DIR, sha256-pinned by a committed si.sha256, one resolver for case and plan files), rebuild nhc.graph.yaml deterministically from a committed coordinate-free skeleton, make every NHC-reading test skip cleanly without the SI and pass with it, guard against re-committing SI files, document how to obtain the SI, remove the two code causes of slice 06's over-budget tree peak (CREST preexec_fn fork, the in-pytest UMA probe), and write the history-rewrite sha map. |
| OPR.0.10.4.14 | slices/14-ee-over-ensembles | Turn on the existing absolute orientation check in the CPA and NHC ensemble plans (centres [5, 10] and [3, 71]; TJ A), prove it excludes a reflected member the face check misses, let kind ee score multi-member pathways only when that check covered every pathway (TJ b; refused otherwise, naming F8 and DV-08) with the shared Boltzmann sum unchanged, and add the near-flat orientation_ambiguous rule once TJ sets its threshold, moving only the two ensemble plan pins. |
| OPR.0.10.4.15 | slices/15-ensemble-single-negative-mode | On an ensemble TS re-search started from a converged seed's core, follow the start's single negative projected-Hessian mode (below -1e-3 Eh/Bohr^2) instead of the forming-only overlap pick, in a new module that leaves prfo.py and every seed, pre-relax, CREST and other-plan key untouched, opt-in through TSEnsembleOptions.research_initial_mode and declared only in CPA's ensemble plan (TJ C, 12-09), with the pick recorded per search and member and only CPA's ensemble plan pin moving. |
| OPR.0.10.4.16 | slices/16-ci-green | Make GitHub CI green on main without changing src, plans, digests or stored runs (TJ option A, 12-09): fetch-depth 0 on the checks job's checkout for tag v0.7.0, sha256 pins in place of the purged 7b55c8d for the review assets, and a 1e-9 A coordinate-only tolerance for the 13 TS1b_x pure-graft tests, with the stage-key tests fed the committed plan's start so every key stays exact. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
