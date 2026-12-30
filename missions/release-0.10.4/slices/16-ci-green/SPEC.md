---
id: OPR.0.10.4.16
slice: 16-ci-green
mission: release-0.10.4
status: done
stage: wip
verified: "2026-12-09 against scaffold (hyper_scope slice create)"
created: "2026-12-09"
intent: "Make GitHub CI green on main without changing src, plans, digests or stored runs (TJ option A, 12-09): fetch-depth 0 on the checks job's checkout for tag v0.7.0, sha256 pins in place of the purged 7b55c8d for the review assets, and a 1e-9 A coordinate-only tolerance for the 13 TS1b_x pure-graft tests, with the stage-key tests fed the committed plan's start so every key stays exact."
depends_on: [OPR.0.10.4.7]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audited
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [".github/workflows/ci.yml", tests/json_close.py, tests/unit/utils/test_json_close.py, tests/unit/review/test_case_section.py, tests/e2e/test_plans_e2e8.py, tests/e2e/test_v080_tier4_hf13.py, tests/unit/test_five_tier_harness.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: CI green on main with test-only fixes (fetch-depth 0, sha256 asset pins, 1e-9 Å graft coordinates)

`depends_on`: [OPR.0.10.4.7]. Node: `eta_rxncat_scaffold` (blast radius also `eta_rxncat_species_runner` and `eta_rxncat_review`, through their test files only). CPU only, with no engine. **No src change.**

## Intent

v0.10.4 is pushed: main and tag v0.10.4 point to `61b4a7e`. GitHub CI is red on it (14 failed, 1 error, 5621 passed), as it already was on `9e9d91c`. TJ wants a green main so he can make the repository public. Only TJ changes its visibility.

TJ, verbatim (12-09 ~19:20Z, relayed by the advisor): "A: fix now (Rec)". So:
- One slice, then the builder, then an audit. There is no architect or red-team stage: the fix touches only tests and CI, and the diagnosis specifies it.
- No src change. Committed plans, plan digests and stored runs stay byte-unchanged.
- No new tag. v0.10.4 stays as tagged, and the fix lands on main once CI is green on it.

**The diagnosis is the requirements source:** spec-architect's read-only report, `<home>/.cache/eta-rxncat-tmp/ci-red-0104/REPORT.md`, with the failed CI log `<home>/.cache/eta-rxncat-tmp/ci-0104.log` (the `FAILED`/`ERROR` lines are at ~1442-2087). It found three causes. None is a defect in shipped code, and all three were already in the `9e9d91c` tree.

- **A. Shallow checkout.** `.github/workflows/ci.yml` runs `actions/checkout@v4` with no `fetch-depth`, so CI has depth 1 and no tags. `tests/unit/review/test_lenient_v070.py:61` (`git show v0.7.0:…`) then ERRORs. The tag is on origin, and a full clone of main has it.
- **B. Pre-purge sha.** `tests/unit/review/test_case_section.py:44` has `START = "7b55c8d"`. That commit is reachable from no ref on origin and is not an ancestor of `61b4a7e`. Locally it survives only on the stale branch `feature/eta-rxncat-v0.10.1`. `fetch-depth: 0` does **not** fix B.
- **C. CPU-dependent last bit.** The TS1b_x pure-graft start places atoms 15/16 through `superpose` (`np.linalg.eigh` of a 4x4 matrix, then matmuls), and the graft writes them unrounded. On CI's CPU (inferred AVX-512; this host has none) they differ by 1-2 ULP: committed `(coordinates removed)`, CI `(coordinates removed)`. Thirteen tests see that one difference through a byte pin, a `RunPlan ==`, a coordinate `==` or a `('TS1b_x', 'start')` field assert. **It cannot be reproduced on this host**, under any numpy CPU-feature or OpenBLAS core-type setting the architect tried.
*Removed 2026-12-30: the coordinates of atoms 15 and 16 that stood in cause C, a structure derived from Liu et al. 2013 (DOI 10.1021/ja408437u, no licence we could use).*

**TJ's fixes (option A):**
- A: `fetch-depth: 0`.
- B: a **sha256 pin**, not the `01d637b` twin.
- C: a **1e-9 Å** coordinate tolerance, with the stage-key decision below.
- A sweep for other unreachable shas, done by resolve below.

**Resolve's verification at `61b4a7e` (2026-12-09):**

1. **Asset digests.** These are the sha256 of `git show <commit>:src/eta_rxncat/review/assets/<name>`. Each is equal at `61b4a7e`, `01d637b` and `7b55c8d`, and equal to the working tree. (`eta-view.js` is already pinned and moved once in slice 05.)

   | Asset | sha256 |
   |---|---|
   | `3Dmol-min.js` | `f7cc78921ae72e7623e89cdd111434f58c2efddd2ffda1cd212644b406fb8016` |
   | `LICENSE-3Dmol.txt` | `4c6eaaed856f3f28a3b1a98e74f4a8a71618de7d51ea4155c29f6f793bcef861` |
   | `LICENSE-cytoscape.txt` | `b69b668107f802d2aca9aed41676c73d964d72d1cc4c9ed8bc41f6cfeff237ce` |
   | `SOURCES.md` | `6cd9636544e3f994b36156d4e2ed7784fd1946060de42bcbfb288d61e4886b45` |
   | `cytoscape.min.js` | `71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94` |
   | `eta-view.js` (existing pin) | `a8764796444934998efe21be5a477170fa4e955cffb0e8cb0588c55a212626c3` |

   The builder re-derives each digest from `61b4a7e` and stops if any differs.

2. **The sha sweep.** The script is `<home>/.cache/eta-rxncat-tmp/s16-resolve/sha_sweep.py`. For every quoted 7-40-hex literal (with a digit and a letter, excluding 32- and 64-char hashes) in tracked `tests/**/*.py` and `tools/**/*.py` (not `tests/candidate_outputs`), it ran `git cat-file -t` and then `git merge-base --is-ancestor <sha> 61b4a7e`. The output is `sweep.tsv` beside it.
   - 14 literals name commits.
   - **Only `7b55c8d` is unreachable.** It is item B.
   - The other 13 are reachable: `035e289`, `174a783`, `2f7b09c`, `35175bb`, `4fcc4c7`, `6fce509`, `bf7b949` (short and full), `ccacac5`, `defd982`, `e909056`, `e946532`, `fbf1462`.
   - Every tracked git call in tests and tools was listed (`git grep` for `"git"`, `cat-file`, `ls-tree`, `merge-base`, `rev-parse`, `git show`). **No test passes any of the 13 to git.** They are labels in docstrings or expected record strings. The one git consumer, `acceptance_record_v040.py`'s `promotion_evidence` (`ls-tree 174a783`/`035e289`), runs only from that script's `merge` CLI, never from a test.
   - The only ref a test passes to git is the tag `v0.7.0` (`test_lenient_v070.py:61`), which is item A.
   - So `fetch-depth: 0` is needed for exactly one test today, and it keeps any reachable sha usable later.

**The stage-key decision (TJ left it to resolve).**
- A stage key hashes the exact start coordinates (ADR-0016). A start 1 ULP away therefore has a different key, and a tolerant key comparison cannot exist.
- What the three `first_stage_keys` tests check is that the plan → bind → key path gives the harness's keys **given the same supplied starts** (the mapped test's docstring says so).
- So the exo start handed to the harness becomes the TS1b_x start **read from the committed plan under test**, after one assert that it matches `plans.pure_graft_start()` within 1e-9 Å (symbols, `active_atom_indices` and every other field exact).
- With that, harness and plan get bit-identical inputs, and every spec-field and key assert in `_check_ts` stays exact.
- The graft's numeric provenance is kept by the tolerance assert, not by the key.

## 1. The Confidence Mandate

**Score: 9/10.**

Read or measured by resolve at `61b4a7e` before compiling:
- the architect's report and the CI log's 15 failure lines;
- `ci.yml`;
- `test_case_section.py` (~38-50 and ~261-300) and the asset digests at three commits;
- `test_plans_e2e8.py` (~70-91, ~142-161, ~195-231) and `test_plans.py`'s `_harness_mapped`, `_ts_keys` and `_check_ts` (~114-248);
- `test_v080_tier4_hf13.py` (~32-56);
- `test_five_tier_harness.py` (~1417-1423);
- `plans.py`'s `pure_graft_start`, `tier4_mapped_plan`, `hf13_plan` and `plan_text` (~259-330, ~437-456);
- the committed `hf13_ts1b_x_graft.uma.plan.yaml` coordinate lines;
- `tests/json_close.py` and its users;
- the sha sweep above.

Residuals:
- **C cannot be proved on this host.** The local proof is a mutation (Mini-requirement 5). The final proof is a green GitHub CI run on the fix commit, which the lead pushes and records.
  - If CI still shows a C failure, it is a **finding**: report the test and the measured difference, and do not widen the tolerance. 1e-9 Å is TJ's number.
- The CPU dependence of a graft-start stage key is real beyond CI. It is a v0.11.0 planning input (added to `V0110-INPUTS.md` by resolve), not this slice.

## Mini-requirements

1. **A: full history in CI.** In `.github/workflows/ci.yml`, the `checks` job's `actions/checkout@v4` step gains `with:` / `fetch-depth: 0`. Nothing else in the workflow changes: not the `licence-extras` job, any step, any command, or the triggers. The diff of `ci.yml` is exactly those two added lines (`git diff --stat`: 2 insertions).

2. **B: assets pinned by sha256, no git history.** In `tests/unit/review/test_case_section.py`:
   - Remove `START` and the `git show` call (and the `subprocess` import if nothing else uses it).
   - Add one mapping, asset name → expected sha256, covering every file the bundle copies into `assets/`. Use the digests above, taken from the files at `61b4a7e`, with `eta-view.js`'s existing `ETA_VIEW_JS_SHA256` and its docstring history kept as they are.
   - For each asset name found in the bundle, assert that the bundle's two copies are byte-equal (as now) and that `sha256(ASSETS / name)` equals its pin.
   - **A name with no pin fails.** A new asset cannot pass unpinned, just as the old `git show` failed on a file that didn't exist at `START`.
   - The comment says why: no git history in CI, 7b55c8d was rewritten away by the 12-08 purge, TJ option A 12-09, and a future asset change needs a lead ruling (as for eta-view.js).
   - Every other assert in the test is unchanged.

3. **C, the comparison helpers.** In `tests/json_close.py` (the module for pins that must hold across numpy forks), add:
   - `COORD_ABS_TOL = 1e-9`, in Å.
   - **(a) A coordinates-only JSON comparison**, used on `model_dump(mode="json")` of `RunPlan` and `MolecularState`.
     - Structure, keys, list lengths and every value are exact, **except** a float that sits inside an array under a key named `coordinates`. Such a float matches within `COORD_ABS_TOL` absolute (rel 0).
     - Every other float stays exact. For example, `conv_tol: 1e-10` must not pass against `0.0`.
     - The failure names the first differing JSON path.
   - **(b) A text comparison for a regenerated plan file.**
     - The line count is equal.
     - Each line is byte-equal, unless both lines are coordinate rows: a YAML flow row of exactly three numbers (`<indent>- [x, y, z]`) under a `coordinates:` key. Coordinate rows must have the same indent, and each number must match within `COORD_ABS_TOL`.
     - The failure names the first differing line number.
   - Put tests in `tests/unit/utils/test_json_close.py`. Each of these passes:
     - a 2-ULP change (`np.nextafter` twice) on one coordinate;
     - the same in text.

     Each of these fails:
     - a 2e-9 Å change;
     - a changed non-coordinate float (and `1e-10` vs `0.0`);
     - a changed string, int, key or length;
     - a coordinate row with a different indent or count;
     - a changed non-coordinate line.

4. **C, the 13 tests.** Each keeps its intent and stays exact outside the graft coordinates.
   - **Regeneration** (`test_plans_e2e8.py::test_regeneration_gives_the_committed_bytes`, all six stems): use helper (b) on `plans.plan_text(stem)` and the committed file's text.
   - **Round trip** (`test_plan_loads_binds_and_round_trips`): change only `plan == plans.COMMITTED[stem][0]()`, to helper (a). The bind, `_check_plan`, the id set and both round-trip asserts (`again == plan`, the JSON text) stay exact, since they compare the same plan with itself.
   - **R58** (`test_the_pruned_plans_use_the_r58_inputs`): `states["TS1b_x"].coordinates == graft.coordinates` becomes a shape-exact, per-element 1e-9 Å check. The symbols and every other assert stay exact.
   - **Stage keys** (`test_mapped_plan_first_stage_keys_equal_the_harness` [gfn2, uma] and `test_hf13_plan_first_stage_keys_equal_the_harness`): use the decision in the Intent.
     - The exo start given to `_harness_mapped` is the TS1b_x template start of the committed plan under test (the engine's pruned plan, or the hf13 plan).
     - Before that, assert it matches `plans.pure_graft_start()` by helper (a).
     - `_check_ts` and `test_plans.py` are not edited.
   - **hf13 default** (`test_v080_tier4_hf13.py::test_hf13_plan_without_starts_is_the_committed_plan`): the three `== committed` asserts become helper (a).
   - **Five-tier** (`test_five_tier_harness.py::test_with_the_pure_graft_the_plans_are_the_committed_yaml` [gfn2, uma]): the two `== load_run_plan(...)` asserts become helper (a).
   - **No other test changes.** In particular, `test_hf13_plan_supplied_exo_start_reaches_ts1b_x` and the other `pure_graft_start` users (`test_v080_tier4.py:67`, `test_five_tier_harness.py:743` and `:1402`) compare values computed on the same machine. They passed on CI and are left exact.

5. **The local proof for C (a mutation, not committed).**
   - In a worktree at the fix commit, monkeypatch or edit `plans.pure_graft_start` so that atoms 15 and 16 move by 2 ULP per component (`np.nextafter` twice, alternating sign as CI did).
     - The 13 tests above **pass**.
     - With the old test files from `61b4a7e` checked out, the same perturbation **fails** them (this shows the mutation reproduces CI's failure class).
   - Then perturb by 2e-9 Å. **Each of the 13 fails**, and the proof names the assert that caught each one.
   - Use the main `.venv` python with `PYTHONPATH=<wt>/src`.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha (`61b4a7e` expected).
- [x] Re-derive the six asset digests at `61b4a7e`, then Mini-requirement 2.
- [x] Mini-requirement 1 (two lines).
- [x] The helpers and their tests (Mini-requirement 3), then the 13 test edits (Mini-requirement 4).
- [x] The mutation runs (Mini-requirement 5) in a throwaway worktree.
- [x] The gates (Proof contract), CPU suites through the host line.
- [ ] Commit the named files only. Run the updater once. Write the proof. Hand back to the lead with the commit sha. **The lead pushes; the builder does not.**

## 4. The Negative Space (Constraints)

- **DO NOT** change anything under `src/`, any committed plan YAML, any fixture, any plan digest or stored run, `plans.py`'s builders, or `test_plans.py`.
- **DO NOT** widen the tolerance past 1e-9 Å, put it on any float that isn't a coordinate, or skip, xfail or marker-exclude a test.
- **DO NOT** pin the `01d637b` twin or any other sha in place of the sha256 pins.
- **DO NOT** change `ci.yml` beyond the two lines, or the `licence-extras` job.
- **DO NOT** push, tag, or touch the v0.10.4 tag. **DO NOT** delete the stale `feature/eta-rxncat-v0.10.1` branch (that is the lead's or TJ's call).
- **DO NOT** run an engine, `--gpu`, or any job other than CPU suites. **DO NOT** print or commit NHC coordinates (ADR-0099).
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] `git diff --exit-code 61b4a7e -- src tests/e2e/data tests/fixtures tests/e2e/plans.py tests/e2e/test_plans.py` exits 0. `git diff --stat 61b4a7e -- .github/workflows/ci.yml` shows 2 insertions.
- [ ] The six asset digests re-derived at `61b4a7e`, equal to the pins.
- [ ] The helper tests, each with its name and result.
- [ ] The mutation table: per test, 2 ULP → pass (new) / fail (old files), and 2e-9 Å → fail, with the catching assert.
- [ ] **The main `.venv`** (`uv run --no-sync`, numpy 2.4.6), through the line: the full suite with `ETA_RXNCAT_SI_DIR` set, and with it unset, each with exit 0 and its counts.
- [ ] **A CI-like full-history clone.**
  - `git clone --no-local --single-branch --branch feature/eta-rxncat-v0.10.4 file://<repo>` under `<home>/.cache/eta-rxncat-tmp/`, at the fix commit.
  - Show `git cat-file -t v0.7.0` → `tag`, and `git cat-file -t 7b55c8d` → fails. If the object is present, the clone doesn't simulate origin: say so and remove it from the clone.
  - `env -u VIRTUAL_ENV uv sync --locked` (numpy 2.5.5), then `uv run --no-sync pytest` with `ETA_RXNCAT_SI_DIR` unset (as in CI): exit 0, with counts.
  - Then remove the clone.
- [ ] **A `--depth 1` clone** at the fix commit: `test_case_section.py` passes. `test_lenient_v070.py` errors on `v0.7.0` exactly as before, which shows why A needs `fetch-depth: 0`. Then remove the clone.
- [ ] `uv run --no-sync ruff check .`, the ruff format oracle, `uv run --no-sync mypy`, and `python3 tools/publish_scrub.py`, each with its command and exit 0. In the CI-like clone, also run `uv run ruff format --check .` exactly as CI does (no excludes; the clone has no `spec/archive`).
- [ ] **The final gate, recorded by the lead, not the audit:** GitHub CI green on the fix commit, with its run id. The audit judges every item above.

## Source material

- `<home>/.cache/eta-rxncat-tmp/ci-red-0104/REPORT.md` (the diagnosis) and `<home>/.cache/eta-rxncat-tmp/ci-0104.log` (the CI log).
- `<home>/.cache/eta-rxncat-tmp/s16-resolve/sha_sweep.py` and `sweep.tsv` (resolve's sweep).
- `.github/workflows/ci.yml`; `tests/json_close.py`; `tests/unit/utils/test_json_close.py`.
- `tests/unit/review/test_case_section.py` (~38-50, ~261-300); `tests/unit/review/test_lenient_v070.py` (~61).
- `tests/e2e/test_plans_e2e8.py` (~70-91, ~142-161, ~195-231); `tests/e2e/test_plans.py` (~114-248, read only).
- `tests/e2e/test_v080_tier4_hf13.py` (~32-38); `tests/unit/test_five_tier_harness.py` (~1417-1423).
- `tests/e2e/plans.py` (~259-330, ~437-456, read only); `tests/e2e/data/e2e8/*.plan.yaml` (read only).
- `<home>/.hacf/eta-rxncat-hacf/drafts/ts-validation-option-c/V0110-INPUTS.md` (the CPU-dependent key item, for v0.11.0).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.7 (the audited v0.10.4 release at `61b4a7e`, which this slice makes green on CI without a new tag).
