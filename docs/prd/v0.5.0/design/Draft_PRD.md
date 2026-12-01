---
intent: 'Add a clean-room P-RFO transition-state optimizer and an active-core imaginary-mode validator, and prove them with an activation-barrier E2E on TJ''s Tier 3 cases (Human Fixture 3).'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0011, ADR-0019, ADR-0020, ADR-0021, ADR-0023, ADR-0026, ADR-0027, ADR-0028, ADR-0031, ADR-0032]
---

# SuperPRD: eta-rxncat v0.5.0 — TS P-RFO Optimizer & Active-Core Frequency Validator (Human Fixture Tier 3)

> **Status of this draft: COMPLETE for red team.** Written by spec-architect (Opus 5.5,
> `claude-opus-5-5`) on 2026-11-24. TJ answered A1–A4 at 03:03Z (all "A"). Points labelled
> **Architect's choice** were not put to TJ; they are the architect's reading of the code and
> of TJ's earlier answers, and they are the red team's to attack.

## Intent

v0.5.0 is the fifth of ten versions. It turns the v0.4.0 mapped TS *guess* into a verified
first-order saddle point and a free-energy barrier. Plan (`PRDs/Eta-RxnCat_Living_Master_Plan.md`
l.45–47, authoritative per TJ Q1 "A"):

> `PR #10 (feat/ts-optimizer)`: Implement clean-room P-RFO saddle-point optimizer (seeded with
> MLIP/xTB Hessian + periodic exact Hessian refreshes) and active-core imaginary mode projection
> filter (1 negative frequency, >=50-60% active-atom kinetic energy contribution).
>
> `PR #11 (test/e2e-gs-ts-fixture)`: Run E2E validation against **Human Fixture 3** (GS + TS
> reaction map -> activation barrier with mapped substituent).

Human Fixture 3 is TJ's Tier 3 (TJ Q-E1 "Q1. A": T3 → v0.5.0).

### Inputs read (2026-11-24)

| Input | Identity | Use |
|---|---|---|
| Living master plan | `PRDs/Eta-RxnCat_Living_Master_Plan.md` (85 lines) | authoritative scope |
| Reference starter | `PRDs/Eta-RxnCat-v0.5.0.zip`, sha256 `ecfd9aa35b218b5def341fab83f477538f0b9719269fc30f1d9d53860072eda6`, 34 files | reference only (TJ Q2 "B"); read from a scratch copy |
| TJ's 5-tier spec | `<planning>`, sha256 `1e14ff20…c1475b87` (matches `MANIFEST.sha256`) | §3 Tier 3 |
| TJ's bundle builder | same folder, `Eta-RxnCat_5-Tier_E2E_Bundle_Zip_Builder.py`, sha256 `26e92352…6acc8e2` (matches MANIFEST) | read as text only; never executed |
| 5-tier assessment | `<planning>` + addenda | index fixes, GFN2 measurements, SI inventory |
| SI PDFs | `incoming/e2e-5tier-20261123/si/` (Liu 2013, Paton 2011, Cheong & Houk 2004) | geometry source for missing T3 structures (not committed; cite by DOI) |
| v0.4.0 mission | `missions/release-0.4.0/SPEC.md` | settled mapper decisions, M1 |
| v0.3.0 mission | `missions/release-0.3.0/SPEC.md` | `Optimizer` interface, thermo, species runner |
| Ledger | `spec/compiled/architecture.yml` (11 nodes, all `clean`) | blast radius (delta mode) |
| Lore | `python3 .agents/scripts/hyper_lore.py list --json`: ADR-0001…0032, all PROPOSED, `origin: agent`, **none binding** | context; cited where relied on |

## TJ decisions (verbatim; binding)

### Standing decisions that apply

- **Licence** (11-22 14:57Z): "I would prefer to keep ASE out as it would be a major core
  dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for
  DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later.
  But the core remains." (14:59Z): "It's fine that the engine MACE pulls in ASE just not the
  core." P1 (11-23): "As long as the license does not taint the license of the entire repo."
- **Q1 "A"**: the `PRDs/` plan is authoritative.
- **Q2 "B"**: the starter is reference only, with a per-version `DISCREPANCIES.md`.
- **Q3 amended**: "Build, install, and run these autonomously as to move on to the next step/question."
- **v0.3.0 R1 "R1. A"**: candidate outputs are committed on the branch; only TJ promotes them
  (ADR-0027). Numeric bounds are TJ's to set.
- **Clean room** (v0.4.0 Q1, verbatim excerpt): "There is some ownership by the university, my
  advisor and co-authors. They are copyrighted in the code, and that is why I'd like to build this
  clean room approach". No seat opens, clones, fetches or searches Eta_Scripts or nMAP; nMap
  behaviour only via approved docs in `<planning>`.
- **Q-E1** "Q1. A": T3 runs in v0.5.0; the full YAML suite re-runs at v0.9.0.
- **Q-E3** "Q3. B, but these may need updating as we define the YAML/JSON format.": the team
  drafts `tier3_da_barrier_unmapped` from TJ's spec text for his review; TJ supplies missing
  literature geometries; every fixture YAML is provisional.
- **Q-E4** "Q4. A but the files attached can be used as reference.": index fix 1 approved — the
  forming-bond carbons of TS1a_n are `[1, 2, 3, 5]`, not `[0, 2, 3, 4]`.
- **Q-E5** "Q5. C, if it turns out MACE, UMA, or OMol25 are needed then they should become
  standard.": numeric windows gate UMA only; GFN2 is reported, never pass/fail; sign/ordering
  checks GFN2 already reproduces stay gated on both.
- **v0.4.0 settled**: "A double graft is two single grafts" (mission §3 Out of scope); M1's
  pre-relaxed graft is the TS1b_n guess; core frozen via `frozen_atom_indices`, never a dihedral
  constraint (ADR-0032; R26 bound 1e-6 Å).
- **Author** "Thomas J. L. Mustard Ph.D." everywhere. Commits end with the two footer lines
  `Agentic-Assistant: …` / `Agentic-Framework: HACF v<version> (OpenRig)`, version read from
  `.agents/hacf-manifest.json` at commit time (currently 0.6.3).

### v0.5.0 decisions (this interview)

| # | Question | Row | TJ, verbatim | Meaning here |
|---|---|---|---|---|
| A1 | How the TS search is built (clean-room boundary, coordinates, geomeTRIC's TS mode) | `<queue-item>` | "Q1. A" | Own clean-room P-RFO in **Cartesian** coordinates (translations/rotations projected out), written only from the published papers (Banerjee et al. 1985, Baker 1986, Bofill 1994); MIT, numpy, **base install**, mode following on the active core. **No seat reads any TS-optimizer source** (geomeTRIC, Sella, pysisyphus, Eta_Scripts). geomeTRIC's `--transition` mode is used **only as a black-box cross-check in acceptance** (same start, same engine, TSs compared), never in the product path. |
| A2 | Active-core filter: imaginary count, cutoff, KE threshold | `<queue-item>` | "Q2.  A" | Exactly **one** mode below **−20 cm⁻¹** (thermo's `imag_tol_cm1`); that mode below **−50 cm⁻¹**; mass-weighted active-core KE fraction **≥ 0.60**. All three keyed options with these defaults. |
| A3 | Which T3 cases are in v0.5.0, and who transcribes the missing geometries | `<queue-item>` | "Q3. A" | **All four** T3 cases. The team transcribes TS3a, TS4a, cyclobutenone and TS N4 from the attached SIs (Liu 2013, Paton 2011), with formula + connectivity checks and `SOURCES.md` (DOI, SI page, sha256); TJ confirms them at Phase 3 with the candidates. Dual −CF₃ = two single grafts. |
| A4 | ΔG‡ windows per case (UMA-gated) | `<queue-item>` | "Q4. A" | UMA-gated windows on eta's **1 M** ΔG‡: mapped DA (TS1b_n) **[20, 34]** (TJ's, as written); every other case its 1 M literature reference **± 7 kcal/mol**: TS1a_n **[10.7, 24.7]**, N4 **[15.6, 29.6]**, TS4a **[0.7, 14.7]**, TS3a **[10.0, 24.0]**. **Before the build, resolve measures UMA ΔE‡ at the literature geometries**; any case headed outside its window goes back to TJ first. GFN2 reported only (Q-E5 C). |

## 1. Introduction & Goals

**Problem.** v0.4.0 builds a mapped TS guess (M1: cyclobutene grafted onto Liu's endo TS1a_n,
core-frozen pre-relaxed on xtb and UMA) but nothing turns a guess into a saddle point. The repo
has only a minimiser (`GeometricOptimizer` behind `Optimizer.minimize`), and the thermo/species
path treats any imaginary mode as a failure (`NotAMinimumError`, one imaginary-mode push). So the
plan's Hypothesis 1 ("reliable TS initial guesses via quaternion/Kabsch alignment +
constrained-core MLIP/xTB relaxation prior to saddle-point optimization") cannot be tested yet,
and there is no activation barrier anywhere in eta.

**Solution overview.**
1. A clean-room **P-RFO saddle-point optimizer** (`eta_rxncat.optimize`), seeded with the engine's
   exact Hessian and refreshed with exact Hessians on a fixed cadence, Bofill-updated in between,
   with mode following and a trust radius. (Construction: TJ A1 "A".)
2. An **active-core imaginary-mode validator**: exactly one imaginary mode, below a cutoff, whose
   mass-weighted kinetic energy lies mostly on the node's `active_atom_indices`. (Numbers: TJ A2 "A".)
3. **TS thermochemistry** that accepts exactly one validated imaginary mode (excluded from ZPE,
   E_vib and S as `thermo` already does) instead of raising `NotAMinimumError`.
4. An **activation barrier** ΔG‡ = G(TS) − Σ G(reactants), at 1 M and 1 atm, reusing v0.3.0's
   species runner for the reactant ensembles and its standard-state arithmetic.
5. **Human Fixture 3 / Tier 3**: unmapped (from Liu's TS geometry) and TS-mapped (from the v0.4.0
   graft) barrier E2Es on xtb (GFN2, reported) and UMA (gated), with TS geometries and barriers
   committed as candidates for TJ's Phase 3. (Cases: all four, TJ A3 "A"; windows: TJ A4 "A".)

**Audience.** TJ, as user and Phase 3 reviewer. The build seats. v0.6.0 (selectivity: ΔΔG‡
between two TSs, built on this TS path), v0.8.0 (orchestrator stages `optimize_ts`; multi-level
Hessian seeding), v0.9.0 (topology audit as a library feature; the YAML suite re-run).

**Goals (measurable):**
- **G1.** On analytic model surfaces with a known first-order saddle (tier-D unit tests,
  non-diagonal Hessians, rotated frames), the P-RFO optimizer converges to the saddle within the
  stated convergence criteria and ends with exactly one negative Hessian eigenvalue, from starts
  where the lowest Hessian mode is *not* the reaction mode (mode following is exercised).
- **G2.** The validator returns its verdict with every number it used (unit-suffixed keys), and
  the active-core fraction of a mode equals an independent mass-weighted computation in the test
  file within 1e-12.
- **G3.** Importing `eta_rxncat.optimize` (and the new TS submodules) loads no `geometric`,
  `torch`, `pyscf`, `fairchem` or `rdkit`; `eta_rxncat.core` still loads no numpy or RDKit.
- **G4.** For each in-scope Tier 3 case and each recipe (xtb GFN2 on CPU; UMA `uma-s-1p2p1` on
  CUDA), the E2E produces a validated TS (one imaginary mode, cutoff and active-core threshold per
  A2), perceived connectivity of the TS equal to the reference TS's under the stated-rule map
  (ADR-0031 pattern), and a ΔG‡ at 1 M that is recorded (GFN2) or gated in its window (UMA, TJ
  A4 "A"): TS1b_n [20, 34]; TS1a_n [10.7, 24.7]; TS3a [10.0, 24.0]; TS4a [0.7, 14.7]; N4 [15.6, 29.6].
- **G5.** The mapped case's P-RFO TS keeps the forming-bond core `[1, 2, 3, 5]` (template
  numbering) within a reported RMSD of Liu's TS1b_n under the v0.4.0 stated-rule map. **Architect's choice**:
  whether this is gated and at what bound (recommend: reported only in v0.5.0; v0.4.0 already
  gates the guess at 0.10 Å).

## 2. Confidence Mandate

**Score: 8/10.** The codebase answers most of the design: the `Optimizer`
interface, all five engines return Hessians (rdkit_ff, xtb, MACE, UMA/eSEN via the fairchem
bridge, PySCF analytic or FD), `thermo.modes.normal_modes` already Eckart-projects and returns
mass-normalised modes, `reaction_free_energy` already does the 1 M / 1 atm arithmetic, and M1
already produces the mapped guess. TJ decided A1–A4 (all "A"). What keeps the score below 9 is
three outcomes only a run can show, each a stop-and-report rather than a loosened bound:
- whether P-RFO from Liu's M06-2X TS1a_n geometry and from M1's guess converges on GFN2 and UMA
  to a TS that keeps the reference connectivity (GFN2 overbinds this DA by ~18 kcal/mol on the
  product; its TS may move);
- where UMA's ΔG‡ lands against the literature (never measured on this host; the assessment
  measured GFN2 only). TJ A4 "A" puts this measurement **before the build** (resolve);
- whether the four SI transcriptions (TS3a, TS4a, cyclobutenone, TS N4) pass the formula and
  connectivity checks on the first parse (two-column interleave in Liu 2013, sign loss in Paton 2011).

**Clarifying questions:** none open with TJ. Every point marked "Architect's choice" is the
architect's reading of the code and of TJ's answers, and the red team should attack it as such.

## 3. Scope

### In scope

1. **Starter slice.** Unpack `PRDs/Eta-RxnCat-v0.5.0.zip` (sha256 `ecfd9aa3…eda6`, 34 files)
   into `docs/prd/v0.5.0/` byte-identical (ADR-0007), with `.ruff.toml` `exclude = ["*"]` so the
   lint hook skips it. Write `docs/prd/v0.5.0/DISCREPANCIES.md` (DV rows: starter vs this
   mission; see §5 "Starter discrepancies"). Set **PD-009** in
   `docs/prd/PLAN_DISCREPANCIES.md` to `decided` with TJ's A1/A2 answers; no other PD hash changes.
2. **Core contracts** (`eta_rxncat.core`): a TS optimisation result (or a widened
   `OptimizationResult`), `OptimizerIdentity.name` widened from `Literal["geometric"]` (v0.3.0
   R36 recorded this widening for v0.5.0), and a `TSValidation` record. Pure pydantic, no numpy.
3. **`optimize` TS search**: the P-RFO saddle optimizer behind a TS method on the optimizer
   interface (§5 Contracts), keyed options, named errors. Cartesian, clean-room (TJ A1 "A").
4. **Mode analysis and validator**: imaginary-mode count, cutoff, mass-weighted active-core
   kinetic-energy fraction, verdict with reasons. Reuses `thermo.modes.normal_modes`.
5. **TS frequency + thermo path and the barrier** in the orchestrator: a TS runner that optimises,
   computes the final exact Hessian, validates, runs thermo with exactly one imaginary excluded,
   caches every stage (store keys include the TS optimizer identity and options), caches
   failures with `failed_reason`; ΔG‡ at 1 M and 1 atm from the species runner's reactant
   ensembles.
6. **Tier 3 fixtures and E2E**, all four cases (TJ A3 "A"): provisional YAMLs under
   `tests/e2e/data/e2e5/`, the XYZs with provenance in `SOURCES.md`, tier-D checks, xtb and UMA
   E2E runs with timeouts, candidates committed for TJ's Phase 3.
7. **Acceptance record**, then the **Phase 3 gate** (TJ), then the **verdict and the 0.5.0 bump**,
   following v0.4.0's slice 07/08 pattern (verdict gates on the default suite, the commands and
   the skips; R27).
8. Docs: README Features/Roadmap derived from the acceptance record. CHANGELOG is the scribe's.

### Out of scope (each one is a build that would otherwise grow sideways)

- **TS conformer search.** One TS per case, from one start geometry. TS conformer ensembles are
  not in the plan before v0.6.0's selectivity work (and possibly later); the reactants alone get
  ensembles.
- **IRC** (intrinsic reaction coordinate) following. Not in the plan. TS identity is checked by
  the mode filter plus perceived connectivity against the reference TS, not by IRC.
- **Multi-level seeding** (e.g. an xTB Hessian seeding a DFT TS search) and `MLIP/xTB -> DFT`
  refinement: v0.8.0 (plan PR #15). In v0.5.0 the seed Hessian comes from the same engine that
  runs the search. **Architect's choice, for the red team to attack**: the plan's "seeded with
  MLIP/xTB Hessian" is satisfied because both v0.5.0 recipes *are* MLIP/xTB.
- **DFT TS searches** (PySCF) in acceptance. The optimizer must work with any `Engine`, and a
  tier-D test may use PySCF on a tiny system if cheap; no DFT Tier 3 run.
- **The covalent topology audit as a library feature** (`orchestrator.topology_audit`): v0.9.0
  (plan PR #16). v0.5.0 perceives bonds in the fixture gate only, as v0.4.0 did (`mapping.report`).
  The zip's "covalent-graph topology guard" in PR #10 is a DV row, not scope.
- **`orchestrator.run_from_yaml`, `ReactionGraph` execution, YAML graph loading**: v0.8.0. TJ's
  test files as written (`res.nodes[...]`, `res.edges[...]`) stay unrunnable; v0.5.0's E2E calls
  the runners directly, and the YAMLs are provisional (Q-E3).
- **Selectivity** (ΔΔG‡, endo vs exo, % ee, priority pruning; Tier 4): v0.6.0.
- **Enumeration / multi-site grafting in one call**: v0.7.0. The tetrazine dual −CF₃ case (in
  scope, TJ A3 "A") is two single grafts (v0.4.0 settled).
- **TRIC internal coordinates** (TJ A1 "A": Cartesian). geomeTRIC's TS mode in the product path (TJ A1 "A": acceptance cross-check only).
- **Soft-mode recovery ladder** beyond trust-radius reduction and an exact-Hessian refresh on a
  bad step (the plan's architecture line names "fallback to robust damped/Cartesian/Lanczos
  optimizer"; not in PR #10's text). **Architect's choice**: v0.5.0 implements trust-radius tightening
  + exact Hessian refresh on rejection, and stops with a named error after a bounded number of
  rejections; the Lanczos/damped fallback is a later sub-point release if a run shows the need.
- Promoting anything into `tests/fixtures/` (TJ only); editing `PRDs/` or the plan.
- The Tier 5 / Cheong & Houk geometries; Tier 4's `P1b_x` and `TS1b_x`.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a developer, I want the v0.5.0 starter unpacked byte-identical with a discrepancy register, so the reference is kept without steering the build. | `docs/prd/v0.5.0/` holds the 34 files with sha256s equal to the zip's; `DISCREPANCIES.md` lists every DV row of §5; PD-009 `decided` with TJ's A1/A2 text; other PD hashes unchanged. | P0 |
| US-002 | As a library user, I want to give a TS guess, an engine and options and get back a converged first-order saddle point, so I can compute barriers. | The TS method returns a result with the final geometry, energy, final exact Hessian, step count, convergence flags and the followed mode's overlap history; on G1's model surfaces it converges and ends with one negative eigenvalue; bad input raises `OptimizerInputError` before any engine call. | P0 |
| US-003 | As a library user, I want the search seeded with the engine's exact Hessian and refreshed with exact Hessians on a fixed cadence, so curvature errors do not accumulate. | The seed is an exact Hessian at step 0; refreshes happen every `hessian_refresh_steps` steps (keyed option, default from TJ's T3 YAML: **5**) and on every rejected step; Bofill updates in between; the engine-call count by kind is recorded. | P0 |
| US-004 | As a library user, I want the optimizer to follow the reaction mode, not whatever mode is lowest, so it does not walk to a different saddle. | Mode following by maximum overlap with the previous step's followed mode; the initial mode is the lowest-eigenvalue mode by default, or the mode of largest active-core fraction when the state has `active_atom_indices` (**recommendation**); a test starts where the reaction mode is not the lowest and converges to the right saddle. | P0 |
| US-005 | As a reviewer, I want every TS checked for one imaginary mode localised on the active core, so a wrong saddle cannot pass as a TS. | Validator verdict: count of modes below the imaginary tolerance == 1; that mode below the cutoff; its mass-weighted KE fraction on `active_atom_indices` ≥ threshold (TJ A2 "A": count below −20 cm⁻¹ == 1, that mode < −50 cm⁻¹, fraction ≥ 0.60, all keyed); verdict carries `imaginary_frequency_cm1`, `active_core_ke_fraction`, `n_imaginary`, `reasons`. | P0 |
| US-006 | As a library user, I want TS thermochemistry with the one validated imaginary mode excluded, so G(TS) is the standard transition-state free energy. | TS thermo raises unless the validator passed; the imaginary mode is excluded from ZPE, E_vib, S; soft modes handled as in v0.3.0; `ThermoResult` records the excluded mode. | P0 |
| US-007 | As a chemist, I want ΔG‡ from a TS and its reactants at 1 M and at 1 atm, so I can compare with the literature at its standard state. | `dG_dagger_1M_kcal_mol` and `dG_dagger_1atm_kcal_mol`, using the reactants' ensemble G (v0.3.0 `reaction_free_energy` convention) and the TS's single-record G; atom and charge conservation checked between the reactant set and the TS. | P0 |
| US-008 | As an operator, I want every TS stage cached and resumable, with failures cached and readable, so reruns do not repeat P-RFO. | Store keys include the TS optimizer identity, resolved options and the start geometry; a second run is 100% cache hits; a failed search is cached `COMPLETED` with `failed_reason` and every reader checks it. | P1 |
| US-009 | As TJ, I want the unmapped DA barrier (Liu TS1a_n, Cp + cyclopropene) computed on GFN2 and UMA, so the TS path is proved from a literature geometry. | Per recipe: validated TS; perceived TS connectivity == TS1a_n's; ΔG‡ recorded (GFN2) / in window (UMA, **A4**); candidates committed. | P0 |
| US-010 | As TJ, I want the TS-mapped barrier (M1 graft → TS1b_n) computed on GFN2 and UMA, so the plan's "activation barrier with mapped substituent" is proved. | Starts from v0.4.0's pre-relaxed M1 product per recipe; validated TS; connectivity == TS1b_n's under the stated-rule map; forming-core RMSD to TS1b_n reported; ΔG‡ recorded (GFN2) / gated in TJ's [20, 34] (UMA, A4 "A"); candidates committed. | P0 |
| US-011 | As TJ, I want the tetrazine dual −CF₃ mapped barrier (TS3a → TS4a) and the cyclobutenone unmapped barrier (Paton N4), so Tier 3 is complete as I specified it. | In v0.5.0 (TJ A3 "A"). TS3a, TS4a, cyclobutenone and TS N4 transcribed from the attached SIs, each passing formula + RDKit connectivity checks (sign-aware parse for Paton; column-separated parse for Liu), with `SOURCES.md` provenance; TJ confirms at Phase 3. Dual graft = two sequential single grafts (two `GraftSpec`s, the second on the first's product). Per recipe: validated TS, connectivity == reference TS, ΔG‡ recorded (GFN2) / in window (UMA): TS4a [0.7, 14.7], N4 [15.6, 29.6]; the TS3a start (unmapped TS3a search) [10.0, 24.0]. | P0 |
| US-013 | As a reviewer, I want each acceptance TS cross-checked against geomeTRIC's own TS search run as a black box, so a home-written P-RFO that converges to the wrong saddle is caught. | Per case and recipe, acceptance runs `geometric-optimize --transition yes` (or its documented Python entry with the transition option) from the same start on the same engine, in an acceptance env; the two converged TSs are compared (energy difference, heavy-atom RMSD after Horn superposition, imaginary frequency, perceived connectivity) and recorded. **Architect's choice**: the comparison is *reported* in v0.5.0 and gates only on connectivity equality; numeric agreement bounds are measured first and set by resolve/TJ. No seat reads geomeTRIC source; the cross-check never feeds the product path or the cache. | P1 |
| US-012 | As TJ, I want an acceptance record and a verdict that gates on the real outcomes, so v0.5.0 cannot pass by skipping. | Record lists commands, exit codes, test outcomes, skips; verdict fails on any skip in the default suite or in acceptance (`ETA_RXNCAT_ACCEPTANCE=1`); runs after TJ's Phase 3 promotion. | P0 |

## 5. Technical Specifications

### Architecture and trade-offs

- **Where it lives.** P-RFO goes behind the `Optimizer` interface in `eta_rxncat.optimize`, as
  v0.3.0's mission foresaw ("v0.5.0 (P-RFO behind the same `Optimizer` interface; widens …)").
  `Optimizer.minimize` stays the minimisation contract; the TS search is a separate abstract
  method (or a separate ABC; resolve decides) so a minimiser can never be called as a TS search by
  accident. numpy is allowed in the P-RFO module (as in `mapping` and `thermo`); `optimize/base.py`
  stays pure Python.
- **Coordinates (TJ A1 "A"): Cartesian** coordinates with translations and rotations
  projected out (reusing the Eckart construction of `thermo.modes`), because the v0.5.0 systems are
  18–21 atoms (TS1a_n 18, TS1b_n 21, TS3a/TS4a 21, N4 20), the Hessian is exact and refreshed
  every 5 steps, and TRIC is a large clean-room build in its own right. The plan's architecture
  line says "clean-room TRIC P-RFO" and PR #10 says "P-RFO": PD-009, decided by TJ A1 "A"
  (Cartesian in v0.5.0; TRIC not scheduled).
- **Algorithm (published sources only; TJ A1 "A").** Partitioned RFO
  (Banerjee, Adams, Simons & Shepard, *J. Phys. Chem.* 1985, 89, 52; Baker, *J. Comput. Chem.*
  1986, 7, 385): maximise along the followed mode with its own RFO shift, minimise in the
  complement with the other; Bofill Hessian update (Bofill, *J. Comput. Chem.* 1994, 15, 1);
  trust radius with step acceptance on the predicted/actual energy-change ratio; mode following by
  overlap. The starter's `_prfo_step` (always maximises along the lowest mode; drops eigenvalues by
  magnitude `|λ| > 1e-6` instead of projecting rigid motions; fixed 25-iteration Newton for the
  shift) is a DV row and is not the reference.
- **Convergence criteria. Architect's choice (red team: attack):** all of max |g| ≤ 4.5e-4 Eh/Bohr,
  RMS g ≤ 3.0e-4, max step ≤ 1.8e-3 Bohr, RMS step ≤ 1.2e-3 Bohr (the common "normal" set), on
  the rigid-motion-projected gradient; `max_steps` default 100; every number a keyed option. The
  starter's single RMS-gradient test (3e-4) is a DV row.
- **Active-core fraction.** For a normal mode with mass-weighted eigenvector *q* (unit length),
  `active_core_ke_fraction = Σ_{a∈active} Σ_xyz q_{a,xyz}² `. Equivalently from Cartesian
  displacements *d*: `Σ_{a∈active} m_a|d_a|² / Σ_a m_a|d_a|²`. `thermo.modes.normal_modes`
  returns Cartesian displacements normalised to unit length, so the validator re-weights by mass
  (documented, tested against an independent computation). Masses from `thermo.masses`.
- **Imaginary-mode count and thermo consistency (TJ A2 "A"):** count imaginary modes
  with thermo's existing `imag_tol_cm1` (20 cm⁻¹), so the TS gate and the thermo exclusion agree:
  if a second mode sat at −30 cm⁻¹, thermo would silently drop it from ZPE/S while a count at
  −50 would call the TS valid. The reaction mode must then also be below the cutoff (−50 cm⁻¹,
  TJ's T3 YAML `imag_freq_max_cm1: -50.0`).
- **Barrier.** ΔG‡ reuses `reaction_free_energy`'s standard-state arithmetic with the TS as a
  one-record ensemble on the product side (Δn = 1 − n_reactants; 2 → 1 shifts −1.89 kcal/mol from
  1 atm to 1 M). Literature references are converted to 1 M for comparison (assessment §e). The
  conservation check needs a formula/charge comparison that does not require a TS SMILES (a TS
  has no Lewis structure); resolve chooses formula-from-symbols.
- **Mapped start.** The TS1b_n start is v0.4.0's pre-relaxed M1 product **per recipe** (xtb
  product for the xtb search, UMA product for UMA). Its atom order is the graft's (template keep,
  then appended fragment atoms), so `active_atom_indices` are the graft's re-indexed ones and the
  comparison with Liu's TS1b_n uses the stated-rule map (ADR-0031, HF-7 of v0.4.0).
- **Tetrazine case (TJ A3 "A").** TS3a (3,6-dimethyltetrazine 3 + cyclopropene 5; 21 atoms) is
  searched unmapped from Liu's geometry; TS4a (bis-CF₃ tetrazine 4 + 5; 21 atoms) is searched from
  a mapped guess built by **two sequential single grafts** on TS3a. **Architect's choice**: each
  graft keeps the methyl carbon, deletes its three H, and takes its three F from tetrazine 4 as the
  fragment (pairs: ring atoms + the substituent carbon, ≥ 3 non-collinear pairs; the other CF₃ and
  ring atoms in `fragment_delete`), followed by v0.4.0's core-frozen pre-relaxation; resolve fixes
  the lists from the transcribed geometry. Liu's TS4a is the reference for connectivity and the
  reported forming-core RMSD. **Architect's choice**: the "lowering" ΔG‡(TS4a) < ΔG‡(TS3a) is an
  ordering check gated on UMA and reported on GFN2 (Q-E5 C keeps only orderings GFN2 is *shown* to
  reproduce gated on both; this one has not been measured).
- **Cyclobutenone case (TJ A3 "A").** Paton 2011 N4 (Cp 1 + cyclobutenone; 20 atoms), unmapped,
  from Paton's TS geometry. References use Paton's **G** (its "E(M06-2X)" column is the thermally
  corrected energy, not electronic; assessment addendum). Active atoms: the 6-atom pericyclic core
  perceived from the forming bonds, set in the YAML by the transcriber and confirmed by TJ.
- **Unmapped start.** Liu's M06-2X TS1a_n geometry directly, with `active_atom_indices`
  `[0, 1, 2, 3, 4, 5]` (TJ's YAML; assessment §d confirms the 6-atom pericyclic core).
- **Engines.** xtb 6.8.0 GFN2 subprocess (ADR-0021; `ETA_RXNCAT_XTB` must be set on every xtb
  command or the E2E silently skips — exit 0) and UMA `uma-s-1p2p1` via the fairchem bridge
  (ADR-0020, `.venv-accept-uma`). GFN2 numbers are reported only; UMA numbers are gated (Q-E5 C).
  If UMA proves insufficient, that is a finding raised to TJ ("MACE, UMA, or OMol25 … should
  become standard"), never a loosened window.

### Blast radius (delta mode)

`spec/compiled/architecture.yml` has 11 nodes, all `clean`, so this is **delta mode**.
`python3 .agents/scripts/hyper_ledger.py impact --nodes eta_rxncat_core,eta_rxncat_mapping,eta_rxncat_optimize,eta_rxncat_species_runner,eta_rxncat_thermo`
→ blast radius `eta_rxncat_cli, eta_rxncat_conformers, eta_rxncat_core, eta_rxncat_engines,
eta_rxncat_mapping, eta_rxncat_optimize, eta_rxncat_species_runner, eta_rxncat_store,
eta_rxncat_thermo`. The code-graph search returned `stale_index` (codebase-memory-mcp); slice 1's
builder runs `python3 .agents/scripts/hyper_codegraph.py index` (must print `index: ok`).

| Node | Expected change |
|---|---|
| `eta_rxncat_optimize` | **primary**: P-RFO TS search, keyed options, errors |
| `eta_rxncat_core` | `OptimizerIdentity.name` widened; TS result and `TSValidation` contracts |
| `eta_rxncat_thermo` | mode analysis helper (active-core fraction) and TS thermo entry point, or both live in `optimize`/`orchestrator` (resolve decides; keep `thermo`'s minimum path unchanged) |
| `eta_rxncat_species_runner` (`orchestrator/**`, `tests/e2e/**`) | TS runner, barrier, T3 E2E, acceptance record |
| `eta_rxncat_mapping` | **read only** (M1 product as the mapped start); no change expected |
| `eta_rxncat_scaffold` | `docs/prd/v0.5.0/**`, `PLAN_DISCREPANCIES.md` PD-009, README, version bump |
| `eta_rxncat_store` | none expected (keys are built by the runner; schema unchanged) |
| `eta_rxncat_engines` | none expected (every engine already returns a Hessian) |

### Starter discrepancies (DV rows for `docs/prd/v0.5.0/DISCREPANCIES.md`)

Read from the scratch copy; the starter is reference only (Q2 "B").
- **PD-009** (plan vs zip): plan "P-RFO … >=50-60%"; zip "TRIC P-RFO … soft-mode Hessian-refresh /
  damped fallback recovery … >=60% … covalent-graph topology guard". Decided by A1/A2.
- `optimize/ts_optimizer.py` imports `MolecularState`/`VibrationalMode`/`PotentialEngine`/
  `compute_frequencies_from_hessian`/`_ATOMIC_MASSES_AMU` from modules eta does not have, and
  `MolecularState.coords_array()`/`.coordinates` that eta's model does not expose that way.
- `_prfo_step`: always maximises along the lowest eigenvector (no mode following); filters
  eigenvalues by `|λ| > 1e-6` instead of projecting rigid motions; fixed 25-step Newton for the
  minimisation shift with no convergence check; `1e-8` added to a denominator.
- `optimize_transition_state`: single RMS-gradient convergence test; no step acceptance or trust
  update; energy and final Hessian returned without validation; no failure path.
- `validate_transition_state_modes`: counts only modes below −40 cm⁻¹ (TJ's YAML: −50); default
  active fraction 0.50 (TJ's YAML and zip text: 0.60); skips the fraction check when it is `None`.
- Unmasked default mass `12.0` for unknown elements (eta's `thermo.masses` raises instead).
- `tests/unit/test_v050_ts_prfo.py`: diagonal model Hessian, so the lowest mode is the reaction
  mode by construction; mode following is never exercised.

### Execution checklist (proposed slice order; resolve owns the final cut)

0. **Before the build (resolve; TJ A4 "A")**: UMA single points at the literature geometries of
   the five TSs and their reactants; ΔE‡ per case reported against each window; any case headed
   outside goes back to TJ before slices are cut. Heavy-run gate applies.
1. Starter + PD-009 + DISCREPANCIES (US-001).
2. Core contracts (US-002 result, US-005 validation record, identity widening).
3. P-RFO step, Bofill update, trust radius, mode following on model surfaces (US-002–004; tier D).
4. Mode analysis + validator (US-005; tier D).
5. TS runner: optimise → final exact Hessian → validate → TS thermo → cache, failures cached (US-006, US-008).
6. Barrier (US-007).
7. Tier 3 inputs: SI transcription of TS3a, TS4a, cyclobutenone and TS N4 (formula +
   connectivity, `SOURCES.md`), the four provisional YAMLs (US-011).
8. Tier 3 E2E per case per recipe, geomeTRIC cross-check, candidates committed (US-009–011, US-013).
9. Acceptance record (US-012), Phase 3 gate (TJ), verdict + 0.5.0 bump.

### Contracts (sketch; resolve fixes names)

```python
class TransitionStateOptimizer(abc.ABC):            # or a method on Optimizer
    OPTIONS: ClassVar[Mapping[str, OptionSpec]]     # keyed: hessian_refresh_steps=5,
                                                    # trust_radius_bohr, max_steps=100,
                                                    # convergence thresholds, follow_mode
    @property
    def identity(self) -> OptimizerIdentity: ...    # name widened, e.g. "prfo"
    def find_saddle(self, state: MolecularState, engine: Engine, *,
                    options: Mapping[str, ScalarValue] | None = None) -> TSOptimizationResult: ...

class TSValidation(CoreModel):                       # unit-suffixed, no record-ordered lists
    n_imaginary: StrictInt
    imaginary_frequency_cm1: float | None
    active_core_ke_fraction: float | None
    imag_tol_cm1: float; cutoff_cm1: float; min_active_core_ke_fraction: float
    passed_bool: bool
    reasons: list[str]                               # sorted, fixed vocabulary
```

Errors: `OptimizerInputError` (bad input, before any engine call), `OptimizationFailedError`
(step budget exhausted, too many rejected steps, lost mode), new `TSValidationError` or a
`passed_bool=False` record that every reader checks (resolve decides; the v0.3.0 lesson is
"failures are cached with `failed_reason` and readers check it").

### Lessons from v0.3.0/v0.4.0 designed in (each cost a replan)

- Unit-suffixed numeric derived keys (`_kcal_mol`, `_hartree`, `_angstrom`, `_cm1`, `_bohr`).
- No energy- or record-ordered lists in compared outputs (modes are keyed, not listed by index in
  compared payloads; reasons are sorted).
- Re-dedup after any geometry-changing step: applies to the reactant ensembles (v0.3.0 path
  unchanged); a single TS needs none.
- Tests record their real outcome; the verdict gates on the default suite, commands and skips (R27).
- The candidate rule includes `git show` (no seat reads `tests/candidate_outputs/` by any route).
- Failures are cached with `failed_reason`; readers check it.
- Tolerances are measured on this host before they are written (v0.4.0 R26: a guessed 1e-8 Å
  failed). **Every regression tolerance in the T3 E2E is measured by resolve or slice 1 before
  the SPEC fixes it.**
- `ETA_RXNCAT_XTB` is set on every xtb command, or the test skips with exit 0.
- Every E2E has a timeout (the frozen-atom + dihedral hang had none).
- Heavy runs: check `free -g` and other rigs' processes; one recipe at a time; GPU/E2E wait for a
  clear host; record the check in the proof.

### Dependencies

- No new runtime dependency (numpy is already a base dependency). No new extra.
- geomeTRIC 1.1.1 (opt-geometric extra, BSD 3-clause Non-AI, ADR-0011): acceptance cross-check
  only (TJ A1 "A"), run as a black box in `.venv-accept-opt`/`.venv-accept-uma`; never imported by
  the TS product path, never read. The installed 1.1.1 CLI offers `--transition yes`
  (checked: `.venv-accept-opt/bin/geometric-optimize --help`); its source was not read.
- xtb 6.8.0 binary (ADR-0021), UMA `uma-s-1p2p1` weights (ADR-0017/0020) — already provisioned.

## 6. Negative Constraints

- **DO NOT** import `ase`, `sella`, in-process `tblite`, `psi4`, or any copyleft package in
  `src/eta_rxncat/`; P-RFO is MIT code in eta.
- **DO NOT** open, clone, fetch or search Eta_Scripts or nMAP (GitHub or `<home>/PROJECTS/cleanroom-nmap`),
  or message the cleanroom-nmap seats. **DO NOT** read the source of any TS optimizer
  (geomeTRIC's TS/step code, Sella, pysisyphus, the starter beyond its role as a DV reference)
  while writing P-RFO (TJ A1 "A"). Running geomeTRIC's TS mode as a black box in acceptance is
  allowed; opening its source is not.
- **DO NOT** execute TJ's bundle builder in the repo; extract its data with `ast.literal_eval`.
- **DO NOT** commit the SI PDFs; cite them by DOI.
- **DO NOT** write to `tests/fixtures/` or promote a candidate; **DO NOT** read
  `tests/candidate_outputs/` or `spec/archive/`, including through `git show`.
- **DO NOT** gate GFN2 numbers against literature windows (Q-E5 C); **DO NOT** loosen a UMA window
  to make a run pass — a miss is a finding with its output.
- **DO NOT** compare literature 1 atm free energies with eta's 1 M values without the Δn·RT ln(24.46)
  conversion.
- **DO NOT** start P-RFO's mode choice from "lowest eigenvalue" alone when `active_atom_indices`
  is set (architect's choice, US-004).
- **DO NOT** treat a TS with a second imaginary mode below `imag_tol_cm1` as valid.
- **DO NOT** add a dihedral constraint to any constrained relaxation (ADR-0032).
- **DO NOT** edit `PRDs/`, `spec/compiled/architecture.yml` by hand, or install/upgrade HACF.
- **DO NOT** run GPU/E2E work while another rig's heavy run is active.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| A home-written P-RFO has a subtle sign/shift bug that still converges on model surfaces | Medium | High | Model surfaces with non-diagonal, rotated Hessians and a non-lowest reaction mode; validator independent of the optimizer; black-box cross-check against geomeTRIC's `--transition` TS on every acceptance case (TJ A1 "A", US-013). |
| GFN2 overbinding (~18 kcal/mol on P1a_n) moves the TS so it loses the reference connectivity | Medium | Medium | GFN2 is report-only; the connectivity check is recorded per recipe; a miss is a finding, not a gate failure for GFN2. |
| UMA ΔG‡ outside TJ's window | Unknown (unmeasured) | High | Measure UMA ΔE‡ at Liu's geometries before windows are fixed (lesson: measure tolerances first); a miss → finding to TJ (Q-E5 "should become standard"). |
| P-RFO converges to a different saddle (e.g. a rotor) on the mapped guess | Medium | High | Active-core mode following + validator + connectivity check. |
| Standard-state mix-up | Low | Medium | Both 1 M and 1 atm recorded; references converted; unit-suffixed keys. |
| Transcription error in SI geometries (two-column interleave in Liu 2013; sign loss in Paton 2011) | Medium if A3 includes them | High | Formula + RDKit connectivity check per file; sign-aware parse; TJ confirms at Phase 3; sha256 in `SOURCES.md`. |
| Paton 2011 "E" column is thermally corrected, not electronic | Known | Medium | Use Paton's G/H only as references (assessment addendum). |
| Shared host: swap full, other rigs' heavy runs | High | Medium | Heavy-run gate before each GPU/E2E; one recipe at a time; timeouts. |
| `hyper_spec`/`hyper_migrate` warn "outside the pinned contract" on rig 0.7.21 | Certain | Low | Expected, not a finding; noted in proofs. |

## 8. Success Metrics

- Default suite (`uv run pytest`), ruff, format, mypy and the base licence gate exit 0, with **no
  skips** in the gated set (R27).
- Tier-D P-RFO tests: convergence to the known saddle on every model surface, one negative
  eigenvalue, mode-following test passes.
- Validator: independent active-core fraction agrees within 1e-12.
- Per in-scope T3 case and recipe: validated TS (one imaginary < cutoff, active-core fraction ≥
  threshold), connectivity equal to the reference TS, ΔG‡ at 1 M and 1 atm recorded; UMA ΔG‡ in
  its window (A4); GFN2 reported.
- Second run of each E2E: 100% cache hits.
- TJ promotes the candidates at Phase 3; the verdict run passes on the promoted fixtures.

## Interview record

All four answered by TJ at 03:03Z, 2026-11-24, relayed verbatim by `<seat>`
(handoff row `<queue-item>`). Each took the recommended option (A).

| # | Question | Recommended (and chosen) option | Row |
|---|---|---|---|
| A1 | How is the TS search built? | Own clean-room P-RFO in Cartesian coordinates from the published papers only, MIT, numpy, base install; geomeTRIC's `--transition` used only as a black-box acceptance cross-check | `<queue-item>` |
| A2 | Filter numbers | 1 mode below 20 cm⁻¹ (thermo's `imag_tol`), that mode < −50 cm⁻¹, active-core KE fraction ≥ 0.60, all keyed | `<queue-item>` |
| A3 | Which T3 cases | all four; the team transcribes TS3a, TS4a, cyclobutenone, N4 from the attached SIs with formula + connectivity checks; TJ confirms at Phase 3 | `<queue-item>` |
| A4 | ΔG‡ windows | TJ's [20, 34] for the mapped DA; the others literature (1 M) ± 7 kcal/mol; UMA measured at Liu geometries first | `<queue-item>` |
