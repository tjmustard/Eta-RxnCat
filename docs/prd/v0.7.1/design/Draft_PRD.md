---
intent: 'eta v0.7.1 quality release: deterministic integration tests at the real module seams (store, engines, optimize, conformers, mapping, orchestrator/selectivity, review), each proven able to fail, plus a review pass that fixes the verified known issues, removes evidenced dead code and keeps docs record-derived; no new features, no GPU/UMA.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0010, ADR-0013, ADR-0014, ADR-0015, ADR-0019, ADR-0027, ADR-0045, ADR-0047, ADR-0049, ADR-0050, ADR-0052, ADR-0053]
---

# SuperPRD: eta v0.7.1 — Integration Tests at the Module Seams & Quality Review Pass

**Draft rev 1, architect, 2026-11-26.** Queue row `<queue-item>`. This is TJ's go:
advisor relay `<queue-item>`, with the lead's placement in
`<queue-item>`.

- **Base:** the v0.7.0 release sha (TBD). Code facts below were read at `feature/eta-rxncat-v0.7.0`
  HEAD `1e07932` (slices 01–03 built). Seams that exist only after v0.7.0 name the v0.7.0 slice that
  delivers them (`missions/release-0.7.0/SPEC.md`). Resolve re-verifies every cited symbol at the
  real base sha.
- **Placement (lead):** a v0.7.1 point release. It is compiled and built right after the v0.7.0 push
  and before v0.8.0.
  - It is **not** in `PRDs/Eta-RxnCat_Living_Master_Plan.md`. It is a TJ-requested quality release,
    so it has no plan entry and no starter zip.
  - So there is no `docs/prd/v0.7.1/` starter, no DISCREPANCIES step and no PLAN_DISCREPANCIES row.
- **Lore:** `hyper_lore.py list --json` (2026-11-26) shows **no binding nodes** (no CANON, and no
  PROPOSED with `origin: user-decision`). The ADRs cited are context. The draft obeys them and
  changes none of their decisions.

### TJ decisions (verbatim; binding)

| Id | Row | Text (verbatim) | Effect |
|---|---|---|---|
| Go | `<queue-item>` | "QUALITY PASS: tests/integration has 0 test functions at every tag (the advisor's progress report). Propose and run a small, separately audited quality track: integration tests between the module seams (store, engines, mapping, orchestrator, conformers), plus a review pass for dead code, docs and known-issue follow-ups. - Your call on placement: v0.7.0 slices that don't touch v0.7.0's files, or a v0.7.1 point release right after. - Avoid branch conflicts with v0.7.0. - No GPU or UMA in the quality track while v0.7.0's E2E runs. CPU and GFN2 are fine." and "v0.7.0 stays first priority." | This mission. Its branch is cut from the v0.7.0 release sha after the push, so there is no branch conflict. CPU and GFN2 only. |
| Q1 = B | `<queue-item>` → answer `<queue-item>` | TJ answered B: "map the bare 'BSD License' classifier to an allowed id LicenseRef-BSD-classifier, so the report says 'BSD (variant not stated)'. The same packages pass." | Slice 05, R12. |
| Licence | standing | "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." + "It's fine that the engine MACE pulls in ASE just not the core." | No new dependency. The integration tests import only eta and its existing deps. |
| Phase 3 / Push / Clean room | standing | culture | Only TJ promotes. This release produces **no** candidate outputs (R7). The lead pushes on a verdict pass plus checks. Never open Eta_Scripts/nMap. Read no TS-optimizer or conformer-search source. geomeTRIC is a black box. `PRDs/` is read-only. |

**OPEN TJ questions: none.** Q1 was answered before hand-off.

## 1. Introduction & Goals

**Problem.**
- `tests/integration/` holds only `.gitkeep` at every tag. Every seam between modules is tested from
  one side with a fake on the other.
- A read-only survey of `tests/unit/` and `tests/e2e/` at `1e07932` found 12 fake engine classes, 7
  fake optimizers and one stubbed runner (`Recorder`). Six seams have **no offline test with real
  modules on both sides**:
  1. **G-1** `run_transition_state` (`orchestrator/ts.py:302`) with a real engine. Every offline test
     uses `FakeEngine` (`tests/unit/orchestrator/test_ts_runner.py:102`), and PRFO never meets a
     real engine offline.
  2. **G-2** `run_ts_ensemble_detailed` (`ts_ensemble.py:230`) with a real engine and optimizer. Its
     tests use `TagEngine`/`TagTS`/`TagRelax` (`test_ts_ensemble.py:200,218,248`) plus a monkeypatch
     at :508.
  3. **G-3** `run_selectivity` (`selectivity.py:337`) with real `run_ts_ensemble_detailed` and
     `run_species`. Both are always monkeypatched (`test_selectivity_runner.py:274-275`).
  4. **G-4** graph file → `load_reaction_graph` (`core/io.py:69`) → `run_selectivity`. No test does
     this; tests build the graph with `model_validate`.
  5. **G-5** `enumerate_candidates` (`mapping/enumerator.py:111`) with the real `graft`. `graft` is
     monkeypatched in every enumerator test (`test_enumerator.py:50,95,169`,
     `test_enumerator_charge.py:63`, `test_enumerator_crossnode.py:170`).
  6. **G-6** `reaction_free_energy` / `activation_free_energy` fed from real runner output. Only
     `test_reaction_report.py` partly does this, on the species side.
- E2E tests cover some of these with real engines, but they are `e2e`+`slow` runs measured in
  minutes to hours, and they write candidate outputs. No cheap check tells a builder that a seam
  broke.
- The lead carries a list of known issues. Each was verified in code for this draft (§5, R10–R16).

**Solution.**
- A small integration suite in two tiers. Real modules meet at each seam with no mocks across it.
  - **Tier O** is offline: the RDKit UFF engine, in the default suite, inside a measured time
    budget.
  - **Tier X** is CPU GFN2 xtb, marked and run by each audit.
- Every test is proven able to fail by a named **seam break** that the audit applies in a throwaway
  worktree.
- A review pass:
  - fixes the verified known issues;
  - removes dead code, but only on reference evidence;
  - adds a deterministic stale-reference scan for docs and docstrings;
  - keeps README and CHANGELOG claims tied to records.
- A verdict slice bumps the version to 0.7.1 and writes a record derived from the proofs.

**Audience.** The builder and audit seats (fast, honest seam regressions), the v0.8.0 scheduler work
(it builds on these seams and on R13/R14), and TJ (a release whose claims are each backed by a
command and an outcome).

### Goals (each gated in §8)

- **G1 Harness.** `tests/integration/` gets a registered `integration` marker, shared real-module
  helpers, and a policy test that forbids mocks across seams (R2, R3).
- **G2 Graph.** A new node `eta_rxncat_integration` owns `tests/integration/**`. `tests/fixtures/vX/**`
  gets the owner of the matching `tests/candidate_outputs/vX/**`. The graph stays acyclic. No core
  description change (R5, R6).
- **G3 Tier O seams.** Real store ↔ species runner ↔ RDKit engine ↔ geomeTRIC optimizer ↔ thermo;
  conformers ↔ store; real `graft` in the enumerator ↔ graph IO; reaction/barrier energies from real
  runner output (G-4 partly, G-5, G-6).
- **G4 Tier X seams.** Real P-RFO ↔ GFN2 ↔ store ↔ TS validation/thermo (G-1); real ensemble with
  relax, sampler and store on GFN2 (G-2); the TS seed fallback runner on a real enumerated candidate
  (v0.7.0 slice 05).
- **G5 Selectivity chain + review.** Graph file → load → enumerate → `run_selectivity` on GFN2 →
  score (G-3, G-4), then RunData export from that real store → lenient reader round trip → bundle
  bytes deterministic (v0.7.0 slices 07–08).
- **G6 Each test can fail.** Each integration test has ≥ 1 named seam break that makes it fail. The
  audit records the command and the failing test id (R4).
- **G7 Known issues closed.** R10–R16, each with a test that fails before the fix.
- **G8 Dead code and docs.** Evidence-gated removals; a stale-reference scan test; claims tied to
  records (R17–R19).
- **G9 Verdict.** Version 0.7.1, a CHANGELOG entry, and `docs/prd/v0.7.1/QUALITY_RESULT.json`
  derived from the proofs. It gates on real suite counts and skips (R20).

## 2. Confidence Mandate

**Score: 8/10.** The seams, the fakes and the known issues are read in code at `1e07932`. Two
facts are missing, and both are measurements, not judgement:

- **M1 (resolve, pre-build):** the CPU GFN2 wall time of the candidate Tier X inputs. Resolve picks
  the smallest input that exercises each seam. Without this, Tier X's budget is a guess. Commands are
  in §5 "Measurements for resolve".
- **M2 (slice 02, first task):** Tier O's added default-suite wall time. The budget is ≤ 60 s; over
  budget is stop-and-report.

Residual risk: Tier X tests on GFN2 must assert only things that are deterministic. xtb's
multithreaded numbers may differ in the last bits from run to run, so cross-run numeric equality is
never asserted (R7). Resolve should confirm this rule against M1's two-run output.

## 3. Scope

### In scope

1. Harness, marker, mock-policy test, the `eta_rxncat_integration` node, and fixture ownership (01).
2. Tier O integration tests (02).
3. Tier X TS seams: P-RFO, ensemble, seed fallback (03).
4. Tier X selectivity chain plus the review export round trip (04).
5. Known-issue fixes R10–R16 (05).
6. Dead-code pass, stale-reference scan, docs and docstrings (06).
7. Verdict, 0.7.1 bump, CHANGELOG, `QUALITY_RESULT.json` (07).

### Out of scope

- New features, and any behaviour change beyond R10–R16.
- GPU, UMA, MACE or PySCF runs. The MACE fix (R14) is tested offline with a stub package.
- Any new candidate output or fixture, so no Phase 3 (R7).
- `PotentialResult` strict floats and deep freeze (R15: kept as a documented limit).
- An existing store's open waiting behind an active writer (v0.8.0 crash recovery).
- Any change to `ReactionGraph` schema 1, a stage key, a cache payload, `score_selectivity`, or a
  RunData v1 field.
- A new Python dependency, including mutation-testing tools (R4 uses hand-written seam breaks).
- Ownership of `lore/`, `missions/`, `.agents/`, `.claude/`, `PRDs/` and `spec/`. These are process
  and toolchain files, not product (CLAUDE.md: HACF is the toolchain, not the subject), so they stay
  unowned (R6).
- `missions/release-0.7.0/` and `missions/release-0.6.0/` are read only.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a builder, I want a shared integration harness so seam tests are cheap to write and cannot quietly fake a seam. | Marker `integration` registered; `tests/integration/conftest.py` helpers (R3); `tests/integration/test_integration_policy.py` AST scan fails on `unittest.mock`, `monkeypatch.setattr`/`setitem`/`delattr`, and any `gpu`/`mlip_*` marker under `tests/integration/` (positive and negative cases); default suite green. | P0 |
| US-002 | As the lead, I want the new tests and the promoted fixtures owned in the graph. | `eta_rxncat_integration` (Module) owns `tests/integration/**` with `depends_on` = the nodes its files import (import scan in proof); `tests/fixtures/vX/**` added to the node owning `tests/candidate_outputs/vX/**`; acyclic; owned-file union grows only by those paths; updater once; core and engines descriptions unchanged. | P0 |
| US-003 | As a builder, I want the offline seams checked in every default run. | Tier O tests T-O1…T-O5 (R8) pass in the default suite; added wall ≤ 60 s (M2); each has its seam break failing (R4). | P0 |
| US-004 | As a builder, I want the TS seams checked against a real engine. | T-X1…T-X3 (R9) pass under `-m "integration and xtb"` with `ETA_RXNCAT_ACCEPTANCE=1` (a missing xtb fails, never skips); wall within M1's budget; each seam break fails. | P0 |
| US-005 | As a builder, I want the whole selectivity chain and the review export checked from a real graph file. | T-X4, T-X5 (R9); RunData from a real store round-trips through the lenient reader; bundle bytes equal across two writes. | P0 |
| US-006 | As TJ, I want each known issue closed or explicitly kept. | R10–R16 as specified, each with a test that fails on the base sha and passes after. | P0 |
| US-007 | As a maintainer, I want dead code removed only on evidence and stale doc references caught. | Dead-code table (R17) with evidence per row; `tests/unit/test_doc_refs.py` (R18) green and able to fail; README/CHANGELOG claims cite a record (R19). | P1 |
| US-008 | As the lead, I want a verdict that gates on real outcomes. | Version 0.7.1 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, the README Features title and `uv.lock`; CHANGELOG 0.7.1; `docs/prd/v0.7.1/QUALITY_RESULT.json` derived from the proof files (R20). | P0 |

## 5. Technical Specifications

### Resolved trade-off log

| # | Item | Decision | Detail |
|---|---|---|---|
| R1 | Placement and base | lead | A v0.7.1 point release, branch `feature/eta-rxncat-v0.7.1` cut from the v0.7.0 release sha after the v0.7.0 push. It does not overlap with v0.7.0's branch. v0.8.0 is compiled after v0.7.1 and relies on R13 and R14. |
| R2 | Marker and suite placement | architect | Every integration test carries `pytest.mark.integration`, registered in `pyproject.toml` `markers`. `addopts` does **not** deselect `integration`, so **Tier O runs in the default suite**: that is the point, a seam regression shows in every run. Tier X tests also carry `xtb`, so the existing deselection keeps them out of the default suite. Run Tier X with `ETA_RXNCAT_XTB=~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb ETA_RXNCAT_ACCEPTANCE=1 .venv/bin/python -m pytest -m "integration and xtb" tests/integration`. Under `ETA_RXNCAT_ACCEPTANCE=1` a skip is a failure (ADR-0019), so a missing binary cannot pass silently. No `gpu`, `mlip_mace`, `mlip_uma` or `slow` marker in `tests/integration/` (policy test). |
| R3 | "No mocks across the seam" | architect | **Forbidden** in `tests/integration/**`: `unittest.mock`, and `monkeypatch.setattr`/`setitem`/`delattr` (including on `ENGINE_CLASSES`). `monkeypatch.setenv`/`delenv`/`chdir` are allowed. The rule is an AST scan in `test_integration_policy.py`, with positive and negative parametrised cases. Engines come only from eta's registry, through the public recipe path (`build_engine`, `orchestrator/species.py:247`). Shared helpers live in `tests/integration/conftest.py`: real recipes (UFF; GFN2 xtb), a per-test `ArtifactStore(tmp_path / "store.db")`, loaders for the committed inputs under `tests/data/` and `tests/e2e/data/e2e5/`, a cwd-in-`tmp_path` fixture for engine tests, and a row-count helper. No helper imports from `tests/unit/` (the integration node must not depend on unit-test files). |
| R4 | Proving each test can fail | architect | Every integration test's docstring names ≥ 1 **seam break**: a minimal source edit that breaks the seam the test guards. Examples: drop the engine identity from `stage_payload` (`store/keys.py:63`); return `None` from `ArtifactStore.get`; skip `index_map` remapping in the enumerator; swap the frozen-atom list in `relax_constrained_core`; drop `expected_face` in the fallback runner; reorder sorted keys in the RunData serialiser. The slice SPEC lists each pair as `T-id ⇐ break`. **Audit:** in a throwaway worktree at the slice commit (`git worktree add <literal path>`), apply each break as a patch file, run only that test, record the command and the failing outcome, then remove the worktree with a literal path. A break that leaves the test green is a FAIL. No mutation-testing dependency is added. |
| R5 | Integration node | architect | `ensure-node --id eta_rxncat_integration --dimension Module --files 'tests/integration/**'`. `depends_on` is the import scan of `tests/integration/**`, expected to be store, core, engines, optimize, conformers, thermo, mapping, enumerator, species_runner, selectivity and review. Description ≤ 1200 chars. `tests/integration/**` is unowned today (verified: 747 of 1358 tracked files are unowned, and `tests/integration/.gitkeep` is one of them), so no node loses a file. Memory guard: `ensure-node --files` **replaces** the list, so pass the full list and check the glob count before and after. |
| R6 | Fixture ownership | architect | `tests/fixtures/**` (35 files: v0.3.0 10, v0.4.0 3, v0.5.0 11, v0.6.0 10, plus 1 top-level) is unowned (verified; v0.7.0 slice 01 audit note). Each promoted `tests/fixtures/vX/**` joins the node that owns `tests/candidate_outputs/vX/**`: v0.3.0, v0.5.0 and v0.6.0 go to `eta_rxncat_species_runner`; v0.4.0 goes to `eta_rxncat_mapping`. The top-level file goes to `eta_rxncat_scaffold`; resolve names it from `git ls-files tests/fixtures`. A promoted fixture is the reference that a candidate was checked against, so it sits with its candidate's owner. `tests/candidate_outputs/.gitkeep` → `eta_rxncat_scaffold`. Everything else stays unowned (§3). |
| R7 | Determinism and no novel output | architect | Integration tests assert **invariants**, never values compared against a stored reference: equal keys, a rerun that is all cache hits (0 new rows, 0 engine calls), payload round trips, Σw = 1, an imaginary-mode count of 1, face and connectivity gates, schema validity and equal bytes. Numbers are compared **only between a fresh result and its cache replay, with exact equality**, never across two engine runs. So no test writes to `tests/candidate_outputs/`, and none needs TJ's Phase 3. Lists are compared order-free (sorted) unless order is the contract. Any numeric tolerance a slice needs is measured in its proof first; none is guessed. |
| R8 | Tier O tests (slice 02) | architect | **T-O1** store ↔ species runner ↔ RDKit UFF ↔ `GeometricOptimizer` ↔ thermo. `run_species` on butane (`tests/e2e/data/hf1_butane.yaml`): rows are created; a rerun on the same store makes 0 rows and 0 engine calls with equal results; a fresh store gives byte-equal keys; `ThermoResult` survives a payload round trip. **T-O2** G-6: `reaction_free_energy` from two real `run_species` outputs equals its own replay from a reopened store. **T-O3** conformers ↔ engine ↔ store: `build_ensemble` (`conformers/ensemble.py:10`) through `run_species` with a conformer stage. Members are stored, the Boltzmann weights sum to 1 and the rerun is all hits. **T-O4** G-5: `enumerate_candidates` with the **real** `graft` on the committed v0.6.0 recipe (`tests/e2e/data/e2e5/t4_flexible_alkyl.yaml` and `r_ethyl_cyclopropene.xyz`). Asserts `ok` candidates, graft RMSD within the recorded refusal threshold, 0 contacts, a declared charge/multiplicity of 0/1, and byte-equal output across two runs. **T-O5** G-4 partly: an enumerated candidate graph through `dump_reaction_graph_json` → file → `load_reaction_graph` equals the original. `relax_constrained_core` with UFF already has a real test (`test_relax.py::test_uff_core_frozen_relaxation`), so it is not duplicated. |
| R9 | Tier X tests (slices 03–04) | architect | All are CPU GFN2 and follow the heavy-run rule (below). **T-X1** G-1: `run_transition_state` with the real `PRFOOptimizer` + xtb on the smallest committed TS seed that M1 shows converges (candidates: `TS1a_n.xyz`, `TS_N4.xyz`). Gates: converged, exactly 1 imaginary mode, the identity core passes (ADR-0047), the record round-trips, and the rerun is all hits with equal results. **T-X2** G-2: `run_ts_ensemble_detailed` with the real sampler, `relax_constrained_core`, `GeometricOptimizer`, P-RFO and the store on GFN2. Ensemble options are cut to the M1-measured minimum (e.g. 2 samples, `max_research` 0). Gates: seed is a member, Σw = 1, each member on the seed's face, the rerun is all hits. **T-X3** (needs v0.7.0 slice 05): the TS seed fallback runner on one real enumerated candidate (T-O4's) with rank-1 eligible. Gates: the attempt record names rank 1, no fall-through, and the rerun is all hits. The fall-through path stays unit-tested in v0.7.0. Repeating G8's construct here costs a second ensemble. **T-X4** G-3 + G-4: a committed selectivity graph **file** (the smallest that M1 measures: candidates `t4_endo_exo_unmapped.yaml` and `t4_mapped_selectivity_pruned.yaml`) → `load_reaction_graph` → `run_selectivity` with real `run_species` and `run_ts_ensemble_detailed` → `score_selectivity`. Gates: every pathway has ≥ 1 member, Σw = 1 per set, and the rerun is all hits with an equal score. **T-X5** review (needs v0.7.0 slices 07–08): export RunData from T-X4's real store. It validates against the committed `run_data.v1.schema.json`, round-trips through the lenient reader, and the bundle writer gives equal bytes twice. T-X4 and T-X5 share one module-scoped store, so the GFN2 work runs once. |
| R10 | `tests/e2e/t3.py:291` xtb `gated_on` | fix | Verified: line 291 writes `"convergence, mode count"` for xtb. 14d2da1 hand-corrected v0.5.0's record to `"convergence, mode count, identity core (forming overlap, in phase, KE)"` for n4, ts1a_n, ts1b_n and ts3a, and `"none (report-only, R32)"` for ts4a (ADR-0047). The fix makes t3 emit exactly the record's per-case text. Test: for each v0.5.0 case, the block's `gated_on` equals `docs/prd/v0.5.0/ACCEPTANCE_RESULT.json`'s. Text only; no value or gate changes. Owner: `eta_rxncat_species_runner` (`tests/e2e/**`). |
| R11 | Test-policy AST and teardown skip | fix | Verified. (a) `module_level_skips` (`tests/unit/test_test_policy.py:213`) matches only `func.value.id == "pytest"` and `from pytest import` names, so `import pytest as pt; pt.importorskip(...)` is missed. It also skips every `FunctionDef` wholesale, so decorator arguments and default arguments, which run at import, are missed. The fix collects `import pytest as X` aliases and visits `decorator_list` and `args.defaults`/`kw_defaults` (and class `bases`/`keywords`) while still skipping function bodies. It adds parametrised cases for each. (b) `pytest_runtest_makereport` (`tests/conftest.py:80`) converts a skip only when `report.when in ("setup", "call")`, so a fixture-teardown skip stays a skip under `ETA_RXNCAT_ACCEPTANCE=1`. The fix adds `"teardown"`. A pytester test shows a teardown skip fails under `=1` and stays a skip without it. Owner: scaffold (1994/2000 chars: no description growth; compress if the auditor needs a word). |
| R12 | Licence gate | fix (Q1 = B) + drop | **Dropped, already fixed:** the "dist-info without Name" and "first dist-info per name" cases are handled at `tools/licence_gate.py:333-347` (`FAIL unnamed distribution at <path>`, `FAIL ambiguous: <name> (<versions>)`) and tested at `tests/unit/tools/test_licence_gate.py:317,321`. **Fixed (TJ B):** `pyproject.toml` `[tool.eta-rxncat.licence-gate.classifiers]` `"BSD License"` → `"LicenseRef-BSD-classifier"`, which is added to `allowed`. The gate's report shows it as `BSD (variant not stated)`, and the slice picks the smallest mechanism for that label. The tests: the bare classifier resolves to the new id, passes, and the report says "variant not stated", while a `License-Expression: BSD-3-Clause` package still resolves to BSD-3-Clause. **Measured fact** (package metadata read 2026-11-26): packages judged only through this classifier are scipy (core `.venv`), plus Jinja2, sympy, mpmath, numba, omegaconf, kiwisolver, cycler, httpx, torchtnt and gitdb/smmap across the extra envs. Every gate profile's verdict is unchanged; the proof runs each profile before and after, and the PASS/FAIL sets are equal. `docs/licence-inventory.md` is updated if it names the mapping. Owner: scaffold (`tools/**`, `pyproject.toml`). |
| R13 | Store `open_timeout_s=inf` | fix (architect; v0.8.0 relies on it) | Verified, reproduced at `1e07932`. `ArtifactStore(path, open_timeout_s=float("inf"))` raises `OverflowError: cannot convert float infinity to integer` from `int(remaining * 1000)` (`store/artifact_store.py:143`). NaN is already a `ValueError`. **Decision: `inf` means "no open deadline".** The `> 0` check already admits it, so the documented contract accepts it; the crash is the defect. Each attempt's `busy_timeout` is clamped to SQLite's maximum, `2**31 - 1` ms, and the retry loop's `min(delay, remaining)` is unchanged. Docstring updated. Tests: `inf` opens a fresh store; `inf` against a held lock keeps retrying (bounded in the test by releasing the lock from a thread after about 0.5 s) and then opens; NaN and ≤ 0 still raise `ValueError`. The alternative, `ValueError` for non-finite values, is the red team's to challenge. ADR-0015 is otherwise unchanged. Owner: `eta_rxncat_store` (1804 chars). |
| R14 | MACE env leak | fix (v0.8.0 relies on it) | Verified: `mace/__init__.py:5` (`.venv-accept-mace`) sets `os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"` process-wide. eta imports it at `engines/mace.py:123`. eta's own load passes `weights_only=False` explicitly (`mace.py:133`), so restoring the variable does not affect eta's MACE path. **Fix:** a small context manager around eta's `import mace` saves the variable's prior state (absent or a value) and restores it in `finally`. **Test (offline, default suite):** a stub package `mace` on `sys.path` via `tmp_path` sets the variable on import. Afterwards the variable is absent when it was absent before, and keeps its value when it was set before. No MACE extra or engine run. Owner: `eta_rxncat_engines` (**1991/2000 chars**: no description change, or compress first). |
| R15 | `PotentialResult` floats and freeze | keep (documented limit) | Verified: `FiniteFloat` fields in lax mode accept `True` and `"1.0"`, and `frozen=True` is shallow, which DV-23 already documents in the docstring (`core/results.py:37-40`). **Not changed in v0.7.1**, for two reasons. (1) Strict floats change the validation of every cached payload read through `model_validate` in a core contract, which goes beyond a fix. (2) A deep freeze changes list fields to tuples, which changes payloads. The core description is at 1973/2000. The item goes to the v1.0 API-freeze review. The CHANGELOG "Known limits" line names it. |
| R16 | Unowned files, record-derived docs | see R6, R19 | — |
| R17 | Dead-code pass (slice 06) | architect | Evidence comes from three sources: (1) `coverage run -m pytest` on the default suite plus Tier O (coverage is already in `.venv`), which lists `src/` functions and classes never executed; (2) `ruff check --select F401,F841,ERA001 src tools tests` (rules only, not added to the config); (3) for each candidate, `git grep -n '<name>'` across `src/ tools/ tests/ docs/ README.md`. **Remove only** a symbol with 0 coverage, 0 references outside its own definition, not in any `__all__`, and not called from an engine-marked path. Code behind `xtb`/`gpu`/`mlip_*` markers is never "dead" on default-suite coverage. **Public** (`__all__`-exported) unused symbols are listed and kept, because the v1.0 API freeze is TJ's. The proof table has one row per candidate: symbol, file:line, coverage, references, and the verdict removed or kept with its reason. The suite stays green after the removals. |
| R18 | Stale-reference scan (slice 06) | architect | New `tests/unit/test_doc_refs.py` (owner scaffold): every backticked dotted name beginning `eta_rxncat.` in `README.md`, `CHANGELOG.md` (the entries from 0.7.1 onward; older entries are history), `docs/*.md` (not `docs/prd/**`) and `src/**` docstrings must resolve to an importable module or attribute. Modules are imported lazily, and only with RDKit/numpy. Engine-extra modules resolve with `importlib.util.find_spec` and are never imported. It fails on any stale reference, with positive and negative parametrised cases. Each stale reference it finds at the base is fixed in the same slice and listed in the proof. |
| R19 | Record-derived claims | architect | Each new README or CHANGELOG claim in v0.7.1 cites the proof or record it comes from: the test id plus `QUALITY_RESULT.json` key. Each existing README claim the slice-06 reviewer finds unsupported is either cited or removed and listed, which is the v0.6.0 "unit weights" lesson. No claim states a number that no record holds. |
| R20 | Verdict record (slice 07) | architect | `docs/prd/v0.7.1/QUALITY_RESULT.json` is written by a small script from the slice proofs, never by hand. Keys: `version`, `base_sha`, `release_sha`, and `suites.{default,integration_x}.{passed,failed,skipped,deselected,errors,wall_s}` parsed from the junit XML of the real runs. `integration_tests[]` holds `{id, tier, seam, seam_breaks: [{break, failed_test}]}`. `known_issues[]` holds `{id, verdict: fixed\|kept\|dropped, test}`. `dead_code.{removed,kept}` counts. There are unit-suffixed fields throughout (`wall_s`). **Verdict gates:** default suite 0 failed and 0 errors; Tier X 0 failed, 0 errors and **0 skipped** under `ETA_RXNCAT_ACCEPTANCE=1`; every seam break failed; every R10–R14 test present and passing. Version 0.7.1 goes in `pyproject.toml`, `src/eta_rxncat/__init__.py`, the README Features title (`readme_sections` in `tests/unit/test_identity.py` reads it) and `uv.lock` (`uv lock`), plus CHANGELOG `## 0.7.1`. |

### Heavy-run rule (normative for slices 03, 04, 07 and their audits)

- Run a **blocking host check** before each GPU or engine command, as a separate call (or a loop that
  exits). Never echo-then-run. Its output stays in the proof.
- **CPU GFN2 only.** Never GPU, UMA, MACE or PySCF. Never beside v0.7.0's E2E or another rig's
  announced quiet-host hold.
- One Tier X module per command, under `timeout` = 2 × M1's measured wall (at least 600 s), with
  `/usr/bin/time -v`.
- Run from a scratch cwd under `TMPDIR=<home>/.cache/eta-rxncat-tmp`. Afterwards
  `git status --porcelain` shows no `HT.v_*`. v0.7.0 slice 06 (R8 there) moves geomeTRIC into a
  per-run temp cwd; the scratch cwd stays regardless.
- `ETA_RXNCAT_XTB=~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb` must be set, or the xtb tests
  silently skip. `ETA_RXNCAT_ACCEPTANCE=1` turns that skip into a failure.

### Measurements for resolve (pre-build; no engine runs in planning)

The architect ran no engine; the v0.7.0 builder and audit own the host. Resolve runs these after the
v0.7.0 push, each behind its own blocking host check, from a scratch cwd, with the heavy-run
environment.

- **M1a (T-X1):** for each of `TS1a_n.xyz` and `TS_N4.xyz`, one `run_transition_state` with the
  GFN2 recipe from `tests/e2e/data/e2e5/t3_*.yaml`. Command:
  `timeout 1800 /usr/bin/time -v .venv/bin/python -c "<load spec + recipe; run_transition_state into a scratch store>"`.
  Record converged or not, the imaginary-mode count, the identity-core outcome, wall, CPU and peak
  RSS, and a second run's result (to confirm the R7 rule). Pick the smallest that passes.
- **M1b (T-X2):** one `run_ts_ensemble_detailed` on the M1a pick, with the smallest options the API
  allows. Record wall, members and pre-relax maximum.
- **M1c (T-X4):** `load_reaction_graph` + `run_selectivity` on each candidate graph file, with the
  smallest ensemble options. Record wall and pathway members.
- **Tier X budget:** Σ M1 walls × 1.5, stated in the mission. If the total exceeds 30 min, resolve
  reports to the lead with a cut before compiling.
- **Also:** `git ls-files tests/fixtures | grep -v '/v0\.'` (R6's top-level file), and a re-verify of
  every file:line in this draft at the v0.7.0 release sha.

### Blast radius

| Slice | Nodes touched | Files |
|---|---|---|
| 01 | new `eta_rxncat_integration`; species_runner, mapping, scaffold (files lists only, R6); scaffold (`pyproject.toml` marker) | `tests/integration/conftest.py`, `tests/integration/test_integration_policy.py`, `pyproject.toml` |
| 02 | eta_rxncat_integration | `tests/integration/test_seams_offline.py` (T-O1…T-O5) |
| 03 | eta_rxncat_integration | `tests/integration/test_seams_ts_gfn2.py` (T-X1…T-X3) |
| 04 | eta_rxncat_integration | `tests/integration/test_seams_selectivity_gfn2.py` (T-X4, T-X5) |
| 05 | species_runner (`tests/e2e/t3.py` + its test), scaffold (`tests/conftest.py`, `tests/unit/test_test_policy.py`, `tools/licence_gate.py`, `pyproject.toml`, `tests/unit/tools/test_licence_gate.py`), store, engines | as listed in R10–R14 |
| 06 | any `src/` node with an evidenced removal; scaffold (`tests/unit/test_doc_refs.py`, README, docs) | per R17 table |
| 07 | scaffold, cli (`pyproject.toml`, `uv.lock`) | version files, CHANGELOG, `docs/prd/v0.7.1/QUALITY_RESULT.json`, the record script under `tools/` |

- **Untouched:** core, thermo, conformers, optimize, selectivity, enumerator and review **source**.
  The integration tests only import them.
- Measure the radius with `python3 .agents/scripts/hyper_ledger.py impact --files <paths>` per slice.

### Execution checklist (build order)

01 → 02 → 03 → 04 → 05 → 06 → 07, one slice at a time, each separately audited.

- 05 could go before 02. It is kept after the tests so the integration suite is green on the
  unfixed code first. That shows the fixes break no seam.
- 06 follows 05 so coverage includes the new tests.

### Contracts (slices cite these by name)

- **Marker contract:** `integration` = "integration test across module seams; real modules, no mocks
  across the seam (v0.7.1)". Tier X = `integration` + `xtb`.
- **Mock-policy contract (R3):**
  - Forbidden: `unittest.mock` (import or `from`), and `monkeypatch.setattr`, `monkeypatch.setitem`
    and `monkeypatch.delattr`.
  - Allowed: `monkeypatch.setenv`, `monkeypatch.delenv` and `monkeypatch.chdir`.
  - Forbidden markers: `gpu`, `mlip_mace`, `mlip_uma` and `slow`.
- **Seam-break contract (R4):** for each test, `{test_id, break_description, patch_file, failed: true}`,
  recorded in the audit proof and then in `QUALITY_RESULT.json` `integration_tests[].seam_breaks`.
- **`ArtifactStore.__init__(path, *, open_timeout_s: float = 5.0)` (R13):**
  - `open_timeout_s` is > 0.
  - `math.inf` means no deadline.
  - NaN, ≤ 0 and non-numbers raise `ValueError`.
  - A per-attempt `busy_timeout` is ≤ `2**31 - 1` ms.
- **Licence classifier (R12):** `"BSD License"` → `"LicenseRef-BSD-classifier"` ∈ `allowed`. The
  report label is `BSD (variant not stated)`.
- **`QUALITY_RESULT.json` (R20):** keys as listed in R20. It is generated, never hand-edited.

### Dependencies

- **No new Python or JS dependency.** `coverage` is already in `.venv`, and ruff rules are run ad hoc.
- **v0.7.0 slices:**
  - 01: the selectivity, enumerator and review nodes.
  - 03: the enumerator (T-O4).
  - 05: the fallback runner (T-X3).
  - 07: RunData.
  - 08: the bundle writer (T-X5).
  - 06: the geomeTRIC temp cwd, which the heavy-run rule assumes is present.
- **If a v0.7.0 contract ships changed,** resolve adapts T-X3/T-X5 to the shipped API. It never
  changes v0.7.0's code to fit a test.
- **v0.8.0** relies on R13 and R14 landing here.

## 6. Negative Constraints

- **DO NOT** run GPU, UMA, MACE or PySCF in any slice or audit. Run CPU GFN2 only, under the
  heavy-run rule.
- **DO NOT** mock, monkeypatch-replace or stub across the seam a test guards. Do not import test
  doubles from `tests/unit/`.
- **DO NOT** compare numbers across two engine runs, or against a stored reference. Do not write to
  `tests/candidate_outputs/` or `tests/fixtures/`. Do not promote anything.
- **DO NOT** change a stage key, a cache payload, `ReactionGraph` schema 1, `score_selectivity`, a
  RunData v1 field, or any v0.7.0 contract to make a test pass. A seam defect found by a test is a
  stop-and-report to the lead, not a quiet fix.
- **DO NOT** change behaviour beyond R10–R14. Do not make `PotentialResult` strict or deep-frozen
  (R15).
- **DO NOT** remove a public (`__all__`) symbol, or anything without the R17 evidence row.
- **DO NOT** add a Python or JS dependency (no mutmut, no vulture in config).
- **DO NOT** add to the core description. Keep engines (1991) and scaffold (1994) under 2000; compress
  before adding.
- **DO NOT** hand-edit `architecture.yml`. Run the updater once per slice.
- **DO NOT** edit `PRDs/`, `missions/release-0.6.0/`, `missions/release-0.7.0/`, or lore approvals.
  Do not read `spec/archive/` or `tests/candidate_outputs/` in stage work.
- **DO NOT** open Eta_Scripts/nMap or any TS-optimizer/conformer-search source. Do not read or patch
  geomeTRIC source.
- **DO NOT** use `rm -rf` on computed paths. Remove worktrees and scratch with literal paths.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Tier O makes the default suite slow | M2: ≤ 60 s added, measured in slice 02's first task; over budget is stop-and-report (move a test to Tier X, never weaken it). |
| Tier X too heavy for a "small" release | M1 by resolve picks the smallest inputs; total > 30 min goes to the lead before compiling. |
| GFN2 nondeterminism makes a test flaky | R7: only invariants and exact fresh-vs-replay equality; M1a's second run confirms. |
| A test "passes" because it cannot fail | R4 seam breaks, audited in a worktree; a surviving break is a FAIL. |
| A test passes by skipping (xtb missing) | Tier X under `ETA_RXNCAT_ACCEPTANCE=1`; the verdict gates on 0 skipped. |
| Integration tests find a real seam defect | Stop and report to the lead. A fix is a separate decision, possibly its own slice, never bundled. |
| v0.7.0 ships its contracts changed | Resolve adapts T-X3/T-X5 to the shipped API at the release sha (§5 Dependencies). |
| Ledger description caps (engines 1991, scaffold 1994, core 1973) | No core change; R14 and R11 need no description words; the auditor compresses if a word is needed. |
| `ensure-node --files` replaces lists (R5, R6) | Full lists passed; the glob count is checked before and after in the proof. |
| Dead-code removal breaks an engine path | Engine-marked code is never "dead"; references grep; the suite stays green; public symbols are kept. |
| R13's `inf` semantics differ from what v0.8.0 wants | Stated as a contract here; the red team and the lead can flip it to `ValueError` before compile. |

## 8. Success Metrics

- **G1/G2:** the policy test is green with its negative cases failing as designed; the ledger
  validates; the new node owns `tests/integration/**`; the fixture globs are added; core and engines
  descriptions are unchanged.
- **G3:** T-O1…T-O5 green in the default suite, with an added wall ≤ 60 s (M2, from junit).
- **G4/G5:** T-X1…T-X5 green, with 0 skipped under `ETA_RXNCAT_ACCEPTANCE=1`, inside the M1 budget,
  and every host check in the proof.
- **G6:** every seam break failed its test (audit table).
- **G7:** R10–R14 tests fail at the base sha and pass after. R15 is kept, R12's two edge cases are
  dropped, and each has its reason in the CHANGELOG.
- **G8:** the R17 table is complete, `test_doc_refs.py` is green (and fails on a planted stale
  reference), and every new claim is cited.
- **G9:** `QUALITY_RESULT.json` is generated from the proofs, the verdict gates pass, version 0.7.1 is
  set everywhere, and the lead pushes on the verdict.
