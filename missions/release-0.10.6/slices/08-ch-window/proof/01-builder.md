---
slice: OPR.0.10.6.8
candidate_sha: ecd819f
artifact_type: guard
verdict: CLEAR
money_evidence: C-H window (1.15, 1.9), one src value; four suite states and
  gates exit 0, 0 Ir or NHC skips with SI; mutations 1.2 and 1.17 caught
---

# Builder evidence: OPR.0.10.6.8 the forming C–H window starts at 1.15 Å

Start `6a817a89ef498a4e05bd7406e9b610f4bcd8daa2`, build commit `ecd819f` (tree `1a5a744`). The suites ran before the commit, on a `src` and
`tests` diff with the same sha256 as `git diff 6a817a8 ecd819f -- src tests` (`a1ccf2b5…`). Builder evidence, not a QA verdict. CPU only: no
engine run, no dependency added, no third-party code read. No Ir coordinate is in this file. `<scratch>` is the builder's scratch folder.

ADR-0111 (PROPOSED) and TJ's decision of 2026-12-13, "B: window starts at 1.15 Å".

## 1. The only `src/` change

`src/eta_rxncat/core/ts_models.py`: `("C", "H")` in `FORMING_DISTANCE_WINDOWS_ANGSTROM` goes from `(1.2, 1.9)` to `(1.15, 1.9)`, and the
comment above that entry is rewritten: 1.9 is TJ Q-HC1 A (ADR-0086), 1.15 is TJ 2026-12-13 (ADR-0111). The old comment's sentence on the
census of judged TSs is gone with it; ADR-0111 carries the current census.

## 2. Tests changed. No other test changed

| File | Change |
|---|---|
| `tests/unit/core/test_ts_windows.py` | `PINNED_TABLE`; new constant `IR_C_H_ANGSTROM`; the containment test also reads it (and its docstring says "reference", not "committed reference"); the lookup test's (1.15, 1.9) |
| `tests/unit/thermo/test_ts_pair_windows.py` | module docstring; `test_h_c_uses_its_table_window`: outside 1.10 (was 1.15), inside adds 1.17, window (1.15, 1.9), docstring; the Cu plan lookup's (1.15, 1.9) |
| `tests/unit/casestudy/test_ir_case.py` | one new test, `test_the_committed_c_h_distances_are_the_structures`, under `requires_ir`; it imports `IR_C_H_ANGSTROM`, so there is one copy of the four numbers |

Seen failing first, on the old value: 5 failed, 58 passed (`test_pinned_values_need_tjs_reapproval`, the containment test on L1_R, the lookup
test, `test_h_c_uses_its_table_window` twice). The Cu plan lookup passed there, as its expectation was still the old one; after the value
changed it was the one failure left, and was updated.

## 3. Mutations: both caught

Throwaway worktree of `ecd819f`, through the host line, `PYTHONDONTWRITEBYTECODE=1`, the three test files above, the imported value printed per run.

| Lower bound | Result |
|---|---|
| 1.15 (control, before) | 63 passed |
| 1.2 | 6 failed, 57 passed |
| 1.17 | 6 failed, 57 passed |
| 1.15 (control, after) | 63 passed |

The six: pinned values, containment, lookup, `test_h_c_uses_its_table_window` twice, the Cu plan lookup. A first run (job `s0108-mutate`)
failed its closing control: restoring 1.17 to 1.15 kept the file's size and mtime second, so Python reused the stale `.pyc`. The table is from
the second run. The main tree read `(1.15, 1.9)` after both.

## 4. Clearance of every reference distance (Å; the rule is ≥ 0.10 on both sides)

| Reference | Pair, window | Distance | Above the lower bound | Below the upper bound |
|---|---|---|---|---|
| O_13 | C–O, 1.55–2.55 | 1.681 | 0.131 | 0.869 |
| O_Anti_10 | C–O | 2.163 | 0.613 | 0.387 |
| O_Syn_11 | C–O | 2.159 | 0.609 | 0.391 |
| N_14 | C–N, 1.55–2.55 | 1.750 | 0.200 | 0.800 |
| N_14_prime | C–N | 1.775 | 0.225 | 0.775 |
| N_Anti_12 | C–N | 1.831 | 0.281 | 0.719 |
| Cu H79–C81 | C–H, 1.15–1.9 | 1.667 | 0.517 | 0.233 |
| Ir L2_S | C–H | 1.3585 | 0.2085 | 0.5415 |
| Ir L2_R | C–H | 1.3851 | 0.2351 | 0.5149 |
| Ir L1_S | C–H | 1.4129 | 0.2629 | 0.4871 |
| Ir L1_R | C–H | 1.2695 | 0.1195 | 0.6305 |

## 5. Gates

`python3 <rig spec>/bin/hacf-host.py job run --job s0108-suites --rig eta-rxncat-hacf --ram-mb 4096 --gpu -- <scratch>/suites.sh`, exit 0.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync mypy` | 0 | 116 source files |
| `uv run --no-sync pytest -rs -p no:cacheprovider`, extras, SI folder set | 0 | 5964 passed, 1 skipped, 273 deselected; **Ir and NHC skips: 0** |
| the same under `env -u ETA_RXNCAT_SI_DIR` | 0 | 5888 passed, 77 skipped, 273 deselected |
| `UV_PROJECT_ENVIRONMENT=<scratch>/venv-noextras uv sync --frozen` | 0 | |
| `<scratch>/venv-noextras/bin/python -m pytest -rs -p no:cacheprovider`, SI folder set | 0 | 5961 passed, 4 skipped, 273 deselected; **Ir and NHC skips: 0** |
| the same under `env -u ETA_RXNCAT_SI_DIR` | 0 | 5885 passed, 80 skipped, 273 deselected |
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1676 files |
| `python3 tools/publish_scrub.py` | 0 | 5225 tracked files, 0 violations |

The one skip with the extras and SI is "torch is installed"; the four without the extras are absent `fairchem`. Without the SI each skip count is
one higher than at slice 07: the new test.

## 6. Ledger

`hyper_codegraph.py index`: `index: ok` (re-run `--if-stale` after the commit). `hyper_ledger.py ensure-node --from-spec <this SPEC>`: exit 0;
`ts_models.py` and `test_ts_windows.py` added to `eta_rxncat_core` (both already under its globs), the thermo and casestudy test files skipped
as owned elsewhere; no entry dropped. `hypergraph_updater.py --from-diff 6a817a8 --apply --slice OPR.0.10.6.8 --json`, once: exit 0; nodes
`eta_rxncat_casestudy`, `_core`, `_scaffold`, `_thermo` dirty, 21-node radius. **Its lore hook marked ADR-0110 and ADR-0111 stale**, rewriting
`lore_hypergraph.yml` and `lore/MAP.md`; no copy-aside is granted this run, so the write stands. `unmapped`: the three mission records, the
ledger, and untracked files.
