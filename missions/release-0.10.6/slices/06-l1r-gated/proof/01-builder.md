---
slice: OPR.0.10.6.6
candidate_sha: 639798a
artifact_type: guard
verdict: CLEAR
money_evidence: L1_R built equals the start that ran (0 differing numbers), case
  check exit 0, four suite states and gates exit 0, 0 Ir or NHC skips with SI
---

# Builder evidence: OPR.0.10.6.6 L1_R in the shipped Ir plan, checked at 0.40 (offline)

Start `c3fd23d59705d2f6af759f0a697a38f43ab110ff`, build commit `639798a`. The suites ran before the commit, on a `src`, `tests` and `docs`
diff with the same sha256 as `git diff c3fd23d 639798a -- src tests docs` (`aa979836…`). Builder evidence, not a QA verdict. No engine run, no
heavy search, no dependency added, no third-party code read. No Ir coordinate is in this file. `<scratch>` is the builder's scratch folder,
`<plan-b>` and `<ext-si>` are the SPEC's input folders.

## 1. The five input sha256s, all as the SPEC lists them

| File | sha256 |
|---|---|
| `<plan-b>/evidence/check_values.json` | `e492e6850db9741ea3bdcaeeb3bb3e149b57335934d7f707f92649fc6ab7f575` |
| `<plan-b>/evidence/scan_points.json` | `1804da787194b4dc8312e92634aa3d8ae42eb4fbe4725683471ced2b8d82f733` |
| `<ext-si>/evidence/l1r_run/start1.record.json` | `a9922b855d160df2cf03c5616c8f3fd102955bc200ce04287f1fba814a7e1085` |
| `<ext-si>/evidence/l1r_run/start1.judge.json` | `774c6960c92921704fa4377e41c51dd58da40c4d076e5fa3b039de7d7aa0fcd0` |
| `<private>/start1/start.xyz` | `cd953ac7d03e47057a442b74cc1fe523677937fea40127314e98662ceed9e35c` |

## 2. The built L1_R against the start that ran

Built into a scratch SI folder, L1_R's 128 rows against `start1/start.xyz` at 6 decimals: **differing numbers 0**, differing symbols 0.

## 3. Graph pins

| Graph | sha256 |
|---|---|
| Ir, old | `cfe90e0fce9cb63a9f3c290fff946cccdeee6afb062fbb828d09bee503caef8f` |
| Ir, new | `a73b5d51cd66cf0a0deef6263dee494c4e25c327e5463d3a978f9e30c7214f9d` |
| NHC, unchanged | `dbea2fd68d914fb36bf21ac9bbe40d61d57cef692096882f33d8ec516157d1b4` |

`test_nhcs_graph_still_renders_to_its_pin` renders NHC's graph to that pin (passed in both suite states with the SI). The toy case without
`stretch` is pinned to the bytes the Start's builder rendered. The documented build command, run on this machine's SI folder, exit 0:
`built: ir.graph.yaml (sha256 matches si.sha256)`.

## 4. `case check`

`uv run --no-sync eta-rxncat case check tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/case.yaml`, SI folder set: `OK`, exit 0.

## 5. Skeleton and plan: the other three are untouched

`git diff --numstat c3fd23d 639798a`: skeleton 37 added, 1 removed; plan 29 added, 4 removed. Every removed line is a head-comment line. In
each file the rest of the diff is the new L1_R entry, appended after L1_S (the node before `edges:`, the last binding). The nodes and bindings of
L2_S, L2_R and L1_S don't change by a byte.

## 6. The eight check values against the lowest counted measurement

| TS | Signed overlap: plan / lowest counted | Bond score: plan / lowest counted |
|---|---|---|
| L2_S | 0.45 / 0.517221 | 0.15 / 0.210303 |
| L2_R | 0.45 / 0.510290 | 0.15 / 0.208355 |
| L1_S | 0.45 / 0.554844 | 0.15 / 0.209258 |
| L1_R | 0.40 / 0.473733 | 0.15 / 0.217400 |

`test_each_check_value_is_0p05_under_the_lowest_counted_measurement` reads the plan as YAML and the numbers from `check_values.json` and, for
L1_R, `start_check.json`. It runs without the SI.

## 7. Pins and tests that changed. No other pin did

| Pin | Old → new |
|---|---|
| `si.sha256` and `SOURCES.md`, the graph line | `cfe90e0f…` → `a73b5d51…` |
| `CASE_DUMP_SHA256`, Ir | `f86f3bc6…` → `5e6fb165…` |
| `PLAN_SHA256_V0106`, Ir | `f8f1d8e79f7c88b9` → `1278623458e61801` |
| `IR_PINS`, three digests | `f8f1d8e7…` → `12786234…`; `d9eaf35b…` → `4452d4c8…`; `e90eea7d…` → `73a09e20…` |

Before the re-pin the three test pins were the only failures of their files (3 failed, 269 passed); after it, 272 passed. `COUNTS`, `PINS`, the
four xyz pins and NHC's `si.sha256` don't move.

| Test file | Change |
|---|---|
| `casestudy/test_build_case_graph.py` | new: the moved atom and distance, rounding, the unchanged bytes, each refusal with nothing written, NHC's pin |
| `casestudy/test_ir_case.py` | renamed: `test_l1_r_is_in_no_plan_and_no_comparison` → `test_the_plan_holds_l1_r_and_v2_and_v3_name_it`; `test_l1_r_has_no_valid_check_value` → `test_each_check_value_is_0p05_under_the_lowest_counted_measurement`. New: the start (atom and distance; bonds and face; core), L1_R's 12-13 row against `verdict.json`, point 5, the compare step. Changed for four TSs and three rows: TS ids, label, the comparison and binding tests, two docstrings |
| `casestudy/test_ir_tutorial.py` | four nodes, three rows with node ids; the toy plan holds L1_R |
| `casestudy/test_case_dump_pins.py`, `test_dump_stability.py`, `orchestrator/test_shipped_plan_keys_v0106.py` | the pins above, and their docstrings |

No test outside the SPEC's list failed because the plan now has four TSs.

## 8. Offline tutorial test and sweep

`test_every_block_runs_and_v1_reads_the_node_energies` runs the five blocks, unchanged, on the toy calculator with three rows; it passed in both
suite states with the SI. The sweep of the case directory, the tutorials and the test files for "no plan", "no check value", "not re-run" and
"three transition states" leaves no stale sentence; the one "0.45 for three transition states" in `SOURCES.md` is current.

## 9. Gates

`python3 <rig spec>/bin/hacf-host.py job run --job s0106-suites --rig eta-rxncat-hacf --ram-mb 4096 --gpu --wait-s 1800 -- <scratch>/suites.sh`,
exit 0. The first submit exited 75 (the host line was held); nothing ran then.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync mypy` | 0 | 116 source files |
| `uv run --no-sync pytest -rs -p no:cacheprovider`, extras, SI folder set | 0 | 5991 passed, 1 skipped, 273 deselected; **Ir and NHC skips: 0** |
| the same under `env -u ETA_RXNCAT_SI_DIR` | 0 | 5911 passed, 81 skipped, 273 deselected |
| `UV_PROJECT_ENVIRONMENT=<scratch>/venv-noextras uv sync --frozen` | 0 | |
| `<scratch>/venv-noextras/bin/python -m pytest -rs -p no:cacheprovider`, SI folder set | 0 | 5988 passed, 4 skipped, 273 deselected; **Ir and NHC skips: 0** |
| the same under `env -u ETA_RXNCAT_SI_DIR` | 0 | 5908 passed, 84 skipped, 273 deselected |
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1689 files |
| `python3 tools/publish_scrub.py` | 0 | 5240 tracked files, 0 violations |

## 10. Ledger

`hyper_codegraph.py index`: `index: ok`. `hyper_ledger.py ensure-node --from-spec <this SPEC>`: exit 0; no entry dropped. It added
`tests/e2e/build_case_graph.py` to `eta_rxncat_species_runner` (the SPEC places the builder with `eta_rxncat_scaffold`), skipped the case
folder's glob, and skipped seven test and doc files as owned elsewhere. Re-index after the build commit, then
`hypergraph_updater.py --from-diff c3fd23d --apply --slice OPR.0.10.6.6 --json`, once: exit 0; `eta_rxncat_casestudy`, `_core`, `_scaffold`,
`_species_runner` dirty, 21-node radius; no lore node marked stale. The node description is the audit's to update.
