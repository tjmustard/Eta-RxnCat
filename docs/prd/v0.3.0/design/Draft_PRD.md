---
intent: 'Eta-RxnCat v0.3.0: generate, optimize and Boltzmann-average conformer ensembles with Grimme quasi-RRHO 1 M thermochemistry behind a replaceable optimizer interface, proved end to end on Human Fixtures 1 and 2.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0001, ADR-0003, ADR-0007, ADR-0010, ADR-0011, ADR-0013, ADR-0014, ADR-0016, ADR-0019, ADR-0020, ADR-0021, ADR-0022]
---

# Draft PRD: Eta-RxnCat v0.3.0, Conformer Generation, GS Optimization & Boltzmann Ensemble Gate (Human Fixture Tier 1 & 2)

- **Author:** `<seat>`. The decisions are TJ's (Thomas J. L. Mustard Ph.D.), quoted verbatim.
- **Row:** `<queue-item>` (revision 1); revision 2 is `<queue-item>` (TJ added T1/T2 and his E2E answers; red team findings are left to resolve).
- **Date:** 2026-11-23.
- **Base:** v0.2.0 at `6523be1` (`feature/eta-rxncat-v0.2.0`). Base is PENDING TJ's decision on fast-forwarding main (`<queue-item>`).
- **Hold:** planning only. The HACF v0.6.1 upgrade is done (`.agents/hacf-manifest.json` `installed_commit` b01d41b). Slice execution starts only when the lead dispatches it after resolve.
- **Inputs:**
  - `PRDs/Eta-RxnCat_Living_Master_Plan.md`, lines 38–40, with the module-boundary and Hypothesis 4 text. This is authoritative (TJ Q1 "A").
  - `PRDs/Eta-RxnCat-v0.3.0.zip`, the reference starter (TJ Q2 "B"), sha256 `ad092dff7de6f43791b9dbb2a6cc9c6ac4a636c7c8acf9afc71db30488366438`.
  - `docs/prd/PLAN_DISCREPANCIES.md`, row PD-007.
  - The v0.1.0 and v0.2.0 code, CHANGELOG, AGENTS.md, ADR-0001…0022 and `spec/compiled/architecture.yml`.

## TJ decisions for v0.3.0 (verbatim, each in its own row)

| # | Question | TJ | Row | Meaning in this draft |
|---|---|---|---|---|
| Q1 | Who writes HF1/HF2, and where do the reference values come from? | "Q1. C" | `<queue-item>` | The team drafts the inputs: HF1 is n-butane anti/gauche; HF2 is 1,3-butadiene + ethylene → cyclohexene at the 1 M standard state. It runs them into `tests/candidate_outputs/v0.3.0/` for TJ to promote. TJ also supplies literature or his own values for the key numbers, requested in `<queue-item>`. |
| Q2 | Default engines | "Q2. A" | `<queue-item>` | GFN2-xTB end to end (conformer ranking, optimization, Hessian) is the default recipe. UMA (`uma_direct`, `uma-s-1p2p1`) end to end is a second recipe the fixtures also run at acceptance. |
| Q3 | geomeTRIC in core, or behind an interface? | "Q3. A" | `<queue-item>` | An `Optimizer` interface. geomeTRIC becomes one optimizer in the optional extra `opt-geometric`, which carries its licence exception. Core and the base install never import it. |
| Q4 | PD-007: the zip's done criteria and the incremental-solvation test | "Q4. C" | `<queue-item>` | Both: the plan scope plus the zip's done criteria. The incremental-solvation test runs on a small single-species stage runner, not the v0.8.0 orchestrator, and benchmark metrics go in the acceptance record. |
| Q5 | Tolerances | "Q5 tolerance, I agreed on recommendation of A" | `<queue-item>` | Regression for both recipes: lowest conformer in the same torsion class (exact), \|dE\| ≤ 1e-5 Eh, G and dG ≤ 0.05 kcal/mol, Boltzmann weights ±0.02 absolute. Accuracy is gated for UMA only: butane gauche − anti within 0.5 kcal/mol and Diels–Alder dG within 2.0 kcal/mol of TJ's values. The xTB deviation is recorded, never pass/fail (§5.7). |
| Q-E1 | 5-tier suite: which version runs each tier | "Q1. A" | `<queue-item>` | Each tier runs in the version that delivers its features: T1/T2 v0.3.0, T3 v0.5.0, T4 v0.6.0, T5 v0.9.0. The full YAML suite re-runs all five at v0.9.0. In this draft that is a forward plan (§5.12), not v0.3.0 scope. |
| Q-E2 | Add T1/T2 to v0.3.0? | "Q2. A" | `<queue-item>` | T1 (1,3-dimethoxybutadiene) and T2 (cyclopentadiene + cyclopropene → P1a_n) join v0.3.0 as two extra E2E cases beside HF1/HF2, which are unchanged. The SMILES are derived from TJ's XYZ with RDKit, for TJ to confirm (§5.8.3). |
| Q-E3 | Missing fixtures | "Q3. B, but these may need updating as we define the YAML/JSON format." | `<queue-item>` | No v0.3.0 effect beyond T1/T2. Every fixture input in this draft is **provisional** until the YAML/JSON format is defined (§5.8). |
| Q-E4 | Index/geometry mismatches | "Q4. A but the files attached can be used as reference." | `<queue-item>` | The approved index fixes concern T3/T5 (v0.5.0+), so there is no v0.3.0 change. T1/T2 use TJ's XYZ as given; their formula and connectivity checks pass (§5.9 H10). The SIs are reference sources (§5.8.4). |
| Q-E5 | Which engine the tier windows gate | "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become standard." | `<queue-item>` | Numeric windows gate UMA only; GFN2 is reported. Sign and ordering checks that GFN2 already reproduces stay gated on both. If the data show GFN2 is insufficient, MACE/UMA/OMol25 becomes the standard recipe, and the record raises that to TJ (§5.7). |
| R1 | Candidate outputs in git | "R1. A" | (relayed by the lead) | Candidate outputs are committed on the feature branch, so TJ can review them from git (§5.8). |
| R2 | HF1 gauche − anti definition | "R2. A" | (relayed by the lead) | Butane ΔG(gauche − anti) is **per conformer**, with no RT ln 2 folded in. The team reports the class population separately (§5.4.8). |

Standing decisions that apply:
- Goal: "The living master plan + start with V0.1.0 then V0.2.0 and so on till V1.0.0. Zips should be unpacked in repo as needed in appropriate sub directories."
- Q2 B: discrepancies are listed in `docs/prd/v0.3.0/DISCREPANCIES.md`.
- "Build, install, and run these autonomously as to move on to the next step/question." A failed engine run is a finding with output, never worked around.
- LICENCE POLICY (14:57Z): "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." (14:59Z) "It's fine that the engine MACE pulls in ASE just not the core."
- geomeTRIC (v0.1.0, 12:49Z): "'B': accept geomeTRIC 1.1.1 now, with a documented licence-gate exception (BSD 3-clause Non-AI; clause 4 restricts AI-training datasets; metadata UNKNOWN in pip-licenses). Record it in the spec/ADR and the licence-gate config." Q3 "A" now moves where that exception lives.
- The author is "Thomas J. L. Mustard Ph.D."; the media/README rules apply; never push; `PRDs/` stays untouched.

---

## 1. Introduction & Goals

**Problem.** v0.2.0 gives six engines that each return energy, forces and a Hessian for one fixed geometry. A chemist's first real question is "what is the free energy of this molecule, or of this reaction?", and nothing in the repo can answer it yet:
- no conformers are generated;
- no geometry is optimized;
- no frequencies or thermochemistry are computed;
- no conformer ensemble is averaged.

The plan's Hypothesis 4 (Grimme quasi-RRHO + 1 M standard state) and its stage-decomposed caching are both still untested ideas.

**Solution overview.** v0.3.0 adds the ground-state free-energy pipeline for one species, and for a reaction made of species:

1. `conformers/`: RDKit ETKDGv3 embedding from a SMILES, then deduplication. Deduplication uses RMSD over proper rotations only, with symmetry-equivalent atoms accounted for, so mirror-image conformers stay apart. After optimization comes an energy-window prune, a re-deduplication, and the conformer degeneracy for mirror pairs.
2. `optimize/`: an `Optimizer` interface. Its first implementation, `GeometricOptimizer`, wraps geomeTRIC 1.1.1 in a sandbox and ships in the optional extra `opt-geometric` (TJ Q3 "A"). It has a soft-mode recovery ladder.
3. `thermo/`: harmonic frequencies from any engine's Cartesian Hessian, with Eckart projection. Rotational symmetry numbers come from the geometry. Grimme quasi-RRHO entropy applies with the 1 M standard-state correction, and Boltzmann ensemble averaging includes degeneracies.
4. `orchestrator/species.py`: a small single-species stage runner. It runs conformer search, then optimization, then frequency (plus optional single points), and caches every stage in the v0.1.0 `ArtifactStore` under the ADR-0001 key. A rerun, or an added solvation single point, recomputes nothing upstream (TJ Q4 "C"). It is not the v0.8.0 DAG orchestrator.
5. Human Fixture 1 (n-butane) and Human Fixture 2 (butadiene + ethylene → cyclohexene) run end to end with both recipes: GFN2-xTB is the default, UMA is the second (TJ Q2 "A"). Results go to `tests/candidate_outputs/v0.3.0/` and are committed for review (TJ R1 "A"). Accuracy is compared with TJ's reference values (TJ Q1 "C").
6. Tiers 1 and 2 of TJ's 5-tier suite (TJ Q-E2 "A") run on the same runner, with both recipes:
   - T1: 1,3-dimethoxybutadiene conformers and Boltzmann G_BA;
   - T2: cyclopentadiene + cyclopropene → endo adduct P1a_n, ΔG_rxn, with an incremental ALPB(dioxane) solvation stage whose cache hits are counted.

   Their literature references come from TJ's own XYZ headers (Liu et al. JACS 2013). Gating follows TJ Q-E5 "C".

**Audience.**
- TJ, as user and reviewer of the fixture candidates.
- The build seats: execute and audit.
- v0.5.0 (P-RFO TS search, behind the same `Optimizer` interface) and v0.6.0 (Boltzmann-weighted selectivity), which build on these contracts.

**Goals (measurable).**
- G1: For a SMILES with explicit charge and multiplicity, the pipeline returns a `ConformerEnsemble` containing, for each kept conformer:
  - the optimized geometry;
  - a validated `ThermoResult`;
  - its degeneracy;
  - its Boltzmann weight.

  The ensemble also carries its Boltzmann free energy.
- G2: Every thermochemistry formula is proved by deterministic tests against hand-derivable values (§5.7, tier D).
- G3: A rerun of a finished species makes zero engine calls. Adding a solvation single point makes exactly one engine call per kept conformer. Both are counted from the store, not inferred.
- G4: HF1 and HF2 pass regression against the outputs TJ promoted, with both recipes. The UMA recipe meets the accuracy bounds of TJ's Q5 "A" (§5.7).
- G5: The base install and `eta_rxncat.core` never import geomeTRIC. The base licence profile no longer needs the geomeTRIC exception.
- G6: T1 and T2 pass their structural and caching checks on both recipes. T2's ΔG_rxn is inside TJ's window on UMA. GFN2's deviation is recorded; it is expected to sit outside the window (§5.7).

## 2. Confidence Mandate

**Score: 9/10.** The scope and tolerances are settled: TJ answered Q1–Q5. Three things remain open, and none blocks planning or the build:
1. **TJ's reference values** (`<queue-item>`) are needed before acceptance, not before the build. The accuracy tests skip-to-fail (ADR-0019) until TJ's values file exists in `tests/fixtures/`, which only TJ writes. Acceptance cannot pass without them, by design.
2. **TJ's confirmation of the T1/T2 SMILES** (derived from his XYZ by RDKit, §5.8.3) is a promotion step like the candidates. It gates acceptance, not the build.
3. **Host facts that only a run can settle** are written as explicit stop-and-report steps, numbered H1–H13 in §5.9. The largest is H5: the run-to-run noise of low frequencies from finite-difference Hessians on float32 UMA forces. If it is too large for the Q5 regression bounds, the build stops and reports. It does not loosen a bound.

**Clarifying questions remaining for TJ:** none for v0.3.0. His reference values are a data request, not a question, and the T1/T2 SMILES confirmation is a promotion step. The open T5 row (`<queue-item>`) concerns v0.9.0 (§5.12). Everything else was derivable from the code, the ledger or the installed libraries, and is recorded here as an architect decision with its evidence (§5.1, "Decisions").

## 3. Scope

### In scope
1. **Starter unpack (builder's first slice):**
   - unpack `PRDs/Eta-RxnCat-v0.3.0.zip` into `docs/prd/v0.3.0/` (ADR-0007: excluded from every gate);
   - write `docs/prd/v0.3.0/DISCREPANCIES.md` with at least the rows in §5.10;
   - change PD-007's status in `docs/prd/PLAN_DISCREPANCIES.md` to decided (TJ Q4 "C").
2. **Core contracts** (`eta_rxncat.core`):
   - `ThermoResult`, `ConformerRecord`, `ConformerEnsemble` and `OptimizationResult`;
   - the existing `ThermoConfig` is reused unchanged;
   - the `PotentialResult` frozen-ness carry-forward (§5.4.6).
3. **`eta_rxncat.thermo`:**
   - normal-mode analysis;
   - rotational symmetry number;
   - Grimme quasi-RRHO thermochemistry with the 1 M standard state;
   - Boltzmann ensemble averaging with degeneracies.
4. **`eta_rxncat.optimize`:** the `Optimizer` interface, its error contract and `GeometricOptimizer` in the `opt-geometric` extra, with a soft-mode recovery ladder.
5. **`eta_rxncat.conformers`:**
   - ETKDGv3 generation from a SMILES with explicit charge and multiplicity;
   - deduplication with proper rotations only;
   - mirror-pair degeneracy;
   - an energy window.
6. **`eta_rxncat.orchestrator.species`:** the single-species stage runner, with store caching, an incremental single-point stage and per-stage benchmark metrics.
7. **Packaging and licence:**
   - the `opt-geometric` extra;
   - geomeTRIC leaves `[project].dependencies`;
   - the licence-gate exemption moves profiles (§5.6);
   - a new `opt-geometric` profile;
   - an ADR that amends ADR-0011.
8. **Human Fixtures 1 and 2:**
   - team-drafted inputs under `tests/data/human_fixtures/`;
   - E2E tests under `tests/e2e/`;
   - candidate outputs to `tests/candidate_outputs/v0.3.0/`;
   - the regression and accuracy comparison against `tests/fixtures/v0.3.0/` once TJ promotes.
9. **Tiers 1 and 2 of TJ's 5-tier suite** (TJ Q-E2 "A"):
   - TJ's XYZ inputs land verbatim under `tests/data/human_fixtures/e2e5/`, with provenance;
   - the derived SMILES go to candidate output for TJ to confirm;
   - E2E tests and candidate outputs, as for HF1/HF2 (§5.8.3).
10. **Acceptance:** both recipes (xtb in a base-plus-`opt-geometric` env; UMA in the uma env plus `opt-geometric`) and the incremental-solvation test. Its record `docs/prd/v0.3.0/ACCEPTANCE_RESULT.json` holds the benchmark metrics (TJ Q4 "C").
11. **Docs:** README Features and Roadmap (derived from records), CHANGELOG `[Unreleased]` (scribe), and `docs/licence-inventory.md` if a new external item appears (none expected).

### Out of scope
- The CREST subprocess (the plan's "optional CREST": not in PR #7; a later version).
- Tiers 3–5 of TJ's 5-tier suite (TS barriers and grafts, selectivity and pruning, the proline cycle). Per TJ Q-E1 "A" they run in v0.5.0, v0.6.0 and v0.9.0; §5.12 records that forward plan. The YAML suite runner (`orchestrator.run_from_yaml`) is v0.8.0/v0.9.0.
- TJ's 5-tier YAML files themselves. They do not load in the v0.1.0 graph schema, and every fixture YAML is provisional until the YAML/JSON format is defined (TJ Q-E3). v0.3.0 takes the T1/T2 molecules, geometries and references from them, not their schema.
- Transition states, P-RFO and imaginary-mode filters (v0.5.0). `ThermoResult` reports imaginary modes, and v0.3.0 only checks that a ground state has none.
- Selectivity, % ee and Boltzmann-weighted barriers (v0.6.0).
- The DAG orchestrator, priority gating, multi-template fallback and crash-resume across a graph (v0.8.0). The species runner resumes per stage through the store, which is all v0.3.0 needs.
- `ReactionGraph` execution. HF2 is a small reaction spec of species and stoichiometry (§5.4.5), not a `ReactionGraph`.
- Head-Gordon quasi-RRHO. The starter lists `head_gordon` without implementing it; v0.3.0 keeps `ThermoConfig.entropy_model: Literal["grimme_qrrho"]` only.
- Automatic charge and multiplicity perception. They are always explicit (AGENTS.md "Scientific standards").
- Conformer generation from a bare XYZ. The starter guesses bonds from XYZ with `DetermineConnectivity` and silently returns the input on failure; v0.3.0 needs a SMILES (§5.4.4). An XYZ seed geometry is only a starting point for `optimize`.
- Fixing the mace `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD` carry-forward. v0.3.0 never runs mace in one process with fairchem, because the two extras still conflict and neither recipe uses mace. It stays a v0.2.0 known issue.
- The store `open_timeout_s=inf` carry-forward. The species runner passes a finite timeout, so the bug is not reached. Fix it when `store/` is next changed for its own sake.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As the builder, I want the v0.3.0 starter unpacked as reference only, with its discrepancies listed, so that later questions can be traced to a row. | `docs/prd/v0.3.0/` holds the 30 zip files byte-identical (sha256 list in the slice), and no gate scans it (ADR-0007). `docs/prd/v0.3.0/DISCREPANCIES.md` lists at least §5.10's rows with file, line and decision. PD-007 in `docs/prd/PLAN_DISCREPANCIES.md` reads `decided (TJ v0.3.0 Q4: "C", row <queue-item>)`. | P0 |
| US-002 | As a library user, I want frozen, strict core contracts for thermochemistry, conformer ensembles and optimization results, so that every stage exchanges validated data. | §5.4.1–§5.4.3 models exist in `eta_rxncat.core`, `extra="forbid"`, frozen, ADR-0003 strict. Every validator in §5.4 has a passing test and a rejecting test. `import eta_rxncat.core` still loads no numpy, RDKit or geomeTRIC (extends `test_import_loads_no_heavy_modules`). | P0 |
| US-003 | As a chemist, I want harmonic frequencies from any engine's Cartesian Hessian, with translations and rotations projected out, so that thermochemistry is engine-independent. | `thermo.normal_modes(state, hessian)` per §5.5.1. Tests: a diatomic gives exactly one mode, with its frequency hand-derived from `k` and the reduced mass to 1e-6 relative. A linear triatomic gives 3N−5 modes. A random rigid rotation of a nonlinear molecule changes no frequency by more than 1e-6 cm⁻¹. Units go in and out in Eh/Bohr² and cm⁻¹. | P0 |
| US-004 | As a chemist, I want the rotational symmetry number computed from the geometry, so that the rotational entropy is right without hand input. | `thermo.rotational_symmetry_number` per §5.5.2. Tests at optimized-like geometries: H₂O 2, NH₃ 3, CH₄ 12, ethylene 4, benzene 12, CO₂ 2, HCN 1, n-butane anti 2, gauche 2. A distorted geometry (one atom moved 0.2 Å) drops to the subgroup value. | P0 |
| US-005 | As a chemist, I want Grimme quasi-RRHO thermochemistry at a 1 M standard state, so that low-frequency modes and bimolecular steps are not artefacts. | `thermo.thermochemistry(...)` per §5.5.3. Tier-D tests (§5.7): each term matches its closed form at 298.15 K. The 1 M correction is RT ln(24.4654) = 1.8943 kcal/mol ± 1e-4 at 298.15 K and 1 atm. Grimme weights are 0.5 at ω = ω₀. A linear molecule's thermal energy is 5/2 RT (translation + rotation), not 3 RT. Electronic entropy is R ln(2S+1). Every element Z 1–118 has a mass (§5.5.3), with no silent default. | P0 |
| US-006 | As a chemist, I want conformer ensembles Boltzmann-averaged with degeneracies, so that mirror-image conformers count twice and the ensemble free energy is right. | `thermo.boltzmann(...)` per §5.5.4. Tests: two states with equal G and g = (1, 2) give weights (1/3, 2/3). G_ens = G_min − RT ln Σ gᵢ exp(−ΔGᵢ/RT), hand-checked. Overflow cannot occur at ΔG = 1000 kcal/mol (no clipping: log-sum-exp). | P0 |
| US-007 | As a chemist, I want an optimizer interface with geomeTRIC behind it as an optional extra, so that core stays MIT/BSD and the optimizer is replaceable (TJ Q3 "A"). | §5.4.3 / §5.5.5. With `opt-geometric` absent, `GeometricOptimizer()` raises `OptimizerUnavailableError` naming `uv sync --extra opt-geometric`. Base `uv sync --locked` contains no `geometric`. With the extra, an RDKit-UFF optimization of a distorted water converges to the UFF minimum. A run writes no file outside its own temporary directory, and the root logger's handlers and level are unchanged afterwards (tested). | P0 |
| US-008 | As a chemist, I want the optimizer to recover from soft-mode and convergence failures by a recorded ladder, so that a failure is either recovered or reported with every step tried. | §5.5.5 ladder: (1) TRIC; (2) TRIC with a smaller trust radius and an exact Hessian at the start; (3) Cartesian coordinates. Each step tried is recorded in `OptimizationResult.recovery_steps`, in order. Exhaustion raises `OptimizationFailedError` with the steps. Tests use a fake engine that fails TRIC on purpose. | P0 |
| US-009 | As a chemist, I want ETKDGv3 conformers from a SMILES with explicit charge and multiplicity, deduplicated without merging mirror images, so that the ensemble is complete. | §5.5.6. A SMILES whose formal charge ≠ `charge` raises `ConformerInputError`. For n-butane, seed 42, the deduplicated optimized set (xtb or UFF) contains anti, g⁺ and g⁻ as distinct records, or anti plus one gauche with g = 2. Counts are asserted, not inferred. The host fact (H3) is that RDKit's own `pruneRmsThresh=0.5` merges g⁺/g⁻, so v0.3.0 dedups itself. | P0 |
| US-010 | As a chemist, I want a single-species runner that caches every stage, so that a rerun or an added solvation single point recomputes nothing upstream (TJ Q4 "C"). | §5.5.7. Rerunning a finished species gives 0 engine calls, counted by a counting engine wrapper. Adding an `alpb` (xtb) single-point stage gives exactly `n_kept` engine calls, and the conformer-search, optimization and frequency rows are unchanged (same keys, same `created_at`). Store keys follow ADR-0001/ADR-0016, with optimizer options and identity keyed (§5.4.7). | P0 |
| US-011 | As TJ, I want HF1 (n-butane) run end to end with both recipes into candidate outputs, so that I can review and promote them (TJ Q1 "C"). | §5.8. `tests/e2e/test_hf1_butane.py` writes `tests/candidate_outputs/v0.3.0/hf1_butane.<recipe>.json` (schema §5.4.8) for `xtb` and `uma`. ΔG(gauche − anti) is **per conformer**: G(lowest gauche record) − G(lowest anti record), with no RT ln 2 folded in (TJ R2 "A"). The gauche class population (both gauche forms, degeneracy included) is reported beside it. The candidate files are committed on the feature branch (TJ R1 "A", §5.8). Once `tests/fixtures/v0.3.0/hf1_butane.<recipe>.json` exists, regression holds within §5.7 (TJ Q5 "A"). Once `tests/fixtures/v0.3.0/reference_values.json` exists, accuracy is checked per §5.7: gated for UMA, reported for xtb. | P0 |
| US-012 | As TJ, I want HF2 (butadiene + ethylene → cyclohexene, 1 M) run end to end with both recipes, including an incremental-solvation stage (TJ Q4 "C"). | §5.8. As US-011 for `hf2_diels_alder`. ΔG_r at 1 M is reported with its 1 atm value and the conversion term. The incremental stage adds an ALPB(toluene) single point (xtb recipe), and a C-PCM(toluene) PySCF single point on ethylene at `pbe0/def2-svp` (both recipes, as a mechanism check). It is proved incremental by US-010's counting. The candidate files are committed on the feature branch (TJ R1 "A"). | P0 |
| US-013 | As TJ, I want an acceptance record with benchmark metrics, so that v0.3.0's claims come from a record, not from prose. | `docs/prd/v0.3.0/ACCEPTANCE_RESULT.json` (schema §5.4.9) records, per fixture and recipe: wall time and engine calls per stage, conformers generated/kept, optimizer steps and recovery steps, the regression and accuracy verdicts, the commit sha and the environment. README and CHANGELOG claims are derived from it (tests enforce this, as in v0.2.0). | P0 |
| US-014 | As the licence owner, I want the licence gate to reflect geomeTRIC's new place, so that the base profile is plain MIT/BSD and the exception follows the package. | §5.6. `--profile base` passes with no geomeTRIC exemption. A new `--profile opt-geometric` passes with the version-pinned exemption. `gpu`, `mlip-mace` and `mlip-uma` keep it, because `gpu4pyscf-cuda12x` depends on geomeTRIC (H1). A stale exemption still fails. CI gains the new profile. | P0 |
| US-015 | As TJ, I want Tier 1 of my 5-tier suite (1,3-dimethoxybutadiene) run end to end with both recipes, so that conformer search and Boltzmann G_BA are proved on a molecule I chose (TJ Q-E2 "A"). | §5.8.3. `tests/e2e/test_e2e5_tier1_dimethoxybutadiene.py` writes `tests/candidate_outputs/v0.3.0/e2e5_t1.<recipe>.json` for `xtb` and `uma`. Gated on both recipes: ≥ 2 kept records; the lowest record has 0 imaginary modes; the weights sum to 1 within 1e-12; G_BA ≤ G_lowest; both diene classes (s-trans, s-cis-side, §5.8.3) appear among the kept records. Reported, not gated: ΔE(s-cis-side − s-trans) against the literature 2.2 kcal/mol. The s-trans < s-cis-side ordering is gated by the §5.7 tier rule (H12). Regression against TJ's promoted file as US-011. | P0 |
| US-016 | As TJ, I want Tier 2 (cyclopentadiene + cyclopropene → endo P1a_n) run end to end with both recipes, with an incremental ALPB(dioxane) solvation stage whose cache use is counted (TJ Q-E2 "A", Q-E5 "C"). | §5.8.3. `tests/e2e/test_e2e5_tier2_cp_cyclopropene.py` writes `e2e5_t2.<recipe>.json`. Gated on both recipes: atoms and charge conserved; ΔG_rxn(1 M) < 0; every species' lowest record has 0 imaginary modes; P1a_n σ = 1 and g = 1. Gated on UMA only: −42 < ΔG_rxn(1 M) < −20 kcal/mol (TJ's window). On GFN2 that number is reported: it is expected near −52 (§5.7, §7). xtb recipe: the rerun with an added ALPB(dioxane) single point gives 0 upstream engine calls; each species' conformer-search, optimization and frequency stages are served from the store (3 of 3 species); the solvation stage misses for 3 of 3 species with exactly `n_kept` engine calls in total; the solvated ΔG_rxn ≠ the gas ΔG_rxn. UMA recipe: a plain rerun gives 0 engine calls. | P0 |
| US-017 | As TJ, I want the SMILES the team derives from my XYZ files shown to me for confirmation before they count, so that a wrong bond perception cannot become a reference (TJ Q-E2 "A"). | §5.8.3. A tier-D test re-derives each T1/T2 SMILES from TJ's XYZ with RDKit (§5.9 H10) and asserts it equals the SMILES in the team's input file. The derived SMILES go to `tests/candidate_outputs/v0.3.0/e2e5_smiles.json`. Once TJ promotes `tests/fixtures/v0.3.0/e2e5_smiles.json`, the input SMILES must equal it exactly. Under `ETA_RXNCAT_ACCEPTANCE=1` an absent confirmation fails (`pending_confirmation`). | P0 |

## 5. Technical Specifications

### 5.1 Architecture and trade-offs

**Layering (imports point downward only):**

```
orchestrator/species.py ─► conformers/ ─► thermo/ ─► core/
        │                     │             ▲
        ├────────► optimize/ (interface; geometric impl lazy, extra)
        ├────────► engines/ (v0.2.0, unchanged API)
        └────────► store/   (v0.1.0, unchanged API)
```

- `core` stays data-only: pydantic and stdlib, no numpy (as today).
- `thermo` needs numpy and RDKit only (RDKit for isotope masses, §5.5.3). It imports no engine.
- `conformers` needs RDKit and numpy. It calls an `Engine` only through the interface.
- `optimize/base.py` is pure Python. `optimize/geometric_impl.py` imports `geometric` lazily, inside methods, like the engines.
- `orchestrator/species.py` wires stages, store and metrics.

**Decisions (architect, derived from code and host; red team may challenge each):**
- **D1: thermochemistry lives in a new `eta_rxncat.thermo` package, not `core/thermo.py`.**
  - Why: the starter puts numpy math in core, but core is data-only today (`core/results.py`: "Data only: plain lists, no numpy"), and `test_import_loads_no_heavy_modules` holds it. The plan lists `ThermoResult` as a core contract, and it stays one.
  - Recorded as a starter discrepancy (§5.10, DV-01).
- **D2: conformers come from a SMILES (with explicit H added by RDKit), not from an XYZ.**
  - Why: ETKDG needs bonds and stereo. The starter's XYZ route guesses bonds and returns the input unchanged on any failure, with no error. The SMILES formal charge must equal `charge`; the multiplicity is the caller's.
  - Organometallic SMILES with dative bonds parse and embed on the installed RDKit (H2: `N->[Pd](Cl)(Cl)<-N` embeds, status 0).
- **D3: deduplication is ours, not `pruneRmsThresh`.**
  - Embedding runs with `pruneRmsThresh = -1`, so RDKit prunes nothing.
  - Duplicates are judged by the minimum heavy-atom-plus-H RMSD over graph automorphisms, with a proper-rotation Kabsch fit (det = +1, never a reflection).
  - Mirror pairs are found by the same test on the inverted geometry, and merged into one record with degeneracy 2 when the molecule is achiral at the graph level (§5.5.6).
  - Host fact H3: RDKit's built-in pruning at 0.5 Å keeps 2 butane conformers (anti, one gauche) from 100 embeddings, which loses the g⁺/g⁻ factor of 2, an error of RT ln 2 = 0.41 kcal/mol in G_ens.
- **D4: the symmetry number comes from the same automorphism machinery.**
  - σ = the number of graph automorphisms whose proper-rotation Kabsch RMSD to the identity is ≤ `sym_tol_angstrom` (default 0.05 Å, keyed).
  - Linear molecules: σ = 2 if the molecule is centrosymmetric, else 1.
  - The automorphism enumeration is capped (`max_automorphisms`, default 100 000, keyed). Reaching the cap raises `ThermoInputError`; it never returns a silent σ.
  - Why: a wrong σ moves G by RT ln σ (1.06 kcal/mol for ethylene, σ = 4), which is twice TJ's Q5 butane accuracy bound (0.5 kcal/mol) and half the Diels–Alder bound (2.0 kcal/mol).
- **D5: the optimizer's identity and options enter the cache key** of `geometry_opt` stages (§5.4.7). Otherwise a different optimizer or convergence set would hit a stale cached geometry.
- **D6: thermochemistry is derived, not a stored stage.**
  - The `frequency` stage stores the engine's Hessian (and energy). `ThermoResult` is recomputed from it with the requested `ThermoConfig`, which is cheap and deterministic.
  - So changing T or ω₀ needs no engine call, and the store never holds two thermo answers for one Hessian.
- **D7: the energy that enters G is the energy of the stage the user names.** By default this is the optimization's final electronic energy on the same engine as the Hessian. An optional single-point stage can supply E (the "SP // opt+freq" composite); the record then states which stage gave E and which gave G_corr. Neither v0.3.0 recipe mixes levels, except the incremental-solvation check, which reports ΔG_solv separately and never overwrites the gas-phase G.

**Rejected alternatives:**
- RDKit `pruneRmsThresh` for dedup (H3: it merges mirror images).
- User-supplied symmetry numbers (error-prone; differ per conformer).
- Clipping Boltzmann exponents at 500 (starter); log-sum-exp is exact.
- Storing `ThermoResult` rows (D6).
- Starting the v0.8.0 orchestrator now (TJ Q4 "C" asked for a small runner).

### 5.2 Blast radius

Measured with `python3 .agents/scripts/hyper_ledger.py impact --files src/eta_rxncat/core/models.py,src/eta_rxncat/core/thermo.py,src/eta_rxncat/conformers/ensemble.py,src/eta_rxncat/optimize/gs_optimizer.py,pyproject.toml,src/eta_rxncat/store/artifact_store.py`:
- `nodes: [eta_rxncat_cli, eta_rxncat_core, eta_rxncat_scaffold, eta_rxncat_store]`;
- `blast_radius: [eta_rxncat_cli, eta_rxncat_core, eta_rxncat_engines, eta_rxncat_scaffold, eta_rxncat_store]`;
- `unmapped: []`.

(`hyper_codegraph` backend `none` in v0.2.0; globs and grep used instead.)

**Ledger changes (by `hypergraph_updater.py` / `hyper_ledger.py` only, never by hand; use `--id` on existing nodes and diff globs, never `--from-spec` replacement):**
- New nodes:
  - `eta_rxncat_thermo`: `src/eta_rxncat/thermo/**`, `tests/unit/thermo/**`.
  - `eta_rxncat_optimize`: `src/eta_rxncat/optimize/**`, `tests/unit/optimize/**`.
  - `eta_rxncat_conformers`: `src/eta_rxncat/conformers/**`, `tests/unit/conformers/**`.
  - `eta_rxncat_species_runner`: `src/eta_rxncat/orchestrator/**`, `tests/unit/orchestrator/**`, `tests/e2e/**`, `tests/data/human_fixtures/**`.
- `eta_rxncat_scaffold` loses the globs `src/eta_rxncat/conformers/**`, `src/eta_rxncat/optimize/**` and `src/eta_rxncat/orchestrator/**`, which move to the new nodes. `mapping/**` stays.
- `eta_rxncat_core` gains no new globs (`core/**` already covers it). Its description must stay under the 2000-character limit.
- `eta_rxncat_engines` is **not touched** in v0.3.0. Its description is at 1922/2000 characters, and no engine file changes. If a slice finds it must change an engine, it stops and reports rather than growing that node; the audit expects a node split the next time engines grows.
- The `eta_rxncat_store` API is unchanged. The runner is a new consumer.

### 5.3 Execution checklist (proposed slices; resolve compiles the final list)

Each slice is one commit on `feature/eta-rxncat-v0.3.0`, and every AGENTS.md required check exits 0. Every slice lists every file it touches, including tests in other slices that a new name could collide with (§5.11).

1. **01-starter:** US-001.
2. **02-core-contracts:** US-002, plus the §5.4.6 carry-forward.
3. **03-thermo:** US-003, US-004, US-005, US-006. Tier-D tests only; no engine.
4. **04-optimizer:** US-007, US-008, US-014: the interface, the `opt-geometric` extra, the lock, the licence profiles, CI and the new ADR. Tests use the RDKit UFF engine and a fake engine.
5. **05-conformers:** US-009, including `seed_geometries` (§5.4.4).
6. **06-species-runner:** US-010: store caching, counting, the incremental single point and metrics.
7. **07-human-fixtures:** US-011 and US-012. Inputs, E2E tests and candidate output writing, run on the xtb recipe in the build env; UMA cases are marked `mlip_uma` + `slow`. Also the **reference-values file format** (§5.4.10) that TJ fills.
8. **07b-e2e5-tiers-1-2:** US-015, US-016 and US-017. TJ's four XYZ files land verbatim with `SOURCES.md` (§5.8.4). The team-drafted inputs carry the RDKit-derived SMILES. Then the SMILES re-derivation test, the T1/T2 E2E tests and their candidate outputs, with the same markers as 07. H10–H12 are re-verified first.
9. **08-acceptance:** US-013, now over HF1, HF2, T1 and T2 and both recipes. Named envs (§5.9), the acceptance record, README and CHANGELOG derivation tests. After it comes the **Phase 3 gate**: TJ reviews the committed candidates (TJ R1 "A"), promotes the ones he accepts, confirms the T1/T2 SMILES, and supplies the reference values. All four are TJ's alone. The acceptance run with `ETA_RXNCAT_ACCEPTANCE=1` passes only after them.

Order constraints:
- 02 comes before 03, 04 and 05.
- 03 and 04 come before 06.
- 05 comes before 06.
- 06 comes before 07, 07 before 07b, and 07b before 08. 07b reuses 07's e2e `conftest.py` and candidate writer, so it does not run beside 07.
- 03, 04 and 05 are independent of each other, but run one at a time, because the ledger takes no parallel writes.

### 5.4 Contracts

All core models are `CoreModel` (`extra="forbid"`, frozen) with ADR-0003 strictness: chemistry ints `StrictInt`, floats finite. Units are in the field names.

**5.4.1 `ThermoResult` (core/thermo_models.py, re-exported from `eta_rxncat.core`)**
- `electronic_energy_hartree: FiniteFloat`, the E used (D7).
- `energy_source: Literal["optimization", "single_point"]`.
- `zpe_hartree`, `thermal_correction_enthalpy_hartree`, `thermal_correction_gibbs_hartree`: `FiniteFloat`, at the config's T and standard state. ZPE is included in both corrections.
- `entropy_hartree_per_k: FiniteFloat`, the total entropy. Also `entropy_components_hartree_per_k: dict[Literal["translational","rotational","vibrational","electronic"], FiniteFloat]`. All four keys are required, and they must sum to the total within 1e-12 relative.
- `gibbs_free_energy_hartree: FiniteFloat` = E + thermal_correction_gibbs.
- `standard_state_correction_hartree: FiniteFloat`, the 1 atm → c° term (already inside G). Recorded so that the 1 atm value is recoverable.
- `frequencies_cm1: list[FiniteFloat]`, all 3N−6 (or 3N−5), ascending. Imaginary modes are negative.
- `imaginary_frequencies_cm1: list[FiniteFloat]`, those below −`imag_tol_cm1`.
- `rotational_symmetry_number: PositiveInt`; `is_linear: bool`.
- `config: ThermoConfig`, exactly the config used.
- `masses_source: str`, for example `rdkit 2026.09.2 most-common-isotope`.

Validators:
- the length of `frequencies_cm1` is 3N−6, or 3N−5 if linear (N comes from a `n_atoms: PositiveInt` field);
- `imaginary_frequencies_cm1` ⊆ `frequencies_cm1`;
- the entropy components sum to the total.

A ground-state verdict is not a field. `thermo.check_ground_state(result)` raises `NotAMinimumError` listing the imaginary modes. The starter's `is_valid_stationary_point` flag plus notes is replaced by an error, so a caller cannot ignore it.

**5.4.2 `ConformerRecord` and `ConformerEnsemble` (core/ensemble_models.py)**
- `ConformerRecord`:
  - `state: MolecularState`, the optimized geometry;
  - `optimization: OptimizationResult`;
  - `thermo: ThermoResult`;
  - `degeneracy: PositiveInt` (1, or 2 for a merged mirror pair);
  - `source_embed_ids: list[NonNegativeInt]` (the embeddings that converged here, ≥ 1, unique).
- `ConformerEnsemble`:
  - `species_id: str` (`min_length=1`);
  - `smiles: str`;
  - `records: list[ConformerRecord]` (`min_length=1`);
  - `boltzmann_weights: list[FiniteFloat]`;
  - `lowest_index: NonNegativeInt`;
  - `ensemble_gibbs_hartree: FiniteFloat`;
  - `temperature_k: PositiveFiniteFloat`.

  Validators:
  - the lengths match;
  - weights are ≥ 0 and sum to 1 within 1e-12 (exact arithmetic is possible: log-sum-exp normalised);
  - `lowest_index` is the argmin of G (ties go to the lowest index);
  - every record has the same symbols, charge and multiplicity;
  - every `thermo.config.temperature_k == temperature_k`.

**5.4.3 `OptimizationResult` (core) and the `Optimizer` interface (optimize/base.py)**
- `OptimizationResult`:
  - `final_state: MolecularState`;
  - `final_energy_hartree: FiniteFloat`;
  - `converged: Literal[True]` (a non-converged run is an error, never a result);
  - `n_steps: NonNegativeInt`;
  - `n_engine_calls: NonNegativeInt`;
  - `recovery_steps: list[str]`;
  - `optimizer: OptimizerIdentity(name: Literal["geometric"], version: str)`;
  - `options: dict[str, ScalarValue]` (resolved).
- `class Optimizer(abc.ABC)`:
  - `identity` (property);
  - `OPTIONS: ClassVar[Mapping[str, OptionSpec]]` (reuses `engines.options.OptionSpec`; the resolution rule is that of ADR-0016);
  - `minimize(state, engine, *, frozen_atom_indices=(), options) -> OptimizationResult`.
- Error contract: `OptimizerError` with the subclasses below. Engine errors raised inside `minimize` propagate unchanged: the optimizer never wraps or swallows an `EngineError`. Library exceptions are caught by named type and re-raised `from` the cause.
  - `OptimizerUnavailableError`: the extra is missing; the message names the install command.
  - `OptimizerInputError`: an unknown or mistyped option, frozen atom indices out of range, or an empty or mismatched state.
  - `OptimizationFailedError`: the ladder was exhausted; it carries `steps: tuple[str, ...]` and the last energy.
- `frozen_atom_indices` maps to geomeTRIC Cartesian `$freeze` constraints. v0.3.0 tests only that frozen atoms stay within 1e-8 Å (v0.4.0's constrained pre-opt reuses it).

**5.4.4 Conformer API (conformers/)**
- `generate(smiles, *, charge, spin_multiplicity, n_embed, seed, seed_geometries=(), ...) -> list[MolecularState]`.
  - `seed_geometries` (added for T1/T2) are extra starting conformers, for example TJ's SI geometry. Each must have the SMILES's connectivity: the XYZ is bond-perceived with RDKit `rdDetermineBonds.DetermineBonds(mol, charge=charge)` and matched to the SMILES molecule with `GetSubstructMatch` over all atoms including H. The match reorders the seed's atoms into the SMILES atom order. No match, or a different formula, raises `ConformerInputError`; a seed is never dropped silently.
  - Seeds go into the pool after the ETKDG embeddings with ids `n_embed, n_embed+1, …`, so the embedding ids stay unchanged. The sha256 of each reordered seed's xyz text enters the `conformer_search` key (§5.4.7).
  - This is still SMILES-driven (D2): the SMILES fixes bonds and stereo, and a seed only adds a geometry.
- `refine(states, engine, optimizer, ...) -> list[ConformerRecord]`.
- `build_ensemble(...) -> ConformerEnsemble`.

Keyed options (`conformer_search` stage, defaults in §5.5.6):
- `n_embed`, `seed`;
- `rmsd_dedup_angstrom`;
- `energy_window_kcal_mol`;
- `include_h_in_rmsd`;
- `max_automorphisms`.

Errors: `ConformerError` with the subclasses below. Every function raises one of these, or propagates an `EngineError`/`OptimizerError` unchanged. None returns its input as a fallback.
- `ConformerInputError`: the SMILES does not parse, its formal charge ≠ `charge`, or the electron parity is impossible (via `MolecularState`).
- `EmbeddingFailedError`: zero embeddings; carries RDKit's failure counts.
- `EnsembleEmptyError`: every conformer failed optimization or frequency; carries each failure.

Partial failure: a conformer whose optimization or frequency fails is dropped and recorded in the ensemble's run metadata (§5.4.8 `dropped`). The ensemble needs ≥ 1 record.

**5.4.5 Reaction spec (HF2) (orchestrator/species.py)**

`ReactionSpec(reactants: list[(species_id, coeff: PositiveInt)], products: same)` is a frozen pydantic model, not core. Its validator checks that atoms are conserved by element and that charge is conserved.

ΔG_r = Σ ν G_ens(products) − Σ ν G_ens(reactants), with every species' G at the same `ThermoConfig`.

The 1 atm and 1 M values are both reported. The difference is Δn·RT ln(c° RT/p°): Δn = −1 for HF2, so ΔG_r(1 M) = ΔG_r(1 atm) − 1.894 kcal/mol at 298.15 K.

**5.4.6 Carry-forward: `PotentialResult` frozen-ness**

The v0.2.0 carry-forward says `PotentialResult` floats are lax and its frozen-ness is shallow. v0.3.0 now consumes Hessians from it:
- `thermo` and the runner copy every matrix into a fresh numpy array before use and never mutate a `PotentialResult`;
- a test asserts that a `PotentialResult` is unchanged after a thermo call.

Tightening `PotentialResult` itself (tuples, StrictFloat) is **not** in v0.3.0: it changes the v0.2.0 contract and the engines node. It is recorded in DISCREPANCIES as carried forward.

**5.4.7 Stage keys for the runner (ADR-0001, ADR-0016)**

The runner builds each `StageConfig` and keys it with `store.keys.build_stage_key(state, stage, engine.identity)`, where:
- `conformer_search`:
  - `engine` = the ranking engine;
  - `options` = the resolved conformer options + `{"smiles": canonical isomeric SMILES, "rdkit_version": ..., "seed_geometries_sha256": <sorted, comma-joined, or "">}`;
  - geometry: a conformer search has no meaningful input geometry, so the key uses the SMILES's first ETKDG embedding at the keyed seed. This is deterministic per RDKit version (H4).
- `geometry_opt`:
  - `options` = the resolved engine options ∪ the resolved optimizer options, prefixed `opt.` (for example `opt.coordsys`, `opt.convergence_set`), ∪ `{"opt.name", "opt.version"}`;
  - the engine receives a stage without the `opt.` keys. The runner strips them before `Engine.from_stage`, because engine option tables reject unknown keys.
- `frequency` and `single_point`: the engine stage only, as v0.2.0. The geometry is the optimized state.

Two runs with the same inputs give byte-identical keys (tested).

**5.4.8 Candidate output schema (`tests/candidate_outputs/v0.3.0/<fixture>.<recipe>.json`, `schema: 1`)**
- `fixture`, `recipe`, `commit_sha`, `environment` (python, rdkit, geometric, xtb or fairchem versions and model id);
- `thermo_config`;
- per species:
  - `smiles`, `charge`, `multiplicity`;
  - `n_embedded`, `n_kept`, `dropped` (each with reason);
  - per record: `torsion_class` (HF1 only: `anti` / `gauche`, derived from the C1–C2–C3–C4 dihedral: |φ| > 120° is anti, otherwise gauche), E, G, ZPE, S components, σ, degeneracy, weight, the lowest 6 frequencies, the full xyz;
  - `ensemble_gibbs_hartree`.
- HF1 derived (TJ R2 "A"): ΔG, ΔH and ΔE(gauche − anti), each **per conformer** (the lowest gauche record minus the lowest anti record, no RT ln 2). Reported beside them: the gauche class population (the summed Boltzmann weight of both gauche forms, degeneracy included) and the class free-energy difference −RT ln(P_gauche/P_anti), labelled `class_dG_gauche_anti` so it cannot be mistaken for the gated quantity.
- T1 derived: per record `diene_class` (`s-trans` if the C=C–C=C dihedral |φ| > 90°, else `s-cis-side`, which covers planar s-cis and gauche); ΔE and ΔG(s-cis-side − s-trans) per conformer; G_BA and G_lowest; the class populations; the 2.2 kcal/mol literature value with its source, as a reported comparison.
- T2 derived: as HF2 (ΔE_r, ΔH_r, ΔG_r at 1 atm and 1 M) for Cp + cyclopropene → P1a_n, the literature values (ΔG −32.28 at 1 atm, −34.17 at 1 M; ΔE −51.42, from TJ's headers), the window verdict, and, for the xtb recipe, the solvated ΔG_rxn with ΔG_solv per species and the per-species stage cache counts (§5.4.9 `species_stage_cache`).
- T1/T2 per record also: `reperceived_smiles` (RDKit bond and stereo perception on the optimized geometry), reported only; the topology audit proper is v0.9.0.
- HF2 derived: ΔE_r, ΔH_r, ΔG_r at 1 atm and 1 M, and the incremental-solvation ΔG_solv per species.

Floats are written with `repr` (round-trip exact). The file is deterministic except for `commit_sha` and the metrics in §5.4.9, which live in the acceptance record, not here.

**5.4.9 Acceptance record (`docs/prd/v0.3.0/ACCEPTANCE_RESULT.json`, `record_schema: 1`)**

It follows the v0.2.0 `GPU_SMOKE_RESULT.json` conventions: `commit_sha`, `run_at_utc`, `hardware`, `commands`, `logs`, `known_limits`, `evidence`.

Plus `fixtures.<fixture>.<recipe>`:
- `metrics` per stage: `wall_time_s`, `engine_calls`, `cache_hits`;
- `optimizer_steps_total`, `recovery_steps`;
- `regression` (`pass` | `fail` | `pending_promotion`) with per-quantity deltas;
- `accuracy` (`pass` | `fail` | `reported` | `pending_reference`) with deltas;
- `incremental_solvation`: engine calls observed vs expected.
- `species_stage_cache` (T2, and HF2 for symmetry): per stage, the number of species fully served from the store (`hits`) and the number that needed an engine call (`misses`). This is the per-species count TJ's Tier 2 test asserts (`gs_opt_freq` hits 3, misses 0; `solvation_sp` misses 3). The per-conformer `engine_calls` stays beside it, and both are counted from the store and the counting wrapper (US-010).

`pending_*` values are allowed in the record. The acceptance **test** turns them into failures under `ETA_RXNCAT_ACCEPTANCE=1` (ADR-0019), so v0.3.0 is accepted only after TJ has promoted the candidates and supplied the references.

**5.4.10 Reference values file (`tests/fixtures/v0.3.0/reference_values.json`, written by TJ only)**

The team writes the format and an empty example, `tests/data/human_fixtures/reference_values.example.json`. Each entry has:
- `quantity`: one of `hf1.dG_gauche_anti`, `hf1.dH_gauche_anti`, `hf1.dE_gauche_anti` (each per conformer, TJ R2 "A"), `hf1.gauche_population`, `hf2.dG_r`, `hf2.dH_r`. T1/T2 need no entry here: their references come from TJ's XYZ headers, recorded in `SOURCES.md` (§5.8.4);
- `value`, `unit` (`kcal/mol` | `percent`);
- `standard_state` (`1 atm` | `1 bar` | `1 M` | `n/a`);
- `temperature_k`, `source`, `level_of_theory` (or `experiment`).

The loader validates the file and converts it to 1 M where needed (1 bar ↔ 1 atm is also converted: RT ln(1.01325)). A quantity TJ does not give is reported, not checked.

### 5.5 Algorithms (normative where a test depends on them)

**5.5.1 Normal modes**
1. Mass-weight the symmetrised Hessian. Conversions use the CODATA 2018 constants already in `engines.units` (re-exported from `thermo`, not duplicated).
2. Build the translation and rotation vectors about the centre of mass, and orthonormalise them with SVD (rank 5 if linear, else 6; linearity is decided from the moments of inertia, with the smallest moment < 1e-8 amu·Å² relative to the largest).
3. Diagonalise in the complement of that space, so that exactly 3N−6 or 3N−5 vibrational eigenvalues result by construction. The starter's "drop the six eigenvalues nearest zero" can drop a real soft mode instead.
4. Report frequencies as sign(λ)·√|λ| in cm⁻¹. Imaginary: < −`imag_tol_cm1`, where `imag_tol_cm1` is a keyed thermo option, default 20 cm⁻¹ (H5 may set it).

Modes between −`imag_tol_cm1` and 0 are treated as real, with |ν|, by Grimme damping, and are listed in the record's `soft_modes_cm1`.

**5.5.2 Symmetry number:** D4 (§5.1).

**5.5.3 Thermochemistry (ideal gas, RRHO with Grimme quasi-RRHO entropy)**
- Masses: RDKit `GetPeriodicTable().GetMostCommonIsotopeMass(symbol)` for Z 1–118. The installed RDKit 2026.09.2 returns H 1.007825032, C 12.0, Pd 105.903486, Rh 102.905504. The version is recorded in `masses_source`, with no fallback: a missing mass raises `ThermoInputError`. This replaces the starter's 21-element table, which defaults any other element to 12.0 silently.
- Translation: Sackur–Tetrode at p° = `pressure_atm`; E_trans = 3/2 RT.
- Rotation:
  - nonlinear: S = R[ln(√π/σ · (8π²kT/h²)^{3/2} √(I_A I_B I_C)) + 3/2], E = 3/2 RT;
  - linear: S = R[ln(8π²IkT/(σh²)) + 1], E = RT.
  - Atom: S = 0, E = 0.
- Vibration:
  - ZPE and E_vib come from the RRHO for every real mode;
  - entropy uses Grimme's interpolation: w = 1/(1+(ω₀/ω)^α), S = w·S_RRHO + (1−w)·S_free-rotor, with μ' = μB_av/(μ+B_av).
  - ω₀, α and B_av come from the existing `ThermoConfig` (100 cm⁻¹, 4, 1e-44 kg·m²). The starter used the molecule's mean moment of inertia as B_av, which is not Grimme's and is a defect.
  - Enthalpy is not damped (Grimme 2012).
- Electronic: S = R ln(2S+1), the multiplicity as given. The degeneracy of the ground state beyond spin is not modelled; recorded in known limits.
- H = E + ZPE + E_trans + E_rot + E_vib + RT. G = H − TS + the standard-state correction RT ln(c°·kT/p°), where c° = `standard_state_mol_l` converted from mol/L to molecules/m³ and p° = `pressure_atm` in Pa.

**5.5.4 Boltzmann:** weights ∝ gᵢ exp(−Gᵢ/RT), computed by log-sum-exp. G_ens = −RT ln Σ gᵢ exp(−Gᵢ/RT). Hence G_ens ≤ G_min − RT ln g_lowest (g of the lowest-G record), with equality for a one-record ensemble.

**5.5.5 Optimizer (`GeometricOptimizer`, geomeTRIC 1.1.1)**
- Sandbox (host facts H6, from the geomeTRIC 1.1.1 source):
  - `run_optimizer` calls `logging.config.fileConfig` on every run;
  - it writes `<prefix>.log` and creates a scratch `dirname` in the working directory.

  The wrapper:
  - runs each call in a fresh `tempfile.TemporaryDirectory()` passed as `prefix`/`dirname` (never `chdir` of the process);
  - snapshots and restores `logging.root` handlers, level and `logging.Logger.manager.loggerDict` levels for `geometric*` loggers;
  - deletes the directory afterwards (the tests check the cwd's listing before and after, and the root logger's state).
- Bridge: a `geometric.engine.Engine` subclass whose `calc_new(coords, dirname)` receives Bohr, converts to Å for a new `MolecularState` (same charge, multiplicity and metadata), calls `engine.evaluate(state, forces=True)`, and returns `{"energy": E, "gradient": -forces}` in Eh and Eh/Bohr. Engine errors propagate (the bridge does not catch them).
- Options (keyed, `opt.` prefix in the key):
  - `coordsys` ∈ {`tric`, `cart`, `dlc`, `hdlc`}, default `tric`;
  - `convergence_set` ∈ {`GAU`, `GAU_TIGHT`, `GAU_LOOSE`, …}, default `GAU`; the exact set names are validated against geomeTRIC 1.1.1's `params.py` (H6);
  - `maxiter` default 300;
  - `trust` default 0.1;
  - `hessian` ∈ {`never`, `first`}, default `never`.
- Ladder, as starting points, each recorded by name:
  1. `tric`;
  2. `tric_tight_trust` (trust 0.03, `hessian: first`, an exact Hessian from the engine via geomeTRIC's finite differences);
  3. `cartesian` (coordsys `cart`, trust 0.05).

  A step is tried only after the previous one raised a geomeTRIC convergence failure (named exception types, H6) or hit `maxiter`. An `EngineError` stops the ladder immediately and propagates.
- After convergence, the runner's frequency stage decides minimum-ness. A ground state with imaginary modes is pushed along the lowest mode (displacement 0.1 Å mass-weighted, both directions, keep the lower) and re-optimized **once**. This is recorded as `recovery_steps += ["imag_mode_push"]`. If imaginary modes remain, the conformer is dropped with reason `not_a_minimum`.

**5.5.6 Conformers**
- Defaults (keyed):
  - `n_embed` 50 (HF fixtures use 50; butane ≥ 3 distinct after dedup per H3);
  - `seed` 42;
  - ETKDGv3 with `randomSeed=seed`, `pruneRmsThresh=-1`, `numThreads=1` (determinism, H4), `enforceChirality=True`;
  - `rmsd_dedup_angstrom` 0.125 after optimization (applied with H);
  - `energy_window_kcal_mol` 6.0 on the optimized electronic energy.
- Flow:
  1. Embed.
  2. Pre-dedup the embeddings at 0.5 Å heavy-atom RMSD (proper rotation), to save optimizations.
  3. Optimize each survivor on the recipe engine.
  4. Dedup at 0.125 Å with H.
  5. Window.
  6. Run the frequencies (and the imaginary-mode push).
  7. Merge mirror pairs (degeneracy 2) when the molecule is graph-achiral. Graph-achiral means the canonical isomeric SMILES of the molecule equals that of its mirror (tetrahedral tags inverted).
  8. Build the ensemble.

### 5.6 Dependencies, extras and licence gate

- `pyproject.toml`:
  - `geometric` leaves `[project].dependencies`;
  - a new extra `opt-geometric = ["geometric==1.1.1"]` (pinned, because the gate exemption is version-pinned);
  - `uv lock` is regenerated, and the only change expected is the moved marker. Anything else is a stop-and-report.
- Host fact H1: `gpu4pyscf-cuda12x` depends on `geometric` (uv.lock). So `geometric` stays installed in `gpu`, `mlip-mace` and `mlip-uma`, transitively. Their exemption stays, with `pulled-in-by = "gpu4pyscf-cuda12x"` and, where requested, `"opt-geometric"`.
- Licence gate (`[tool.eta-rxncat.licence-gate]`, `tools/licence_gate.py`, ADR-0013):
  - a new profile `opt-geometric` (= base + the extra) with the version-pinned geomeTRIC exemption;
  - `base` drops the exemption and must pass without it;
  - CI's `licence-extras` matrix gains `opt-geometric`;
  - AGENTS.md "Licence guardrails" gains the command line, and its `base has one: geometric` sentence is rewritten.
- New ADR (PROPOSED, origin `user-decision`, TJ v0.3.0 Q3 "A") amending ADR-0011's "required dependency" scope. The exemption follows the extra.
- `tests/unit/test_package.py`:
  - `eta_rxncat.core`, `eta_rxncat.thermo`, `eta_rxncat.conformers` and `eta_rxncat.optimize` (package import) load no `geometric`, `torch`, `pyscf` or `fairchem`;
  - `geometric` is imported only inside `optimize/geometric_impl.py` functions (AST scan, like the engines rule);
  - the ADR-0014 ban list is unchanged.
- No new runtime dependency besides the moved one. RDKit and numpy are already base dependencies.
- Acceptance environments (ADR-0019 extended):
  - `.venv-accept-opt` = `--extra opt-geometric`, for the xtb recipe, with the xtb binary from `~/.local/share/eta-rxncat/xtb/6.8.0/`;
  - `.venv-accept-uma` gains `--extra opt-geometric`, for the UMA recipe and the PySCF C-PCM check (PySCF is a base dependency).
  - The env names are the build seat's to create.

### 5.7 Test tiers and tolerances

**Tier D, deterministic (no human review; run in `.venv` without extras, except where marked):**
- Thermo closed forms (US-003–US-006): relative 1e-9 and absolute 1e-12 Eh for pure arithmetic. 1e-6 cm⁻¹ for frequencies of analytic toy Hessians.
- Symmetry numbers: exact integers.
- Contracts and validators: pass/reject pairs.
- Stage-key determinism: byte-identical.
- Optimizer:
  - water on RDKit UFF reaches |F|max ≤ the GAU gmax (4.5e-4 Eh/Bohr) and an energy within 1e-5 Eh of an independent tight optimization by RDKit's own `UFFOptimizeMolecule`, converted to Eh. Marked `opt_geometric`; a new marker, deselected by default like `xtb`.
  - The sandbox rules (no files, logging restored).
  - The ladder, with a fake engine.
- Conformers: the butane distinct-count and mirror degeneracy on UFF, `opt_geometric`.
- Incremental caching: counts are exact integers.

**Tier N, novel (candidate → TJ review → TJ promotes):** the HF1, HF2, T1 and T2 outputs per recipe, and the derived T1/T2 SMILES (§5.4.8, §5.8.3). Agents write only to `tests/candidate_outputs/v0.3.0/`; only TJ copies them to `tests/fixtures/v0.3.0/` (AGENTS.md "Protected paths").

**Regression vs promoted fixtures (TJ Q5 "A", both recipes):**

| Quantity | Bound |
|---|---|
| lowest conformer torsion class (HF1: anti/gauche; HF2 species: the lowest record's identity by heavy-atom RMSD ≤ 0.125 Å to the promoted one) | exact |
| electronic energies | \|ΔE\| ≤ 1e-5 Eh |
| G, ΔG, ΔG_r | ≤ 0.05 kcal/mol |
| Boltzmann weights | ±0.02 absolute |

These sit above the measured noise:
- GAU convergence leaves about 1e-6 Eh;
- the xtb SCF is deterministic at a fixed thread count (H7);
- fairchem float32 is about 1e-10 relative (v0.2.0 record).

H5 measures the low-frequency noise first. If the G spread over 3 reruns exceeds 0.05/3 kcal/mol, the build stops and reports instead of shipping a bound it cannot hold.

**Accuracy vs TJ's reference values (TJ Q5 "A"):**
- UMA recipe: HF1 Δ(gauche − anti) within 0.5 kcal/mol of TJ's value (of the same kind: ΔE, ΔH or ΔG); HF2 ΔG_r(1 M) within 2.0 kcal/mol.
- xtb recipe: the deviation is recorded as `reported`, never pass/fail.
- A quantity TJ does not supply is `reported`.

**Tier gating for T1 and T2 (TJ Q-E5 "C": "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become standard.")**

| Check | xtb (GFN2) | UMA |
|---|---|---|
| Structural: kept-record count, 0 imaginary modes at the lowest record, weights sum to 1, G_BA ≤ G_lowest, both T1 diene classes present, P1a_n σ = 1 and g = 1, atom and charge conservation | gated | gated |
| Caching (T2): 0 upstream engine calls on rerun; per-species hits and misses as US-016; solvated ΔG_rxn ≠ gas ΔG_rxn | gated (xtb recipe carries the ALPB stage) | gated (plain rerun: 0 calls) |
| Sign: T2 ΔG_rxn(1 M) < 0 | gated (GFN2 reproduces it: about −52, §e of the 5-tier assessment) | gated |
| Ordering: T1 lowest s-trans below lowest s-cis-side | gated **only if H12 shows GFN2 reproduces it**; else reported | gated |
| Numeric window: T2 −42 < ΔG_rxn(1 M) < −20 kcal/mol (TJ's window, kept as written; the literature −32.28 at 1 atm is −34.17 at 1 M) | **reported** (expected outside, near −52: 17.8 kcal/mol overbinding in ΔE, measured) | gated |
| T1 ΔE(s-cis-side − s-trans) against the literature 2.2 kcal/mol | reported | reported (TJ gave no window) |

- The ordering rule's gate is fixed **before** the T1 test is written. H12 is measured in slice 07b, the verdict is written into `docs/prd/v0.3.0/DISCREPANCIES.md`, and the test encodes it as a constant. It is never re-decided from a later run.
- **Escalation (TJ Q-E5 "C"):** if a gated UMA check fails, or a reported GFN2 deviation means GFN2 cannot carry a tier TJ needs, the acceptance record lists it under `known_limits` with the numbers. The lead raises it to TJ as an update, with the proposal that MACE, UMA or OMol25 becomes the standard recipe. v0.3.0 does not change its default recipe on its own: GFN2 stays the default (TJ Q2 "A") until TJ answers.

### 5.8 Human Fixtures (team-drafted inputs, TJ Q1 "C")

**5.8.1 HF1, n-butane:**
- `tests/data/human_fixtures/hf1_butane.yaml`: SMILES `CCCC`, charge 0, multiplicity 1, `n_embed` 50, seed 42.
- Recipes:
  - `xtb`: conformer ranking, optimization and frequency all on `xtb_subprocess`/`gfn2`;
  - `uma`: all on `uma_direct`/`uma-s-1p2p1`, `inference_settings` high-precision.
- `ThermoConfig()` defaults: 298.15 K, 1 atm, 1 M; for a unimolecular conformer equilibrium the 1 M term cancels.
- Expected candidate content: anti (σ = 2, g = 1) and gauche (σ = 2, g = 2, or g⁺ and g⁻ as separate records), ΔG(g − a), and the gauche population.

**5.8.2 HF2, Diels–Alder:**
- `tests/data/human_fixtures/hf2_diels_alder.yaml`, three species:
  - 1,3-butadiene `C=CC=C` (s-trans and s-cis/gauche conformers);
  - ethylene `C=C`;
  - cyclohexene `C1CC=CCC1` (half-chair; a mirror pair, merged with g = 2).

  All have charge 0 and multiplicity 1.
- `ReactionSpec`: butadiene + ethylene → cyclohexene.
- Same recipes as HF1.
- Incremental stage: after the gas-phase run completes, add `single_point` with `solvation: {model: alpb, solvent: toluene}` on `xtb_subprocess` (xtb recipe only), plus a C-PCM(toluene) `pyscf_gpu_cpu` `pbe0`/`def2-svp` single point on ethylene's lowest conformer (both recipes; CPU device). Assert:
  - the engine calls equal the kept-record count for the ALPB stage, and 1 for the PySCF stage;
  - zero calls for every upstream stage;
  - the upstream rows' keys and `created_at` are unchanged.
- The names `toluene`, `pbe0` and `def2-svp` must be validated on the host first (H8):
  - `toluene` is in `engines/pyscf_gpu_cpu/solvents.py` DIELECTRICS (checked: 2.3741), and xtb 6.8.0 must accept `--alpb toluene`;
  - `pbe0` must pass `pyscf.dft.libxc.parse_xc`;
  - `def2-svp` must be accepted by PySCF 2.15.1.

**E2E tests:**
- `tests/e2e/test_hf1_butane.py` and `tests/e2e/test_hf2_diels_alder.py`, marked `e2e` plus the engine markers (`xtb`, `opt_geometric`; `mlip_uma` + `slow` for UMA).
- Each writes its candidate output, then:
  - if a promoted fixture exists, asserts regression;
  - else records `pending_promotion`.
  - If the reference values exist, it checks or reports accuracy; else it records `pending_reference`.
- Under `ETA_RXNCAT_ACCEPTANCE=1` both `pending_*` states fail (by design).
- **Commit policy (TJ R1 "A"):** the candidate files are committed on `feature/eta-rxncat-v0.3.0`, so TJ can review them from git. The commit that adds them names the commit they were produced at; the file itself keeps `commit_sha` as that producing commit. Committing them is not promotion: nothing under `tests/fixtures/` changes, and no seat reads the committed candidates back as a reference (AGENTS.md). Before 07b's first commit the builder checks that the agent firewall allows `git add` of that path (H13).

**5.8.3 Tiers 1 and 2 of TJ's 5-tier suite (TJ Q-E2 "A")**

Inputs are **provisional** (TJ Q-E3 "B": "these may need updating as we define the YAML/JSON format"). They are written in this version's own fixture format, the same as HF1/HF2, not TJ's graph YAML (§3, out of scope). The molecules, geometries, charges, multiplicities and references are TJ's.

| Tier | Species (TJ's XYZ, verbatim) | Derived SMILES (RDKit 2026.09.2, H10) | Expected |
|---|---|---|---|
| T1 | `2_dimethoxybutadiene.xyz` (C6H10O2, 18 atoms, 0, 1) | `C=C(/C=C/OC)OC` | s-trans and s-cis-side diene classes plus methoxy rotamers; ≥ 2 kept |
| T2 | `1_cyclopentadiene.xyz` (C5H6, 11 atoms, 0, 1) | `C1=CCC=C1` | one conformer; σ = 2 |
| T2 | `5_cyclopropene.xyz` (C3H4, 7 atoms, 0, 1) | `C1=CC1` | one conformer; σ = 2 |
| T2 | `P1a_n.xyz` (C8H10, 18 atoms, 0, 1) | `C1=C[C@H]2C[C@@H]1[C@H]1C[C@H]12` (four stereocentres; endo) | one conformer; σ = 1; g = 1 (a meso, self-mirror geometry) |

- Files:
  - `tests/data/human_fixtures/e2e5/xyz/*.xyz`: TJ's four files, byte-identical, with their comment lines (citation, SI page, level, E and G).
  - `tests/data/human_fixtures/e2e5/t1_dimethoxybutadiene.yaml` and `t2_cp_cyclopropene.yaml`: team-drafted, in the HF1/HF2 format, each naming its SMILES, charge, multiplicity, XYZ seed and settings.
  - `tests/data/human_fixtures/e2e5/SOURCES.md` (§5.8.4).
- Settings: `n_embed` 40 for T1 and 10 for each T2 species (TJ's `num_confs`). Each species also gets its XYZ as a seed geometry (§5.4.4), so the SI conformer is always in the pool. Deduplication, energy window and ranking use this draft's defaults and the recipe engine (§5.5.6), not TJ's `rmsd_threshold_angstrom` (0.35, 0.25) or his `rdkit_ff` ranking. That difference is a DISCREPANCIES row (DV-19).
- Recipes: the HF recipes, `xtb` and `uma`, with `ThermoConfig()` defaults (298.15 K, 1 M, ω₀ 100 cm⁻¹, matching TJ's YAML `thermo`).
- T2 reaction: `ReactionSpec` cyclopentadiene + cyclopropene → P1a_n (Δn = −1, so the 1 M value is the 1 atm value − 1.894 kcal/mol).
- T2 incremental stage, xtb recipe: after the gas run, a rerun adds `single_point` with `solvation: {model: alpb, solvent: dioxane}` on `xtb_subprocess` (H11 verified that xtb 6.8.0 accepts `--alpb dioxane`). ΔG_solv per species = E(ALPB single point) − E(gas optimization), both GFN2 at the same geometry. The solvated ΔG_rxn = gas ΔG_rxn + Σν ΔG_solv, and the gas G is never overwritten (D7). UMA has no implicit solvent, so the UMA recipe runs a plain rerun only (0 engine calls). A UMA-geometry, xtb-solvation composite is not in v0.3.0.
- **SMILES confirmation (US-017):** `e2e5_smiles.json` = per species {xyz file, xyz sha256, derived SMILES, RDKit version}. The re-derivation test is tier D and runs in every required check. TJ's promoted `tests/fixtures/v0.3.0/e2e5_smiles.json` is the confirmation. Until it exists, the record says `pending_confirmation`, which fails acceptance like the other `pending_*` states. If TJ corrects a SMILES, the input file changes and the E2E runs are redone; a wrong SMILES is never patched in the candidate.
- References: from TJ's headers, M06-2X/6-31G(d), at 1 atm. T2: ΔE −51.42, ΔG −32.28 kcal/mol (−34.17 at 1 M). T1: s-trans/s-cis ΔE 2.2 kcal/mol (TJ's spec prose, which cites Liu 2013 SI p. S6). They are recorded in `SOURCES.md` and in the test as cited constants, separate from `reference_values.json` (§5.4.10), which stays HF1/HF2 only.

**5.8.4 Provenance of TJ's data**

- `SOURCES.md` lists, per XYZ: the citation (Liu, Paton, Kim, Liang, Houk, *J. Am. Chem. Soc.* 2013, 135, 15642, DOI 10.1021/ja408437u), the SI page from the header, the level of theory, the transcriber ("TJ"), and the sha256 of the file as TJ supplied it.
  - sha256 prefixes at draft (from the 5-tier bundle): `2_dimethoxybutadiene` 12afa0690b7b3eac, `1_cyclopentadiene` db8390fcc9fc9212, `5_cyclopropene` e61f12a6a2a1ea3f, `P1a_n` c7b9792c062bdff4.
  - The slice regenerates the files from TJ's builder script in a scratch directory under `TMPDIR` (it writes only via pathlib/zipfile; read before running), checks the full sha256, and copies the four files. The script itself is not committed and is never run inside the repo.
- The commit message records each source file name and its full sha256.
- The SI PDFs (`ja408437u_SI.pdf`, `anie_201103998_SI_Paton2011.pdf`, and Cheong & Houk 2004) are **not** committed: they are the publishers' documents. They are cited by DOI, and stay reference for TS geometries and the exo product when T3/T4 land (TJ Q-E4 "A"). Their transcription hazards (Liu's two-column layout, Paton's soft-hyphen minus signs, Paton's "E" column being thermally corrected) are recorded in §5.12 for those versions.
- The repo stays MIT. The data are factual coordinates and energies, cited, and need no licence-gate entry.

### 5.9 Host facts and stop-and-report steps

Each is verified by the named command in the slice before code depends on it. A mismatch stops the slice and is reported with the output; it is never worked around.

| # | Fact | How it is answered | Status at draft |
|---|---|---|---|
| H1 | `gpu4pyscf-cuda12x` depends on `geometric` | `uv.lock` dependency scan | verified 2026-11-23 (lock lists it under gpu4pyscf-cuda12x and eta-rxncat) |
| H2 | Dative-bond SMILES parse and embed with ETKDGv3 (RDKit 2026.09.2) | `.venv/bin/python -I`: `MolFromSmiles('N->[Pd](Cl)(Cl)<-N')`, `EmbedMolecule` | verified: parses, embed status 0 |
| H3 | RDKit `pruneRmsThresh` merges butane g⁺/g⁻ | 100 embeddings, seed 42, thresholds 0.5/0.1 | verified: 0.5 keeps 2 (−180°, −60°); 0.1 keeps 5 (both signs) |
| H4 | ETKDGv3 with a fixed seed and `numThreads=1` is bit-reproducible across runs on this host | Embed twice, compare coordinates exactly | to verify in slice 05 |
| H5 | Low-frequency noise of finite-difference Hessians: xtb (gradient FD, step 0.005 Bohr) and UMA (float32 forces) on butane gauche, 3 reruns | Spread of the lowest 3 frequencies and of G | to verify in slice 06/07; sets `imag_tol_cm1` and confirms that the Q5 bounds can hold |
| H6 | geomeTRIC 1.1.1: `run_optimizer` logging/files side effects, convergence-set names, the exception types raised on failure and maxiter, `hessian` values, `$freeze` syntax | Read `geometric/optimize.py` and `params.py`; run a two-step toy | partly verified (fileConfig, prefix.log, dirname, `hessian` never/first/each/first+last, GAU set) |
| H7 | xtb 6.8.0 energies are deterministic at `OMP_NUM_THREADS=1` | 3 runs, compare | to verify in slice 06 |
| H8 | `--alpb toluene` (xtb 6.8.0), `pbe0` (libxc in PySCF 2.15.1), `def2-svp` (PySCF 2.15.1) | Run each once | `toluene` dielectric verified in repo; the rest to verify in slice 07 |
| H9 | RDKit most-common-isotope masses exist for Z 1–118 | Loop Z 1–118 | spot-checked (H, C, N, O, Cl, Br, Rh, Pd, Ir, Pt, Tc, Og); full loop in slice 03 |
| H10 | RDKit 2026.09.2 `rdDetermineBonds.DetermineBonds(mol, charge=0)` + `AssignStereochemistryFrom3D` on TJ's four XYZ gives the §5.8.3 SMILES; each round-trips and embeds with ETKDGv3, seed 42 | Run on the files regenerated in scratch | verified 2026-11-23 (all four; embed status 0). P1a_n's SMILES equals its mirror's (meso), checked |
| H11 | xtb 6.8.0 accepts `--alpb dioxane` | Run once | verified 2026-11-23 (exit 0, "Solvent dioxane"; also dmso and toluene) |
| H12 | Whether GFN2 puts the lowest s-trans T1 record below the lowest s-cis-side record | The T1 xtb run in slice 07b, before the test is written | to verify in slice 07b; fixes the ordering gate (§5.7) |
| H13 | The agent firewall allows `git add`/`git commit` of `tests/candidate_outputs/v0.3.0/*` without reading the files | One dry-run `git add -n` in slice 07 | to verify in slice 07. If it is denied, stop and report to the lead: the person decides how R1 is carried out |

### 5.10 Starter discrepancies to record (`docs/prd/v0.3.0/DISCREPANCIES.md`, minimum set)

| ID | Starter file | Starter behaviour | v0.3.0 decision |
|---|---|---|---|
| DV-01 | `core/thermo.py` | Thermo math (numpy) inside core | Moved to `eta_rxncat.thermo` (D1); contracts stay in core |
| DV-02 | `core/thermo.py` | No rotational symmetry number | σ from geometry (D4) |
| DV-03 | `core/thermo.py` | Grimme B_av = the molecule's mean moment of inertia | B_av = `ThermoConfig.qrrho_rotor_moment_kg_m2` (1e-44 kg·m², Grimme 2012) |
| DV-04 | `core/thermo.py` | E_trans+rot = 3 RT for linear molecules | 5/2 RT for linear |
| DV-05 | `core/thermo.py` | 21-element mass table; others silently 12.0 | RDKit most-common-isotope, Z 1–118, error on a miss |
| DV-06 | `core/thermo.py` | Drops the six eigenvalues nearest zero | Diagonalise in the vibrational complement (§5.5.1) |
| DV-07 | `core/thermo.py` | Modes in (−10, 10) cm⁻¹ silently dropped from ZPE and S | Counted with \|ν\|; listed as soft modes |
| DV-08 | `core/models.py` | `quasi_rrho_mode` lists `head_gordon` but falls back to RRHO | Not offered; `entropy_model: Literal["grimme_qrrho"]` (existing) |
| DV-09 | `core/thermo.py` | `is_valid_stationary_point` flag plus notes | `NotAMinimumError` (§5.4.1) |
| DV-10 | `conformers/ensemble.py` | XYZ input with guessed bonds; returns the input on any failure | SMILES input; typed errors (D2) |
| DV-11 | `conformers/ensemble.py` | RDKit pruning merges mirror conformers; no energy pruning | Own proper-rotation dedup + degeneracy + energy window (D3) |
| DV-12 | `conformers/ensemble.py` | Exponents clipped at 500 | Log-sum-exp |
| DV-13 | `optimize/gs_optimizer.py` | geomeTRIC imported at module top; writes `eta_opt.log` and a scratch folder in cwd; reconfigures logging | Lazy import in an extra; sandboxed (§5.5.5) |
| DV-14 | `optimize/gs_optimizer.py` | "Soft-mode fallback" is tric → cart after a bare `except Exception` | A recorded three-step ladder; typed errors; engine errors propagate |
| DV-15 | `optimize/gs_optimizer.py` | Uses `res.electronic_energy_hartree`, `res.forces_hartree_per_bohr` on a `PotentialEngine` with `evaluate(compute_forces=...)` | The v0.2.0 `Engine.evaluate(state, forces=, hessian=)` → `PotentialResult.energy_hartree` |
| DV-16 | `tests/unit/test_v030_thermo_conformers.py` | Hard-coded fake energies (−158.4500, −158.4485) | Tier-D closed forms and real UFF/xtb runs |
| DV-17 | `MolecularState` | Starter has `name` and `coordinates` of unchecked shape | The v0.1.0 contract is kept; `species_id` lives on the ensemble |
| DV-18 | Plan vs zip, PR #8 | The zip adds "plus incremental solvation stage test" and done criteria | TJ v0.3.0 Q4 "C": both (PD-007 → decided) |
| DV-19 | TJ's 5-tier bundle, `tier1_*.yaml`, `tier2_*.yaml` | Graph-schema YAML (does not load in the v0.1.0 schema); conformer ranking on `rdkit_ff`; RMSD thresholds 0.35/0.25 Å; XYZ templates as the only geometry | Provisional inputs in the v0.3.0 fixture format (TJ Q-E3 "B"); derived SMILES plus the XYZ as a seed; recipe-engine ranking and this draft's dedup (§5.8.3). Revisited when the YAML/JSON format is defined |
| DV-20 | TJ's Tier 2 test | `hits_by_stage["gs_opt_freq"] == 3` counted per node | Reported per species as `species_stage_cache`, beside per-conformer `engine_calls` (§5.4.9) |

### 5.11 Files touched (per proposed slice; collision check)

- **01:** `docs/prd/v0.3.0/**` (new), `docs/prd/PLAN_DISCREPANCIES.md`.
- **02:**
  - `src/eta_rxncat/core/thermo_models.py`, `src/eta_rxncat/core/ensemble_models.py`, `src/eta_rxncat/core/optimization_models.py` (new);
  - `src/eta_rxncat/core/__init__.py`;
  - `tests/unit/core/test_core_thermo_models.py`, `tests/unit/core/test_core_ensemble_models.py`, `tests/unit/core/test_core_optimization_models.py` (new; names checked against the existing `tests/unit/core/*`);
  - `tests/unit/test_package.py`.
- **03:** `src/eta_rxncat/thermo/{__init__,modes,symmetry,rrho,boltzmann,errors}.py` (new), `tests/unit/thermo/**` (new). `symmetry.py` shares the automorphism and Kabsch helpers with `conformers/` through `thermo/_geometry.py`, imported by conformers.
- **04:**
  - `src/eta_rxncat/optimize/{__init__,base,errors,geometric_impl}.py`;
  - `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`, `AGENTS.md` (Licence guardrails, Engine tests markers), `tools/licence_gate.py` (profiles), `tests/unit/tools/**` (profile tests);
  - `tests/unit/optimize/**`, `tests/conftest.py` (the `opt_geometric` marker);
  - `lore/ADRs/ADR-0023-*.md` (new);
  - `tests/unit/test_package.py`.
- **05:** `src/eta_rxncat/conformers/{__init__,generate,dedup,errors}.py`, `tests/unit/conformers/**`.
- **06:** `src/eta_rxncat/orchestrator/{__init__,species,metrics}.py`, `tests/unit/orchestrator/**`, `tests/integration/test_incremental_stage.py`.
- **07:**
  - `tests/data/human_fixtures/{hf1_butane.yaml,hf2_diels_alder.yaml,reference_values.example.json}`;
  - `tests/e2e/{__init__,conftest,test_hf1_butane,test_hf2_diels_alder}.py`;
  - writes and commits `tests/candidate_outputs/v0.3.0/{hf1_butane,hf2_diels_alder}.<recipe>.json` (TJ R1 "A"; never read during stage work; never `tests/fixtures/`).
- **07b:**
  - `tests/data/human_fixtures/e2e5/{xyz/2_dimethoxybutadiene.xyz,xyz/1_cyclopentadiene.xyz,xyz/5_cyclopropene.xyz,xyz/P1a_n.xyz,t1_dimethoxybutadiene.yaml,t2_cp_cyclopropene.yaml,SOURCES.md}` (new);
  - `tests/unit/conformers/test_e2e5_smiles_derivation.py` (new; tier D);
  - `tests/e2e/{test_e2e5_tier1_dimethoxybutadiene,test_e2e5_tier2_cp_cyclopropene}.py` (new), `tests/e2e/conftest.py` (shared with 07);
  - `docs/prd/v0.3.0/DISCREPANCIES.md` (the H12 verdict);
  - writes and commits `tests/candidate_outputs/v0.3.0/{e2e5_t1,e2e5_t2}.<recipe>.json` and `e2e5_smiles.json` (TJ R1 "A"); never `tests/fixtures/`.
- **08:**
  - `tests/acceptance/test_accept_v030.py`, `docs/prd/v0.3.0/ACCEPTANCE_RESULT.json`;
  - README, plus `tests/unit/test_readme*.py` if present (derivation tests);
  - `CHANGELOG.md` (scribe).

### 5.12 Forward plan: TJ's 5-tier suite by version (TJ Q-E1 "A"; not v0.3.0 scope)

TJ, verbatim: "Q1. A". Each tier runs in the version that delivers its features, and the full YAML suite re-runs all five at v0.9.0.

| Tier | Version | What it needs first | Carried facts (from the 5-tier assessment) |
|---|---|---|---|
| T1, T2 | **v0.3.0** (this draft) | species runner, thermo, caching | — |
| T3, TS barriers and grafts | v0.5.0 | v0.4.0 mapper, v0.5.0 P-RFO TS | Index fix 1 `[1,2,3,5]` approved (TJ Q-E4 "A"), applied with a note when T3 lands. TS geometries from Liu 2013 SI. GFN2 barriers were 3–7 kcal/mol low on TJ's geometries. |
| T4, endo/exo selectivity and pruning | v0.6.0 | Boltzmann-weighted selectivity | Index fix 2 `[0,1,3,5,11]` approved. The exo product P1b_x comes from Liu 2013 SI. The GFN2 endo/exo ΔΔE matched M06-2X (4.86 vs 4.79). |
| T5, the proline cycle | v0.9.0 | v0.8.0 energetic span, v0.9.0 topology audit and harness | Geometries from Cheong & Houk 2004. O-Anti-14's identity and the cycle closure are open with TJ (`<queue-item>`). |
| All five via YAML | v0.9.0 | `orchestrator.run_from_yaml` | TJ drafts `tier3_da_barrier_unmapped`/`tier4_endo_exo_unmapped` for review in their versions (TJ Q-E3 "B"). Every YAML stays provisional until the format is defined. |

Transcription hazards for those versions: Liu 2013 interleaves two geometry columns per page; Paton 2011 writes minus signs as a soft-hyphen sequence that a plain parser drops; Paton's "E(M06-2X)" column is the thermally corrected energy, not the electronic energy. Every transcribed file passes a formula and connectivity check first.

## 6. Negative Constraints

- **DO NOT** import `geometric` anywhere except inside functions of `src/eta_rxncat/optimize/geometric_impl.py`. Never import it in `core`, `thermo`, `conformers` or the package `__init__`s.
- **DO NOT** add an agent-made licence exception. The only exemption change is the one moved by TJ's Q3 "A"; any other failing package is reported to TJ.
- **DO NOT** write to `tests/fixtures/`, promote a candidate, or invent reference values. `tests/fixtures/v0.3.0/*` is TJ's alone.
- **DO NOT** treat committing a candidate (TJ R1 "A") as promoting it, or read a committed candidate back as a reference.
- **DO NOT** confirm, correct or "fix" a derived T1/T2 SMILES on TJ's behalf, or let acceptance pass on `pending_confirmation`. A SMILES that does not re-derive from TJ's XYZ is a stop-and-report.
- **DO NOT** edit TJ's XYZ files, their comment lines or their atom order. They land byte-identical, with the sha256 recorded; seeds are reordered in memory only (§5.4.4).
- **DO NOT** commit the SI PDFs or TJ's bundle builder script, or run that script inside the repo.
- **DO NOT** gate GFN2 on a numeric literature window (TJ Q-E5 "C"), and do not widen TJ's T2 window to let UMA pass. A UMA miss is a stop-and-report finding.
- **DO NOT** switch the default recipe to MACE, UMA or OMol25 in v0.3.0. That is raised to TJ with the data (§5.7).
- **DO NOT** build T3–T5, a YAML suite runner, or the topology audit in v0.3.0 (§5.12).
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/` during stage work. Tests write candidates; they never read them back as a reference.
- **DO NOT** loosen a tolerance to make a run pass. A bound that measured noise breaks is a stop-and-report finding (H5).
- **DO NOT** let an optimizer, conformer or thermo function return its input, a partial result or a flag in place of an error. Use the typed errors in §5.4.
- **DO NOT** catch `EngineError` inside the optimizer bridge or the ladder.
- **DO NOT** let geomeTRIC write outside its temporary directory, or leave the logging configuration changed.
- **DO NOT** use RDKit's `pruneRmsThresh` for deduplication, or a reflection in any RMSD used for dedup or σ.
- **DO NOT** default a symmetry number, a mass or a multiplicity.
- **DO NOT** store `ThermoResult` as a store row (D6), or overwrite gas-phase G with a solvated value.
- **DO NOT** change any engine file or the `eta_rxncat_engines` ledger node (1922/2000 characters). Stop and report if a change is needed.
- **DO NOT** edit `architecture.yml` by hand. Use `hyper_ledger.py` with `--id` for existing nodes; never `--from-spec` replacement on them.
- **DO NOT** run `HACF-install.sh`, `HACF-uninstall.sh` or any migrate apply (HACF HOLD). **DO NOT** start slice execution before TJ's go (lead, 01:51Z).
- **DO NOT** push, tag or open a PR. **DO NOT** modify `PRDs/`.
- **DO NOT** hard-code version facts in tests. Derive them from the lock, from `importlib.metadata` or from records.
- **DO NOT** put the HF token in any file, row, log or record (v0.2.0 rule). The UMA recipe uses the host's existing HF login, and tests skip with a stated reason when it is absent (fail under acceptance).

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| FD Hessian noise (float32 UMA, xtb gradient FD) creates spurious small imaginary modes or G jitter above the Q5 bounds | Medium | High | H5 measures it first. Keyed `imag_tol_cm1`. Soft modes are Grimme-damped. The imag-mode push is recorded. Stop-and-report if the bounds can't hold. |
| The automorphism count explodes (many methyl groups) | Low for HF1/HF2; medium later | Medium | Keyed `max_automorphisms` cap raises `ThermoInputError`; the record says so. A smarter point-group finder is a later version. |
| geomeTRIC side effects leak (logging, files) across a long run | Medium | Medium | Sandbox plus tests on the logging state and the cwd listing. |
| Moving geomeTRIC out of base breaks a v0.1/v0.2 consumer that imports it | Low (nothing imports it, per ADR-0011) | Low | `grep -rn geometric src tests` in slice 04; the base gate passes. |
| `uv lock` re-resolution drifts other packages | Low | Medium | Only the marker change is expected; any other diff is a stop-and-report. |
| ETKDG on organometallics is poor (beyond HF1/HF2) | High for later versions | Low now | Out of v0.3.0 fixtures; recorded in known limits. CREST is a later subprocess engine. |
| TJ's references or promotion arrive late | Medium | Schedule only | Acceptance is designed to fail on `pending_*`. Everything else builds and audits first. |
| A GFN2 conformer ordering differs from UMA's (for example butane gauche/anti) | Medium | Low | Each recipe is regressed only against itself; accuracy is gated for UMA only (TJ Q5 "A"). |
| GFN2 overbinds the T2 Diels–Alder by 17.8 kcal/mol in ΔE (measured: −69.19 vs M06-2X −51.42), so its ΔG_rxn lands near −52 kcal/mol at 1 M, outside TJ's −42…−20 window. HF2, also a Diels–Alder, is very likely affected the same way | Certain for T2 on GFN2 | Medium: the default recipe cannot meet a TJ window | Window reported, not gated, on GFN2 (TJ Q-E5 "C"); gated on UMA. The record lists it in `known_limits`; the lead raises the MACE/UMA/OMol25-as-standard proposal to TJ with the numbers. |
| UMA misses TJ's T2 window too | Unknown (not measured; needs the uma env) | High: acceptance fails | Stop and report with the numbers, never widen the window. UMA is measured first in 07b, before the acceptance slice. |
| RDKit bond perception from XYZ gives a wrong SMILES (for example a strained cyclopropene or the tricyclic P1a_n) | Low (H10 verified all four) | High: a wrong molecule becomes a reference | Tier-D re-derivation test; TJ confirms every SMILES before acceptance (US-017). |
| An XYZ seed fails the connectivity match on a later RDKit | Low | Medium | `ConformerInputError`, never a silent drop; the RDKit version is keyed. |
| The firewall blocks committing candidate outputs (TJ R1 "A") | Medium | Low: process only | H13 dry run in slice 07; the lead and the person decide how R1 is carried out. |
| The T1 s-cis-side class collapses to s-trans on optimization with one recipe, failing the "both classes" gate | Low | Medium | The XYZ seed and 40 embeddings make it present before optimization; a collapse is a finding with the dihedrals, not a reason to drop the gate. |

## 8. Success Metrics

- All 17 user stories pass their criteria. Every AGENTS.md required check exits 0 in each slice. The licence gate passes in `base`, `opt-geometric`, `gpu`, `mlip-mace` and `mlip-uma`.
- The tier-D suite runs in `.venv` without extras, offline, in under 60 s (recorded).
- Incremental-solvation counts are exact: 0 upstream calls, n_kept ALPB calls and 1 PySCF call per the HF2 run. For T2 (xtb): 0 upstream calls, upstream stages served for 3 of 3 species, the solvation stage missing for 3 of 3 species with n_kept calls in total, and a solvated ΔG_rxn ≠ the gas value.
- `ACCEPTANCE_RESULT.json` exists at a recorded commit with:
  - both recipes for HF1, HF2, T1 and T2;
  - regression `pass` and accuracy `pass` (UMA) or `reported` (xtb), per TJ Q5 "A";
  - T1/T2 gated checks `pass` per the §5.7 tier table: T2 ΔG_rxn(1 M) inside (−42, −20) on UMA, and the GFN2 value reported with its deviation;
  - T1/T2 SMILES confirmed by TJ (no `pending_confirmation`);
  - benchmark metrics per stage.

  Run with `ETA_RXNCAT_ACCEPTANCE=1`, with zero skips.
- README and CHANGELOG v0.3.0 claims are derived from that record (tests enforce this).
- `docs/prd/v0.3.0/DISCREPANCIES.md` has at least 20 rows, including the H12 verdict. PD-007 is `decided`.
- The candidate outputs for all four cases are committed on the feature branch (TJ R1 "A"), and `tests/fixtures/` is unchanged by any seat.
