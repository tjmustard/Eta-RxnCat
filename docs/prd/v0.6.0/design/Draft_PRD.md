---
intent: 'Add a selectivity scorer (multi-pathway TS comparison over core-frozen TS conformer ensembles, Boltzmann-summed pathway barriers, ΔΔG‡ with % ee / % de / regioselectivity, evaluated per-pathway priority-gate pruning) and prove it on TJ''s Tier 4 endo/exo cases (Human Fixture 4).'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0007, ADR-0014, ADR-0019, ADR-0021, ADR-0025, ADR-0026, ADR-0027, ADR-0028, ADR-0031, ADR-0032, ADR-0033, ADR-0035, ADR-0037, ADR-0038]
---

# SuperPRD: Eta-RxnCat v0.6.0 — Selectivity Branching & Competing TS Screening (Human Fixture Tier 4)

*Revision 2, 2026-11-25: TJ's answers to Q1 (B), Q2 (A) and Q3 (A) folded in.*

## Intent

v0.6.0 is the sixth of ten versions. v0.5.0 turns one guess into one verified TS and one
activation barrier. v0.6.0 compares **competing pathways, each an ensemble of TSs**:
- a **TS conformer search** (TJ Q1 B). It samples conformers around a verified TS with the
  reactive core frozen, re-searches each sample with P-RFO, validates it, deduplicates the set
  and Boltzmann-sums it;
- a **selectivity scorer** (`eta_rxncat.orchestrator.selectivity`). It returns per-pathway
  Boltzmann-summed G, ΔΔG‡, the product ratio and the selectivity percentage, labelled ee, de or
  regio by the caller;
- an **evaluated per-pathway priority-gate pruning rule** and a small selectivity runner (TJ
  Q2 A);
- **Human Fixture 4 / TJ's Tier 4**: endo vs exo for Cp + cyclopropene (unmapped: TS1a_n vs
  TS1a_x) and Cp + cyclobutene (mapped: TS1b_n vs TS1b_x, grafted from the cyclopropene TSs), on
  GFN2 and UMA, gated per TJ Q3 A. Candidates are committed for TJ's Phase 3.

Plan (`PRDs/Eta-RxnCat_Living_Master_Plan.md` l.49–51, authoritative per TJ Q1 "A"):
> `PR #12 (feat/selectivity-scorer)`: Implement multi-pathway TS comparison, Boltzmann-weighted
> selectivity barriers, `% ee` / regioselectivity calculation, and priority-gate pruning rules.
>
> `PR #13 (test/e2e-ddg-fixture)`: Run E2E validation against **Human Fixture 4** (competing TS1
> vs. TS2 reaction map -> differential barrier and `% ee`).

- **Base:** main `d94b9c9`, which is the HACF v0.6.6 install. Its parent `34de2b4` is HACF v0.6.5;
  `21ece4e` is the v0.5.0 release on origin/main, tagged `v0.5.0`. The two HACF commits go out
  with v0.6.0.
- **Mode:** delta. `spec/compiled/architecture.yml` has 11 nodes; the blast radius is §5.
- **Author:** the decisions are TJ's (Thomas J. L. Mustard Ph.D.), quoted verbatim. Everything
  else is the architect's proposal, for red team and resolve to test.

### TJ decisions (verbatim; binding)

**v0.6.0 answers.** All three were relayed by `<seat>` on 2026-11-25; TJ chose through
the advisor.

| # | Question (row) | TJ, verbatim | Meaning here |
|---|---|---|---|
| Q1 | Where the competing TSs for "Boltzmann-weighted selectivity barriers" come from (`<queue-item>`; answer row `<queue-item>`) | "B: add a TS conformer search in v0.6.0 (core-frozen conformer sampling around each TS, each re-searched with P-RFO, deduplicated and Boltzmann-summed; about 2-3 more slices) — NOT the recommendation. Mind the memory rule for GPU TS searches." | The TS conformer search is **in scope** (§5 "TS conformer ensemble"). Every pathway's G is a Boltzmann sum over its validated, deduplicated TS ensemble. "The memory rule for GPU TS searches" is the heavy-run gate: a host check (`free -g` plus other rigs' pytest/python) **blocks** each GPU/E2E command in a separate call or by exiting, never echo-then-run, and is recorded in the proof. |
| Q2 | How pruning works before the v0.8.0 scheduler (`<queue-item>`; answer `<queue-item>`) | "A: evaluated per-pathway rule in core + optional pathway labels + small selectivity runner; 1.5 in the Tier 4 fixture, no library default (the recommendation)." | US-002, US-006, §5 "Pruning". |
| Q3 | Tier 4 pass/fail (`<queue-item>`; answer `<queue-item>`) | "A: assertions on both engines (GFN2 gated per pair only if measured to reproduce, else report-only) + UMA within reference +/-2.0 floored at 0.5; pre-build misses come back to TJ (the recommendation)." | G4, §5 "Gates". The windows apply to the **Boltzmann-summed** ΔΔG‡. |

**Standing decisions that bind:**
- **Licence** (11-22, verbatim): "I would prefer to keep ASE out as it would be a major core
  dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for
  DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later.
  But the core remains." and "It's fine that the engine MACE pulls in ASE just not the core."
  geomeTRIC stays out of vendored code and the core runtime dependencies (ADR-0014, ADR-0023).
- **Q1 "A"**: the `PRDs/` plan is authoritative, and `PRDs/` is read-only. **Q2 "B"**: the starter
  zip is reference only. It unpacks byte-identical to `docs/prd/v0.6.0/` with `.ruff.toml`
  `exclude = ["*"]` (ADR-0007), and every plan-vs-zip or plan-vs-code mismatch is logged in
  `docs/prd/v0.6.0/DISCREPANCIES.md` (+ `docs/prd/PLAN_DISCREPANCIES.md` across zips).
- **Q-E1 "Q1. A"**: Tier 4 physics runs in v0.6.0 through v0.6.0's own API. The YAML 5-tier
  harness re-runs all tiers at v0.9.0.
- **Q-E3 "Q3. B, but these may need updating as we define the YAML/JSON format."**: the team
  drafts `tier4_endo_exo_unmapped` for TJ's review. Every fixture YAML stays provisional.
- **Q-E4 "Q4. A but the files attached can be used as reference."**: the forming-bond carbons
  are `[1, 2, 3, 5]` (not `[0, 2, 3, 4]`), applied with a note. The missing geometries come from
  TJ's SIs (`<planning>`). This settles mismatch 4
  (`downstream_exo_minor` used `P1a_n`, C8H10, on a C9H12 pathway): the team transcribes
  **P1b_x** and **TS1b_x** from Liu 2013's SI, as v0.5.0 did for TS3a/TS4a (A3), and TJ
  confirms them at Phase 3.
- **Q-E5 "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become
  standard."**: numeric windows gate UMA only. Sign/ordering that GFN2 reproduces stays gated on
  both engines. Measured: GFN2 endo/exo ΔE 4.86 vs M06-2X 4.79 at Liu's TS1a_n/TS1a_x.
- **Q3 (amended)**: "Build, install, and run these autonomously as to move on to the next
  step/question." A failed GPU run is a finding with its output.
- **Phase 3 is TJ's** (v0.3.0 R1 "R1. A", ADR-0027): novel outputs land in
  `tests/candidate_outputs/v0.6.0/`, and only TJ promotes. The Phase 3 gate is planned before the
  verdict slice, as in v0.5.0.
- **v0.5.0 Phase 3** (`<queue-item>`): "A: 0.75 all (Recommended)".
  UMA barrier tolerance 0.75 kcal/mol; energy 1e-5 Eh, geometry 0.01 Å, xtb barrier 0.01.
- **v0.5.0 Q-TJ4 "A (Recommended)"**: on GFN2 the identity checks (overlap ≥ 0.50, in phase,
  KE ≥ 0.60) are gated alongside convergence and the mode count.
- **v0.5.0 A2 "Q2.  A"**: exactly one mode below −20 cm⁻¹, that mode below −50 cm⁻¹, active-core
  KE ≥ 0.60. Every ensemble member must pass it.
- **Clean room** (v0.4.0 Q1): no seat opens Eta_Scripts or nMap source; no TS-optimizer source is
  read (v0.5.0 A1). v0.6.0 needs no nMap behaviour. If one is needed, only a behaviour spec
  from `incoming/cleanroom-nmap/` crosses.
- **Push**: TJ's standing go covers verdict pass + checks only, and the lead does it. README links
  only Eta_Scripts and the thesis. Author "Thomas J. L. Mustard Ph.D." everywhere. Commits end
  with exactly the two footer lines `Agentic-Assistant: OpenRig (Claude Code harness) · model
  <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)`, with the version read from
  `.agents/hacf-manifest.json` at commit time. No co-author trailer.

## 1. Introduction & Goals

**Problem.** Eta can find and validate one TS from one start and compute its barrier
(`run_transition_state`, `activation_free_energy`). Nothing samples the conformations around a
TS, and nothing compares two TSs:
- there is no ΔΔG‡ and no product ratio;
- `PruningRule` (`src/eta_rxncat/core/graph.py:143`) is a named record (`id`, `description`,
  `parameters`) that is "validated as a schema and by reference, never evaluated";
- `ReactionNode` has no pathway label.

So the plan's Hypothesis 2 has no mechanism. Also, an xtb `EngineError` (v0.5.0: exit 128 on
GFN2 TS4a) propagates out of `run_transition_state`, as its docstring says
(`orchestrator/ts.py:300`). An ensemble run makes many TS searches, and one engine crash would
lose the whole comparison.

**Solution:**
1. `core`: an optional `pathway` label on `ReactionNode`; an evaluated per-pathway pruning rule;
   `TSEnsemble`, `PathwayResult`, `SelectivityResult` models with unit-suffixed keys; a new
   stage kind for TS conformer sampling if resolve needs one (§5).
2. **TS conformer ensemble** (`eta_rxncat.conformers` or `eta_rxncat.orchestrator.ts_ensemble`;
   resolve picks the home). For a verified TS:
   - sample conformers with the core frozen;
   - pre-relax each sample with the core frozen (`relax_constrained_core`, ADR-0032);
   - re-search each with P-RFO (`run_transition_state`) and validate it (A2 + identity);
   - deduplicate (proper-rotation RMSD **and** same reaction mode) and apply an energy window.
3. `orchestrator/selectivity.py`: `score_selectivity`, a pure function. G_p = −RT ln Σ_i
   exp(−G_i/RT) over each pathway's ensemble (log-sum-exp); ΔΔG‡ = G_minor − G_major; ratio
   r = exp(ΔΔG‡/RT); selectivity % = 100 (r − 1)/(r + 1) for two pathways, or each pathway's
   fraction for N. Constants come from `eta_rxncat.thermo` (ADR-0026).
4. `run_selectivity` (Q2 A): for each priority-1 pathway, the seed TS, then its ensemble, then
   the score, then the pruning rule, then the unpruned priority-2 nodes through the species
   runner. Every decision is recorded with its numbers. The DAG scheduler stays at v0.8.0.
5. `orchestrator/ts.py`: an engine error becomes a cached failure row with
   `failed_reason="engine_error"`.
6. Tier 4 inputs, the pre-build measurement, the E2E per recipe, the acceptance record, TJ's
   Phase 3, the verdict and the 0.6.0 bump.

**Audience.** TJ, as user and Phase 3 reviewer; the build seats. Later versions: v0.7.0 (multiple
templates seed more TSs per pathway), v0.8.0 (the scheduler adopts the pruning rule and the
ensemble stage), v0.9.0 (the YAML harness re-runs Tier 4).

**Goals (measurable):**
- **G1.** `score_selectivity` reproduces closed-form values within 1e-12. Cases:
  - two single-member pathways;
  - multi-member pathways (Boltzmann sum, per-member weights summing to 1);
  - ties (50:50);
  - a large ΔΔG‡ with no overflow (no clamp);
  - a temperature change;
  - permuted inputs give the same result.

  The starter's own check holds: 1.7 kcal/mol at 298.15 K → 89.2 ± 0.5 % ee.
- **G2.** The pruning rule prunes exactly the minor pathway's priority ≥ 2 nodes when
  ΔΔG‡ > threshold (strictly), and none otherwise. Unit tests cover both sides and the boundary.
  A pathway with no validated member means no pruning, with the reason recorded.
- **G3.** `run_transition_state` returns `failed_reason="engine_error"` and caches it. A second
  run hits the cached failure. Tested with a stub engine that raises `EngineError`.
- **G4.** TS ensemble, on an analytic or stub surface with known distinct saddles:
  - the search returns exactly the known set after dedup;
  - a sample that converges to a known saddle again is deduplicated;
  - a sample that converges to a different reaction mode (identity fails) is excluded and
    recorded;
  - the frozen core moves ≤ 1e-6 Å in pre-relaxation (ADR-0032 bound);
  - the sampler is deterministic for a fixed seed.
- **G5.** Tier 4, per recipe (GFN2 CPU; UMA `uma-s-1p2p1` CUDA) and per pair (unmapped
  TS1a_n/TS1a_x; mapped TS1b_n/TS1b_x), with every ensemble member passing the v0.5.0 gates for
  its recipe (TJ Q3 A):
  - **Both engines:** endo is the major pathway, and the Boltzmann-summed ΔΔG‡ > 0.5 kcal/mol.
  - **GFN2:** the sign and > 0.5 are gated for a pair only if resolve's pre-build measurement
    shows GFN2 reproduces them for that pair; otherwise GFN2 is report-only for that pair.
  - **UMA only:** the Boltzmann-summed ΔΔG‡ lies within reference ± 2.0, floored at 0.5.
    Unmapped **[2.3, 6.3]**. Mapped **[0.5, 3.8]**, if resolve confirms the +1.8 reference against
    Liu's header G; a different reference is a pre-build return to TJ.
- **G6.** Mapped fixture pruning, checked against TJ's 1.5 kcal/mol using the measured
  Boltzmann-summed ΔΔG‡. If ΔΔG‡ > 1.5, `downstream_exo_minor` (P1b_x) has status `pruned`
  and no engine call. Otherwise it is computed. Both outcomes are recorded.
- **G7.** A second run of every Tier 4 E2E in the same store gives 100 % cache hits on every
  stage that ran in the first run, including sampling, pre-relaxation, `ts_opt` and failure
  rows, and no new rows.
- **G8.** Importing `eta_rxncat.orchestrator.selectivity` loads no `torch`, `pyscf`, `fairchem`,
  `geometric` or `rdkit`. `eta_rxncat.core` still loads no numpy or RDKit.

## 2. Confidence Mandate

**Score: 7/10.** All three TJ questions are answered. The scorer and pruning are small and
closed-form. Confidence drops on the TS conformer search: it is new, its sampler has to work on a
two-fragment TS, and several of its numbers can only be set by measurement (below). Each one is
a pre-build measurement by resolve, or a stop-and-report, never a loosened bound.

**Decided without asking (derivable; red team should challenge):**
- **Standard state cancels.** Both pathways start from the same reactants, so ΔΔG‡ is the same at
  1 M and 1 atm. The scorer **refuses** pathways with different reactant sets.
- **Temperature.** 298.15 K, keyed, from the graph's `ThermoConfig`. The Boltzmann sum, the ratio
  and the TS thermo all use the same T. A mismatch is refused.
- **ee vs de vs regio.** The label comes from the caller. Endo/exo is reported as % de (a DV
  row).
- **Mismatch 4, TS1b_x, P1b_x.** Settled by Q-E4 (above).

**OPEN for resolve, to be decided by measurement before the build (§5 "TS conformer ensemble"
lists the proposals):**
- **M1. Per-search cost** per recipe: one P-RFO TS search plus the frequency stage on GFN2 CPU and
  UMA CUDA, for TS1a_x/TS1b_x-sized systems (v0.5.0 HF-12 measured 3–6 s per Hessian set). The
  ensemble size is fixed only after this.
- **M2. How many distinct TS conformers the Tier 4 TSs have.** These TSs are near-rigid
  bicyclic systems: Cp plus a three- or four-membered ring, no rotors. The only non-core freedom
  is the CH₂ envelope of Cp and the cyclobutene ring pucker. The architect expects 1–2 distinct
  members per TS, which would leave the Boltzmann sum barely exercised by Tier 4. If resolve
  measures every ensemble at one member, that goes to TJ before the build as a new question: add
  a flexible case, or accept unit-level proof of the sum. The draft adds no case on its own.
- **M3.** The mapped pair's reference: TJ's +1.8 vs Liu's header G for TS1b_x − TS1b_n.
- **M4.** GFN2's sign at both pairs, measured at the literature geometries and on the ensembles
  where feasible. This decides G5's GFN2 gating per pair.
- **M5.** Whether the exo graft on TS1a_x converges to Liu's TS1b_x. v0.4.0's M1 was proved on the
  endo TS only. The lists apply to TS1a_x unchanged: keep/delete/alignment were checked in the
  11-23 assessment §d, and the forming carbons are again `[1, 2, 3, 5]`, with C1···C2 and
  C5···C3 at 2.353 Å.

**New TJ questions:** none. M2 is the only candidate, and it becomes one only if the measurement
says so.

## 3. Scope

### In scope
1. **Starter (slice 01).** Unpack `PRDs/Eta-RxnCat-v0.6.0.zip` (36 files) into
   `docs/prd/v0.6.0/` byte-identical with `.ruff.toml` `exclude = ["*"]`; start
   `docs/prd/v0.6.0/DISCREPANCIES.md` with DV-01…DV-07 (§5); leave `PLAN_DISCREPANCIES.md` hashes
   unchanged except PD-010's status.
2. **Core contracts (slice 02):** `ReactionNode.pathway`; the evaluated pruning rule;
   `TSEnsemble`, `PathwayResult`, `SelectivityResult`. All additive; existing YAML loads unchanged.
3. **Engine-error fix (slice 03)** in `run_transition_state`.
4. **Scorer (slice 04):** `score_selectivity`, pure, offline.
5. **TS conformer sampler (slice 05):** core-frozen sampling around a TS, deterministic, offline
   unit tests (G4 sampler parts).
6. **TS ensemble runner (slice 06):** pre-relax, P-RFO re-search, validate, dedup, energy window,
   caching, failure accounting (G4, G7).
7. **Selectivity runner and pruning (slice 07)** (Q2 A).
8. **Tier 4 inputs and pre-build measurement (slice 08):**
   - TS1a_x extracted from TJ's builder (`ast.literal_eval`, never executed);
   - TS1b_x and P1b_x transcribed from Liu 2013's SI, with checks and `SOURCES.md` rows;
   - provisional `t4_endo_exo_unmapped.yaml` and `t4_mapped_selectivity_pruned.yaml` (schema 1,
     `[1, 2, 3, 5]`, P1b_x);
   - resolve's M1–M5 numbers recorded.

   Resolve may run M1–M5 itself before compiling, as in v0.5.0; this slice then only lands the
   files.
9. **Tier 4 E2E (slices 09–10)**, per recipe, candidates committed: 09 unmapped pair, 10 mapped
   pair plus pruning.
10. **Acceptance record (slice 11)**, then the **Phase 3 gate** (TJ), then the **verdict and the
    0.6.0 bump (slice 12)**.
11. Docs: README Features/Roadmap derived from the acceptance record. CHANGELOG is the scribe's.

This is 12 slices against revision 1's 10. The TS conformer search adds 05 and 06, and its
measurement is folded into 08.

### Out of scope (each would otherwise grow sideways)
- **Ground-state conformer search changes**: v0.3.0's search is used for reactants as it is.
- **Sampling of the reactive core itself**, e.g. alternative forming-bond geometries. Those are
  different TSs (another template or pathway), not conformers.
- **The DAG scheduler, graph-wide crash resume and multi-level refinement**: v0.8.0.
- **Energetic span, TOF, TDI/TDTS**: v0.8.0. **Topology audit**: v0.9.0.
- **TJ's YAML schema** (`schema_version: "0.1.0"`, hyperedges, `gating:`): converted to schema 1,
  provisional (Q-E3).
- **Tier 5** and the Dataset A/C pathways.
- **Carry-forward (b)**: the DV-09a/b and `ACCEPTANCE_RESULT.json` xtb `reported.gated_on` text
  omits the R32 identity core. This is a nit in v0.5.0's released record and TJ's call, so it
  stays out of this diff.
- **Carry-forward (c)**: the CHANGELOG is the scribe's. Its `[0.6.0]` entry should say the
  EngineError issue is fixed.
- PySCF/DFT recipes and solvation for Tier 4.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a builder, I want the v0.6.0 starter unpacked as reference so that plan-vs-zip mismatches are logged, not followed. | `docs/prd/v0.6.0/` byte-identical to the zip (per-file sha256); `.ruff.toml` `exclude = ["*"]`; DV-01…DV-07 opened; no `PRDs/` change. | P0 |
| US-002 | As a graph author, I want to label nodes with a pathway so that competing branches can be compared and pruned. | `ReactionNode.pathway: str \| None = None`; every existing YAML/JSON still loads; round-trip test; strict models. | P0 |
| US-003 | As a user, I want an engine crash in one TS search to be recorded, not raised, so that an ensemble or selectivity run reports everything else. | `EngineError` becomes `failed_reason == "engine_error"` with the message, cached as a failure row; a second run hits the cache with no engine call; the docstring is updated. | P0 |
| US-004 | As a chemist, I want ΔΔG‡, the ratio and the selectivity % from competing pathways so that I can predict the major product. | G1. Refuses mixed reactant sets, temperatures and recipe identities (engine name, model `@sha256`, engine version) and empty pathways. Keys: `ddG_dagger_kcal_mol`, `ratio`, `selectivity_percent`, `kind`, `major_pathway`, `temperature_k`. | P0 |
| US-005 | As a chemist, I want each pathway's TS conformers Boltzmann-summed so that a pathway's effective barrier counts every accessible TS conformation (TJ Q1 B). | G_p = −RT ln Σ exp(−G_i/RT) over the validated, deduplicated ensemble; per-member weights reported, summing to 1 within 1e-12; order-free; members outside the energy window recorded, not summed. | P0 |
| US-006 | As a user, I want minor-pathway downstream nodes pruned when ΔΔG‡ exceeds my threshold so that compute is spent on the major pathway (TJ Q2 A). | G2. Pruned nodes have status `pruned` and no engine call (counting wrapper = 0). A decision record holds the rule id, ΔΔG‡, threshold and pruned ids. No library default threshold. | P0 |
| US-007 | As a chemist, I want conformers sampled around a verified TS with its reactive core frozen so that the ensemble explores only the non-reacting atoms. | G4 sampler parts: core atoms identical to the seed TS; deterministic for a seed; samples pre-deduplicated by RMSD; every sample and its seed recorded with sha256. | P0 |
| US-008 | As a chemist, I want each sample re-searched, validated and deduplicated so that the ensemble holds only distinct, verified TSs of the same reaction. | G4 runner parts. Each member passes A2 plus the identity check for its recipe. Dedup uses proper-rotation RMSD and the same reaction mode. Failed members are excluded and recorded with a reason, and the pathway fails only if no member is valid. Cached, G7. | P0 |
| US-009 | As TJ, I want Tier 4's inputs transcribed and checked, and the pre-build numbers measured, so that the fixtures and windows are right before any E2E run. | TS1a_x C8H10/18 and TS1b_x C9H12/21: two fragments; P1b_x C9H12/21: one fragment. Every H has degree 1 and no C is below degree 3. TS1a_x forming pairs are `(1,2)`, `(3,5)`. Header-G arithmetic gives +4.3 (TS1a_x − TS1a_n) to 0.05, and the mapped reference is recorded against +1.8. sha256 and SI page are in `SOURCES.md`. M1–M5 are recorded with host checks. | P0 |
| US-010 | As TJ, I want the unmapped endo/exo pair run per recipe with TS ensembles so that the Boltzmann-summed ΔΔG‡ and the major pathway are proven. | Seeds: Liu's TS1a_n and TS1a_x geometries. Ensembles per US-007/008. Gates per G5. Candidate JSON in `tests/candidate_outputs/v0.6.0/` lists every member, weight and exclusion. Second run: all hits. | P0 |
| US-011 | As TJ, I want the mapped endo/exo pair and the pruning check run per recipe so that mapped selectivity and pruning are proven. | TS1b_x is mapped by grafting cyclobutene onto TS1a_x with the M1 lists and core `[1,2,3,5]`. TS1b_n is mapped as in v0.4.0/v0.5.0. Ensembles, gates per G5, pruning per G6. Seed forming-core RMSD to Liu's TS1b_x is reported (ADR-0031). Candidates committed. Second run: all hits. | P0 |
| US-012 | As TJ, I want an acceptance record and a Phase 3 gate so that I promote the candidates before the verdict. | `ACCEPTANCE_RESULT.json` derived from the candidates and real test outcomes (suite counts and skips gated); the Phase 3 row goes to TJ before the verdict slice; the bump to 0.6.0 only on a pass. | P0 |

## 5. Technical Specifications

### Architecture & trade-offs
- **Pure scorer, separate runners.** `score_selectivity` takes numbers plus identity metadata,
  never engines. The ensemble runner and the selectivity runner are the only parts that call
  engines. This keeps G1/G8 offline and lets v0.8.0 call each piece directly.
- **ΔΔG‡ from Boltzmann-summed pathway G**, not from barriers. With identical reactants this is
  exact. The per-pathway ΔG‡(1 M), ΔG‡(1 atm) and the difference of barriers are also reported,
  as a consistency check within 1e-9 kcal/mol.
- **Starter code is not used** (DV rows).

### TS conformer ensemble (TJ Q1 B; proposals, with reasons)
- **P1. Seeds.** One verified TS per pathway: the v0.5.0 search from Liu's geometry (unmapped) or
  from the graft (mapped). The seed is always member 0 of its ensemble. *Reason:* the ensemble
  can never be worse than v0.5.0's single TS.
- **P2. Sampler (non-core atoms, core frozen).** Proposed: **RDKit ETKDGv3 with `coordMap`**
  pinning every active-core atom (`[0..5]` for Tier 4, which contains the forming carbons
  `[1,2,3,5]`) to its seed coordinates. Settings:
  - the molecule graph is the perceived bond graph of the TS (two fragments; the forming bonds are
    not bonds, per v0.5.0 HF-2);
  - each embedding is aligned to the seed on the core;
  - samples are pre-deduplicated at `pre_dedup_rmsd_angstrom` 0.125 (v0.3.0 default).

  *Reason:* it reuses v0.3.0's ETKDGv3 machinery and licence-clean RDKit. Pinning every core
  atom holds the two fragments in their TS arrangement without a bond across them.

  *Alternative for red team:* systematic rotation of the non-core rotatable bonds from the seed
  (deterministic, but Tier 4 has no rotors, so it would yield nothing).

  *Risk:* ETKDG with a two-fragment `coordMap` may fail or place a fragment badly. M2 measures
  the embed success rate. If it is below 50 %, resolve falls back to the alternative and records
  why.
- **P3. Pre-relaxation.** Each sample is relaxed with the core frozen by
  `relax_constrained_core` (`frozen_atom_indices`, never a dihedral constraint; ADR-0032; bound
  1e-6 Å), the same as v0.4.0's M1. *Reason:* it removes ETKDG strain before P-RFO, which v0.5.0
  showed is sensitive to the start (TS4a).
- **P4. Re-search and validation.** `run_transition_state` with the recipe's v0.5.0 options and
  the same forming bonds. A member is valid only if it passes A2 and the identity check, as
  gated for that recipe (UMA: all; GFN2: Q-TJ4 A). *Reason:* an ensemble member must be the same
  reaction's TS, not a neighbouring saddle.
- **P5. Dedup.** Two valid members are one when both of these hold:
  - the proper-rotation RMSD with H is below `rmsd_dedup_angstrom` 0.125 (ADR-0025 machinery,
    including the automorphism cap);
  - |ΔG| is below 0.05 kcal/mol.

  The lower-G member is kept. A pair under the RMSD bound with |ΔG| ≥ 0.05 is **flagged** and
  both are kept. *Reason:* the v0.3.0 lesson to re-dedup after any geometry change. The energy
  check stops two genuinely different saddles that happen to share a shape from being merged
  silently. **OPEN for resolve:** the 0.05 kcal/mol figure is a proposal that M2 can tighten
  or loosen.
- **P6. Energy window.** Members with G − G_min > **3.0 kcal/mol** are recorded but not summed.
  *Reason:* a member at 3 kcal/mol carries a weight below 0.7 % at 298 K. That matters less to
  ΔΔG‡ than UMA's tolerance does, and the cutoff keeps the sum from depending on poorly
  converged high members. **OPEN for resolve**, with v0.3.0's 6.0 as the alternative.
- **P7. Ensemble size.**
  - `n_embed` is keyed, with a proposed default of 20 per seed. Resolve sets the Tier 4 value from
    M1 (cost) and M2 (distinct members found against n_embed).
  - A cap on P-RFO re-searches per seed (proposed 10, after pre-dedup) bounds GPU time.
  - **OPEN for resolve**, decided by M1/M2 before the build.
- **P8. Failed members.** A sample that fails the search, is refused by validation, fails on an
  engine error (US-003) or converges to a different reaction mode is **excluded and recorded**
  with its reason. The pathway fails only if **no** member is valid, and the seed is always
  tried.
  - *Reason:* one stray sample should not void a selectivity result, and every exclusion is
    visible in the candidate for TJ.
  - *Alternative:* any failure fails the pathway. That is stricter, but on GFN2 (v0.5.0 TS4a)
    it would make most runs fail on noise.
- **P9. Caching.** Every stage is keyed and cached, failures included: sampling (seed sha256,
  options, seed), pre-relaxation, `ts_opt`, frequency. A new stage kind (e.g.
  `ts_conformer_sample`) or reuse of `conformer_search` keyed on the TS seed is resolve's choice.
  The new stage kind is ADR-0038's pattern.
- **P10. Cost discipline.** Every GPU/E2E command runs behind the **blocking** heavy-run host
  check, recorded in the proof (TJ: "Mind the memory rule for GPU TS searches"). UMA ensembles run
  one seat at a time (ADR-0008).

### Reuse of v0.5.0 (re-decided for Q1 B)
- The promoted v0.5.0 fixtures (`tests/fixtures/v0.5.0/t3_ts1a_n.*`, `t3_ts1b_n.*`) are
  **single TSs**. A Boltzmann-summed endo pathway needs new searches, so revision 1's plan of
  reading the endo side from the fixtures no longer holds.
- **Proposal:** the endo seeds are re-searched from the same starts as v0.5.0, in the Tier 4 store.
  The seed (member 0) must reproduce the promoted fixture within v0.5.0's Phase 3 tolerances
  (UMA barrier 0.75 kcal/mol; xtb barrier 0.01; energy 1e-5 Eh; geometry 0.01 Å). That check is
  a **gated regression**.
- The promoted fixtures are never rewritten. *Reason:* this reuses TJ's promotion as the anchor,
  keeps both pathways in one store and one environment, and catches drift from the
  EngineError change.

### Gates (TJ Q3 A)
Every member passes its recipe's v0.5.0 gates. On top of that, the pathway-level gates are G5.
Windows apply to the **Boltzmann-summed** ΔΔG‡. A pre-build measurement (M3/M4) outside a window
goes to TJ before the build, and a run never loosens a bound.

### Pruning (TJ Q2 A)
A typed rule: `metric = "ddG_dagger_kcal_mol"`, the two pathways, `threshold_kcal_mol`
(required, no default), `prune = "minor_pathway_priority_ge_2"`. It is evaluated once, after
every priority-1 pathway has an ensemble result. Today's `PruningRule(id, description,
parameters)` either gains a validated `kind` with typed parameters, or a new model sits beside
it. Resolve picks; either way the change is additive. The Tier 4 fixture sets 1.5.

### Blast radius (graph in delta mode)
`python3 .agents/scripts/hyper_ledger.py impact --nodes eta_rxncat_species_runner,eta_rxncat_core,eta_rxncat_thermo`
→ `eta_rxncat_cli, eta_rxncat_conformers, eta_rxncat_core, eta_rxncat_engines,
eta_rxncat_mapping, eta_rxncat_optimize, eta_rxncat_species_runner, eta_rxncat_store,
eta_rxncat_thermo`.

Nodes expected to be **written**:
- `eta_rxncat_core` (pathway label, pruning rule, ensemble and selectivity models; maybe a stage
  kind);
- `eta_rxncat_species_runner` (`orchestrator/selectivity.py`, `orchestrator/ts.py` EngineError,
  the ensemble runner if it lives here, Tier 4 `tests/e2e/**`; `tests/candidate_outputs/v0.6.0/**`
  must be added to its `files:` globs by the ledger writer);
- `eta_rxncat_conformers` (the core-frozen TS sampler, if resolve puts it here);
- `eta_rxncat_scaffold` (`docs/prd/v0.6.0/**`, README, version).

Read only: `eta_rxncat_thermo`, `eta_rxncat_mapping` (graft, `relax_constrained_core`),
`eta_rxncat_optimize` (P-RFO), `eta_rxncat_engines`, `eta_rxncat_store`.

### Execution checklist (proposed slices)
01 starter + DISCREPANCIES · 02 core contracts · 03 EngineError fix · 04 scorer · **05 TS sampler** ·
**06 TS ensemble runner** · 07 selectivity runner + pruning · 08 Tier 4 inputs + M1–M5 · 09
unmapped E2E · 10 mapped E2E + pruning · 11 acceptance record → **TJ Phase 3** → 12 verdict +
0.6.0 bump.

### Contracts
- `sample_ts_conformers(seed: MolecularState, core_indices, options) -> list[MolecularState]`,
  deterministic.
- `run_ts_ensemble(seed_run, engine, optimizer, ts_optimizer, store, options) -> TSEnsemble`.
  `TSEnsemble`: `members[{index, source, G_hartree, rmsd_to_seed_angstrom, validation,
  weight}]`, `excluded[{index, reason}]`, `flagged_pairs`, `options`, `G_pathway_hartree`.
- `score_selectivity(pathways: Mapping[str, TSEnsemble | Sequence[TSPoint]], *, kind,
  temperature_k) -> SelectivityResult`. Fields: `major_pathway`, `ddG_dagger_kcal_mol` or
  `pathway_fraction`, `ratio`, `selectivity_percent`, `kind`, `temperature_k`, `per_pathway{…}`,
  `pruning{rule_id, threshold_kcal_mol, pruned_node_ids, reason}`.
- `run_transition_state`: signature unchanged; new `failed_reason` value `"engine_error"`.

### Discrepancy rows to open (slice 01)
- DV-01 / PD-010: plan "% ee / regioselectivity"; zip "*(Done when unit tests verify selectivity
  math and branch pruning.)*".
- DV-02: the starter imports `core.reaction_graph.PruningRule(rule_id, metric,
  reference_node_id, target_node_id, operator, threshold, on_fail)`; eta has
  `core.graph.PruningRule(id, description, parameters)`.
- DV-03: the starter's own constants and its exponent clamp at 500, vs eta's thermo constants
  (ADR-0026) and log-sum-exp.
- DV-04: the starter compares two TSs only. The plan says "Boltzmann-weighted", and TJ Q1 B says
  core-frozen TS conformer ensembles.
- DV-05: the starter's `skip_remaining_nodes` is global; TJ Q2 A says per pathway.
- DV-06: TJ's Tier 4 YAMLs vs schema 1; `[0,2,3,4]` becomes `[1,2,3,5]` and `P1a_n` becomes
  `P1b_x` (Q-E4); "% ee" is reported as % de.
- DV-07: the starter has no TS conformer search. It is added per TJ Q1 B.

### Lessons designed in (v0.3.0–v0.5.0)
- Unit-suffixed keys.
- Order-free compared lists: pathways, members, pruned ids.
- **Re-dedup after any geometry change**: after pre-relaxation and after P-RFO.
- Real test outcomes, with the verdict gated on suite counts and skips.
- The candidate rule, including `git show`.
- Tolerances measured, not guessed (M1–M5).
- Every xtb command sets
  `ETA_RXNCAT_XTB=~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb`; otherwise xtb E2E silently
  skips with exit 0.
- A heavy-run host check **blocks** each GPU/E2E command and is recorded in the proof.
- `TMPDIR=<home>/.cache/eta-rxncat-tmp`.
- Doc claims about acceptance are derived from the record.
- `python3` for every framework script.

### Dependencies
No new runtime dependency. RDKit (already the conformer engine) for the sampler; numpy.

## 6. Negative Constraints
- **DO NOT** edit `PRDs/`, `spec/compiled/architecture.yml` (scripts only), `spec/archive/` or
  `tests/fixtures/` (TJ promotes).
- **DO NOT** rewrite the v0.5.0 promoted fixtures. Re-searched seeds are compared against them,
  never written over them.
- **DO NOT** move core atoms during TS conformer sampling or pre-relaxation, and **DO NOT** use a
  dihedral constraint to hold the core (ADR-0032).
- **DO NOT** admit an ensemble member that fails A2 or its recipe's identity gate. **DO NOT** drop
  an excluded member silently; record it.
- **DO NOT** import or vendor `ase`, `sella` or geomeTRIC in core, the scorer or the sampler.
  **DO NOT** read any TS-optimizer or conformer-search source (clean room). **DO NOT** use the
  starter's `selectivity.py` code.
- **DO NOT** put a default pruning threshold in the library.
- **DO NOT** gate GFN2 on a numeric ΔΔG‡ window. Gate GFN2's sign only where M4 shows it
  reproduces (Q3 A).
- **DO NOT** fix the ensemble size before M1/M2 are measured. **DO NOT** loosen a window after a
  run. A miss is a stop-and-report to TJ.
- **DO NOT** run a GPU or E2E command without the blocking host check in a separate call, and
  never echo-then-run.
- **DO NOT** compare TSs from different recipes, model hashes, temperatures or reactant sets.
- **DO NOT** open Eta_Scripts or nMap source. **DO NOT** push, tag or promote candidates. **DO
  NOT** add a co-author trailer.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Tier 4 TSs are near-rigid, so ensembles have one member and the Boltzmann sum is not exercised by the E2E | Unit tests (G1, G4) prove the sum and dedup on multi-member stubs. M2 measures the real count. If every ensemble is one member, it goes to TJ before the build (M2); no flexible case is added without TJ |
| ETKDG with a two-fragment `coordMap` fails or misplaces a fragment | M2 measures embed success; fallback to the systematic alternative (P2); P3 pre-relaxation; P4 identity check rejects wrong saddles |
| Ensemble GPU cost (up to 10 re-searches × 4 TSs × 2 recipes plus Hessians) | M1 measures before the size is fixed; P7 cap; caching (G7); blocking host check; one UMA seat at a time |
| Distinct saddles merged by RMSD dedup | P5 energy check and flagging; both kept when energies differ |
| Mapped ΔΔG‡ (ref 1.8) lies near the 1.5 pruning threshold | G6 accepts either branch against the measured value; unit tests cover both |
| GFN2 gets a pair's sign wrong | M4 before the build; per Q3 A, GFN2 is report-only for that pair |
| Exo graft does not converge to TS1b_x | Stop-and-report with output (as v0.5.0 TS4a, Q-TJ4); M5 checks it before the build |
| Re-searched endo seed drifts from the promoted fixture | Gated regression within v0.5.0 Phase 3 tolerances (§5 "Reuse") |
| SI transcription errors (Liu's two-column layout) | Formula, connectivity and header-G checks (US-009); TJ confirms at Phase 3 |

## 8. Success Metrics
- Unit: G1–G4 and G8 pass, offline.
- Pre-build: M1–M5 recorded, and any window miss or one-member result returned to TJ before slice 09.
- E2E per recipe: both pairs pass G5. Endo is major on every gated engine. The endo seeds
  reproduce v0.5.0 within its bounds. The second run is all hits (G7). No failed checks in the
  acceptance record. Suite counts and skips match it.
- Phase 3: TJ promotes the Tier 4 candidates (ensembles, weights, exclusions) and confirms the
  TS1a_x, TS1b_x and P1b_x transcriptions.
- Verdict pass → version 0.6.0. README derived from the record. DV rows closed by audits.
