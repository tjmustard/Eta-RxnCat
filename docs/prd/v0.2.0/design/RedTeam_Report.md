# RedTeam_Report: Eta-RxnCat v0.2.0 — Clean-Room Potentials

- **Judged:** `spec/active/Draft_PRD.md`, sha256
  `c691c5543355ae580810ba429f07b27fc439fb1a410e32790d552fd1a5fd379f`.
- **Stage:** `/hyper-redteam` (Phase 1), seat `<seat>`, 2026-11-22.
- **For:** `/hyper-resolve`. Every finding has a stable id, `F1` to `F20`.
- **Count:** 1 blocker · 7 high · 5 medium · 7 low.

## How this was checked

- **Ledger.** I read `spec/compiled/architecture.yml` (five nodes) and derived the blast radius by
  reading it. I did not run `hypergraph_updater.py` or `hyper_ledger.py`.
- **Lore.** ADR-0001, 0003, 0008, 0009, 0010, 0013 and 0014 (all PROPOSED; cited by id).
- **Code read.** `src/eta_rxncat/core/models.py`, `src/eta_rxncat/store/keys.py`,
  `src/eta_rxncat/utils/hw_probe.py`, `pyproject.toml`, `uv.lock`, `tests/unit/test_package.py` and
  the `AGENTS.md` project rules. I also read the v0.2.0 starter, extracted under
  `TMPDIR=<home>/.cache/eta-rxncat-tmp` and never into the repo.
- **Commands I ran.** All in TMPDIR scratch or as read-only checks:
  - grepped the cached `fairchem_core-2.21.0` and `mace_torch-0.3.17` sources in `<home>/.cache/uv`;
  - fetched PyPI and PyTorch-index metadata, and the Hugging Face model API for `facebook/UMA`
    (without a token);
  - downloaded and ran the official `xtb` 6.8.0 release, checking its sha256;
  - ran `pyscf` 2.15.1 from the project `.venv` with `python -I`.

  Each finding quotes what came back. I wrote nothing in the repo except this file.

---

## Part A — Severity ledger (most severe first)

### F1 · blocker · `uma-s-1p2p1` cannot be loaded through the locked fairchem, and the version that knows it cannot be installed from the project's torch index
- **What:**
  - The lock pins `fairchem-core 2.21.0` (`uv.lock:870`, which requires `torch~=2.8.0`) and
    `torch 2.8.0+cu128` (`uv.lock:3611`).
  - In the cached wheel, `fairchem/core/calculate/pretrained_models.json` lists `uma-s-1p2`,
    `uma-s-1p1` and `uma-m-1p1`. It does **not** list `uma-s-1p2p1`.
  - The first release whose registry has `uma-s-1p2p1` is **2.22.0**, which I checked by downloading
    its wheel and 2.26.0's. It requires **`torch~=2.13.0`**.
  - The project takes torch only from `https://download.pytorch.org/whl/cu128` (`pyproject.toml`
    `[tool.uv.sources]`). The newest cp312 build there is **`torch-2.11.0+cu128`**.
  - `torch 2.13.0` exists as `+cu129` and as `+cu130`. The PyPI build depends on `cuda-toolkit` and
    `cuda-bindings`, whose names do not begin with `nvidia-`, so the gate's NVIDIA prefix rule
    (`[tool.eta-rxncat.licence-gate.nvidia-rule]`) would not cover them.
  - The draft's primary path (A: "the weights come through fairchem's own download path") therefore
    cannot fetch `uma-s-1p2p1` with this lock.
  - Fallback B (a local `uma-s-1p2p1.pt` loaded by fairchem 2.21) is **unverified**. The repo is
    gated, there is no token, and whether a checkpoint from a later release loads into 2.21's model
    code is unknown.
- **Where:** US-007, §2 Q3, §5 *Dependencies* ("No new runtime dependency is expected"), §7. Nodes:
  `eta_rxncat_scaffold` (lock, index, licence profiles) and the new `eta_rxncat_engines`.
- **Why it matters:** "v0.2.0 is not accepted until the UMA run passes" (TJ, Q3). As drafted, the
  acceptance gate depends on a model the locked library cannot load.
- **Decision forced:** Choose one, and prove it with `uv lock` and an import on this host:
  - (a) Move torch to a CUDA 12 index that carries 2.13 (`cu129`) and upgrade fairchem to ≥2.22.
    The lock and all four licence profiles change, and ADR-0008 says "+cu128".
  - (b) Use a per-extra torch source for `mlip-uma` only.
  - (c) Use `uma-s-1p2`, which the locked version knows. That departs from the plan's `uma-s-1.2.1`;
    see Part C, Q1.
  - (d) Prove that fallback B loads `uma-s-1p2p1.pt` into 2.21 once a token exists.

### F2 · high · GPU vs CPU agreement of ≤1e-6 Eh cannot hold if only the CPU fallback is density-fitted, and both paths share one cache key
- **What:**
  - The plan and US-008 specify "automatic CPU **DF**-KS fallback". The draft never says whether the
    GPU path is density-fitted, or which auxiliary basis either path uses.
  - I measured it with `pyscf` 2.15.1 on water, B3LYP/def2-SVP: DF minus non-DF is
    **−1.17e-5 Eh**, twelve times the 1e-6 Eh agreement US-008 requires.
  - The device and DF choice are not in the key: `stage_payload` keys method, basis, solvation,
    options and identity (`store/keys.py`). Two different approximations would therefore share one
    key.
  - **Solvation on GPU.** Whether GPU4PySCF provides ddCOSMO, and whether its PCM discretisation
    matches CPU PySCF, is unaddressed for the solvated cases. §7 defers it to resolve.
- **Where:** US-008, US-009, §5 Acceptance, §7. Nodes `eta_rxncat_engines` and `eta_rxncat_store`
  (key semantics).
- **Why it matters:** Either the agreement criterion fails, or an engine silently mixes methods under
  one key. That is the "wrong cache hit" ADR-0001 exists to prevent.
- **Decision forced:** DF on both paths with a fixed auxiliary basis, carried in a keyed setting (see
  F6), or a key that includes the method variant. For solvated cases, the agreement tolerance and the
  GPU/CPU path for each solvation model.

### F3 · high · Rh and Pd with a def2 basis run all-electron, with no ECP and no error
- **What:**
  - The test set includes "a small charged or open-shell organometallic of Rh or Pd" on PySCF, GPU
    included.
  - In PySCF 2.15.1, `gto.M(atom="Rh …; Cl …", basis="def2-svp")` gives `has_ecp: {}` and
    **62 electrons**, a silent all-electron run in a basis designed for the def2 ECP.
  - With `ecp="def2-svp"` the same molecule has 34 electrons and an ECP.
  - The draft never mentions ECPs. The starter sets none.
- **Where:** US-008, US-011, §5 Acceptance test set. Node `eta_rxncat_engines`.
- **Why it matters:** The run converges and returns a plausible-looking wrong energy, for exactly the
  organometallic case the plan exists for.
- **Decision forced:**
  - The ECP rule: def2-* bases get their matching ECP for Z > 36, otherwise the engine raises
    `EngineInputError`.
  - Whether the ECP is keyed (it changes the result).
  - Whether GPU4PySCF supports ECP gradients and Hessians on this host. Unsupported combinations are a
    documented CPU path or a refusal (§7).

### F4 · high · "Reference = upstream API on the same input" cannot catch the charge, spin and unit mapping errors US-003 is meant to catch
- **What:**
  - The test builds both the engine input and the reference input. If both map charge or spin the
    same wrong way, they agree.
  - This is concrete for UMA. fairchem treats `spin` as the **multiplicity**, and the `omol` head
    defaults silently. `fairchem/core/calculate/ase_calculator.py:53-54` says "If `task_name="omol"`,
    and `charge` or `spin` are not set in `atoms.info`, they will default to charge=`0` and
    spin=`1`."
  - An engine and a reference that both omit spin therefore agree on a doublet computed as a singlet.
  - The same holds for xtb (`--uhf`), PySCF (`spin = 2S`) and the eV/kcal-to-Hartree conversions.
- **Where:** US-003, US-004 to US-007, §5 Acceptance (TJ Q1 "C both" fixes the reference type; this
  finding is about how the comparison is built, not about that decision). Node `eta_rxncat_engines`.
- **Why it matters:** Charge and spin correctness is the promise ADR-0003 and US-003 make. A
  self-consistent comparison cannot falsify it.
- **Decision forced:** Add assertions that do not come from the engine's own mapping:
  - literal expected values per engine for each test case: the xtb argv contains `--chrg -1` and
    `--uhf 1`; PySCF `mol.spin == 1`; the fairchem batch `spin == 2` for a doublet;
  - a behavioural check, for example that the same geometry at a different multiplicity or charge
    gives a different energy on every engine that accepts both.

### F5 · high · `EngineIdentity.model` is a name, not a content pin, so the same key can hide different weights
- **What:**
  - **UMA (path A).** fairchem downloads the current revision of `facebook/UMA` through
    `huggingface_hub`. A re-upload under the same filename changes the weights but not the id.
  - **UMA (path B).** A local path, so a renamed or replaced file keeps its id.
  - **MACE.** `"medium"` resolves to a GitHub release URL
    (`mace/calculators/foundations_models.py:111`) and downloads into `<home>/.cache/mace` with no hash
    check.
  - **MACE default.** `mace_mp(model=None)` resolves to `medium-mpa-0` (lines 161–165), a different
    model whose licence the builder must check separately.
  - The draft records the checkpoint sha256 only in **evidence** (§5), not in the identity that the
    cache key hashes.
- **Where:** §5 Identity, US-006, US-007. Nodes `eta_rxncat_engines` and `eta_rxncat_store`
  (ADR-0001 keys on `engine_identity.model`).
- **Why it matters:** ADR-0001's rationale is that "a wrong cache hit is a silent scientific error".
  A weights change with a constant id is exactly that.
- **Decision forced:** The model id format, for example `uma-s-1p2p1@sha256:<hex>` computed at load,
  or an HF commit revision. MACE's model name is always explicit, never `None`.

### F6 · high · Which engine settings are keyed is undefined: runtime knobs are keyed and result-changing settings are not
- **What:**
  - `stage_payload` hashes every entry in `StageConfig.options` (`store/keys.py`).
  - The draft routes `OMP_NUM_THREADS` through options (§5 Subprocess), so a thread-count change
    misses the cache. Timeouts and device preferences would do the same.
  - The draft leaves settings that *do* change results without a home. If they live in constructor
    arguments, they are not keyed:
    - density fitting and the auxiliary basis (F2);
    - the ECP (F3);
    - the ALPB reference state (F7);
    - xtb accuracy and electronic temperature;
    - the FD step;
    - the SCF ladder's small basis.
  - Unknown option keys are not specified, so they may be silently ignored but still keyed.
- **Where:** §5 *Construction from a stage*, §5 Contracts (Subprocess), US-001. Nodes
  `eta_rxncat_engines`, `eta_rxncat_store`, `eta_rxncat_core` (`StageConfig`).
- **Why it matters:** This is the boundary between "what changes the answer" and "how it is run". If
  it is wrong, keys either miss forever or collide.
- **Decision forced:** A per-engine table of allowed option keys, each marked *keyed* (in
  `StageConfig.options`) or *runtime* (engine constructor, unkeyed). An unknown key raises
  `EngineInputError`.

### F7 · high · xtb's ALPB solvation reference state is unspecified, and the default differs by 3.3 kcal/mol
- **What:**
  - Verified with xtb 6.8.0: `--alpb SOLVENT [STATE]`, where "the Gsolv reference state can be chosen
    as reference, bar1M, or gsolv (default)".
  - Water in toluene, `--sp`: the default gives `TOTAL ENERGY -5.072887208173 Eh`; `reference` gives
    `-5.067583385699 Eh`. The difference is **5.30 mEh, or 3.33 kcal/mol**.
  - The standard-state choice interacts with v0.5.0's 1 M `ThermoConfig` correction (ADR-0003), so
    it can be double-counted.
  - **Dielectric only.** Core allows `Solvation(model="alpb", dielectric=…)`, but xtb's CLI takes only
    the listed solvent names.
  - **Case.** xtb solvent names are "not case-sensitive", but cache keys are, so `"Toluene"` and
    `"toluene"` key differently for the same result.
- **Where:** US-005, US-009. Node `eta_rxncat_engines`; the v0.5.0 thermochemistry is the consumer.
- **Decision forced:**
  - Fix the state the engine passes, and key it (F6).
  - Have xtb refuse dielectric-only ALPB with `EngineInputError`.
  - Normalise the solvent-name case before keying, or refuse non-canonical names.

### F8 · high · Acceptance environments, commands and the "not skippable" rule are not defined
- **What:**
  - **The shared `.venv`.** The required checks begin with `uv sync --locked`, which is exact: it
    removes extras from `.venv`.
  - **Two MLIP environments.** The MLIP extras are mutually exclusive (ADR-0010), so acceptance needs
    at least separate MACE and UMA environments, each with `gpu`.
  - **Two seats, one host.** The build and audit seats run on this host in the same working tree.
    Installing extras into the shared `.venv` would undo one seat's install with the other's.
  - **Skip vs pass.** §3 says engine tests skip when their piece is missing, but acceptance "is not
    skippable". Nothing distinguishes an acceptance run from a run that skipped everything and
    passed.
- **Where:** §3, §5 Acceptance, §8. Nodes `eta_rxncat_scaffold` (`pyproject.toml` markers) and
  `eta_rxncat_engines`.
- **Why it matters:** The v0.1.0 lesson applies: "acceptance" must be a command with a record.
- **Decision forced:**
  - Named environments, for example `UV_PROJECT_ENVIRONMENT=.venv-gpu`, `.venv-mace` and `.venv-uma`.
  - The exact acceptance command for each one.
  - A switch that turns a skip into a failure, for example `ETA_RXNCAT_ACCEPTANCE=1` making a missing
    piece a failure.
  - The evidence file each run writes, and which seat writes it.

### F9 · medium · The SCF ladder leaves its basis, its test trigger and its acceptance of a different solution open
- **What:**
  - **Projection basis.** The small basis for `project_dm_nr2nr` is unnamed.
  - **Test trigger.** "A deliberately hard case" is not deterministic. A molecule that is hard today
    converges after a PySCF upgrade. A deterministic trigger would be an injected `max_cycle` per
    step.
  - **Different solution.** Recovery can converge to a different SCF solution, and no stability check
    is required. Recording the steps (US-010) says *that* recovery happened, not that the answer is
    the same state.
  - **Reference type.** The rule for choosing RKS, UKS or ROKS at multiplicity > 1 is unstated.
- **Where:** US-010, §5. Node `eta_rxncat_engines`.
- **Decision forced:**
  - The small basis.
  - Injected failure as the proof mechanism.
  - Whether a stability analysis runs after any ladder step beyond DIIS.
  - The reference-type rule.

### F10 · medium · The VRAM estimate, the probe call and the OOM catch are under-specified
- **What:**
  - **Estimate.** Neither the estimate formula nor where its "calibration against measured runs" is
    stored is specified.
  - **Probe call.** `probe_hardware()` imports torch and calls `torch.cuda.get_device_properties` and
    `mem_get_info` (`hw_probe.py:181`, `194`), which creates a CUDA context in the calling process
    and takes VRAM that CuPy can no longer use. The starter calls it on every `evaluate` (already a
    register entry). The draft does not say where the engine gets the budget instead.
  - **What counts as OOM.** "A CUDA out-of-memory error falls back once" must name the exceptions
    without a bare `except`. CuPy allocation failures also surface as cuBLAS or cuSOLVER status
    errors, not only `OutOfMemoryError`.
  - **Memory pool.** After an OOM, the CuPy memory pool must be released, or the next GPU call fails
    too.
- **Where:** US-008, §7. Nodes `eta_rxncat_engines` and `eta_rxncat_hw_probe`.
- **Decision forced:**
  - Call the probe once per engine construction, or use `vram_budget_bytes(total)` from a cached
    value (`hw_probe.py:54`).
  - The exact exception list.
  - The pool cleanup.
  - The calibration record's path.

### F11 · medium · "Without ASE" is only true of eta_rxncat's source: the engine libraries load `ase` in-process
- **What:**
  - `fairchem/core/datasets/atomic_data.py:18-26` imports `ase` at module top, so building
    fairchem's own `AtomicData` loads `ase`.
  - `mace/calculators/foundations_models.py:9-10` and `mace/data/utils.py:12-13` import `ase` as well.
  - TJ allows this for engines ("It's fine that the engine MACE pulls in ASE just not the core").
    But US-007's AC ("without ASE") and §6 ("DO NOT import `ase` … engines included") could lead a
    builder to try to avoid fairchem's `AtomicData`, which is impossible.
  - Nothing proves the *base* install never loads `ase`.
- **Where:** US-007, US-012, §6. Nodes `eta_rxncat_engines` and `eta_rxncat_scaffold`
  (`tests/unit/test_package.py`).
- **Decision forced:**
  - Reword: "no `ase` import in `src/eta_rxncat/` (AST); `ase` may be loaded by an engine library
    in-process".
  - Add a subprocess test that `import eta_rxncat, eta_rxncat.engines` on the base install leaves
    `ase`, `torch`, `mace`, `fairchem`, `gpu4pyscf` and `cupy` out of `sys.modules`.

### F12 · medium · xtb provisioning has no procedure, and the official binary bundles proprietary MKL
- **What:**
  - The latest release is `v6.8.0` (2026-11-05). Its only x86_64 asset is
    `xtb-6.8.0-linux-x86_64-ifx-mkl.tar.xz`, sha256 `db090333…4d68`, and it matches its `.sha256`
    file.
  - That `.sha256` file names the tarball `xtb-bleed-linux-x86_64-ifx-mkl.tar.xz`, so its provenance
    is ambiguous.
  - `ldd` reports "not a dynamic executable": Intel MKL and the ifx runtime are statically linked
    inside the LGPL-3.0 binary. TJ's policy covers copyleft engines but says nothing about bundled
    proprietary libraries (Part C, Q2).
  - The draft doesn't name who downloads it, the version pin, the sha verification step, the install
    path, or the `OMP_STACKSIZE` xtb needs on larger systems.
- **Where:** §2 architect default, §7, US-005. Node `eta_rxncat_engines`.
- **Decision forced:**
  - A provisioning step: version, URL, expected sha256, path, and a recorded `xtb --version`.
  - The environment variables the engine sets for the subprocess.

### F13 · medium · xtb's "equals a hand run" criterion has no tolerance, and its Hessian semantics are unstated
- **What:**
  - OpenMP and MKL threading make xtb's floating-point reductions order-dependent, so "equal" needs a
    tolerance and a fixed thread count for the comparison.
  - The written `hessian` file (verified to be produced by `--hess`, with `$hessian` in its header)
    is not described: units, whether it is mass-weighted, and whether translation and rotation are
    projected out.
  - Engines that return a "raw" Hessian (§3) must all mean the same thing.
- **Where:** US-005, US-002, §3. Node `eta_rxncat_engines`.
- **Decision forced:**
  - The tolerance, and `OMP_NUM_THREADS=1` plus `MKL_NUM_THREADS=1` for the reference runs.
  - A stated Hessian convention (Cartesian, Eh/Bohr², not projected) that every engine must meet.

### F14 · low · RDKit bond perception can reproduce the charge with the wrong structure
- **What:**
  - `DetermineBonds(mol, charge=…)` can match the total charge with a different formal-charge or
    bond-order assignment, which gives different MMFF atom types and a "valid" wrong energy.
  - The reference ("RDKit's own force field on the same molecule") is built by the same perception,
    so it agrees.
- **Where:** US-004, §2 architect default. Node `eta_rxncat_engines`.
- **Decision forced:** Accept and document it, or add a check that the perceived molecule's formula
  and charge round-trip.

### F15 · low · Hessian symmetry tolerance is absolute, and FD Hessians from float32 MLIP forces are noisy
- **What:**
  - Measured: the PySCF analytic Hessian (B3LYP/def2-SVP water) has max|H−Hᵀ| = **8.9e-10**, so a
    1e-8 absolute check holds for small cases.
  - An absolute bound does not scale with system size or Hessian magnitude.
  - FD Hessians from float32 UMA forces (the starter's float32 positions, a register entry) carry
    float32 noise into a 3N×3N matrix.
- **Where:** US-002, §5 FD trade-off. Nodes `eta_rxncat_core` (`PotentialResult` validation) and
  `eta_rxncat_engines`.
- **Decision forced:**
  - The engine symmetrises and records the maximum asymmetry before validation, or the tolerance
    becomes relative.
  - An FD step and dtype for each engine.

### F16 · low · One CODATA 2018 constant module vs upstream constants
- **What:**
  - PySCF 2.15.1 uses `nist.BOHR = 0.52917721092` and `HARTREE2EV = 27.21138602` (CODATA 2010).
  - MACE converts through `ase.units` (CODATA 2014).
  - Converting upstream output with CODATA 2018 shifts energies by about 1e-8 relative. That is
    harmless, provided comparisons happen in the upstream's native units and coordinates reach PySCF
    in one documented unit.
- **Where:** §5 Contracts (unit constants), US-004 to US-008.
- **Decision forced:** Name the comparison unit for each reference test, and say how coordinates are
  passed to each library.

### F17 · low · Ledger ownership for v0.2.0 files is incomplete
- **What:** The draft moves `src/eta_rxncat/engines/**` from `eta_rxncat_scaffold` to the new
  `eta_rxncat_engines`. It does not name:
  - `tests/unit/engines/**`;
  - engine GPU tests (`tests/gpu/**` is owned by `eta_rxncat_hw_probe`, so engine GPU tests there
    would map to the probe);
  - the extended `tests/unit/test_package.py` (scaffold);
  - the calibration and evidence files.
- **Where:** §5 Blast radius.
- **Decision forced:** The new node's full `files:` globs, and where engine GPU tests live.

### F18 · low · Test runtime in the required checks
- **What:**
  - `uv run pytest` runs on every slice commit. Unmarked PySCF FD checks cost 6N DFT gradients each.
  - `xtb`-marked tests run whenever the binary is found, which on this host means after provisioning.
- **Where:** §3 markers, US-011.
- **Decision forced:** A marker policy: what runs in the default suite and what runs only in the
  acceptance commands (F8).

### F19 · low · Unit tests could download weights over the network
- **What:**
  - `mace_mp` downloads from GitHub, and fairchem downloads from the HF hub, on first use.
  - The skip rule ("no credentials or cached checkpoint") means that once TJ's token is present, the
    default test run would download gigabytes.
- **Where:** §5 HF credentials, §3 markers.
- **Decision forced:** Unit tests never touch the network (for example `HF_HUB_OFFLINE=1`, MLIP tests
  only under acceptance markers). Only the acceptance runs may download.

### F20 · low · Negative constraints: review and missing items
The existing items are mostly specific and observable. Notes:
- "DO NOT import `ase` … engines included" needs F11's wording.
- "DO NOT catch bare `Exception`" needs F10's exception list.
- "DO NOT silently ignore a state's charge or spin" is observable only once F4's literal-value tests
  exist.

Proposed additions:
- **DO NOT** pass a def2 basis for Z > 36 without its ECP (F3).
- **DO NOT** key runtime-only knobs, or leave a result-changing setting unkeyed (F6).
- **DO NOT** record a model id without a content hash (F5).
- **DO NOT** call `probe_hardware()` per evaluation (F10).
- **DO NOT** run acceptance in the shared `.venv`, or count a skipped acceptance test as a pass (F8).
- **DO NOT** let unit tests reach the network or download weights (F19).
- **DO NOT** pass an ALPB state other than the specified, keyed one (F7).

---

## Part B — Per-section analysis

### §1 Introduction & Goals Analysis
* **Clarifying Questions:** The plan names `uma-s-1.2.1`. Is fairchem's `uma-s-1p2` an acceptable
  substitute if `1p2p1` needs a torch or CUDA-index change? (F1; Part C, Q1)
* **What-If Scenarios:** Meta's manual approval arrives, and fairchem 2.21 still cannot resolve the
  model name. (F1)
* **Points for Improvement:** State the resolved library versions the engines target (fairchem,
  mace-torch, pyscf, gpu4pyscf, xtb 6.8.0). See F1 and F12.

### §2 Confidence Mandate Analysis
* **Clarifying Questions:** "No new runtime dependency is expected". Does that still hold once F1 is
  decided?
* **What-If Scenarios:** The MACE default changes upstream. `mace_mp(model=None)` is already
  `medium-mpa-0`. (F5)
* **Points for Improvement:** The host facts I re-checked match the draft. Add the fairchem registry
  and torch-index facts from F1 to them. 8/10 is high while F1 is open.

### §3 Scope Analysis
* **Clarifying Questions:** Does "Acceptance runs are not skippable" have a mechanism? (F8)
* **What-If Scenarios:** Both seats run `uv sync --extra …` in `.venv` at once. (F8)
* **Points for Improvement:** Name the acceptance environments and the marker policy (F8, F18, F19).

### §4 User Stories Analysis
* **Clarifying Questions:**
  - US-005: what is the tolerance against the hand run? (F13)
  - US-008: is the GPU path DF? (F2)
  - US-010: which small basis is used? (F9)
* **What-If Scenarios:**
  - US-003 passes while every engine treats a doublet as a singlet, because the reference does the
    same. (F4)
  - US-008 Rh case "passes" all-electron. (F3)
* **Points for Improvement:** Add literal mapping assertions (F4). Split the solvation tolerance out
  of US-008 (F2). Put the ECP rule in US-008 and US-011 (F3).

### §5 Technical Specifications Analysis
* **Clarifying Questions:**
  - Which settings are keyed? (F6)
  - What is the identity format for weights? (F5)
  - Which ALPB state is used? (F7)
  - Where does the budget come from without a per-call probe? (F10)
* **What-If Scenarios:**
  - Changing `OMP_NUM_THREADS` re-runs a cached job. (F6)
  - The HF repo replaces `uma-s-1p2p1.pt`, and old keys return new-weights results. (F5)
* **Points for Improvement:**
  - Per-engine option table (F6).
  - Content-pinned identity (F5).
  - xtb provisioning record (F12).
  - Hessian convention (F13, F15).
  - Unit-comparison rules (F16).
  - Ledger globs (F17).

### §6 Negative Constraints Analysis
* **Clarifying Questions:** Is `ase` loaded *by an engine library* a violation of "engines included"?
  (F11)
* **What-If Scenarios:** A builder satisfies "never catch bare `Exception`" by catching nothing, so a
  cuBLAS allocation failure escapes the OOM fallback. (F10)
* **Points for Improvement:** See F20.

### §7 Risks & Mitigation Analysis
* **Clarifying Questions:** "Pin the locked versions": the locked fairchem cannot load the target
  model. (F1)
* **What-If Scenarios:** GPU4PySCF lacks ECP Hessians or ddCOSMO. §7 defers the choice; F2 and F3 make
  it an acceptance-blocking choice.
* **Points for Improvement:** Add risks for weights drift (F5), the ALPB state (F7) and environment
  thrash (F8).

### §8 Success Metrics Analysis
* **Clarifying Questions:** Which command and environment prove "each engine's acceptance runs pass"?
  (F8)
* **What-If Scenarios:** The UMA run is blocked on access indefinitely. §8 has no interim state.
* **Points for Improvement:** Make each metric a command, an environment and an evidence path (F8).

### Blast radius (derived by reading `architecture.yml`, not by running the tool)
- **New:** `eta_rxncat_engines` (depends_on `eta_rxncat_core`, `eta_rxncat_hw_probe`).
- **`eta_rxncat_core`:** `PotentialResult` is added. `eta_rxncat_store` and `eta_rxncat_cli` depend on
  core and go to `needs_review`; no field they consume changes.
- **`eta_rxncat_store`:** not modified. Its key semantics are the **contract at risk** through
  `EngineIdentity.model` and `StageConfig.options` (F2, F5, F6, F7).
- **`eta_rxncat_hw_probe`:** read for the budget. Its in-process torch probe is the issue in F10.
- **`eta_rxncat_scaffold`:** the lock, torch index and licence profiles change if F1 is decided as (a)
  or (b). Marker and environment policy (F8). `test_package.py` (F11). Ownership moves (F17).

---

## Part C

### Questions only TJ can answer
1. **UMA model version vs the CUDA line (F1).** The plan names `uma-s-1.2.1`. The locked fairchem
   2.21 knows only `uma-s-1p2`. The first fairchem that knows `uma-s-1p2p1` needs torch 2.13, which
   the project's `+cu128` index does not carry; it does exist as `+cu129`, still CUDA 12. Pick one:
   - (A) Move torch to cu129 to get `uma-s-1p2p1`. **Recommended:** this keeps the plan's model, at
     the cost of a lock and licence-profile change.
   - (B) Use `uma-s-1p2` with the current lock.
   - (C) Try fallback B (a local `1p2p1` checkpoint on fairchem 2.21) first, and fall back to A if it
     does not load.
2. **xtb binary licence (F12).** The official xtb 6.8.0 x86_64 binary statically links Intel MKL and
   the ifx runtime, which are proprietary, inside an LGPL-3.0 program run as a subprocess. Is that
   acceptable under the engine licence policy? The alternative is building xtb from source with
   OpenBLAS.

### Checked and found sound
- The engine tags in the draft match core `EngineTag` (`core/models.py`), and ADR-0001 freezes them.
  Solvation pairing and the basis-iff-pyscf rule are already enforced by `StageConfig`.
- `vram_budget_bytes(total_bytes)` exists as a function (`hw_probe.py:54`), as the draft says.
- The AST import ban already scans all of `src/eta_rxncat/`
  (`tests/unit/test_package.py:105`), so engines are covered.
- Host facts I re-ran match the draft:
  - `xtb` and `crest` are not on PATH;
  - `HF_TOKEN` is unset and `<home>/.cache/huggingface` holds only `hub/`;
  - `facebook/UMA` is `gated: manual`, `license: other`, and lists `checkpoints/uma-s-1p2p1.pt`.
- xtb 6.8.0 refuses an unknown ALPB solvent (exit 128, "abnormal termination") and an inconsistent
  `--uhf` (fatal error, exit 128). It does not fall back silently. It writes `gradient`, `energy` and
  `hessian` files as expected.
- fairchem's `spin` is the multiplicity (`ase_calculator.py:50-52`). US-003's "per fairchem's
  `omol` convention" is correct, but it should say so literally (F4).
- MACE `"medium"` is the 2023-12-03 MACE-MP-0 medium checkpoint (`foundations_models.py:111`), as the
  draft says.
- The error contract (four typed subclasses, no partial results), lazy heavy imports, and the
  Hugging Face secret-handling section are specific and observable.
- The PySCF analytic Hessian is symmetric to 8.9e-10 on the small test case (F15 is only about
  scaling).
