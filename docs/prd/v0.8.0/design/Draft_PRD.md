---
intent: 'Run a whole ReactionGraph from one RunPlan with a priority-ordered, resumable, stage-decomposed scheduler (store-as-checkpoint crash recovery, incremental stages, MLIP/xTB to DFT refinement including full DFT TS refinement on TS1a_n), compute Energetic Span Model TOF/TDI/TDTS with a sum-over-states analyzer, cure the geomeTRIC pre-relax stall by running geomeTRIC out of process under an inactivity watchdog, and add a read-only Cytoscape.js network view to the review bundle.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0002, ADR-0004, ADR-0015, ADR-0016, ADR-0023, ADR-0024, ADR-0026, ADR-0027, ADR-0041, ADR-0045, ADR-0046, ADR-0047, ADR-0048, ADR-0049, ADR-0050, ADR-0051, ADR-0052, ADR-0053]
---

# SuperPRD: eta v0.8.0 — Catalytic Cycle Orchestrator, Energetic Span Model, Out-of-Process Optimizer & Network View

## Intent

Release v0.8.0 of eta-rxncat (plan PR #15, `feat/graph-orchestrator`, plus TJ's additions). This
draft was written ahead, while v0.7.0 was still being built.

- **`eta_rxncat.orchestrator.scheduler`** runs a whole `ReactionGraph` from one **`RunPlan`** (a new
  input beside graph schema 1). It runs tier by tier in priority order, evaluates the typed pathway
  gates between tiers, runs ranked template fallbacks, and keeps a single-writer lock on the store.
  - **Crash recovery is store-as-checkpoint.** Rerunning the same plan on the same store resumes it.
  - **Incremental stages:** a plan with an added stage computes only the new tasks.
  - **Multi-stage refinement** goes from MLIP/xTB to DFT, including a full DFT TS refinement (P-RFO on
    DFT Hessians) on Tier 3 TS1a_n (TJ Q-B3 C, measured first).
- **`eta_rxncat.orchestrator.energetic_span`** is a pure analyzer. It computes the Kozuch–Shaik
  energetic span, TDI and TDTS, the full sum-over-states TOF and the degrees of TOF control. It is
  validated on 2–3 worked examples transcribed from the literature and confirmed by TJ (Q-B2 A).
- **The out-of-process cure for HF-13 (TJ Q-A2 → Q-B1 A).** Every geomeTRIC call runs in a child
  process. The engine stays in the parent and is reached over a pipe. An **inactivity watchdog**
  replaces the in-process wall budget.
- **Network view (TJ placement A → Q-B4 B).** A read-only reaction-network view in the review bundle,
  drawn by vendored, pinned **Cytoscape.js** (MIT). It reads new additive `network` and `cycles`
  sections of run-data JSON v1, and a JS-free static table is kept as the audit floor.

**Base:** v0.7.1 release sha (TBD). A small v0.7.1 quality release (integration tests plus a review
pass) lands between v0.7.0 and v0.8.0, and the lead sets the base when committing the mission. Code
facts here were read at `feature/eta-rxncat-v0.7.0` HEAD `9af416e`, with slice 03 in the working
tree. What v0.7.0 *will* deliver is taken from `missions/release-0.7.0/SPEC.md` (RunData v1, the review
bundle, the enumerator, the fallback runner, frames, R7 and R8). Resolve re-verifies every cited symbol
at the base (as v0.7.0 R1 did).

**Scope source:** `PRDs/Eta-RxnCat_Living_Master_Plan.md` › v0.8.0 (authoritative, read-only; sha256
`ea483e29…3cb6`):
> "PR #15 (feat/graph-orchestrator): Implement priority-ordered DAG scheduler, stage-decomposed crash
> recovery & incremental stage execution, multi-stage refinement (MLIP/xTB -> DFT), and Energetic Span
> Model (TOF / TDI / TDTS) + sum-over-states analyzer."

The TJ additions are below. `PRDs/Eta-RxnCat-v0.8.0.zip` (sha256 `7929b123…882d`) is reference only
(DV rows in §5).

### TJ decisions (verbatim; binding)

| Id | Row | Text (verbatim) | Effect |
|---|---|---|---|
| Plan-ahead go | `<queue-item>` (via lead row `<queue-item>`) | "PLAN AHEAD: while v0.7.0 builds, the idle planning seats (architect, then red team) draft the v0.8.0 Draft PRD: the catalytic cycle orchestrator, the energetic span model, the out-of-process pre-relax cure (Q-A2), and the read-only network view in the review bundle (UI placement A). Include TJ's 11-25 decisions. Questions to the advisor." + "v0.7.0 stays first priority." | This draft. Resolve compiles it only after the v0.7.0 push and v0.7.1. |
| Q-B1 | `<queue-item>` (answers relayed in `<queue-item>`) | "Q-B1 A: geomeTRIC in a child process; the engine stays in the parent over a pipe; an inactivity watchdog. A new ADR supersedes ADR-0048/0051's budget and amends ADR-0024's in-process wording. Measure byte-identity before the build." | R3–R6, PM1, PM2. PROPOSED ADR-A. |
| Q-B2 | `<queue-item>` (same relay) | "Q-B2 A: transcribe 2-3 worked energetic-span examples from a cited paper (preferably Kozuch & Shaik). Resolve picks the paper and checks the licence; TJ confirms at Phase 3. Prove the scheduler-to-analyzer wiring with a fake engine. The computed cycle waits for v0.9.0." | R12–R14, PM6. No eta-computed catalytic cycle in v0.8.0. |
| Q-B3 | `<queue-item>` (same relay) | "Q-B3 C (NOT the recommendation): full DFT TS refinement (P-RFO on DFT Hessians) on TS1a_n is the v0.8.0 acceptance. Treat it as MEASURE-FIRST, as you noted: resolve measures VRAM, time and convergence on the 8 GB RTX 5060 Ti before the build (the GPU4PySCF Hessian path; the CPU DF fallback above the VRAM threshold). If the measurement shows it can't fit, bring TJ the numbers and options via the advisor; don't silently downgrade to A." + "Host rule: DFT Hessians are heavy GPU jobs, so only one at a time, and eta has top priority." | R15, PM4 (stop-and-report to TJ), G9. |
| Q-B4 | `<queue-item>` (same relay) | "Q-B4 B (NOT the recommendation): vendor Cytoscape.js now, pinned and integrity-checked, CSP-tight, MIT verified at the source, under the same output-asset rule as 3Dmol. Keep a JS-free static fallback (a table or a minimal drawing) for the audit floor." | R17–R19, PM5. |
| Q-A2 | `<queue-item>` | "**Q-A2: A** (recommended). Keep the 600 s guard and ADR-0024 unchanged, and size the E2E small. Report the stall rate and time lost. The out-of-process cure goes to v0.8.0." | The cure is in this mission (Q-B1 A). |
| Q-A1 | same row | "**Q-A1: B** (recommended). Graft every template in declared rank order and record each failure with its reason. At run time the TS ensemble runner falls through to the next template when a seed fails TS validation. An EngineError still propagates. The general scheduler stays at v0.8.0." | TS fallback reuses v0.7.0's R4 allow-list unchanged. The general (non-TS) fallback is R10. |
| Q-A3 | `<queue-item>` | "…I'm going to need a way to visualize them, visualize the frequencies to ensure that the transition state negative frequency is correct, that the optimization geometries are correct. I can manually audit them…" | TJ's Phase 3 is again a visual audit of the review bundle, now with the network view, plus his confirmation of the transcriptions. |
| UI track | `<queue-item>` | "…if we can start building out that user interface in HTML, that would be great. …But you have to load up a server for non-technical, non-savvy scientists, this may be difficult, so it would be better to have a more user-friendly solution" | Static, serverless, double-click; the data/view split. RunData stays the one contract. |
| Placement A | `<queue-item>` | "Placement as proposed: the static review bundle in v0.7.0; a read-only network view in v0.8.0; conformer, frequency and topology views in v0.9.0; the interactive 'eta ui' as v1.1.0; desktop packaging (pywebview recommended; final choice later) as v1.2.0. PRDs/ is TJ's. Record this as a proposed master-plan change for his edit or approval, not as an edit you make." | Read-only only: no editing, no server. Conformer, frequency and topology views stay at v0.9.0. |
| Roadmap | advisor rows `a9b379d4`, `db5d0cf0` (decision 1 "That order sounds fine"), `e3393575` (charge at v0.10.4 = A) | as summarised in the lead's history file: a v0.10.x catalyst-family case-study stage after v0.9.0; charge enablement at v0.10.4 | Charged and open-shell engine runs stay refused in v0.8.0 (R11). Real catalytic cycles arrive in v0.10.x. |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." + "It's fine that the engine MACE pulls in ASE just not the core." | The worker, scheduler and analyzer are pure Python/numpy. geomeTRIC stays in the `opt-geometric` extra and is never vendored. Cytoscape.js is an MIT **output asset** that no Python module imports. |
| v0.3.0 Q2 | standing | "B use it as reference only. Keep a list of the discrepancies so that if needed, we can go through each of them and fix any issues that arise." | The zip unpacks to `docs/prd/v0.8.0/`, with the ruff gate at `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/.ruff.toml` (v0.7.0 R29). DV rows are in §5. |
| v0.4.0 Q5 | standing | "Q5. A" (explicit charge and multiplicity; the charge sum is reported, never used to infer) | Cycle mass balance is checked, never inferred (R13). |
| Phase 3 / Push / Engines / Clean room | standing (culture; v0.6.0 Q3 amended "Build, install, and run these autonomously as to move on to the next step/question.") | — | Only TJ promotes. Candidates and the bundle go to `tests/candidate_outputs/v0.8.0/`. Seats run engines and GPU work, and a failed GPU run is a finding. Only the lead pushes. Never open Eta_Scripts/nMap. Read no TS-optimizer or conformer-search source: geomeTRIC is a black box, and the worker makes only the API calls eta's wrapper makes today (ADR-0024). |

**OPEN TJ questions: none** (Q-B1…Q-B4 answered 03:50Z). There are two conditional TJ rows. The
lead files them, and the build does not decide them:
- **PM4 (Q-B3 C):** filed if resolve's measurement shows the DFT TS refinement of TS1a_n cannot fit
  on this card. It carries the numbers and the options, and v0.8.0 is never silently downgraded to an
  SP-only refinement.
- **PM1:** filed if out-of-process results are not byte-identical to in-process ones. It asks whether
  to bump the optimizer version, which re-runs old caches once.

## 1. Introduction & Goals

**Problem.**
- Every eta acceptance so far is a hand-written harness. `run_selectivity` takes explicit
  `PathwayInputs`/`DownstreamNode` objects; its docstring says "There is no scheduler and no resume
  here (v0.8.0). … v0.6.0 has no graph-to-TS loader". A graph cannot be run as a graph.
- Resume exists only implicitly: every runner checks the store before computing. Nothing proves that
  a killed run resumes to the same answer, nothing stops two runs writing one store, and the
  `open_timeout_s=inf` OverflowError is still there (carry-forward; v0.7.1 may fix it).
- Refinement exists only as species single points (`run_species(single_points=…, energy_source=…)`).
  TS ensembles have no refinement path, and the plan's MLIP/xTB → DFT ladder has never run at the
  graph level, nor has a DFT TS search.
- There is no turnover analysis. The starter's sum-over-states TOF has its sign inverted (DV-04).
- HF-13: geomeTRIC can loop in Python/numpy between engine calls (3 of 13 UMA TS1b_x graft runs). The
  in-process 600 s guard (ADR-0048), load-scaled to at most 1200 s in v0.7.0 (ADR-0051), still
  depends on host load and cannot stop a stall inside native code.
- TJ's audit sees candidates and trajectories, but not the network that connects them.

**Solution.**
- A `RunPlan` binds each graph node to how it runs: levels of theory, species/TS bindings, ensemble
  options and an optional cycle.
- A deterministic, serial task scheduler over (node, template, level, stage). The store is the
  checkpoint, and a run lock guards it.
- Refinement levels for species and TS ensembles: single points, re-optimisation, and a DFT TS search.
- A pure energetic-span analyzer.
- A geomeTRIC worker process with an inactivity watchdog.
- RunData v1 additive sections, rendered by a vendored Cytoscape.js view plus a static table.

**Audience.**
- TJ, running a whole mechanism and auditing it by eye.
- v0.9.0, whose topology audit, reporting and Tier 5 harness all run *through* this scheduler. The
  5-tier tests call an `orchestrator.run_from_yaml`-like entry point (architect's 5-tier assessment).
- v0.10.x, which brings real catalytic cycles to this analyzer.
- v1.0, the API freeze: `RunPlan`, `CycleSpec` and `SchedulerRun` are designed to last, additive-only
  within a version.

### Goals (each gated in §8)

- **G1 Contracts.** `RunPlan`, the bindings, `LevelOfTheory`, `CycleSpec`, `EnergeticSpanResult`,
  `TaskOutcome`, `GraphNodeResult` and `SchedulerRun` are named field by field in §5 Contracts and
  live in `core/run_plan_models.py`. They use `CoreModel` (`extra="forbid"`), unit-suffixed keys and
  no numpy.
  - `ReactionGraph` schema 1 is unchanged.
  - The core import-isolation test still passes.
- **G2 Binder.** `bind_plan(plan) -> BoundPlan` validates every binding before any engine call and
  refuses from a closed set (§5). For the Tier 4 graph it produces stage keys **byte-equal** to the
  keys the v0.6.0 harness wrote for the same inputs.
- **G3 Scheduler.**
  - Deterministic task order (R7): optimisation levels tier by tier; typed pathway gates evaluated at
    the gate level between tiers; refinement levels after gating, on surviving nodes only.
  - Each engine is released between level groups (R9).
  - TS nodes run v0.7.0's `run_ts_with_fallback`; species nodes use the R10 allow-list.
  - A live `EngineError` propagates.
  - A rerun of the same plan is all cache hits: 0 rows, 0 engine calls.
- **G4 Crash recovery and the lock.**
  - Killing the run with SIGKILL at any task, then resuming, gives a `SchedulerRun` that is
    byte-equal (timings excluded) to an uninterrupted run.
  - Resume costs at most the interrupted task's engine calls in extra calls.
  - No orphan worker is left.
  - A second run on a locked store is refused at once (`StoreInUseError`).
- **G5 Incremental stages.** Adding a refinement level to a completed plan creates rows only for the
  new level. Optimisation and frequency rows hit (the master-plan T2 shape: hits = N, misses = 0 on
  opt/freq).
- **G6 Out-of-process optimizer.**
  - `GeometricOptimizer` runs geomeTRIC in a worker. The engine is called only in the parent, and the
    v0.7.0 frames are captured there.
  - On GFN2, results are byte-identical to the in-process path (PM1), or the optimizer version is
    bumped on TJ's word.
  - A stall, whether in Python or native code, is killed within `inactivity_budget_s + 5 s` and
    recorded as `optimizer_stall`.
  - The cwd is clean, and the parent's logging is untouched.
- **G7 Energetic span.**
  - The analyzer reproduces every transcribed worked example: δE, TDI, TDTS, TOF and X_TOF, within
    tolerances measured from the paper's printed precision.
  - It refuses a cycle whose mass balance fails.
  - The internal identities in R12 pass.
- **G8 Wiring.** A fake-engine toy cycle runs graph → scheduler → analyzer → RunData, and the result
  is exact against a hand-computed oracle.
- **G9 DFT refinement (Q-B3 C).** UMA TS1a_n ensemble (or TS) → DFT P-RFO (M06-2X/6-31G(d), Cartesian
  d) → DFT frequency → DFT//DFT ΔG‡ with DFT-optimised reactants.
  - Gated: one imaginary mode and the TS identity gates at DFT (ADR-0047 UMA-level gates); VRAM within
    6,979,321,856 B or a recorded CPU-DF fallback; one DFT Hessian job at a time; an all-hit rerun.
  - Reported: ΔG‡ against Liu's M06-2X value and the window `[10.7, 24.7]`, with TJ's bounds set at
    Phase 3.
- **G10 Orchestrated Tier 4.** `t4_endo_exo_unmapped` runs as one plan per engine (GFN2, UMA).
  - Per-pathway ensembles, the selectivity result and the pruning decisions equal v0.6.0's promoted
    fixtures (keys byte-equal, values within the promoted regression bounds).
  - The kill-and-resume E2E on GFN2 meets G4.
- **G11 HF-13 under the cure.** The UMA TS1b_x graft ensemble is repeated as N single-unit commands
  (PM2 sets N; ≥ 9).
  - Gated: zero command timeouts; every stall killed within its budget and recorded.
  - Reported: stall count, time lost, max inactivity gap.
- **G12 RunData additions.** Additive optional `network`, `cycles` and `run_summary` sections, under
  v0.7.0's version rule (R16).
  - The committed schema is regenerated with a `CHANGES` entry.
  - The lenient v0.7.0 reader loads a v0.8.0 document.
- **G13 Network view.**
  - Cytoscape.js is vendored, pinned and integrity-checked, and its MIT licence is verified at the
    source.
  - The CSP stays tight.
  - The `networkView` component follows the v0.7.0 R16 component contract.
  - A Python-rendered static network and cycle table is the audit floor.
  - The M12-style browser smoke runs on stubs and on the real bundle.
- **G14 Bundle for Phase 3.** Every v0.8.0 E2E run is bundled into
  `tests/candidate_outputs/v0.8.0/review/`. TJ's visual audit plus his transcription confirmation is
  the Phase 3 gate.
- **G15 Graph hygiene.** Two new nodes (R20); compressed descriptions; acyclic; the union of owned
  files preserved; the updater run once per slice.

## 2. Confidence Mandate

**Score: 7/10.** TJ has answered all four design questions. The remaining uncertainty is measured
before the build, and each item is a stop-and-report:
- **PM1**: byte-identity of the out-of-process path.
- **PM2**: the healthy inactivity gap, idle and loaded.
- **PM3**: VRAM release between engines in one process.
- **PM4**: whether DFT TS refinement fits on this card.
- **PM5**: the Cytoscape.js pin, integrity and CSP needs.
- **PM6**: the paper and licence for the worked examples.
- **PM7**: flock alongside SQLite WAL.

The red team should press hardest on:
- the R7 order and the gate level;
- the R10 species fallback set;
- whether "byte-equal to v0.6.0 keys" (G2/G10) is achievable through a binder;
- the ES sign and index conventions;
- whether RunData's additive rule really covers new enums inside new keys (R16).

### Pre-build measurements for resolve (each with its command; heavy ones under the §5 heavy-run rule)

None of these was run by the architect (no GPU/E2E/engine runs from this seat). Scratch scripts go
under `TMPDIR=<home>/.cache/eta-rxncat-tmp`, eta is imported from the base checkout, and
nothing is written to the repo.

- **PM1 Byte-identity (Q-B1 "Measure byte-identity before the build").** A ~100-line scratch
  prototype: a `multiprocessing` spawn child that runs the same lower-level geomeTRIC calls as
  `GeometricOptimizer._run`, with the engine answered in the parent over a `Pipe` as raw float64
  bytes.
  - Compare it with in-process on (a) the GFN2 TS1a_n constrained pre-relax (`tests/e2e/data/e2e5/xyz/TS1a_n.xyz`,
    the core from `t3_ts1a_n_unmapped.yaml`), (b) one GFN2 `geometry_opt` of cyclopentadiene, and (c)
    one UMA pre-relax.
  - Report: final coordinates byte-equal (`np.array_equal` and sha256 of `tobytes()`), step count,
    energies, and spawn and IPC overhead per optimisation.
  - Run it twice: with the default BLAS threads, and with `OPENBLAS_NUM_THREADS`/`OMP_NUM_THREADS`
    capped in the child.
  - Command: `timeout 3600 /usr/bin/time -v .venv-accept-uma/bin/python -I $TMPDIR/pm1/pm1.py --case {a,b,c} --threads {default,4}`,
    one case per command, GFN2 with `ETA_RXNCAT_XTB` set.
  - **Gate:** byte-equal for GFN2 in both thread modes, or stop and report to TJ (conditional row).
  - Record UMA's result: CUDA noise makes run-to-run equality impossible, so UMA compares
    in-process run A against in-process run B as the noise floor.
- **PM2 Inactivity gap.** Instrument the parent side of PM1 to timestamp each engine request.
  - Report: the max gap between consecutive requests and between spawn and first request, on GFN2 and
    UMA, idle and with a niced load (`stress-ng --cpu $(nproc) --nice 10`, or the lead's niced pytest).
  - Proposed `inactivity_budget_s = max(60, 20 × max observed gap)`, rounded up to 10 s.
  - Also replay HF-13's stall from the v0.6.0 replan-3 inputs (`<planning>`)
    and report the stall's first gap. N for G11 comes from the measured stall rate (≥ 9).
- **PM3 VRAM release.** In one process: UMA single point on TS1a_n → release the engine (`del`, `gc.collect()`,
  `torch.cuda.empty_cache()`) → GPU4PySCF M06-2X/6-31G(d) `cartesian_basis=True` gradient.
  - Report: `torch.cuda.memory_reserved()` after release, and the `nvidia-smi --query-gpu=memory.used`
    peak sampled every 0.5 s.
  - **Gate:** the PySCF peak is within budget with UMA released. Otherwise refinement levels run in a
    per-level child process (R9 fallback).
- **PM4 DFT TS refinement fit (Q-B3 C).** On TS1a_n (C8H10, 18 atoms; 140 Cartesian AOs at 6-31G(d),
  v0.5.0 R30), each through eta's `pyscf_gpu_cpu`, one command each, only one DFT Hessian job on the
  host:
  1. one analytic Hessian on GPU;
  2. the same on the CPU DF fallback;
  3. a P-RFO from the UMA TS seeded with the DFT Hessian, with eta's periodic refresh;
  4. a DFT frequency at the converged TS;
  5. a DFT `geometry_opt` + frequency of cyclopentadiene and cyclopropene.

  Report: VRAM peak, wall, CPU, steps, refreshes, convergence, ν_imag, and |ΔE| against Liu's
  M06-2X TS1a_n E (v0.5.0 R9/R30 path).
  - **Gate:** the whole TS1a_n DFT set fits within budget under `timeout 5400` per command. Otherwise
    the lead files the TJ row with the numbers and options. It is never silently downgraded.
- **PM5 Cytoscape.js pin.** Choose the newest release published ≥ 2 weeks before resolve. Verify npm
  `dist.integrity` against the tarball and the MIT `LICENSE` at the source repository and in the
  tarball, list bundled third-party code, and record the min.js sha256 and size.
  - Grep the min.js for network sinks (`fetch`, `XMLHttpRequest`, `WebSocket`, URLs).
  - Find the CSP it needs (does it require `'unsafe-eval'`, workers or `blob:`?). The 3Dmol HF-5 is
    the template.
  - **Gate:** no CSP loosening beyond v0.7.0's, or stop and report.
- **PM6 Energetic-span source (Q-B2 A).** Pick the paper, preferably Kozuch & Shaik. Verify its
  licence and access, and record the DOI and the pages of 2–3 worked examples: state energies, ΔG_r,
  T, and the published δE, TDI, TDTS, TOF and X_TOF where printed. The architect's literature memory
  is unverified: the source must be read, not recalled. Transcriptions land as inputs (slice 03)
  that TJ confirms at Phase 3.
- **PM7 Lock alongside WAL.** A CPU-only scratch test: `fcntl.flock(LOCK_EX|LOCK_NB)` on the store file
  while `ArtifactStore` reads and writes in the same and another process (WAL, `busy_timeout`). It
  also covers SIGKILL of the holder: the lock is released and the WAL recovers.
  - Report: no interference across 300 trials, at N = 2 and 6.
  - **Gate:** clean, or the lock moves to a sidecar `<store>.lock` file (an ADR-0002 "nothing else is
    created" amendment; lead decides).

## 3. Scope

### In scope

1. Starter + DISCREPANCIES + graph (two new nodes, description compression) (01).
2. Core contracts (02).
3. Energetic span analyzer + worked-example inputs (03).
4. geomeTRIC worker + IPC + inactivity watchdog (04).
5. Cure adopted by the pre-relax and species optimisations; the in-process async guard retired (05).
6. Plan binder + v0.6.0 key parity (06).
7. Scheduler: order, gating, fallbacks, engine release, run lock, `SchedulerRun`, `eta-rxncat run`
   (07).
8. Refinement levels: species/TS single points, re-optimisation, DFT TS refinement path (08).
9. Kill-and-resume + incremental-stage harness (fake engine, subprocess SIGKILL) (09).
10. RunData `network`/`cycles`/`run_summary` + exporter from `SchedulerRun` (10).
11. Network view: vendored Cytoscape.js, `networkView`, static table, CSP, M12 smoke (11).
12. E2E inputs: Tier 4 and Tier 3 plans, the DFT ladder plan, the HF-13 repro plan (12).
13. Orchestrated Tier 4 E2E (GFN2, UMA) + kill-and-resume E2E (GFN2) (13).
14. DFT TS refinement E2E on TS1a_n (14).
15. HF-13 cure E2E (15).
16. Review bundle + acceptance record → TJ Phase 3 (16).
17. Verdict + docs + 0.8.0 bump (17).

Resolve may merge slices. Two are known to fit together: 15 into 13, and 09 into 07.

### Out of scope (each would otherwise grow sideways)

- An eta-computed catalytic cycle, and Human Fixture Tier 5 (v0.9.0, Q-B2 A; PD-011 keeps T5 at
  v0.9.0).
- Topology audit, CSV/JSON summaries and candidate ranking (v0.9.0).
- Charged/open-shell engine runs (v0.10.4 charge enablement; R11).
- Parallel or multi-GPU execution, distributed workers, and more than one run per store.
- Mid-stage checkpoints: a killed task restarts from its start.
- Concentration-dependent, branched or multi-cycle energetic span. Off-cycle sinks are reported, not
  modelled (R14).
- Retrying cached stall or timeout rows (a fresh store retries; stated limit).
- `eta-rxncat enumerate` and `validate`/`cache-status` (v1.0.0).
- Editing, servers, `fetch()` or ES modules in the bundle.
- Conformer, frequency and topology views (v0.9.0). `eta ui` (v1.1.0) and desktop packaging
  (v1.2.0). Windows locking (`fcntl` is POSIX; v1.2.0).
- Any change to `ReactionGraph` schema 1, `score_selectivity`, `graft`, the P-RFO algorithm, the
  sampler, or v0.7.0's R4 allow-list.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want the v0.8.0 starter logged as reference. | Files byte-identical under `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/`; ruff gate inside it (hook-style check and format check exit 0); DV-01…DV-12; PLAN_DISCREPANCIES "Plan-vs-code (v0.8.0)" section; no new PD row (the zip plan copy is `ad092dff…`, already covered by PD-011/PD-012). | P0 |
| US-002 | As the lead, I want the graph to keep room. | Two new nodes; core and optimize descriptions compressed to ≤ 1700 before any addition; all ≤ 1800 after; union preserved; acyclic; updater once. | P0 |
| US-003 | As a chemist, I want one typed plan that says how every node runs. | §5 Contracts; round-trip JSON/YAML; strict refusal set; old graphs unchanged; core import isolation. | P0 |
| US-004 | As a chemist, I want a graph run as a graph. | `eta-rxncat run plan.yaml --store s.sqlite` → `SchedulerRun`; R7 order; gates; fallbacks; rerun all hits. | P0 |
| US-005 | As a chemist, I want a killed run to resume to the same answer. | G4 unit (every task index) and E2E (GFN2); lock refusal; no orphan. | P0 |
| US-006 | As a chemist, I want to add a level without recomputing. | G5: opt/freq hits = N, misses = 0; only new-level rows. | P0 |
| US-007 | As a chemist, I want MLIP/xTB results refined at DFT, up to a DFT TS. | R15 ladder; G9 on TS1a_n; species and TS single-point refinement tested on a fake engine. | P0 |
| US-008 | As TJ, I want a stalled optimizer killed without depending on host load. | G6 unit (Python stall, native stall, parent kill), byte-identity (PM1), G11. | P0 |
| US-009 | As a chemist, I want TOF, TDI and TDTS for a cycle. | G7 on TJ-confirmed transcriptions; R12 identities; mass-balance refusal; G8 wiring. | P0 |
| US-010 | As TJ, I want to see the network: what ran, what was pruned, where the span is. | G12, G13; static floor; real-bundle M12. | P0 |
| US-011 | As TJ, I want every v0.8.0 run in front of me before promotion. | G14; Phase 3 row names paths and checks; transcriptions confirmed. | P0 |
| US-012 | As the lead, I want a record and verdict that gate on real outcomes. | `docs/prd/v0.8.0/ACCEPTANCE_RESULT.json` derived from candidates; suite counts and skips; version 0.8.0. | P0 |
| US-013 | As a later engine combination, I want engines to share a process safely. | MACE env save/restore around import (if v0.7.1 has not done it); PM3 release. | P1 |

## 5. Technical Specifications

### Architecture and trade-offs (decision log for resolve)

| # | Item | Decision (recommended) | Detail |
|---|---|---|---|
| R1 | Input shape | `RunPlan` **beside** `ReactionGraph` schema 1 (ADR-0052's EnumerationPlan precedent) | The graph stays the mechanism. The plan says how it runs. `RunPlan.graph` embeds the graph. A loader also accepts `graph_path` relative to the plan file, resolved at load and embedded, never kept as a path in records. A v0.7.0 `EnumeratedCandidate` becomes a plan through `plan_from_candidate(candidate, enumeration_plan, base_plan)`, which reuses `enumerated_pathway_inputs`' derivations (forming bonds, core, expected face from `SiteTemplateMap`/`PathwaySpec`). |
| R2 | What "DAG" means | The DAG is the **task graph**, not the reaction graph | ADR-0004 allows cycles in `ReactionGraph`, and a catalytic cycle is one. Tasks are (node, template, component, level, stage). Edges: level k depends on level k−1 for the same node; a stage depends on the stage before it at its level; refinement depends on the last optimisation level; a gate depends on its tier's tasks at the gate level; the cycle analysis depends on every cycle state. Reaction-graph edges are carried into RunData for the view and never order tasks. |
| R3 | Cure shape (Q-B1 A) | geomeTRIC in a `multiprocessing` **spawn** child; the engine is in the parent | The child imports only `geometric`, `numpy` and the eta worker module, which imports nothing from `engines`, torch, rdkit or fairchem (an import-isolation test). It makes exactly the lower-level calls of today's `GeometricOptimizer._run` (ADR-0024's rule stays; ADR-0039's CLI cross-check is unaffected). Protocol over a `Pipe`: child `eval(coords float64 bytes)` → parent `result(energy, gradient bytes)` or `engine_error(code)`. Then child `done(result)` or `failed(kind, detail_code)`. The parent's bridge does `engine.evaluate`, the v0.7.0 frame append (R13) and the tally, so frames, metrics and keys are unchanged. The child runs in its own temp cwd (v0.7.0 R8 holds). The chdir lock becomes unnecessary but stays as defence. The child has its own logging, so the parent's handlers are untouched. Linux: `PR_SET_PDEATHSIG` via `ctypes` where available, plus pipe-EOF exit, so a killed parent leaves no child (G4). One persistent worker per run, restarted after a kill; PM1 measures spawn overhead. |
| R4 | Watchdog | **Inactivity**, not wall time | The parent waits for each child message with `poll(inactivity_budget_s)`. On expiry: SIGKILL the child, join it, raise `OptimizerStallError(inactivity_budget_s, last_gap_s)`. There is no total wall budget: geomeTRIC's `maxiter` bounds the request count, and a run that keeps calling the engine is progressing. Host load scales healthy gaps and stalls alike, but PM2's margin (≥ 20×) keeps healthy runs far inside the budget, which makes the v0.7.0 L1 problem moot. Recorded per stall row: `inactivity_budget_s`, `last_gap_s`, `budget_kind: "inactivity"`. A hard SIGKILL also covers ADR-0048's native-stall limit. |
| R5 | Cure adoption and records | One reason family, additive | Pre-relax stall → `pre_relax_failed:OptimizerStallError`: it already matches `_EXCLUSION_REASON` `pre_relax_failed:\S.*`, so no regex change is needed. Species `geometry_opt` stall → the conformer is dropped `optimizer_stall` (additive member of the species drop reasons). The v0.7.0 fallback runner's graft pre-relax stall → `graft_pre_relax_stall`, which **stops** (a time/host fault, as `graft_pre_relax_timeout` does under R4). The R6 stall cap (k = 2, reports) counts stalls as it counted timeouts. `deadline`/`PreRelaxTimeout` is retired from `_PreRelax` and kept importable for old rows. Old cached `PreRelaxTimeout` rows still load and replay (a stated limit; a fresh store retries). |
| R6 | Keys under the cure | Unchanged if PM1 is byte-equal | The optimizer identity (`opt.name`, `opt.version`) stays the same, and the process mode is a runtime argument, unkeyed per ADR-0016. If PM1 fails, the lead files the TJ row: bump `opt.version` (keys change; old caches re-run once) or keep in-process for the affected engine. |
| R7 | Scheduler order | Serial, deterministic | Phase A: for tier p ascending, for level in `opt_level_ids`, for node in (id order), for template in rank order (only while falling through), run the node's stages at that level. After tier p at `gate_level_id` (default: the last optimisation level), evaluate every typed `PathwayPruningRule` whose pathways are complete. A pruned node gets status `pruned` and no task runs. Phase B: for level in `refine_level_ids`, for every computed, unpruned node in (tier, id) order, run the refinement. Phase C: each `CycleSpec` → the analyzer at `energy_level_id`. Untyped `PruningRule`s prune nothing and are reported `rule_not_executable` (v0.6.0 behaviour; resolve verifies). The order is the sort key `(phase, tier, level index, node id, template rank, component index, stage index)`, written into `SchedulerRun.tasks`. |
| R8 | Gate level | Gate on optimisation-level energies by default | Priority gating exists to avoid compute (Hypothesis 2), so refining before gating would spend DFT on pathways about to be pruned. A plan may set `gate_level_id` to a refinement level, which moves that level's tier-1 refinement into Phase A, recorded. |
| R9 | Engines in one process | Release between level groups | The scheduler builds one engine per level and releases it before the next level: `close()` if present, `del`, `gc.collect()`, and `torch.cuda.empty_cache()` when torch is loaded. PM3 decides whether that suffices. If not, each refinement level runs in a per-level child process (the same spawn machinery). MACE's process-wide `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1`: if v0.7.1 has not fixed it (save and restore around `import mace`), slice 07 does, in engines. The `mlip-mace` and `mlip-uma` extras conflict, so they never share an env. |
| R10 | Species fallback (general, non-TS) | Allow-list, as v0.7.0 R4 | A species node falls through to the next ranked template only when `run_species` raises `EnsembleEmptyError` and **every** dropped conformer's reason is in {`not_a_minimum`, `optimization_failed`}. Anything else stops the node `stopped:<reason>`: any `scf_convergence`, `optimizer_stall`, an unknown string, or `EngineError` (which propagates). TS nodes use v0.7.0's `run_ts_with_fallback` unchanged. A test enumerates the drop-reason set, so a new reason fails until it is classified. Recorded as v0.7.0's `FallbackRecord`. |
| R11 | Charge | Refuse at bind time | Any node with a template component at charge ≠ 0 or multiplicity ≠ 1 → `charged_run_not_supported_v080` (v0.7.0 R5; TJ's v0.10.4 charge enablement). The analyzer itself is charge-agnostic and checks charge balance (R13). |
| R12 | Energetic span maths | Kozuch–Shaik as published; conventions pinned by the transcriptions | Inputs: cycle states in order I₀, T₀, I₁, T₁, …, Iₙ₋₁, Tₙ₋₁ (strict alternation, n ≥ 1), each G in kcal/mol relative to I₀, and ΔG_r. δE is the max over (Tᵢ, Iⱼ) of `Tᵢ − Iⱼ` when i ≥ j, else `Tᵢ − Iⱼ + ΔG_r`. The paper's index and sign convention is copied from PM6's source and tested on its examples, not re-derived. TOF_span = (k_BT/h)·exp(−δE/RT). TOF_sos is the full expression: numerator `exp(−ΔG_r/RT) − 1`, positive for an exergonic cycle (DV-04 is the starter's inverted sign), over Σ exp((Tᵢ − Iⱼ − δG′ᵢⱼ)/RT), with log-sum-exp, no clamping, and finite or refuse. X_TOF per state, from the published formula. Identities tested beyond the paper: a one-step cycle analytic; TOF_sos → TOF_span when one term dominates (asserted on a constructed case); ΣX_TOF over TSs and over intermediates, **each tested against the paper's statement** before becoming a gate (architect memory says each sums to 1; unverified). Constants from `eta_rxncat.thermo` (ADR-0026). Pure `math`, no numpy. |
| R13 | Cycle mass balance | Checked, never inferred (Q5 A) | Each `CycleState` = a node + `free_species` (graph nodes of kind reactant/product with counts: substrates not yet consumed, products released). Each state's element multiset and total charge (node template + free species) must equal I₀'s. `overall_reactants`/`overall_products` must balance, and ΔG_r = ΣG(products) − ΣG(reactants) at the energy level. A mismatch refuses `composition_mismatch:<state>`. A state without a computed G → `missing_state:<node>`. ΔG_r ≥ 0 → `not_exergonic` (reported; no TOF). |
| R14 | Off-cycle sinks | Reported | `off_cycle_sink` nodes are listed with G. One below I₀'s G gets `off_cycle_sink_below_tdi:<node>` in `EnergeticSpanResult.notes_codes` (the resting state may be off cycle; not modelled). |
| R15 | Refinement levels (Q-B3 C) | Three kinds | `refine` level kinds: **`single_point`**: E at the level on the last optimisation geometry; G = E_ref + G_corr(opt level). Species reuse `run_species(single_points, energy_source="single_point")`. For TS ensembles it is new: each member is refined and the ensemble re-summed with v0.6.0's Boltzmann rule; members are not re-deduped, since geometry is unchanged. **`reoptimize`**: a species runs `run_species` at the level seeded with the previous level's kept geometries, **re-deduped after the geometry change** (lesson). **`ts_refine`**: P-RFO at the level from the previous level's TS, seeded with the level's Hessian, then a frequency at the level. Gates are those of the level's engine family (DFT gates as UMA does, ADR-0047). A failed refinement is recorded per node and never silently replaced by the lower level. One DFT Hessian job at a time (TJ host rule). `cartesian_basis=True` for Gaussian 6D references (ADR-0041). |
| R16 | RunData v1 additions | Additive optional sections; version stays 1 | `network` (nodes, edges, tiers, pruning decisions), `cycles[]` (`EnergeticSpanResult` per cycle) and `run_summary` (task counts by status, rows created, hits, engine calls). v0.7.0's rule: "additive optional keys keep the version; … adding an enum value bumps it". New enums inside **new** keys are additive. Existing enums gain no members. The red team should check this reading. `schema/run_data.v1.schema.json` is regenerated (drift test) and a `CHANGES` entry added. The exporter gains `export_scheduler_run(run, store)`. The v0.7.0 `RunRecord` path is unchanged. Codes, never messages (R15 of v0.7.0). |
| R17 | Network view (Q-B4 B) | Vendored Cytoscape.js, read-only | Pinned per PM5 and vendored like 3Dmol (v0.7.0 R20): integrity re-verified at build, `LICENSE-cytoscape.txt`, `SOURCES.md` inventory, a sha256 test. `EtaView.networkView(element, runData, id) -> {update, destroy}` reads only `RunData.network`/`cycles`. Elements are built with `textContent`-equivalent data (no HTML labels), and the R14 sink scan extends to it. Layout is deterministic (a preset layout from positions computed in JS from `network` by a fixed rule: cycle states on a ring, others layered by tier), and no randomised layout runs. Node click calls the existing components by id. |
| R18 | Audit floor | Python static table | `index.html` gains a Python-rendered network table (node, kind, tier, pathway, status, template used, G_rel per level) and a cycle table (states, δE, TDI, TDTS, TOF_span, TOF_sos, X_TOF). There is no static drawing. The view never rests on JS alone (v0.7.0 R17). |
| R19 | CSP | Unchanged unless PM5 proves need | The v0.7.0 CSP plus only what PM5 records. `'unsafe-eval'` is refused, which is stop-and-report. |
| R20 | Graph | Two new nodes | `eta_rxncat_scheduler`: `src/eta_rxncat/orchestrator/scheduler.py`, `run_plan.py` (binder), `_runlock.py`, `refine.py`, `tests/unit/orchestrator/test_scheduler*.py`, `test_run_plan*.py`, `test_refine*.py`, `test_resume*.py`. Edges → core, store, selectivity, species_runner, optimize, engines, thermo, conformers, mapping, energetic_span. `eta_rxncat_energetic_span`: `src/eta_rxncat/orchestrator/energetic_span.py`, `tests/unit/orchestrator/test_energetic_span*.py`. Edges → core, thermo. The other touched nodes: core (contracts), optimize (worker), selectivity (cure adoption, stall cap counting), species_runner (`optimizer_stall`), review, cli (`run`), engines (MACE env, only if v0.7.1 has not done it), scaffold (package data for the Cytoscape asset). `tests/integration/**` ownership follows v0.7.1's graph. The species_runner `tests/unit/orchestrator/**` glob overlaps the new test globs; the overlap is recorded as in v0.7.0 R19. |
| R21 | Ledger caps | Compress first | Measured at `9af416e`: scaffold 1994, engines 1991, optimize 1981, core 1973, thermo 1934, conformers 1841, mapping 1878, store 1804, hw_probe 1732, selectivity 1281, species_runner 1215, cli 1118, enumerator 911, review 891. Slice 01 compresses core and optimize (and engines if touched) to ≤ 1700 with `--description-file` before any slice adds text. New nodes ≤ 1500. `apply-review` caps at 2000. |
| R22 | Run lock | `flock` on the store file | `_runlock.acquire(path)` takes `fcntl.flock(LOCK_EX \| LOCK_NB)` on an fd of the store file for the run's lifetime, else `StoreInUseError` (no wait). No new file is created (ADR-0002). It is independent of SQLite's POSIX locks on Linux and macOS (PM7). A killed holder releases with its fd. `ArtifactStore`'s own API is unchanged, and a direct `ArtifactStore` open still follows ADR-0015. |
| R23 | Store carry-forward | Verify v0.7.1 | `open_timeout_s=inf` → OverflowError, and an open waiting behind an active writer. If v0.7.1 has not fixed the first, slice 07 refuses non-finite `open_timeout_s` with `ValueError` (consistent with the no-NaN/inf rule). The second is answered by R22: a second *run* is refused before it opens. |
| R24 | Determinism and the record | Canonical, timings separate | `SchedulerRun` serialises canonically (sorted keys, v0.7.0 R14's float rule). Wall times and host load live in `SchedulerRun.timings`, excluded from the G4/G10 byte-equality. `plan_sha256` is the sha256 of the canonical plan JSON. |
| R25 | Starter | Reference only | DV rows below. The starter's scheduler and analyzer are not copied. |

### PROPOSED lore (TJ approves with `/hyper-lore-approve`)

- **ADR-A:** geomeTRIC runs out of process under an inactivity watchdog. It supersedes ADR-0048 and
  ADR-0051's budget clause (the stall cap stays) and amends ADR-0024's in-process wording; the
  lower-level-API rule stays (Q-B1 A; R3–R6).
- **ADR-B:** `RunPlan` sits beside schema 1; the task DAG is not the reaction graph; the store is the
  checkpoint and a single-writer lock guards it (R1, R2, R22–R24).
- **ADR-C:** scheduler order, the gate level, engine release, and the species fallback allow-list (R7–R10).
- **ADR-D:** energetic-span conventions, mass balance and off-cycle reporting (R12–R14).
- **ADR-E:** RunData v1 additive network/cycles sections and the vendored Cytoscape.js read-only view
  (R16–R19). It amends ADR-0049's "Cytoscape.js MIT is a candidate".

### Proposed master-plan changes (PROPOSED ADR; `PRDs/` untouched)

1. **v0.7.1** (new): a quality point release of integration tests and a review pass, between v0.7.0
   and v0.8.0.
2. **v0.8.0** title: "… & Read-Only Network View". Add the out-of-process optimizer, the `RunPlan`,
   `eta-rxncat run`, and DFT TS refinement on TS1a_n.
3. **v0.10.x** catalyst-family stage, as TJ decided; recorded by the lead's roadmap ADR if one
   exists. Otherwise it is listed here for TJ's edit.

### Blast radius (hypothesis; the lead re-measures with `hyper_ledger.py impact` after slice 01)

- **New:** scheduler, energetic_span.
- **Touched:**
  - core: contracts;
  - optimize: the worker; `geometric_impl` changes from bridge to parent;
  - selectivity: pre-relax adoption, stall counting;
  - species_runner: `optimizer_stall`;
  - review: sections, exporter, view, assets;
  - cli: `run`;
  - scaffold: package data, README;
  - engines: only for MACE env.
- **Untouched:** store (R22 lives in the scheduler), thermo, conformers, mapping, enumerator,
  hw_probe.
- Measured context: `hyper_ledger.py impact --nodes eta_rxncat_optimize` should show selectivity,
  species_runner, mapping and conformers in reverse `depends_on`. Resolve runs it at the base.

### Contracts (slice 02; named field by field here, and slices reference this section, never restate it)

`core/run_plan_models.py` (`CoreModel`, units in names, no numpy; exported from `eta_rxncat.core`):

- `LevelOfTheory(id, engine_stage: StageConfig, engine_runtime: dict[str, ScalarValue] = {},
  optimizer: Literal["geometric", "prfo"] | None, optimizer_options: dict[str, ScalarValue] = {})`.
  `engine_stage.kind` is ignored; the scheduler sets it.
- `RefineLevel(level_id, kind: Literal["single_point", "reoptimize", "ts_refine"], only_lowest_bool:
  bool = False)`.
- `SpeciesBinding(node_id, template_id, component_index: NonNegativeInt, smiles,
  conformer_options: dict[str, ScalarValue] = {})`. The binder checks that `AddHs(smiles)` element
  order equals the component's `symbols`, and that perceived bonds at the declared charge are equal;
  otherwise `binding_atom_order_mismatch`.
- `TSTemplateBinding(template_id, forming_bonds: list[tuple[int, int]], constrained_core: list[int],
  expected_face: tuple[int, ...] | None = None, orientation_centers: list[int] = [])`.
- `TSBinding(node_id, templates: list[TSTemplateBinding], reactant_node_ids: list[str])`. Templates
  are in rank order; at least the rank-1 template is bound.
- `FreeSpecies(node_id, count: PositiveInt)`;
  `CycleState(node_id, kind: Literal["intermediate", "transition_state"], free_species: list[FreeSpecies] = [])`.
- `CycleSpec(id, states: list[CycleState] (≥ 2, alternating, starting with an intermediate),
  overall_reactants: list[FreeSpecies], overall_products: list[FreeSpecies])`.
- `RunPlan(schema_version: Literal[1], graph: ReactionGraph, levels: list[LevelOfTheory] (≥ 1),
  opt_level_ids: list[str] (≥ 1), refine_levels: list[RefineLevel] = [], gate_level_id: str | None,
  energy_level_id: str | None, species: list[SpeciesBinding], ts: list[TSBinding],
  ensemble_options: TSEnsembleOptions, ts_fallback_bool: bool = True, cycles: list[CycleSpec] = [])`.
  - Every id resolves.
  - Every non-TS node's components and every TS node are bound.
- `TaskOutcome(task_id, phase: Literal["A", "B", "C"], node_id, template_id | None, level_id | None,
  stage_kind | None, status: Literal["computed", "cached", "pruned", "failed", "stopped",
  "skipped_upstream"], reason_code | None, stage_keys: list[str], engine_calls: NonNegativeInt,
  rows_created: NonNegativeInt)`.
- `GraphNodeResult(node_id, status: Literal["computed", "pruned", "failed", "stopped", "unbound"],
  template_id_used | None, fallback: FallbackRecord | None, g_hartree_by_level: dict[str, float],
  reason_code | None)`.
- `EnergeticSpanResult(cycle_id, energy_level_id, temperature_k, delta_g_rxn_kcal_mol,
  g_rel_kcal_mol_by_state: dict[str, float], energetic_span_kcal_mol | None, tdi_node_id | None,
  tdts_node_id | None, tdts_before_tdi_bool | None, tof_span_per_s | None, tof_sos_per_s | None,
  x_tof_by_state: dict[str, float], refused_reason | None, notes_codes: list[str])`. Compared lists
  are keyed dicts (lesson: order-free).
- `SchedulerRun(schema_version: Literal[1], plan_sha256, eta_version, nodes: dict[str, GraphNodeResult],
  tasks: list[TaskOutcome], selectivity: SelectivityResult | None, pruning: list[PruningDecision],
  cycles: dict[str, EnergeticSpanResult], timings: dict[str, float])`.

**Closed binder refusal set:**
- `unbound_node:<id>`
- `unknown_level:<id>`
- `binding_atom_order_mismatch:<node>/<template>/<i>`
- `charged_run_not_supported_v080:<node>`
- `cycle_not_alternating:<cycle>`
- `cycle_unknown_node:<cycle>/<node>`
- `composition_mismatch:<cycle>/<state>`
- `ts_binding_missing_rank1:<node>`

**Functions:**
- `bind_plan` and `plan_from_candidate` in `orchestrator/run_plan.py`;
- `run_plan(plan, store, *, kill_after_engine_calls=None)` in `orchestrator/scheduler.py`
  (`kill_after_engine_calls` is test-only: the unit harness passes it, the CLI never does);
- `refine_ts_ensemble` in `orchestrator/refine.py`;
- `analyze_cycle(spec, g_hartree_by_node, *, temperature_k, thermo_config)` in
  `orchestrator/energetic_span.py`;
- `GeometricOptimizer(process="worker" | "inline")` in `optimize/` (`inline` is kept for PM1 and
  tests only);
- `export_scheduler_run` in `review/`;
- `eta-rxncat run PLAN --store PATH [--out DIR]` in `cli.py`.

### Heavy-run rule (normative; v0.7.0's rule, extended)

- **A blocking host check before each GPU/engine command,** as a separate call or a loop that exits
  non-zero, never echo-then-run. The output is kept in the proof. Checks:
  1. `nvidia-smi`: no other compute process;
  2. `MemAvailable` ≥ 12 GiB;
  3. `ps`: no other eta E2E/pytest/xtb, and no process from any rig (count metis too) with nice < 10
     using ≥ 100 % CPU or ≥ 2 GiB RSS.

  A niced (≥ 10) job may run alongside and is logged.
- **One plan per command,** and one engine level group active at a time inside it. **DFT Hessian
  jobs: one on the host at a time, and eta has priority (TJ).**
- **Timeouts:** `timeout 3600`, except DFT TS refinement and the E2E unit commands, which use the
  budget PM4/PM2 measure (proposed `timeout 5400`). A timeout is stop-and-report.
- **Environment:** `ETA_RXNCAT_XTB=~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb`,
  `ETA_RXNCAT_ACCEPTANCE=1`, `TMPDIR=<home>/.cache/eta-rxncat-tmp`, all asserted in the
  proof. Every engine command runs from a scratch cwd. Never run beside the lead's announced
  quiet-host holds.

### Starter discrepancies (DV rows for `docs/prd/v0.8.0/DISCREPANCIES.md`, slice 01)

The zip has 39 files. Against the v0.7.0 zip, it adds `orchestrator/energetic_span.py`,
`orchestrator/scheduler.py` and `tests/integration/test_v080_orchestrator.py`; drops
`mapping/enumerator.py` and `tests/unit/test_v070_enumerator.py`; and changes the plan copy,
`pyproject.toml` and `__init__.py`.

| Row | Starter | Starter does | eta v0.8.0 |
|---|---|---|---|
| DV-01 | plan copy | `ad092dff…` (the older copy shared by the v0.1.0–v0.6.0 zips), not the authoritative `ea483e29…` that the v0.7.0 zip carries. It puts Human Fixture Tier 5 in v0.8.0 and numbers the PRs 14/15 | PLAN_DISCREPANCIES PD-011/PD-012 already cover it (no new PD row); T5 stays v0.9.0 |
| DV-02 | `mapping/enumerator.py` | absent (the v0.7.0 zip had it) | eta keeps v0.7.0's enumerator; `plan_from_candidate` consumes it |
| DV-03 | `compute_energetic_span` inputs | Hartree lists in two parallel arrays; no alternation, length or mass-balance check | `CycleSpec` with alternation, mass balance and kcal/mol (R12, R13) |
| DV-04 | sum-over-states TOF | numerator `1 − exp(−ΔG_r/RT)`, which is negative for exergonic cycles, then `max(…, 0)` → **0 for every exergonic cycle** | `exp(−ΔG_r/RT) − 1`, per the published form (R12) |
| DV-05 | exponent clamp | `min(x, 500)` silently caps the span and the sums | log-sum-exp; refuse non-finite |
| DV-06 | ES outputs | no X_TOF, no TDTS-before-TDI flag, no refusals | R12 fields |
| DV-07 | `GraphOrchestrator._run_node` | rank-1 template only; `RuntimeError` on TS validation failure | ranked fallbacks: v0.7.0 R4 for TS, R10 for species |
| DV-08 | free energy | a node without a Hessian takes G = E_elec, mixing E and G silently | a G only from thermo; no G → `missing_state` |
| DV-09 | single point | an SP replaces energies wholesale and is not tied to the frequency geometry | R15 `single_point` uses the optimisation geometry and G_corr from the opt level |
| DV-10 | gating | `evaluate_pruning_rules` → aborts **all** later tiers | v0.6.0 typed per-pathway pruning (ADR-0046) between tiers |
| DV-11 | resume / lock / determinism | cache counters only; default store; no lock; no record | R22–R24, G4 |
| DV-12 | `pyproject.toml` | `version = "0.8.0"`, `ruff>=0.8.0` | bump in slice 17; ruff pin not adopted |

Plan-vs-code rows (appended as a "Plan-vs-code (v0.8.0)" section under the PLAN_DISCREPANCIES table,
with the table, hashes and PD ids unchanged; v0.7.0 R29):
- "priority-ordered DAG scheduler" is read as a serial task DAG (R2, R7); there is no parallel
  execution.
- "stage-decomposed crash recovery" is store-as-checkpoint plus the lock, proven by kill-and-resume.
- "multi-stage refinement (MLIP/xTB -> DFT)" includes a DFT TS refinement on TS1a_n (Q-B3 C).
- "sum-over-states analyzer" is the full TOF expression plus X_TOF.
- The out-of-process optimizer and the network view are TJ additions (rows `7c6cecb9`, `d35f1d82`;
  placement A).

### Dependencies

- **No new Python dependency.** The worker uses stdlib `multiprocessing`/`ctypes`/`fcntl`.
- **Vendored output asset:** Cytoscape.js (MIT, version pinned by PM5). No JS toolchain.
- geomeTRIC stays in `opt-geometric` (ADR-0023).
- Inputs come from v0.7.0 (RunData v1, components, `run_ts_with_fallback`, frames) and from v0.7.1
  (integration-test layout, possibly the store and MACE fixes).

## 6. Negative Constraints

- **DO NOT** change `ReactionGraph` schema 1, any promoted fixture, `score_selectivity`, the P-RFO
  algorithm, the sampler, `graft`, or v0.7.0's R4 allow-list.
- **DO NOT** let reaction-graph edges order tasks, or schedule anything in parallel.
- **DO NOT** let a refinement failure fall back silently to a lower level's energy, or mix E and G.
- **DO NOT** call an engine in the geomeTRIC child, import torch/rdkit/fairchem/eta engines there, or
  give geomeTRIC anything but the API calls eta makes today. Never open, read, patch or vendor
  geomeTRIC source.
- **DO NOT** keep a wall-time budget on geomeTRIC once the inactivity watchdog lands, or use
  `PyThreadState_SetAsyncExc` in new code.
- **DO NOT** leave a worker process alive after its run or its parent dies.
- **DO NOT** downgrade Q-B3 C to SP-only refinement without TJ's word (PM4).
- **DO NOT** run two DFT Hessian jobs, or two engine commands, at once, or skip the blocking host
  check.
- **DO NOT** run a charged/open-shell node on an engine in v0.8.0.
- **DO NOT** infer cycle composition or charge; check them (Q5 A).
- **DO NOT** recall energetic-span formulas or literature numbers from memory: transcribe them from
  the PM6 source, and TJ confirms them.
- **DO NOT** add an enum value to an existing RunData enum, or change a key's meaning or unit,
  without a `schema_version` bump.
- **DO NOT** loosen the CSP for Cytoscape.js beyond PM5's record, load anything over the network, or
  use `innerHTML`-class sinks or HTML labels.
- **DO NOT** vendor an unpinned, unverified or non-MIT build of Cytoscape.js, or let any Python module
  import it.
- **DO NOT** let two runs write one store.
- **DO NOT** put messages, timestamps, absolute paths, usernames or hostnames in any bundle file.
- **DO NOT** copy starter code. Do not hand-edit `architecture.yml`, and run the updater once per
  slice.
- **DO NOT** promote a candidate, or read `tests/candidate_outputs/` or `spec/archive/` in stage work.
- **DO NOT** touch `missions/release-0.7.0/`, `PRDs/`, or Eta_Scripts/nMap.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| The out-of-process path changes results (spawn, BLAS threads, IPC float rounding) | Raw float64 bytes; PM1 byte-identity gate; R6 TJ row if not equal. |
| Watchdog kills a healthy slow run under load | PM2 measures max gaps idle and loaded; ≥ 20× margin; the budget is recorded per row; G11 reports max gap. |
| Orphan workers after SIGKILL of the parent | PDEATHSIG + pipe EOF; G4 checks `ps` for children after every kill. |
| Spawn overhead across hundreds of optimisations | Persistent worker per run (R3); PM1 measures it. |
| Binder keys drift from v0.6.0 (G2/G10 impossible) | Slice 06 gates key parity offline against keys rebuilt by `build_stage_key` from the v0.6.0 E2E inputs; stop-and-report names the differing payload field. |
| VRAM not freed between UMA and DFT in one process | PM3; R9 per-level child fallback. |
| DFT TS refinement does not fit or converge on 7.5 GiB | PM4 before build; TJ row with numbers; never a silent downgrade. |
| ES sign/index conventions wrong (as in the starter) | Conventions copied from PM6's source; TJ confirms the transcriptions; R12 identities; DV-04 test case. |
| A gate on low-level energies prunes the wrong pathway | R8 default stated and recorded; `gate_level_id` override; pruning decisions in RunData and the view for TJ's audit. |
| Cytoscape.js needs eval/workers or carries network code | PM5 grep and CSP test; stop-and-report. |
| flock interferes with SQLite locking | PM7; sidecar-lock fallback. |
| Scope: 17 slices | Resolve may merge (09→07, 15→13); conformer/frequency/topology views and T5 stay out. |
| Usage limit mid-slice ("Run all, accept the stop") | Every slice leaves a clean or committed tree and resume steps on its row; candidate-writing E2Es are per-unit commands. |

## 8. Success Metrics

- **G1–G2:** unit suites green; one test per binder refusal; round-trip; core import isolation; Tier 4
  binder keys byte-equal to the v0.6.0-rebuilt keys.
- **G3:** exact task order on a toy graph (golden `tasks` list); gate evaluated once per rule;
  pruned → 0 engine calls; species fallback on the allow-list and only there (an enumeration test);
  `EngineError` propagates; rerun 0 rows / 0 calls.
- **G4:** for every engine-call index k on the toy graph (fake engine in a subprocess), SIGKILL at k,
  then resume: `SchedulerRun` byte-equal except `timings`; extra calls ≤ the calls of the
  interrupted task; no child alive; second-run refusal `StoreInUseError` in < 1 s.
- **G5:** adding a refinement level gives opt/freq hits = N, misses = 0; only new-level rows.
- **G6:** a fake child Python busy loop and a native busy call (`ctypes` libc `pause`/a C loop), each
  killed within budget + 5 s; the PM1 equality test; cwd clean; parent logging handlers unchanged;
  frames equal to the inline path.
- **G7–G8:** every transcribed example within its measured tolerance; R12 identities; refusal per
  reason; fake-engine wiring exact.
- **G9:** TS1a_n at DFT: one imaginary mode, identity gates pass, VRAM ≤ budget or CPU-DF fallback
  recorded, all-hit rerun. ΔG‡ against Liu and the window reported.
- **G10:** Tier 4 per engine equals the v0.6.0 promoted values within their bounds; pruning equal;
  kill-and-resume E2E equal.
- **G11:** 0 command timeouts; stalls (if any) killed and recorded; reported rate and time lost.
- **G12–G13:** schema drift test; the v0.7.0 lenient reader loads v0.8.0 output; Cytoscape sha256 and
  licence pinned; CSP test; sink scan; static tables present; M12 on stubs and on the real bundle
  with known answers (a 3-node toy cycle with a known TDI/TDTS).
- **G14:** the bundle covers every E2E run; `MANIFEST.sha256` verifies; size ≤ 25 MB or decimation
  stated; host-data scan clean; TJ's Phase 3 closed before slice 17.
- **Release:** `uv run ruff check .`, `uv run ruff format --check .` (with the `spec/archive`,
  `spec/process` excludes), `uv run mypy` and `uv run pytest` exit 0; E2E skips = 0 under
  `ETA_RXNCAT_ACCEPTANCE=1`; the verdict gates on suite counts and skips. Candidate commits contain
  candidates only (checked with `git show --stat`). Every doc claim about acceptance is derived from
  the record, and every tolerance is measured, not guessed.
