# RedTeam_Report: Eta-RxnCat v0.1.0 — Repo Scaffold, Hardware Gate & Core Schemas

- **Judged:** `spec/active/Draft_PRD.md`, sha256 `7c9a2bac9cd90b05422c10bf2e127934da55b97024107bcc336377211e5ba813`
  (the 07:53Z revision carrying TJ's Q3 amendment). Not the earlier `711b5ad9…`.
- **Stage:** `/hyper-redteam` (Phase 1). Seat `<seat>`, 2026-11-22.
- **For:** `/hyper-resolve`. Every finding has a stable id (`F1`…`F27`) and a severity.
- **Count:** 2 blocker · 9 high · 9 medium · 7 low.
- **Q3 amendment:** per the lead, I judge the GPU gate's *design*, not who runs it.

### How the evidence was gathered
- **Ledger:** `spec/compiled/` is empty, so `architecture.yml` does not exist. The project is greenfield.
  I derived the blast radius by **reading** the draft and the plan. `hypergraph_updater.py` was not run.
- **Lore:** `python3 .agents/scripts/hyper_lore.py list --json` returned `[]`. There are no CANON,
  PROPOSED or REJECTED ids to cite, so the findings cite plan, draft and rule text instead.
- **Code graph:** `hyper_codegraph.py search` returned `backend: none, status: unsupported`. There is no
  code yet, so the fallback was to read the starter.
- **Starter:** I read `PRDs/Eta-RxnCat-v0.1.0.zip` by extracting it to a session scratch directory
  outside the repo. Nothing was written into the repo except this file.
- **Experiments:** I ran these in that scratch directory, never in the repo:
  - `uv lock` against the starter's `pyproject.toml`;
  - `ruff 0.6.9` against the starter tree;
  - PyPI JSON metadata lookups;
  - pydantic, PyYAML and numpy behaviour probes;
  - `nvidia-smi`;
  - `md5sum` and `diff` hunk counts over the ten plan copies.

  Results are quoted in each finding.

---

## Part A — Severity ledger (most severe first)

### F1 · blocker · The `mlip` extra cannot be resolved, so `uv lock` fails and the GPU gate cannot be installed
- **What:** §5 Dependencies takes the starter's extras: `mlip = torch>=2.7, mace-torch, fairchem-core`.
  `uv lock` on the starter `pyproject.toml` fails:
  > `mace-torch>=0.3.10 depends on e3nn==0.4.4 and fairchem-core>=2.16.0 depends on e3nn>=0.5 … your project's requirements are unsatisfiable.`

  PyPI confirms it today: `mace-torch 0.3.17` requires `e3nn==0.4.4`, and `fairchem-core 2.26.0` requires `e3nn>=0.5`.
  Both packages sit in the *same* extra, so no split resolution can satisfy them.
- **Where:** draft §5 *Dependencies*, US-001, and §5 *GPU smoke acceptance*
  (`uv sync --extra gpu --extra mlip`). Node `eta_rxncat_scaffold`.
- **Why it matters:**
  - US-001 (`uv.lock` committed, `uv sync` exits 0) cannot pass while the extra is declared.
  - The Q3 acceptance command cannot run.
  - The smoke test only needs `torch`, but the only way to get torch is through the broken extra.
- **Decision forced:**
  - Do MACE and UMA (fairchem) need to co-install in one environment? That is intent; see Part C, Q2.
  - If not, choose between separate extras declared under `[tool.uv] conflicts`, deferring the
    `mlip` extra to v0.2.0, or a torch-only extra for the smoke test. Where torch comes from
    (PyPI default or a PyTorch index) and its CUDA line must also be pinned. See F10.

### F2 · blocker · The declared dependency set breaks the draft's own licence constraint and the plan's "no `ase`" rule
- **What:** The draft lists the full runtime set "so the license audit covers the real dependency set
  from day one" (§2, §5). That set violates the draft's own constraints:
  - `mace-torch` hard-requires `ase` (PyPI: `LGPL-2.1-or-later`) and `matscipy` (PyPI: "GNU LESSER
    GENERAL PUBLIC LICENSE").
  - `fairchem-core 2.26.0` hard-requires `ase>=3.26.0`.
  - `torch` on Linux pulls `nvidia-*`/`cuda-toolkit` wheels, which carry NVIDIA's proprietary licence.
  - §6 says "**DO NOT** add any in-process dependency that is not MIT, BSD, Apache-2.0, ISC or PSF". The
    plan says "zero copyleft/LGPL in-process dependencies; zero `ase` … imports".
- **Where:** draft §5 Dependencies vs. the second item of §6, and Master Plan "Project Objectives" and
  "License Constraint". Node `eta_rxncat_scaffold`.
- **Why it matters:**
  - The builder cannot satisfy both the dependency list and the constraint.
  - Whichever the audit checks, it will either FAIL, or pass only because the gate is blind (F3) or
    because the extras are not installed where the gate runs. In that case the stated rationale is false.
  - It also decides whether MACE can be used in-process at all: importing `mace` modules may import `ase`.
- **Decision forced:**
  - TJ (Part C, Q1) must say what "in-process" means: does a transitively *installed* but never
    *imported* LGPL package count? Are the NVIDIA runtime wheels exempt?
  - Design must then decide which environment the licence gate audits, and whether the `mlip` extra
    ships in v0.1.0 at all.

### F3 · high · The `pip-licenses --fail-on="GPL;LGPL;AGPL"` gate matches exact names, so it is blind to real copyleft strings
- **What:** `pip-licenses --help` lists `--partial-match` as a separate flag ("enables partial matching
  for --allow-only/--fail-on"). Without it, `--fail-on` needs the exact licence name. So it misses:
  - `LGPL-2.1-or-later` (ase);
  - `GNU LESSER GENERAL PUBLIC LICENSE` (matscipy);
  - `GNU General Public License v3 (GPLv3)`;
  - and `UNKNOWN` always passes.

  The gate also audits whatever environment happens to be installed: dev tools are included, and the
  extras are excluded in CI.
- **Where:** US-002, §8 ("zero GPL/LGPL/AGPL packages"), CI. Node `eta_rxncat_scaffold`.
- **Why it matters:** This is the only automated enforcement of the plan's licence firewall, and as
  specified it passes on the very packages F2 names.
- **Decision forced:**
  - An allow-list (`--allow-only` with `--partial-match`) or a deny-list.
  - Which extras the audited environment contains.
  - Whether dev-only tools are excluded (`--ignore-packages` or a runtime-only environment).
  - Whether `UNKNOWN` fails.

### F4 · high · The unpacked starter under `docs/prd/v0.1.0/` makes `uv run ruff check .` and `ruff format --check .` fail
- **What:**
  - Execution step 1 unpacks 23 files into `docs/prd/v0.1.0/`, including a nested `pyproject.toml`,
    `src/eta_rxncat/**` and `tests/unit/**`.
  - Ruff reads nested configuration. `ruff 0.6.9` run on that tree reports 22 × E501, I001, UP012 and
    UP017, and "3 files would be reformatted".
  - US-002 runs both ruff commands over `.`, so the gate fails from the first commit.
  - A bare `pytest` or `pytest .` would also collect the starter's tests, which import a different API.
  - The zip's top-level folder (`Eta-RxnCat-v0.1.0/`) means the real paths are
    `docs/prd/v0.1.0/Eta-RxnCat-v0.1.0/…`. The register's example cell (`utils/hw_probe.py`) does not
    say that.
- **Where:** §5 Execution checklist step 1 and US-002. Nodes `eta_rxncat_scaffold` and all code nodes.
- **Why it matters:** This is a P0 gate failure created by the spec's own layout.
- **Decision forced:** Either exclude `docs/prd/**` in the ruff, pytest and mypy configuration (with a
  test that proves the exclusion), or change the unpack location or shape. Also fix the path convention
  the register uses.

### F5 · high · The cache key leaves out inputs that change a stage's result, and has no version
- **What:** §5 *Cache key* hashes symbols, rounded coordinates, charge and multiplicity, composed with
  "the stage's settings". The starter's `stage_hash` is `sha256(model_dump())` of `StageConfig`. Gaps:
  - **Constraints.** `active_atom_indices`, the mapping and frozen-core atoms are in neither hash.
    `constrained_preopt` (a `StageKind` in the contract) on the same geometry with a different
    constrained set returns the wrong cached result.
  - **Engine and library version.** Nothing records the PySCF, xTB or MACE version or the model weights.
    After an upgrade the cache serves stale numbers indefinitely, and "crash-safe resume" becomes
    "silently mixed versions".
  - **Placeholders.** `method: "default"` is hashed literally, so a change to what "default" resolves to
    keeps the old key.
  - **Shape.** Hashing the whole model dump means every new defaulted field invalidates every key. §7
    admits this ("red team should judge whether a key version is needed"). Yes, one is needed.
- **Where:** §5 Contracts (Cache key, Stage config), US-009. Nodes `eta_rxncat_core` and
  `eta_rxncat_store`, then every consumer from v0.2.0 on (engines, v0.8.0 orchestrator resume).
- **Why it matters:** The plan's Hypothesis 4 rests on these keys. A wrong hit is a silent scientific
  error, not a crash.
- **Decision forced:**
  - An explicit, versioned canonical key payload (`key_schema: 1`) that lists what is in and out.
  - Whether the constraint set and the resolved engine identity and version are part of the key.
  - The policy when the version changes: miss, or migrate.

### F6 · high · The geometry hash is not canonical, and US-009's "rounding tolerance" criterion cannot be tested
- **What:** These were verified in scratch:
  - `json.dumps(np.round([-1e-6, 0.0], 5).tolist())` gives `[-0.0, 0.0]`, so identical geometries hash
    differently by the sign of zero.
  - Rounding is a grid, not a tolerance. Two coordinates 1e-12 apart on either side of a half-way point
    hash differently: `np.round(0.000015, 5)` gives `2e-05` and `np.round(0.0000149999, 5)` gives `1e-05`.
    So "beyond the rounding tolerance gives a different key" is untestable as phrased, and the implied
    converse ("within tolerance gives the same key") is false.
  - Symbol case (`fe` vs `Fe`) is not normalized.
  - `extra_options` values `1` (YAML int) and `1.0` (JSON float) hash differently.
- **Where:** US-009, §5 Contracts (Cache key). Node `eta_rxncat_core`.
- **Why it matters:** These cause spurious misses and wasted compute. The AC also cannot gate audit as
  worded.
- **Decision forced:**
  - Canonicalization rules: normalize `-0.0`, element case, numeric type in options, and the rounding
    precision.
  - Rewrite US-009 to state grid semantics ("coordinates equal after rounding to N decimals give the
    same key"), with a `-0.0` test.

### F7 · high · Store write semantics, status vocabulary, schema version and concurrency are undefined
- **What:** §5 says only "Idempotent `put`. `get` returns only completed artifacts." Gaps:
  - **Write policy.** For the same key with a *different* payload (a nondeterministic engine rerun), the
    draft does not say whether the first or last write wins. The starter's `INSERT OR REPLACE` lets a
    later `put(status="failed")` overwrite a `completed` row, which destroys the artifact that resume
    depends on.
  - **Status values.** Unspecified, yet `get` filters on one of them.
  - **Schema version.** None (no `PRAGMA user_version`). `CREATE TABLE IF NOT EXISTS` silently keeps a
    v0.1.0 schema when v0.2.0+ adds columns.
  - **Concurrency.** No NFR (WAL, `busy_timeout`, one writer or many), although the v0.8.0 orchestrator
    and the plan's GPU+CPU hybrid will write concurrently. Default SQLite settings raise
    `database is locked`.
  - **Default path.** "Configurable path" names no default. The starter defaults to `./.eta_cache/`
    relative to the current directory and creates it in the constructor.
- **Where:** §5 Contracts (Store), US-009. Node `eta_rxncat_store`, consumed from v0.8.0
  (crash-resume) and v0.2.0 (engines writing results).
- **Why it matters:** Crash safety is the store's whole purpose. Each gap is a way to lose or corrupt a
  completed result.
- **Decision forced:**
  - A status enum and transition rules: a `completed` row is never overwritten except by an explicit
    invalidate.
  - The same-key-different-payload policy.
  - A schema version and migration rule.
  - A concurrency mode.
  - A default path.

### F8 · high · Core contract scope is silent on half of the plan's `core/` module
- **What:** The plan's module boundary for `core/` lists `ConformerEnsemble`, `PotentialResult`,
  `ThermoResult`, `VibrationalMode`, `ReactionNode`, `ReactionEdge` and "covalent connectivity graph
  validation". The draft's contracts cover only PR #3's five models and never say whether the others are
  in or out. The starter ships all of them.
  - `PotentialResult` is the return type of every v0.2.0 engine.
  - `ConformerEnsemble` is what v0.3.0 builds.
- **Where:** §3 Scope, §5 Contracts. Node `eta_rxncat_core`; the v0.2.0 and v0.3.0 engines are the
  consumers.
- **Why it matters:** The builder either invents these with no spec or omits them as register entries.
  Either way the next version inherits a contract nobody red-teamed.
- **Decision forced:** In scope for v0.1.0 with stated contracts, or listed explicitly in §3 as out
  (v0.2.0/v0.3.0 define them).

### F9 · high · `MolecularState` can still take silently wrong charge and spin input
- **What:** These were verified in scratch (pydantic 2, PyYAML):
  - **Coercion.** `charge: int` accepts `"1"`, `True` and `1.0` and coerces them all to `1`. "Explicit
    integer" needs `StrictInt` or strict mode.
  - **Duplicate keys.** `yaml.safe_load("charge: 0\ncharge: 2")` returns `{'charge': 2}` without
    complaint. A fixture with a pasted, duplicated `charge:` silently changes the charge, which is
    exactly the silent default US-005 forbids.
  - **Element symbols.** Not validated (`"Xx"` passes).
  - **Electron parity.** Not checked. Electron parity (ΣZ − charge) must match multiplicity parity, so
    neutral H₂O with multiplicity 2 is impossible. PySCF rejects it only at v0.2.0+, after upstream
    stages have already run.
  - **Non-finite coordinates.** YAML `.nan` and `.inf` are accepted.
- **Where:** US-005, US-007, §5 Contracts (Molecular state, ReactionGraph loader). Node `eta_rxncat_core`.
- **Why it matters:** "Charge and spin are never silently defaulted" is the core domain promise. These
  are the remaining ways to get them silently wrong.
- **Decision forced:** Which of strict ints, duplicate-key rejection (a custom SafeLoader), the element
  table, the parity check and the finite check are v0.1.0 requirements. Each one is a small, pure check.

### F10 · high · The GPU smoke gate has no pass criterion, and its CUDA stack is unpinned
- **What:**
  - **Undefined "passes".** It could mean the SCF converged, that the energy matches a CPU PySCF
    reference within a tolerance, that the work actually ran on the device and not a silent CPU
    fallback, or that the torch op matches its CPU result. A kernel that returns garbage but "converges"
    passes today.
  - **No time budget.** Nothing bounds the first-run JIT compile.
  - **Shared non-zero exit.** "Skipped" exits non-zero, and so, presumably, does fail. The two need
    distinct codes for the gate to be read mechanically.
  - **CUDA lines.** Today `torch 2.15.0` on Linux requires `cuda-toolkit==13.2.2` (CUDA 13), while
    `gpu4pyscf-cuda12x` requires `cupy-cuda12x` (CUDA 12). The plan names a "CUDA 12 JIT / CUDA 13 path".
    The draft does not choose, so the lockfile picks by accident. Separately, `fairchem-core` pins
    `torch~=2.13.0`.
  - **Sha recording.** "names the commit sha it ran against" doesn't say who writes the sha. Product
    code shelling out to `git` would be a new dependency. The file is committed after the run, so it
    cannot name its own commit. A dirty tree is not addressed either.
- **Where:** US-004, §5 *GPU smoke acceptance*, §8 acceptance gate. Node `eta_rxncat_hw_probe`.
- **Why it matters:** This is the only acceptance gate for v0.1.0 that sits outside CI. If "pass" is
  undefined, a pass proves nothing.
- **Decision forced:**
  - A numeric pass criterion: a reference energy and tolerance, a device assertion, and a timeout.
  - Exit codes for pass, fail and skip.
  - The CUDA 12 vs 13 package line for gpu4pyscf and cupy, and the torch source.
  - Who stamps the sha and environment into the JSON (the runner seat, not product code), and that the
    tree must be clean.

### F11 · high · Who commits `GPU_SMOKE_RESULT.json`, and when, is ambiguous after the Q3 amendment
- **What:**
  - §5 now says "the build and audit seats install the extras … and run". That is two seats, both
    mutating one `.venv` and possibly both writing the file.
  - It doesn't say whether the run happens inside the build loop (before audit PASS) or after it.
  - It doesn't say whether audit PASS on the CPU gates archives the mission before the gate is green.
  - It doesn't say whether v0.2.0's architect may start while the gate is red.
- **Where:** §5 *GPU smoke acceptance*, §7, §8.
- **Why it matters:** The protocol requires one writer per artifact. A two-seat write with no ordering
  invites a race and an unclear verdict record.
- **Decision forced:** One named seat runs the test and commits the result, at a named point in the
  sequence. Whether "accepted" lives in the loop record or the mission status. Whether the next version
  is gated on it, which is the lead's sequencing call.

### F12 · medium · VRAM budget units and source are unspecified; the host is a 5060 **Ti**
- **What:**
  - `nvidia-smi` on this host: `NVIDIA GeForce RTX 5060 Ti, 8151 MiB, driver 595.99.02, compute_cap
    12.0`. That is ≈ 7.96 GiB or 8.55 GB, so "8 GB" and "6.5 GB" are ambiguous between GB and GiB by
    about 7%.
  - US-003 and §1 still say "RTX 5060".
  - The 5060 Ti exists in a 16 GB variant. A fixed 6.5 GB budget on other cards is not addressed.
  - `total_memory` and *free* memory differ on a workstation that also drives a display.
  - The probe's **Python API** is not specified, only the CLI JSON. v0.2.0 PR #6 ("CPU DF-KS fallback
    above VRAM threshold") must consume the budget from somewhere.
- **Where:** US-003, §2, §8. Node `eta_rxncat_hw_probe`; the v0.2.0 PySCF engine is the consumer.
- **Decision forced:**
  - The unit (GiB recommended, as torch reports it).
  - Fixed 6.5 or a rule scaled by card size.
  - Total or free memory.
  - A typed `HardwareReport` and function signature as a contract.

### F13 · medium · `mypy src --strict` depends on which extras are installed
- **What:**
  - The probe imports `torch` and `gpu4pyscf`. In CI without the extras, strict mypy reports
    `import-not-found`.
  - On this host with the extras, untyped `gpu4pyscf` and `cupy` trigger the strict-mode
    untyped-call and `Any` errors.
  - The same command gives different verdicts on the two environments US-002 lists.
- **Where:** US-002, node `eta_rxncat_hw_probe`.
- **Decision forced:** Per-module mypy overrides (`ignore_missing_imports` or `follow_imports=skip` for
  `torch`, `gpu4pyscf`, `cupy`), and the single environment in which the gate is defined.

### F14 · medium · Lockfile and CI determinism, and an untestable "in CI" criterion
- **What:**
  - CI `uv sync` without `--locked`/`--frozen` silently re-locks on drift.
  - `requires-python = ">=3.11"` is open-ended. uv already forked a `python_full_version >= '3.15'`
    resolution in F1's run and hinted "Consider limiting … `requires-python`".
  - No `.python-version` pins the local interpreter (`uv` picked 3.12.16 in scratch).
  - US-002 and §8 require "exit 0 … in CI on a clean clone". The remote is
    `git@github.com:tjmustard/Eta-RxnCat.git` and the team never pushes, so no seat can observe CI.
- **Where:** US-001, US-002, §8. Node `eta_rxncat_scaffold`.
- **Decision forced:**
  - `uv sync --locked` in CI.
  - A bounded `requires-python` and a `.python-version`.
  - Restate the CI criterion as something the audit can check locally: `ci.yml` runs exactly the
    US-002 commands, and the same commands exit 0 on a fresh local clone.

### F15 · medium · US-011's register "completeness" check is unbounded judgment, so expect FAIL bouncing
- **What:**
  - The audit must confirm that "every difference in the §5 categories" between two *independently
    written* codebases has a row.
  - No tool does that. "The audit diff-checks the code … for each category" (§7) is a semantic
    comparison of two trees.
  - With `MAX_ITERATIONS = 5`, an unbounded criterion is a likely five-round FAIL loop over judgment
    calls.
- **Where:** US-011, §5 register, §7.
- **Decision forced:** Close the inventory. The starter's surface is finite: 16 public `core` symbols,
  `StageCacheKey`/`ArtifactStore`, the SQL columns, the CLI arguments, the `pyproject` keys and the CI
  steps. Require one row per starter item with a disposition (`same` / `changed` / `dropped`), plus one
  row per rewrite item absent from the starter. Completeness then becomes a checklist.

### F16 · medium · US-012 "one entry per diff hunk" depends on the diff tool
- **What:**
  - The architect's hashes are right: `PRDs/` is `4dfe31a0…`; v0.7.0, v0.9.0 and v1.0.0 match it;
    v0.1.0–v0.6.0 and v0.8.0 share `a13d8960…`.
  - The hunk count depends on settings: `diff -u` gives **3**; `diff -U0` gives **14**;
    `git diff --patience` gives 3; `git diff --histogram -U0` gives 14.
  - "Matches a fresh diff" (§8) is therefore not deterministic.
  - The `PRDs/` plan is *living*. When TJ edits it, a later audit's fresh diff no longer matches.
- **Where:** US-012, §5 plan-copy register, §8.
- **Decision forced:** Pin the command (for example `diff -U0 <zip copy> PRDs/…`). Record the `PRDs/`
  plan's sha256 in the register header, and define what happens when it changes.

### F17 · medium · The example fixture's path could collide with HACF's person-only `tests/fixtures/`
- **What:**
  - HACF reserves `tests/fixtures/` for verified baselines that **only a person promotes**
    (AGENTS.md §6). It already exists, and is empty.
  - The plan's "human fixtures" vocabulary and the starter's `tests/e2e/fixtures/` both invite the
    builder to put the example graph under a `fixtures` name.
  - The draft never names the path.
- **Where:** §3 ("An example ReactionGraph fixture"), US-007.
- **Decision forced:** Name the path (for example `tests/data/` per `testing.md`, or
  `tests/e2e/fixtures/`), and add a constraint that agents never write `tests/fixtures/`.

### F18 · medium · ReactionGraph semantics are under-defined where later versions depend on them
- **What:**
  - **`templates`.** The list is overloaded. It holds alternative fallback geometries (v0.7.0
    "multi-template fallback") *and*, in the starter, the components of a separated A + B state
    (`stoichiometry_multipliers`). The contract says only "≥1 template geometry".
  - **Total charge.** The per-node total charge and multiplicity of a multi-component state is
    undefined.
  - **Cycles.** Catalytic cycles are cyclic graphs, but the plan's v0.8.0 is a "DAG scheduler". The
    draft doesn't say whether `validate` accepts cycles, self-loops or duplicate edges.
- **Where:** §5 Contracts (ReactionGraph), US-007. Node `eta_rxncat_core`; v0.6.0, v0.7.0 and v0.8.0
  are the consumers.
- **Decision forced:** One meaning per field, or two fields. The graph topology rules. How node-level
  charge and multiplicity relate to components.

### F19 · medium · AtomMappingSpec invariants are a subset of what the v0.4.0 mapper needs
- **What:** US-006 and §5 check keep/delete disjointness, alignment uniqueness and alignment ∉ delete.
  Undefined:
  - whether alignment ⊆ keep;
  - whether anchors ⊆ keep and anchors ∉ delete;
  - whether duplicates are allowed within keep, delete or anchors;
  - whether keep ∪ delete must cover every atom;
  - negative indices (Python accepts `-1`; "bounds-checked" should state ≥ 0).
- **Where:** US-006. Node `eta_rxncat_core`; v0.4.0 is the consumer.
- **Decision forced:** The full invariant list, each with a test.

### F20 · medium · Clean-room guardrails moved to `CONTRIBUTING.md`, which agents do not load
- **What:**
  - The plan's PR #1 puts contributor rules in `AGENTS.md`. The architect moves them to
    `CONTRIBUTING.md` to keep the HACF block intact.
  - Content *outside* `<!-- BEGIN/END HACF MANAGED BLOCK -->` in `AGENTS.md` is preserved by the block
    mechanism, and `AGENTS.md` is what every agent reads. `CONTRIBUTING.md` is not.
  - The starter's `AGENTS.md` also requires "update `Eta-RxnCat_Living_Master_Plan.md` in the same PR",
    which conflicts with `PRDs/` being read-only.
- **Where:** §2 architect default, US-010. Node `eta_rxncat_scaffold`.
- **Decision forced:** Where the no-`ase` / licence / charge-spin rules live so that agents see them.
  State that the plan-sync rule is not carried over.

### F21 · low · CLI exit codes and error output are unspecified
- **What:**
  - `validate` on an invalid graph raises a traceback in the starter. The AC says only "fails with a
    message".
  - It doesn't say whether `hardware-check` exits 0 when versions are flagged below the minimum.
- **Where:** US-003, US-004, US-007. Node `eta_rxncat_cli`.
- **Decision forced:** An exit-code table, and a single-line error on stderr with no traceback.

### F22 · low · Engine tags are hashed into keys but differ from the plan's names
- **What:**
  - The contract tags are `rdkit_ff, xtb, mace, uma, pyscf`.
  - The plan's engines are `uma_direct`, `pyscf_gpu_cpu` and `xtb_subprocess`, and the plan also names
    g-xTB.
  - Because tags are part of the stage hash (F5), renaming them in v0.2.0 invalidates caches.
- **Where:** §5 Stage config. Nodes `eta_rxncat_core`, `eta_rxncat_store`.
- **Decision forced:** Freeze the tag vocabulary now, or keep tags out of the key behind a stable id.

### F23 · low · ThermoConfig leaves room for a silent gas-phase standard state
- **What:**
  - The starter's `concentration_mol_l: float | None` lets `None` mean "no 1 M correction", which is the
    silent 1 atm state US-008 forbids.
  - Grimme qRRHO's damping exponent (α = 4) and B_av are not configurable, so they will be hard-coded
    later.
- **Where:** US-008. Node `eta_rxncat_core`.
- **Decision forced:** Whether `None` is forbidden, and whether α and B_av are fields.

### F24 · low · Nodes do not own every file the feature creates
- **What:**
  - The draft's five nodes leave unowned: `docs/prd/**`, `docs/prd/PLAN_DISCREPANCIES.md`,
    `CONTRIBUTING.md`, `.python-version`, and the five empty packages (`engines`, `conformers`,
    `mapping`, `optimize`, `orchestrator`).
  - `hypergraph_updater.py --from-diff` prints these as `unmapped`, and the audit then has to rule on
    each one.
- **Where:** §5 Blast radius.
- **Decision forced:** Assign `files:` globs. The scaffold node can own `docs/**` and the empty packages.

### F25 · low · No volume NFR for store payloads
- **What:**
  - A frequency artifact for the plan's ~60-atom class is a 180 × 180 Hessian: 32,400 floats, about
    0.6 MB as JSON text, stored per row in a `TEXT` column.
  - v0.7.0 enumeration multiplies this by N graphs × nodes × templates.
  - The plan's change log mentions "SQLite/Parquet".
- **Where:** §5 Store. Node `eta_rxncat_store`.
- **Decision forced:** Inline JSON in SQLite vs. blob sidecar files with a hash in the row. This can be
  deferred, but the column contract is set now.

### F26 · low · US-004 bundles a feature and an out-of-loop acceptance event
- **What:** One story covers implementing `--smoke` and the `gpu` test, and also the on-host run that
  gates acceptance, which happens at a different time and possibly by a different seat (F11).
- **Where:** US-004.
- **Decision forced:** Split it into an implementation story (audited on the CPU path) and an acceptance
  story (the GPU run and its record).

### F27 · low · Missing negative constraints (proposals for the resolver's final list)
Each is specific and observable:
- **DO NOT** write to `tests/fixtures/` (F17).
- **DO NOT** overwrite a `completed` store row through `put` (F7).
- **DO NOT** import `torch`, `pyscf`, `gpu4pyscf`, `rdkit`, `mace` or `fairchem` when running
  `eta-rxncat validate` or when importing `eta_rxncat.core`. This is testable through `sys.modules` in a
  subprocess, and keeps startup fast.
- **DO NOT** let the package invoke `git` or access the network at import time or in unit tests.
- **DO NOT** create the store directory or any file outside the path the caller gave.
- **DO NOT** let ruff, pytest or mypy read anything under `docs/prd/` (F4).
- **DO NOT** accept non-strict ints for `charge`/`spin_multiplicity`, or duplicate keys in YAML (F9).
- Tighten the existing `yaml.load` item to: "only `yaml.safe_load` or a `SafeLoader` subclass; never
  `load`, `full_load`, `unsafe_load` or `pickle`".

---

## Part B — Per-section analysis

### §1 Introduction & Goals Analysis
* **Clarifying Questions:**
  - The target is now "this host's RTX 5060 Ti (8151 MiB)", but §1 and US-003 still say "RTX 5060".
    Which card is the contract? (F12)
  - Is "8 GB VRAM ceiling detection" (plan PR #2) a classification ("this is an 8 GB-class card") or the
    threshold that triggers the 6.5 GB budget? (F12)
* **What-If Scenarios:** TJ later runs this on a 16 GB card. Does the fixed 6.5 GB budget silently waste
  half of it, or does a rule scale? (F12)
* **Points for Improvement:** Cite the exact plan text each unit of work implements, the way PD-001
  already does. See F8 for the `core/` models the plan names and §1 omits.

### §2 Confidence Mandate Analysis
* **Clarifying Questions:**
  - The architect default "full runtime dependency set declared now" rests on making the licence audit
    real. Given F1, F2 and F3, does that rationale survive?
  - "No novel outputs": the GPU smoke JSON is environment-dependent and committed. Is it checked only by
    field presence, or by values? (F10)
* **What-If Scenarios:** The Python floor `>=3.11` without an upper bound lets `uv` pick an interpreter
  for which torch or rdkit have no wheels. (F14)
* **Points for Improvement:** An 8/10 score is optimistic while the dependency set does not lock (F1).
  Re-score after resolve settles F1 and F2.

### §3 Scope Analysis
* **Clarifying Questions:**
  - Are `ConformerEnsemble`, `PotentialResult`, `ThermoResult`, `VibrationalMode` and connectivity
    validation in scope? (F8)
  - Where does the example fixture live? (F17)
* **What-If Scenarios:** The unpacked starter is "never imported or executed by the product", but
  linters and `pytest .` read it. (F4)
* **Points for Improvement:** Add "the unpacked reference is excluded from all quality gates" to scope.
  Add an explicit out-of-scope line for the models F8 leaves undecided.

### §4 User Stories Analysis
* **Clarifying Questions:**
  - US-009: what is the "rounding tolerance" when rounding is a grid? (F6)
  - US-004: which seat runs it, and when? (F11)
  - US-011: what bounds "every difference"? (F15)
  - US-012: which diff command? (F16)
* **What-If Scenarios:**
  - US-005 passes while `charge: "1"` or a duplicated `charge:` key is accepted. (F9)
  - US-006 passes while an attachment anchor sits in the delete list. (F19)
  - US-002 "in CI" is never observed, because nobody pushes. (F14)
* **Points for Improvement:** Split US-004 (F26). Make US-009, US-011 and US-012 mechanically checkable
  (F6, F15, F16). Add the missing invariants to US-005 and US-006 (F9, F19).

### §5 Technical Specifications Analysis
* **Clarifying Questions:**
  - Is the cache key versioned, and does it include the constraint set and engine identity? (F5)
  - What is the store's write policy? (F7)
  - Which CUDA line do the gpu4pyscf, cupy and torch stack follow? (F10)
  - Which environment does the licence gate audit? (F2, F3)
* **What-If Scenarios:**
  - A `failed` retry overwrites a `completed` artifact and resume re-runs a 6-hour frequency job. (F7)
  - A PySCF upgrade serves old energies under the same keys. (F5)
  - A `constrained_preopt` with a different frozen core hits the cache. (F5)
  - v0.8.0 runs two workers and gets `database is locked`. (F7)
  - Two seats run `uv sync --extra …` in the same `.venv` at once. (F11)
* **Points for Improvement:**
  - A canonical, versioned key spec (F5, F6).
  - A store state machine, migrations and WAL (F7).
  - Lint and test exclusions for `docs/prd/**` (F4).
  - `uv sync --locked` in CI, plus `.python-version` (F14).
  - Per-module mypy overrides (F13).
  - A frozen engine-tag vocabulary (F22).
  - Ledger globs for every file (F24).
  - A note on payload size (F25).

### §6 Negative Constraints Analysis
* **Clarifying Questions:**
  - "In-process dependency" is undefined: direct only, or also transitive? Installed or imported? (F2)
  - "DO NOT import `ase` … in `src/`" is grep-observable, but importing `mace` may import `ase`
    transitively. Does that violate it? (F2)
* **What-If Scenarios:**
  - **Licence item.** "DO NOT add any in-process dependency that is not MIT…" is contradicted on day one
    by the declared set (ase LGPL, matscipy LGPL, NVIDIA wheels). As written, it is a slogan with a
    loophole. (F2)
  - **`yaml.load` item.** "DO NOT use `yaml.load`" leaves `yaml.unsafe_load` and
    `yaml.load(Loader=FullLoader)` open. (F27)
  - **Charge and spin.** "DO NOT give `charge`/`spin_multiplicity` a default" holds, but coercion and
    duplicate keys reach the same harm. (F9)
* **Points for Improvement:**
  - The remaining items are specific and observable: stage-bundled keys, no engines, no starter copy, no
    `PRDs/` writes, no push, no GPU in tests.
  - Add the F27 list.
  - Rewrite the licence item as an observable check: the allow-list passed to the gate (F3).

### §7 Risks & Mitigation Analysis
* **Clarifying Questions:** The "register incompleteness" mitigation is an audit diff-check, but by what
  tool? (F15)
* **What-If Scenarios:** "Heavy installs slow CI" understates it. With the extras, the install cannot
  resolve at all. (F1)
* **Points for Improvement:** Add risks for unresolvable optional extras (F1), CUDA 12/13 runtime mixing
  (F10), a stale cache after an engine upgrade (F5), and the living `PRDs/` plan invalidating the
  plan-copy register (F16).

### §8 Success Metrics Analysis
* **Clarifying Questions:**
  - "`pip-licenses` reports zero GPL/LGPL/AGPL" — in which environment, and with partial matching? (F3)
  - "Matches a fresh diff" — which diff? (F16)
* **What-If Scenarios:** The acceptance gate records "a passing GPU4PySCF SCF", but "passing" is undefined.
  A converged wrong energy meets the metric. (F10)
* **Points for Improvement:** Make every metric a command plus an expected result. Restate "in CI" as
  locally observable (F14).

### Blast radius (derived by reading, not by the tool)
Greenfield: there is no `architecture.yml`, so no existing node breaks. The contract surfaces the next
versions will consume are:
- **`eta_rxncat_core`** (`MolecularState`, `StageConfig`, `ReactionGraph`, `AtomMappingSpec`,
  `ThermoConfig`, and the F8 gaps), consumed by v0.2.0–v0.8.0.
- **`eta_rxncat_store`** (key, schema, status), consumed by the v0.2.0 engines and v0.8.0 resume.
- **`eta_rxncat_hw_probe`** (budget API), consumed by the v0.2.0 PySCF VRAM fallback.
- **`eta_rxncat_scaffold`** (lock, extras, licence gate), consumed by every version.

F5, F7, F8, F12 and F22 are the findings whose cost grows with each later version if they are deferred.

---

## Part C

### Questions only TJ can answer (intent, not design)
1. **Licence policy (F2).** The plan's MLIP engines bring LGPL packages into the environment: `mace-torch`
   needs `ase` and `matscipy`, and `fairchem-core` needs `ase`. Is a copyleft package that is *installed
   but never imported* by `eta_rxncat` acceptable? If not, are MACE and UMA via these packages still in
   the plan? And are NVIDIA's proprietary CUDA runtime wheels exempt from the "MIT/BSD/Apache only" rule?
2. **MACE and UMA together (F1).** Today the two packages cannot be installed in one environment (e3nn
   0.4.4 vs ≥0.5). Must one workflow use both, for example MACE pre-optimization followed by UMA? Or are
   separate, mutually exclusive environments acceptable?

### Checked and found sound
- **Plan-copy facts.** The two-variant analysis is correct: `PRDs/` md5 `4dfe31a0…` = v0.7.0, v0.9.0 and
  v1.0.0; `a13d8960…` = v0.1.0–v0.6.0 and v0.8.0. The 14-hunk count holds for `diff -U0`; only the
  method is unpinned (F16).
- **Starter inventory.** The draft's 23-file inventory matches `unzip -l`.
- **Known register entries.** The ruff rule set, `uv pip install --system`, the 0.80 × total budget and
  the `find_spec`-only probe depth all match the starter code.
- **Dependency direction.** The rule (`core` imports only numpy, pydantic, pyyaml and the stdlib; `core`
  must not import `store` or `utils`) is consistent with `python.md`.
- **Stage-decomposed keys.** One key per stage is correctly made a requirement and a negative constraint.
- **Out-of-scope list.** It matches the plan's version boundaries and keeps v0.1.0 free of engines.
- **Host fact.** `nvidia-smi` shows compute capability 12.0 and driver 595.99.02, which supports CUDA 13
  and 12.8+, so the plan's `sm_120` assumption holds for this host.
- **Constraints left out of the challenge.** `PRDs/` read-only, no push, HACF root files untouched and no
  other zip unpacked are specific, and I raise no challenge to them.

---

**Next:** `/hyper-resolve` triages F1–F27. **F1 and F2 should be settled before resolve spends effort**:
the dependency set does not lock, and its licence status is a decision for TJ (Part C, Q1–Q2).
