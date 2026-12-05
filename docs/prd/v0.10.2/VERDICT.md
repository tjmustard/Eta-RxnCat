# v0.10.2 verdict

Written by hand from the runs below; v0.10.2 has no verdict generator. No engine ran for this
verdict: the engine results are those of the acceptance record,
[ACCEPTANCE_RESULT.json](ACCEPTANCE_RESULT.json).

**Status: the CPU suites pass at `276f764acb0406a853c85f3ed8eadc96eb9dc348`; the release's audit of
this verdict passed at `0180d799694c4bd184da57467003a4e84210c870`, with its own run of both suites
(`missions/release-0.10.2/slices/03-verdict/proof/02-qa.md`).**

## TJ's Phase 3 answer (2026-12-05, after a page review), verbatim

> "NHC TS done"

All three transition states are confirmed: UMA TS5RR, UMA TS5SS and GFN2 TS5RR (report-only). The
answer is recorded in the page doc `verdicts/nhc-v0102-phase3`, version 4. Promotion A: the 43
candidates of `fc4a936` are promoted to `tests/fixtures/v0.10.2/` (commit `048cffb`).

## Checks at `276f764`

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1374 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 112 source files |
| `python3 tools/publish_scrub.py` | 0 | 4371 tracked files, 0 violations |
| `uv lock --check` | 0 | the lock is up to date |
| `uv run --no-sync pytest`, extras (numpy 2.4.6) | 0 | 5203 passed, 1 skipped, 256 deselected |
| `pytest`, no extras (numpy 2.5.5, scratch venv) | 0 | 5200 passed, 4 skipped, 256 deselected |

The two suite rows ran on that commit through the shared host line (`--ram-mb 4096`, host check
first inside the slot). The other rows ran on the same tree with this file added. The extras skip is `test_console_script_smoke_skipped`
(torch is installed); the four no-extras skips are `test_engine_keying` fairchem tests. The main
checkout also collects one untracked installer scaffold test.

## E2E (acceptance record, no re-run)

| Run | Seen |
|---|---|
| UMA, `tests/e2e/test_case_studies.py` | 1 test, 0 skipped (`engines.uma.junit`) |
| UMA rows | 1 pass, 0 fail, 2 reported, 2 missing (the GFN2 plan's rows) |
| GFN2 plan | 1 pass, 0 fail, 3 reported, 1 missing; run by command, not as a test. Its pass is `K1`, a UMA row carried into the comparison |
| Stalls | 0 (`stalls.stall_count`) |

`K1`, ΔΔG‡ TS5SS minus TS5RR on UMA, is 3.48 kcal/mol and passes its sign gate. Eta's free energies
are quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). Case: Wang, Y.; Qu, L.-B.; Wei,
D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437-8446, DOI
[`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769). The record's `eta_version` is
0.10.1: the runs were made before this version bump.

## The first suite run, red

At `03fd6ac` both suites exited 1 with one failure each,
`test_the_record_files_are_all_there` (extras 5202 passed, no extras 5199): the committed-record
counts did not include the five records the promotion `048cffb` added. `276f764` counts them. No
verdict is taken from that run.
