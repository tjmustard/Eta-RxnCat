<div align="center">
    <img src="./media/icons/web/icon-256.webp" alt="Eta-RxnCat logo" width="200" height="200"/>
    <h1>Eta-RxnCat</h1>
    <h3><em>Priority-gated reaction-graph workflows for homogeneous catalysis, built on a permissively licensed core.</em></h3>
</div>

<p align="center"><img src="./media/banner/flagship/banner-flagship-1024x572.webp" alt="Eta-RxnCat banner" width="100%"/></p>

<p align="center">
    <strong>Eta-RxnCat is a computational-chemistry library for mapping organometallic and organocatalytic reaction mechanisms. A reaction is written once as a graph of states and transition states, every molecule carries an explicit charge and spin multiplicity, and each computational stage is cached on its own so a run can resume and extend. It covers the path from a reaction graph to a selectivity answer:</strong>
</p>

- energy engines from force fields to DFT and machine-learned potentials (v0.2.0);
- conformer search, optimisation, thermochemistry and Boltzmann ensembles (v0.3.0);
- a conserved-core mapper that grafts a fragment onto a known transition state (v0.4.0);
- transition-state search with frequency validation (v0.5.0);
- transition-state ensembles and selectivity between competing pathways (v0.6.0);
- library enumeration with ranked template fallback and an offline HTML review page (v0.7.0);
- a quality point release: integration tests at the module seams and known-issue fixes (v0.7.1);
- a catalytic-cycle orchestrator that runs a whole reaction graph from one run plan, with crash recovery, the energetic span model, an out-of-process optimizer and a network view on the review page (v0.8.0);
- a covalent topology audit, deterministic summary reports, topology and conformer views, and a five-tier end-to-end harness (v0.9.0);
- openconf as the default conformer search, frozen atoms, metal-complex species and an opt-in CREST transition-state sampler (v0.10.0);
- a case-study harness with a literature-value policy, and its first case, a chiral phosphoric acid-catalysed 2-aza-Cope rearrangement (v0.10.1);
- a second case study, an N-heterocyclic-carbene-catalysed Michael addition (v0.10.2);
- a first metal case study, the [2+2] step of a ruthenium-catalysed olefin metathesis, with one conformer per structure (v0.10.3);
- a structure-identity gate, CREST conformer ensembles with their provenance, and an exact graph-consistent conformer-equivalence test, with the three cases measured again beside their one-conformer values (v0.10.4);
- charged closed-shell species end to end, a signed bond-motion check for transition states that form and break bonds, proven on a gas-phase S_N2 benchmark, and the conformer-dedup follow-ups of v0.10.4 (v0.10.5);
- an iridium case study of the step that sets the hand in an asymmetric hydrogenation, four transition states from seeds only, with a fixed TS face check and a dedup pre-filter that skips pairs and stays a proof (v0.10.6);
- structures of eta's own for the Diels–Alder and proline test cases of two papers, with the chiral phosphoric acid case reading its structures from the user's copy of the paper's supporting information, and two rules for the transition-state ensemble's noise: a deterministic pick between near-equal members and a noise band in the DFT accept test (v0.10.7).

<p align="center">
    <a href="https://github.com/tjmustard/Eta-RxnCat/releases/latest"><img src="https://img.shields.io/badge/release-v0.10.7-blue" alt="Latest Release"/></a>
    <a href="https://github.com/tjmustard/Eta-RxnCat/actions/workflows/ci.yml"><img src="https://github.com/tjmustard/Eta-RxnCat/actions/workflows/ci.yml/badge.svg" alt="CI"/></a>
    <a href="https://github.com/tjmustard/Eta-RxnCat/stargazers"><img src="https://img.shields.io/github/stars/tjmustard/Eta-RxnCat?style=social" alt="GitHub stars"/></a>
    <a href="https://github.com/tjmustard/Eta-RxnCat/blob/main/LICENSE"><img src="https://img.shields.io/github/license/tjmustard/Eta-RxnCat" alt="License"/></a>
</p>

---

## Table of Contents

- [🔬 What is Eta-RxnCat?](#-what-is-eta-rxncat)
- [✨ Features](#-features)
- [⚡ Installation](#-installation)
- [🚀 Usage](#-usage)
- [🧪 Development](#-development)
- [🧭 Roadmap](#-roadmap)
- [🙏 Acknowledgements](#-acknowledgements)
- [📄 License](#-license)

## 🔬 What is Eta-RxnCat?

Eta-RxnCat describes a catalytic mechanism as a **reaction graph**. Nodes are reactants,
intermediates, transition states, products and off-cycle sinks. Each node holds one or more ranked
template geometries, and edges are the elementary steps between nodes (catalytic cycles are
allowed). Nodes carry a priority tier, so the most informative steps, such as a
selectivity-determining transition state, can be computed first and used to prune the rest.

The long-term goal, set out in the living master plan, is a workflow that combines force fields,
subprocess-isolated tight binding, machine-learned potentials and DFT (PySCF / GPU4PySCF) under
that priority-gated graph. `v0.1.0` built the foundation; `v0.2.0` added the engines that compute
energies, forces and Hessians on it; `v0.3.0` turns one species into a Boltzmann ensemble of
optimised conformers with free energies, and combines species into reaction free energies;
`v0.4.0` maps a fragment onto the conserved core of a known transition state to build a guess
for a new one; `v0.5.0` optimises that guess to a validated transition state and computes its
activation free energy; `v0.6.0` sums transition-state conformers into selectivities between
competing pathways and prunes the losing branch; `v0.7.0` enumerates library combinations onto
those transition states, falls back through ranked templates and writes a run's review bundle;
`v0.8.0` runs a whole reaction graph from one run plan, tier by tier, resumes it from its store,
analyses a catalytic cycle with the energetic span model and draws its network on the review page;
`v0.9.0` audits the covalent bonds of every optimised structure, writes sortable summary reports and
runs all five fixture tiers through one harness; `v0.10.0` searches conformers with openconf,
freezes the atoms that must not move, plans metal complexes and can sample transition states with
CREST; `v0.10.1` checks and compares a published case study with the `eta-rxncat case` commands;
`v0.10.2` runs a second case, an N-heterocyclic-carbene-catalysed Michael addition; `v0.10.3` runs a
first metal case, a ruthenium [2+2] cycloaddition, from one conformer per structure; `v0.10.6` runs
a cationic iridium case, four migratory-insertion transition states from seeds only.
Everything beyond it is listed under
[Roadmap](#-roadmap) and is not built yet.

## ✨ Features

### Foundation (v0.1.0)

- **Strict core data contracts** (`eta_rxncat.core`). Pydantic v2 models reject unknown keys and
  are immutable. Charge, spin multiplicity, counts, ranks and atom indices are strict integers
  (`True`, `"1"` and `1.0` are rejected). Every `MolecularState` must have a canonical element
  symbol per atom (Z 1–118), finite N×3 coordinates, and a charge and multiplicity its electron
  count allows.
- **Reaction-graph loader and validator.** `load_reaction_graph` reads YAML or JSON and rejects
  duplicate keys. Every failure is one `GraphValidationError` that names the offending file, key,
  node, template, edge or rule. The graph checks cover unique ids, known edge endpoints, no
  self-loops or duplicate edges, defined pruning-rule references, atom-mapping invariants, and
  equal charge and element composition across a node's templates.
- **Stage cache key and artifact store** (`eta_rxncat.store`). Each stage gets a versioned,
  canonical SHA-256 key built from the geometry (5-decimal grid), the stage settings and the
  engine identity. A WAL-mode SQLite store never silently overwrites a completed artifact:
  `invalidate` is the only way to replace one.
- **Hardware probe and GPU smoke test** (`eta_rxncat.utils.hw_probe`). A typed report of
  PyTorch/CUDA, the GPU, GPU4PySCF and a 6.5 GiB VRAM budget, which never raises for a missing or
  broken package. The smoke test compares GPU4PySCF with CPU PySCF and a CUDA matmul with the CPU
  result, against fixed numeric tolerances. Without CUDA it reports `skipped`.
- **Command line**: `eta-rxncat validate` and `eta-rxncat hardware-check [--smoke]`, with a fixed
  exit-code table and one-line errors.
- **Optional extras** `gpu` (GPU4PySCF, CuPy, PyTorch), `mlip-mace` and `mlip-uma`, and a
  per-environment **licence gate** (`tools/licence_gate.py`).

### Engines (v0.2.0)

- **One engine contract** (`eta_rxncat.engines`). Every engine is built from a stage with
  `from_stage`. Its resolved stage holds every keyed option (given or default) plus
  `engine_impl`, and is what the stage cache key is built from. The device is never keyed.
  Results are a `PotentialResult`: energy (Eh), forces (Eh/Bohr) and an optional Hessian
  (Eh/Bohr², `analytic` or `finite_difference`), with the device, the reason for it, and the
  recovery steps taken. Units are CODATA 2018. Failures are typed (`EngineInputError`,
  `EngineUnavailableError`, `ScfConvergenceError`, `EngineRuntimeError`).
- **Charge and spin are honoured exactly, or refused.** An engine that cannot represent a state
  raises `EngineInputError` naming the engine, charge and multiplicity. It never silently
  computes something else.
- **Six engines**:
  - `rdkit_ff`: RDKit UFF and MMFF94, neutral singlets only;
  - `pyscf_gpu_cpu`: PySCF RKS/UKS/RHF/UHF (density-fitted by default) on the CPU, or GPU4PySCF on CUDA. It
    applies the def2 ECP rule, ddCOSMO and C-PCM/IEF-PCM solvation, an SCF escalation ladder and a
    mandatory internal stability analysis. The stability threshold is keyed and robust to
    threaded-CPU noise. On CUDA, a stage over the VRAM budget, or one that hits a listed
    out-of-memory error, runs on the CPU instead, with the reason recorded. A GPU KS analytic
    Hessian is used only for the classes the committed
    [support record](docs/prd/v0.2.0/evidence/pyscf-gpu-support.json) shows correct (a class is
    the SCF type, solvent model, ECP, grid level and, since v0.8.0, `cartesian_basis`, not the
    functional or basis set; the one Cartesian-d class, RKS with no solvent or ECP at grid level
    3, is recorded for M06-2X and B3LYP at 6-31G(d), see v0.8.0 below); elsewhere the Hessian is a
    finite difference of analytic gradients. Across the four test cases, GPU energies match CPU to ≤ 2e-7 Eh;
  - `xtb_subprocess`: GFN2-xTB 6.8.0 as a separate process (LGPL-3.0, never in-process), with a
    Hessian from finite differences of its gradients;
  - `mace`: MACE-MP-0 medium, neutral singlets only, with the model file pinned by SHA-256;
  - `uma_direct` and `esen_omol25`: fairchem's UMA (`uma-s-1p2p1`) and eSEN OMol25 models at high
    precision, with charge and spin passed through. They match fairchem's own predictor to
    ≤ 3e-8 Eh on the four test cases.
- **Known limits** are listed in the record's `known_limits`. One affects users: `import mace`
  sets `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` for the whole process, so keep the `mlip-mace` and
  `mlip-uma` environments separate (they are mutually exclusive extras anyway).
- GPU acceptance passed on 2026-11-23 on an NVIDIA GeForce RTX 5060 Ti (compute capability
  12.0, PyTorch 2.13.0+cu129), with GPU4PySCF and CPU PySCF agreeing to |ΔE| ≈ 1e-12 Eh in the smoke test and
  every engine accepted on this host (see
  [GPU_SMOKE_RESULT.json](docs/prd/v0.2.0/GPU_SMOKE_RESULT.json)).

### Conformers, optimisation and ensembles (v0.3.0)

- **Thermochemistry** (`eta_rxncat.thermo`). Ideal-gas quasi-RRHO (Grimme 2012) at a 1 M standard
  state, from a Cartesian Hessian: Eckart-projected normal modes (nothing dropped by magnitude;
  soft modes listed), a rotational symmetry number from the geometry and its graph automorphisms,
  RDKit masses for Z 1–118, and log-sum-exp Boltzmann weights with degeneracies. A ground state
  with an imaginary mode raises `NotAMinimumError`.
- **Optimizer interface** (`eta_rxncat.optimize`). `GeometricOptimizer` runs geomeTRIC 1.1.1
  through its lower-level API in a temporary directory, without touching the host's logging, and
  records a three-step recovery ladder (`tric`, `tric_tight_trust`, then `cartesian`, or `hdlc`
  under dihedral constraints). geomeTRIC is the optional `opt-geometric` extra, no longer a core
  dependency.
- **Conformers** (`eta_rxncat.conformers`). Two ETKDGv3 passes from a SMILES (the second without
  experimental torsion preferences, so the s-cis-side class of a diene is sampled), optional
  stereo-checked seed geometries, dedup by proper-rotation RMSD over graph automorphisms, an
  energy window and a per-conformer mirror degeneracy. Isotope labels are refused.
- **Single-species stage runner** (`eta_rxncat.orchestrator`). `run_species` runs conformer
  search, optimisation, frequencies (with at most one imaginary-mode push, then a re-dedup) and
  any extra single points, each stage cached in the v0.1.0 artifact store, so a rerun or an added
  solvation single point reuses every earlier stage. `reaction_free_energy` gives ΔE, ΔH,
  ΔG(1 atm) and ΔG(1 M); reports are deterministic JSON.
- The v0.3.0 acceptance record
  ([ACCEPTANCE_RESULT.json](docs/prd/v0.3.0/ACCEPTANCE_RESULT.json)) passed: conformer
  ensembles, quasi-RRHO 1 M thermochemistry and the cached single-species stage runner ran end to
  end on Human Fixtures 1 and 2 and TJ's Tiers 1 and 2, with both the xtb (GFN2) and UMA recipes,
  and every result matched the fixtures TJ promoted.
- With UMA, the n-butane gauche–anti ΔG and the Diels–Alder ΔG_r agree with TJ's
  ωB97M-V/def2-TZVPD//B3LYP/6-31G** reference values within the gated bounds; GFN2's deviations
  are reported, not gated.
- TJ confirmed the derived SMILES of the four Tier 1 and 2 species.
- UMA's Tier 2 ΔG_r(1 M) lies inside TJ's −42 to −20 kcal/mol window; GFN2's lies outside it and is
  reported, not gated.

### Conserved-core mapper (v0.4.0)

- **Graft contracts** (`eta_rxncat.core`). `GraftSpec` holds the template's keep, delete and
  alignment lists (ADR-0005), the ordered fragment atoms paired with them, an optional
  `fragment_delete` list, an optional constrained core, and the product's charge and
  multiplicity, which are always given and never inferred. `GraftResult` carries the product, the
  source of every product atom, the alignment RMSD, the close contacts, the junction signed
  volumes and a planar-pair-set flag.
- **Alignment** (`eta_rxncat.mapping.superpose`). Horn quaternion superposition of ordered atom
  pairs. It never reflects (det R = +1), computes the RMSD from the residuals, and refuses fewer
  than three pairs, collinear pair sets and rotations that are not unique (`AlignmentError`).
- **Graft surgery** (`eta_rxncat.mapping.graft`). The product lists the kept template atoms first,
  with their coordinates copied bit for bit, then the fragment atoms that are neither paired nor
  deleted. Paired fragment atoms are always dropped. Atoms closer than 0.5 Å raise
  `GraftClashError`. Close contacts and the handedness across each new bond are recorded rather
  than refused, so nothing about a graft is silent.
- **Core-frozen pre-relaxation** (`eta_rxncat.mapping.relax_constrained_core`). It runs the
  v0.3.0 `Optimizer` with the core atoms frozen and raises `CoreDisplacementError` if a core atom
  moves more than 1e-6 Å. The result is a transition-state guess, not a minimum.
- **Clean room.** The mapper was written from an approved behaviour specification, not from the
  original `nMap` code, whose copyright is shared with Oregon State University, the author's
  advisor and his co-authors. Checker-approved test vectors from that specification are part of the test suite.
- The v0.4.0 acceptance record
  ([ACCEPTANCE_RESULT.json](docs/prd/v0.4.0/ACCEPTANCE_RESULT.json)) passed: the conserved-core
  mapper (quaternion alignment, ordered graft surgery with explicit charge/spin, core-frozen
  pre-relaxation) ran TJ's Fixture M1 end to end with both the xtb (GFN2) and UMA recipes, and
  every result matched the fixtures TJ promoted.
- TJ's Fixture M1 grafts within the 0.10 Å forming-core bound and pre-relaxes on the xtb (GFN2)
  and UMA recipes with TS1b_n's connectivity and junction handedness.
- TJ confirmed the M1 atom map by promoting the graft.

### Transition-state search and validation (v0.5.0)

- The v0.5.0 acceptance record
  ([ACCEPTANCE_RESULT.json](docs/prd/v0.5.0/ACCEPTANCE_RESULT.json)) passed: P-RFO
  transition-state search, an active-core frequency validator and transition-state barriers ran
  TJ's five Tier 3 transition states with both the xtb (GFN2) and UMA recipes, and every gated
  result matched the fixtures TJ promoted.
- With UMA, all five transition states pass every gate: convergence, one imaginary mode, the
  active core, the TS identity and TJ's ΔG‡(1 M) window, and ΔG‡(TS4a) < ΔG‡(TS3a).
- With GFN2, TS1a_n, TS1b_n, TS3a and N4 pass convergence, the mode count and the identity core
  (forming-bond overlap ≥ 0.50, in phase, active-core KE ≥ 0.60); GFN2 TS4a is report-only by
  TJ's decision.
- TJ's regression bounds: |ΔE_TS| ≤ 1e-5 Eh, heavy-atom RMSD ≤ 0.01 Å, |ΔΔG‡(1 M)| ≤ 0.75
  kcal/mol on UMA and ≤ 0.01 kcal/mol on GFN2.
- A geomeTRIC black-box cross-check ran on every case and recipe; it is reported, not gated.
- The six new Tier 3 structures match their recorded sha256s and reproduce Liu's energies within
  1e-4 Eh where Liu prints one; TJ confirmed the transcriptions. Since v0.10.7 these structures are eta's own.

### Selectivity branching and TS ensembles (v0.6.0)

- The v0.6.0 acceptance record
  ([ACCEPTANCE_RESULT.json](docs/prd/v0.6.0/ACCEPTANCE_RESULT.json)) passed: TS conformer
  ensembles, Boltzmann-summed selectivity (ΔΔG‡, ratio and selectivity %) and TJ's
  pathway-pruning rule ran on TJ's two Tier 4 endo/exo pairs with both the xtb (GFN2) and UMA
  recipes, and every gated result matched the fixtures TJ promoted.
- On both recipes and both pairs, endo is the major pathway with a Boltzmann-summed ΔΔG‡ above 0.5
  kcal/mol, no ensemble excludes a sample as engine_error or face_mismatch, and the endo seed
  reproduces TJ's promoted v0.5.0 fixture.
- With UMA, ΔΔG‡ lies in TJ's windows: [2.3, 6.3] kcal/mol for the unmapped pair and (0.5, 3.8]
  for the mapped pair.
- TJ's 1.5 kcal/mol pruning rule prunes the minor exo branch with GFN2 (ΔΔG‡ +1.75 kcal/mol) and
  computes it with UMA (+1.41 kcal/mol).
- Flexible ensembles are real: R = ethyl, n-propyl and n-butyl grafted onto TS1a_n give at least
  two distinct members on GFN2 and UMA, with weights summing to 1, the seed's face and a second
  pass of all cache hits.
- TJ's regression bounds: |ΔE_TS| ≤ 1e-5 Eh, heavy-atom RMSD ≤ 0.01 Å, |ΔΔG‡| ≤ 0.75 kcal/mol
  on UMA and ≤ 0.01 kcal/mol on GFN2.
- The three new Tier 4 structures match their recorded sha256s and reproduce Liu's header ΔΔG‡
  (+4.273 and +1.849 kcal/mol); TJ confirmed the transcriptions. Since v0.10.7 these structures are eta's own.

### Library enumeration, template fallback and review (v0.7.0)

- **Combinatorial enumeration** (`eta_rxncat.mapping.enumerator.enumerate_candidates`). An `EnumerationPlan`
  names substitution sites on a reference graph and a library of entries per site; the enumerator
  makes one candidate graph per combination and records every graft it accepted or refused. It
  runs no engine.
- **Ranked template fallback** (`eta_rxncat.orchestrator.run_ts_with_fallback`). A node's
  templates are tried in rank order. A failure that is the template's fault (a listed TS-search,
  validation, face, member-gate or seed-check reason) falls through to the next template; every
  other reason, such as a time fault, stops the node.
- **Seed geometry checks** (on in the fallback; `seed_checks=True` for
  `run_ts_ensemble`). TJ's clash rule: a pair of atoms at least 3 bonds apart (or unconnected)
  clashes when its distance is below 1.3 × the sum of its covalent radii. A clashing sample is
  excluded `seed_clash` with no engine call and with no replacement. A bond made or broken
  outside the forming bonds excludes a sample as `bond_changed:pre_relax` or `bond_changed:ts`.
  In the fallback, a graft with close contacts is `seed:seed_clash` with no engine call, and
  the seed TS fails as `seed:bond_changed:ts` if its bonds changed.
- The v0.7.0 acceptance record
  ([ACCEPTANCE_RESULT.json](docs/prd/v0.7.0/ACCEPTANCE_RESULT.json)) passed: the ethyl and
  n-propyl endo/exo candidates and the two fallback constructs ran with the xtb (GFN2) and UMA
  recipes, every rerun command exited 0 with no skip, every GFN2 gate passed, and every rerun
  output matched the fixtures TJ promoted except the listed volatile fields.
- UMA gates are reported, not gated; all of them passed.
- Endo is the major pathway for both candidates on both recipes: ΔΔG‡ +3.93 (ethyl) and +4.23
  (n-propyl) kcal/mol with GFN2, +4.57 and +4.97 kcal/mol with UMA.
- In the `run_time` construct the rank-1 template fell through (`seed:face_mismatch_pathway`)
  and rank 2 was chosen on GFN2 and UMA; in the `graft_time` construct the enumerator refused the
  declared rank-1 template (`alignment_rmsd`).
- The seed checks excluded 53 sampled starts as `seed_clash` across the 11 runs (distance over
  covalent-radius sum from 0.41 to 1.29), no run recorded a `bond_changed` exclusion, and no
  pre-relaxation stalled.
- The review bundle of these runs was built with no engine call: seven sub-bundles, 43 files and
  12.0 MB in total, each sub-bundle under the 25 MB ceiling.

### Integration tests and quality fixes (v0.7.1)

A quality point release: no new features. The release record is
[QUALITY_RESULT.json](docs/prd/v0.7.1/QUALITY_RESULT.json); each claim below names its test and
its record key.

- **Integration tests at the module seams** (`tests/integration/`), with real modules on both
  sides. The offline tests (`tests/integration/test_seams_offline.py`, RDKit UFF) run in the
  default `uv run pytest`; the CPU GFN2 xtb tests (`test_seams_ts_gfn2.py` and
  `test_seams_selectivity_gfn2.py`) run with `-m "integration and xtb"`. A named source break
  made each seam test fail (`integration_tests`, `suites.default`, `suites.integration_x`).
- **Known issues fixed**, each with a test (`known_issues`): `ArtifactStore` accepts
  `open_timeout_s=math.inf` as no deadline (`test_infinite_open_timeout_waits_for_a_held_lock`);
  importing `mace` no longer leaves `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD` changed, unless `mace` was
  already imported (`test_importing_mace_leaves_the_torch_env_as_it_was`); a run record with an
  infinite selectivity ratio reads back
  (`test_an_infinite_ratio_round_trips_as_the_string_infinity`).
- **Per-sample stage keys.** `eta_rxncat.orchestrator.TSEnsembleRun` lists each sample's stage
  keys in `samples` (`eta_rxncat.orchestrator.SampleKeys`; `test_sample_keys_name_every_samples_rows`,
  `test_tx2_ensemble_sampler_relax_and_store`, `integration_tests`).

### Catalytic-cycle orchestrator, energetic span and network view (v0.8.0)

The release record is [ACCEPTANCE_RESULT.json](docs/prd/v0.8.0/ACCEPTANCE_RESULT.json), written by
`tests/e2e/acceptance_record_v080.py` from the E2E candidates TJ promoted and from the verdict
runs. Every free energy and barrier below is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**,
*18*, 9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).

- **One run plan, one scheduler** (`eta_rxncat.orchestrator.scheduler`, `eta_rxncat.core.run_plan_models`).
  A `RunPlan` beside the unchanged graph schema 1 says how every node runs. `bind_plan` validates
  it before any engine call, and the scheduler runs it tier by tier in priority order. It evaluates
  the typed pathway gates between tiers, falls through ranked template and species fallbacks, builds
  each engine lazily and releases it between level groups, and holds a single-writer lock beside
  the store (a second run on a locked store is refused at once with `StoreInUseError`;
  `tests/unit/orchestrator/test_scheduler.py`, `test_scheduler_runlock.py`).
- **The store is the checkpoint.** Rerunning a plan on its store resumes it, an all-hit rerun
  makes no row and no engine call, and a refinement level added to a plan computes only its own
  tasks (`test_resume.py`, `test_resume_toy.py`, `test_incremental_stage.py`). A run killed at
  each engine call of the toy plan and resumed gives a result projection byte-equal to an
  uninterrupted run, and the GFN2 kill-and-resume E2E passes (`g10`, record key `runs`).
- **Refinement up to DFT** (`test_refine_scheduler.py`, `test_refine_kinds.py`,
  `test_refine_chain.py`). A level takes a species or transition-state ensemble from xTB or a
  machine-learned potential to a single point, a re-optimisation or a transition-state
  refinement (`single_point`, `reoptimize`, `ts_refine`) on a higher level. As the release's acceptance, the lowest UMA member of the
  TS1a_n ensemble was refined by P-RFO on DFT Hessians (M06-2X/6-31G(d), Cartesian d), with a
  DFT-optimised cyclopentadiene and cyclopropene: ΔG‡ 17.00 kcal/mol (1 M, 298.15 K) against
  17.74 for Liu et al. (J. Am. Chem. Soc. **2013**, *135*, 15642, DOI:
  [`10.1021/ja408437u`](https://doi.org/10.1021/ja408437u)), inside the 10.7–24.7 window
  (`g9`; reported, not gated). After a `reoptimize` level, a conformer whose re-optimisation
  stalled is retried by a later `single_point` level, because stalls are not cached (eta's
  existing retry rule, kept by TJ; `test_cure_adoption.py`).
- **Energetic span** (`eta_rxncat.orchestrator.energetic_span`). A pure analyzer for the
  energetic span (δE), the turnover-determining intermediate and transition state (TDI, TDTS),
  the sum-over-states turnover frequency and the degrees of TOF control. It reproduces worked
  examples from Kozuch and Shaik (*Acc. Chem. Res.* **2011**, *44*, 101–110, DOI:
  [`10.1021/ar1000956`](https://doi.org/10.1021/ar1000956)) and Uhe, Kozuch and Shaik
  (*J. Comput. Chem.* **2011**, *32*, 978–985, DOI:
  [`10.1002/jcc.21669`](https://doi.org/10.1002/jcc.21669)), at 323 K and 298.15 K, within the
  tolerance of the printed precision; TJ confirmed the transcriptions
  (`test_energetic_span_examples.py`). A toy cycle runs from graph to scheduler to analyzer to
  run data against a hand-computed oracle (`test_scheduler_wiring.py`). No catalytic cycle is
  computed with real engines in this release.
- **geomeTRIC in its own process** (`eta_rxncat.optimize`, `test_geometric_worker.py`). Every
  geomeTRIC call runs in a child process that imports only geomeTRIC and NumPy; the engine stays
  in the parent and answers over a pipe, and an inactivity watchdog replaces the in-process wall
  budget, so a stall inside native code is killed and recorded. Across 13 single-unit HF-13
  commands (UMA, TS1b_x graft) there was no command timeout and 2 stalls were killed and
  recorded, 143 samples drawn, 225 s lost (`g11`, `stalls`). **Worker results can differ from
  v0.7.1's inline runs** at the host's BLAS thread count, because the child runs with 4 threads
  and a soft constrained case can reach a different minimum. Stage keys are unchanged, and
  `worker_blas_threads` in a result's options marks a worker row
  (`test_r56_worker_rows_are_marked_with_their_threads`).
- **A GPU KS Hessian routed by `cartesian_basis`.** A Cartesian-d stage is analytic only for the
  one recorded class, measured at M06-2X/6-31G(d) (1.21e-4 Eh/Bohr², against an approved 2e-4
  limit) and B3LYP/6-31G(d) (3.13e-5, within the default 1e-4); otherwise it is a finite
  difference of GPU analytic gradients (`tests/unit/engines/test_gpu_hessian_record.py`).
- **Network view** (`eta_rxncat.review`, `test_scheduler_export.py`, `test_m12_stub.py`). Run data
  v1 gains the optional `network`, `cycles` and `run_summary` sections and `eta-rxncat run`
  writes them. The review bundle draws the network with the vendored Cytoscape.js 3.35.0 (MIT) beside a
  static table that needs no JavaScript; the Content-Security-Policy is unchanged. The bundle of
  the 20 acceptance runs lists 161 files and 40.1 MB (`bundle`).
- **`eta-rxncat run PLAN --store STORE [--out DIR]`** runs a plan into a store, resuming it when
  the store holds rows, and writes `scheduler_run.json` (and with `--out`, `run_data.json`).
  A completed run exits 0 even when nodes were pruned, failed or stopped: the record says so.
  A failure prints one `error: <code>` line and exits 1.

### Topology audit, summary reports and the five-tier harness (v0.9.0)

The release record is [ACCEPTANCE_RESULT.json](docs/prd/v0.9.0/ACCEPTANCE_RESULT.json), written by
`tests/e2e/acceptance_record_v090.py` from the E2E candidates and the verdict runs; the E2E is
described in [E2E_FIVE_TIER.md](docs/prd/v0.9.0/E2E_FIVE_TIER.md). Every free energy, ΔG‡ and
ΔΔG‡ below is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).

- **Covalent topology audit** (`eta_rxncat.orchestrator.topology_audit`). The bonds of every
  optimised species member, transition-state sample and refined transition state are compared with
  the declared SMILES graph or the seed, using the one perceiver eta already has (RDKit
  `DetermineConnectivity`: covalent-radius sum + 0.45 Å, a hydrogen takes one bond). **By default
  (`topology_policy: gate`) a minimum whose bonds changed is dropped** `topology_changed:<kind>`
  before deduplication and the energy window; `report` keeps it and records the change. TS samples
  are recorded only, and their gates are unchanged (`test_topology_audit.py`,
  `test_species_topology.py`, `test_scheduler_topology.py`, `test_ts_topology_record.py`,
  `test_refine_topology.py`).
- **Forming-distance window per element pair.** A forming C–N or C–O bond uses [1.55, 2.55] Å
  (TJ confirmed it); C–C is unchanged (`test_ts_pair_windows.py`, `test_ts_windows.py`).
- **Summary reports** (`eta_rxncat.orchestrator.reporting`). `eta-rxncat summary RUN_JSON...
  --plan PLAN... --out DIR` writes `summary.json` and fixed-column CSVs from `scheduler_run.json`
  files and their plans, matched by digest; two writes give the same bytes, and candidates are
  ranked by ΔΔG‡, largest first (`test_reporting.py`, `test_summary_cli.py`).
- **Views** (`test_views_v090.py`). The review bundle adds a topology table, a conformer table and a
  frequency mode table. There is no spectrum or stick plot: eta stores no IR intensities.
- **Failures that used to end a run are recorded.** A transition state or species that cannot embed
  is `no_embedding` and falls through to the next template (`test_no_embedding_ensemble.py`,
  `test_no_embedding_plan.py`, `test_no_embedding_refine.py`); a forming bond to a terminal atom
  now has a face (`test_terminal_face_ensemble.py`).
- **Tier 5 and the five-tier harness** (`tests/e2e/five_tier.py`). Tiers 1–5 run through the v0.8.0
  scheduler on GFN2 and UMA. Tier 5 is the proline and dimethylamine nitroso-aldol structures of
  Cheong, P. H.-Y.; Houk, K. N. (*J. Am. Chem. Soc.* **2004**, *126*, 13912–13913, DOI:
  [`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746); eta's own structures since v0.10.7). Over the ten runs: 82 rows, 45 pass,
  0 fail, 21 reported, 16 not computable (`totals`). On UMA the dimethylamine gap
  ΔG‡(N) − ΔG‡(O) is −6.85 kcal/mol, gated on its sign and reported beside the literature −3.7
  (`tiers.t5.uma`). The proline O/N pair is reported, never gated: no O-attack transition state
  converged on either engine, so eta has not yet computed a catalytic cycle with real engines.

### openconf conformer search and CREST (v0.10.0)

The release record is [ACCEPTANCE_RESULT.json](docs/prd/v0.10.0/ACCEPTANCE_RESULT.json), and the
[openconf tutorial](docs/tutorials/openconf-conformers.md) walks through them (its GFN2 blocks
run as an E2E). Every free energy,
ΔG‡ and ΔΔG‡ is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).

- **openconf by default** for minima and transition-state ensembles; `sampler: etkdg` is v0.9.0's
  search. openconf's force-field energies only select conformers and are never reported
  (`test_minima_sampler.py`, `test_ts_openconf.py`). A default diene torsion supplement
  (`diene_v1`) keeps s-cis dienes.
- **`sampler_used`** in every record, the review bundle and `samplers.csv`, with a recorded ETKDG
  fallback for organic molecules only (`test_sampler_records.py`).
- **Frozen atoms** (forming bonds, constrained core, face closure and declared
  `selectivity_atoms`), held while sampling and pre-relaxing, never in the transition-state search
  (`test_frozen_atoms.py`).
- **`identity: perceived_graph`** species for metal complexes (`test_graph_species.py`).
- **CREST, opt-in** (`sampler: crest`): a CREST 3.0.2 binary you provide samples transition-state
  conformers; eta caches its raw output, places and checks every start, and never falls back
  silently (`test_crest_wiring.py`, `test_crest_cache.py`).

**Known issues** (details and evidence in the [CHANGELOG](CHANGELOG.md)):

- `diene_v1` does not cover dienes without a terminal `=CH2`, enones and other heteroatom
  conjugation, or aryl–vinyl bonds, so s-cis can still be missed there. In Tier 1, 8 of 10 openconf
  conformers of the covered diene are s-cis with it and 0 of 2 without it.
- proline_N: openconf adds no distinct transition state on UMA or GFN2 (`not_handled`).
- No `TS_proline_O` template locates a transition state on GFN2 or UMA, and on GFN2 `TS1a_n` is
  sampled by its seed only.
- Metal transition-state searches need openconf's `transition_metal` preset.

### Case studies (v0.10.1)

The first case: **the [chiral phosphoric acid-catalysed 2-aza-Cope
rearrangement](docs/tutorials/cpa-aza-cope.md)** of Falcone, B. N.; Grayson, M. N. (*Org.
Biomol. Chem.* **2021**, *19*, 3656–3664, DOI:
[`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)). The tutorial walks through it. The
release record is [ACCEPTANCE_RESULT.json](docs/prd/v0.10.1/ACCEPTANCE_RESULT.json). Eta's ΔG,
ΔG‡ and ΔΔG‡ below are quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)); the literature values follow
the paper's own method.

- **A harness for any catalyst family** (`eta_rxncat.casestudy`). A strict `case.yaml` holds the
  structures, the literature values and the comparisons; `eta-rxncat case check` verifies it
  offline and `eta-rxncat case compare` puts a run's `summary.json` beside the literature. The
  [literature-value policy](docs/case-studies/POLICY.md) requires two independent
  transcriptions, a page locator, confirmation before a row gates, and a measured window
  (`tests/unit/casestudy/`).
- **Seeds-only runs and a per-transition-state forming window.** A large complex starts from its
  printed geometry with no conformer search or embedding, and a plan can widen one TS node's
  forming-distance window.
- **The case's result.** On UMA, ΔG‡ from the reactant complex to the major transition state is
  27.27 kcal/mol (literature 22.011, derived) and ΔG to the product complex is −6.38 kcal/mol
  (literature −11.029, derived). Both lie inside their measured windows, [21.9, 28.4] and
  [−10.7, −5.2] (`engines.uma.rows`). A window is eta's UMA reproducibility at the paper's
  structures, not agreement with the paper. The selectivity is reported, never gated. On GFN2
  neither transition state converged.
- **A case page** in the review bundle, with the comparison table, the citations and the licence
  facts, and a [tutorial](docs/tutorials/cpa-aza-cope.md) that one end-to-end test runs block by
  block.
- **The structures are supplied by you** (since v0.10.7). The four structures of the paper's
  supporting information are not in the repository; the tutorial's "Obtaining the SI" gives the
  steps, and the tests that need one skip without them.

### Case studies (v0.10.2)

The second case: **the [NHC-catalysed Michael addition of a homoenolate to an
aminochalcone](docs/tutorials/nhc-michael-wang2020.md)** of Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y.
(*J. Org. Chem.* **2020**, *85*, 8437–8446, DOI:
[`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769)), the reaction reported
experimentally by Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. (*Angew. Chem. Int. Ed.*
**2014**, *53*, 6506–6510, DOI:
[`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620)). The release record is
[ACCEPTANCE_RESULT.json](docs/prd/v0.10.2/ACCEPTANCE_RESULT.json). The paper is closed and its
supporting information is not redistributed: the case reads its four structures from a directory you
supply (`ETA_RXNCAT_SI_DIR`; the tutorial's "Obtaining the SI" gives the steps), and its tests skip
without it. Eta's ΔG‡ and ΔΔG‡ below are
quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

- **The case's result.** On UMA both 104-atom transition states converged. ΔΔG‡, TS5SS minus
  TS5RR, is +3.48 kcal/mol, and the one gate checks that it is positive for eta's relaxed pair
  (`engines.uma.rows`, K1). Relaxation moves a proton in TS5RR (O69 to N85), so eta's pair is not
  protonated as the paper's is. ΔG‡ from the two reactants to TS5RR is 3.57 kcal/mol (literature
  5.29, derived), reported only. On GFN2 only TS5RR converged.
- **One product-code change.** The release was planned with no change to the product code except
  the version. A seeds-only transition-state ensemble no longer builds a relabelling table, so a
  large symmetric structure no longer fails `dedup_capped` there.
- **A [tutorial](docs/tutorials/nhc-michael-wang2020.md)** that the case's end-to-end test runs
  block by block.

### Case studies (v0.10.3)

The first metal case: **the [ethene [2+2] cycloaddition of a chelated Hoveyda–Grubbs-like ruthenium
complex](docs/tutorials/ru-metathesis-martinez2022.md)** of Martínez, J. P.; Trzaskowski, B.
(*J. Phys. Chem. A* **2022**, *126*, 720–732, DOI:
[`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336)). The release record is
[ACCEPTANCE_RESULT.json](docs/prd/v0.10.3/ACCEPTANCE_RESULT.json). Eta's ΔG, ΔG‡ and ΔΔG‡ below are
quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)); the literature values follow
the paper's own method.

- **One conformer per structure.** The values come from the supporting information's geometry. In
  TJ's words: "For more accurate delta and delta delta G energies we likely need more
  conformations." and "A missing conformer can make or break a energy berrier and/or selectivity"
- **The case's result.** On UMA, ΔΔG‡, `TS_cis` minus `TS_trans`, is +5.35 kcal/mol (literature
  12.59, derived) and ΔΔE‡ is +2.42 (10.78): the two gates check only the signs, and eta's gap is much
  smaller than the paper's. ΔG‡ to `TS_trans` is 15.92 kcal/mol (18.94), inside its window
  [14.4, 20.0], which states eta's own reproducibility. The relaxed `TS_cis` gains three ruthenium
  contacts to the ligand's N-aryl ring. Both GFN2 transition states are `missing`.
- **Additive contracts.** The node electronic energy (`node_energies`), a graph-described metal
  minimum, an SI energy in kcal/mol and a per-transition-state identity threshold.
- **A [tutorial](docs/tutorials/ru-metathesis-martinez2022.md)** that the case's end-to-end test runs
  block by block.

### Structure identity, conformer ensembles and equivalence (v0.10.4)

No new case study: the structure-identity gate, the conformer ensembles and the equivalence test, with
the Ru, CPA and NHC cases measured again. The release records are
[`docs/prd/v0.10.4/ensemble/`](docs/prd/v0.10.4/ensemble/) and the committed runs
`tests/fixtures/v0.10.4/*.uma-ens/`. Eta's ΔG, ΔG‡ and ΔΔG‡ are quasi-RRHO (Grimme, S. *Chem. Eur. J.*
**2012**, *18*, 9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

- **A structure-identity gate.** An output's bond graph must match its supporting-information input's
  apart from declared reactive bonds (`breaking_bonds`, `allowed_h_moves`), and any undeclared change
  of a bond to hydrogen fails, for minima and transition states, metal minima included.
  Metal-to-heavy-atom contacts are recorded, never gated.
- **CREST ensembles with provenance.** A CREST sampler window of 8.7 kcal/mol (the largest GFN-FF to
  UMA re-ranking measured, 6.72, plus 2.0), a drift ceiling, and per-run records of the coverage, the
  members kept and whether the lowest member is the seed. CREST: Pracht, P. et al. *J. Chem. Phys.*
  **2024**, *160*, 114110, DOI: [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); GFN-FF:
  Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665–15673, DOI:
  [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239).
- **An exact conformer-equivalence test.** Two conformers are the same structure when the RMSD under
  the best graph automorphism and proper rotation is under the threshold and no atom moves 0.781 Å or
  more, after the exact hierarchical assignment of Vásquez-Pérez, J. M. *J. Chem. Theory Comput.*
  **2026**, *22*, 6118–6127, DOI: [`10.1021/acs.jctc.6c00545`](https://doi.org/10.1021/acs.jctc.6c00545),
  and the Kabsch fit (*Acta Cryst. A* **1976**, *32*, 922–923, DOI:
  [`10.1107/S0567739476001873`](https://doi.org/10.1107/S0567739476001873)).
- **The results.** The ensemble values sit beside the shipped ones: Ru ΔΔG‡ 5.63 (shipped 5.35), CPA
  ΔG‡ 26.51 (27.27) and NHC ΔΔG‡ 3.59 (3.48), kcal/mol, all inside their gates. CPA's enantiomeric
  excess is 28.5 % favouring the major pathway against 94.2 % seeds-only. NHC's two pathways kept one
  member each, so its ensemble value is the seed's own. TJ confirmed all 16 members.
- **An NHC case with a closed SI.** The article is closed, so its SI is read from `ETA_RXNCAT_SI_DIR`
  and its results ship as numbers only.

See the [CHANGELOG](CHANGELOG.md) for expected against actual.

### Charged species, G-E and dedup follow-ups (v0.10.5)

No new catalyst-family case: charged closed-shell species, the signed bond-motion TS check (G-E) and
the follow-ups of v0.10.4's conformer dedup, proven on a benchmark case. The release records are
`tests/fixtures/v0.10.5/` and [`docs/prd/v0.10.5/`](docs/prd/v0.10.5/).

- **Charged closed-shell species.** Any charge at multiplicity 1 binds and runs, and the charge
  reaches every engine and the reports. What is not yet charge-safe is refused when the plan is
  bound, with a closed code: open shells, neutral-only engines (`mace`, `rdkit_ff`), sampled charged
  transition states, sampled charged graph species and charged enumeration.
- **G-E, the signed bond-motion check (opt-in).** A transition state that declares its breaking bonds
  can opt in: its imaginary mode is picked and judged on the signed motion of every declared bond,
  and each bond must move the right way with a per-bond score above the template's floor. Shipped
  plans do not opt in, and none of their keys moved.
- **A charged benchmark.** The gas-phase identity S_N2 Cl⁻ + CH₃Cl at charge −1: UMA's central barrier
  is 14.20 kcal/mol against the printed 13.61 (Parthiban, S.; de Oliveira, G.; Martin, J. M. L.
  *J. Phys. Chem. A* **2001**, *105*, 895–904, DOI:
  [`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000)), inside TJ's ±3.0 kcal/mol window, with a
  [tutorial](docs/tutorials/charged-sn2.md). Its free energies are quasi-RRHO (Grimme, S. *Chem. Eur.
  J.* **2012**, *18*, 9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497))
  and none is compared. In v0.10.5 the GFN2-xTB transition state was refused by a known defect,
  fixed in v0.10.6.
- **The mirror check on the pairing.** Mirror degeneracy and mirror partners are decided by the exact
  pairing (Vásquez-Pérez, J. M. *J. Chem. Theory Comput.* **2026**, *22*, 6118–6127, DOI:
  [`10.1021/acs.jctc.6c00545`](https://doi.org/10.1021/acs.jctc.6c00545)); a pairing that cannot be
  built is a recorded refusal, never a merge. 0 of 362 stored decisions changed (162 of 181 entries
  replayed).
- **CF₃ and CCl₃ rotors.** A free CF₃ or CCl₃ turned 60° is one structure unless an X sits in van der
  Waals contact (Bondi, A. *J. Phys. Chem.* **1964**, *68*, 441–451, DOI:
  [`10.1021/j100785a001`](https://doi.org/10.1021/j100785a001)); on a chain of two or more carbons it
  stays refused. With it, pairing hard-case tests and an import ban on copyleft RMSD tools.
- **Dedup runtime** (the pre-filter is fixed in v0.10.6, which replaces it). A principal-moment
  pre-filter with an exact small-moment floor (it skips no pair on the shipped cases) and a bit-identical speedup of the pairing bring the dedup's share of a job's
  wall time below 10 %: CPA 25.9 → 7.1 %, Ru 6.4 → 2.5 %, NHC 14.7 → 4.4 %.

See the [CHANGELOG](CHANGELOG.md) for expected against actual.

### Ir case study and fixes (v0.10.6)

The fourth catalyst-family case: the migratory insertion that sets the product's hand in an
iridium/P,S-catalysed asymmetric hydrogenation (Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.;
Besora, M.; Diéguez, M. *Organometallics* **2021**, *40*, 3424–3435, DOI:
[`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450)), with a
[tutorial](docs/tutorials/ir-ps-hydrogenation-faiges2021.md). The release records are
`tests/fixtures/v0.10.6/` and [`docs/prd/v0.10.6/`](docs/prd/v0.10.6/) (the Ir record's `bundle` entry
names a `review/` folder that isn't in the repository, because it holds structures).

- **Four cationic (+1) transition states, seeds only, on UMA.** One value gates: ΔΔE‡ for the ligand
  L2 pair is **+3.492 kcal/mol**, inside a 2.4 to 4.6 window set from eta's own values. The value it is
  compared with, +4.248, is derived from the SI's electronic energies; the paper's own final figure for
  this pair is a free-energy difference of 0.9 kcal/mol, outside that window. A pass is a regression
  check, not agreement with the paper. The ligand L1 pair and the difference between the ligands are
  reported and gate nothing. ΔG, where shown, is quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*,
  9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).
- **The structures aren't shipped,** because two records give the paper's coordinate file different
  licences. The tutorial's [Obtaining the SI](docs/tutorials/ir-ps-hydrogenation-faiges2021.md#obtaining-the-si)
  says how to make them from your own copy.
- **The TS face check** no longer reads a declared breaking partner inside the bond cutoff, so the GFN2
  S_N2 saddle passes: its barrier is 10.60 kcal/mol, report only.
- **The dedup pre-filter** is now an exact lower bound on the RMSD from singular values (Mirsky, L.
  *Q. J. Math.* **1960**, *11*, 50–59, DOI: [`10.1093/qmath/11.1.50`](https://doi.org/10.1093/qmath/11.1.50)).
  It skips 57.8 % (CPA), 52.9 % (Ru) and 38.3 % (NHC) of the sampler's pairs, with no merge changed.
- **Two rules changed.** A mode with a positive frequency no longer limits a TS's check value, and the
  forming C–H window now starts at 1.15 Å, so a geometry with the H almost on the carbon can pass the
  distance check and the mode checks must catch it.

See the [CHANGELOG](CHANGELOG.md) for expected against actual.

### Structures of our own (v0.10.7)

No new catalyst-family case. The Diels–Alder cases of Tiers 1 to 4 (Liu, F.; Paton, R. S.; Kim, S.;
Liang, Y.; Houk, K. N. *J. Am. Chem. Soc.* **2013**, *135*, 15642–15649, DOI:
[`10.1021/ja408437u`](https://doi.org/10.1021/ja408437u)) and the proline and dimethylamine cases of Tier 5
(Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913, DOI:
[`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746)) now run on structures that eta makes, because
those papers' supporting files are CC BY-NC 4.0, which eta does not share. The papers stay cited for their
printed energies, barrier references and selectivities. The release records are `tests/fixtures/v0.10.7/`
and [`docs/prd/v0.10.7/`](docs/prd/v0.10.7/), whose `ACCEPTANCE_RESULT.json` is derived from committed
files by `tests/e2e/acceptance_record_v0107.py`.

- **Where our structures come from.** A SMILES and a committed recipe
  ([`RECIPE.md`](tests/e2e/data/structures/RECIPE.md), ADR-0112) give two starts for each of 12 transition
  states and one for each of 11 molecules. The record of each structure, with its settings and the sha256
  of its start and result, is in [`docs/prd/v0.10.7/structures/`](docs/prd/v0.10.7/structures/).
- **What was found.** 11 of the 12 transition states and 10 of the 11 molecules count. O_13 was not found
  and is dropped, so two UMA rows of Tier 5 read fail by decision, and dimethyltetrazine kept an imaginary
  mode, so our TS3a has no barrier. Seven transition states can be compared with an old result: four are
  within 0.1 kcal/mol, and three differ, TS4a by −3.05 kcal/mol on ΔG‡ and `N_14_prime` and `N_Anti_12`
  by +5.78 and +4.17 kcal/mol on G. `N_14` is our own rotamer, not claimed to be the paper's N-14.
- **New on UMA, report only.** The proline gap is −5.45 kcal/mol against the printed 2.5, with the opposite
  sign, and the proline span is 31.04 against the printed 22.2 (Cheong 2004). ΔG is quasi-RRHO (Grimme, S.
  *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI:
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).
- **The chiral phosphoric acid case reads its four structures from your copy of the supporting
  information** (Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656–3664, DOI:
  [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)); 57 tests that need them skip without it. The
  [tutorial's Obtaining the SI](docs/tutorials/cpa-aza-cope.md#obtaining-the-si) says how.
- **Old results keep their numbers.** The fixtures of v0.3.0 to v0.9.0 are numbers files and synthetic
  old-format files, and some of what they proved is compared and no longer recomputed (CHANGELOG).
- **Two rules for noise.** Within 1e-5 Eh of G a transition-state ensemble keeps and refines the lower
  member index (ADR-0113). On a DFT level, a P-RFO step whose predicted and actual energy changes are both
  under 5e-6 Eh is judged by the gradient norm (ADR-0114).

See the [CHANGELOG](CHANGELOG.md) for expected against actual.

## ⚡ Installation

Eta-RxnCat uses [`uv`](https://docs.astral.sh/uv/). It declares Python 3.12–3.13
(`requires-python` in `pyproject.toml`); development and CI use 3.12 (`.python-version`).

```bash
git clone https://github.com/tjmustard/Eta-RxnCat.git
cd Eta-RxnCat
uv sync          # core install from the committed uv.lock
uv run pytest    # run the test suite
```

Optional extras, each installed from the lock:

```bash
uv sync --extra gpu                       # PyTorch (CUDA 12.9 wheels), GPU4PySCF, CuPy
uv sync --extra gpu --extra mlip-mace     # adds MACE (mace-torch)
uv sync --extra gpu --extra mlip-uma      # adds UMA (fairchem-core)
uv sync --extra opt-geometric             # geomeTRIC 1.1.1 for GeometricOptimizer
```

`mlip-mace` and `mlip-uma` are **mutually exclusive**: they need incompatible `e3nn` versions, so
one environment holds one MLIP at a time, and `uv` refuses to install both.

> **Note:** some engines need files that `uv` does not install, and no engine downloads them
> itself. `xtb_subprocess` needs the xtb 6.8.0 binary (its `binary` argument, `ETA_RXNCAT_XTB`
> or `PATH`). `mace` needs the MACE-MP-0 medium model file (`model_path`), and its SHA-256 must
> match the pin. `uma_direct` and `esen_omol25` need fairchem's weights, which are gated on
> Hugging Face (fairchem's cache or `checkpoint_path`). Versions, sources and digests are in
> [`docs/licence-inventory.md`](docs/licence-inventory.md). `sampler: crest` needs the CREST
> 3.0.2 binary (`binary=`, `ETA_RXNCAT_CREST` or `PATH`).

## 🚀 Usage

Validate a reaction graph:

```console
$ uv run eta-rxncat validate tests/data/reaction_graphs/example_reaction_graph.yaml
OK tests/data/reaction_graphs/example_reaction_graph.yaml
nodes: 3
edges: 2
priority_order: ts_sn2,products,reactants
```

An invalid graph prints one line on stderr and exits 1:

```console
$ printf 'schema_version: 1\nname: empty\nnodes: []\n' > empty.yaml
$ uv run eta-rxncat validate empty.yaml
error: empty.yaml: nodes: List should have at least 1 item after validation, not 0
```

Report the hardware as JSON (exit 0; problems appear in `flags`). On a core install without the
`gpu` extra:

```console
$ uv run eta-rxncat hardware-check
{
  "report_schema": 1,
  "python_version": "3.12.16",
  "platform": "Linux-…",
  "torch": {
    "installed": false,
    "version": null,
    "cuda_available": false,
    "cuda_version": null
  },
  "gpu": null,
  …
  "flags": [
    "torch_missing",
    "cuda_unavailable",
    "gpu4pyscf_missing"
  ],
  …
}
```

Run the GPU smoke test. It exits 0 on a pass, 1 on a failure and 3 when it is skipped because
PyTorch, CUDA or GPU4PySCF is not available:

```console
$ uv run eta-rxncat hardware-check --smoke
{
  "result_schema": 1,
  "status": "skipped",
  "reason": "torch is not installed; gpu4pyscf is not installed",
  "scf": null,
  "torch_op": null,
  …
}
```

| Command | Exit 0 | Exit 1 | Exit 2 | Exit 3 |
|---|---|---|---|---|
| `hardware-check` | report printed | — | usage error | — |
| `hardware-check --smoke` | smoke pass | smoke fail | usage error | skipped |
| `validate <path>` | valid | invalid, unreadable or unsupported file | usage error | — |
| `review-bundle` | bundle written | record, store or output directory refused | usage error | — |
| `run <plan> --store <store>` | run completed (nodes may be pruned, failed or stopped) | invalid plan, binding, store or engine error | usage error | — |
| `summary <run>... --plan <plan>... --out <dir>` | files written | run, plan or pairing refused | usage error | — |

`python -m eta_rxncat` is the same command line.

### Review a run (`eta-rxncat review-bundle`)

Write the offline HTML review bundle of a run from its run record and artifact store:

```bash
uv run eta-rxncat review-bundle --record run.runrecord.json --store run.sqlite --out review/
```

`--record` is a `RunRecord` JSON (`eta_rxncat.review.RunRecord`), `--store` the run's artifact
store (a missing file is refused, never created) and `--out` a new or empty directory. The export
runs no engine; a row the store does not hold is exported as `missing` with its stage key. A
refusal prints one `error: <ErrorType>: <message>` line and exits 1.

- **Offline by design.** The bundle opens by double-click: no server and no network. Its
  `index.html` carries a static summary that needs no JavaScript, and the viewer components
  use the vendored 3Dmol.js 2.5.5. The page's Content-Security-Policy is
  `default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`.
  The files depend only on the run data and the vendored assets, so two writes of one document give
  the same bytes.
- **Size.** The ceiling is 25 MB. The command keeps trajectories within a 10 MB budget by
  keeping every `decimation_stride`-th frame and the last one; the store keeps every frame.
- **Dispositions.** Every transition-state sample and every minimum's frequency row says whether it
  fed the result. Sample kinds are `member`, `merged`, `excluded` and `fell_through`; minimum
  kinds are `kept`, `superseded_by_push`, `dropped` and `not_recorded` (an older record). Used rows
  are listed first, under "Used in the result", then "Not used (rejected, merged or
  superseded)".
- **TS identity.** Every transition-state block shows the number of imaginary modes, the imaginary
  frequency, the forming-bond overlap, the active-core kinetic-energy fraction and the forming
  distances, recomputed from the stored Hessian with the run's own options. A red banner marks a
  TS with other than one imaginary mode or a failed identity test.

### The run-data contract

The bundle's `run_data.json` (the same bytes as the data embedded in `index.html`) is the one
document every view reads. Its schema is committed at
`src/eta_rxncat/review/schema/run_data.v1.schema.json`. It holds ids and reason codes, never a
message, path, user name, host name or timestamp.

- **Version rule.** The writer (`RunData`) is strict: unknown keys are refused and
  `schema_version` is exactly 1. The reader (`read_run_data`) ignores unknown keys and refuses a
  later version. A new enum value is a version bump.
- **Forward-only stores.** v0.7.0 adds optional trajectory data to stored payloads without
  changing a stage key or the store schema version. v0.7.0 reads older rows (they show "no
  trajectory stored"), but do not use a v0.7.0 store with v0.6.0: its strict models refuse the
  new transition-state search rows.

## 🧪 Development

Every change must pass the four gates and the base licence gate:

```bash
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
UV_PROJECT_ENVIRONMENT=.venv-runtime uv sync --locked --no-dev && .venv-runtime/bin/python -I tools/licence_gate.py --profile base
```

CI also runs the licence gate for each optional extra:

```bash
UV_PROJECT_ENVIRONMENT=.venv-runtime uv sync --locked --no-dev --extra opt-geometric && .venv-runtime/bin/python -I tools/licence_gate.py --profile opt-geometric
UV_PROJECT_ENVIRONMENT=.venv-runtime uv sync --locked --no-dev --extra gpu && .venv-runtime/bin/python -I tools/licence_gate.py --profile gpu
UV_PROJECT_ENVIRONMENT=.venv-runtime uv sync --locked --no-dev --extra gpu --extra mlip-mace && .venv-runtime/bin/python -I tools/licence_gate.py --profile mlip-mace
UV_PROJECT_ENVIRONMENT=.venv-runtime uv sync --locked --no-dev --extra gpu --extra mlip-uma && .venv-runtime/bin/python -I tools/licence_gate.py --profile mlip-uma
```

The gate judges every installed package from its exact licence metadata (SPDX expression,
classifiers or licence field), with no substring matching. GPU tests live under `tests/gpu/`
behind the `gpu` marker and are skipped by default, as are the end-to-end fixture runs under
`tests/e2e/` (`e2e` marker). Contributor and agent rules are in
`AGENTS.md`.

### Publishing and the scrub gate

This repository is public. `tools/publish_scrub.py` refuses new private material in tracked
files:

- **Ratcheted:** home-directory paths, agent seat addresses, queue item ids, private planning
  paths and email addresses (reserved, placeholder and GitHub noreply addresses are allowed; commit
  author metadata is not read). A file may not hold more matches than
  `tools/publish_scrub_baseline.json` records for it, so material already public stays and new
  material is refused.
- **Always refused:** secret-shaped tokens and private keys, PDF files, and files or folders named
  after nMap or Eta_Scripts (the listed clean-room test vectors excepted; mentions in text are
  allowed).

The report names the file, the category and a count, never the matched text.

The lore graph (`lore_hypergraph.yml`) records who approved each decision, so there, and only
there, your configured `git config user.email` is allowed as the value of a `by` or
`approved_by` key. With no email configured nothing is allowed. CI configures none, so its test
run accepts that one file's email findings: the local gate and the pre-push check cover them.

```bash
python3 tools/publish_scrub.py                              # check the tracked files
python3 tools/publish_scrub.py --range origin/main..HEAD    # check each commit of a range
python3 tools/publish_scrub.py export SOURCE DESTINATION    # write a scrubbed copy
python3 tools/publish_scrub.py baseline --write             # lower the ratchet after a cleanup
bash tools/install_publish_hook.sh                          # opt in: check every push
```

`baseline --write` refuses a higher total unless `--allow-raise "<reason>"` records why. A
baseline that raises any file's count without a new recorded reason, however it was edited, fails
the check, the range check and the pre-push check. The installer keeps the existing pre-push
hook, runs it first and then the gate.

**Limits:** commit and tag messages are not scanned; `baseline --write` itself refuses only a
higher total (a count moved between files is written, then fails the checks until
`--allow-raise` records why).

## 🧭 Roadmap

### Built

- **v0.1.0**: the foundation: data contracts, the reaction-graph loader, the stage artifact
  store, the hardware probe and the command line.
- **v0.2.0**: potentials and engines (RDKit force fields, PySCF / GPU4PySCF, xtb as a subprocess,
  MACE, UMA and eSEN).
- **v0.3.0**: conformer generation, ground-state optimisation and Boltzmann ensembles.
- **v0.4.0**: the conserved-core structure mapper (a clean-room rewrite of `nMap`).
- **v0.5.0**: transition-state optimisation, seeded from the mapper's guess, and an active-core
  frequency validator.
- **v0.6.0**: selectivity branching and competing transition-state screening.
- **v0.7.0**: combinatorial library enumeration, multi-template fallback and the offline review
  bundle.
- **v0.7.1**: a quality point release with no new features: integration tests at the module seams,
  known-issue fixes, and a dead-code and docs pass.
- **v0.8.0**: the catalytic-cycle orchestrator: a run plan and priority-ordered scheduler with crash recovery and incremental stages, refinement up to DFT, the energetic span model, geomeTRIC in its own process, and a read-only reaction-network view on the review page.
- **v0.9.0**: a covalent topology audit, CSV/JSON summary reports with candidate ranking, topology and conformer views, and the five-tier human-fixture E2E harness.
- **v0.10.0**: openconf as the default conformer search, frozen atoms, metal-complex species, a copper transition-state example and CREST as an opt-in transition-state sampler.
- **v0.10.1**: the case-study harness, the literature-value policy and the first catalyst-family
  case, organocatalysis (the CPA-catalysed 2-aza-Cope): Falcone, B. N.; Grayson, M. N. *Org.
  Biomol. Chem.* **2021**, *19*, 3656–3664, DOI:
  [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a).
- **v0.10.2**: the second catalyst-family case, an N-heterocyclic-carbene-catalysed Michael
  addition: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); and Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi,
  Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506–6510, DOI:
  [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620). With it, one small
  product-code fix: a seeds-only transition-state ensemble builds no relabelling table.
- **v0.10.3**: the third catalyst-family case and the first metal one, the ethene [2+2] cycloaddition step of a ruthenium olefin-metathesis catalyst, from one conformer per structure: Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336).
- **v0.10.4**: structure identity and conformer ensembles, with no new case study: a structure-identity gate (an output's bond graph must match its supporting-information input's apart from declared reactive bonds; an undeclared change of a bond to hydrogen fails; metal-to-heavy-atom contacts are recorded), CREST ensembles with provenance (CREST: Pracht, P. et al. *J. Chem. Phys.* **2024**, *160*, 114110, DOI: [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); GFN-FF: Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665–15673, DOI: [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239)) and an exact graph-consistent conformer-equivalence test (Vásquez-Pérez, J. M. *J. Chem. Theory Comput.* **2026**, *22*, 6118–6127, DOI: [`10.1021/acs.jctc.6c00545`](https://doi.org/10.1021/acs.jctc.6c00545)), with the Ru, CPA and NHC cases measured again side by side.
- **v0.10.5**: charged-species support, a release of its own with no catalyst-family case: charged closed-shell species bind and run, and what is not yet charge-safe (open shells, neutral-only engines, sampled charged TSs and graph species, charged enumeration) is refused at bind; G-E, the opt-in signed bond-motion TS check; a gas-phase identity S_N2 benchmark whose UMA central barrier, 14.20 kcal/mol, passes TJ's ±3.0 window around the printed 13.61 (Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895–904, DOI: [`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000); free energies quasi-RRHO, none compared: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)). With it, the follow-ups of v0.10.4's dedup:
  - the mirror and degeneracy check on the pairing, under its own ADR (TJ Q-D3 B; Vásquez-Pérez, J. M. *J. Chem. Theory Comput.* **2026**, *22*, 6118–6127, DOI: [`10.1021/acs.jctc.6c00545`](https://doi.org/10.1021/acs.jctc.6c00545)), with a pairing that cannot be built recorded as a refusal: 0 of 362 stored decisions changed, on 162 of 181 entries;
  - pairing hard cases II as unit tests (an ML6 exactness test, BINOL atropisomers, η5→η3 slippage, μ-H bridging, a CF3 on a chain), and the free-rotor rule extended to CF3 and CCl3 with a strict van der Waals contact test (TJ Q-K5 B; Bondi, A. *J. Phys. Chem.* **1964**, *68*, 441–451, DOI: [`10.1021/j100785a001`](https://doi.org/10.1021/j100785a001)); on a chain of two or more carbons the rotor stays refused;
  - a principal-moment pre-filter (moments only; energy is never a skip) at 0.061 with an exact small-moment floor; it skips no pair on the shipped cases;
  - an import ban: `irmsd` and `molalignlib` in `FORBIDDEN_IMPORTS`, and `src/` never imports spyrmsd, rustworkx or networkx (all dev-only);
  - the dedup's runtime, measured: with a bit-identical speedup of the pairing, the sampler pre-dedup replay is CPA 25.9 → 7.1 %, Ru 6.4 → 2.5 % and NHC 14.7 → 4.4 % of the job's wall time, all below the 10 % line.
- **v0.10.6**: the fourth catalyst-family case, the migratory insertion of an iridium/P,S-catalysed asymmetric hydrogenation, four transition states from seeds only, its structures supplied by the user: Faiges, J. et al. *Organometallics* **2021**, *40*, 3424–3435, DOI: [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450). With it, the TS face check near the bond cutoff and an exact dedup pre-filter.
- **v0.10.7**: structures of eta's own, with no new catalyst-family case: 12 transition states and 11 molecules built from SMILES and a committed recipe for the Tier 1 to 5 test cases (11 of the 12 transition states found, 10 of the 11 molecules count), keeping the printed energies, barrier references and selectivities of Liu, F.; Paton, R. S.; Kim, S.; Liang, Y.; Houk, K. N. *J. Am. Chem. Soc.* **2013**, *135*, 15642–15649, DOI: [`10.1021/ja408437u`](https://doi.org/10.1021/ja408437u) and Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913, DOI: [`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746); the chiral-phosphoric-acid case reads its structures from the user's copy of the supporting information (Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656–3664, DOI: [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a)); a deterministic pick between transition-state ensemble members of near-equal G and a noise band in the DFT P-RFO accept test. Free energies are quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

### Planned, not yet built

The full plan is `PRDs/Eta-RxnCat_Living_Master_Plan.md`.

- **v0.10.x**: more catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page. Each family's case is chosen at planning from these published studies:
  - **a later release**: Pd: Melvin, P. R. et al. *Organometallics* **2017**, *36*, 3664–3675, DOI: [`10.1021/acs.organomet.7b00642`](https://doi.org/10.1021/acs.organomet.7b00642); and, as a reference only, with no data taken from it, Kim, S.-T.; Kim, S.; Baik, M.-H. *Chem. Sci.* **2020**, *11*, 1017–1025, DOI: [`10.1039/c9sc03095f`](https://doi.org/10.1039/c9sc03095f); with it, the labile metal-bond declaration (moved from v0.10.5, TJ Q-K4 A);
  - **v0.10.8**: NHC, a possible second case (an ion-cluster transition state with charged follow-on steps), on v0.10.5's charged species: Yu, Y. et al. *J. Phys. Chem. A* **2025**, *129*, 10507–10515, DOI: [`10.1021/acs.jpca.5c06433`](https://doi.org/10.1021/acs.jpca.5c06433);
  - **v0.10.9**: Ni (stretch): Singh, S.; Sunoj, R. B. *J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284); Zhang, C.-S. et al. *Chem. Sci.* **2022**, *13*, 3728–3739, DOI: [`10.1039/d1sc05605k`](https://doi.org/10.1039/d1sc05605k);
  - **v0.10.10**: Rh: Mustard, T. J. L.; Wender, P. A.; Cheong, P. H.-Y. *ACS Catal.* **2015**, *5*, 1758–1763, DOI: [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e).
- **Backlog:**
  - the TS face descriptor at a planar centre: with the breaking partner left out, the face can be refused (R-7);
  - the orientation check still reads a leaving atom inside the bond cutoff (R-8);
  - a study of a better TS acceptance metric, for the next release;
  - skip the optimiser for a single-atom species (a lone `[Cl-]` fails geomeTRIC while its Hessian, modes and thermo run).
- **v0.11.0**: TS validation with human verdicts (option C; TJ Q-P4, Q-C1…Q-C8). An automatic first pass checks each TS's geometry, its one imaginary mode and what that mode moves, and its bond-distance changes. TJ confirms or rejects on a review page or by the CLI, and TJ's verdict wins, with both recorded. One reaction step per case. Confirmed TSs set that case's rules (an envelope from verdicts), which are advisory until 3 are confirmed and then gate, with a human override. The global gate stays. Screening TSs are reviewed when flagged, plus a 5% sample. v0.10.0's Phase 3 page already carries a confirm/reject line per gated TS (Q-C8).
  - derive the pre-optimisation conformer window per chemistry and level of theory from the re-rankings every run records;
  - **revisit the pre-optimisation conformer window**, a research item. Input: the per-case re-ranking, gap and window that v0.10.4 onward records. Output: a review page for TJ. The 8.7 kcal/mol window stands until then, and changes only on TJ's word.
- TS-finding tools from the sister project Eta-TSOpt; eta imports them when ready.
- **CREST**: CREST opt-in TS sampler in v0.10.0; CREST as a general fallback for all molecules (TJ Q-R2) in a later release.
- **v1.0.0**: the production command line (`run`, `validate`, `enumerate`, `hardware-check`, `cache-status`), a unified engine registry and API documentation.
- **v1.1.x**: an interactive GUI: a 3D builder for picking the keep, delete and alignment atoms, and an interactive viewer for reaction networks, Boltzmann distributions and imaginary modes.
- **v1.2.x–v1.6.x**: the HTE/C module (high-throughput experimentation and computation) for closed-shell chemistry: priority-gated catalyst and substrate library screening first, then automated reaction discovery. It builds on the conserved-core mapper, the engines and the v0.8.0 energetic span code. One minor version per stage:
  - **v1.2.x**: a `SuccessCriteria` schema that turns experimental targets (TOF, ee, dr) into energy cut-offs through the Eyring and Curtin–Hammett relations; energetic span priority nodes (TDI, TDTS) for cycles and linear pathways (Kozuch, S.; Shaik, S. *Acc. Chem. Res.* **2011**, *44*, 101–110, DOI: [`10.1021/ar1000956`](https://doi.org/10.1021/ar1000956));
  - **v1.3.x**: screening on declared mechanisms: library grafting onto the priority-node geometries, a fail-fast screening scheduler with VRAM-aware batching, and DFT promotion of the top candidates;
  - **v1.4.x**: automated discovery, first part: a deduplicating reaction-graph store, a reaction-chemistry classifier, and transition-state guesses routed by chemistry: GoFlow for organic steps (Galustian, L. et al. *Digital Discovery* **2025**, *4*, 3492–3501, DOI: [`10.1039/d5dd00283d`](https://doi.org/10.1039/d5dd00283d)) behind a separate-process adapter; and, for transition-metal and organocatalytic steps, eta's own clean-room implementations of the freezing string method (Behn, A. et al. *J. Chem. Phys.* **2011**, *135*, 224108, DOI: [`10.1063/1.3664901`](https://doi.org/10.1063/1.3664901)) and CI-NEB (Henkelman, G.; Uberuaga, B. P.; Jónsson, H. *J. Chem. Phys.* **2000**, *113*, 9901–9904, DOI: [`10.1063/1.1329672`](https://doi.org/10.1063/1.1329672)) on ML potentials, seeded from the conserved core;
  - **v1.5.x**: automated discovery, second part: transition-state confirmation (eta's P-RFO, with the Sella saddle-point optimiser as an optional extra: Hermes, E. D. et al. *J. Chem. Theory Comput.* **2022**, *18*, 6974–6988, DOI: [`10.1021/acs.jctc.2c00395`](https://doi.org/10.1021/acs.jctc.2c00395)), active-vector mode validation, eigenmode nudging and bidirectional IRC (Fukui, K. *J. Phys. Chem.* **1970**, *74*, 4161–4163, DOI: [`10.1021/j100717a029`](https://doi.org/10.1021/j100717a029); Gonzalez, C.; Schlegel, H. B. *J. Chem. Phys.* **1989**, *90*, 2154–2161, DOI: [`10.1063/1.456010`](https://doi.org/10.1063/1.456010)), closed into a loop that builds the multi-step reaction graph, with the job system that runs it;
  - **v1.6.x**: end-to-end benchmarks on the v0.10.x catalyst-family cases, one for organocatalysis and one for transition-metal catalysis.

Point releases (`v0.x.y`) are cut when hardware quirks or edge cases need a patch before the next milestone.

## 🙏 Acknowledgements

Eta-RxnCat is a clean-room rewrite inspired by:

- **The conserved-core transition-state model and `nMap`.** Mustard, T. J. L.; Wender, P. A.;
  Cheong, P. H.-Y. *ACS Catal.* **2015**, *5*, 1758–1763. DOI:
  [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e). The geometry of the bond-forming and
  bond-breaking atoms in catalytic transition states stays nearly invariant across diverse
  catalysts, so new catalysts and substrates can be mapped onto conserved cores.
- **[`Eta_Scripts`](https://github.com/tjmustard/Eta_Scripts)**, the original Eta code (tools for
  enhancing the efficiency of computational chemistry workflows), which with `nMap` pioneered
  Kabsch/quaternion subgraph alignment and ordered atom surgery (`keep`, `delete` and `alignment`
  atom lists).
- **The thesis where that code is also published.** Mustard, T. J. L. *Computational
  Investigations of Transition Metal Catalyses and Amorphous Metal Oxides: Accelerating Scientific
  Discovery Through Automation.* Ph.D. dissertation, Chemistry, Oregon State University, 2015.
  [ScholarsArchive@OSU](https://ir.library.oregonstate.edu/concern/graduate_thesis_or_dissertations/xp68kn058).

### References

The papers behind the methods, parameters and test oracles Eta-RxnCat uses, each with a line on
what it is used for. A detail not yet confirmed from the repository or the paper itself is marked
`(to check)`.

#### Core model

- Mustard, T. J. L.; Wender, P. A.; Cheong, P. H.-Y. Catalytic Efficiency Is a Function of How Rhodium(I) (5 + 2) Catalysts Accommodate a Conserved Substrate Transition State Geometry: Induced Fit Model for Explaining Transition Metal Catalysis. *ACS Catal.* **2015**, *5*,
  1758–1763. DOI: [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e). Used for: the
  conserved-core transition-state model the mapper builds on.

#### Methods and engines

- GFN2-xTB. Bannwarth, C.; Ehlert, S.; Grimme, S. GFN2-xTB—An Accurate and Broadly Parametrized Self-Consistent Tight-Binding Quantum Chemical Method with Multipole Electrostatics and Density-Dependent Dispersion Contributions. *J. Chem. Theory Comput.* **2019**, *15*, 1652–1671. DOI: [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176). Used for: the default
  tight-binding method of the `xtb_subprocess` engine, its recipes and its fixtures.
- xtb program package (its version banner names S. Grimme). Katbashev, A.; Stahn, M.; Rose, T.; Alizadeh, V.; Friede, M.; Plett, C.; Steinbach, P.; Ehlert, S. Overview on Building Blocks and Applications of Efficient and Robust Extended Tight Binding. *J. Phys. Chem. A* **2025**, *129*, 2667–2682. DOI: [`10.1021/acs.jpca.4c08263`](https://doi.org/10.1021/acs.jpca.4c08263). Used for: the xtb 6.8.0 binary the engine runs.
- GFN-FF. Spicher, S.; Grimme, S. Robust Atomistic Modeling of Materials, Organometallic, and Biochemical Systems. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665–15673. DOI: [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239). Used for: CREST's default method (`crest_method: gfnff`).
- ALPB implicit solvation. Ehlert, S.; Stahn, M.; Spicher, S.; Grimme, S. Robust and Efficient Implicit Solvation Model for Fast Semiempirical Methods. *J. Chem. Theory Comput.* **2021**, *17*, 4250–4261. DOI: [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471). Used
  for: solvation in the `xtb_subprocess` engine.
- MACE architecture. Batatia, I.; Kovacs, D. P.; Simm, G.; Ortner, C.; Csanyi, G. MACE: Higher Order Equivariant Message Passing Neural Networks for Fast and Accurate Force Fields. *Adv. Neural Inf. Process. Syst.* **2022**, *35*, 11423–11436. DOI: [`10.52202/068431-0830`](https://doi.org/10.52202/068431-0830). Used for:
  the model code behind the `mace` engine.
- MACE-MP-0 foundation model. Batatia, I. et al. A foundation model for atomistic materials chemistry. arXiv:[2401.00096](https://arxiv.org/abs/2401.00096) (2023; preprint, no journal reference).
  Used for: the pinned medium model of the `mace` engine.
- UMA models. Wood, B. et al. UMA: A Family of Universal Models for Atoms. *Adv. Neural Inf. Process. Syst.* **2025**, *38*, 143528–143564. DOI: [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310). Used for: the `uma-s-1p2p1` model of the `uma_direct` engine.
- OMol25 dataset. Levine, D. S. et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models. arXiv:[2505.08762](https://arxiv.org/abs/2505.08762) (2025; preprint, no journal reference). DOI: [`10.48550/arXiv.2505.08762`](https://doi.org/10.48550/arXiv.2505.08762). Used for: the
  `omol` task of the UMA engine and the training data of the eSEN OMol25 model.
- eSEN. Fu, X. et al. Learning Smooth and Expressive Interatomic Potentials for Physical Property Prediction. arXiv:[2502.12147](https://arxiv.org/abs/2502.12147) (2025; preprint, no journal reference). DOI: [`10.48550/arXiv.2502.12147`](https://doi.org/10.48550/arXiv.2502.12147). Used for: the
  `esen_omol25` engine's model architecture.
- PySCF. Sun, Q. et al. Recent developments in the PySCF program package. *J. Chem. Phys.* **2020**, *153*, 024109. DOI: [`10.1063/5.0006074`](https://doi.org/10.1063/5.0006074). Used for: the CPU DFT and
  Hartree–Fock backend of the `pyscf_gpu_cpu` engine.
- GPU4PySCF. Li, R.; Sun, Q.; Zhang, X.; Chan, G. K.-L. Introducing GPU-acceleration into the Python-based Simulations of Chemistry Framework. arXiv:[2407.09700](https://arxiv.org/abs/2407.09700) (2024); Wu, X. et al. Enhancing GPU-acceleration in the Python-based Simulations of Chemistry Framework. arXiv:[2404.09452](https://arxiv.org/abs/2404.09452) (2024). Both are preprints, listed in the GPU4PySCF README, with no journal reference. Used for: the CUDA
  backend of the `pyscf_gpu_cpu` engine.
- M06-2X density functional. Zhao, Y.; Truhlar, D. G. The M06 suite of density functionals for main group thermochemistry, thermochemical kinetics, noncovalent interactions, excited states, and transition elements: two new functionals and systematic testing of four M06-class functionals and 12 other functionals. *Theor. Chem. Acc.* **2008**, *120*, 215–241. DOI: [`10.1007/s00214-007-0310-x`](https://doi.org/10.1007/s00214-007-0310-x). Used
  for: the level of theory of the literature transition-state structures and the PySCF check of
  them.
- 6-31G(d) and 6-31G(d,p) basis sets. Hehre, W. J.; Ditchfield, R.; Pople, J. A. Self-Consistent Molecular Orbital Methods. XII. Further Extensions of Gaussian-Type Basis Sets for Use in Molecular Orbital Studies of Organic Molecules. *J. Chem. Phys.* **1972**, *56*, 2257–2261. DOI: [`10.1063/1.1677527`](https://doi.org/10.1063/1.1677527); Hariharan, P. C.; Pople, J. A. The Influence of Polarization Functions on Molecular Orbital Hydrogenation Energies. *Theor. Chim. Acta* **1973**, *28*, 213–222. DOI: [`10.1007/bf00533485`](https://doi.org/10.1007/bf00533485); Francl, M. M.; Pietro, W. J.; Hehre, W. J.; Binkley, J. S.; Gordon, M. S.; DeFrees, D. J. Self-Consistent Molecular Orbital Methods. XXIII. A Polarization-Type Basis Set for Second-Row Elements. *J. Chem. Phys.* **1982**, *77*, 3654–3665. DOI: [`10.1063/1.444267`](https://doi.org/10.1063/1.444267). Used for: the literature reference level and the B3LYP reference geometries.
- def2 basis sets, effective core potentials and fitting bases. Weigend, F.; Ahlrichs, R. Balanced Basis Sets of Split Valence, Triple Zeta Valence and Quadruple Zeta Valence Quality for H to Rn: Design and Assessment of Accuracy. *Phys. Chem. Chem. Phys.* **2005**, *7*, 3297. DOI: [`10.1039/b508541a`](https://doi.org/10.1039/b508541a); Andrae, D.; Häußermann, U.; Dolg, M.; Stoll, H.; Preuß, H. Energy-Adjusted ab Initio Pseudopotentials for the Second and Third Row Transition Elements. *Theor. Chim. Acta* **1990**, *77*, 123–141. DOI: [`10.1007/bf01114537`](https://doi.org/10.1007/bf01114537); Weigend, F. Accurate Coulomb-Fitting Basis Sets for H to Rn. *Phys. Chem. Chem. Phys.* **2006**, *8*, 1057. DOI: [`10.1039/b515623h`](https://doi.org/10.1039/b515623h). Used for: the engine's def2 ECP rule and density fitting,
  and the ωB97M-V/def2-TZVPD reference single points.
- Density fitting (resolution of the identity). Dunlap, B. I.; Connolly, J. W. D.; Sabin, J. R. On Some Approximations in Applications of Xα Theory. *J. Chem. Phys.* **1979**, *71*, 3396–3402. DOI: [`10.1063/1.438728`](https://doi.org/10.1063/1.438728). The fitting basis is the def2 entry's Weigend (2006) basis. Used for: the approximation in the energies of the PySCF engine, on by
  default (`density_fit`, with a keyed auxiliary basis).
- RDKit. Landrum, G. et al. *rdkit/rdkit*: 2026_09_3 (Q3 2026) Release. Zenodo, 2026. DOI: [`10.5281/zenodo.591637`](https://doi.org/10.5281/zenodo.591637) (concept DOI, which covers all versions). Used for: bond perception (`DetermineBonds`, `DetermineConnectivity`) in the mapper, conformer search, transition-state sampling and engines, and the covalent radii (× 1.3) of the graft close-contact rule and the `seed_clash` gate.
- SCF internal-stability analysis. Seeger, R.; Pople, J. A. Self-Consistent Molecular Orbital Methods. XVIII. Constraints and Stability in Hartree–Fock Theory. *J. Chem. Phys.* **1977**, *66*, 3045–3050. DOI: [`10.1063/1.434318`](https://doi.org/10.1063/1.434318). Used for: the mandatory stability gate of the PySCF engine after SCF convergence.
- ddCOSMO solvation. Lipparini, F.; Stamm, B.; Cancès, E.; Maday, Y.; Mennucci, B. Fast Domain Decomposition Algorithm for Continuum Solvation Models: Energy and First Derivatives. *J. Chem. Theory Comput.* **2013**, *9*, 3637–3648. DOI: [`10.1021/ct400280b`](https://doi.org/10.1021/ct400280b). Used for:
  implicit solvation in the PySCF engine.
- C-PCM and IEF-PCM solvation. Barone, V.; Cossi, M. Quantum Calculation of Molecular Energies and Energy Gradients in Solution by a Conductor Solvent Model. *J. Phys. Chem. A* **1998**, *102*, 1995–2001. DOI: [`10.1021/jp9716997`](https://doi.org/10.1021/jp9716997) (C-PCM); Cancès, E.; Mennucci, B.; Tomasi, J. A New Integral Equation Formalism for the Polarizable Continuum Model: Theoretical Background and Applications to Isotropic and Anisotropic Dielectrics. *J. Chem. Phys.* **1997**, *107*, 3032–3041. DOI: [`10.1063/1.474659`](https://doi.org/10.1063/1.474659) (IEF-PCM). Used for: implicit solvation in the PySCF engine.
- Minnesota Solvent Descriptor Database, <https://comp.chem.umn.edu/solvation/mnsddb.pdf>.
  Winget, P.; Dolney, D. M.; Giesen, D. J.; Cramer, C. J.; Truhlar, D. G. Version date July 9, 1999; updated June 6, 2010, May 22, 2021 (DMSO) and January 6, 2026 (water), as stated on the PDF's first page; cited by URL and version. Used for: the solvent dielectric constants of the PySCF
  engine.
- UFF force field. Rappe, A. K.; Casewit, C. J.; Colwell, K. S.; Goddard, W. A.; Skiff, W. M. UFF, a full periodic table force field for molecular mechanics and molecular dynamics simulations. *J. Am. Chem. Soc.* **1992**, *114*, 10024–10035. DOI: [`10.1021/ja00051a040`](https://doi.org/10.1021/ja00051a040). Used for: the
  `rdkit_ff` engine, and openconf's ranking.
- MMFF94 force field. Halgren, T. A. Merck Molecular Force Field. I. Basis, Form, Scope, Parameterization, and Performance of MMFF94. *J. Comput. Chem.* **1996**, *17*, 490–519. DOI: [`10.1002/(SICI)1096-987X(199604)17:5/6<490::AID-JCC1>3.0.CO;2-P`](https://doi.org/10.1002/%28SICI%291096-987X%28199604%2917%3A5%2F6%3C490%3A%3AAID-JCC1%3E3.0.CO%3B2-P). Used for:
  the `rdkit_ff` engine, and openconf's ranking.
- 3Dmol.js viewer. Rego, N.; Koes, D. 3Dmol.js: molecular visualization with WebGL. *Bioinformatics* **2015**, *31*, 1322–1324. DOI: [`10.1093/bioinformatics/btu829`](https://doi.org/10.1093/bioinformatics/btu829). Used for: the
  molecular views of the offline review bundle.
- Cytoscape.js graph library. Franz, M.; Lopes, C. T.; Huck, G.; Dong, Y.; Sumer, O.; Bader, G. D. Cytoscape.js: a graph theory library for visualisation and analysis. *Bioinformatics* **2016**, *32*, 309–311. DOI: [`10.1093/bioinformatics/btv557`](https://doi.org/10.1093/bioinformatics/btv557); Franz, M.; Lopes, C. T.; Fong, D.; Kucera, M.; Cheung, M.; Siper, M. C.; Huck, G.; Dong, Y.; Sumer, O.; Bader, G. D. Cytoscape.js 2023 update: a graph theory library for visualization and analysis. *Bioinformatics* **2023**, *39*, btad031. DOI: [`10.1093/bioinformatics/btad031`](https://doi.org/10.1093/bioinformatics/btad031). Used for: the
  reaction-network view of the offline review bundle (vendored Cytoscape.js 3.35.0).

#### Optimisation and transition-state search

- geomeTRIC and its TRIC coordinates. Wang, L.-P.; Song, C. Geometry optimization made simple with translation and rotation coordinates. *J. Chem. Phys.* **2016**, *144*, 214108. DOI: [`10.1063/1.4952956`](https://doi.org/10.1063/1.4952956). Used for: ground-state optimisation, constrained
  pre-relaxation and the transition-state cross-check.
- Banerjee, A.; Adams, N.; Simons, J.; Shepard, R. Search for stationary points on surfaces. *J. Phys. Chem.*
  **1985**, *89*, 52–57. DOI: [`10.1021/j100247a015`](https://doi.org/10.1021/j100247a015). Used for: the partitioned rational-function
  optimisation of the P-RFO transition-state search.
- Baker, J. An algorithm for the location of transition states. *J. Comput. Chem.* **1986**, *7*, 385–395. DOI: [`10.1002/jcc.540070402`](https://doi.org/10.1002/jcc.540070402). Used for: the P-RFO step and mode following.
- Bofill, J. M. Updated Hessian matrix and the restricted step method for locating transition structures. *J. Comput. Chem.* **1994**, *15*, 1–11. DOI: [`10.1002/jcc.540150102`](https://doi.org/10.1002/jcc.540150102). Used for: the Hessian update between exact refreshes.

#### Conformers and alignment

- ETKDG and ETKDGv3 conformer embedding. Riniker, S.; Landrum, G. A. Better Informed Distance Geometry: Using What We Know To Improve Conformation Generation. *J. Chem. Inf. Model.* **2015**, *55*, 2562–2574. DOI: [`10.1021/acs.jcim.5b00654`](https://doi.org/10.1021/acs.jcim.5b00654) (ETKDG); Wang, S.; Witek, J.; Landrum, G. A.; Riniker, S. Improving Conformer Generation for Small Rings and Macrocycles Based on Distance Geometry and Experimental Torsional-Angle Preferences. *J. Chem. Inf. Model.* **2020**, *60*, 2044–2058. DOI: [`10.1021/acs.jcim.0c00025`](https://doi.org/10.1021/acs.jcim.0c00025) (ETKDGv3). Used for: conformer search and transition-state sampling through RDKit.
- openconf. Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper. Used for: the conformer-search adapter (`eta_rxncat.conformers.openconf_sampler`) and the Cu transition-state example in `tests/e2e/data/openconf_cu/`.
- CREST. Pracht, P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller, F. CREST—A program for the exploration of low-energy molecular chemical space. *J. Chem. Phys.* **2024**, *160*, 114110. DOI: [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592). Used for: the CREST 3.0.2 binary (<https://github.com/crest-lab/crest>) behind the opt-in `sampler: crest`.
- CREST conformer search method. Pracht, P.; Bohle, F.; Grimme, S. Automated exploration of the low-energy chemical space with fast quantum chemical methods. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192. DOI: [`10.1039/C9CP06869D`](https://doi.org/10.1039/C9CP06869D). Used for: the conformer search that binary runs.
- CSD torsion rules. Guba, W.; Meyder, A.; Rarey, M.; Hert, J. Torsion Library Reloaded: A New Version of Expert-Derived SMARTS Rules for Assessing Conformations of Small Molecules. *J. Chem. Inf. Model.* **2016**, *56*, 1–5. DOI: [`10.1021/acs.jcim.5b00522`](https://doi.org/10.1021/acs.jcim.5b00522). Used for: the torsion library openconf samples with.
- MMFF94s. Halgren, T. A. MMFF VI. MMFF94s option for energy minimization studies. *J. Comput. Chem.* **1999**, *20*, 720–729. DOI: [`10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`](https://doi.org/10.1002/%28SICI%291096-987X%28199905%2920%3A7%3C720%3A%3AAID-JCC7%3E3.0.CO%3B2-X). Used for: the force field openconf can rank conformers with.
- Horn, B. K. P. Closed-form solution of absolute orientation using unit quaternions. *J. Opt. Soc. Am. A* **1987**, *4*, 629. DOI: [`10.1364/josaa.4.000629`](https://doi.org/10.1364/josaa.4.000629). Used for: the quaternion superposition of the conserved-core mapper.
- Kabsch superposition. Kabsch, W. A solution for the best rotation to relate two sets of vectors. *Acta Crystallogr. A* **1976**, *32*, 922–923. DOI: [`10.1107/s0567739476001873`](https://doi.org/10.1107/s0567739476001873). Used for:
  RMSD fits in conformer deduplication and transition-state sampling.
- Exact symmetry-corrected RMSD. Vásquez-Pérez, J. M. Fast Computation of Exact Symmetry-Corrected RMSD of Conformers. *J. Chem. Theory Comput.* **2026**, *22*, 6118–6127. DOI: [`10.1021/acs.jctc.6c00545`](https://doi.org/10.1021/acs.jctc.6c00545). Used for: the exact hierarchical node assignment behind `eta_rxncat.conformers.pairing`, written from the paper's published pseudocode only.
- RMSD lower bound from singular values. Mirsky, L. Symmetric gauge functions and unitarily invariant norms. *Q. J. Math.* **1960**, *11*, 50–59. DOI: [`10.1093/qmath/11.1.50`](https://doi.org/10.1093/qmath/11.1.50). Used for: the pre-filter that skips pairs the pairing could not merge (`eta_rxncat.conformers.pairing.rmsd_lower_bound`, ADR-0108).
- Permutation-invariant RMSD. Pracht, P. Conformational Pruning via the Permutation Invariant Root-Mean-Square Deviation of Atomic Positions. *J. Chem. Inf. Model.* **2025**, *65*, 4501–4511. DOI: [`10.1021/acs.jcim.4c02143`](https://doi.org/10.1021/acs.jcim.4c02143). Used for: the method behind the iRMSD program that runs as a test-only oracle (`tests/oracle/`); no code of it is read.
- Bursch, M.; Hansen, A.; Pracht, P.; Kohn, J. T.; Grimme, S. Theoretical study on conformational energies of transition metal complexes. *Phys. Chem. Chem. Phys.* **2021**, *23*, 287–299. DOI: [`10.1039/d0cp04696e`](https://doi.org/10.1039/d0cp04696e). Used for: the benchmark set checked, and rejected for want of a verifiable data licence, as a source of the pairing's hard cases (`tests/unit/conformers/data/pairing/SOURCES.md`).
- van der Waals radii. Bondi, A. van der Waals Volumes and Radii. *J. Phys. Chem.* **1964**, *68*, 441–451. DOI: [`10.1021/j100785a001`](https://doi.org/10.1021/j100785a001). Used for: the radii (RDKit's `GetRvdw`, Bondi-type values) of the strict contact test that keeps a CF3 or CCl3 in contact compared in conformer deduplication (`eta_rxncat.conformers.pairing`, ADR-0105).

#### Thermochemistry

- Grimme, S. Supramolecular binding thermodynamics by dispersion-corrected density functional theory. *Chem. Eur. J.* **2012**, *18*, 9955–9964. DOI: [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). Used for: the quasi-RRHO vibrational entropy.
- Eckart frame conditions. Eckart, C. Some studies concerning rotating axes and polyatomic molecules. *Phys. Rev.* **1935**, *47*, 552–558. DOI: [`10.1103/physrev.47.552`](https://doi.org/10.1103/physrev.47.552). Used
  for: projecting rigid motions out of the vibrational analysis.
- CODATA 2018 recommended physical constants. Tiesinga, E.; Mohr, P. J.; Newell, D. B.; Taylor, B. N. CODATA recommended values of the fundamental physical constants: 2018. *Rev. Mod. Phys.* **2021**, *93*, 025010. DOI: [`10.1103/revmodphys.93.025010`](https://doi.org/10.1103/revmodphys.93.025010). Used for: the unit conversions and constants of the engines and thermochemistry.

#### Energetic span model

Basis of the v0.8.0 energetic span analyzer.

- Kozuch, S.; Shaik, S. How to Conceptualize Catalytic Cycles? The Energetic Span Model. *Acc.
  Chem. Res.* **2011**, *44*, 101–110. DOI:
  [`10.1021/ar1000956`](https://doi.org/10.1021/ar1000956). Used for: the turnover-frequency,
  energetic span and degree-of-TOF-control equations and a worked cycle.
- Uhe, A.; Kozuch, S.; Shaik, S. Automatic Analysis of Computed Catalytic Cycles. *J. Comput.
  Chem.* **2011**, *32*, 978–985. DOI: [`10.1002/jcc.21669`](https://doi.org/10.1002/jcc.21669).
  Used for: the same model in step-paired indexing and two worked cycles.
- Kozuch, S.; Martin, J. M. L. The Rate-Determining Step is Dead. Long Live the Rate-Determining
  State! *ChemPhysChem* **2011**, *12*, 1413–1418. DOI:
  [`10.1002/cphc.201100137`](https://doi.org/10.1002/cphc.201100137). Used for: the three-step
  energetic span expression.
- Singh, S.; Sunoj, R. B. Mechanism and Origin of Enantioselectivity in Nickel Catalyzed
  Alkyl-Alkyl Suzuki Coupling Reaction. *J. Phys. Chem. A* **2019**, *123*, 6701–6710.
  DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284). Used for: an energetic
  span cross-check.

#### Test oracles and fixtures

- Liu, F.; Paton, R. S.; Kim, S.; Liang, Y.; Houk, K. N. Diels-Alder Reactivities of Strained and
  Unstrained Cycloalkenes with Normal and Inverse-Electron-Demand Dienes: Activation Barriers and
  Distortion/Interaction Analysis. *J. Am. Chem. Soc.* **2013**, *135*, 15642–15649. DOI: [`10.1021/ja408437u`](https://doi.org/10.1021/ja408437u). Used for: the printed
  energies, barrier references and selectivities of the Tier 1 to 4 Diels–Alder cases. The structures are
  eta's own since v0.10.7 (`tests/e2e/data/structures/RECIPE.md`).
- Paton, R. S.; Kim, S.; Ross, A. G.; Danishefsky, S. J.; Houk, K. N. Experimental Diels–Alder
  Reactivities of Cycloalkenones and Cyclic Dienes Explained through Transition-State Distortion
  Energies. *Angew. Chem. Int. Ed.* **2011**, *50*, 10366–10368. DOI:
  [`10.1002/anie.201103998`](https://doi.org/10.1002/anie.201103998). Used for: the printed
  energies behind the N4 transition-state reference. Its two structures were withdrawn from the current version
  on 2026-12-14, because no licence was found for the supporting information; the tags v0.5.0 to
  v0.10.6 still hold them.
  Since the history rewrite of 2027-01-01 they don't: old releases keep their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids.
- Cheong, P. H.-Y.; Houk, K. N. Origins of Selectivities in Proline-Catalyzed α-Aminoxylations. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913. DOI:
  [`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746). Used for: the printed
  energies, barrier references and selectivities of the Tier 5 proline and dimethylamine cases, which
  the Tier 5 plans test. The structures are eta's own since v0.10.7
  (`tests/e2e/data/structures/RECIPE.md`).
- Falcone, B. N.; Grayson, M. N. Understanding the mechanism of the chiral phosphoric
  acid-catalyzed aza-Cope rearrangement. *Org. Biomol. Chem.* **2021**, *19*, 3656–3664. DOI:
  [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a). Used for: the structures (supplied by
  the user, not in the repository), energies and literature values of the
  chiral-phosphoric-acid 2-aza-Cope case study (v0.10.1), against
  which Eta-RxnCat's own UMA and GFN2 values are compared.
- Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. Unveiling the Chemo- and Stereoselectivities of
  NHC-Catalyzed Reactions of an Aliphatic Ester with Aminochalcone. *J. Org. Chem.* **2020**, *85*,
  8437–8446. DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769). Used for:
  the structures, energies and literature values of the N-heterocyclic-carbene Michael-addition
  case study (v0.10.2), against which Eta-RxnCat's own UMA and GFN2 values are compared.
- Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*,
  6506–6510. DOI: [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620). Used for: the
  experiment behind the v0.10.2 case's measured ee (the reaction the 2020 study computes).
- Martínez, J. P.; Trzaskowski, B. Olefin Metathesis Catalyzed by a Hoveyda–Grubbs-like Complex
  Chelated to Bis(2-mercaptoimidazolyl) Methane: A Predictive DFT Study. *J. Phys. Chem. A*
  **2022**, *126*, 720–732. DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336).
  Used for: the structures, energies and literature values of the ruthenium [2+2] case study
  (v0.10.3), against which Eta-RxnCat's own UMA and GFN2 values are compared. Its SI PDF has its own
  record, DOI: [`10.1021/acs.jpca.1c09336.s001`](https://doi.org/10.1021/acs.jpca.1c09336.s001)
  (the case's `SOURCES.md` states its licence).
- Peschek, N.; Wannowius, K.-J.; Plenio, H. The Initiation Reaction of Hoveyda–Grubbs Complexes
  with Ethene. *ACS Catal.* **2019**, *9*, 951–959. DOI:
  [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445). Used for: background of
  the v0.10.3 case; no data is taken from it.
- Hay, P. J.; Wadt, W. R. Ab initio effective core potentials for molecular calculations.
  Potentials for K to Au including the outermost core orbitals. *J. Chem. Phys.* **1985**, *82*,
  299–310. DOI: [`10.1063/1.448975`](https://doi.org/10.1063/1.448975). Used for: the effective core
  potential of the ruthenium basis sets of the v0.10.3 case's literature level.
- Goerigk, L.; Grimme, S. A thorough benchmark of density functional methods for general main group
  thermochemistry, kinetics, and noncovalent interactions. *Phys. Chem. Chem. Phys.* **2011**, *13*,
  6670. DOI: [`10.1039/c0cp02984j`](https://doi.org/10.1039/c0cp02984j). Used for: the
  dispersion-corrected functional level of the v0.10.3 case's literature geometries.
- Tannor, D. J.; Marten, B.; Murphy, R.; Friesner, R. A.; Sitkoff, D.; Nicholls, A.; Honig, B.;
  Ringnalda, M.; Goddard, W. A. Accurate First Principles Calculation of Molecular Charge
  Distributions and Solvation Energies from Ab Initio Quantum Mechanics and Continuum Dielectric
  Theory. *J. Am. Chem. Soc.* **1994**, *116*, 11875–11882. DOI:
  [`10.1021/ja00105a030`](https://doi.org/10.1021/ja00105a030). Used for: the Poisson–Boltzmann
  solvation model of the v0.10.3 case's literature free energies.
- Marten, B.; Kim, K.; Cortis, C.; Friesner, R. A.; Murphy, R. B.; Ringnalda, M. N.; Sitkoff, D.;
  Honig, B. New Model for Calculation of Solvation Free Energies: Correction of Self-Consistent
  Reaction Field Continuum Dielectric Theory for Short-Range Hydrogen-Bonding Effects. *J. Phys.
  Chem.* **1996**, *100*, 11775–11788. DOI:
  [`10.1021/jp953087x`](https://doi.org/10.1021/jp953087x). Used for: the same solvation model.
- Bochevarov, A. D.; Harder, E.; Hughes, T. F.; Greenwood, J. R.; Braden, D. A.; Philipp, D. M.;
  Rinaldo, D.; Halls, M. D.; Zhang, J.; Friesner, R. A. Jaguar: A high-performance quantum
  chemistry software program with strengths in life and materials sciences. *Int. J. Quantum Chem.*
  **2013**, *113*, 2110–2142. DOI: [`10.1002/qua.24481`](https://doi.org/10.1002/qua.24481). Used
  for: the program of the v0.10.3 case's literature calculations.
- Parthiban, S.; de Oliveira, G.; Martin, J. M. L. Benchmark ab Initio Energy Profiles for the
  Gas-Phase SN2 Reactions Y⁻ + CH₃X → CH₃Y + X⁻ (X,Y = F,Cl,Br). Validation of Hybrid DFT Methods.
  *J. Phys. Chem. A* **2001**, *105*, 895–904. DOI:
  [`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000). Used for: the printed central barrier
  (13.61 kcal/mol, bottom-of-the-well) that the charged S_N2 benchmark E2E (v0.10.5) gates
  Eta-RxnCat's own UMA barrier against; no coordinate is taken from it.
- Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. Density Functional
  Theory-Inspired Design of Ir/P,S-Catalysts for Asymmetric Hydrogenation of Olefins.
  *Organometallics* **2021**, *40*, 3424–3435. DOI:
  [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450). Used for: the
  structures, energies and derived values of the iridium hydrogenation case study (v0.10.6),
  against which Eta-RxnCat's own UMA values are compared. Its SI coordinate file has its own record,
  DOI: [`10.1021/acs.organomet.1c00450.s001`](https://doi.org/10.1021/acs.organomet.1c00450.s001)
  (the case's `SOURCES.md` states its licence).
- Wang, J. et al. *Nat. Commun.* **2020**, *11*, 5527. DOI:
  [`10.1038/s41467-020-19294-8`](https://doi.org/10.1038/s41467-020-19294-8). Used for: the other
  candidate considered for the v0.10.1 case when it was planned; no data is taken from it.
- B3LYP functional. Becke, A. D. Density-functional thermochemistry. III. The role of exact exchange. *J. Chem. Phys.* **1993**, *98*, 5648–5652. DOI: [`10.1063/1.464913`](https://doi.org/10.1063/1.464913); Lee, C.; Yang, W.; Parr, R. G. Development of the Colle-Salvetti correlation-energy formula into a functional of the electron density. *Phys. Rev. B* **1988**, *37*, 785–789. DOI: [`10.1103/physrevb.37.785`](https://doi.org/10.1103/physrevb.37.785); Stephens, P. J.; Devlin, F. J.; Chabalowski, C. F.; Frisch, M. J. Ab initio calculation of vibrational absorption and circular dichroism spectra using density functional force fields. *J. Phys. Chem.* **1994**, *98*, 11623–11627. DOI: [`10.1021/j100096a001`](https://doi.org/10.1021/j100096a001). Used for:
  the geometries and thermal corrections of the v0.3.0 reference values.
- ωB97M-V functional (with VV10 nonlocal correlation). Mardirossian, N.; Head-Gordon, M. ωB97M-V: A combinatorially optimized, range-separated hybrid, meta-GGA density functional with VV10 nonlocal correlation. *J. Chem. Phys.* **2016**, *144*, 214110. DOI: [`10.1063/1.4952647`](https://doi.org/10.1063/1.4952647); Vydrov, O. A.; Van Voorhis, T. Nonlocal van der Waals density functional: The simpler the better. *J. Chem. Phys.* **2010**, *133*, 244103. DOI: [`10.1063/1.3521275`](https://doi.org/10.1063/1.3521275). Used for: the gating single points of the v0.3.0 reference values.

## 📄 License

The Eta-RxnCat core is released under the MIT licence (see `LICENSE`).

- **MIT core.** The code in this repository, and every package the core install depends on, is
  MIT, BSD or an equivalent permissive licence. Every core dependency must resolve to an SPDX id on
  the allow-list in `pyproject.toml` (`MIT`, `BSD`, `Apache-2.0`, `ISC`, `PSF`, `Zlib`, `CC0-1.0`,
  `BSL-1.0` and close variants). Since v0.3.0 the core install has no exception: `geometric`
  1.1.1 (BSD 3-clause Non-AI) moved to the optional `opt-geometric` extra, with a version-pinned
  exemption there.
- **Copyleft only in optional engine extras.** The optional engine extras (`gpu`, `mlip-mace`,
  `mlip-uma`) may pull in NVIDIA CUDA wheels and copyleft or off-list packages, such as `ase`. You
  download these yourself when you install an extra. Each one is a version-pinned, per-extra
  exemption. Engines like these can be replaced by a new engine later, but the core stays
  permissive.
- **External programs and model weights** are downloaded by the user and never shipped: the xtb
  binary (LGPL-3.0, run only as a separate process), the MACE-MP-0 weights (MIT), and the UMA and
  OMol25 eSEN weights (FAIR Chemistry License v1, gated). Each is listed in
  `docs/licence-inventory.md` with the decision that allows it.
- **Nothing copyleft in the repository.** Eta-RxnCat never vendors, copies or imports copyleft
  code. Tests enforce this.

Copyright (c) 2026 Thomas J. L. Mustard Ph.D.
