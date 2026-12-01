# RedTeam_Report — eta-rxncat v0.5.0 (TS P-RFO Optimizer & Active-Core Frequency Validator, Human Fixture Tier 3)

- **Purpose:** adversarial analysis of `spec/active/Draft_PRD.md` for `/hyper-resolve`. The resolver answers each finding by its id.
- **Input judged:** `spec/active/Draft_PRD.md`, sha256 `01338683927349e96952d48480fcb7946689ff765485777145a63d80de101337` (472 lines), in the repo at `0d2a8d3`.
- **Author:** spec-red-team (Opus 5.5, `claude-opus-5-5`), 2026-11-24.
- **Also read:** `spec/compiled/architecture.yml` (11 nodes, all `clean`); `hyper_lore.py list --json` (32 nodes, all `PROPOSED`/`origin: agent`, so **none binding** under R23); `.agents/rules/`; `AGENTS.md`; the code of the nodes in the blast radius (listed in Part C); TJ's 5-tier spec §3; the 5-tier assessment.
- **Not read:** `spec/archive/`, `tests/candidate_outputs/`, any TS-optimizer source (geomeTRIC, Sella, pysisyphus, Eta_Scripts), and nMAP. The clean room was kept.
- **Code graph:** `hyper_codegraph.py search` returned `status: stale_index` (codebase-memory-mcp 0.12.1). I used the nodes' `files:` globs and `grep` instead.
- **Blast radius:** derived **by reading the graph**, not by running `hypergraph_updater.py`, which I did not run.

**Verdict: no blocker.** The draft is well grounded and keeps TJ's A1–A4. Its weak points are in four places:
- the seam between a TS and the existing ensemble, thermo and reaction contracts, all of which assume a SMILES;
- how a TS is told apart from the wrong saddle;
- what the pre-build measurement actually decides;
- a few undefined numbers that leave the tests untestable.

**Counts: 0 blocker · 6 high · 11 medium · 5 low (22 findings).**

### Measurement made for this report

The host check came first: load 0.78, 10 GiB available, no other python, pytest or xtb jobs. The run was GFN2, CPU only, xtb 6.8.0 via `ETA_RXNCAT_XTB`, through eta's own `XTBSubprocessEngine` with a finite-difference Hessian, `thermo.modes.normal_modes` and `thermo.masses`. Active set `[0..5]`. Inputs were Liu's M06-2X geometries. The script was in scratch at `<home>/.cache/eta-rxncat-tmp/redteam-v050/` and has been removed.

| TS | Wall time, FD Hessian | max \|F\| (Eh/Bohr) | Lowest ν (cm⁻¹) | Active-core KE fraction, mode 0 | Next-highest fraction |
|---|---|---|---|---|---|
| TS1a_n (18 atoms) | 1.7 s | 1.5e-2 | −416.2, 71.0, 181.7 | 0.93 | 0.887 (ν ≈ 1511, C=C stretch) |
| TS1b_n (21 atoms) | 2.0 s | 6.4e-3 | −509.2, 140.1, 199.0 | 0.95 | 0.86 (ν ≈ 1480) |

I also took the forming-bond distances from the committed XYZs and set them against RDKit's `DetermineConnectivity` threshold (1.3 × Σr_cov; C–C 1.976 Å):

| TS | Closest non-bonded heavy-atom pair | Margin to the bond threshold |
|---|---|---|
| TS1a_n | 2.278 Å | ≥ 0.30 Å |
| TS1b_n | 2.114 Å (2–8, 3–7) | 0.138 Å |

---

## Part A — Severity ledger (most severe first)

**F1 · high · A TS has no SMILES, but four existing contracts need one, and the draft routes the barrier through all four.**
- **Where:** `eta_rxncat_thermo` (`thermo/rrho.py:thermochemistry(smiles=…)` → `thermo/symmetry.py:rotational_symmetry_number`, which requires `Chem.AddHs(smiles)` atom order to equal the state's) and `eta_rxncat_core`:
  - `ConformerEnsemble.smiles` has `min_length=1`;
  - `ConformerRecord.optimization: OptimizationResult` and `degeneracy`, which comes from `assign_degeneracy(state, smiles, …)`;
  - `orchestrator/reaction.py:ReactionSpec._conserved` parses a SMILES for every species.
- **What the draft does:** §5 "Barrier" treats the TS as "a one-record ensemble" through `reaction_free_energy` and says only that *conservation* goes by formula. It does not see that G(TS) itself cannot be computed without a SMILES, because σ needs one. It also does not see that a separate `TSOptimizationResult` (§5 Contracts) would not fit `ConformerRecord.optimization`.
- **Why it matters:**
  - Either the builder fakes a TS SMILES (a dotted reactant SMILES with atoms re-ordered to match the XYZ order), or it changes core contracts that `species_runner` and the committed fixtures consume.
  - σ and the TS mirror degeneracy each move ΔG‡ by RT ln 2 = 0.41 kcal/mol. Cp and cyclopropene are both C2v (σ = 2); the endo TS1a_n is Cs (σ = 1).
  - A C1 TS of achiral reactants has an enantiomeric twin (g = 2) that the draft never mentions.
- **Decision it forces:**
  - (a) How σ is obtained for a TS: a geometry-only symmetry search, a perceived-graph route, or a supplied SMILES with a stated atom order.
  - (b) Whether TS mirror degeneracy enters ΔG‡. Part C, Q-TJ2 asks TJ about the convention.
  - (c) Whether the barrier gets its own `BarrierSpec`/function (formula conservation, TS record type) or widens `ConformerRecord`/`ReactionSpec`. That choice decides whether `eta_rxncat_core`'s ensemble models change.

**F2 · high · The initial-mode rule ("largest active-core fraction") can pick a stiff C=C stretch instead of the reaction mode.**
- **Where:** US-004; Negative Constraints ("DO NOT start … from lowest eigenvalue alone").
- **Evidence:** measured above. At Liu's TSs on GFN2, the reaction mode's fraction (0.93/0.95) beats a ~1500 cm⁻¹ C=C stretch (0.887/0.86) by only 0.04–0.09. That is at a converged M06-2X saddle.
- **Why it matters:**
  - At the mapped M1 guess (core frozen at TS1a_n's positions, not stationary), or on any start without a negative eigenvalue, the stretch can rank first. P-RFO then maximises along a bond stretch and either diverges or finds a wrong saddle.
  - The rule as written has no eigenvalue condition at all.
- **Decision it forces:** restrict the candidate modes, for example to negative eigenvalues or the lowest *k*, or rank by overlap with the forming-bond stretch vectors the YAML already names (`constrained_core`/forming pairs). The fallback must also be stated for a state with no `active_atom_indices` (see F16).

**F3 · high · "Connectivity equals the reference TS" cannot tell the right saddle from a wrong one, and the geomeTRIC cross-check gates on that check alone.**
- **Where:** G4; US-009/010/011; US-013 ("gates only on connectivity equality"); `mapping/report.py:perceive_bonds` (covFactor 1.3).
- **Evidence:** forming bonds at the reference TSs are 2.11–2.34 Å, above the 1.976 Å C–C perception threshold. So a TS's perceived graph is exactly the **reactants'** graph.
- **Why it matters:**
  - Any saddle that keeps reactant connectivity passes the check: a rotation of the vdW complex, a methyl or CF₃ rotor TS, an exo or other-face approach.
  - Only the −50 cm⁻¹ cutoff and the KE fraction stand between a wrong saddle and a pass.
  - The cross-check meant to catch "a home-written P-RFO that converges to the wrong saddle" (Risk row 1) gates on exactly this weak signal.
  - In the other direction, TS1b_n's margin is 0.138 Å. A later TS on UMA could perceive a forming bond and fail on a correct saddle.
- **Decision it forces:** add a geometric identity check per case, each keyed and measured, not guessed:
  - forming-bond distances inside a window, for example (threshold, 2.6] Å;
  - and/or the imaginary mode's projection onto the forming-bond stretches above a bound, with both bonds shortening in phase.
  - Also decide whether the cross-check compares those quantities as well.

**F4 · high · The draft is ambiguous about whether GFN2 TS validation and connectivity are gated.**
- **Where:** G4, US-009/010/011 ("Per recipe: validated TS; connectivity == …") against Risk row 2 ("GFN2 is report-only; … a miss is a finding, not a gate failure for GFN2").
- **Why it matters:**
  - **Reading A (gated):** a GFN2 TS that GFN2's ~18 kcal/mol overbinding pulls off the reference blocks the verdict.
  - **Reading B (reported):** a P-RFO that fails on xtb passes silently, and xtb is the CPU recipe most of the tier-D/E2E evidence runs on.
  - Q-E5 C speaks to numeric *windows* and to *orderings*. It does not say whether "converged and validated" is a gate on GFN2.
- **Decision it forces:** which GFN2 outcomes are pass/fail. Recommendation: convergence plus exactly one imaginary below the cutoff are gated (a code-correctness property); KE fraction, connectivity and ΔG‡ are reported. If resolve reads Q-E5 as not settling this, it goes to TJ (Part C, Q-TJ3).

**F5 · high · The geomeTRIC black-box cross-check has no workable mechanism as specified.**
- **Where:** US-013; §5 Dependencies; `optimize/geometric_impl.py`.
- **Why it matters:**
  - `geometric-optimize --transition yes` (the CLI) cannot drive eta's engines: eta's xtb is a subprocess wrapper and UMA goes through the fairchem bridge. geomeTRIC's own engines are not "the same engine" (via ASE they would be a different xtb build).
  - eta's in-process adapter deliberately never calls `run_optimizer`, because it closes the host's log handlers (R2). It replicates `run_optimizer`'s internal setup instead, and its own comments cite `step.py`/`internal.py`.
  - Running TS mode through that replicated loop assumes whatever TS-specific setup `run_optimizer` does, and under TJ A1 no seat may read that code to find out. So it is not a black box, and it can be silently wrong.
  - geomeTRIC's TS mode also needs a Hessian policy (its CLI `--hessian`), which the draft does not set, and its Hessian calls must be counted separately from P-RFO's.
- **Decision it forces:** a mechanism that uses only documented entry points. For example, a subprocess that calls the documented `geometric.optimize.run_optimizer(customengine=<eta bridge>, transition=True, hessian=<stated>)`, documentation only, with the subprocess isolating R2. Or say plainly that the cross-check is not feasible on these engines and stop relying on it as the Risk-row-1 mitigation. The geomeTRIC "Non-AI" licence look is still open with TJ; this use extends it to an acceptance-only path.

**F6 · high · The pre-build UMA measurement (TJ A4) has no decision rule, measures the wrong quantity for some cases, and leaves out the A2 numbers.**
- **Where:** §5 Execution checklist step 0; Risk row 3; TJ A4 "Q4. A".
- **Why it matters:**
  - Step 0 measures **ΔE‡ at literature geometries**, but the windows are on **ΔG‡ (1 M) at UMA stationary points**. "Any case headed outside its window" has no translation and no margin.
  - The obvious translation, ΔE‡_UMA + (ΔG‡ − ΔE‡)_literature, is impossible for N4 and cyclobutenone: Paton's "E" column is the thermally corrected energy, so Paton gives no electronic E (assessment addendum).
  - The same "measure before the build" logic applies to A2 and nobody measures it. An FD Hessian at each literature TS costs about 2 s on xtb (measured) and 6N+1 forward passes on UMA. That one Hessian per case gives the imaginary count, the cutoff and the KE fraction before P-RFO exists.
  - The DA cases have a wide margin on GFN2 (0.93/0.95 against 0.60). TS3a/TS4a (methyl and CF₃ on the forming-bond carbons; the CF₃ mass rides along with the reaction coordinate) and N4 are unmeasured.
  - UMA is float32 with `fd_step_bohr` 0.005. Its FD noise floor near −20 cm⁻¹ (the count threshold) is also unmeasured (see F17).
- **Decision it forces:**
  - (a) The numeric go/no-go rule for step 0, and what offset is used for the Paton cases.
  - (b) Whether step 0 also takes an FD Hessian at each literature TS on UMA (and GFN2) and reports n_imag, ν and the KE fraction.
  - (c) What happens when a case's fraction or count misses A2 at the literature geometry (Part C, Q-TJ1).

**F7 · medium · The Cartesian rigid-motion projection "reusing the Eckart construction of `thermo.modes`" uses the wrong basis.**
- **Where:** §5 "Coordinates"; `thermo/modes.py:_rigid_basis` (mass-weighted: `sqrt_m` translations, `r × e · sqrt_m` rotations) and `normal_modes` (raises `ThermoInputError` on |ν| < 1e-3).
- **Why it matters:**
  - Projecting a *Cartesian* gradient or Hessian with the *mass-weighted* rigid vectors removes a non-rigid component whenever masses differ. The projected gradient can then fall below the convergence thresholds while the true gradient has not, which is a false convergence.
  - Tier-D model surfaces with equal masses cannot catch it.
  - Calling `normal_modes()` inside the loop can crash mid-search on a near-zero mode.
  - The draft also leaves unsaid which space the followed mode and its "active-core fraction" live in: the Cartesian Hessian's eigenvectors (no masses) or the validator's mass-weighted modes. They are different metrics.
- **Decision it forces:** the space P-RFO works in and its projector (non-mass-weighted rigid basis for Cartesian); a tier-D test with unequal masses (H vs C); and one stated metric for mode selection.

**F8 · medium · The literature references are taken as quoted numbers, not re-derived, and one standard state is unverified.**
- **Where:** A4 windows; §5 "Barrier"; TJ spec §3 (19.6, 27.8, 18.9, 9.6, 24.5).
- **Evidence:** I re-derived TS1a_n and TS1b_n from the committed headers: 19.64 and 27.79 kcal/mol at 1 atm, 17.74 and 25.90 at 1 M. These match the assessment.
- **Why it matters:**
  - TS3a/TS4a (18.9/9.6) can only be checked once they are transcribed.
  - N4's 24.5 comes from Paton 2011, whose standard state the draft assumes is 1 atm. If Paton reports 1 M or a quasi-RRHO value, N4's window [15.6, 29.6] is off by 1.89 kcal/mol.
- **Decision it forces:** derive every reference by header G arithmetic from the transcribed SI energies and record each one's standard state in `SOURCES.md`. A mismatch with TJ's quoted number becomes a finding before the window is fixed.

**F9 · medium · The transcription check (formula + connectivity) is weaker than a check the repo already has the engine for.**
- **Where:** US-011; Risk row "Transcription error".
- **Why it matters:**
  - TJ confirms the transcriptions only at Phase 3, after every E2E has consumed them. A rejection there re-runs the whole case.
  - Formula and connectivity miss a moved atom that keeps its bonds, and a swapped atom of the same element.
  - A single point at the SI's level (M06-2X/6-31G(d), PySCF engine, minutes on GPU) that reproduces Liu's **electronic** E to ~1e-5 Eh proves the geometry.
- **Decision it forces:** whether an energy-reproduction check is added for the Liu files (TS3a, TS4a). Paton has no electronic E (F6), so N4 and cyclobutenone stay on formula + connectivity + G-consistency. The heavy-run gate applies.

**F10 · medium · No stage kind exists for a TS search; the draft says the store is unaffected, but either option is a contract decision.**
- **Where:** `core/models.py:StageKind` (`conformer_search | constrained_preopt | geometry_opt | frequency | single_point`); `store/artifact_store.py:query(stage_kind=…)`; §5 blast radius ("store: none expected").
- **Why it matters:**
  - Re-using `geometry_opt` with `opt.name=prfo` keeps keys distinct, but it mixes saddles with minima for every reader filtering by kind, including any later reader that assumes a `geometry_opt` row is a minimum.
  - Adding `ts_opt` widens a core `Literal` that graph YAML validation (`eta_rxncat_core` → `eta_rxncat_cli`) consumes.
- **Decision it forces:** which one, stated in the SPEC. If it is a new kind, `eta_rxncat_cli`'s graph validation is in the blast radius.

**F11 · medium · `OptimizerIdentity.version` for an in-repo P-RFO is undefined, and both obvious choices break something.**
- **Where:** §5 Contracts (`identity`); `orchestrator/species.py:opt_stage` keys `opt.name`/`opt.version`; US-008 (failures cached `COMPLETED` with `failed_reason`).
- **Why it matters:**
  - **Version = `eta_rxncat.__version__`:** the 0.5.0 bump (step 9) changes every TS key between the acceptance record and the verdict, so "100% cache hits" fails across the bump and the verdict re-runs P-RFO.
  - **Version = a static string:** a P-RFO fix during the build keeps serving the earlier build's cached failures and results.
- **Decision it forces:** an algorithm-revision constant, bumped whenever behaviour changes, keyed as `opt.version`; and whether E2E stores are fresh per run.

**F12 · medium · Adding a TS method to `Optimizer` would break mapping, which the draft marks "read only".**
- **Where:** §5 "Where it lives" ("a separate abstract method (or a separate ABC; resolve decides)"); `tests/unit/mapping/test_relax.py:RecordingOptimizer(Optimizer)`; `tests/unit/optimize/test_optimize_base.py:Toy(Optimizer)`; `GeometricOptimizer`.
- **Why it matters:** a new `@abstractmethod` on `Optimizer` makes all three un-instantiable. `eta_rxncat_mapping`'s tests then change, against the table's "no change expected", and `eta_rxncat_species_runner`'s `Recipe.optimizer` typing is affected.
- **Decision it forces:** a separate ABC (recommended: it also meets the draft's own "a minimiser can never be called as a TS search"), or accept mapping and its tests in the blast radius.

**F13 · medium · The TS path must never pass through the species runner's minimum handling.**
- **Where:** `orchestrator/species.py:_frequency_and_thermo` → `check_ground_state` → `_push`, which displaces along the lowest imaginary mode and **minimises**. The draft calls for "a TS runner" but has no negative constraint.
- **Why it matters:** re-using the obvious helper silently turns a TS into a minimum and caches it under the frequency key.
- **Decision it forces:** add a negative constraint (see Part B §6). The frequency stage can be re-used: it is keyed by geometry and engine only, and it stores the Hessian.

**F14 · medium · Trust-radius and step-acceptance rules are under-specified for a saddle search.**
- **Where:** §5 "Algorithm" ("step acceptance on the predicted/actual energy-change ratio"); US-002/003; Contracts (`trust_radius_bohr` with no default, minimum or maximum); §3 Out of scope ("bounded number of rejections", no number).
- **Why it matters:**
  - For a P-RFO step the quadratic model mixes an uphill and a downhill part, so predicted ΔE can approach 0 and the ratio blows up.
  - "Rejection" is undefined, and a reject-on-energy-rise rule is wrong for a saddle search.
  - Each rejection also triggers a full FD Hessian (6N+1 gradient calls; cheap on xtb, about 2 s measured, but not on DFT).
  - Without numbers, US-002/003's acceptance criteria and OptimizationFailedError's "too many rejected steps" cannot be tested.
- **Decision it forces:**
  - the acceptance rule, with a guard for |ΔE_pred| < ε (or a gradient-norm criterion);
  - the trust defaults, bounds and update factors;
  - the rejection budget, every number keyed.

**F15 · medium · "Every E2E has a timeout" has no mechanism and no values.**
- **Where:** §5 Lessons; §8.
- **Evidence:** `grep timeout` over `pyproject.toml`, `tests/conftest.py` and `tests/e2e/*.py` returns nothing. The only timeout is `XTBSubprocessEngine.timeout_s` (3600 s *per call*).
- **Why it matters:** the draft also says "No new dependency", so `pytest-timeout` is ruled out unless resolve allows it. A per-call timeout does not stop a P-RFO loop that cycles (100 steps × FD Hessians).
- **Decision it forces:** the mechanism (a subprocess wall-clock in the E2E helper, or a dev dependency), and per-case budgets measured on this host.

**F16 · medium · Validator edge cases and per-case active sets are not specified.**
- **Where:** US-005; `core/models.py:MolecularState.active_atom_indices` (default `[]`); §5 "Tetrazine case" (no active set for TS3a/TS4a); "Cyclobutenone case" (the transcriber sets it).
- **Why it matters:**
  - With an empty active set the fraction is 0, so every TS fails. Or a "None" path skips the check: that is the starter's DV row, which the draft rejects but does not replace.
  - US-004's "lowest eigenvalue by default" path is thereby unreachable in a passing run.
  - For TS3a/TS4a the answer to "which six atoms" (C3, N, N, C6 + two cyclopropene C; substituent carbons in or out) decides whether a CF₃ TS can reach 0.60.
- **Decision it forces:**
  - `TSValidation` refuses an empty active set (an input error before any engine call);
  - the active sets for TS3a, TS4a and N4 are written into the SPEC from the transcribed geometry;
  - `n_imaginary == 0` and `n_imaginary > 1` each map to a named reason.

**F17 · medium · Every "exact" Hessian is a finite difference; UMA's float32 noise against the −20 cm⁻¹ count is unmeasured.**
- **Where:** US-003 ("exact Hessian"); `engines/xtb_subprocess.py:_evaluate` and `engines/_fairchem_bridge.py:_evaluate` (both `fd_hessian`, `hessian_method="finite_difference"`, `fd_step_bohr` 0.005, fairchem `base_precision_dtype` float32).
- **Why it matters:**
  - A spurious mode between −20 and −50 cm⁻¹ on a low-frequency rotor (TS3a/TS4a methyl and CF₃ torsions) makes `n_imaginary == 2` and fails a correct TS.
  - GFN2 at the literature TSs gave clean spectra: lowest real modes 71 and 140 cm⁻¹. UMA was not measured.
- **Decision it forces:** fold into F6(b), and record `hessian_method` in the result. If UMA's noise floor is near the threshold, that goes to TJ ("if UMA proves insufficient"), never a loosened count.

**F18 · low · US-011 is three behaviours in one story, and the story order is out of sequence.**
- **Where:** §4 US-011 (TS3a unmapped + TS4a dual-graft mapped + N4 unmapped, plus the transcription work); US-013 listed before US-012.
- **Decision it forces:** split US-011 into atomic stories so one case's miss does not block the others' acceptance.

**F19 · low · The "copyleft" negative constraint contradicts the code that exists.**
- **Where:** §6 first bullet ("any copyleft package in `src/eta_rxncat/`"). `engines/mace.py` imports MACE, which pulls ASE; TJ allowed that ("fine that the engine MACE pulls in ASE"). xtb is LGPL via subprocess (ADR-0021).
- **Decision it forces:** scope it to the TS product path (`optimize/`, `thermo/`, `orchestrator/`, `core/`), with engines behind the interface excepted, so the constraint is observable and true.

**F20 · low · Step-ordered histories in compared payloads would be brittle.**
- **Where:** US-002 ("the followed mode's overlap history"), US-003 (engine-call count by kind).
- **Why it matters:** one extra step changes the list length, so an exact-list regression fails on a harmless change. This is the v0.3.0/v0.4.0 lesson in a new form.
- **Decision it forces:** histories are recorded but excluded from compared or regressed outputs. Only end-state quantities and counts within measured bounds are compared.

**F21 · low · The TS search's handling of constraints is unstated.**
- **Where:** §5 Contracts (`find_saddle(state, engine, *, options)`).
- **Decision it forces:** state that the TS search takes no frozen atoms or dihedrals, and refuses an options key `constraints`, as `relax_constrained_core` does. This keeps the mapped case's frozen pre-relaxation (ADR-0032) from leaking into the saddle search.

**F22 · low · The TS4a graft's fragment source is not pinned.**
- **Where:** §5 "Tetrazine case".
- **Why it matters:** the fragment must be tetrazine 4 (C4N4F6, 14 atoms, present in TJ's builder `XYZ_FILES`). If any F or CF₃ coordinates are taken from Liu's TS4a, the forming-core RMSD and the connectivity check against TS4a become circular.
- **Decision it forces:** name the fragment file in the YAML and add a negative constraint: "the reference TS never donates fragment atoms".

---

## Part B — Per-section analysis

### Intent & TJ decisions — Analysis
- **Clarifying Questions:**
  - A4 says "resolve measures UMA ΔE‡ at the literature geometries": what numeric condition counts as "headed outside"? → **F6**.
  - TJ's spec gives TS1b_n's reference as 27.8 (1 atm), and the 1 M value is 25.9. Is TJ's [20, 34] meant at 1 M (as the draft applies it) or at 1 atm? Both readings contain both values, so nothing breaks today. The SPEC should still say "1 M, as TJ A4 'A' was relayed".
- **What-If Scenarios:**
  - UMA ΔE‡ at Liu's TS4a lands at 13 kcal/mol, with an unknown thermal offset. It is inside [0.7, 14.7] by ΔE, but by ΔG it could be outside, and nobody can tell. → **F6**.
- **Points for Improvement:** none beyond F6 and F8. The decisions are recorded verbatim and the draft does not re-litigate them.

### 1. Introduction & Goals — Analysis
- **Clarifying Questions:**
  - G1: what masses do the model-surface "atoms" carry? Equal masses hide F7.
  - G4: "perceived connectivity equal to the reference TS" — at a TS this is the reactants' graph (measured). Is it meant as an identity check? → **F3**.
  - G4: is "validated TS" a gate on GFN2? → **F4**.
- **What-If Scenarios:**
  - P-RFO converges on UMA to a CF₃-rotor saddle of TS4a with reactant connectivity, ν = −60 cm⁻¹, KE fraction 0.62 (the core is near the rotor). Every G4 gate passes. → **F3**.
- **Points for Improvement:** G5 "reported only" is reasonable. Add an identity gate (F3) so G4 measures what its prose claims.

### 2. Confidence Mandate — Analysis
- **Clarifying Questions:** the three "only a run can show" outcomes leave out the A2 thresholds per case (KE fraction with CF₃/methyl, and the FD noise count). Should they be the fourth? → **F6**, **F17**.
- **What-If Scenarios:** step 0 passes all windows by ΔE, the build proceeds, and TS4a then fails the KE fraction at 0.55 on a correct saddle. TJ hears about it after nine slices instead of before.
- **Points for Improvement:** move every unmeasured gate into step 0 (one FD Hessian per literature TS per recipe).

### 3. Scope — Analysis
- **Clarifying Questions:**
  - In-scope 2 says "a TS optimisation result (or a widened `OptimizationResult`)". Which one, given `ConformerRecord.optimization`? → **F1**.
  - In-scope 5 says "caches every stage": under which stage kind? → **F10**.
- **What-If Scenarios:**
  - The builder widens `OptimizationResult.converged` or adds TS fields to it. `_opt_from_payload` re-validates v0.3.0/v0.4.0 cached rows, and the promoted fixtures under `tests/fixtures/v0.3.0/` and `tests/fixtures/v0.4.0/` serialise `optimizer`. A shape change breaks regression against TJ-promoted fixtures.
- **Points for Improvement:**
  - Keep `OptimizationResult` byte-compatible (additive identity `Literal` only; `test_identity_rejected`'s "sella" case stays valid).
  - Put TS data in a new model.
  - The out-of-scope list is sound: TS conformers, IRC, multi-level seeding, TRIC, topology audit, graph execution, selectivity, the Lanczos fallback. Its one weak entry is the recovery ladder, whose limits are not numbers (**F14**).

### 4. User Stories — Analysis
- **Clarifying Questions:**
  - US-004: "the mode of largest active-core fraction" among which modes? → **F2**.
  - US-005: behaviour with empty active atoms? → **F16**.
  - US-007: whose σ and degeneracy? → **F1**.
  - US-013: by what mechanism does geomeTRIC run on eta's engines? → **F5**.
- **What-If Scenarios:**
  - US-008: a failed search from a buggy early build is cached `COMPLETED` with `failed_reason`; the fix lands and the E2E still reads the failure. → **F11**.
  - US-012: the verdict re-runs P-RFO under the bumped version key. → **F11**.
- **Points for Improvement:**
  - **F18** (split US-011), **F20** (histories not compared), **F12** (separate ABC).
  - Each story needs a timeout (**F15**).

### 5. Technical Specifications — Analysis
- **Clarifying Questions:**
  - "reusing the Eckart construction of `thermo.modes`": in which space? → **F7**.
  - "trust radius with step acceptance on the predicted/actual ratio": what if \|ΔE_pred\| ≈ 0? → **F14**.
  - "conservation … formula-from-symbols", and what about σ? → **F1**.
  - Tetrazine graft: is the fragment tetrazine 4 from the builder? Which active set? → **F22**, **F16**.
- **What-If Scenarios:**
  - Mass-weighted translations projected from a Cartesian gradient on C/H systems: the projected max \|g\| reads 3e-4 while the true residual is 1e-3, and the TS is declared converged off the saddle. The validator may still pass at a near-saddle, so nothing catches it. → **F7**.
  - Every rejected step refreshes the FD Hessian. On a soft-rotor surface the loop alternates reject, refresh, reject until the unspecified budget runs out. → **F14**.
- **Points for Improvement:**
  - **Blast radius, derived by reading the graph** (not by running the updater). Nodes the feature changes:
    - `eta_rxncat_optimize`, whose dependents are `mapping` and `species_runner`;
    - `eta_rxncat_core`, whose dependents are every node except `scaffold` and `hw_probe`;
    - possibly `eta_rxncat_thermo`, whose dependents are `conformers` and `species_runner`;
    - `eta_rxncat_species_runner` (no dependents);
    - `eta_rxncat_scaffold`.
  - What crosses those boundaries: `optimization_result` (optimize → species_runner), `molecular_state_stage_config_engine_identity` (core → store, which touches F10 and F11), and `thermo_result_normal_modes_symmetry_number` (thermo → consumers, which touches F1).
  - This agrees with the draft's `hyper_ledger.py impact` list. The draft leaves out three effects: `mapping`'s tests under F12, `cli` under F10 if a new kind is added, and the core ensemble models under F1.

### 6. Negative Constraints — Analysis
- **Clarifying Questions:**
  - "DO NOT import … any copyleft package in `src/eta_rxncat/`" contradicts the MACE engine. → **F19**.
  - "DO NOT run GPU/E2E work while another rig's heavy run is active": "active" is observable only through the `free -g` + `ps` check. Name it in the constraint.
- **What-If Scenarios:**
  - The builder re-uses `_frequency_and_thermo` for the TS. No constraint stops it. → **F13**.
- **Points for Improvement — constraints the SuperPRD should add** (each specific and observable):
  1. **DO NOT** pass a TS through `check_ground_state`, `_frequency_and_thermo` or `_push` (F13).
  2. **DO NOT** project a Cartesian gradient or Hessian with the mass-weighted rigid basis, and **DO NOT** call `thermo.modes.normal_modes` inside the P-RFO loop (F7).
  3. **DO NOT** gate TS identity on perceived connectivity alone (F3).
  4. **DO NOT** run geomeTRIC's `run_optimizer` in the eta process (R2), and **DO NOT** drive geomeTRIC TS mode through the replicated loop in `geometric_impl.py` (F5).
  5. **DO NOT** use `eta_rxncat.__version__` as the P-RFO `OptimizerIdentity.version` (F11).
  6. **DO NOT** let the reference TS donate any fragment atom to a graft (F22).
  7. **DO NOT** take a literature reference from a quoted number when the SI's G values are transcribed; derive it and record its standard state (F8).
  8. **DO NOT** accept a TS search with `frozen_atom_indices`, dihedrals or an options key `constraints` (F21).
  9. **DO NOT** compare step-ordered histories in regression or candidate gates (F20).
  10. **DO NOT** validate a TS whose `active_atom_indices` is empty (F16).
  11. **DO NOT** call a finite-difference Hessian "exact" in a record; record `hessian_method` (F17).

### 7. Risks & Mitigation — Analysis
- **Clarifying Questions:** Row 1's mitigation ("black-box cross-check … every acceptance case") rests on F5 and F3, both open.
- **What-If Scenarios:** Row 2 vs G4. → **F4**.
- **Points for Improvement:** add rows for F1 (σ and degeneracy, ~0.4–0.8 kcal/mol), F7 (false convergence), F17 (FD noise on UMA) and F2 (wrong initial mode).

### 8. Success Metrics — Analysis
- **Clarifying Questions:** "Second run of each E2E: 100% cache hits" — across the version bump? → **F11**.
- **What-If Scenarios:** an E2E hangs in a P-RFO cycle with no wall-clock limit and blocks the shared host. → **F15**.
- **Points for Improvement:** state the per-case timeout and the identity gate (F3) as metrics.

---

## Part C

### Questions only TJ can answer (route through the lead → operator)

**Q-TJ1 — when a literature TS misses A2 at the pre-build measurement (from F6, F16).** Example: TS4a's CF₃ groups ride along the reaction mode and the active-core KE fraction is below 0.60 at Liu's geometry on UMA.
- **A (recommended):** treat it like A4: the case goes back to TJ before the build, with the measured fraction. This is the same rule TJ chose for the windows.
- **B:** report-only for that case in v0.5.0.
- **C:** the active set for substituted cases includes the substituent carbon (the threshold stays 0.60).

**Q-TJ2 — ΔG‡ convention for TS symmetry and degeneracy (from F1).**
- **A (recommended):** σ from the geometry for both reactants and the TS; no enantiomeric-TS degeneracy. This matches how the Gaussian literature references are computed, so the windows compare like with like.
- **B:** also include the mirror-image TS degeneracy, g = 2 for a C1 TS of achiral reactants (kinetically complete), and convert the references the same way.

**Q-TJ3 — only if resolve finds Q-E5 C does not settle it (F4).** What is pass/fail on GFN2?
- **A (recommended):** convergence plus exactly one imaginary below the cutoff are gated; KE fraction, connectivity and ΔG‡ are reported.
- **B:** everything on GFN2 is report-only.
- **C:** everything except the ΔG‡ window is gated.

### Checked and found sound
- **Windows:** the A4 windows equal the 1 M literature value ± 7. TS1a_n and TS1b_n recomputed from the committed headers: 19.64/27.79 at 1 atm, 17.74/25.90 at 1 M. The 1 atm → 1 M shift is −1.89 kcal/mol for 2 → 1, and the sign in `ReactionEnergies` is consistent.
- **Atom counts:** 18 / 21 / 21 / 21 / 20, consistent with the formulas.
- **KE formula:** the active-core KE formula is correct for unit-normalised Cartesian displacements re-weighted by mass, which is what `normal_modes` returns.
- **Imaginary count:** the A2 count tolerance equals `ThermoAnalysisOptions.imag_tol_cm1` (20.0), so the validator and the thermo exclusion agree. Soft modes in [−20, 0) enter thermo as \|ν\|, the same rule for TS and minima.
- **A2 thresholds on the DA cases (measured, GFN2, literature geometries):** exactly one imaginary mode (−416 and −509 cm⁻¹, both far below −50), and KE fractions 0.93 and 0.95 against 0.60.
- **FD Hessian cost on xtb:** 1.7–2.0 s for 18–21 atoms (measured), so the refresh cadence of 5 is not a cost concern for the CPU recipe.
- **Identity widening:** an additive `Literal` keeps v0.3.0's `test_identity_rejected` ("sella" still rejected) and every cached `optimizer` payload valid.
- **Frequency stage:** keyed by geometry and engine only and stores the Hessian, so it can be re-used for the TS final Hessian without a key change.
- **Store:** `KEY_SCHEMA` stays unchanged if TS keys go through `opt.*` options (subject to F10 and F11).
- **Graft scheme:** the dual-CF₃ two-single-graft scheme fits ADR-0028 (paired fragment atoms dropped, optional `fragment_delete`).
- **Mapped start:** v0.4.0's M1 relaxed products are promoted fixtures (`tests/fixtures/v0.4.0/m1_relaxed.{xtb,uma}.json`), so the mapped start can be read without touching `tests/candidate_outputs/`.
- **Lore:** no binding node (32 PROPOSED, origin agent). Nothing in the draft repeats a REJECTED, SUPERSEDED or RETIRED node; none exist.
- **Clean room:** the draft's clean-room and licence constraints match TJ A1 and the standing licence policy.
- **Out-of-scope list:** sound, and appropriately firm.

**Code read for this report:**
- `core/optimization_models.py`, `core/ensemble_models.py`, `core/thermo_models.py`, `core/models.py` (StageConfig, StageKind)
- `optimize/base.py`, `optimize/geometric_impl.py` (eta's own adapter, not geomeTRIC source)
- `thermo/modes.py`, `thermo/rrho.py`, `thermo/errors.py`, `thermo/symmetry.py`, `thermo/boltzmann.py`
- `orchestrator/reaction.py`, `orchestrator/species.py`
- `store/keys.py`, `store/artifact_store.py` (query)
- `engines/fd.py`, the xtb and fairchem Hessian paths
- `mapping/relax.py`, `mapping/report.py` (`perceive_bonds`)
- `conformers/degeneracy.py`
- the test subclasses of `Optimizer`
- `tests/e2e/m1.py`, `tests/e2e/data/e2e5/{SOURCES.md, m1_ts1a_n_to_ts1b_n.yaml}`

---

Next step: run `/hyper-resolve` to triage these findings (handed to the lead, which routes to resolve).
