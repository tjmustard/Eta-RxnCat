---
id: OPR.0.8.0
mission: release-0.8.0
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope mission create)"
created: "2026-11-29"
intent: "eta v0.8.0: run a whole ReactionGraph from one RunPlan through a serial, resumable, store-checkpointed scheduler with ranked fallbacks and MLIP/xTB to DFT refinement up to a DFT TS refinement of TS1a_n, an energetic-span analyzer validated on transcribed Kozuch-Shaik examples, the HF-13 cure (geomeTRIC in a watched child process), and a read-only Cytoscape.js network view in the review bundle."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0002, ADR-0003, ADR-0004, ADR-0008, ADR-0010, ADR-0011, ADR-0015, ADR-0016, ADR-0018, ADR-0019, ADR-0023, ADR-0024, ADR-0026, ADR-0027, ADR-0041, ADR-0044, ADR-0045, ADR-0046, ADR-0047, ADR-0048, ADR-0049, ADR-0050, ADR-0051, ADR-0052, ADR-0053, ADR-0055, ADR-0059, ADR-0064, ADR-0065, ADR-0066]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.8.0 — Catalytic Cycle Orchestrator, Energetic Span Model, Out-of-Process Optimizer & Network View

## Intent

eta v0.8.0 runs a whole `ReactionGraph` as a graph.

- **`RunPlan` + scheduler** (`eta_rxncat.orchestrator.scheduler`): one typed plan beside graph schema 1
  says how every node runs. A serial, deterministic task scheduler runs it tier by tier in priority
  order, evaluates the typed pathway gates between tiers, runs ranked template fallbacks, and holds a
  single-writer run lock. The store is the checkpoint: rerunning a plan on its store resumes it, and
  an added level computes only the new tasks. Refinement goes MLIP/xTB → DFT, including a full DFT
  TS refinement (P-RFO on DFT Hessians) of the lowest UMA member of Tier 3 TS1a_n (TJ Q-B3 C).
- **Energetic span** (`eta_rxncat.orchestrator.energetic_span`): a pure analyzer for δE, TDI, TDTS,
  the sum-over-states TOF and the degrees of TOF control, validated on worked examples transcribed
  from a cited source and confirmed by TJ (Q-B2 A), and wired graph → scheduler → analyzer → RunData
  on a fake-engine toy cycle.
- **The HF-13 cure** (Q-B1 A): every geomeTRIC call runs in a child process that imports only
  geomeTRIC and numpy; the engine stays in the parent and answers over a pipe; an inactivity
  watchdog replaces the in-process wall budget.
- **Network view** (Q-B4 B): RunData v1 gains additive `network`, `cycles` and `run_summary`
  sections, drawn in the review bundle by vendored Cytoscape.js 3.35.0 (MIT) beside a JS-free static
  table.

**Base and sources:**
- **Base:** v0.7.1 release, `main` = tag `v0.7.1` = `9bc070c` (the lead checked ls-remote at 01:47Z
  11-28). Resolve re-read every file:line cited here at that sha on 2026-11-28.
- **Draft:** sha256 `be6037438bcbbbe73d4547833a3376087a85f2a3f225e6b9200c6fce79d7fdd5` (written at
  `9af416e`, mid v0.7.0). **Red Team report:** sha256
  `5eef4d8b1cf785eb75059585cc0a8cc9971f7fa04fe4cf4405b0460608a249d8`, 23 findings (1 C / 8 H / 8 M /
  6 L), every one decided in §5 (R26–R48).
- **Resolve evidence:** `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/`: `PHASE1.md` (the
  mediation), `PM127.md` (PM1, PM2, PM7), `pm5/` (Cytoscape.js), `pm6/` (energetic-span source),
  `PM34.md` (PM3, PM4, the Cartesian-d Hessian check), `hostcheck.sh`.
- **Scope source:** `PRDs/Eta-RxnCat_Living_Master_Plan.md` › v0.8.0 (read-only, sha256
  `ea483e29…3cb6`): "PR #15 (feat/graph-orchestrator): Implement priority-ordered DAG scheduler,
  stage-decomposed crash recovery & incremental stage execution, multi-stage refinement (MLIP/xTB
  -> DFT), and Energetic Span Model (TOF / TDI / TDTS) + sum-over-states analyzer." Plus TJ's
  additions below. `PRDs/Eta-RxnCat-v0.8.0.zip` (sha256 `7929b123…882d`) is reference only (DV rows,
  §5).
- **What v0.7.1 already delivered** (dropped from this mission): store `open_timeout_s=inf` = no
  deadline (ADR-0059), the MACE env guard (R14), `SampleKeys` (ADR-0064), RunRecord "Infinity"
  (ADR-0065), `tests/integration` (Tier O/X).

### TJ decisions (verbatim; binding)

| Id | Row | Text (verbatim) | Effect |
|---|---|---|---|
| Plan-ahead go | `qitem-20261126032019-1cf1b5efa1c119b8` (lead `qitem-20261126032850-ee5970f1e6d6d15f`) | "PLAN AHEAD: while v0.7.0 builds, the idle planning seats (architect, then red team) draft the v0.8.0 Draft PRD: the catalytic cycle orchestrator, the energetic span model, the out-of-process pre-relax cure (Q-A2), and the read-only network view in the review bundle (UI placement A). Include TJ's 11-25 decisions. Questions to the advisor." | This mission, compiled after the v0.7.1 push. |
| Q-B1 = A | `qitem-20261126033547-7c6cecb957bb223b` (relay `qitem-20261126033730-ebad2ac90670bd82`) | "Q-B1 A: geomeTRIC in a child process; the engine stays in the parent over a pipe; an inactivity watchdog. A new ADR supersedes ADR-0048/0051's budget and amends ADR-0024's in-process wording. Measure byte-identity before the build." | R3–R6, R29–R33, PM1, PM2; PROPOSED supersede of ADR-0048/0051/0024 (§5 lore). |
| Q-B2 = A | `qitem-20261126033547-fa805c460f4720d4` (same relay) | "Q-B2 A: transcribe 2-3 worked energetic-span examples from a cited paper (preferably Kozuch & Shaik). Resolve picks the paper and checks the licence; TJ confirms at Phase 3. Prove the scheduler-to-analyzer wiring with a fake engine. The computed cycle waits for v0.9.0." | R12–R14, R34, PM6; slice 03. No eta-computed catalytic cycle in v0.8.0. |
| Q-B3 = C | `qitem-20261126033548-28815e621ab045e9` (same relay) | "Q-B3 C (NOT the recommendation): full DFT TS refinement (P-RFO on DFT Hessians) on TS1a_n is the v0.8.0 acceptance. Treat it as MEASURE-FIRST, as you noted: resolve measures VRAM, time and convergence on the 8 GB RTX 5060 Ti before the build (the GPU4PySCF Hessian path; the CPU DF fallback above the VRAM threshold). If the measurement shows it can't fit, bring TJ the numbers and options via the advisor; don't silently downgrade to A." + "Host rule: DFT Hessians are heavy GPU jobs, so only one at a time, and eta has top priority." | R15, R35, R36, PM4; slices 09, 15. |
| Q-B4 = B | `qitem-20261126033548-d35f1d82d298e3ff` (same relay) | "Q-B4 B (NOT the recommendation): vendor Cytoscape.js now, pinned and integrity-checked, CSP-tight, MIT verified at the source, under the same output-asset rule as 3Dmol. Keep a JS-free static fallback (a table or a minimal drawing) for the audit floor." | R17–R19, R40, PM5; slice 12. |
| Q-A2 = A | `qitem-20261125202245-84c25e2f8f645f5a` | "**Q-A2: A** (recommended). Keep the 600 s guard and ADR-0024 unchanged, and size the E2E small. Report the stall rate and time lost. The out-of-process cure goes to v0.8.0." | The cure is in this mission (Q-B1 A). |
| Q-A1 = B | same row | "**Q-A1: B** (recommended). Graft every template in declared rank order and record each failure with its reason. At run time the TS ensemble runner falls through to the next template when a seed fails TS validation. An EngineError still propagates. The general scheduler stays at v0.8.0." | TS fallback reuses v0.7.0's R4 allow-list (`falls_through`, `orchestrator/ts_fallback.py:70`) unchanged; the species fallback is R10. |
| Q-A3 | `qitem-20261125202813-4331bdd0fedc0322` | "…I'm going to need a way to visualize them, visualize the frequencies to ensure that the transition state negative frequency is correct, that the optimization geometries are correct. I can manually audit them…" | TJ's Phase 3 is a visual audit of the review bundle, now with the network view, plus his confirmation of the transcriptions (slice 16). |
| UI track | `qitem-20261125203022-a8e19bbeecc4e646` | "…if we can start building out that user interface in HTML, that would be great. …But you have to load up a server for non-technical, non-savvy scientists, this may be difficult, so it would be better to have a more user-friendly solution" | Static, serverless, double-click; RunData stays the one contract (ADR-0049). |
| Placement A | `qitem-20261125203315-64b10106c04fe484` | "Placement as proposed: the static review bundle in v0.7.0; a read-only network view in v0.8.0; conformer, frequency and topology views in v0.9.0; the interactive 'eta ui' as v1.1.0; desktop packaging (pywebview recommended; final choice later) as v1.2.0. PRDs/ is TJ's. Record this as a proposed master-plan change for his edit or approval, not as an edit you make." | Read-only view only; no editing, no server. |
| Roadmap | advisor rows `a9b379d4`, `db5d0cf0` ("That order sounds fine"), `e3393575` (charge at v0.10.4 = A) | as summarised in the lead's history file | Charged/open-shell engine runs stay refused (R11). Real catalytic cycles arrive in v0.10.x. |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." | Worker, scheduler and analyzer are pure Python/numpy/stdlib. geomeTRIC stays in `opt-geometric`, never vendored. Cytoscape.js (and its bundled heap, lodash, gl-matrix, all MIT) is an output asset no Python module imports. |
| v0.3.0 Q2 | standing | "B use it as reference only. Keep a list of the discrepancies so that if needed, we can go through each of them and fix any issues that arise." | Starter unpacked to `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/`, DV rows (slice 01). |
| v0.4.0 Q5 | standing | "Q5. A" (explicit charge and multiplicity; the charge sum is reported, never used to infer) | Cycle composition and charge are checked, never inferred (R13). |
| Citations | lead row `qitem-20261128033055-a43f3094ac74ae35` (advisor relay `qitem-20261128033022-fa47735101b6ff5e`) | "Tell Eta to cite all the papers we use in the README and again in any documents or tutorials about the integration and E2E tests." | R49: README `### References`, retro-citations, a failing-on-gap test (slice 01); every slice that relies on a new paper adds it; the verdict reruns the check. |
| Usage | `qitem a839426b` | "Run all, accept the stop" | Every seat leaves recoverable state at task boundaries; candidate-writing E2Es are per-unit commands. |
| Phase 3 / Push / Clean room | standing (culture; v0.6.0 Q3 amended "Build, install, and run these autonomously as to move on to the next step/question.") | — | Only TJ promotes; candidates and the bundle go to `tests/candidate_outputs/v0.8.0/`. Seats run engines and GPU work; a failed GPU run is a finding. Only the lead pushes. Never open Eta_Scripts/nMap; geomeTRIC is a black box driven only through the calls eta makes today (ADR-0024). |
| Q-PM6 = A | `qitem-20261128020518-90bb0164847484df` (advisor relay 03:19Z 11-28) | "A: I'll add the PDFs (Recommended)" | R34: TJ drops the Kozuch–Shaik PDFs into `~/Documents/Project-Planning/ETA/`; slice 03 transcribes from them before building and waits until they land. |
| Q-PM4H = A | `qitem-20261129020245-e7ee95b660331544` (advisor relay 02:42Z 11-29) | "A: analytic, 2e-4 limit (Recommended)" | R45: the Cartesian-d GPU Hessian route. Compiled with A; slice 04 records the answer before building. |
| Q-PM1 = A | `qitem-20261128075818-7d579100eb11e28e` (advisor relay 07:58Z 11-28) | "A: cap at 4 threads (Recommended)" | R6/R31: the geomeTRIC child runs with 4 BLAS threads (child env only), optimizer identity kept, the cap recorded as a runtime setting, watchdog 90 s / 60 s; Tier 4 compares first-stage keys byte-for-byte and values within the promoted bounds (G10). |

**Lore:** 51 CANON nodes bind this mission, plus PROPOSED ADR-0054..0066 (`binding: true`; ADR-0066
supersedes ADR-0053 and awaits TJ). Every PROPOSED decision here (ADR-0067..0073) refines a CANON node
except two **supersede proposals TJ approves at a pane**: ADR-0067 supersedes ADR-0048, ADR-0051 (its
stall cap restated) and ADR-0024 (its lower-level-API rule restated with process wording) — Q-B1 A's
own words. ADR-0068 supersedes ADR-0002, restating it with one change: a run creates and flocks `<store>.lock` beside the store (PM7, R22/R39). The 52 nodes with `lore_decision_needed` are TJ's version-end batch, not this
mission's.

## 1. Introduction & Goals

**Problem.**
- Every eta acceptance is a hand-written harness. `run_selectivity` takes explicit
  `PathwayInputs`/`DownstreamNode` objects and runs only priority-1 pathways
  (`orchestrator/selectivity.py:337-360`: "There is no scheduler and no resume here (v0.8.0)"); the
  v0.7.0 plan's TS nodes are priority 2 (v0.7.1 known issue R35).
- Resume is implicit (every runner checks the store), unproven, and unguarded: two runs can write
  one store.
- Refinement exists only as species single points; TS ensembles have no refinement path, and no DFT
  TS search has run.
- There is no turnover analysis; the starter's sum-over-states TOF has its sign inverted (DV-04).
- HF-13: geomeTRIC can loop in numpy between engine calls (3 of 13 UMA TS1b_x graft runs). The
  in-process guard (ADR-0048, load-scaled by ADR-0051) depends on host load and cannot stop a stall
  inside native code; its deadline also leaves two edge cases (v0.7.1 R41: a leaked temp dir, a
  partly marked step).
- TJ's audit sees candidates and trajectories but not the network that connects them.

**Audience.** TJ (whole mechanisms, audited by eye); v0.9.0 (topology audit, reporting and Tier 5
run *through* this scheduler); v0.10.x (real cycles into this analyzer); v1.0 (the API freeze:
`RunPlan`, `CycleSpec`, `SchedulerRun` are additive-only within a version).

### Goals (each gated in §8)

- **G1 Contracts.** §5 Contracts, field by field, in `core/run_plan_models.py` (`CoreModel`,
  `extra="forbid"`, unit-suffixed keys, no numpy). `ReactionGraph` schema 1 unchanged; core import
  isolation passes.
- **G2 Binder.** `bind_plan(plan) -> BoundPlan` validates every binding before any engine call and
  refuses from the closed set (§5). Through the tested harness converter (R26), the bound
  `SpeciesSpec`/`TSSpec` equal the v0.6.0 harness's field by field and the stage keys rebuilt with
  `build_stage_key` are byte-equal, for both Tier 4 inputs (offline).
- **G3 Scheduler.** R7 order (golden `tasks`); gates between tiers; R8 gate level; TS fallback on
  the R4 allow-list, species fallback on R10; a live `EngineError` propagates; engines built lazily
  (R47) and released between level groups (R9); an all-hit rerun makes 0 rows, 0 engine calls and
  constructs no engine.
- **G4 Crash recovery and lock.** SIGKILL at every engine-call index of the toy plan, then resume:
  `result_projection` byte-equal to an uninterrupted run (R28); extra calls ≤ the interrupted task's;
  no orphan worker; a second run on a locked store refused at once (`StoreInUseError`, < 1 s).
- **G5 Incremental stages.** An added refinement level creates rows only for itself; opt/freq hits =
  N, misses = 0.
- **G6 Out-of-process optimizer.** geomeTRIC runs in the worker (R3, R29); the engine is called only
  in the parent and v0.7.0 frames are captured there; GFN2 results byte-identical to inline (PM1);
  a Python stall, a blocking native call and a CPU-spinning native call are each killed within
  budget + 5 s and recorded (R4, R30, R31); a parent-side engine sleeping 2 × budget never trips it;
  every R30 failure-table row is tested; the cwd is clean and parent logging untouched.
- **G7 Energetic span.** The analyzer reproduces every transcribed example within tolerances set by
  the source's printed precision; R12 identities pass, including TDTS-before-TDI (R34); refusals
  per R13.
- **G8 Wiring.** A fake-engine toy cycle runs graph → scheduler → analyzer → RunData exactly against
  a hand-computed oracle that includes one free substrate and one free product (R37).
- **G9 DFT refinement (Q-B3 C).** UMA TS1a_n ensemble → lowest member → DFT P-RFO (M06-2X/6-31G(d),
  `cartesian_basis=True`) seeded with a DFT Hessian → DFT frequency → DFT//DFT ΔG‡ with
  DFT-optimised cyclopentadiene and cyclopropene. **Gated:** convergence, one imaginary mode, the TS
  identity core (ADR-0047's GFN2 set, applied at DFT), VRAM ≤ 6,979,321,856 B or a recorded CPU
  fallback, one DFT Hessian job on the host, `hessian_method` recorded per Hessian, all-hit rerun.
  **Reported:** ΔG‡ against Liu's M06-2X value and the window `[10.7, 24.7]` kcal/mol (1 M); TJ sets
  bounds at Phase 3.
- **G10 Orchestrated Tier 4.** `t4_endo_exo_unmapped` (selectivity) and
  `t4_mapped_selectivity_pruned` (pruning) each run as one plan per engine (GFN2, UMA): per-pathway
  ensembles, the selectivity result and the pruning decisions equal v0.6.0's promoted fixtures (keys
  first-stage keys byte-equal (the R26 parity), values within the promoted regression bounds; later-stage keys differ wherever an earlier geometry differs under the 4-thread cap, TJ Q-PM1 A, and a value outside a bound is attributed by R56 before it is called a regression). The GFN2 kill-and-resume E2E meets G4.
- **G11 HF-13 under the cure.** The UMA TS1b_x graft ensemble runs as N single-unit commands
  (N = 13, the v0.6.0 denominator; a PM2 replay costs 1.5–4.5 min), each on a fresh store. **Gated:** 0 command timeouts; every stall killed
  within budget and recorded. **Reported:** stall count, time lost, max think gap.
- **G12 RunData additions.** Additive optional `network`, `cycles`, `run_summary` (R16); schema
  regenerated with a `CHANGES` entry; the v0.7.0 lenient reader loads a v0.8.0 document carrying
  every new reason code (R27).
- **G13 Network view.** Cytoscape.js 3.35.0 vendored with its sha256, npm integrity and MIT texts
  (plus heap, lodash, gl-matrix); CSP byte-unchanged; `networkView` follows the v0.7.0 component
  contract; a Python static network and cycle table is the audit floor; M12 asserts 0 CSP
  violations, a non-zero canvas and the node count in Chrome and Firefox, on stubs and on the real
  bundle.
- **G14 Bundle for Phase 3.** Every v0.8.0 E2E run is bundled into
  `tests/candidate_outputs/v0.8.0/review/`; TJ's visual audit plus his transcription confirmation is
  the Phase 3 gate.
- **G16 Citations.** README References covers every paper eta uses (R49); `tests/unit/test_references.py` passes and fails on an uncited DOI.
- **G15 Graph hygiene.** Two new nodes; descriptions compressed first (R21); acyclic; union of owned
  files preserved; the updater once per slice.

## 2. Confidence Mandate

**Score: 9/10.**
- Every red-team finding has a decision (R26–R48), every cite was re-read at `9bc070c`, and the five
  lead inputs are placed (§5 "Lead inputs").
- Measured on this host before compile: PM1 (GFN2 child == inline byte for byte), PM2 (budgets 90 s
  / 60 s with the 4-thread cap), PM3 (VRAM release passes both ways; host RAM binds), PM4 (the
  lowest-member TS1a_n DFT set fits: 4-step P-RFO, 218 s; ΔG‡(1 M) 16.86 kcal/mol in the window;
  every command ≤ 219 s), PM5 (Cytoscape.js 3.35.0, CSP unchanged), PM6 (primary sources read and
  arithmetic-checked), PM7 (sidecar lock). Two measurement answers from TJ are in (Q-PM6 A, Q-PM1 A); one is open
  (Q-PM4H, the Cartesian-d Hessian route) and is recorded as slice 04's first step, compiled with the
  recommended option.
- The residual risks are stop-and-report items inside their slices: the measured E2E walls (slices
  14, 15), the HF-13 stall rate under the cure (slice 14), and TJ's transcription confirmation
  (slice 16).

## 3. Scope

### In scope

| # | Slice | Node |
|---|---|---|
| 01 | starter + DISCREPANCIES + graph (descriptions compressed, two new nodes, ownership) + README References and the citation test (R49) | scaffold |
| 02 | core contracts (`run_plan_models.py`) | core |
| 03 | energetic-span analyzer + transcribed inputs | energetic_span (new) |
| 04 | GPU Hessian routing keyed on `cartesian_basis` (lead input 1) | engines |
| 05 | geomeTRIC worker, IPC, watchdog, failure table | optimize |
| 06 | the cure adopted by pre-relax, fallback and species runs; the in-process guard retired | selectivity |
| 07 | plan binder + harness converter + v0.6.0 key parity (offline) | scheduler (new) |
| 08 | scheduler: order, gating, fallbacks, engine lifecycle, run lock, `SchedulerRun` | scheduler |
| 09 | refinement levels: single point, re-optimisation, DFT TS refinement path | scheduler |
| 10 | kill-and-resume + incremental-stage harness (fake engine, subprocess SIGKILL) | scheduler |
| 11 | RunData `network`/`cycles`/`run_summary`, `export_scheduler_run`, `eta-rxncat run` | review |
| 12 | network view: vendored Cytoscape.js, `networkView`, static tables, M12 | review |
| 13 | E2E plans (Tier 4 ×2, Tier 3, DFT ladder, HF-13) + the tests/e2e carry-forwards | species_runner |
| 14 | orchestrated Tier 4 E2E (GFN2, UMA), kill-and-resume E2E (GFN2), HF-13 cure E2E (UMA) | species_runner |
| 15 | DFT TS refinement E2E on TS1a_n | species_runner |
| 16 | review bundle + acceptance record → TJ Phase 3 | review |
| 17 | verdict, docs, README standard, 0.8.0 bump | scaffold |

The draft's 17 became 17: its 09 (resume) stays separate from 08 (budget), its 15 (HF-13) merged
into 14, and lead input 1 adds 04.

### Out of scope

- An eta-computed catalytic cycle and Human Fixture Tier 5 (v0.9.0; Q-B2 A; PD-011).
- Topology audit, CSV/JSON summaries, candidate ranking (v0.9.0).
- Charged/open-shell engine runs (v0.10.4; R11).
- Parallel or multi-GPU execution, distributed workers, more than one run per store.
- Mid-stage checkpoints (a killed task restarts from its start).
- Concentration-dependent, branched or multi-cycle energetic span; off-cycle sinks are reported only
  (R14).
- `eta-rxncat enumerate`, `validate`, `cache-status` (v1.0.0).
- Editing, servers, `fetch()` or ES modules in the bundle; Cytoscape extensions; HTML labels.
- Conformer, frequency and topology views (v0.9.0), `eta ui` (v1.1.0), desktop packaging and
  Windows locking (v1.2.0).
- Any change to `ReactionGraph` schema 1, `score_selectivity`, `graft`, the P-RFO algorithm, the
  sampler, or v0.7.0's R4 allow-list.
- Deferred carry-forwards, each with its reason in §5 "Carry-forwards".

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want the v0.8.0 starter logged as reference. | Files byte-identical under `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/`; ruff gate inside it; DV-01…DV-12; PLAN_DISCREPANCIES "Plan-vs-code (v0.8.0)" section; no new PD row. | P0 |
| US-002 | As the lead, I want the graph to keep room. | R21 compression first; two new nodes ≤ 1500; all touched ≤ 1800 after; union preserved; acyclic; updater once. | P0 |
| US-003 | As a chemist, I want one typed plan that says how every node runs. | §5 Contracts; JSON/YAML round trip; closed refusal set; old graphs unchanged; core import isolation. | P0 |
| US-004 | As a chemist, I want a graph run as a graph. | `eta-rxncat run plan.yaml --store s.sqlite` → `SchedulerRun`; R7 order; gates; fallbacks; rerun all hits. | P0 |
| US-005 | As a chemist, I want a killed run to resume to the same answer. | G4 (`result_projection`) unit at every index and E2E (GFN2); lock refusal; no orphan. | P0 |
| US-006 | As a chemist, I want to add a level without recomputing. | G5. | P0 |
| US-007 | As a chemist, I want MLIP/xTB results refined at DFT, up to a DFT TS. | R15 kinds; G9; a fake-engine test that a `single_point` G = `E_ref + G_corr(opt)` term by term with distinct E and G_corr (a swap fails). | P0 |
| US-008 | As TJ, I want a stalled optimizer killed without depending on host load. | G6, G11, PM1. | P0 |
| US-009 | As a chemist, I want TOF, TDI and TDTS for a cycle. | G7 on TJ-confirmed transcriptions; R12/R34 identities; R13 refusals; G8. | P0 |
| US-010 | As TJ, I want to see the network: what ran, what was pruned, where the span is. | G12, G13; static floor; real-bundle M12. | P0 |
| US-011 | As TJ, I want every v0.8.0 run in front of me before promotion. | G14; Phase 3 row names paths and checks; transcriptions confirmed. | P0 |
| US-012 | As the lead, I want a record and verdict that gate on real outcomes. | `docs/prd/v0.8.0/ACCEPTANCE_RESULT.json` derived from candidates; suite counts and skips; version 0.8.0; README standard (R46). | P0 |
| US-014 | As TJ, I want every paper eta uses cited. | R49: README `### References` under `## 🙏 Acknowledgements` with full citations and a use line each; the test fails on an uncited DOI; E2E/integration docs re-cite their oracles. | P0 |
| US-013 | As a later engine combination, I want engines to share a process safely. | R9 release incl. CuPy pools (PM3); weakref test. (MACE half delivered by v0.7.1 R14.) | P1 |

## 5. Technical Specifications

### Resolved trade-off log

R1–R25 are the draft's rows as amended by mediation. R26–R48 are Phase 1 (each names its finding)
and the compile re-verify. R50–R52 are replan 1 (the slice 02 audit, iteration 1). R53–R54 are
replan 2 (the slice 03 audit, iteration 1). R55 is replan 3 (TJ, after the slice 04 audit). R56 is
replan 4 (the slice 05 audit). R57 is replan 5 (the slice 06 audit). R58 is replan 6 (the slice 07
block). R59 is replan 7 (the slice 08 block). R60 is replan 8 (the second slice
08 block). R61 is replan 9 (the slice 11 block). R62 is replan 10 (the slice 10 audit). R63 is replan 11 (the second slice 11 block). R64 is replan 12 (TJ's refinement-chain ruling). R65 is replan 13 (the slice 11 audit carries). Each row
names its slice.

| # | Item | Decision | Detail |
|---|---|---|---|
| R1 | Input shape | draft, amended by R26 | `RunPlan` **beside** `ReactionGraph` schema 1 (ADR-0052's precedent). `RunPlan.graph` embeds the graph; the YAML loader also accepts `graph_path` and `seed_xyz` relative to the plan file, resolved at load and embedded, never kept as paths. `plan_from_candidate(candidate, enumeration_plan, base_plan)` reuses `enumerated_pathway_inputs`' derivations (`orchestrator/ts_fallback.py:204`). Slices 02, 07. |
| R2 | What "DAG" means | draft, amended by R38 | The DAG is the **task graph**: tasks are (node, template, component, level, stage). Edges: level k−1 → k for a node; stage → next stage at its level; last opt level → refinement; tier tasks at the gate level → the gate; every cycle state → the cycle. Reaction-graph edges never order tasks (ADR-0004 allows cycles); they are carried into RunData for the view. Slice 08. |
| R3 | Cure shape (Q-B1 A) | draft, amended by R29 (F4) | geomeTRIC runs in a child process; the engine stays in the parent. Protocol over a pipe, length-prefixed: child `eval(coords float64 bytes)` → parent `result(energy float64, gradient float64 bytes)`; child `done(result)` or `failed(kind, detail_code)`; parent `stop`. The parent bridge does `engine.evaluate`, the v0.7.0 frame append and the tally, so frames, metrics and keys are unchanged. The child makes exactly the lower-level calls of today's `GeometricOptimizer._run` (`optimize/geometric_impl.py:440`), runs in its own per-run temp cwd, and logs to its own handler. One persistent worker per run, restarted after a kill. `GeometricOptimizer(process="worker" \| "inline")`: slice 05 adds both with `inline` still the default (behaviour-neutral); slice 06 makes `worker` the default as it adopts the new reasons; `inline` (tests and PM1) calls the same worker function in-process. Slices 05, 06. |
| R4 | Watchdog | draft, amended by R31 (F3, F16) | **Inactivity**, on the child's turn only: the timer starts when the parent sends (job start or a `result`) and stops at the next child message; parent engine time is excluded and recorded separately. Two budgets: `startup_budget_s` (spawn → first message) and `inactivity_budget_s` (each later child turn), values in R31. On expiry: SIGKILL, join, raise `OptimizerStallError(budget_kind, budget_s, last_gap_s)`. No total wall budget (geomeTRIC's `maxiter` bounds requests). Slice 05. |
| R5 | Cure adoption and records | draft, amended by R27 (F2), R32 (F12), R33 (F18) | Pre-relax stall → member excluded `pre_relax_failed:OptimizerStallError` (matches `_EXCLUSION_REASON`, `core/selectivity_models.py:37`; no regex change). Species `geometry_opt` stall → conformer dropped `optimizer_stall`. Fallback runner's graft pre-relax stall → `graft_pre_relax_stall`, which **stops** the node like `graft_pre_relax_timeout`. Stalls are **not cached** (R32). The R6 cap counts stalls and old timeouts (R33). `deadline`, `_send`, `effective_budget_s` and the `PyThreadState_SetAsyncExc` code in `orchestrator/_deadline.py` are deleted; `PreRelaxTimeout` stays importable (class only) and old cached `PreRelaxTimeout` rows still load and replay. Slice 06. |
| R6 | Keys under the cure | draft; PM1 | PM1 (`evidence/v080-resolve/PM127.md`): **GFN2 child == inline byte for byte** at the same BLAS thread count (default and 4), fresh and persistent child, ladder retries included (120 call geometries equal); UMA child vs inline inside UMA's inline-vs-inline noise floor (coords 1.3–6.0e-7 vs 1.6–6.1e-7 Å). So the optimizer identity (`opt.name`, `opt.version`) is unchanged and process mode is an unkeyed runtime argument (ADR-0016). **Thread cap (TJ Q-PM1 A):** the worker runs with `OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=MKL_NUM_THREADS=4` set in the child's environment only (`WORKER_BLAS_THREADS = 4`, recorded in each optimization payload as a runtime setting, unkeyed). A 4-thread result can differ from a host-thread (20) one from call 1, and **there is no small bound**: on a soft constrained case the difference is amplified to a different minimum (slice 05 audit, UFF T1 dihedral: 98 vs 128 calls, final geometries 2.51 Å apart, 0.015977 vs 0.022438 Eh; byte-equal at equal thread counts; R56). Thread count changes results, IPC does not, and inline already depended on the host's thread count, unkeyed. Stage keys hash inputs, so existing caches stay valid as keys, but a store can hold inline@host-thread and worker@4 rows under one key whose results differ (R56). The parent's own threads are untouched. Slice 05. |
| R7 | Scheduler order | draft, amended (RT §5 R7) | Serial, deterministic. **Phase A:** for tier p ascending, for level in `opt_level_ids`, for node in id order, for template in rank order (only while falling through), the node's stages at that level. After tier p at `gate_level_id` (default: the last opt level), every typed `PathwayPruningRule` whose pathways are all in tiers ≤ p is evaluated once; a pathway with no valid member gives v0.6.0's `no_valid_member:<p>` and prunes nothing. A pruned node gets `pruned` and no task. **Phase B:** for level in `refine_level_ids`, every computed, unpruned node in (tier, id) order. **Phase C:** each `CycleSpec` → the analyzer at `energy_level_id`. Untyped `PruningRule`s are inert, as in v0.6.0 (`core/graph.py:148,165`), and listed in `run_summary.inert_pruning_rule_ids`. Sort key `(phase, tier, level index, node id, template rank, component index, stage index)` → `SchedulerRun.tasks`. The scheduler owns v0.7.1's R35 join: TS nodes at any priority run in their tier. Slice 08. |
| R8 | Gate level | draft, amended | Default: gate on opt-level energies (pruning exists to avoid compute). A plan may set `gate_level_id` to a refinement level: that level's refinement for tiers ≤ p runs in Phase A with `phase: "A"` and is **not** re-run in Phase B (no Phase-B task row); recorded. Golden case in slice 08. |
| R9 | Engines in one process | draft, amended by R36 (F10), R47 (F23) | One engine per level group, built lazily at the group's first cache miss and released before the next group: `close()` if present, every scheduler reference dropped, `gc.collect()`, `torch.cuda.empty_cache()` if torch is loaded, `cupy.get_default_memory_pool().free_all_blocks()` and the pinned pool if cupy is loaded. A weakref test proves the released engine is dead. PM3 and the host-RAM rule are R36. The `mlip-mace`/`mlip-uma` extras never share an env (ADR-0010). Slice 08. |
| R10 | Species fallback (non-TS) | draft, amended (RT §5 R10) | Every species drop reason (`orchestrator/species.py:550-610`: `not_a_minimum`, `optimization_failed`/`OptimizationFailedError`, `scf_convergence`, `energy_window`, `duplicate_after_push`, the mirror-partner reason, `optimizer_stall`, …) is classified in one table: **template fault** {`not_a_minimum`, optimisation failure}, **benign** {`energy_window`, `duplicate_after_push`, mirror partner}, **host/engine fault** {`scf_convergence`, `optimizer_stall`, anything unknown}. A node falls through to the next ranked template only when `run_species` raises `EnsembleEmptyError`, ≥ 1 reason is a template fault and every non-benign reason is a template fault; otherwise `stopped:<reason>`. `EngineError` propagates. An enumeration test pins the table, so a new reason fails until classified. Recorded as v0.7.0's `FallbackRecord`. TS nodes: plans from `plan_from_candidate` call `run_ts_with_fallback` unchanged; other TS nodes walk their bound templates in rank order under the same `falls_through` (`ts_fallback.py:70`). Slice 08. |
| R11 | Charge | draft | Any node with a template component at charge ≠ 0 or multiplicity ≠ 1 → `charged_run_not_supported_v080:<node>` at bind time. The analyzer is charge-agnostic and checks charge balance (R13). Slice 07. |
| R12 | Energetic-span maths | draft, amended by R34 (F8, F22) | Inputs: cycle states I₀, T₀, …, Iₙ₋₁, Tₙ₋₁ (strict alternation, n ≥ 1), G in kcal/mol relative to I₀, and ΔG_r (negative = exergonic). **δE, δG′ᵢⱼ, the index convention and X_TOF are transcribed from the PM6 source with page and equation cited; none is written from memory** (§6). TOF_span = (k_BT/h)·exp(−δE/RT). TOF_sos in log space: `log TOF = log(k_BT/h) + log(expm1(−ΔG_r/RT)) − logsumexp(…)`, no clamping, finite or refuse. Constants from `eta_rxncat.thermo` (ADR-0026). Pure `math`. Slice 03. |
| R13 | Cycle mass balance | draft | Each `CycleState` = a node + `free_species` (reactant/product graph nodes with counts). Each state's element multiset and total charge (node template + free species) equals I₀'s; `overall_reactants`/`overall_products` balance; ΔG_r = ΣG(products) − ΣG(reactants) at the energy level. Refusals: `composition_mismatch:<cycle>:<state>`, `missing_state:<node>`, `not_exergonic` (ΔG_r ≥ 0; reported, no TOF). G_state per R37. Slices 03, 08. |
| R14 | Off-cycle sinks | draft | `off_cycle_sink` nodes listed with G; one below I₀ adds `off_cycle_sink_below_tdi:<node>` to `notes_codes` (not modelled). Slice 03. |
| R15 | Refinement levels (Q-B3 C) | draft, amended by R35 (F9), R64 (TJ) | **Chain (R64, TJ "A: latest changed geometry"):** every refinement of a node starts from its latest earlier entry that changed the geometry (`ts_refine`, `reoptimize`), else the last opt level; a `single_point` runs on that geometry and passes it on unchanged. `single_point`: E at the level on that geometry; G = E_ref + G_corr(the level that made the geometry; the last opt level when none did). Species reuse `run_species(single_points=…, energy_source="single_point")`; a TS ensemble is new: each member refined, re-summed with v0.6.0's Boltzmann rule, not re-deduped. `reoptimize`: species `run_species` at the level seeded with the previous level's kept geometries, **re-deduped** after the geometry change. `ts_refine`: P-RFO at the level from the previous level's TS (lowest member when `only_lowest_bool`), seeded with the level's Hessian, then a frequency at the level. DFT gates per R35. A failed refinement is recorded per node (`failed`) and never replaced by the lower level. One DFT Hessian job at a time. `cartesian_basis=True` for Gaussian 6D references (ADR-0041). Slice 09. |
| R16 | RunData v1 additions | draft, amended by R27 | Additive optional `network` (nodes, edges, tiers, pruning decisions), `cycles` (`EnergeticSpanResult` per cycle), `run_summary` (task counts by status, rows created, hits, engine calls, `inert_pruning_rule_ids`). ADR-0049's rule: additive optional keys keep the version; new enums inside **new** keys are additive; no existing Literal gains a member (R27). Schema regenerated (drift test), `CHANGES` entry. `export_scheduler_run(run, plan, store)` (amended by R61); the v0.7.0 `RunRecord` path unchanged. Codes, never messages. Slice 11. |
| R17 | Network view (Q-B4 B) | draft, amended by R40 (PM5, F15) | Cytoscape.js **3.35.0** `dist/cytoscape.min.js` (442752 B, sha256 `71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94`; npm integrity `sha512-sMvBIXiGMnhkCaWz2R06FwF/27MNlS+Tqvi17foO9UhnUg3XGZccKjxsvEqQFAQYMSSZmN5SxYzUYlQ0DOJJ3g==`) vendored like 3Dmol: `LICENSE-cytoscape.txt` carries Cytoscape's MIT text plus heap 0.2.7, lodash 4.18.1 and gl-matrix 3.4.3 (all MIT, bundled in the min.js), `SOURCES.md` inventory, a sha256 test. `EtaView.networkView(element, runData, id) -> {update, destroy}` reads only `network`/`cycles`; labels via Cytoscape's canvas `label` style from data (no HTML); deterministic preset layout (cycle states on a ring, others layered by tier; no randomised layout); node click calls existing components by id. Slice 12. |
| R18 | Audit floor | draft | `index.html` gains a Python-rendered network table (node, kind, tier, pathway, status, template used, G_rel per level) and a cycle table (states, δE, TDI, TDTS, TOF_span, TOF_sos, X_TOF). The view never rests on JS alone. Slice 12. |
| R19 | CSP | draft; PM5 | **Unchanged** (byte-equal to v0.7.0's string in `review/bundle.py`). PM5: 0 violations in Chrome 158 and Firefox 159 under it; Cytoscape inserts one `<style>` element that v0.7.0's `style-src 'unsafe-inline'` already allows (recorded; tightening it is a later change). `'unsafe-eval'` would be stop-and-report; none needed. Slice 12. |
| R20 | Graph | draft, amended by R21 | New `eta_rxncat_scheduler`: `src/eta_rxncat/orchestrator/{scheduler.py,run_plan.py,_runlock.py,refine.py}`, `tests/unit/orchestrator/test_{scheduler,run_plan,refine,resume}*.py`; `depends_on` core, store, selectivity, species_runner, optimize, engines, thermo, mapping, enumerator, energetic_span. New `eta_rxncat_energetic_span`: `src/eta_rxncat/orchestrator/energetic_span.py`, `tests/unit/orchestrator/test_energetic_span*.py`, `tests/unit/orchestrator/data/energetic_span/**`; `depends_on` core, thermo. optimize gains `src/eta_rxncat/_geometric_worker.py`. The species_runner glob `tests/unit/orchestrator/**` overlaps the new test globs (recorded, as v0.7.0 R19). Slice 01. |
| R21 | Ledger caps | draft, re-measured | At `9bc070c`: optimize 1997, enumerator 1997, integration 1993, engines 1991, review 1988, species_runner 1983, scaffold 1979, core 1973, store 1961, thermo 1934, mapping 1865, conformers 1841, hw_probe 1732, selectivity 1616, cli 1550. Slice 01 compresses every node this mission touches or flags — optimize, enumerator, integration, engines, review, species_runner, scaffold, core, selectivity, cli, mapping — to ≤ 1700 with `--description-file` before any slice adds text (store untouched). New nodes ≤ 1500. `apply-review` caps at 2000. |
| R22 | Run lock | draft; PM7, R39 (F7) | **Sidecar lock** `<store>.lock` (PM7 → R39): `_runlock.acquire(store_path)` opens `<store>.lock` (`O_CREAT\|O_RDWR\|O_CLOEXEC`, never in `pass_fds`) and takes `fcntl.flock(LOCK_EX\|LOCK_NB)` for the run's lifetime, else `StoreInUseError` at once (no wait). The lock is taken **before** `ArtifactStore` opens (an open behind another connection's write transaction blocks `open_timeout_s` then raises `StoreBusyError`, PM7 side finding) and released after it closes. The file is left in place (only the flock means anything). A killed holder releases with its fd (PM7: ≤ 0.2 ms, 600/600). Network filesystems are refused: `/proc/self/mountinfo` fstype in {nfs, nfs4, cifs, smb3, fuse.sshfs} → `UnsupportedStoreFilesystemError`. `ArtifactStore`'s API is unchanged; a direct open still follows ADR-0015. This amends ADR-0002's "nothing else is created" → a supersede proposal (ADR-0068) TJ approves at a pane. Slice 08. |
| R23 | Store carry-forward | draft; v0.7.1 | `open_timeout_s=inf` is delivered by v0.7.1 (ADR-0059) — dropped. An open waiting behind an active writer is answered by R22: a second *run* is refused before it opens the store. |
| R24 | Determinism and the record | draft, amended by R28, R50 | `SchedulerRun` serialises canonically (sorted keys, v0.7.0 R14's float rule as amended by v0.7.1 R38: every float is finite except `selectivity.ratio`, which may be +inf and is written as `"Infinity"` and read back as inf; R50). Wall times, host load and VRAM samples live in `SchedulerRun.timings`. `plan_sha256` = sha256 of the canonical plan JSON. Equality across runs is on `result_projection` (R28). Slice 08. |
| R25 | Starter | draft | Reference only; DV rows below; nothing copied. Slice 01. |
| R26 | **F1 (Critical)** seed geometries | resolve | `SpeciesBinding.seed_geometries: list[MolecularState] = []` (embedded; loader resolves `seed_xyz` relative to the plan file). A TS template's start is the graph template's `TemplateGeometry` (stated in §5 Contracts). `tests/e2e/plans.py` converts each v0.6.0 harness YAML (`schema: 1`, `fixture:`, `species:` with `seed_xyz`, `pathways:` with `start_xyz`) into graph + plan; slice 07 gates offline that `bind_plan` reproduces the harness's `SpeciesSpec`/`TSSpec` field by field and that `build_stage_key` gives byte-equal keys, for `t4_endo_exo_unmapped` and `t4_mapped_selectivity_pruned`, before any E2E. A difference is stop-and-report naming the payload field. Slices 02, 07. |
| R27 | **F2** RunData value sets | resolve | Every field R5 extends is `Code` (`review/run_data.py:50`, pattern `^[A-Za-z0-9_.:+=,@-]+$`), not a Literal, so the version holds. A test loads a v0.8.0 document carrying every new code (`pre_relax_failed:OptimizerStallError`, `optimizer_stall`, `graft_pre_relax_stall`, `optimizer_worker_died`, `geometric_other:<Exc>`, every binder and analyzer code) through the v0.7.0 lenient reader. `Code` forbids `/`, so every multi-part code here uses `:` separators. Slice 11 (test), slices 05–08 (codes). |
| R28 | **F6** result projection | resolve, amended by R62 | `result_projection(run) -> dict`: `nodes` (each fallback attempt without its `wall_time_s`, R62), `selectivity`, `pruning`, `cycles`, and per task `(task_id, phase, node_id, template_id, level_id, stage_kind, status', reason_code, stage_keys)` with `status' ∈ {done, pruned, failed, stopped, skipped_upstream}` (`done` = computed or cached). G4/G10 compare it byte for byte (canonical JSON); G3/G5 compare raw `status`, `engine_calls`, `rows_created`. Slice 08. |
| R29 | **F4** worker location and launch | resolve | Worker module `src/eta_rxncat/_geometric_worker.py` (top level; `eta_rxncat/__init__.py` imports nothing). Launched with `subprocess.Popen([sys.executable, "-I", "-c", BOOTSTRAP, <eta source root>], stdin/stdout pipes, close_fds=True)`, where `BOOTSTRAP` puts the parent's eta source root (the directory holding the imported `eta_rxncat` package) first on `sys.path` and calls the worker's `main()`. Not `multiprocessing` (spawn re-imports `__main__`). `-I` keeps user site and env paths out; the explicit root keeps ADR-0055 worktree runs on the worktree's eta. The geomeTRIC-call code lives only in the worker module; `inline` calls it in-process. **Isolation test** on the real launch path: the child's `sys.modules` at exit contain no `eta_rxncat.engines*`, `torch`, `rdkit`, `fairchem`, `pyscf`, `cupy`, and the child's `eta_rxncat.__file__` equals the parent's. Linux: the child sets `PR_SET_PDEATHSIG(SIGKILL)` via ctypes, then re-checks `getppid()` and exits if the parent is gone; it also exits on pipe EOF. The worker is started from the thread that runs the scheduler (PDEATHSIG fires on the creating thread's exit). Slice 05. |
| R30 | **F5** failure table | resolve | Closed, one unit test per row with a fake child: (1) retryable geomeTRIC error (`GeomOptNotConvergedError`/`GeomOptStructureError`, `geometric_impl.py:259-263`) → the parent runs the next ladder step (the parent drives the ladder; `recovery_steps` unchanged); (2) ladder exhausted → `OptimizationFailedError` (today); (3) any other geomeTRIC exception → `OptimizerWorkerError(kind="geometric_other:<ExcName>")`, raised, not cached; (4) worker died (EOF with no `done`, non-zero/negative exit, OOM kill) → `OptimizerWorkerDiedError(exit_code)`, **never cached**, the node stops `stopped:optimizer_worker_died`, a rerun retries; (5) inactivity → `OptimizerStallError` (R4, R32); (6) the engine raises in the parent → the child is SIGKILLed at once (no acknowledgement wait) and the **original exception object** is re-raised, so every existing `except` chain dispatches as today. Slice 05 (worker), 06 (adoption). |
| R31 | **F3/F16** budgets | resolve; PM2 | PM2 (think gap = child turn only; 20 captured pre-relax members; load = 20 niced busy loops): child at the default 20 BLAS threads, max gap GFN2 7.35 s idle / 105 s loaded, UMA 16.96 s idle / 245.8 s loaded (the HF-13 OpenBLAS signature; loaded sweeps 27 and 42 min); child at 4 threads, max 4.46 s across GFN2/UMA, idle/loaded (sweeps 2:16 and 2:21); startup max 1.96 s. Rule `max(60, 20 × max gap)` rounded up to 10 s → **`inactivity_budget_s = 90`, `startup_budget_s = 60`** (TJ Q-PM1 A; module constants in the worker module, recorded per stall with `budget_kind` and `last_gap_s`). On a kill the watchdog writes the last request (coords, symbols, constraint payload, eta version) into the stall record so the next stall can be replayed (PM2: v0.6.0 kept none). Slices 05, 06. |
| R32 | **F12** stalls not cached | resolve | HF-13 is noise-triggered (10 of 13 identical runs pass; `evidence/v060-replan3/README.md`); PM2 replayed 10 captured TS1b_x exo pre-relax sets through the child with a watchdog: 0 stalls in 10 (P ≈ 0.07 at the 3/13 rate — weak, and confounded by code and input changes), so caching a stall as a completed row (ADR-0002 immutability) would freeze a noise event. A stall writes **no row**: the member/conformer is excluded for this run with its code and `OptimizerStallError` fields in the run's result and RunData; a rerun retries it. Old cached `PreRelaxTimeout` rows still replay. Slice 06. |
| R33 | **F18** cap counting | resolve | `max_pre_relax_timeouts` keeps its name and counts both `pre_relax_failed:PreRelaxTimeout` (old rows) and `pre_relax_failed:OptimizerStallError`; a test with one of each. `FALLBACK_MAX_PRE_RELAX_TIMEOUTS = 2` unchanged. Slice 06. |
| R34 | **F8/F22** conventions pinned | resolve; PM6; TJ Q-PM6 A | Transcribed from the primary papers TJ supplied (`evidence/v080-resolve/pm6/PRIMARY.md`, excerpts in `pm6/primary-excerpts/`, check `pm6/check_primary.py` exit 0): Kozuch & Shaik, Acc. Chem. Res. 2011, 44, 101 (10.1021/ar1000956) eqs 5–9, 11–12; Uhe, Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978 (10.1002/jcc.21669) eqs 2, 3a/3b, 5, Tables 1–3; Kozuch & Martin, ChemPhysChem 2011, 12, 1413 (10.1002/cphc.201100137) eq 16 (three-step δE) only. **Conventions:** ΔG_r < 0 = exergonic. δG′ = ΔG_r for every (T, I) pair where **the TS follows the intermediate** in the forward cycle, else 0 — assigned **by cycle position**, never by a bare index inequality: ACR prints `i > j` with step i = I₍ᵢ₋₁₎ → Tᵢ → Iᵢ, JCC prints `i ≥ j` with steps paired (Iᵢ, Tᵢ); the analyzer's `CycleSpec` order is JCC's (I₀, T₀, …), and a test runs the same cycle in both numberings and gets equal results. δE = T_TDTS − I_TDI if the TDTS follows the TDI, else + ΔG_r (ACR eq 9, JCC eq 5). X_TOF per ACR eq 12 / JCC eqs 3a–3b; the TS set and the intermediate set each sum to 1 (ACR p. 105, JCC p. 980), tested. Steiner & Reiher 2022 is not used. **Examples (inputs + `SOURCES.md` in `tests/unit/orchestrator/data/energetic_span/`):** (1) JCC Table 3 (8 steps; the cleanest; T = 323 K assumed from Table 1, marked `(to check)` for TJ); (2) JCC Tables 1–2 (5 steps, 323 K, ΔG_r −6.5 kcal/mol, TOF 530 h⁻¹, X_TOF to 2 dp); (3) ACR Figure 1 n = 6 (**TDTS before TDI**; energies from the figure's printed labels, E+ZPE, 298.15 K marked `(to check)`); plus Singh & Sunoj, J. Phys. Chem. A 2019 (10.1021/acs.jpca.9b04284) Table 1 path A δE 15.5 as a δE cross-check, excluding its two SI S2 entries that contradict its own equations (named). The papers print TOF, X_TOF and TDI/TDTS identity, not δE (except Singh). **Tolerance rule (measured, not guessed):** for each printed output, the test computes the analyzer's range over inputs perturbed by ± half their last printed digit and passes if the printed value, ± half its own last digit, overlaps that range (PM6: JCC Table 1 full TOF 524.5 vs 530; ACR Fig 1 TOF −12 %, ratio −6 %, all inside label rounding). **Identities:** one-step cycle analytic; on a constructed TDTS-before-TDI cycle with one dominant term `ln TOF_sos → ln TOF_span` within 1e-6 relative; cycle rotation leaves δE and TOF unchanged; ΣX_TOF = 1 per set. F22: `expm1` numerator, log-space TOF_sos, finite for \|ΔG_r\| 1e-6..100 kcal/mol. The PDFs are never committed; TJ confirms the transcriptions at Phase 3 (slice 16). Slice 03. |
| R35 | **F9** G9 bound and DFT gates | resolve; PM4 | `only_lowest_bool: true` for G9 (Q-B3 C names TS1a_n, a TS). DFT gates in v0.8.0 = convergence, one imaginary mode and the TS identity core (ADR-0047's GFN2 gate set); windows **reported** (G9; TJ's bounds at Phase 3). `hessian_method` recorded per Hessian call (initial and each refresh) in the `ts_opt` payload as a list. A DFT P-RFO failure → node `failed`, which fails G9 (stop-and-report). **PM4 (`evidence/v080-resolve/PM34.md`, M06-2X/6-31G(d) `cartesian_basis=True`, DF def2-universal-jkfit, grids 3, conv_tol 1e-10, 6 GiB capped scope):** UMA TS (eta P-RFO, 4 steps, ν −453.22 cm⁻¹) → DFT P-RFO seeded with its exact DFT Hessian (analytic, 80 s): converged in 4 steps, 0 refreshes, 218 s → DFT frequency 88 s, ν −380.42 cm⁻¹, one imaginary mode, `validate_transition_state` passed; reactants opt+freq 24 s and 8 s; **ΔG‡(1 M) = 16.86 kcal/mol** (Liu 17.742), |ΔE| TS vs Liu 3.5e-5 Eh; every command ≤ 219 s, RSS ≤ 1.66 GiB, own VRAM ≤ 1702 MiB (budget 6656 MiB); no cap kill, GPU OOM or CPU fallback. CPU path measured: FD Hessian 1865 s, so a CPU-only member (~4600 s) would approach the 5400 s timeout — stated limit. Projection: lowest member ≈ 6 min; a K-member ensemble ≈ K × 306 s, one member per command. `PRFOOptimizer.max_wall_time_s` defaults to 1800 s, so `ts_refine` sets it explicitly (5000 s) and records it. **Gate: PASS** — no PM4 TJ row; Q-B3 C stands as written. Slices 09, 15. |
| R36 | **F10** release both directions | resolve; PM3 | PM3 (`PM34.md`): in one process (`.venv-accept-uma` holds both stacks), UMA → release → PySCF and PySCF → release → UMA both pass on VRAM: each engine's own peak with the other released ≤ 860 MiB vs the 6656 MiB budget; weakrefs to engine, predict unit and model dead; CuPy pool 0 B after `free_all_blocks`; residual ~214–306 MiB CUDA context; torch keeps one 64 MiB allocation after a full UMA release (cause not found — recorded). **Host RAM binds:** UMA's model load after PySCF reached the 6 GiB cap (6.22 GiB max RSS, reclaim, no kill); UMA alone peaks ~5.1 GiB, DFT ≤ 1.7 GiB. Decision: no per-level child process. A plan that mixes a UMA level and a DFT level runs as **two commands on one store**: first with the opt levels only, then the full plan, where every UMA task is a cache hit, so the lazy engine rule (R47) never builds UMA in the DFT command. That uses the store-as-checkpoint (G5) and keeps each DFT command ≤ 1.7 GiB, inside the capped scope. A single mixed command is allowed only uncapped at the 12 GiB floor. Slices 08 (release), 15 (two-command ladder). |
| R37 | **F14** G_state | resolve | `G_state = G(node) + Σ countₖ·G(free speciesₖ)` at `energy_level_id`; each G carries its own `standard_state_correction_hartree` once (`core/thermo_models.py:86`). An intermediate's G is its species `ensemble_gibbs_hartree` (`core/ensemble_models.py:80`); a TS's is the pathway `G_pathway_hartree` (`core/selectivity_models.py:253`). G8's oracle has one free substrate and one free product with distinct prime G values, so a missing term changes δE. Slices 03, 08. |
| R38 | **F13** reactant priority | resolve | Binder refusal `reactant_priority_after_ts:<ts>:<species>` when a TS's `reactant_node_ids` contains a node of higher priority than the TS. Slice 07. |
| R39 | **F7** lock fd hazard | resolve; PM7 | PM7 (300 trials × N = 2, 6, real `ArtifactStore`): the in-file flock passed interference and SIGKILL tests but **failed F7 600/600**: closing the lock fd removed the holder's SQLite POSIX lock on the db file (`/proc/locks`). No corruption was seen (the WAL write lock is in `-shm`), but that SHARED lock still guards the last-connection checkpoint and WAL delete. The sidecar passed all three 600/600. Decision: sidecar (R22). Tests: the R22 acquire order, `StoreInUseError` < 1 s, SIGKILL release, non-inheritance (`get_inheritable` False; a Popen child does not hold it). Slice 08. |
| R40 | **F15** view safety | resolve | M12 registers `securitypolicyviolation` and asserts 0 in Chrome and Firefox (Playwright, as v0.7.0 M12), on stubs and on the real bundle; non-zero canvas bounding box; rendered node count = `len(network.nodes)`. Sink scan: **forbidding** for eta's own JS; for `cytoscape.min.js` the hits are **recorded and reviewed** in `SOURCES.md` (PM5 `sinks.txt`: lodash's `Function("return this")` global fallback, `new Blob` image export, one `createElement("style")`, licence-comment URLs; 0 network sinks) beside the runtime zero-violation evidence. No Cytoscape extension is vendored; no element data key is rendered as HTML (test with a hostile label). Slice 12. |
| R41 | **F17** two Tier 4 inputs | resolve | G10 uses `tests/e2e/data/e2e5/t4_endo_exo_unmapped.yaml` (selectivity, no rule) and `t4_mapped_selectivity_pruned.yaml` (`pruning_rule:` at line 64). Slices 13, 14. |
| R42 | **F19** blast radius | resolve | Measured: `impact --nodes eta_rxncat_optimize` → enumerator, integration, mapping, optimize, selectivity, species_runner. Enumerator and integration are flagged for audit (descriptions compressed in slice 01); conformers is not in the radius. `lore_refs` adds ADR-0053 and ADR-0066 (the temp-cwd clause moves into the child). Slice 01. |
| R43 | **F20** load generator | resolve | Loaded measurements use `nproc` × `nice -n 10 python3 -c 'while True: pass'`, PIDs recorded and killed. No apt installs. Slices 05, 14. |
| R44 | **F21** test seam | resolve | `run_plan(plan, store)` has no test flag. The harness passes a private keyword-only `_engine_factory` (documented test-only, underscore, not in `__all__`) that can count calls and raise a kill. Slice 08, 10. |
| R45 | Lead input 1: GPU Hessian routing | resolve; PM4 step 6 | `HessianClass` gains `cartesian_basis: bool` (5-tuple); every row of `docs/prd/v0.2.0/evidence/pyscf-gpu-support.json` without the field is `cartesian_basis: false`; `gpu_ks_hessian_class` reads `stage.options.get("cartesian_basis") is True`. With `cartesian_basis=True` on CUDA a KS Hessian is analytic only for a recorded `cart=True` class; otherwise FD of GPU analytic gradients. **PM4 step 6 (`PM34.md`):** at M06-2X/6-31G(d) Cartesian d (class RKS, no solvent, no ECP, grids 3), analytic vs FD measured exactly as the support record was (FD of grid-response gradients, conv_tol 1e-11, 0.005 Bohr): max |ΔH| **1.21e-4** > the record's 1e-4 (7 of 2916 elements above; ν_imag −426.94 vs −426.73, |Δν| 0.46 cm⁻¹). eta's own FD path takes gradients without grid response and is worse (2.5e-3 vs analytic, ν off 5.3 cm⁻¹). **TJ row `qitem-20261129020245-e7ee95b660331544` (Q-PM4H), compiled with the recommended A:** record this one class with `cartesian_basis: true`, its measured 1.21e-4 and a per-class limit of 2e-4 TJ approves; all `cart=False` routes unchanged; eta's FD-without-grid-response is a stated known issue. B (strict, plus grid-response FD with an engine version bump) or C (strict, FD as is) change slice 04 only; slice 04 records the answer first. Routing stays runtime and unkeyed (ADR-0018). `tests/unit/engines/test_gpu_hessian_record.py` still checks record ↔ table. Slice 04. |
| R46 | Lead input 3: README standard | lead / TJ 11-27 | The verdict slice adds the v0.8.0 pitch bullet (the last bullet equals the project version), one `### … (v0.8.0)` subsection under `## ✨ Features`, and the bold v0.8.0 Built line, in the shape `tests/unit/test_identity.py` pins. The HACF v0.6.9 shared README checker is not installed, so it is not adopted here. Slice 17. |
| R47 | **F23** lazy engines | resolve, amended by R59 | An engine is constructed at the first cache miss of its level group; an all-hit rerun constructs none (fake engine with a counting constructor; G3 and G9's all-hit rerun touch no GPU). Keys come from `Engine.keying` without construction (R59). Slice 08. |
| R49 | TJ citation rule (lead input 6) | TJ; lead placement | **README:** `### References` under `## 🙏 Acknowledgements` (the eight pinned `##` sections and their order in `tests/unit/test_identity.py` stay unchanged). Each entry: authors, title, journal, year, volume, pages, DOI, and one line on what eta uses it for. **Start with** the energetic-span sources PM6 read (R34 has the DOIs): Kozuch & Shaik, Acc. Chem. Res. 2011, 44, 101; Uhe, Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978 (AUTOF); Kozuch & Martin, ChemPhysChem 2011, 12, 1413 (three-step δE); Singh & Sunoj, J. Phys. Chem. A 2019 (δE cross-check). Steiner & Reiher 2022 is not used, so not cited. DOIs and pages are taken from `evidence/v080-resolve/pm6/PRIMARY.md` and the papers' own first pages. **Retro-cite v0.1.0–v0.7.1** what eta's methods, parameters or oracles actually come from — GFN2-xTB, MACE-MP-0, UMA/eSEN (OMol25), PySCF and GPU4PySCF, M06-2X and 6-31G(d), ALPB/ddCOSMO/PCM, geomeTRIC/TRIC, ETKDGv3, the quaternion superposition (ADR-0029), quasi-RRHO/thermochemistry conventions (ADR-0026), P-RFO, Liu/Houk 2013 (Tier 3/4 fixtures), the B3LYP reference in `tests/e2e/data/reference/**/SOURCES.md`, and any dataset — sourced from CHANGELOG, docstrings, DISCREPANCIES, `SOURCES.md` files and lore, never from memory. **Accuracy:** a detail not confirmable from a paper or a repo source is written `(to check)` and listed in the slice's handoff for a `question-for-tj` row; nothing is invented. The nMap paper (Mustard, Wender & Cheong, ACS Catal. 2015, 5, 1758, 10.1021/cs501828e) is already in `## 🙏 Acknowledgements` as the conserved-core model eta builds on, so References lists it with that use line; the nMap and Eta_Scripts code is never opened (clean room), and nothing eta did not use is cited. **Test** `tests/unit/test_references.py`: every DOI (`10.\d{4,9}/\S+`) in tracked `**/SOURCES.md`, `docs/**/*.md`, `tests/e2e/**/*.py`, `tests/integration/**/*.py` and `src/**/*.py` appears in README References; every References entry has a DOI or `(to check)`; it fails on a gap. **Integration/E2E docs and tutorials** cite again the papers whose numbers or equations they check (slices 03, 13, 15, 16 add theirs). **Copyright:** cite and paraphrase; no figures, no long passages; the PDFs are never committed. Slice 01 (README, test); every later slice adding a paper adds its entry; slice 17 reruns the check. |
| R48 | GPU E2E order | resolve (RT §3) | Tier 4 GFN2 → Tier 4 UMA → HF-13 UMA (slice 14) → DFT (slice 15). Each engine command separate; DFT starts only after the host check shows no eta/UMA process. Slices 14, 15. |
| R50 | Replan 1: infinite selectivity ratio (slice 02 audit item 7) | resolve; applies TJ Q-71b A | `SchedulerRun` floats are finite, except `selectivity.ratio`, which may be +inf and is written as `"Infinity"` and read back as inf (v0.7.1 R38, TJ Q-71b "A: save as \"Infinity\"", ADR-0065). v0.6.0 R27 gives +inf on a ratio overflow (`orchestrator/selectivity.py:142-143`), so refusing it loses a valid fully selective run. NaN, −inf and every other non-finite float stay refused. Slice 02 drops `_check_finite_ratio`, adds a JSON serializer on `SchedulerRun.selectivity` like `RecordSelectivity._infinite_ratio` (`review/run_data.py:221-246`), and tests the round trip; slice 08's canonical record and `result_projection` carry it. Slices 02, 08. |
| R51 | Replan 1: where the closed codes are raised (slice 02 audit items 1, 5 → slice 07) | resolve | A validated `RunPlan` already refuses five closed defects as a pydantic `ValidationError` (slice 02's validators): `unbound_node`, `unknown_level`, `cycle_not_alternating`, `cycle_unknown_node`, `ts_binding_missing_rank1`. So `load_run_plan` checks those five on the **raw mapping** (after `graph_path`/`seed_xyz` are resolved and embedded, before `RunPlan.model_validate`) and raises `PlanBindingError(code)`; `bind_plan(RunPlan)` raises the rest (atom order, charge, composition, reactant priority, R52's duplicates). A `RunPlan` built in Python gets the pydantic `ValidationError` for the five, by design. Any other schema or structure defect (a wrong type, an unknown template, a binding to a missing node) is a `ValidationError` from `load_run_plan`, not a code. Rejected: `bind_plan` taking the raw mapping (it would duplicate model validation and leave `bind_plan(RunPlan)`, the scheduler's input, without a typed signature). Slices 07, 11. |
| R52 | Replan 1: duplicate ids (slice 02 audit item 5) | resolve | Three closed codes, raised by `bind_plan`, since a validated `RunPlan` admits them: `duplicate_level:<id>` (two `levels[*]` share an id: references become ambiguous), `duplicate_cycle:<id>` (two `cycles[*]` share an id: they collide in `SchedulerRun.cycles: dict`), `duplicate_binding:<node>` (two `TSBinding`s for one node, or two `SpeciesBinding`s for one `(node, template, component)`: `BoundPlan` is keyed per node, so one would be dropped silently). Slices 07, 11. |
| R53 | Replan 2: ΔG_r on an early refusal (slice 03 audit item 5) | resolve | `EnergeticSpanResult.delta_g_rxn_kcal_mol` becomes `FiniteFloat \| None`. It is None exactly when the analyzer refused before a finite ΔG_r existed: `missing_state:<node>`, and `non_finite_result:<cycle>` from a non-finite input G or a non-finite ΔG_r. Every other result, refused or not, keeps its finite ΔG_r (`composition_mismatch`, `not_exergonic`, and a `non_finite_result` from a relative G after ΔG_r was computed). Core adds a validator: None requires `refused_reason` to be set. Rejected: keeping 0.0 and having readers check `refused_reason` (0.0 is a real value meaning thermoneutral, so the record would carry a false number that every reader of the JSON, the RunData `cycles` section and the view would have to know to ignore). Slice 08 makes the change in core and in slice 03's analyzer (both closed slices' files, inside slice 08's touches); slice 11's `cycles` section carries the null. Slices 08, 11. |
| R54 | Replan 2: `analyze_cycle` signature (slice 03 audit item 1) | resolve | §5 "Functions" now shows the signature slice 03 built: keyword `composition_by_node`, `energy_level_id`, `temperature_k`, `thermo_config`, `sink_node_ids=()`; `temperature_k` must equal `thermo_config.temperature_k`. Slice 08 passes all of them (NOTES.md field note). Slice 08. |
| R55 | Replan 3: a second functional for the Cartesian-d class (slice 04 audit residual) | TJ ("Measure a 2nd functional", relayed by the lead on row `qitem-20261129043311-aa53fcfae8eb33c4`); resolve places | Slice 04's one `cartesian_basis=True` class rests on one functional (M06-2X/6-31G(d), 1.21e-4, TJ limit 2e-4) yet routes every functional. Resolve measures B3LYP/6-31G(d) Cartesian d on the same TS and geometry by PM4 step 6b's method (PM4 step 6c, `PM34.md`, under the capped-scope GPU rule). **Keep** if max \|ΔH\| ≤ 2e-4: the record gains the B3LYP row with limit 2e-4 and TJ's approval, and the class is unchanged. **Restrict** otherwise (compiled default for the follow-up TJ row): the row is judged at 1e-4, and `HessianClass` gains a sixth field `xc` (None for every spherical class, whose routes stay unchanged; the lowercase functional for a cart class), so only M06-2X is analytic at Cartesian d. M06-2X stays analytic under either outcome, so slices 09, 13 and 15 are unaffected in method. Placed as an added slice 18 (slices 05–08 do not touch the GPU engine), and slice 09 depends on it. Slice 18. |
| R56 | Replan 4: thread count and converged results (slice 05 audit, thread finding) | resolve (lead view: accept and document) | **Accepted and documented; no key change.** The worker's 4 BLAS threads (Q-PM1 A) can change a converged result against an inline run at the parent's host threads, up to a different minimum on a soft constrained case (R6's measurement). This is not new nondeterminism: inline already depended on the host thread count, unkeyed, and the worker makes geomeTRIC's linear algebra independent of the parent's threads (the engine still runs in the parent). After slice 06's flip a store can hold inline@host rows and worker@4 rows under one key; a row's provenance is readable: a worker result records `worker_blas_threads` (4) among its options, an inline result has no such field. **Documented** in slice 06's CHANGELOG `[Unreleased]` "Changed" entry and carried by slice 17 into `[0.8.0]` and the README. **Comparisons against inline-produced references** (v0.6.0 promoted fixtures, resolve's PM measurements): the run records the parent's thread setting; a value outside its bound is attributed before it is called a regression. Rerun that unit inline with the parent at host threads and inline with the parent at 4. If inline@host reproduces the reference and inline@4 reproduces the worker value, the difference is **thread-attributed**: stop and report all three values to the lead (TJ decides at Phase 3; never waved through, and the bound is never widened). Otherwise it is a regression. Rejected: keying on thread count (a key change, barred by slice 06's negative space and it would orphan every cache), or pinning the parent to 4 threads (it changes engine results eta did not measure). Slices 06, 14, 15, 17. |
| R57 | Replan 5: stall-aware readers (slice 06 audit item 6) | resolve | Slice 06 (b874417) left a stall uncached (R32). A stalled sample keeps `SampleKeys.pre_relax_key` but has no store row, and `TSEnsembleRun.stalls` records it. The **stall codes** are `pre_relax_failed:OptimizerStallError`, `graft_pre_relax_stall`, `optimizer_worker_died` and `optimizer_stall`. Every reader that counts or looks up stalls handles both the old timeout codes (`pre_relax_failed:PreRelaxTimeout`, `graft_pre_relax_timeout`) and the stall codes, and accepts a stalled sample's missing row. **Slice 11:** `export.py`'s missing-row entry gains an optional `missing_reason: Code \| None = None` on `TrajectoryMissing`, set to the stall code when the record excludes that sample for a stall. This is an additive optional field: no Literal gains a member (R27), and the v0.7.0 lenient reader ignores it. **Slice 13:** `tests/e2e/v070.py` (:413 assert, :415 and :680 counts). **Slice 16:** `acceptance_record_v080.py` counts both. The v0.7.0 writer `acceptance_record_v070.py` is historical and stays byte-unchanged, so its record still regenerates identically. Slices 11, 13, 14, 16. |
| R58 | Replan 6: Tier 4 parity gaps (slice 07 BLOCKED report) | resolve (lead view A on each) | Measured offline by the builder: the reactant `SpeciesSpec`s and the conformer, opt, pre-relax and ts_opt keys are equal where a start exists. Three gaps remain. **(1)** `TSSpec.reference`/`reference_map` are report-only and unkeyed, and slice 02's closed `TSBinding` has no field for them. Parity covers every other field, and these two are the stated exception. A model change was rejected: it would reopen a closed contract for unkeyed data. **(2) Starts:** the call is `harness_to_plan(path, engine, *, starts=None, conformer_options=None)`. The endo start is the per-engine `m1_relaxed` fixture state. The exo start is relaxed on the engine at run time, so the offline parity takes the supplied pure graft, labelled, and slice 14 relaxes the real exo start as the harness does and runs that. Rejected: recording a relaxed exo start (it needs an engine run and TJ's promotion before slice 14 runs the real thing). **(3) P1b_x conformer options** (`n_embed=10, seed=42`, hardcoded in `t4.py` `run_mapped_pair`) become caller-passed plan data. Slice 13's plans state them with a citation, and no fixture changes. **Member gates** are a callable, not plan data: slice 08's `member_gates_for(level)` ports `t4.py:90`'s Q-TJ4 A rule, with an equality test. **Updater:** the fix round runs `hypergraph_updater.py --from-diff 5b2764e --apply` once more after its code commit, without `git restore` (the first run is committed), and discloses it. Slices 07, 08, 13, 14. |
| R59 | Replan 7: lazy engines need keying without construction (slice 08 BLOCKED report) | resolve (lead rec A) | R9/R47 stand as written. The runners build an engine before their first lookup, but they read only `stage` and `identity` there, and every identity input is a library version, a file hash or `xtb --version`. None needs a loaded model or the GPU. So **A**: `Engine.keying(stage, **runtime) -> (stage, identity)` on every engine reproduces today's values without loading anything. Fairchem and MACE hash their checkpoint and reference files without loading them, which keeps content pinning. Checks that need the model still run at construction on the first miss. A private, scoped `ContextVar` provider in `species.build_engine` hands every runner in a level group one shared `LazyEngine`, which constructs on its first `evaluate`. Outside the scheduler, `build_engine` is unchanged. `_engine_factory` is `Callable[[StageConfig], type[Engine]]`, and a fake engine supplies `keying`. No stage key, identity value or public runner contract changes. Rejected: **B**, a scheduler-only proxy (an all-hit rerun would still load UMA and touch the GPU, breaking R36's mixed UMA/DFT premise and G9's all-hit rerun, and it patches a global); **C**, an identity recorded beside the store (false hits against content pinning). Every engine's identity is reproducible without construction, so no engine needs a construct-on-miss exception and no TJ row is needed. Slice 08 (touches widened to the engines and `species.py`). |
| R60 | Replan 8: two missing plan inputs and five scheduler readings (slice 08 second BLOCKED report) | resolve (lead A on both blockers) | **Candidate:** `RunPlan.candidate: EnumeratedCandidate \| None = None` (core model, additive), set by `plan_from_candidate`. The scheduler passes it to `run_ts_with_fallback` unchanged, for each TS node whose templates are the candidate's grafts (ids ending `__<candidate_id>`). Validator: `status == "ok"`, and `plan.graph`'s node ids in order and its edges equal `candidate.graph`'s, and each such TS node equals `candidate.graph`'s node. Rejected: the generic rank walk for every TS node, which silently drops v0.7.0's graft clash check, guarded pre-relax and face check. **Selectivity kind:** `RunPlan.selectivity_kind: SelectivityKind \| None = None`, required exactly when the graph's TS nodes carry ≥ 2 distinct `pathway` labels (the scheduler then scores selectivity, and typed rules need that result), and refused otherwise. `harness_to_plan` passes the YAML's `selectivity.kind`. Rejected: hard-coding `de` (invented), and a field on the graph or rule (changes ReactionGraph schema 1, G1). **Readings settled:** (a) `energy_level_id=None` with cycles means the last refine level, else the last opt level, recorded in each `EnergeticSpanResult.energy_level_id`. (b) Each opt level runs from the **bound seeds and template starts**, not from level k−1's geometry. Starting from the previous geometry is R15's `reoptimize`/`ts_refine` (TJ Q-B3 C), and keeping one seeded path keeps level keys independent of earlier results. A node not computed at k−1 is `skipped_upstream` at k, and each level walks templates by rank. (c) `optimizer_options` reach only the optimizer the level names, through the runners' existing arguments, so they enter keys by the existing `opt.` prefix (`species.py:11`). No new key path. (d) A level group is a maximal run of consecutive tasks at one level, released on a level change. (e) Per-stage metrics come from a pass-through `ArtifactStore` subclass that records get/put and changes no row, key or transaction, and engine calls are attributed to the last stage looked up. No reading changes TJ-decided science. Slice 08 (touches widened to `orchestrator/run_plan.py` and `tests/e2e/plans.py`). |
| R61 | Replan 9: the scheduler records what the exporter needs (slice 11 BLOCKED report) | resolve (lead rec A) | **A.** `SchedulerRun` lacked node kind, tier and pathway, edges, per-sample keys, ensembles, species keys and dispositions, full engine identities and stall budgets, and the store cannot supply them (stalls write no row). So: (1) a **new slice 19** (after 08, before 09 and 11) adds `TSUnitRecord`, `SpeciesUnitRecord`, `SampleKeyRecord`, `FrequencyDispositionRecord` and `StallRecord` and three additive `SchedulerRun` lists, filled by the scheduler on hits too, with identities from keying (R59). Species stall fields are kept in `species.py` (still uncached, R32). `result_projection` ignores the three lists, so G4, G10 and slice 10 are unchanged. (2) Slice 11's exporter becomes `export_scheduler_run(run, plan, store)`. It refuses a plan whose sha256 ≠ `run.plan_sha256`, builds a `RunRecord` in memory from `run` + `bind_plan(plan)`, and reuses `export_run_data`, so the per-node content is v0.7.0's. (3) The network carries `g_hartree_by_level` and no `g_rel_kcal_mol_by_level`: there is no network-wide reference state across stoichiometries, and cycles carry relative energies. (4) Slice 09 fills the records at refine levels. Rejected: **B** (network, cycles and run_summary only), which guts slice 16's Phase 3 content, TJ's gate; and **C** (replaying runners), which is fragile and would rerun uncached stalls. Slice 11's split is not allowed. Slice 16 states the page's three small differences from v0.7.0. TJ reviews the same content, so there is no TJ row. Slices 19, 09, 11, 16. |
| R62 | Replan 10: the projection and stale worker dirs (slice 10 audit, items 1 and 2) | resolve (lead B on item 1) | **(1) B.** With a TS fallback, two separate stores gave unequal `result_projection`s only at `nodes.<ts>.fallback.attempts[*].wall_time_s` (0.000181 vs 0.000177 s), because the projection copied `nodes` whole. The projection now drops each attempt's `wall_time_s` (the `timings` rule), so G4 holds whether a template fell back or not. No other projected field is a measured time (selectivity, pruning, cycles and task fields read at `a9f91c4`), and a guard test refuses one. `SchedulerRun` keeps every wall time. Slices 11, 12, 13 and 16 never read the projection. Slice 14's two-store comparison relies on it, so slice 14 depends on slice 20. **(2) Sweep, not a known issue.** A SIGKILLed parent leaves its own `eta-geometric-worker-*` `TemporaryDirectory` (`worker_client.py:102`; no process survives). The root becomes `eta-geometric-worker-<pid>-*` with an `owner.json` (pid, boot id, pid namespace, start ticks). Once per process, before the first job, a dir directly under the same `$TMPDIR` is removed only when it is a real dir owned by this uid, its marker matches the name, this boot and this namespace, and its owner process is gone or its pid was reused. An unmarked dir, a live owner (a concurrent run), another user's dir, a symlink, or anything unreadable is kept. The rule can leave a dir behind but never removes a live one. Rejected: CHANGELOG known issue only, because the rule above is safe and small. New **slice 20** (after 10, before 14). Slices 20, 14. |
| R63 | Replan 11: exporter id collisions (second slice 11 block) | resolve (lead rec A/A) | R61's mapping collided in `export_run_data`, on two points. **(Q1)** The rule "one `RecordRun` per `ts_units` entry" fails because the scheduler writes one unit per attempted template, so any fall-through raises `duplicate run`, as do two TS nodes on one pathway. **A:** one `RecordRun` per (TS node, level), merging its units: every attempted template's samples (each with its `template_id`), the chosen template's ensemble and stall cap (null ensemble and any-unit stall cap when nothing was chosen), and the shared fallback (units must agree). That is v0.7.0's per-node content. The id adds `\|<node_id>` only when a pathway has more than one TS node with units. **(Q2)** A single-component node's `species_id` is its node id for every template, labels repeat, and `ts_id` is unique only per node. **A:** keep an id when every entry using it has an equal label and state; otherwise qualify it as `<species_id>@<node>.<template>.<component>` (TS: `<ts_id>@<node>`). Runs and endpoints use the same id. Rejected: one run per unit (Q1 B; not v0.7.0's view), and always-qualified ids (Q2 B; ids would differ from the plan's for no reason). The builder's defaults are confirmed:<br>• `cache_hits` counts stage keys of `cached` tasks, a lower bound, and the schema says so.<br>• `RecordSelectivity` comes from `run.selectivity` at `energy_level_id`'s engine, with `dG_dagger` null.<br>• Pruning reasons become Codes: `no_valid_member:<p>`, `ddG_dagger_above_threshold` or `ddG_dagger_not_above_threshold`.<br>• Network nodes are keyed `id`; edges carry `source`/`target` only.<br>• A graft stall has null budget fields.<br>• The v0.7.0 unit-walk test is tightened (suffix stripping plus new unit suffixes; nothing loosened). The page TJ reviews is unchanged, so there is no TJ row. Slices 11, 16. |
| R64 | Replan 12: the refinement chain (slice 09 audit item 3a; TJ) | TJ "A: latest changed geometry (Recommended)" (advisor relay 15:35Z 11-29, row `qitem-20261129142059-a86c471facdef32c`) | **The rule.** "Previous level" is a node's latest earlier refinement that changed the geometry (`ts_refine`, `reoptimize`), else the last opt level. Every kind starts from it, and a `single_point` passes it on unchanged. So in [ts_refine@L1, single_point@L2, ts_refine@L3], L2 runs on L1's TS and L3 starts from L1's TS. A single point's correction is the producing level's (the TS path already reads it from each sample's frequency row). A species single point after a `reoptimize` replays that `reoptimize`'s spec, so its rows hit. **Code today** (`scheduler.py` `_Node.previous`; every outcome's geometry stored in `refined`) starts L3 from the opt TS, as R15 was written. **Keys.** Only plans where one node has a `single_point` together with a changer change. Every other plan keeps byte-equal keys. No v0.8.0 E2E plan has that shape: the DFT ladder is reoptimize plus ts_refine on different nodes. **Placement:** new **slice 21** (after 09). Slice 15 depends on it, so the DFT candidate comes from the final code. Slice 09's U1 and overlap refusals are unchanged. There is no Phase 3 page effect, because no reviewed plan has the shape. Slices 21, 15, 16. |
| R65 | Replan 13: slice 11 audit carries (pruning code, CLI optimizer errors, slice 16 notes) | resolve (lead lean on item 2) | **(1) Pruning code.** R63's "above only when nodes were pruned" mislabels a gap above the threshold with nothing prunable. The audit reproduced it: gap 3.9998 > 1.5 exported as `not_above`. The new rule follows the decision's own branch (`selectivity.py:248`): `no_valid_member:<p>` is kept; otherwise `ddG_dagger_above_threshold` iff `ddG_dagger_kcal_mol > threshold_kcal_mol`, else `ddG_dagger_not_above_threshold`. `pruned_node_ids` says whether anything was pruned. There is no new code value. `reason_code` is a `Code` pattern, not an enum, and the shipped v0.7.0/v0.7.1 readers ignore the optional `network` key (audit loader check), so ADR-0049's version rule is not engaged. Rejected: a third code, which adds a value for a fact `pruned_node_ids` already carries. **(1b)** The ddG‡ gap is matched by engine identity, so `export_scheduler_run` clears it on candidates not at `energy_level_id`; the v0.7.0 path is unchanged. Both go to **slice 12** (now touching `review/export.py`, `run_data.py` and the schema). **(2) CLI.** `eta-rxncat run` maps every `OptimizerError` to `error: optimizer_error:<Type>`, exit 1, codes only (the R51 style). `run --out` passes `TRAJECTORY_BYTE_BUDGET` like `bundle`. Rejected: documenting a traceback as an engine abort. Both go to **slice 20** (now touching `cli.py`). **(3) Slice 16** bundles the budgeted `run_data.json` as written, states the strides, and checks that only energy-level candidates carry a gap. Slices 12, 20, 16. |
| R66 | Replan 14: cycle state order and Cytoscape bundling (slice 12 BLOCKED report) | resolve (lead A on item 1, B on item 2) | **(1) A.** `CycleResult` had no ordered state list, and canonical JSON sorts dict keys, so the ring's "cycle order" was lost (in memory `[I1, T1, I0, T0]`, from bytes `[I0, I1, T0, T1]`). The fix is an additive optional key, `state_keys: list[Name] \| None`. It holds the plan's states in order, keyed by the rule `g_rel_kcal_mol_by_state` already uses (`energetic_span._state_keys`: the node id, `@<position>` on a repeat). `export_scheduler_run` fills it from `plan.cycles`, on refusals too, since the plan always has the states. A validator checks that the keys are unique and that every `g_rel`/`x_tof` key is among them. The schema is regenerated and the version kept (ADR-0049); v0.7.x readers ignore the key. Without it (an older document), the table lists keys as stored and the view draws no ring. Rejected: **B** (order from edges; edges need not follow the cycle) and **C** (sorted order; misdraws the cycle TJ reviews). **(2) B.** The Cytoscape files and their script tag are bundled only when `network` is present. A v0.7.0 document keeps v0.7.0's file set and `index.html` bytes. Only `eta-view.js` grows, and it is read from the package, not pinned, so `tests/e2e/review_v070.py` stays unchanged and valid. Slice 12 updates `LAYOUT`, `PINNED_SHA256` and `IN_PINNED_ONLY` (`Float32Array` is in both libraries) inside its touches. Rejected: **A** (always bundle), which widens slice 12 into the v0.7.0 harness and changes every past bundle's file set. Slice 16's v0.8.0 harness treats both Cytoscape files as vendored (7 files with a network). No Phase 3 page change, since the ring shows the true order, so there is no TJ row. Slices 12, 16. |
| R67 | Replan 15: the HF-13 start, the DFT plan's two commands, and the ΔG citation (slice 13 report and audit) | resolve (lead B on item 1) | **(1) B.** The committed `hf13_ts1b_x_graft.uma` plan starts TS1b_x from the unrelaxed pure graft. The v0.6.0 replan-3 runs that stalled started from `t4.grafted_exo_start` (UMA, core `[1,2,3,5]`, maxiter 200), so G11 would test a different input. Slice 14 reuses the UMA exo start it already relaxes for the Tier 4 pruned run (no extra heavy command), builds `plans.hf13_plan(starts={"exo": …})` (a new optional argument in R58's pattern; the default is byte-equal to today's plan, and slice 14 now touches `tests/e2e/plans.py` for it alone), and runs that plan × 13. The committed file stays as the offline pure-graft input. **The cure holds** when every command has no timeout and the run completes, and either there are 0 stalls or each stall is killed within budget and recorded as an uncached failure (a code, a `StallEntry` with its last request, no store row), with the run carrying on. Rejected: **A** (the committed plan as is), which never shows the cure on the input that stalled, and recording the relaxed state (R58). **(2)** ADR-0073 (PROPOSED) runs a mixed UMA/DFT plan as two commands. Slice 15 already did so under R36 (UMA opt levels, then the full plan on one store, then the all-hit rerun), and now cites it. **(3)** Reported ΔG values use quasi-RRHO, so slices 16 and 17 re-cite Grimme 2012 (`10.1002/chem.201200497`, already in README) wherever they show ΔG, ΔG‡ or ΔΔG‡ (R49; TJ's rule). There is no page change, so there is no TJ row. Slices 14, 15, 16, 17. |

### Lead inputs (placement)

1. **GPU Hessian routing** (v0.7.1 slice 08 field note; CHANGELOG [0.7.1]) → R45, slice 04, a guard
   built before the refinement slice; PM4 step 6 decides whether a `cart=True` class is recorded.
2. **v0.7.1 carry-forwards** → §5 "Carry-forwards".
3. **README standard** → R46, slice 17.
4. **Heavy-run rule** → §5 "Heavy-run rule", in full.
5. **Lore** → §5 "PROPOSED lore": supersede proposals only where Q-B1 A changes a CANON node.
6. **TJ citation rule** (lead row `qitem-20261128033055-a43f3094ac74ae35`) → R49: slice 01 (README References, retro-citations, the test), each paper-adding slice, slice 17's rerun.

### Carry-forwards (placement)

| Item (source) | Placement | Reason |
|---|---|---|
| `tests/e2e/v070.py` `checked_record_text` refuses a non-finite ratio; docstring says "written as null" (CHANGELOG [0.7.1]) | slice 13 | It owns `tests/e2e/**` and reads records; the fix is "Infinity" per ADR-0065. |
| `tests/e2e/t3.py` `GFN2_REPORT_ONLY_FIXTURE` between `ENERGY_SOURCE_BOUND_KCAL_MOL` and its docstring | slice 13 | Same file area; one-line move. |
| R44 scanner residuals (`builtins.getattr`, objects returned by eta calls, non-constant names, other patcher routes) | **deferred** (next quality release) | v0.8.0 adds no mock-sensitive integration test; scanner hardening is test-policy work. |
| `_ts_recipe`/`_member_gates` live in `tests/integration/test_seams_ts_gfn2.py`, not `conftest.py` | **deferred** with R44 | No v0.8.0 slice imports them. |
| Multi-site forming bonds; `+` in library entry ids | **deferred** | v0.7.1's reasons stand; no v0.8.0 plan exercises either; `plan_from_candidate` keeps the `EnumerationPlan` contract. |
| R14 mace import-order limit | **deferred** (stated limit) | v0.8.0 runs no MACE; mlip-mace ⟂ mlip-uma envs (ADR-0010). |
| `PLAN_VERSIONS` in `tests/unit/test_identity.py` lacks v0.10.x | **deferred** to before v0.10.x | Not needed until a v0.10.x version exists (lead). |
| `run_selectivity` priority 1 vs priority-2 TS nodes (R35) | slice 08 (R7) | The scheduler owns the join. |
| geomeTRIC temp-dir leak / partial step mark under a deadline (R41) | slice 06 | The deadline is deleted; the child owns its cwd. Slice 06 tests both cases are gone. |
| `PotentialResult` floats / shallow freeze (R15) | kept for the v1.0 review | Unchanged. |
| Review page red frequency-failure box | **deferred** (TJ's call) | Unchanged. |

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

- **ADR-0067** (supersedes ADR-0048, ADR-0051, ADR-0024): geomeTRIC runs in a child process driven
  through the same lower-level API, under an inactivity watchdog; stalls and worker deaths are not
  cached; the stall cap stays (k = 2, reports) and counts stalls and old timeouts. R3–R6, R29–R33.
- **ADR-0068:** `RunPlan` beside schema 1; the task DAG is not the reaction graph; the store is the
  checkpoint; result projection; the run lock. R1, R2, R22, R24, R26, R28, R39. Supersedes ADR-0002 (restated; only the sidecar lock file is new).
- **ADR-0069:** scheduler order, gate level, engine lifecycle (lazy, released incl. CuPy), species
  fallback table. R7–R10, R36, R47.
- **ADR-0070:** energetic-span conventions as transcribed, mass balance, G_state, off-cycle reporting.
  R12–R14, R34, R37.
- **ADR-0071:** RunData v1 additive network/cycles/run_summary sections and the vendored Cytoscape.js
  3.35.0 read-only view under the unchanged CSP (refines ADR-0049, which named Cytoscape.js a
  candidate). R16–R19, R27, R40.
- **ADR-0072:** the GPU KS Hessian route is keyed on `cartesian_basis` (refines ADR-0041 and the
  ADR-0018 support record). R45.
- **ADR-0073:** DFT refinement in v0.8.0: lowest-member `ts_refine`, GFN2-style gates at DFT with
  windows reported, `hessian_method` per call. R15, R35.

**Proposed master-plan changes** (recorded in the PROPOSED nodes; `PRDs/` untouched): v0.7.1 (new
quality point release, done); v0.8.0 title "… & Read-Only Network View" with the out-of-process
optimizer, `RunPlan`, `eta-rxncat run` and DFT TS refinement on TS1a_n; the v0.10.x catalyst-family
stage as TJ decided.

### Heavy-run rule (normative for slices 05, 06, 09, 13–16 and their audits)

- **Blocking host check before each GPU/engine/E2E command**, as a separate call (read, then
  launch) or a loop that exits non-zero — never echo-then-run. Script:
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/hostcheck.sh <out> <floor>`; its output stays in
  the proof. Checks: `nvidia-smi` shows no other compute process; `MemAvailable` ≥ the floor; `ps`
  shows no other eta E2E/pytest/xtb and no process from any rig (metis counted) with nice < 10 using
  ≥ 100 % CPU or ≥ 2 GiB RSS. A niced (≥ 10) job may run alongside and is logged.
- **Floors:** **12 GiB** for any UMA, GPU or DFT command. The v0.7.x **4 GiB** floor applies only to
  CPU GFN2 small or cache-hit runs (unit and Tier X integration commands); it is never used for an
  E2E unit command.
- **Capped-scope option for DFT commands** (lead ruling `qitem-20261128080807-7749eb32618dd4ba`, used for
  resolve's PM3/PM4): `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 --quiet timeout
  <T> /usr/bin/time -v <command>`, written as a script and run as its own call; with the cap the
  MemAvailable floor is **8 GiB**; the rest of the host check is unchanged. A cap kill (exit 137 or an
  OOM kill in the scope) is a measured result ("does not fit in 6 GiB host RAM") with its peak RSS and
  stage, reported to the lead and never retried larger. GPU (lead amendment 08:09Z): the host check
  requires no GPU compute process (the desktop's ~1.96 GiB is display memory, not compute); free VRAM
  is recorded before each command and the sampled peak against ADR-0008's 6,979,321,856 B budget; a
  GPU OOM or eta's VRAM-budget CPU fallback is a measured result like a cap kill — recorded, never
  retried larger, and if it decides Q-B3 C's fit it goes to TJ as numbers. Slices 09 (if it runs a DFT check), 14 and 15
  may use it under the same terms; each command records peak RSS and the sampled GPU memory peak.
- **One plan per command**, one engine level group active inside it. **DFT Hessian jobs: one on the
  host at a time, and eta has priority (TJ).**
- **Timeouts:** `timeout 3600` per command; DFT TS refinement and the E2E unit commands use the
  budgets in R31/R35 (`timeout 5400` unless PM4 sets otherwise). A timeout is stop-and-report.
- **Environment:** `ETA_RXNCAT_XTB=/home/tjmustard/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb`
  (without it the xtb E2E silently skips), `ETA_RXNCAT_ACCEPTANCE=1`,
  `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp`, all asserted in the proof; `PYTHONFAULTHANDLER=1`
  for UMA. Every engine command runs from a scratch cwd; afterwards `git status --porcelain` shows
  no `HT.v_*`. Never run beside the lead's announced quiet-host holds.

### Blast radius (measured with `hyper_ledger.py impact` at `9bc070c`)

| Slice | Nodes touched | Files |
|---|---|---|
| 01 | scaffold (docs, README, `tests/unit/test_references.py`), ledger (new scheduler, energetic_span; optimize files + worker; R21 compressions) | `docs/prd/v0.8.0/**`, `docs/prd/PLAN_DISCREPANCIES.md`, `README.md`, `tests/unit/test_references.py` |
| 02 | core | `src/eta_rxncat/core/run_plan_models.py`, `core/__init__.py`, `tests/unit/core/test_run_plan_models*.py` |
| 03 | energetic_span | `orchestrator/energetic_span.py`, its tests and data |
| 04 | engines; scaffold (the support record under `docs/prd/v0.2.0/evidence/`) | `engines/pyscf_gpu_cpu/{gpu.py,engine.py}`, `tests/unit/engines/test_gpu_hessian*.py` |
| 05 | optimize | `src/eta_rxncat/_geometric_worker.py`, `optimize/{geometric_impl.py,errors.py,__init__.py}`, `tests/unit/optimize/test_geometric_worker*.py` |
| 06 | selectivity; species_runner (`species.py`) | `orchestrator/{ts_ensemble.py,_deadline.py,ts_fallback.py,species.py}`, their tests |
| 07 | scheduler; species_runner (`tests/e2e/plans.py`) | `orchestrator/run_plan.py`, `tests/unit/orchestrator/test_run_plan*.py`, `tests/e2e/plans.py` |
| 08 | scheduler | `orchestrator/{scheduler.py,_runlock.py}`, `tests/unit/orchestrator/test_scheduler*.py` |
| 09 | scheduler | `orchestrator/refine.py`, `tests/unit/orchestrator/test_refine*.py` |
| 10 | scheduler | `tests/unit/orchestrator/test_resume*.py` |
| 11 | review; cli | `review/{run_data.py,export.py,schema/**}`, `cli.py`, their tests |
| 12 | review | `review/{bundle.py,assets/**}`, `tests/unit/review/**` |
| 13 | species_runner | `tests/e2e/{plans.py,v070.py,t3.py,v080*.py}`, `tests/e2e/data/e2e8/**` |
| 14–15 | species_runner | `tests/e2e/test_v080_*.py`, candidates under `tests/candidate_outputs/v0.8.0/` |
| 16 | review; scaffold | `tests/candidate_outputs/v0.8.0/review/**`, `docs/prd/v0.8.0/ACCEPTANCE_RESULT.json` |
| 17 | scaffold; cli | version files, CHANGELOG, README, `tests/unit/test_identity.py`, `docs/prd/v0.8.0/DISCREPANCIES.md` |

- **Untouched source:** store, thermo, conformers, mapping, enumerator, hw_probe.
- `optimize` changes flag enumerator, integration, mapping, selectivity and species_runner (R42).

### Execution checklist (build order; one slice at a time, each separately audited)

01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11 → 12 → 13 → 14 → 15 → 16 → 17.

- 03 (analyzer) and 04 (Hessian guard) are independent of the cure and come early so the scheduler
  and refinement slices build on them.
- 05 → 06: the worker exists before anything adopts it.
- 07 → 08 → 09 → 10: binder, scheduler, refinement, then the resume harness over all three.
- 13 → 14 → 15: plans offline first, then GPU E2Es in R48's order.
- Each slice's updater runs once after its commit (`hypergraph_updater.py --from-diff <Start>
  --apply`, re-indexing first).

### Contracts (slice 02 owns them; slices cite by name and never restate)

`core/run_plan_models.py` (`CoreModel`, units in names, no numpy; exported from `eta_rxncat.core`):

- `LevelOfTheory(id, engine_stage: StageConfig, engine_runtime: dict[str, ScalarValue] = {},
  optimizer: Literal["geometric", "prfo"] | None = None, optimizer_options: dict[str, ScalarValue] =
  {})`. `engine_stage.kind` is ignored; the scheduler sets it.
- `RefineLevel(level_id, kind: Literal["single_point", "reoptimize", "ts_refine"], only_lowest_bool:
  bool = False)`.
- `SpeciesBinding(node_id, template_id, component_index: NonNegativeInt, smiles,
  seed_geometries: list[MolecularState] = [], conformer_options: dict[str, ScalarValue] = {})`. The
  binder checks `AddHs(smiles)` element order equals the component's `symbols` and perceived bonds
  at the declared charge are equal, else `binding_atom_order_mismatch`.
- `TSTemplateBinding(template_id, forming_bonds: list[tuple[int, int]], constrained_core: list[int],
  expected_face: tuple[int, ...] | None = None, orientation_centers: list[int] = [])`. The start
  geometry is the graph template's `TemplateGeometry` (`core/graph.py:37`).
- `TSBinding(node_id, templates: list[TSTemplateBinding], reactant_node_ids: list[str])`, rank order;
  the rank-1 template is bound.
- `FreeSpecies(node_id, count: PositiveInt)`; `CycleState(node_id, kind: Literal["intermediate",
  "transition_state"], free_species: list[FreeSpecies] = [])`.
- `CycleSpec(id, states: list[CycleState] (≥ 2, alternating, starting with an intermediate),
  overall_reactants: list[FreeSpecies], overall_products: list[FreeSpecies])`.
- `RunPlan(schema_version: Literal[1], graph: ReactionGraph, levels: list[LevelOfTheory] (≥ 1),
  opt_level_ids: list[str] (≥ 1), refine_levels: list[RefineLevel] = [], gate_level_id: str | None =
  None, energy_level_id: str | None = None, species: list[SpeciesBinding], ts: list[TSBinding],
  ensemble_options: TSEnsembleOptions, ts_fallback_bool: bool = True, cycles: list[CycleSpec] =
  [], candidate: EnumeratedCandidate | None = None, selectivity_kind: SelectivityKind | None =
  None)`. Every id resolves; every non-TS node's components and every TS node are bound. The last
  two fields are additive (R60, slice 08).
- `TaskOutcome(task_id, phase: Literal["A", "B", "C"], node_id, template_id: str | None, level_id:
  str | None, stage_kind: str | None, status: Literal["computed", "cached", "pruned", "failed",
  "stopped", "skipped_upstream"], reason_code: str | None, stage_keys: list[str], engine_calls:
  NonNegativeInt, rows_created: NonNegativeInt)`.
- `GraphNodeResult(node_id, status: Literal["computed", "pruned", "failed", "stopped", "unbound"],
  template_id_used: str | None, fallback: FallbackRecord | None, g_hartree_by_level: dict[str,
  float], reason_code: str | None)`.
- `EnergeticSpanResult(cycle_id, energy_level_id, temperature_k, delta_g_rxn_kcal_mol: float |
  None (None exactly when the analyzer refused before a finite ΔG_r existed; R53),
  g_rel_kcal_mol_by_state: dict[str, float], energetic_span_kcal_mol: float | None, tdi_node_id: str
  | None, tdts_node_id: str | None, tdts_before_tdi_bool: bool | None, tof_span_per_s: float | None,
  tof_sos_per_s: float | None, x_tof_by_state: dict[str, float], refused_reason: str | None,
  notes_codes: list[str])`. Compared collections are keyed dicts.
- `SchedulerRun(schema_version: Literal[1], plan_sha256, eta_version, nodes: dict[str,
  GraphNodeResult], tasks: list[TaskOutcome], selectivity: SelectivityResult | None, pruning:
  list[PruningDecision], cycles: dict[str, EnergeticSpanResult], inert_pruning_rule_ids: list[str],
  timings: dict[str, float])`. `selectivity.ratio` may be +inf, written as `"Infinity"` (R50).
  R61 (slice 19) adds `ts_units: list[TSUnitRecord] = []`, `species_units: list[SpeciesUnitRecord]
  = []` and `stalls: list[StallRecord] = []`, with `SampleKeyRecord` and
  `FrequencyDispositionRecord`. Fields are as slice 19's SPEC states them, and `result_projection`
  ignores all three. R62 (slice 20): `result_projection` also drops each fallback attempt's
  `wall_time_s`; the record keeps it.
- All reason codes match RunData `Code` (no `/`, no spaces).

**Closed binder refusal set** (`PlanBindingError(code)`):
`unbound_node:<id>`, `unknown_level:<id>`, `binding_atom_order_mismatch:<node>:<template>:<i>`,
`charged_run_not_supported_v080:<node>`, `cycle_not_alternating:<cycle>`,
`cycle_unknown_node:<cycle>:<node>`, `composition_mismatch:<cycle>:<state>`,
`ts_binding_missing_rank1:<node>`, `reactant_priority_after_ts:<ts>:<species>`,
`duplicate_level:<id>`, `duplicate_cycle:<id>`, `duplicate_binding:<node>` (R52). `load_run_plan`
raises `unbound_node`, `unknown_level`, `cycle_not_alternating`, `cycle_unknown_node` and
`ts_binding_missing_rank1` from the raw mapping before model validation; `bind_plan` raises the
others (R51).

**Optimizer failure types** (`optimize/errors.py`): `OptimizerStallError(budget_kind:
Literal["startup", "inactivity"], budget_s, last_gap_s)`, `OptimizerWorkerDiedError(exit_code)`,
`OptimizerWorkerError(kind)`; all subclass `OptimizerError`. Codes: `pre_relax_failed:OptimizerStallError`,
`optimizer_stall`, `graft_pre_relax_stall`, `optimizer_worker_died`, `geometric_other:<ExcName>`.

**Functions:** `bind_plan`, `plan_from_candidate`, `load_run_plan(path)` in `orchestrator/run_plan.py`;
`run_plan(plan, store, *, _engine_factory=None)` and `result_projection(run)` in
`orchestrator/scheduler.py`; `StoreInUseError` in `orchestrator/_runlock.py`; `refine_ts_ensemble`
in `orchestrator/refine.py`; `analyze_cycle(spec, g_hartree_by_node, *,
composition_by_node, energy_level_id, temperature_k, thermo_config, sink_node_ids=())` in
`orchestrator/energetic_span.py` (as built in slice 03; `temperature_k` must equal
`thermo_config.temperature_k`, else `ValueError`; R54); `GeometricOptimizer(process="worker" |
"inline")` in `optimize/`; `export_scheduler_run(run, plan, store)` in `review/` (R61); `eta-rxncat run PLAN
--store PATH [--out DIR]` in `cli.py` (writes `scheduler_run.json` and `run_data.json` to DIR).

### Starter discrepancies (DV rows for `docs/prd/v0.8.0/DISCREPANCIES.md`, slice 01)

The zip has 39 files. Against the v0.7.0 zip it adds `orchestrator/energetic_span.py`,
`orchestrator/scheduler.py`, `tests/integration/test_v080_orchestrator.py`; drops
`mapping/enumerator.py`, `tests/unit/test_v070_enumerator.py`; changes the plan copy,
`pyproject.toml`, `__init__.py`.

| Row | Starter | Starter does | eta v0.8.0 |
|---|---|---|---|
| DV-01 | plan copy | `ad092dff…` (the older copy), puts Tier 5 in v0.8.0, numbers PRs 14/15 | PD-011/PD-012 cover it; T5 stays v0.9.0 |
| DV-02 | `mapping/enumerator.py` | absent | eta keeps v0.7.0's enumerator; `plan_from_candidate` consumes it |
| DV-03 | `compute_energetic_span` inputs | Hartree lists in two parallel arrays; no alternation, length or mass-balance check | `CycleSpec`, R12, R13 |
| DV-04 | sum-over-states TOF | numerator `1 − exp(−ΔG_r/RT)`, negative for exergonic, then `max(…, 0)` → 0 for every exergonic cycle | the transcribed form (R12, R34), tied to the R34 test cycle |
| DV-05 | exponent clamp | `min(x, 500)` caps the span and sums | log-space, refuse non-finite (R12), tied to the R34 cycle |
| DV-06 | ES outputs | no X_TOF, no TDTS-before-TDI flag, no refusals | `EnergeticSpanResult` |
| DV-07 | `GraphOrchestrator._run_node` | rank-1 only; `RuntimeError` on TS failure | R10 fallbacks |
| DV-08 | free energy | G = E_elec without a Hessian | G only from thermo; `missing_state` |
| DV-09 | single point | replaces energies wholesale | R15 `single_point` |
| DV-10 | gating | `evaluate_pruning_rules` aborts all later tiers | typed per-pathway pruning (ADR-0046), R7 |
| DV-11 | resume / lock / determinism | counters only; default store; no lock | R22, R24, R28, G4 |
| DV-12 | `pyproject.toml` | `version = "0.8.0"`, `ruff>=0.8.0` | bump in slice 17; ruff pin not adopted |

Plan-vs-code rows ("Plan-vs-code (v0.8.0)" under the PLAN_DISCREPANCIES table, table and PD ids
unchanged): the "priority-ordered DAG scheduler" is a serial task DAG (R2, R7); "stage-decomposed
crash recovery" is store-as-checkpoint plus the lock, proven by kill-and-resume; "multi-stage
refinement" includes the DFT TS refinement of TS1a_n (Q-B3 C); "sum-over-states analyzer" is the
transcribed TOF expression plus X_TOF; the out-of-process optimizer and the network view are TJ
additions (Q-B1, Q-B4; placement A).

### Dependencies

- **No new Python dependency.** The worker uses stdlib `subprocess`/`ctypes`/`struct`; the lock
  `fcntl`.
- **Vendored output asset:** Cytoscape.js 3.35.0 (MIT; bundles heap, lodash, gl-matrix, all MIT). No
  JS toolchain.
- geomeTRIC stays in `opt-geometric` (ADR-0023, ADR-0011).
- From v0.7.0: RunData v1, the bundle and components, `run_ts_with_fallback`/`falls_through`,
  frames. From v0.7.1: `SampleKeys`, the integration layout, ADR-0059, R14.

## 6. Negative Constraints

- **DO NOT** change `ReactionGraph` schema 1, any promoted fixture, `score_selectivity`, the P-RFO
  algorithm, the sampler, `graft`, or v0.7.0's R4 allow-list.
- **DO NOT** let reaction-graph edges order tasks, or schedule anything in parallel.
- **DO NOT** let a refinement failure fall back silently to a lower level's energy, or mix E and G.
- **DO NOT** call an engine in the geomeTRIC child or import `eta_rxncat.engines`, torch, rdkit,
  fairchem, pyscf or cupy there; launch it only as R29 says; give geomeTRIC only the calls eta makes
  today. Never open, read, patch or vendor geomeTRIC source.
- **DO NOT** keep a wall-time budget on geomeTRIC, or use `PyThreadState_SetAsyncExc` anywhere. (The
  outer per-command `timeout` is a host guard, outside this rule.)
- **DO NOT** cache a stall or a worker-death outcome as a store row (R30, R32).
- **DO NOT** leave a worker alive after its run or its parent dies; `atexit` alone is not enough.
- **DO NOT** downgrade Q-B3 C to an SP-only refinement without TJ's word.
- **DO NOT** run two DFT Hessian jobs or two engine commands at once, or skip the blocking host
  check.
- **DO NOT** run a charged/open-shell node on an engine in v0.8.0.
- **DO NOT** infer cycle composition or charge; check them.
- **DO NOT** recall energetic-span formulas or literature numbers from memory: transcribe them from
  the cited source (page/equation), and TJ confirms them.
- **DO NOT** add a member to an existing RunData Literal, or change a key's meaning or unit, without
  a `schema_version` bump; never use `/` in a code.
- **DO NOT** loosen the CSP, load anything over the network, use `innerHTML`-class sinks in eta's JS,
  render HTML labels, or vendor a Cytoscape extension.
- **DO NOT** vendor any Cytoscape.js build but 3.35.0 at the recorded sha256, or let a Python module
  import it.
- **DO NOT** let two runs write one store. Do not flock the SQLite file itself, or put the lock fd in `pass_fds`.
- **DO NOT** put messages, timestamps, absolute paths, usernames or hostnames in any bundle file.
- **DO NOT** copy starter code. Do not hand-edit `architecture.yml`; run the updater once per slice;
  compress a description before adding to it.
- **DO NOT** promote a candidate, or read `tests/candidate_outputs/` or `spec/archive/` in stage
  work.
- **DO NOT** touch `missions/release-0.7.1/` or older, `PRDs/`, or Eta_Scripts/nMap; do not approve
  lore.
- **DO NOT** use `rm -rf` on computed paths; remove scratch by literal path.
- The ruff format oracle is **only**
  `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| The out-of-process path changes results | Raw float64 bytes; one code path for inline and worker (R3); PM1 (R6). |
| Watchdog kills a healthy slow run | Think-time-only timer (R4); PM2 margins (R31); budgets recorded per stall; G11 reports the max gap. |
| A worker is OOM-killed or dies | R30 row 4: raised, never cached, node stopped, rerun retries. |
| Orphan workers after SIGKILL of the parent | PDEATHSIG + `getppid` re-check + pipe EOF (R29); G4 checks `ps` after every kill. |
| Spawn overhead | Persistent worker per run; PM1 measured it (R6). |
| Binder keys drift from v0.6.0 | R26 offline parity gate in slice 07, before any E2E; stop-and-report names the field. |
| VRAM not freed between UMA and DFT | R9 release incl. CuPy; PM3 (R36); weakref test. |
| DFT TS refinement does not fit or converge | PM4 (R35); lowest member only; never a silent downgrade; TJ row with numbers. |
| The GPU analytic Hessian is wrong at Cartesian d | R45 guard; PM4 step 6. |
| SQLite locks dropped by the lock fd's close | R39. |
| ES sign/index conventions wrong (as in the starter) | Transcribed from the cited source; R34 TDTS-before-TDI identity; DV-04/05 tied to it; TJ confirms. |
| A gate on low-level energies prunes the wrong pathway | R8 default recorded; `gate_level_id` override; decisions in RunData and the view. |
| Cytoscape.js breaks the CSP or carries network code | PM5 passed; R40 runtime CSP test on every bundle. |
| Scope: 17 slices | Batches; plans offline before E2E; T5 and views stay out. |
| Usage limit mid-slice ("Run all, accept the stop") | Clean or committed tree and resume steps on the row; per-unit E2E commands. |

## 8. Success Metrics

- **G1–G2:** unit suites green; one test per binder refusal; round trip; core import isolation; R26
  parity offline for both Tier 4 inputs.
- **G3:** golden `tasks` on a toy graph (incl. R8 moved level and a `no_valid_member` rule); gate
  evaluated once per rule; pruned → 0 calls; R10 table enumeration; `EngineError` propagates; rerun
  0 rows / 0 calls / 0 engines constructed; weakref release.
- **G4:** for every engine-call index k of the toy plan (fake engine, subprocess, SIGKILL at k), then
  resume: `result_projection` byte-equal; extra calls ≤ the interrupted task's; no child alive;
  second run `StoreInUseError` < 1 s.
- **G5:** added level → opt/freq hits = N, misses = 0; only new-level rows.
- **G6:** fake-child Python loop, blocking native call (`ctypes` libc `pause`) and spinning native
  call (a ctypes C busy loop or a huge numpy `eigh`), each killed within budget + 5 s; parent engine
  sleeping 2 × budget not killed; R30 rows; R29 isolation; PM1 equality test (inline == worker on
  GFN2, bytes); cwd clean; logging unchanged; frames equal inline.
- **G7–G8:** every transcribed example within its printed precision; R12/R34 identities; one refusal
  per reason; G8 exact.
- **G9:** TS1a_n at DFT gated and reported per G9.
- **G10:** both Tier 4 inputs per engine equal the promoted values within bounds; pruning equal;
  kill-and-resume E2E equal.
- **G11:** 0 command timeouts; stalls killed and recorded; rate, time lost and max gap reported.
- **G12–G13:** schema drift test; lenient-reader load of every new code; Cytoscape sha256/licences;
  CSP byte-equal; R40 M12 in Chrome and Firefox, stubs and real bundle, with a 3-node toy cycle of
  known TDI/TDTS.
- **G14:** the bundle covers every E2E run; `MANIFEST.sha256` verifies; size ≤ 25 MB or decimation
  stated; host-data scan clean; TJ's Phase 3 closed before slice 17.
- **Release:** `uv run ruff check .`, the format oracle, `uv run mypy`, `uv run pytest` exit 0; E2E
  skips = 0 under `ETA_RXNCAT_ACCEPTANCE=1`; the verdict gates on suite counts and skips; candidate
  commits contain candidates only (`git show --stat`); every doc claim is derived from the record.

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.8.0.1 | slices/01-starter-graph-references | Log the v0.8.0 starter as reference only, compress the ledger and add the scheduler and energetic_span nodes before any code, and add README References with a test that fails on an uncited paper. |
| OPR.0.8.0.2 | slices/02-run-plan-contracts | Add the RunPlan, binding, cycle, task and SchedulerRun contracts to core/run_plan_models.py exactly as mission §5 Contracts names them, beside an unchanged ReactionGraph schema 1. |
| OPR.0.8.0.3 | slices/03-energetic-span | Build a pure energetic-span analyzer (delta E, TDI, TDTS, sum-over-states TOF, X_TOF) under the conventions transcribed from the primary Kozuch-Shaik papers, validated on their worked examples within printed precision. |
| OPR.0.8.0.4 | slices/04-hessian-route-cartesian | Key the GPU analytic KS Hessian route on cartesian_basis so a Cartesian-d stage is analytic only for a class measured at Cartesian d, leaving every spherical route unchanged. |
| OPR.0.8.0.5 | slices/05-geometric-worker | Run every geomeTRIC call through one code path that executes in-process or in a geomeTRIC-and-numpy-only child answered by the parent over a pipe, with a think-time inactivity watchdog and a closed failure table. |
| OPR.0.8.0.6 | slices/06-cure-adoption | Make the geomeTRIC worker the default, map stalls and worker deaths onto uncached pre-relax, fallback and species codes with the stall cap counting old and new stalls, and delete the in-process deadline. |
| OPR.0.8.0.7 | slices/07-plan-binder | Bind and load a RunPlan before any engine call with a closed refusal set, build plans from v0.7.0 candidates, and convert the v0.6.0 Tier 4 harness YAMLs to plans whose bound specs and first-stage keys match the harness byte for byte. |
| OPR.0.8.0.8 | slices/08-scheduler | Run a bound plan serially and deterministically under a sidecar run lock: optimisation tiers with typed gates and ranked fallbacks, refinement and cycle phases, lazy released engines, a canonical SchedulerRun and its result projection. |
| OPR.0.8.0.9 | slices/09-refinement-levels | Fill the scheduler's refinement phase with single-point, re-optimisation and DFT TS refinement kinds that record their Hessian route and never fall back silently to a lower level. |
| OPR.0.8.0.10 | slices/10-resume-incremental | Prove the store is the checkpoint: a run SIGKILLed at every engine-call index resumes to the same result projection with no orphan worker, and an added refinement level computes only its own tasks. |
| OPR.0.8.0.11 | slices/11-rundata-network-cli | Add optional network, cycles and run_summary sections to RunData v1, export them from a SchedulerRun, prove the shipped v0.7.0 reader still loads a v0.8.0 document, and add the eta-rxncat run command. |
| OPR.0.8.0.12 | slices/12-network-view | Draw the reaction network and energetic-span cycles in the review bundle with vendored, pinned Cytoscape.js 3.35.0 under the unchanged CSP, with a Python-rendered static network and cycle table as the audit floor. |
| OPR.0.8.0.13 | slices/13-e2e-plans | Author the v0.8.0 E2E inputs as RunPlans (Tier 4 for both engines, the TS1a_n DFT ladder, the HF-13 repro), each checked offline to bind, and fix the two tests/e2e known issues v0.7.1 carried. |
| OPR.0.8.0.14 | slices/14-tier4-resume-hf13-e2e | Run the Tier 4 plans on GFN2 and UMA against v0.6.0's promoted results, a SIGKILLed GFN2 run that resumes to the same projection, and 13 HF-13 commands under the cure with zero timeouts. |
| OPR.0.8.0.15 | slices/15-dft-ts-refinement-e2e | Run TJ's Q-B3 C acceptance: the lowest UMA TS1a_n member refined by P-RFO on DFT Hessians at M06-2X/6-31G(d) Cartesian d, with its DFT frequency, DFT reactants and DFT//DFT barrier, gated and reported, then an all-hit rerun. |
| OPR.0.8.0.16 | slices/16-review-bundle-phase3 | Bundle every v0.8.0 E2E run with the network view, generate the acceptance record from the candidates, and write TJ's Phase 3 row covering the visual audit and the transcription confirmations. |
| OPR.0.8.0.17 | slices/17-verdict | Set version 0.8.0, write the CHANGELOG and README in TJ's README standard with the References check rerun, and close the release on a verdict generated from real suite runs and the acceptance record. |
| OPR.0.8.0.18 | slices/18-cartesian-d-second-functional | Record a second functional's Cartesian-d GPU Hessian measurement and, by its number, keep the Cartesian-d analytic class for every functional or restrict it to the measured functional, before the DFT refinement slices rely on it. |
| OPR.0.8.0.19 | slices/19-scheduler-export-records | Make SchedulerRun carry the per-node review data the RunData exporter needs (TS ensembles, sample keys, species stage keys, frequency dispositions, engine identities, stall records), additively and outside result_projection, before refinement and export use it. |
| OPR.0.8.0.20 | slices/20-projection-worker-dirs | Leave measured attempt wall times out of result_projection so crash recovery is equal across stores with a TS fallback, and sweep stale eta-geometric-worker dirs whose marked owner process is gone. |
| OPR.0.8.0.21 | slices/21-refine-chain | Start every refinement of a node from its latest earlier geometry-changing refinement (ts_refine, reoptimize), else the last opt level, with single_point running on that geometry and passing it on unchanged (TJ, R64). |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
