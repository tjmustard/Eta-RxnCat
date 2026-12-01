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
- a quality point release: integration tests at the module seams and known-issue fixes (v0.7.1).

<p align="center">
    <a href="https://github.com/tjmustard/Eta-RxnCat/releases/latest"><img src="https://img.shields.io/badge/release-v0.7.1-blue" alt="Latest Release"/></a>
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
those transition states, falls back through ranked templates and writes a run's review bundle.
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
    [support record](docs/prd/v0.2.0/evidence/pyscf-gpu-support.json) shows correct (the class
    does not include `cartesian_basis`); elsewhere the Hessian is a finite difference of analytic
    gradients. Across the four test cases, GPU energies match CPU to ≤ 2e-7 Eh;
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
  1e-4 Eh where Liu prints one; TJ confirmed the transcriptions.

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
  (+4.273 and +1.849 kcal/mol); TJ confirmed the transcriptions.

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

## ⚡ Installation

Eta-RxnCat uses [`uv`](https://docs.astral.sh/uv/). It declares Python 3.11–3.13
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
> [`docs/licence-inventory.md`](docs/licence-inventory.md).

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

### Planned, not yet built

The full plan is `PRDs/Eta-RxnCat_Living_Master_Plan.md`.

- **v0.8.0**: the catalytic-cycle orchestrator and the energetic span model: a priority-ordered scheduler with crash recovery and incremental stages, refinement from xTB or ML potentials to DFT (including DFT transition-state refinement), the energetic span model (TOF, TDI, TDTS), geomeTRIC moved into its own process, and a read-only reaction-network view on the review page.
- **v0.9.0**: covalent topology audit, CSV/JSON summary reports and the five-tier human-fixture E2E harness.
- **v0.10.x**: catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page. Each family's case is chosen at planning from these published studies:
  - **v0.10.1**: organocatalysis, plus the case-study harness and the literature-value policy: Wang, J. et al. *Nat. Commun.* **2020**, *11*, 5527, DOI: [`10.1038/s41467-020-19294-8`](https://doi.org/10.1038/s41467-020-19294-8); Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656–3664, DOI: [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a);
  - **v0.10.2**: NHC: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); Yu, Y. et al. *J. Phys. Chem. A* **2025**, *129*, 10507–10515, DOI: [`10.1021/acs.jpca.5c06433`](https://doi.org/10.1021/acs.jpca.5c06433);
  - **v0.10.3**: Ru: Peschek, N.; Wannowius, K.-J.; Plenio, H. *ACS Catal.* **2019**, *9*, 951–959, DOI: [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445); Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336);
  - **v0.10.4**: Pd, where charged-species support lands: Melvin, P. R. et al. *Organometallics* **2017**, *36*, 3664–3675, DOI: [`10.1021/acs.organomet.7b00642`](https://doi.org/10.1021/acs.organomet.7b00642); and, as a reference only, with no data taken from it, Kim, S.-T.; Kim, S.; Baik, M.-H. *Chem. Sci.* **2020**, *11*, 1017–1025, DOI: [`10.1039/c9sc03095f`](https://doi.org/10.1039/c9sc03095f);
  - **v0.10.5**: Rh/Ir: Faiges, J. et al. *Organometallics* **2021**, *40*, 3424–3435, DOI: [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450); Borràs, C. et al. *Organometallics* **2015**, *34*, 5321–5334, DOI: [`10.1021/acs.organomet.5b00790`](https://doi.org/10.1021/acs.organomet.5b00790);
  - **v0.10.6**: Ni (stretch): Singh, S.; Sunoj, R. B. *J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284); Zhang, C.-S. et al. *Chem. Sci.* **2022**, *13*, 3728–3739, DOI: [`10.1039/d1sc05605k`](https://doi.org/10.1039/d1sc05605k).
- **v1.0.0**: the production command line (`run`, `validate`, `enumerate`, `hardware-check`, `cache-status`), a unified engine registry and API documentation.
- **v1.1.x**: an interactive GUI: a 3D builder for picking the keep, delete and alignment atoms, and an interactive viewer for reaction networks, Boltzmann distributions and imaginary modes.
- **v1.2.x–v1.6.x**: the HTE/C module (high-throughput experimentation and computation): automated reaction discovery and priority-gated catalyst and substrate library screening, built on the conserved-core mapper, the engines and the v0.8.0 energetic span code. One minor version per stage:
  - **v1.2.x**: a `SuccessCriteria` schema that turns experimental targets (TOF, ee, dr) into energy cut-offs through the Eyring and Curtin–Hammett relations; energetic span priority nodes (TDI, TDTS, SDTS; Kozuch, S.; Shaik, S. *Acc. Chem. Res.* **2011**, *44*, 101–110, DOI: [`10.1021/ar1000956`](https://doi.org/10.1021/ar1000956)); a deduplicating reaction-graph store;
  - **v1.3.x**: a reaction-chemistry classifier, then transition-state guesses routed by chemistry: generative models for organic steps, GoFlow (Galustian, L. et al. *Digital Discovery* **2025**, *4*, 3492–3501, DOI: [`10.1039/d5dd00283d`](https://doi.org/10.1039/d5dd00283d)) and React-OT (Duan, C. et al. *Nat. Mach. Intell.* **2025**, *7*, 615–626, DOI: [`10.1038/s42256-025-01010-0`](https://doi.org/10.1038/s42256-025-01010-0)); and, for transition-metal and organocatalytic steps, the freezing string method (Behn, A. et al. *J. Chem. Phys.* **2011**, *135*, 224108, DOI: [`10.1063/1.3664901`](https://doi.org/10.1063/1.3664901)) and CI-NEB (Henkelman, G.; Uberuaga, B. P.; Jónsson, H. *J. Chem. Phys.* **2000**, *113*, 9901–9904, DOI: [`10.1063/1.1329672`](https://doi.org/10.1063/1.1329672)) on ML potentials, seeded from the conserved core; all behind separate-process adapters;
  - **v1.4.x**: transition-state confirmation with the Sella saddle-point optimiser (Hermes, E. D. et al. *J. Chem. Theory Comput.* **2022**, *18*, 6974–6988, DOI: [`10.1021/acs.jctc.2c00395`](https://doi.org/10.1021/acs.jctc.2c00395)), active-vector mode validation, eigenmode nudging and bidirectional IRC (Fukui, K. *J. Phys. Chem.* **1970**, *74*, 4161–4163, DOI: [`10.1021/j100717a029`](https://doi.org/10.1021/j100717a029); Gonzalez, C.; Schlegel, H. B. *J. Chem. Phys.* **1989**, *90*, 2154–2161, DOI: [`10.1063/1.456010`](https://doi.org/10.1063/1.456010)), closed into a loop that builds the multi-step reaction graph;
  - **v1.5.x**: library grafting onto the priority-node geometries, a fail-fast screening scheduler with VRAM-aware batching, and DFT promotion of the top candidates;
  - **v1.6.x**: end-to-end benchmarks, one for organocatalysis and one for transition-metal catalysis.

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
