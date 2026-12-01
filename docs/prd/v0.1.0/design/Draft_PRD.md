---
intent: 'Stand up the Eta-RxnCat v0.1.0 foundation: a uv-managed MIT Python package with CI, a hardware capability probe, Pydantic v2 core schemas with a YAML/JSON ReactionGraph loader, and a stage-decomposed SQLite artifact store.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: []
---

# SuperPRD: Eta-RxnCat v0.1.0 — Repo Scaffold, Hardware Gate & Core Schemas

> **Status: draft complete, for red team.** Items labelled **TJ** were decided by TJ and are
> quoted. Items labelled **architect default** were not put to TJ. They are low-stakes calls the
> architect made, and later stages may challenge them.

## Intent

v0.1.0 is the first of ten consecutive versions (v0.1.0 → v1.0.0) of Eta-RxnCat. It builds no
chemistry engine. It delivers the foundation every later version imports: the package layout,
the quality gates, a hardware probe for the target workstation, the data contracts (`core/`),
and the cache that makes later workflows crash-safe and incremental (`store/`).

## 1. Introduction & Goals

**Problem.** The authoritative plan (`PRDs/Eta-RxnCat_Living_Master_Plan.md`) describes
Eta-RxnCat as a permissively licensed library and adaptive workflow engine for homogeneous
organometallic and organocatalytic reaction mechanisms. Every later milestone builds on the
shared data contracts and the cache-key scheme: engines (v0.2.0), conformers (v0.3.0), mapper
(v0.4.0), TS optimizer (v0.5.0) and the rest. Contracts that are wrong or loose now are
inherited by every later version.

**Solution overview.** Three units of work, matching the Master Plan's PRs #1–#3 for v0.1.0:
1. **Repo scaffold.** `pyproject.toml` (MIT, `uv`-managed), the `src/eta_rxncat/` layout, a
   README with homage to `nMap` (Mustard, Wender & Cheong, *ACS Catal.* 2015) and
   `Eta_Scripts`, contributor/PR rules, and GitHub Actions CI (`ruff`, `mypy`, `pytest`,
   `pip-licenses` blocking GPL/LGPL).
2. **Hardware probe.** `eta_rxncat.utils.hw_probe` verifies PyTorch CUDA `12.8+` (`sm_120`),
   `GPU4PySCF` (`1.8.0+`) JIT/native kernel execution, and 8 GB VRAM ceiling detection
   (Master Plan PR #2).
3. **Core schemas and store.** Pydantic v2 models (`MolecularState` enforcing per-step
   `charge` and `spin_multiplicity`, `AtomMappingSpec`, `StageConfig`, `ReactionGraph`, a
   `ThermoConfig` with Grimme `qRRHO` and 1 M standard state), a YAML/JSON loader/validator,
   and a stage-decomposed SQLite artifact store (`eta_rxncat.store`) (Master Plan PR #3).

**Audience.** TJ (computational chemist, project owner) and the agents and contributors who
build v0.2.0+ against these contracts. The runtime target is a local workstation with an
NVIDIA RTX 5060 (8 GB VRAM, Blackwell `sm_120`). CPU-only machines, CI included, are
first-class.

**Inputs (read-only).**
- `PRDs/Eta-RxnCat_Living_Master_Plan.md`, **authoritative** (TJ, Q1).
- `PRDs/Eta-RxnCat-v0.1.0.zip`, unpacked to `docs/prd/v0.1.0/`. **Reference only** (TJ,
  Q2). It contains 23 files: a starter `pyproject.toml`, `README.md`, `AGENTS.md`,
  `.gitignore` and `.github/workflows/ci.yml`; `src/eta_rxncat/{__init__,cli}.py`,
  `core/{models,reaction_graph}.py`, `store/artifact_store.py`, `utils/hw_probe.py`; empty
  packages for `conformers`, `engines`, `mapping`, `optimize` and `orchestrator`; two unit
  test files; `tests/e2e/fixtures/example_reaction_graph.yaml`; and an older Master Plan copy
  that is not authoritative.

**TJ's decisions, quoted.**
From the lead's handoff (`<queue-item>`):
- Goal: "The living master plan + start with V0.1.0 then V0.2.0 and so on till V1.0.0. Zips
  should be unpacked in repo as needed in appropriate sub directories."
- Unpack each zip only when its version is up, into a fitting subdirectory, NOT into
  `PRDs/`. `PRDs/` is TJ's: never edit, move or delete anything in it.
- Never push. TJ owns pushes.
- HACF stays at v0.6.0 until TJ says otherwise.

From the interview (see the log at the end):
- Q1: "A". The `PRDs/` copy is authoritative for v0.1.0 and later. The zip copy is reference
  only. No ~60-atom test in v0.1.0.
- Q2: "B use it as reference only. Keep a list of the discrepancies so that if needed, we can
  go through each of them and fix any issues that arise."

## 2. Confidence Mandate

**Score: 8/10.**

Settled:
- Plan authority (Q1).
- The starter is reference only, with a discrepancy register (Q2).
- License and hardware constraints, which the authoritative Master Plan states ("Known
  Constraints").
- Coding gates, set by `.agents/rules/`.

Derived from the authoritative plan, so not asked:
- **VRAM budget is 6.5 GB.** "auto-fallback to CPU `PySCF` above ~6.5 GB VRAM budget"
  (Master Plan, Hardware Constraint). The starter's `0.80 × total` (6.4 GB) is a discrepancy
  to record (D-list, §5).
- **Actors.** There are two: TJ at the CLI, and CI. There are no network services, no auth
  and no multi-user state. v0.1.0 reads graph files and writes only to the SQLite path it is
  given.
- **No novel (non-deterministic) outputs.** Every v0.1.0 output is checked deterministically.
  The hardware report depends on the environment but is checked by its fields, not against
  golden text. Nothing goes through `tests/candidate_outputs/`.

Decided by TJ:
- **GPU kernel proof (Q3): "A".** The rest is the operator's restatement, not TJ's words:
  an opt-in smoke test (`hardware-check --smoke` and a `@pytest.mark.gpu` test) runs one
  H₂O/STO-3G GPU4PySCF SCF and one PyTorch CUDA op. "v0.1.0 is accepted only after it passes
  and its output is recorded."
- **Amendment to Q3 (07:52Z), verbatim:** "Build, install, and run these autonomously as to
  move on to the next step/question." The rest is the operator's gloss, not TJ's words: the
  team installs the dependencies and runs the smoke test itself on this host's RTX 5060 Ti
  (8151 MiB, driver 595.99.02, visible to `nvidia-smi`). TJ does not run it by hand. The same
  applies to every build, install and run step. TJ is brought only real decisions (scope,
  trade-offs, ambiguities).

Architect defaults, not put to TJ (low stakes; red team and resolve may challenge them):
- **Python floor `>=3.11`.** The rules say "Python 3.10+", which 3.11 satisfies. The plan's
  stack (PyTorch `>=2.7.0+cu128`, current RDKit) targets 3.11. This is a register entry only if
  it differs from the starter, which it does not.
- **Contributor rules go in a new `CONTRIBUTING.md`.** The starter's `AGENTS.md` content
  (branching, clean-room and license guardrails, numerical standards, required checks) is
  rewritten for this repo's branch model and `uv` commands. The root `AGENTS.md` stays
  HACF-managed. Register entry.
- **Full runtime dependency set declared now** (§5 Dependencies).
- **Unpack location `docs/prd/v0.1.0/`** (delegated to the architect by the lead).

Remaining uncertainty (the reason the score is not 10):
- Whether the rewritten cache-key and schema contracts will hold for v0.2.0+ without a
  `v0.1.x` patch. The red team should attack §5 Contracts.
- The GPU smoke test depends on this host's state (driver, CUDA and GPU4PySCF wheel). A
  failure there blocks v0.1.0 acceptance by design (Q3).

## 3. Scope

### In scope (v0.1.0 only)
- Unpack `PRDs/Eta-RxnCat-v0.1.0.zip` into `docs/prd/v0.1.0/` (the architect's call, as
  delegated by the lead). Those files are reference input and are never imported or executed
  by the product.
- Product code, written fresh at the repo root: `pyproject.toml`, `uv.lock`,
  `src/eta_rxncat/`, `tests/`, `.github/workflows/ci.yml`, `README.md`.
- The repo scaffold, CI, hardware probe, core schemas, YAML/JSON loader and validator,
  stage-decomposed SQLite store, and their unit tests.
- A minimal CLI with `eta-rxncat hardware-check` and `eta-rxncat validate <graph>`. v1.0.0
  finalizes the full CLI.
- An example ReactionGraph fixture that `validate` accepts.
- **The starter-code discrepancy register** `docs/prd/v0.1.0/DISCREPANCIES.md` (TJ, Q2; see §5).
- **The plan-copy discrepancy register** `docs/prd/PLAN_DISCREPANCIES.md`, seeded for all ten
  zips (TJ, relayed 07:45Z; see §5). Seeding it means reading each zip's Master Plan copy into
  a temp directory. That is not unpacking the zip into the repo.

### Out of scope (explicitly)
- **Any compute engine** (RDKit FF, xTB, MACE, UMA, PySCF/GPU4PySCF calculations). That is
  v0.2.0. The v0.1.0 probe's single smoke SCF is a capability check, not an engine.
- Conformer generation, GS optimization and Boltzmann ensemble *computation* (v0.3.0).
- Kabsch alignment, atom surgery and R-group grafting (v0.4.0). v0.1.0 only *validates*
  mapping specs.
- TS optimization and frequency validation (v0.5.0). Selectivity and `% ee` (v0.6.0).
- Enumeration and multi-template fallback *selection* (v0.7.0). A template rank may exist as
  a field only.
- The orchestrator and DAG scheduler, pruning-rule *evaluation*, crash-resume logic, and
  ESM/TOF (v0.8.0). Pruning rules are a validated schema only. Priority ordering is a sort,
  not a scheduler.
- The covalent topology audit, CSV/JSON reporting and the E2E fixture harness (v0.9.0).
- CLI commands beyond `hardware-check` and `validate` (v1.0.0). Any GUI or visualizer
  (v1.1.0+).
- A ~60-atom organometallic VRAM test run (TJ, Q1: "No ~60-atom test in v0.1.0.").
- Copying the starter code into `src/` or `tests/` (TJ, Q2: reference only).
- Fixing discrepancies the register records. Fixes happen later, one by one, when TJ decides
  (TJ, Q2: "if needed, we can go through each of them").
- Unpacking any other version's zip.
- Editing, moving or deleting anything in `PRDs/`.
- Overwriting HACF's root `AGENTS.md`, `CLAUDE.md` or the HACF managed block in `.gitignore`.
- Pushing, tagging a release, or opening a PR. TJ owns those.
- A GPU in CI.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As TJ, I want `uv sync` to install the package and dev tools from a committed lockfile so that every machine gets the same environment. | `uv sync` exits 0 on a clean clone. `uv.lock` is committed. `uv run python -c "import eta_rxncat; print(eta_rxncat.__version__)"` prints `0.1.0`. | P0 |
| US-002 | As TJ, I want lint, type check, tests and a license audit to run locally and in CI so that no defect or copyleft dependency lands unseen. | `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src` (strict), `uv run pytest tests/unit` and `uv run pip-licenses --fail-on="GPL;LGPL;AGPL"` each exit 0. `.github/workflows/ci.yml` runs the same commands from the lockfile. | P0 |
| US-003 | As TJ, I want `eta-rxncat hardware-check` to report the GPU, compute capability, PyTorch/CUDA and GPU4PySCF versions, total VRAM and the 6.5 GB active budget so that I know which backends later versions can use. | Prints a JSON report and exits 0. On a CPU-only host it reports CUDA unavailable, with a note. On the RTX 5060 it reports compute capability `12.0`, total VRAM and a 6.5 GB budget. Versions below PyTorch CUDA 12.8 or GPU4PySCF 1.8.0 are flagged. | P0 |
| US-004 | As TJ, I want the probe to prove that a GPU4PySCF kernel actually runs on my card so that "installed" is never mistaken for "works". | TJ, Q3 "A", amended 07:52Z: `eta-rxncat hardware-check --smoke` and a `@pytest.mark.gpu` test run one H₂O/STO-3G GPU4PySCF SCF and one PyTorch CUDA tensor op, and report pass/fail with timings as JSON. Without a GPU, or without `gpu4pyscf`/`torch`, `--smoke` reports "skipped" with the reason and exits non-zero. The default `pytest` run deselects `gpu` tests. **Acceptance gate:** the team runs it on this host's RTX 5060 Ti, it passes, and its JSON output is committed to `docs/prd/v0.1.0/GPU_SMOKE_RESULT.json` (see §5). | P0 |
| US-005 | As a later-version developer, I want `MolecularState` to reject any structure without an explicit integer `charge` and a `spin_multiplicity` ≥ 1 so that charge and spin are never silently defaulted. | A missing `charge` or `spin_multiplicity` raises a validation error. Multiplicity 0 raises. A symbol/coordinate count mismatch raises. Coordinates that are not N×3 raise. Out-of-range active-atom indices raise. | P0 |
| US-006 | As a later-version developer, I want the atom-mapping spec to enforce ordered `keep`/`delete`/`alignment` index lists so that the v0.4.0 mapper receives valid surgery specs. | Overlapping keep/delete raises. Duplicate alignment indices raise. An alignment index in the delete list raises. Fewer than 3 alignment atoms raises. List order survives round-trip. Indices are bounds-checked against their template's atom count. | P0 |
| US-007 | As TJ, I want to write a ReactionGraph in YAML or JSON and have `eta-rxncat validate` accept or reject it with a clear message so that I can author fixtures before any engine exists. | `validate` on the example fixture exits 0 and prints the node/edge counts and priority order. Duplicate node ids, unknown edge endpoints and unknown pruning-rule references each fail with a message that names the offender. An unsupported extension fails. A YAML → model → JSON → model round-trip is equal. | P0 |
| US-008 | As TJ, I want thermochemistry settings to default to Grimme quasi-RRHO and a 1 M standard state so that no later version silently uses the gas-phase 1 atm standard state. | A default `ThermoConfig` has Grimme qRRHO and 1 mol/L, plus temperature, pressure and the qRRHO cutoff (defaults per §5 contracts). Non-positive values raise. | P0 |
| US-009 | As a later-version developer, I want each computational stage cached under its own content key, built from the input geometry and that stage's settings, so that a crashed run resumes and a new solvation stage reuses completed upstream stages. | Same state and same stage give the same key. Changing any stage setting, the charge, the multiplicity or the geometry beyond the rounding tolerance gives a different key. `put` then `get` returns the payload. A different stage on the same geometry misses. Only completed artifacts are returned. | P0 |
| US-010 | As TJ, I want the README to credit `nMap` (2015) and `Eta_Scripts` and state the licensing philosophy so that the project's heritage and license firewall are on record. | The README contains the citation with DOI `10.1021/cs501828e`, a licensing section and a `uv` quickstart that works. | P1 |
| US-011 | As TJ, I want a durable list of every way the rewrite differs from the starter code so that, if something breaks, I can review and fix each one. | `docs/prd/v0.1.0/DISCREPANCIES.md` exists and follows the §5 format. Every difference in the §5 categories between `src/`/`tests/`/config and `docs/prd/v0.1.0/` has an entry. Audit checks it is complete. | P0 |
| US-012 | As TJ, I want a durable list of every place the authoritative Master Plan differs from the plan copy inside each version zip so that I can review which text the build follows. | `docs/prd/PLAN_DISCREPANCIES.md` exists and follows the §5 format. It has one entry per diff hunk between `PRDs/Eta-RxnCat_Living_Master_Plan.md` and each zip's copy, for all ten zips. PD-001 is v0.1.0 PR #2 (the ~60-atom test). Each entry lists the zips it applies to, quotes both texts and names the text the build follows. | P0 |

## 5. Technical Specifications

### Architecture and trade-offs
Layout, from the authoritative plan: `src/eta_rxncat/{core,store,engines,conformers,mapping,
optimize,orchestrator}/`, plus `utils/` (the probe lives at `eta_rxncat.utils.hw_probe`) and
`cli.py`. In v0.1.0 only `core`, `store`, `utils` and `cli` carry code. The other five are
empty packages with a docstring.

Dependency direction:
- `core` imports only `numpy`, `pydantic`, `pyyaml` and the stdlib.
- `store` imports `core`.
- `utils` imports nothing from the package.
- `cli` imports `core` and `utils`.
- `core` must not import `store`, `utils` or any engine (`python.md`: "`core/` should NOT
  import from implementation details").

**The starter is reference only (TJ, Q2).** The builder writes fresh code from the
requirements in this document. Where the authoritative plan or this document is silent, the
builder may follow the starter, and every place it does not is recorded in the register.
Repo rules govern style and tooling directly, with no conflict to resolve: `python.md`
(ruff `E,F,W,I,D`, Google docstrings, `pathlib` only, no mutable globals, no bare `except`),
`package-management.md` (`uv`, committed `uv.lock`), `testing.md` and `security.md`.

### The discrepancy register (TJ, Q2)
- **Where:** `docs/prd/v0.1.0/DISCREPANCIES.md`, next to the unpacked reference, and
  committed. It is not under `spec/process/`, which is commit-blocked.
- **Who writes it:** the **builder** (`/hyper-execute`), in the same commit as the code that
  creates or removes a discrepancy. Each MiniPRD commit leaves the register current.
- **Who checks it:** the **audit** (`/hyper-audit`). A difference present in the code but
  missing from the register is an unmet requirement, which means FAIL.
- **Who decides fixes:** TJ. Nobody changes code to "fix" an entry without TJ's word.
- **What counts as a discrepancy.** Any difference from the starter in:
  - module or file paths, public class/function/field names, field types, required-vs-default
    status and default values (including `charge`/`spin_multiplicity`, qRRHO mode and cutoff,
    1 M concentration, temperature and pressure);
  - validation rules and error behaviour;
  - the cache-key scheme (what is hashed, the rounding, the hash function, the composition);
  - the SQLite schema (table, columns, keys, indexes, status values);
  - CLI commands, arguments and output;
  - the probe's checks and its VRAM budget;
  - dependencies and version pins, the Python floor, and the ruff/mypy/pytest configuration;
  - CI steps;
  - the fixture file's shape.

  Purely cosmetic differences (formatting, comments, docstring wording) are not entries.
- **Entry format:** one table row per discrepancy:

  | ID | Area | Starter (`docs/prd/v0.1.0/…`, file:line) | Rewrite (path:line) | Reason | Status |
  |---|---|---|---|---|---|
  | D-001 | hw_probe VRAM budget | `0.80 × total` (`utils/hw_probe.py`) | fixed 6.5 GB | Master Plan: "~6.5 GB VRAM budget" | open |

  `Status` is `open` (recorded, not reviewed), `accepted` (TJ keeps the rewrite) or `fix`
  (TJ wants it changed). The builder writes `open` only.
- **Known entries at draft time**, derived by reading. The builder confirms each one, and the
  final list is whatever the code actually does:
  - VRAM budget: starter `0.80 × total` (6.4 GB) vs plan 6.5 GB.
  - Probe depth: the starter only checks importability (`find_spec`) vs the plan's "verifying
    … kernel execution".
  - ruff rule set: starter `E,F,I,UP,B,SIM,RUF` with no `D` vs repo `E,F,W,I,D` with Google
    docstrings.
  - Install: the starter has no lockfile and CI runs `uv pip install --system` vs repo `uv
    sync` from a committed `uv.lock`.
  - `.gitignore`: the starter's entries (venv, caches, `*.sqlite`, `.eta_cache/`) are added
    outside HACF's managed block.
  - Branch model: the starter's `feat/*` with one PR per unit vs this rig's single
    `feature/eta-rxncat-v0.1.0` branch with one commit per MiniPRD.

### The plan-copy discrepancy register (TJ, relayed 07:45Z)
TJ, verbatim: "Also want to build a list of discrepancies between the master plan and the ziped
files. Example the 60 atom test for v0.1.0".

- **Where:** `docs/prd/PLAN_DISCREPANCIES.md`, committed. It is a single cross-version file,
  because one plan copy is shared by several zips.
- **Who writes it:** the **builder**, in the v0.1.0 scaffold commit. It is seeded for all ten
  zips, because the comparison only needs each zip's plan copy and not an unpack.
- **Who keeps it current:** each later version's **architect** confirms the entries for that
  version, and records any new ones in its Draft_PRD, when the zip is unpacked. That version's
  builder lands them in the file. The audit checks the file against a fresh diff.
- **Who decides:** TJ reviews entries. The rule is that the build follows the authoritative
  `PRDs/` copy (TJ, Q1), so every entry's "build follows" is `PRDs/` unless TJ overrides it.
- **Entry format:** one row per diff hunk:

  | ID | Version(s) affected | Section / PR | Authoritative text (`PRDs/…`) | Zip copy text | Zips carrying this copy | Build follows | TJ status |
  |---|---|---|---|---|---|---|---|
  | PD-001 | v0.1.0 | PR #2 (feat/hw-probe) | "…and 8 GB VRAM ceiling detection." | "…and 8 GB VRAM ceiling detection on a ~60-atom organometallic test molecule." | v0.1.0–v0.6.0, v0.8.0 | `PRDs/` (TJ, Q1: "No ~60-atom test in v0.1.0.") | decided |

  `TJ status` is `open` or `decided`. Only TJ moves an entry to `decided`, except PD-001,
  which Q1 already decided.
- **What the architect found at draft time** (by hashing each zip's plan copy, read in a
  scratch directory):
  - The ten zips carry only **two** plan variants.
  - v0.7.0, v0.9.0 and v1.0.0 carry a copy **byte-identical** to `PRDs/` (md5 `4dfe31a0…`),
    so they have no entries.
  - v0.1.0–v0.6.0 and v0.8.0 carry one identical **older** copy (md5 `a13d8960…`, 13,840 B).
    It differs from `PRDs/` in 14 diff hunks, and each hunk becomes one entry. In that older
    copy the roadmap has **no v0.7.0 or v0.9.0 milestone**: its v0.8.0 is "Full Catalytic
    Cycle Orchestrator & Energetic Span Model (Human Fixture Tier 5)" with PRs #14–15, and its
    v1.0.0 adds "Multi-Template Enumeration". It also differs in done-criteria text (e.g.
    PR #9 "<0.1 Angstrom core RMSD on Rh(I) (5+2)"; PR #10 "TRIC P-RFO … covalent-graph
    topology guard"; PR #8 "plus incremental solvation stage test").
  - Implication for later cycles, flagged for the lead: the v0.8.0 zip's starter code may
    follow the older numbering and scope. Its architect pass should check that first.

### GPU smoke acceptance (TJ, Q3)
- The builder ships `--smoke` and the `gpu`-marked test, and proves the CPU path: the
  skipped/unavailable report and its exit code.
- **The team runs it** (TJ, amended 07:52Z). The build and audit seats install the extras
  (`uv sync --extra gpu --extra mlip`) and run `uv run eta-rxncat hardware-check --smoke` and
  `uv run pytest -m gpu` on this host's RTX 5060 Ti. No run request goes to TJ.
- The output is recorded verbatim in `docs/prd/v0.1.0/GPU_SMOKE_RESULT.json`, along with the
  commit sha it ran against and the host facts it reports (device, compute capability,
  driver, torch/CUDA and gpu4pyscf versions). v0.1.0 is not accepted until that file exists
  and shows a pass.
- If the GPU run fails, report it to the lead as a finding, with the output. Do not work
  around it (no skipping, no CPU substitution, no loosened criteria). TJ is brought in only if
  the fix needs a real decision.

### Blast radius
Greenfield. `spec/compiled/architecture.yml` does not exist, so this is **not delta mode** and
no existing nodes are touched. Expected new nodes, created through the ledger scripts and not
by hand:
- `eta_rxncat_scaffold` (pyproject, CI, README, register)
- `eta_rxncat_core` (`core/`)
- `eta_rxncat_store` (`store/`, depends_on core)
- `eta_rxncat_hw_probe` (`utils/hw_probe.py`)
- `eta_rxncat_cli` (`cli.py`, depends_on core and hw_probe)

### Execution checklist
1. Unpack `PRDs/Eta-RxnCat-v0.1.0.zip` into `docs/prd/v0.1.0/`. Nothing is written into
   `PRDs/` or over HACF's root files. Create `DISCREPANCIES.md` with its header. Seed
   `docs/prd/PLAN_DISCREPANCIES.md` from the ten plan copies (US-012).
2. Scaffold: `pyproject.toml` via `uv` (MIT; runtime and dev dependencies), the package
   layout, README, CI, and `.gitignore` additions. Run `uv lock` and `uv sync`. Register
   entries.
3. Hardware probe per US-003/US-004. Its unit tests run CPU-only. Register entries.
4. Core schemas, loader and store, with unit tests for US-005 to US-009. Register entries.
5. Every gate command in US-002 exits 0, and the register is complete.

### Contracts (requirements, not starter specifics)
- **Molecular state:** element symbols (≥1), Cartesian coordinates in Å (N×3), `charge: int`
  (required, no default), `spin_multiplicity: int ≥ 1` (2S+1; required, no default),
  0-based active-atom indices, free-form scalar metadata.
- **Atom mapping spec:** ordered 0-based `keep`, `delete` and `alignment` lists (alignment
  ≥ 3, unique), plus attachment anchors. Keep and delete are disjoint. Alignment ∩ delete = ∅.
- **Stage config:** a stage kind (conformer search, constrained pre-opt, geometry opt,
  frequency, single point); an engine tag from the plan's engine set (`rdkit_ff`, `xtb`,
  `mace`, `uma`, `pyscf`); method; basis; and solvation (`none`, `ddcosmo`, `pcm`, `alpb`,
  where any model other than `none` needs a solvent or a dielectric).
- **Thermo config:** Grimme qRRHO and 1 M standard state by default. The other defaults
  follow the starter (298.15 K, 1 atm, ω₀ = 100 cm⁻¹) unless the builder records otherwise.
- **ReactionGraph:** nodes (id, label, kind ∈ reactant / intermediate / transition state /
  product / off-cycle sink, priority tier ≥ 1, ≥1 template geometry with its mapping spec,
  optional per-node stages), edges (source → target), default stages, thermo config, and
  pruning rules (validated references only). Loaded from `.yaml`/`.yml` with
  `yaml.safe_load` or from `.json`. Anything else is an error.
- **Cache key:** a deterministic content hash of the input geometry (symbols, rounded
  coordinates, charge, multiplicity) composed with a deterministic hash of the stage's
  settings. One key per stage, never one per bundle of stages.
- **Store:** SQLite, persisted under a configurable path. Idempotent `put`. `get` returns
  only completed artifacts. Stage kind and engine are queryable.

### Dependencies
Runtime, from the starter: `numpy`, `scipy`, `pydantic>=2`, `pyyaml`, `rdkit`, `geometric`,
`pyscf`. Optional `gpu` extra (`gpu4pyscf-cuda12x>=1.8.0`) and `mlip` extra (`torch>=2.7`,
`mace-torch`, `fairchem-core`). Dev: `pytest`, `pytest-cov`, `ruff`, `mypy`, `types-PyYAML`,
`pip-licenses`.
**Architect default:** declare the full runtime set now, even though v0.1.0 imports
only `numpy`, `pydantic` and `pyyaml`, so the license audit covers the real dependency set from
day one. Any version pin that differs from the starter goes in the register.

## 6. Negative Constraints
- **DO NOT** import `ase`, `sella`, `tblite` or `psi4` anywhere in `src/eta_rxncat/`.
- **DO NOT** add any in-process dependency that is not MIT, BSD, Apache-2.0, ISC or PSF.
- **DO NOT** give `charge` or `spin_multiplicity` a default value on any model.
- **DO NOT** bundle multiple stages into one cache key.
- **DO NOT** implement any compute engine, optimizer, mapper, scheduler or pruning evaluator.
- **DO NOT** use `yaml.load` (only `yaml.safe_load`) or `pickle`.
- **DO NOT** copy the starter files into `src/` or `tests/`, or import from `docs/prd/`.
- **DO NOT** change code to "fix" a register entry without TJ's decision.
- **DO NOT** unpack any zip into the repo to build the plan-copy register. Read the plan
  copy only (e.g. `unzip -p` into a temp directory).
- **DO NOT** write into, move or delete anything in `PRDs/`.
- **DO NOT** overwrite HACF's root `AGENTS.md`, `CLAUDE.md` or the HACF managed block in
  `.gitignore`.
- **DO NOT** make a GPU a requirement for any unit test or CI step.
- **DO NOT** push, tag or open a PR.
- **DO NOT** unpack any zip other than v0.1.0.

## 7. Risks & Mitigation
- **Rewrite drift from TJ's domain intent.** The starter encodes decisions the plan only
  names. *Mitigation:* the register makes every difference visible and reviewable (TJ, Q2).
  The contracts in §5 pin the domain-critical behaviour.
- **Register incompleteness.** A silent difference defeats it. *Mitigation:* the audit
  diff-checks the code against `docs/prd/v0.1.0/` for each category, and a missing entry is a
  FAIL.
- **Contract churn.** Later versions may need fields the v0.1.0 models lack. *Mitigation:*
  `v0.x.y` patch releases for schema refinements (Master Plan, Sub-Point Release Policy).
- **Cache-key instability.** A key built from the full settings dump changes whenever a
  defaulted field is added. *Mitigation:* the red team should judge whether a key version is
  needed.
- **Heavy installs** (`rdkit`, `pyscf`) slow CI. *Mitigation:* `uv` cache in CI.
- **The GPU path cannot run in CI.** *Mitigation:* the CPU path is unit-tested. The GPU path
  is run by the team on this host's RTX 5060 Ti (Q3 as amended), and that run gates
  acceptance. It is outside CI and depends on this host's driver, CUDA and wheel state.

## 8. Success Metrics
- All five gate commands in US-002 exit 0 locally and in CI on a clean clone.
- `eta-rxncat validate <example fixture>` exits 0. Each invalid-graph case in US-007 exits
  non-zero with a message that names the offender.
- Unit tests cover every acceptance criterion in US-005 to US-009.
- `eta-rxncat hardware-check` exits 0 on a CPU-only host. On this host's RTX 5060 Ti it
  reports compute capability `12.0` and a 6.5 GB budget.
- **Acceptance gate (TJ, Q3 as amended):** `docs/prd/v0.1.0/GPU_SMOKE_RESULT.json` exists,
  records a passing GPU4PySCF SCF and CUDA op from the team's run on this host's RTX 5060 Ti,
  and names the commit sha it ran against.
- `pip-licenses` reports zero GPL/LGPL/AGPL packages.
- `docs/prd/v0.1.0/DISCREPANCIES.md` is complete at audit (zero unrecorded differences).
- `docs/prd/PLAN_DISCREPANCIES.md` matches a fresh diff of `PRDs/` against all ten zip
  copies. At draft time that is 14 entries, each listing v0.1.0–v0.6.0 and v0.8.0.

## Interview log
Questions go to TJ one at a time, through `<seat>`. Answers are recorded verbatim.

- Q1 (Master Plan authority), row `<queue-item>`: "A". Resolution as
  relayed: "TJ: A. The PRDs/ copy is authoritative for v0.1.0 and later. The zip copy is
  reference only. No ~60-atom test in v0.1.0."
- Q2 (adopt the starter as baseline, or rewrite), row
  `<queue-item>`: "B use it as reference only. Keep a list of the
  discrepancies so that if needed, we can go through each of them and fix any issues that
  arise."
- Unprompted, relayed by `<seat>` at 07:45Z: "Also want to build a list of
  discrepancies between the master plan and the ziped files. Example the 60 atom test for
  v0.1.0". The operator's gloss, which is not TJ's words: cover all ten zips, give both texts
  and say which one the build follows, and later architect passes add to the list.
- Q3 (how v0.1.0 proves GPU4PySCF kernel execution), row
  `<queue-item>`: "A". Resolution as relayed: "Opt-in smoke test
  (hardware-check --smoke + @pytest.mark.gpu: H2O/STO-3G GPU4PySCF SCF + PyTorch CUDA op). TJ
  runs it once on the RTX 5060. v0.1.0 is accepted only after it passes and its output is
  recorded." The operator added: route the run request to TJ through `<seat>`.
- Q3 amendment, relayed by `<seat>` at 07:52Z, verbatim: "Build, install, and run
  these autonomously as to move on to the next step/question." This supersedes "TJ runs it
  once" and the routing of the run request to TJ.

## Status
Draft complete (architect). Ready for `/hyper-redteam` in a fresh context.
