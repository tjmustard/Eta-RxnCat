---
intent: 'Add the five Eta-RxnCat v0.2.0 potential engines (RDKit FF, xtb subprocess, MACE, UMA direct, PySCF/GPU4PySCF) behind one engine interface that returns energies, forces and Hessians in atomic units for an explicit-charge, explicit-spin MolecularState.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0001, ADR-0003, ADR-0008, ADR-0009, ADR-0010, ADR-0013, ADR-0014]
---

# SuperPRD: Eta-RxnCat v0.2.0 — Clean-Room Potentials

> **Status: draft complete, for red team.** **TJ** marks a decision TJ made, and it is quoted.
> **Architect default** marks a low-stakes call the architect made without asking; later stages
> may challenge it.

## Intent

v0.2.0 is the second of ten versions. It gives Eta-RxnCat its first ways to compute a potential
energy surface: one engine interface and five engines behind it. Every later version (conformers,
optimizers, TS search, orchestrator) calls these engines. v0.2.0 does not optimize, search or
schedule anything. It evaluates one structure at a time.

## 1. Introduction & Goals

**Problem.** v0.1.0 built the data contracts (`MolecularState`, `StageConfig`, `EngineIdentity`)
and a cache keyed by engine identity, but no engine. Nothing in the repo can yet compute an
energy.

**Solution overview.** The authoritative plan's v0.2.0 entry (`PRDs/Eta-RxnCat_Living_Master_Plan.md`,
lines 33–37) lists three PRs:
- **PR #4:** `RDKitFFEngine` (UFF/MMFF94) and a process-isolated `XTBSubprocessEngine`
  (GFN2-xTB with ALPB solvation).
- **PR #5:** `MACEEngine` and a clean-room `UMADirectEngine` (`uma-s-1.2.1` with the `omol`
  task, charge and spin multiplicity, "bypassing `ASE`").
- **PR #6:** `PySCFEngine` with GPU4PySCF dispatch, ddCOSMO/PCM solvation, an SCF escalation
  ladder ("DIIS -> level-shift/SOSCF -> small-basis `project_dm_nr2nr` projection") and
  "automatic CPU DF-KS fallback above VRAM threshold".

All five sit behind one interface. It takes a `MolecularState` and returns a `PotentialResult`:
energy, forces and, on request, a Hessian, in atomic units, together with the `EngineIdentity`
the v0.1.0 cache key needs.

**Audience.** TJ, and the agents that build v0.3.0+ on these engines. The runtime host is this
machine: an RTX 5060 Ti (CC 12.0, 7.52 GiB visible to torch, budget 6,979,321,856 B per
ADR-0008). CPU-only hosts, CI included, are supported.

**Inputs.**
- `PRDs/Eta-RxnCat_Living_Master_Plan.md`. Authoritative (TJ, Q1 of v0.1.0).
- `PRDs/Eta-RxnCat-v0.2.0.zip`, reference only (TJ, v0.1.0 Q2). It has 26 files. Compared
  with the v0.1.0 reference, it adds `engines/{__init__,base,rdkit_xtb,mlip,pyscf_engine}.py`
  and `tests/unit/test_engines_v020.py`, and bumps the version to 0.2.0. It does not include
  the v0.1.0 starter's `.github/` or `.gitignore`. Its `core/`, `store/` and
  `utils/hw_probe.py` are byte-identical to the v0.1.0 starter. Its plan copy is the older
  variant (PD-006).
- What v0.1.0 built, at `e8b16de`: `missions/release-0.1.0/SPEC.md`, `src/eta_rxncat/`,
  `spec/compiled/architecture.yml`, `AGENTS.md` (project rules), and ADR-0001 to ADR-0015
  (all PROPOSED).

**TJ's decisions that bind v0.2.0, quoted** (from the lead's handoff,
`<queue-item>`):
- "The living master plan + start with V0.1.0 then V0.2.0 and so on till V1.0.0. Zips should be
  unpacked in repo as needed in appropriate sub directories."
- v0.1.0 Q1 "A": the PRDs/ plan is authoritative, and the zip copies are reference only.
- v0.1.0 Q2: "B use it as reference only. Keep a list of the discrepancies so that if needed, we
  can go through each of them and fix any issues that arise."
- "Also want to build a list of discrepancies between the master plan and the ziped files.
  Example the 60 atom test for v0.1.0"
- "Build, install, and run these autonomously as to move on to the next step/question."
- **Licence policy** (14:57Z): "I would prefer to keep ASE out as it would be a major core
  dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for
  DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later.
  But the core remains." And (14:59Z): "It's fine that the engine MACE pulls in ASE just not the
  core."
- Author everywhere: "Thomas J. L. Mustard Ph.D." Never push. `PRDs/` untouched. HACF stays at
  v0.6.0.

## 2. Confidence Mandate

**Score: 8/10.**

**Derived by reading, so not asked:**
- **Delta mode.** The ledger has five nodes. The blast radius is in §5.
- **Engine tags are frozen** by v0.1.0 (ADR-0001): `rdkit_ff`, `xtb_subprocess`, `mace`,
  `uma_direct`, `pyscf_gpu_cpu`. Engines use exactly these tags in `EngineIdentity.name`.
- **`PotentialResult` is defined by v0.2.0** (ADR-0009: "defined by their consuming versions").
  The plan's architecture lists it under `core/` as a data contract, with no engine imports.
- **Solvation pairing is already enforced** by `StageConfig`: `ddcosmo`/`pcm` only with
  `pyscf_gpu_cpu`, and `alpb` only with `xtb_subprocess`.
- **The VRAM budget** is `hw_probe.vram_budget_bytes`, which is min(6.5 GiB, total) (ADR-0008).
  PySCF's GPU/CPU choice uses that function and no second figure.
- **Licence.** TJ's 14:57Z/14:59Z policy says engines may depend on copyleft code, provided it
  is optional and replaceable and the core never imports it. The v0.1.0 per-profile licence gate
  (ADR-0013, ADR-0014) and the AST import ban already enforce this. v0.2.0 extends them and
  never bypasses them.
- **Host facts checked at draft time, 2026-11-22.** These are facts a command answers, so the
  builder re-checks each one and stops and reports if it differs:
  - `xtb` and `crest` are **not on PATH**.
  - There is **no Hugging Face token** on the host: `<home>/.cache/huggingface/token` is absent and
    `HF_TOKEN` is unset.
  - The extras (`gpu`, `mlip-mace`, `mlip-uma`) are **not installed** in `.venv` or
    `.venv-runtime`.
  - Installed and permissive: `pyscf` 2.15.1 (Apache-2.0), `rdkit` 2026.9.2 (BSD-3-Clause),
    `geometric` 1.1.1 (ADR-0011 exemption).
  - The codegraph backend is `unsupported` (backend `none`), so code locations below come
    from grep.

**Decided by TJ, asked one at a time through `<seat>`, depth-first:**
1. **DECIDED: what counts as done (PD-006).** TJ: "C both". Row
   `<queue-item>`. The rest is the operator's restatement, not TJ's
   words: adopt the zip copy's three done criteria (#4, #5, #6) **and** the internal checks
   (analytic vs FD gradients and Hessians, GPU vs CPU agreement, escalation-ladder SCF
   recovery). "Reference outputs" means the upstream library's own API on the same input,
   including charged and open-shell organometallics. Literature benchmarks are out of scope.
   See §5 "Acceptance".
2. **DECIDED: engines that cannot represent charge or spin refuse.** TJ: "A". Row
   `<queue-item>`. Operator's restatement: "MACE-MP-0 and RDKit
   accept only states they can represent (MACE-MP-0: charge 0, multiplicity 1). Anything else
   raises EngineInputError naming the engine, charge and multiplicity. UMA meets PR #5's
   charged/open-shell criterion. MACE is accepted on neutral closed-shell cases plus a refusal
   proof."
   - *Architect default for RDKit's "can represent":* multiplicity 1 only. The total charge
     must be reproduced by RDKit's bond and formal-charge perception given that charge
     (`rdDetermineBonds.DetermineBonds(mol, charge=state.charge)`). If perception fails, or
     the parameterization fails (no UFF/MMFF type), the engine raises `EngineInputError`. It
     never falls back to coordinates-only terms, as the starter does.
3. **DECIDED: UMA weights access.** TJ: "A If that fails we can do B". Checked 2026-11-22 via `https://huggingface.co/api/models/facebook/UMA`:
   `gated: manual`, `license: other`. The checkpoint for the plan's `uma-s-1.2.1` is
   `checkpoints/uma-s-1p2p1.pt`. This host had no token. Row
   `<queue-item>`.
   - **Primary (A):** TJ requests access and logs in on the host. The weights come through
     fairchem's own download path.
   - **Fallback (B):** TJ downloads `uma-s-1p2p1.pt` to a local path outside the repo, and the
     engine loads it from there. The engine supports both ("Build the engine to support
     both", per the operator's restatement).
   - The team builds now. "v0.2.0 is not accepted until the UMA run passes" (operator's
     restatement). The operator tells the lead when the token is on the host. *Recommended:* TJ provides access once (a token in
   `<home>/.cache/huggingface/token`, outside the repo). Until then, the UMA acceptance run is a
   blocked finding, not a skip.

**Architect defaults, not asked:**
- **xtb provisioning.** The official `xtb` release binary (LGPL-3.0) is downloaded to a
  user-local path outside the repo, not vendored. The engine finds it through an explicit path,
  else `ETA_RXNCAT_XTB`, else `PATH`. This follows TJ's autonomy rule. Tests that need it are
  marked `xtb` and are skipped where it is absent (in CI, for example).
- **Hessians.** Analytic where the engine has one (PySCF, `xtb --hess`). Otherwise central
  finite differences of the engine's own forces, with a documented step.
- **MACE model.** The starter's MACE-MP-0 "medium". The builder confirms the weights' licence
  and stops and reports if it is not permissive.

## 3. Scope

### In scope (v0.2.0 only)
- Unpack `PRDs/Eta-RxnCat-v0.2.0.zip` into `docs/prd/v0.2.0/` (the builder's first slice) and
  create `docs/prd/v0.2.0/DISCREPANCIES.md` (TJ, v0.1.0 Q2).
- Confirm the v0.2.0 rows of `docs/prd/PLAN_DISCREPANCIES.md` (PD-006 and the zip-hash row), and
  record TJ's decision on PD-006 there.
- `PotentialResult` in `eta_rxncat.core` (data only).
- `eta_rxncat.engines`: the engine protocol, the typed error contract, and the five engines.
- Each engine reports its `EngineIdentity` (tag, installed version, model weights id), so the
  v0.1.0 `build_stage_key` can key its results.
- Real runs on this host: every engine, GPU paths included, per TJ's autonomy rule.
- Pytest markers for engine tests that need optional pieces (`gpu`, `xtb`, `mlip_mace`,
  `mlip_uma`). Without that piece, they skip with a stated reason in unit and CI runs.
  Acceptance runs are not skippable (architect default, consistent with TJ's autonomy rule).
- Licence gate and AST import ban extended to cover the new engine modules.

### Out of scope (explicitly)
- Geometry optimization, conformer search, Boltzmann averaging (v0.3.0).
- Mapping, TS search, frequency analysis and thermochemistry (v0.4.0–v0.5.0). The Hessian is
  returned raw. No frequencies, no projection, no qRRHO.
- Calling engines from a graph or a scheduler, and writing engine results into the store (the
  orchestrator, v0.8.0). v0.2.0 only provides the `EngineIdentity` a key needs.
- A `build_engine` registry and any new CLI command (v1.0.0, PD-012).
- `crest`, `g-xTB`, ORCA or any engine not in PRs #4–#6.
- MACE and UMA in one process. ADR-0010 keeps the `mlip-mace` and `mlip-uma` extras mutually
  exclusive.
- Accuracy against literature or experiment (TJ, Q1: "Literature benchmarks are out of scope").
- The v0.1.0 carry-forwards that v0.2.0 does not touch:
  - store `open_timeout_s=inf` → `OverflowError`;
  - an existing store's open waiting behind a writer (v0.8.0);
  - CI disk for cu128;
  - cuTENSOR (performance only).
- Vendoring, copying or deriving any copyleft code into the repo. Importing `ase` or any
  copyleft-exempt package from `src/eta_rxncat/`.
- Editing `PRDs/`. Pushing. Upgrading HACF.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a later-version developer, I want one engine interface so that callers never special-case an engine. | Every engine exposes its `EngineIdentity` and `evaluate(state, *, forces: bool, hessian: bool) -> PotentialResult`. Importing `eta_rxncat.engines` on the base install (no extras, no xtb) succeeds. Constructing an engine whose extra, binary or weights are missing raises `EngineUnavailableError` naming what is missing and the install command. | P0 |
| US-002 | As a later-version developer, I want results in one unit system with explicit names so that eV/Å and kcal/mol never leak out of an engine. | `PotentialResult` holds energy (Hartree), forces (−∂E/∂x, Hartree/Bohr, N×3), optional Hessian (Hartree/Bohr², 3N×3N, symmetric to 1e-8), the `EngineIdentity`, the device, wall time and the SCF recovery steps. It is a strict core model (ADR-0003): finite floats, shape-checked, `extra=forbid`. | P0 |
| US-003 | As TJ, I want every engine to honour charge and spin exactly or refuse, so that the mandatory charge/spin rule means something at compute time. | xtb passes `--chrg` and `--uhf = multiplicity − 1`. UMA passes charge and spin per fairchem's `omol` convention. PySCF uses `charge` and `spin = 2S`. Any engine that cannot represent the state's charge or multiplicity refuses it with `EngineInputError`, naming the engine, charge and multiplicity (TJ, Q2 "A"). MACE-MP-0 accepts only charge 0 and multiplicity 1. RDKit accepts multiplicity 1 with a charge its perception reproduces. Refusal is proved for an anion, a cation and a doublet on both engines. | P0 |
| US-004 | As TJ, I want RDKit UFF and MMFF94 energies and forces so that cheap pre-screening works. | The energy and forces equal RDKit's own force field on the same molecule (≤1e-10 relative). Analytic forces agree with central FD of the energy (≤1e-5 Ha/Bohr). Bond perception failures raise `EngineInputError`, never a silent pass (the starter swallows them, a discrepancy). | P0 |
| US-005 | As TJ, I want GFN2-xTB with ALPB solvation through the xtb binary, in a separate process, so that LGPL code never enters our process. | The engine runs `xtb` as a subprocess in a fresh temp directory under `TMPDIR`, with a timeout. Energy, gradient and Hessian equal a hand run of the same binary with the same flags. A non-zero exit, a timeout or missing output raises `EngineRuntimeError` with the stderr tail. ALPB solvent names are passed as given. | P0 |
| US-006 | As TJ, I want MACE energies and forces on CPU or CUDA so that MLIP pre-optimization is possible. | Equals MACE's own calculator on the same input and model (≤1e-6 eV absolute energy, float64). The device is reported. Accepted on neutral closed-shell cases, with a refusal proof for charged and open-shell ones (TJ, Q2 "A"). | P0 |
| US-007 | As TJ, I want UMA (`uma-s-1.2.1`, `omol`) with charge and spin, without ASE, so that charged and open-shell organometallics run on the MLIP. | Equals fairchem's own predictor or calculator on the same input (tolerance set at resolve). Charged and open-shell cases are included. No `ase` import in `eta_rxncat`, checked by the AST test. Weights are reached either through the HF login (primary) or a local checkpoint path (fallback), both supported (TJ, Q3). Credentials are never logged or recorded (§5). | P0 |
| US-008 | As TJ, I want PySCF DFT with GPU4PySCF on my card and an automatic CPU density-fitted fallback above the VRAM budget so that large jobs still finish. | Below budget on the GPU, the device is `cuda`. Above the estimated budget, the device is `cpu` with a recorded fallback step. A CUDA out-of-memory error also falls back once, and is recorded. GPU and CPU agree on energy to ≤1e-6 Eh. The VRAM estimate and its calibration are documented and tested. | P0 |
| US-009 | As TJ, I want ddCOSMO and PCM solvation from a solvent name or a dielectric so that `Solvation(solvent="toluene")` actually means toluene. | A solvent name maps to a dielectric through a documented table. An unknown name raises `EngineInputError`. An explicit dielectric wins. The energy differs from gas phase. The starter ignores the solvent name, which is a defect and a register entry. | P0 |
| US-010 | As TJ, I want the SCF escalation ladder to recover hard cases and say what it did, so that a converged answer is never silently a different one. | Ladder: DIIS → level shift and damping → second-order SCF → small-basis `project_dm_nr2nr` guess. Each step used is recorded in order. A full-ladder failure raises `ScfConvergenceError`. A deliberately hard case proves recovery through at least one step. | P0 |
| US-011 | As TJ, I want analytic gradients and Hessians from PySCF checked against finite differences so that sign and unit errors are caught. | The PySCF gradient matches FD of the energy, and the Hessian matches FD of the gradient, on a small molecule (tolerances set at resolve). | P0 |
| US-012 | As TJ, I want every new licence and import risk checked automatically so that TJ's licence policy holds by construction. | All four licence-gate profiles pass. The AST ban covers `src/eta_rxncat/engines/`. The base install never imports torch, mace, fairchem, gpu4pyscf or cupy at package import. Any new package or licence that fails is reported to the lead and is never exempted by a seat. | P0 |
| US-013 | As TJ, I want the v0.2.0 discrepancy register and the PD-006 row kept current so that I can review every way the build differs from the starter and the old plan. | `docs/prd/v0.2.0/DISCREPANCIES.md` follows the v0.1.0 format and is complete at audit. PD-006 records TJ's Q1 decision. | P0 |

## 5. Technical Specifications

### Architecture and trade-offs
- `eta_rxncat.core` gains `PotentialResult`, a data model only. Core still imports nothing from
  engines, torch or any optional extra.
- `eta_rxncat.engines` holds:
  - `base` (the protocol, unit constants, the FD Hessian helper and the error types);
  - `rdkit_ff`, `xtb_subprocess`, `mace`, `uma_direct`, `pyscf_gpu_cpu`, one module per engine
    tag.

  Each module imports its heavy dependency **inside** the engine (lazily), so the package
  imports on the base install.
- **Error contract** (from the v0.1.0 lesson "every failure needs an explicit error contract"):
  `EngineError` is the base, with four subclasses:
  - `EngineUnavailableError`: missing extra, binary, weights or GPU.
  - `EngineInputError`: the state or stage is something the engine cannot represent.
  - `ScfConvergenceError`
  - `EngineRuntimeError`: subprocess or library failure, with its diagnostic tail.

  Engines never return a partial `PotentialResult`, and never catch bare `Exception`.
- **Identity:** `EngineIdentity(name=<tag>, version=<installed distribution or binary version>,
  model=<weights id or None>)`. For xtb, the version comes from `xtb --version`. For MACE and
  UMA, `model` is the weights id.
- **Construction from a stage** (architect default): each engine can be built from a
  `StageConfig` with its tag (method, basis, solvation, options). An engine given a stage for
  another tag raises `EngineInputError`. This is not a registry: v1.0.0 adds `build_engine`.
- **Trade-off, analytic vs FD Hessians:** FD costs 6N force calls and is approximate. It is used
  only where the engine has no analytic Hessian, and the result says which method was used.

### Acceptance (TJ, Q1 "C both")
The zip copy's done criteria (PD-006), adopted verbatim:
- #4: "Done when unit tests verify energies/gradients and license audit confirms zero LGPL
  imports."
- #5: "Done when single-point energies/forces match reference outputs on charged/open-shell
  organometallic test cases."
- #6: "Done when analytical gradients, Hessians, and SCF recovery tests pass."

Together with the internal checks: analytic vs FD gradients and Hessians, GPU vs CPU agreement,
and the escalation ladder recovering a deliberately hard SCF.

**Reference outputs are the upstream API's own output on the same input**:
- the RDKit force field object;
- the `xtb` binary run with the same flags;
- MACE's own calculator;
- fairchem's own predictor or calculator;
- plain PySCF and GPU4PySCF.

The output is computed fresh, at test time, on this host. These are deterministic comparisons,
so no golden numbers are committed and nothing goes through `tests/candidate_outputs/`.

**Test set** (architect default; resolve fixes the exact geometries):
- a neutral closed-shell organic (water, or a small organic);
- an anion;
- a doublet radical;
- a small charged or open-shell organometallic of Rh or Pd.

Each engine runs the cases it can represent. Per TJ, Q2 "A", the others are refusal proofs
(`EngineInputError`). UMA, xtb and PySCF run all four cases. MACE-MP-0 and RDKit run the
neutral closed-shell case and prove refusal on the rest. PR #5's charged/open-shell criterion
is met by UMA.

Acceptance runs happen on this host, GPU included, by the build and audit seats (TJ's autonomy
rule). A failure is a finding with its output.

### Hugging Face credentials are a secret (lead, 16:10Z)
If UMA access uses a Hugging Face token:
- **Where it comes from:** only the environment (`HF_TOKEN`) or the standard HF cache login
  (`huggingface-cli login`, `<home>/.cache/huggingface/token`). TJ logs in on the host himself. No
  seat asks for a token in a queue row or a message.
- **Where it never goes:** the repo, a queue row, a log, a test report, an error message, or an
  evidence record such as `GPU_SMOKE_RESULT.json`. Evidence records only "token present: yes/no"
  and the checkpoint name and sha256.
- **Tests:** unit and CI tests that need the weights skip cleanly, with a stated reason ("no
  Hugging Face credentials for facebook/UMA"), when no credentials or cached checkpoint are
  present.
- **Acceptance is different:** the v0.2.0 UMA acceptance run is not a skippable test. If
  credentials are missing at audit, it is a **blocked finding**, reported to the lead with its
  output (TJ's rule: a failed run is a finding, never worked around).
- **A test proves it:** the engine's error and log text never contains the token value.

### Blast radius (delta mode)
Measured with `python3 .agents/scripts/hyper_ledger.py impact --files
src/eta_rxncat/engines/__init__.py,pyproject.toml,tools/licence_gate.py,src/eta_rxncat/core/models.py,src/eta_rxncat/utils/hw_probe.py`:
- nodes: `eta_rxncat_cli`, `eta_rxncat_core`, `eta_rxncat_hw_probe`, `eta_rxncat_scaffold`
- blast_radius: the same plus `eta_rxncat_store`
- unmapped: none

Expected collisions:
- **`eta_rxncat_scaffold` owns `src/eta_rxncat/engines/**` today** (its `files:` globs). v0.2.0
  needs a new node `eta_rxncat_engines` (depends_on `eta_rxncat_core`, `eta_rxncat_hw_probe`),
  and the `engines/**` glob moves from scaffold to it. That is done by the ledger script, not
  by hand.
- `eta_rxncat_core`: `PotentialResult` is added. `store` and `cli` depend on core and land in
  `needs_review`. Neither should change.
- `eta_rxncat_hw_probe`: read-only use of `vram_budget_bytes` and CUDA detection. No change
  intended.
- `eta_rxncat_scaffold`: `pyproject.toml` (pytest markers, mypy overrides for `mace.*` and
  `fairchem.*`), the licence-gate profiles if the lock changes, and `AGENTS.md` if a new rule is
  needed.

### Discrepancy registers
- `docs/prd/v0.2.0/DISCREPANCIES.md`: same format, writer (builder), checker (audit) and owner of
  fixes (TJ) as v0.1.0. The v0.2.0 starter's unchanged v0.1.0 modules are not re-registered.
  Only the engine files and the version bump are compared.
- Known entries at draft time, confirmed by the builder:
  - The PySCF engine ignores `Solvation.solvent`.
  - RDKit bond-perception errors are swallowed (`except Exception: pass`).
  - The VRAM estimate is an unexplained empirical formula in GB, not the 6.5 GiB byte budget.
  - `probe_hardware()` runs on every `evaluate`.
  - UMA positions are float32.
  - MACE goes through `mace.calculators.mace_mp` (allowed by TJ 14:59Z, but recorded).
  - Engine names differ from the frozen tags: `rdkit_uff`, `xtb_gfn2-xtb`, `mace_medium`,
    `pyscf_<xc>_<basis>`.
  - Starter Hessians are FD for MACE and UMA.
  - The starter test expects the B3LYP/STO-3G water energy < −75.0.
- `docs/prd/PLAN_DISCREPANCIES.md`: the v0.2.0 rows are PD-006 (done criteria present only in the
  zip copy) and the zip-hash row (`differs`). The architect confirmed both against the
  file. PD-006's status follows Q1.

### Contracts
- `PotentialResult` (core):
  - `energy_hartree: FiniteFloat`
  - `forces_hartree_per_bohr: list[list[FiniteFloat]] | None` (N×3)
  - `hessian_hartree_per_bohr2: list[list[FiniteFloat]] | None` (3N×3N)
  - `hessian_method: Literal["analytic","finite_difference"] | None`
  - `engine: EngineIdentity`
  - `device: str`
  - `wall_time_s: FiniteFloat ≥ 0`
  - `recovery_steps: list[str]`

  Shapes are validated against the atom count by the engine that builds it. Field names are
  architect defaults, and their differences from the starter are register entries.
- Unit constants: CODATA 2018 Bohr and Hartree–eV, as in the starter. One module, used
  everywhere.
- Subprocess: `xtb` runs with `cwd` = a fresh temp directory under `TMPDIR`, a timeout,
  `OMP_NUM_THREADS` taken from the options, and no shell.

### Dependencies
- No new runtime dependency is expected. `rdkit` and `pyscf` are already in the base set.
  `gpu4pyscf-cuda12x` and `cupy-cuda12x` are in `gpu`. `mace-torch` is in `mlip-mace` and
  `fairchem-core` in `mlip-uma`.
- The xtb binary is external, not a Python dependency.
- If the lock changes, the four licence profiles are re-run, and any new failure is reported,
  not exempted (AGENTS.md).

## 6. Negative Constraints
- **DO NOT** import `ase`, `sella`, in-process `tblite`, `psi4` or any copyleft-exempt package
  anywhere in `src/eta_rxncat/`, engines included.
- **DO NOT** import torch, mace, fairchem, gpu4pyscf or cupy at module import time. Import them
  only inside the engine that needs them.
- **DO NOT** vendor, copy or derive copyleft code, and do not commit the xtb binary or model
  weights.
- **DO NOT** silently ignore a state's charge or spin multiplicity.
- **DO NOT** return a partial result, or catch bare `Exception`.
- **DO NOT** add licence-gate exemptions. Report a failure to the lead.
- **DO NOT** write engine results into the artifact store, or add a CLI command.
- **DO NOT** work around a failed GPU or engine run (skip it, substitute CPU, loosen a
  tolerance). Report it as a finding with its output.
- **DO NOT** write, log, echo or record a Hugging Face token anywhere, or ask for one in a queue
  row or a message.
- **DO NOT** edit `PRDs/`, push, or upgrade HACF.

## 7. Risks & Mitigation
- **Upstream API drift** (fairchem 2.21, mace-torch 0.3.17). The clean-room UMA bridge depends
  on fairchem internals (`AtomicData`, the predict unit). *Mitigation:* pin the locked versions,
  and test the bridge against fairchem's own predictor. A break fails loudly.
- **Gated UMA weights, manual approval by Meta** (Q3). Access may not arrive before audit.
  *Mitigation:* the rest of v0.2.0 is built and audited meanwhile. If access fails, TJ's
  fallback B is the local checkpoint path. Until one works, UMA acceptance is a blocked finding,
  never a mock.
- **xtb binary provenance.** *Mitigation:* the official release, with its version and sha256
  recorded in the evidence. Never vendored.
- **VRAM estimate wrong.** *Mitigation:* the OOM catch falls back once and records it, and the
  estimate is calibrated against measured runs on this host and recorded.
- **FD Hessian noise.** *Mitigation:* a documented step size, symmetrized, labelled
  `finite_difference`.
- **GPU4PySCF feature gaps** (e.g. Hessians with DF plus solvation on GPU). *Mitigation:* the
  builder checks each combination on this host. An unsupported combination is a documented
  `EngineInputError` or CPU path, decided at resolve, never a silent wrong answer.

## 8. Success Metrics
- Every gate in AGENTS.md "Required checks" exits 0, and all four licence profiles pass.
- Each engine's acceptance runs (§5 Acceptance) pass on this host, GPU included, with the
  evidence recorded.
- `docs/prd/v0.2.0/DISCREPANCIES.md` is complete at audit. PD-006 is recorded `decided`
  (TJ, Q1 "C both").
- `python -c "import eta_rxncat.engines"` succeeds on the base install with no extras.

## Interview log
Questions go to TJ one at a time through `<seat>`. Answers are recorded verbatim.

- Q1 (what counts as done; PD-006), row `<queue-item>`: "C both".
  Resolution as relayed: "Adopt the zip copy's three done criteria (#4, #5, #6) AND the internal
  checks: analytic vs finite-difference gradients/Hessians, GPU vs CPU agreement,
  escalation-ladder SCF recovery. Reference outputs = the upstream library's own API on the same
  input, including charged and open-shell organometallics. Literature benchmarks are out of
  scope. Decides PD-006."
- Q2 (engines that cannot represent charge/spin), row `<queue-item>`:
  "A". Resolution as relayed: "Refuse. MACE-MP-0 and RDKit accept only states they can
  represent (MACE-MP-0: charge 0, multiplicity 1). Anything else raises EngineInputError naming
  the engine, charge and multiplicity. UMA meets PR #5's charged/open-shell criterion. MACE is
  accepted on neutral closed-shell cases plus a refusal proof."
- Q3 (UMA weights access), row `<queue-item>`: "A If that fails we can
  do B". Resolution as relayed: "TJ requests facebook/UMA access and puts a read token at
  `<home>`/.cache/huggingface/token (outside the repo; never committed or logged). The team builds now;
  v0.2.0 is not accepted until the UMA run passes. Fallback B: TJ downloads uma-s-1p2p1.pt to a
  local path outside the repo, and the engine loads it from there. Build the engine to support
  both."
- Lead, 16:10Z (not TJ): treat any HF token as a secret (§5).

## Status
Draft complete (architect). Ready for `/hyper-redteam` in a fresh context.
