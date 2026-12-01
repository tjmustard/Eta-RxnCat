# RedTeam_Report: eta v0.7.1 — Integration Tests at the Module Seams & Quality Review Pass

**For:** `/hyper-resolve`, which triages these findings into the v0.7.1 mission.
**Red team:** spec-red-team, 2026-11-26. Queue row `<queue-item>`.
**Input:** `spec/active/Draft_PRD.md`, sha256 `b42bb342e27f14b0c9818ad898c34314bee498eba1190e97c1947863fe2a1949`
(checked before reading; it matches). Code was read at `feature/eta-rxncat-v0.7.0` HEAD `3d7d7df`, one
replan commit past the draft's `1e07932`. `missions/release-0.7.0/SPEC.md` was read for what v0.7.0
will have added.

**Lore (R23):** `hyper_lore.py list --json` returns 53 nodes, all `PROPOSED` with `origin: agent`. There
are no CANON nodes and no user-decision nodes, so nothing here binds. The draft says the same, and that
is verified. ADRs are cited only as context.
**Code graph:** `hyper_codegraph.py search` returns `status: ok` (backend codebase-memory-mcp 0.12.1).
Every fact below was also checked directly in the source with the command shown.
**Ledger nodes cited:** `eta_rxncat_scaffold` (1994/2000), `eta_rxncat_store` (1804),
`eta_rxncat_engines` (1991), `eta_rxncat_core` (1973), `eta_rxncat_enumerator` (1989),
`eta_rxncat_species_runner` (1215; owns `tests/e2e/**` and `tests/candidate_outputs/v0.{3,5,6,7}.0/**`),
`eta_rxncat_mapping` (1865; owns `tests/candidate_outputs/v0.4.0/**`).

TJ's decisions (Go, Q1 = B, the licence standing rule, Phase 3, clean room) are taken as given. These
findings are about how the draft carries them out.

## Findings summary

| # | Sev | Draft ref | Finding (one line) |
|---|---|---|---|
| RT-01 | **Critical** | G-4, R8 T-O4/T-O5, R9 T-X3/T-X4, G5 | None of the named inputs is the type the code takes. The t4 YAMLs are v0.6.0 E2E fixture files, not `ReactionGraph` files or `EnumerationPlan`s. |
| RT-02 | **High** | R4 | A seam break applied in a worktree is never imported. The main `.venv`'s editable `.pth` points at the main checkout's `src`, so every break stays green. |
| RT-03 | **High** | R20, US-008 | Version 0.7.1 fails `test_identity`: `check_version_identity` reports "0.7.1 is not a plan version" and also needs the README badge and roadmap. |
| RT-04 | **High** | R2 | Registering `integration` without deselecting it breaks `test_markers_and_default_deselection` (`test_test_policy.py:91-99`). |
| RT-05 | **High** | R2, R20, G3 | Tier O skips pass silently. The default suite has no acceptance switch, the verdict gates only on failures and errors there, and `GUARDED_DIRS` leaves out `tests/integration`. |
| RT-06 | Medium | R3 | The mock-policy AST scan is easy to bypass: plain assignment, builtin `setattr`, `sys.modules`, aliasing `monkeypatch`, and test doubles from `tests/e2e/`. |
| RT-07 | Medium | R9 T-X2, M1b | "2 samples, `max_research` 0" is invalid. `max_research` is a `PositiveInt`, and there is no samples field. |
| RT-08 | Medium | R6 | The fixture list will be stale at the base. v0.7.0 promotes `tests/fixtures/v0.7.0/**`, which R6 and its count of 35 leave out. |
| RT-09 | Medium | R12 | The "variant not stated" label has no mechanism (the report prints the raw classifier). The `names` table makes the same BSD-3 claim through the License field, which affects a measured package. **TJ question Q-RT1.** |
| RT-10 | Medium | R13 contract | The contract says non-numbers raise `ValueError`, but the code raises `TypeError` and accepts `True`. `connect(timeout=inf)` silently gives busy_timeout 0. The held-lock test can hang the default suite. |
| RT-11 | Medium | R20 | `QUALITY_RESULT.json` sources are undefined (where the proofs live, and failing when one is missing), and `release_sha` is circular. |
| RT-12 | Medium | Heavy-run rule | The host check's content is not stated (v0.7.0's three checks). Tier O engine runs in the default suite are not marked exempt. xtb thread count is unbounded. |
| RT-13 | Medium | R17 | The "engine-marked path" exclusion is not computable as written. Removals can touch `enumerator` (1989/2000). ERA001 hits are not evidence of dead code. |
| RT-14 | Low | R5, blast radius | `depends_on` from an import scan misses data dependencies (`tests/e2e/data/**`, `tests/data/**`). |
| RT-15 | Low | Slice 05 | Five unrelated fixes across four nodes in one slice, under one audit. |
| RT-16 | Low | R7, R9 | Σw = 1 is stated as exact. The committed gate tolerance is 1e-12 (`t4_flexible_alkyl.yaml` `weights_sum_tolerance`). |
| RT-17 | Low | R14 test | The stub test has to evict and restore `sys.modules["mace"]`. The guard does nothing if `mace` is already imported. |
| RT-18 | Low | R18 | `find_spec` cannot resolve attributes in engine-extra modules, so stale names there pass. |
| RT-19 | Low | R8 T-O1 | Running the human fixture (`n_embed: 50`, FD Hessians on UFF) costs more than the seam needs, and couples the test to a file species_runner owns. |
| RT-20 | Info | §1 | `enumerate_candidates` has moved to `enumerator.py:127` (the draft says :111) at `3d7d7df`. Resolve's re-verify already covers this. |

---

## Header, TJ decisions & placement Analysis

* **Clarifying Questions:**
  - Does R1's "base = v0.7.0 release sha" mean the sha after TJ's Phase 3 promotion and the slice 14
    verdict (v0.7.0 slice 14 runs "after TJ's Phase 3 visual audit and promotion")? If so, R6's fixture
    set and §5's file:line re-verify have to be taken at that sha, not before it (RT-08).
* **What-If Scenarios:**
  - Suppose v0.7.0 slice 10's loader or file layout ships different from its SPEC (R26:
    `tests/e2e/data/e2e5/v070_enumeration.yaml`, `v070_fallback.yaml`, a loader). Then RT-01's
    replacement inputs move as well. §5 Dependencies names v0.7.0 slices 01, 03, 05, 06, 07 and 08,
    but **not 10**, which is the only planned source of a real `EnumerationPlan` file.
* **Points for Improvement:**
  - Add v0.7.0 slice 10 to §5 Dependencies (RT-01).

## 1. Introduction & Goals Analysis

* **Clarifying Questions:**
  - G-4 says "graph file → `load_reaction_graph`". Which committed file is a `ReactionGraph`? Measured:
    `load_reaction_graph` on `t4_endo_exo_unmapped.yaml`, `t4_mapped_selectivity_pruned.yaml` and
    `t4_flexible_alkyl.yaml` each raises `GraphValidationError: schema_version: Field required; name:
    Field required; nodes: Field required; schema: Extra inputs are not permitted`. Command:
    `.venv/bin/python -c "from eta_rxncat.core.io import load_reaction_graph; load_reaction_graph(Path(...))"`.
    `git grep -l schema_version -- 'tests/**/*.yaml'` finds only `tests/data/reaction_graphs/example_reaction_graph.yaml`.
    That file is the charged SN2 Cl⁻ + CH₃Cl example, which the ensemble path refuses (v0.7.0 G6:
    "Charged/open-shell runs are refused").
* **What-If Scenarios:**
  - **RT-01 (Critical).** The builder reaches T-O4 and finds that `enumerate_candidates(plan:
    EnumerationPlan, *, max_alignment_rmsd_angstrom)` (`mapping/enumerator.py:127`) cannot take
    `t4_flexible_alkyl.yaml`. That file is a v0.6.0 graft-series fixture (`template.keep/delete/alignment`,
    `series[]`), and nothing in `src/` loads it as a plan. T-O5 and T-X3 build on T-O4's candidate. T-X4
    builds on a "graph file" that no committed fixture is. So G3–G5 rest on inputs that do not exist in
    the form the seams take. The builder then either writes a converter, which is test code that invents
    a format, or stops.
* **Points for Improvement:**
  - Restate G-4 and G5 around inputs that exist at the base. The **plan** comes from v0.7.0 slice 10's
    `v070_enumeration.yaml` through its loader. The **graph file** is the reference graph inside that
    plan, or slice 10's committed reference graph if it writes one as a `ReactionGraph` file. T-O5 stays
    a dump → file → load round trip of an enumerated candidate graph. That is a real file seam, but its
    input is produced in the test, so say so instead of calling it "a committed graph file". If slice 10
    commits no `ReactionGraph` file, then "committed graph file → load → run_selectivity" (G-4 in full)
    has no input. Resolve should then either cut G-4 to the round trip or name the file slice 10 must
    hand over. The second option changes v0.7.0, which this draft forbids, so the cut is the honest choice.

## 2. Confidence Mandate Analysis

* **Clarifying Questions:**
  - M1a runs `run_transition_state` from "the GFN2 recipe from `tests/e2e/data/e2e5/t3_*.yaml`". Do
    those files carry the recipe, or is it built in `tests/e2e/e2e_env.py` (`engine_for`)? If it is built
    in e2e code, R3's rule against importing test doubles means the integration conftest must rebuild it.
    State which.
* **What-If Scenarios:**
  - 8/10 is too high while RT-01 to RT-05 are open. Three of them (RT-03, RT-04, RT-05) are failures
    the build would hit in its first slice or its last.
* **Points for Improvement:**
  - Resolve re-scores after triage.

## 3. Scope Analysis

* **Clarifying Questions:**
  - Out of scope says "no new candidate output or fixture". Does the integration suite get its own
    `tests/integration/data/**` (minimal copies of committed inputs) or read `tests/e2e/data/**` in
    place? That choice decides RT-14.
* **What-If Scenarios:**
  - The scope forbids changes "beyond R10–R16", but RT-03 and RT-04 need test-policy changes
    (`check_version_identity`, `test_markers_and_default_deselection`) in scaffold. These are not
    behaviour changes, but if they are not in scope the auditor could read them as scope creep.
* **Points for Improvement:**
  - Name both test-policy amendments in scope (slices 01 and 07).

## 4. User Stories Analysis

* **Clarifying Questions:**
  - US-003 says "pass in the default suite". Does "pass" exclude skipped (RT-05)?
* **What-If Scenarios:**
  - **RT-05 (High).** A Tier O test skips: a helper calls `pytest.skip` when geomeTRIC's import fails,
    or an `importorskip` sits at module level. The default suite runs without
    `ETA_RXNCAT_ACCEPTANCE=1`, so the `tests/conftest.py` hooks leave it as a skip. The R20 verdict for
    `suites.default` gates only on 0 failed and 0 errors, so G3 is "green" while running nothing.
    `GUARDED_DIRS = ("tests/unit/engines", "tests/acceptance")` (`test_test_policy.py:210`) does not
    include `tests/integration`, so module-level skips there are not caught either.
* **Points for Improvement:**
  - Add a verdict gate that counts T-O1…T-O5 by test id in the default junit: each must be `passed`,
    with 0 skipped among `integration`-marked ids.
  - Add `tests/integration` to `GUARDED_DIRS`.
  - The policy test forbids `pytest.skip`, `importorskip` and `xfail` anywhere in
    `tests/integration/**`. Tier X's missing-xtb case goes through the existing marker and acceptance
    path.

## 5. Technical Specifications Analysis

### R2 / R3 Harness & mock policy

* **Clarifying Questions:**
  - Which `MARKERS` set does the policy test keep after R2? Today it requires every declared marker to
    be in the addopts deselection.
* **What-If Scenarios:**
  - **RT-04 (High).** Slice 01 adds `integration` to `markers` and leaves addopts alone, as R2 requires.
    `test_markers_and_default_deselection` then fails: it asserts `declared == set(MARKERS)` and
    `addopts == "-m '" + " and ".join(f"not {m}" for m in MARKERS) + "'"`. Slice 01's "default suite
    green" (US-001) cannot hold unless the test changes.
  - **RT-06 (Medium).** Each of these passes R3's scan and fakes the seam anyway:
    - `species.ENGINE_CLASSES["rdkit_ff"] = Fake` (a plain subscript assignment);
    - `import eta_rxncat.store.keys as k; k.stage_payload = lambda *a: {}`;
    - builtin `setattr(mod, "x", fake)`;
    - `sys.modules["eta_rxncat.engines.xtb_subprocess"] = stub`;
    - `mp = monkeypatch; mp.setattr(...)`, depending on how the scan matches names;
    - importing a double from `tests/e2e/` (R3 bans only `tests/unit/`).
* **Points for Improvement:**
  - **RT-04:** split `MARKERS` into `DESELECTED_MARKERS` (the current seven) and
    `DEFAULT_SELECTED_MARKERS = ("integration",)`. Assert that addopts deselects exactly the first set
    and never names the second. Put this in the Marker contract.
  - **RT-06:** the AST scan also fails on:
    - assignment, augmented assignment or `del` whose target is an `Attribute` or `Subscript` rooted at
      an imported `eta_rxncat` module or at `sys.modules`;
    - calls to the builtins `setattr` and `delattr`;
    - any attribute of a `monkeypatch`-typed parameter outside {`setenv`, `delenv`, `chdir`}, tracked
      by parameter name and by alias;
    - any `import` from `tests.` other than `tests.integration`.

    Add one negative case per form.

### R4 Seam breaks

* **Clarifying Questions:**
  - Which interpreter does the audit use in the worktree, and how does the proof show that the patched
    file was the one imported?
* **What-If Scenarios:**
  - **RT-02 (High).** `.venv/lib/python3.12/site-packages/_editable_impl_eta_rxncat.pth` contains
    `<home>/PROJECTS/eta-rxncat/src`. The auditor runs
    `<home>/PROJECTS/eta-rxncat/.venv/bin/python -m pytest <test>` in the worktree, and
    `eta_rxncat` is imported from the **main checkout**. The break in the worktree's `src/` is never
    loaded, the test stays green, and R4 records a false FAIL for every break. If the auditor instead
    runs `uv run` or `uv sync` in the worktree, the shared `.venv`'s `.pth` is pointed at the worktree.
    Removing the worktree then leaves the main `.venv` broken for every seat (the memory notes "uv sync
    after worktree runs on main .venv").
* **Points for Improvement:**
  - Run every seam-break command as `PYTHONPATH=<literal worktree>/src <main>/.venv/bin/python -m pytest
    <test id>`.
  - Before each break, the proof records
    `python -c "import eta_rxncat; print(eta_rxncat.__file__)"` with the same environment, and the path
    must be under the worktree.
  - Never run `uv` in a worktree.
  - Each patch file applies with `git apply --check` first. A patch that does not apply is a proof
    error, not a pass.

### R5 / R6 Graph & fixture ownership

* **Clarifying Questions:**
  - R6's "1 top-level file": `git ls-files tests/fixtures | grep -v '/v0\.'` returns
    `tests/fixtures/.gitkeep` (35 files in total today). Resolve can name it now.
* **What-If Scenarios:**
  - **RT-08 (Medium).** v0.7.0 slices 13–14 end with TJ promoting outputs into
    `tests/fixtures/v0.7.0/**`. At the v0.7.0 release sha the count is no longer 35, and R6's mapping
    leaves `tests/fixtures/v0.7.0/**` unowned, although species_runner already owns
    `tests/candidate_outputs/v0.7.0/**`.
  - **RT-14 (Low).** The integration tests read `tests/e2e/data/**` (owned by species_runner) and
    `tests/data/**`. A change to one of those inputs is a data change, not an import, so
    `hypergraph_updater.py` does not flag `eta_rxncat_integration`.
* **Points for Improvement:**
  - **RT-08:** state R6 as a rule, not a list: each `tests/fixtures/vX/**` that exists at the base goes
    to the node that owns `tests/candidate_outputs/vX/**`. Resolve recounts at the base.
  - **RT-14:** either list the data owners in `depends_on` (species_runner is probably there already;
    check) or keep minimal copies under `tests/integration/data/**` with a sha256 pin against the
    source. Copying existing geometry invents nothing.

### R7 / R8 / R9 Test design

* **Clarifying Questions:**
  - How is "0 engine calls" observed without a mock? (Answer from the code: `RunMetrics.engine_calls`,
    `orchestrator/species.py:185`, and `TSRunResult.metrics[*].engine_calls`, which are counted by
    `CountingEngine`, `ts.py:285-298`. Say so in R7, so nobody adds a counter through `setattr`.)
* **What-If Scenarios:**
  - **RT-07 (Medium).** T-X2 builds `TSEnsembleOptions(max_research=0, ...)`. That is a
    `ValidationError`: `max_research: PositiveInt = 10` (`core/selectivity_models.py:80`). No field
    holds "2 samples". The real minimum is `n_embed=1, n_perturb=1, max_research=1`, all `PositiveInt`.
    M1b's "smallest options the API allows" must use these values, or its measured budget will be for
    an input the tests cannot build.
  - **RT-16 (Low).** An exact `sum(weights) == 1.0` fails on float rounding for some member counts.
    R7 forbids a guessed tolerance, but a recorded one exists: `weights_sum_tolerance: 1.0e-12` in the
    committed v0.6.0 gate (`t4_flexible_alkyl.yaml`).
  - **RT-19 (Low).** T-O1 on `hf1_butane.yaml` runs 50 ETKDG embeddings, then a UFF optimisation and a
    finite-difference Hessian (`rdkit_ff.py:187-191`) for each kept conformer, in the default suite. M2
    may then fail on a cost the seam does not need. The file is also a human fixture owned by
    species_runner.
* **Points for Improvement:**
  - R7 names the metrics field as the only engine-call oracle.
  - Gate Σw against 1e-12 and cite the source.
  - T-O1 builds its own `SpeciesSpec` for butane with a small `n_embed` from the harness, so it does
    not depend on the HF1 file.
  - T-X3 and T-X4 take their candidate from RT-01's plan.

### R10–R14 Known issues

* **Clarifying Questions:**
  - R12: where, exactly, does "BSD (variant not stated)" appear? `run()` prints `verdict.licence`, the
    raw classifier text, in the row (`tools/licence_gate.py:374`), and the resolved id is not printed.
    Is it a new display-label table in `pyproject.toml`, a resolved-id column, or a suffix? The tests
    need one exact form.
* **What-If Scenarios:**
  - **R10 verified.** `t3.py:291` writes `"convergence, mode count"`. `docs/prd/v0.5.0/ACCEPTANCE_RESULT.json`
    has the per-case text the draft quotes for n4, ts1a_n, ts1b_n and ts3a, and
    `"none (report-only, R32)"` for ts4a. Sound.
  - **R11 verified.** `module_level_skips` matches as the draft says. `pytest_runtest_makereport`
    converts only `when in ("setup", "call")`. Sound.
  - **RT-09 (Medium).** R12 changes only `[…classifiers]`. `[…names]` still maps the License-field
    strings `"BSD"` and `"BSD License"` to `BSD-3-Clause`, which is the same unverified variant claim
    through another source. Measured with a dist-info scan of every env, counting packages that have
    no License-Expression and no licence classifier: **`antlr4-python3-runtime` in
    `.venv-accept-uma`, `License: BSD`**, passes today as BSD-3-Clause. TJ's B text names "the bare
    'BSD License' classifier" only. → **Q-RT1**.
  - **RT-10 (Medium), R13:**
    1. The contract says "NaN, ≤ 0 and non-numbers raise `ValueError`". In the code, `not "5" > 0`
       raises `TypeError`, and `True > 0` passes, so `open_timeout_s=True` is a 1 s timeout.
    2. Measured: `sqlite3.connect(":memory:", timeout=float("inf"))` succeeds with
       `PRAGMA busy_timeout` = **0**, silently. This is harmless today, because `_busy_step` resets it
       before each statement (`artifact_store.py:143`). The clamp should still cover `connect` as well.
    3. The held-lock test, "release from a thread after about 0.5 s", runs in the default suite with no
       timeout plugin. If the release ever fails, an `inf` open blocks forever, because SQLite blocks
       inside one attempt for up to `2**31-1` ms.
  - **RT-17 (Low), R14:** the stub test must remove and restore `sys.modules["mace"]` and `sys.path`.
    If any earlier code in the process imported `mace` (the ASE shim path in an acceptance env), the
    guard has nothing to restore. State that as a limit.
  - **RT-15 (Low).** Slice 05 combines e2e text (species_runner), test policy and the licence gate
    (scaffold), the store and engines: four nodes and five unrelated fixes in one audit.
* **Points for Improvement:**
  - **RT-10:**
    - Make the contract match a decision: `bool` and non-real values raise `TypeError` (or
      `ValueError`, chosen and tested).
    - Clamp at `connect` too.
    - The held-lock test joins its release thread with a timeout and fails the test if the thread is
      still alive. The open itself runs in a daemon worker thread joined with a 30 s bound, so a
      regression fails rather than hangs.
    - On "inf or `ValueError`": keep `inf`. v0.8.0 relies on it, and the `> 0` contract already
      admits it.
  - **RT-09:** fix the report's exact text in the R12 contract.
  - **RT-15:** consider 05a (scaffold: R11, R12), 05b (store and engines: R13, R14) and R10, or accept
    it as one slice and say why.

### R17 / R18 / R19 Review pass

* **What-If Scenarios:**
  - **RT-13 (Medium).**
    - "Not called from an engine-marked path" has no stated procedure. Default-suite coverage reports
      `engines/mace.py`, the UMA and PySCF GPU modules at roughly 0 %, so reviewer judgement decides
      what counts.
    - `ruff ERA001` flags commented-out code, including intended examples. That is not evidence of dead
      code.
    - A removal in the enumerator source would need description words at 1989/2000.
  - **RT-18 (Low).** `find_spec("eta_rxncat.engines.mace")` succeeds whether or not
    `eta_rxncat.engines.mace.SomeGoneName` exists, so stale attribute references in engine-extra
    modules pass.
* **Points for Improvement:**
  - **RT-13:**
    - Exclude every module reachable from `ENGINE_CLASSES` (`orchestrator/species.py:82`) and the
      optimizer registry, and every module imported by a test with an engine marker. Compute this with
      a script, not by judgement.
    - Use ERA001 hits as review prompts only.
    - Add the enumerator's 1989 chars to the description-cap list in §6.
  - **RT-18:** resolve attributes of non-importable modules by AST, reading top-level `def`, `class`
    and assignment names from the module source, never importing it. Otherwise state the limit.

### R20 Verdict record

* **Clarifying Questions:**
  - Which files does the record script read? The audit proofs of slices 02–04 hold `seam_breaks`. Are
    they committed under `missions/release-0.7.1/slices/*/`, kept under `<planning>`,
    or in `spec/process/` (commit-blocked)?
* **What-If Scenarios:**
  - **RT-03 (High).** Slice 07 sets 0.7.1 in the four places R20 lists. `test_identity` then fails:
    `check_version_identity` (`tests/unit/test_identity.py:274-300`, asserted at :370) needs the badge
    `release-v0.7.1`, and `PLAN_VERSIONS` (:241) holds only `0.1.0…0.9.0, 1.0.0`, so it reports
    `roadmap: 0.7.1 is not a plan version`. The verdict's "default suite 0 failed" cannot pass.
  - **RT-11 (Medium).**
    - Suppose a slice's proof file is missing or has moved. A script that defaults to empty lists writes
      `integration_tests[].seam_breaks: []`, and "every seam break failed" is then true of nothing.
    - `release_sha` cannot be known inside the release commit that contains the record.
* **Points for Improvement:**
  - **RT-03:** add the README badge and a point-release rule to R20. A patch version `X.Y.Z` with
    `Z > 0` takes `X.Y.0`'s plan position in the roadmap check. Add a positive case (0.7.1) and a
    negative case (0.7.1 with 0.8.0 under Built). This is a scaffold test change; the description is
    not touched.
  - **RT-11:**
    - Name the evidence paths.
    - The script exits non-zero if any expected test id or slice proof is missing, or if any list is
      empty.
    - Rename `release_sha` to `verdict_run_sha` (HEAD at the verdict run) or drop it.

### Heavy-run rule & measurements

* **What-If Scenarios:**
  - **RT-12 (Medium).**
    - The rule says "a blocking host check" but does not state what it checks. v0.7.0's rule has three
      concrete checks: `nvidia-smi` shows no compute process; `MemAvailable` ≥ 12 GiB; and `ps` shows
      no other eta, pytest or xtb process and no un-niced ≥ 100 % CPU process. A v0.7.1 seat may write a
      weaker check.
    - Read literally, the rule covers Tier O's UFF engine runs, which execute in every default run.
    - With no thread setting, GFN2 xtb uses every core, which defeats the "nice ≥ 10 job may run
      alongside" ruling.
* **Points for Improvement:**
  - Cite v0.7.0's three checks by content.
  - Exempt Tier O (the default suite) explicitly.
  - Pin `OMP_NUM_THREADS` and `OMP_STACKSIZE` for Tier X, with values measured in M1, and record them.

## 6. Negative Constraints Analysis

* **Points for Improvement:**
  - "DO NOT change behaviour beyond R10–R14" should also allow the RT-03 and RT-04 test-policy changes.
  - Add `eta_rxncat_enumerator` (1989) to the description-cap list (RT-13).
  - Add "never run `uv` in a worktree" (RT-02).

## 7. Risks & Mitigation Analysis

* **What-If Scenarios:**
  - Missing risk: **the inputs do not exist in the form the seams take** (RT-01). It is mitigated only by
    taking v0.7.0 slice 10 as a dependency.
  - Missing risk: **seam-break proofs that prove nothing** because of the import path (RT-02).
* **Points for Improvement:**
  - Add both rows.

## 8. Success Metrics Analysis

* **Points for Improvement:**
  - G3: "green" should mean passed by id, 0 skipped (RT-05).
  - G9: add "`test_identity` green at 0.7.1" (RT-03).
  - G6: add "each break's proof shows `eta_rxncat.__file__` under the worktree" (RT-02).

---

## TJ question (sent to `<seat>`, tagged question-for-tj)

**Q-RT1. The licence gate's `names` table.** TJ's B maps the bare "BSD License" *classifier* to
"BSD (variant not stated)". The `names` table maps the License-field strings "BSD" and "BSD License" to
BSD-3-Clause, which is the same unverified claim made through another field. One measured package is
affected: `antlr4-python3-runtime` (UMA env, `License: BSD`). Its verdict stays pass either way.
- **A (recommended):** apply the same mapping to the `names` entries "BSD" and "BSD License", so every
  bare BSD reads "variant not stated".
- **B:** classifiers only, as TJ worded it; the `names` table keeps BSD-3-Clause.
- **C:** classifiers now, and the `names` table recorded as a known limit for later.

---

**Next:** run `/hyper-resolve` to triage these findings.
