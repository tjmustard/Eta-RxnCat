---
slice: OPR.0.10.4.16
candidate_sha: 34e854a050ad8362d9beb1d0a3067307cbeb8589
artifact_type: guard
verdict: CLEAR
money_evidence: SI set 5706 passed 1 skipped exit 0; SI unset 5654 passed 53
  skipped exit 0; CI-like clone 5650 passed exit 0; mutation 2 ULP passes
  new/fails old, 2e-9 fails all 13
---

# Builder evidence: OPR.0.10.4.16 CI green with test-only fixes

Start `39ebe10` (the compile commit; the SPEC expected `61b4a7e`, which is its parent's tree for `src` and tests). Code commit `34e854a`. Builder evidence, not a QA verdict. Scratch: `<home>/.cache/eta-rxncat-tmp/` (`exec-0104-16-*`, `s16-mut/`); nothing from it is committed. Heavy runs went through the host line. No engine ran.

## What changed
- A: `.github/workflows/ci.yml`, `checks` job checkout gains `with: fetch-depth: 0` (2 insertions).
- B: `tests/unit/review/test_case_section.py`: `START` and the `git show` call removed; `ASSET_SHA256` pins 5 assets, `eta-view.js` keeps `ETA_VIEW_JS_SHA256`; a name with no pin fails. `subprocess` stays (another test uses it).
- C helpers: `tests/json_close.py` gains `COORD_ABS_TOL = 1e-9`, `assert_json_close_coords` and `assert_plan_text_close`. 12 new tests in `tests/unit/utils/test_json_close.py` (the file now runs 22 passed, `uv run --no-sync pytest tests/unit/utils/test_json_close.py`, exit 0): 2 ULP passes (JSON and text), 2e-9 fails (JSON and text, naming the path and the line), a non-coordinate float stays exact (`conv_tol` 1e-10 against 0.0, and 1 ULP), a changed string and int, a changed key or length, a float outside a `coordinates` array, a row outside a `coordinates:` block, a different indent or number count or line count.
- C, the 13 tests: `test_plans_e2e8.py` (regeneration x3 stems, round trip x3, R58, mapped keys x2, hf13 keys), `test_v080_tier4_hf13.py` (default plan), `test_five_tier_harness.py` (x2). Key tests: `_mapped_starts(plan, name)` reads the exo start from the committed plan after a 1e-9 Å check against `plans.pure_graft_start()`; `test_plans.py` and `_check_ts` are untouched.

## Proof contract
- Forbidden paths: `git diff --exit-code 39ebe10 -- src tests/e2e/data tests/fixtures tests/e2e/plans.py tests/e2e/test_plans.py` exit 0 (run before the commit). `ci.yml`: 2 insertions.
- Asset digests re-derived with `git show 61b4a7e:src/eta_rxncat/review/assets/<name> | sha256sum`: all six equal the SPEC table and the pins.
- Mutation (worktree at `39ebe10` plus the new files, main `.venv` python, `PYTHONPATH=<wt>/src`, plugin patching `t4.exo_graft` and `plans.exo_graft`; atoms 15 and 16 changed, 6 components, max delta 4.441e-16 Å for 2 ULP and 2.000e-09 Å for the big run):
  - 2 ULP, new files: 13 passed, exit 0.
  - 2 ULP, old files from `39ebe10`: 13 failed (regeneration bytes x3, `RunPlan ==` x3 and x3 more, `('TS1b_x', 'start')` x3, R58), the CI failure class.
  - 2e-9 Å, new files: 13 failed. Catching asserts: regeneration x3 `assert_plan_text_close` line 97/139/139 beyond 1e-9; round trip x3 `assert_json_close_coords` at `...state.coordinates[15][0]`; R58 the per-element `all(abs(g - w) <= COORD_ABS_TOL ...)` at `test_plans_e2e8.py:173`; mapped keys x2 and hf13 keys the 1e-9 check against `pure_graft_start` at `$.coordinates[15][0]`; hf13 default and five-tier x2 `assert_json_close_coords` at `...coordinates[15][0]`.
  - Worktree removed.
- Main `.venv` (numpy 2.4.6), `uv run --no-sync`, each through the host line: `ruff check .` exit 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0; `mypy` exit 0; `python3 tools/publish_scrub.py` exit 0; `pytest` with `ETA_RXNCAT_SI_DIR=~/.local/share/eta-rxncat/si`: 5706 passed, 1 skipped, 271 deselected, exit 0; with it unset: 5654 passed, 53 skipped, 271 deselected, exit 0.
- CI-like full-history clone (`git clone --no-local --single-branch --branch feature/eta-rxncat-v0.10.4`), HEAD `34e854a`: `git cat-file -t v0.7.0` is `tag`; `git cat-file -t 7b55c8d` fails (the object is absent, so the clone simulates origin); `env -u VIRTUAL_ENV uv sync --locked` exit 0, numpy 2.5.5; `uv run --no-sync pytest` with the SI dir unset: 5650 passed, 56 skipped, 271 deselected, exit 0; `ruff format --check .` (as CI, no excludes) 1545 files already formatted, exit 0; `ruff check .` exit 0. Removed.
- `--depth 1` clone at `34e854a` (0 tags): `test_case_section.py` passes (39 passed with `test_lenient_v070.py`); `test_lenient_v070.py::test_the_v070_reader_loads_the_v080_document` errors on `git show v0.7.0:...` exit 128, as before, which shows why A needs `fetch-depth: 0`. The clone borrowed the full clone's `.venv` (symlink), so `eta_rxncat` imported from the full clone's identical `src`. Removed.
- The final gate (GitHub CI green, run id) is the lead's.

## For the auditor
- Start is `39ebe10`, not `61b4a7e`. `git diff 61b4a7e 39ebe10` is the compile commit's spec files only.
- Item C is not reproduced here (no AVX-512); the mutation is the local proof.
- A second commit holds the ledger, progress, notes and this proof, made after the updater.
