# v0.10.3 verdict

Written by hand from the runs below; v0.10.3 has no verdict generator. No engine ran for this
verdict: the engine results are those of the acceptance record,
[ACCEPTANCE_RESULT.json](ACCEPTANCE_RESULT.json).

**Status: the CPU suites pass at `55cb08afcad5e9cdf546b6a4e8be529c85ac0e07`. Ready, waiting on TJ's
lore approval of ADR-0094**, which is still PROPOSED. Nothing is pushed or tagged.

## TJ's Phase 3 (2026-12-05)

- Page record `verdicts/ru-v0103-phase3`, 20:46Z: UMA `TS_trans` and UMA `TS_cis` confirmed; the K2
  window [14.4, 20.0] approved, with the note "Might need more conformers."
- Page record `verdicts/ru-v0103-phase3b` version 17, 21:35Z: the GFN2 rows confirmed as failed and
  report-only, an unwanted hydrogen transfer.
- The 43 candidates of `16f80c4` are promoted to `tests/fixtures/v0.10.3/` (commit `2a52d3c`).

The values come from one conformer per structure. In TJ's words: "For more accurate delta and delta
delta G energies we likely need more conformations." and "A missing conformer can make or break a
energy berrier and/or selectivity"

## Checks at `55cb08a`

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1413 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 112 source files |
| `python3 tools/publish_scrub.py` | 0 | 4514 tracked files, 0 violations |
| `uv lock --check` | 0 | the lock is up to date |
| `uv run --no-sync pytest`, extras (numpy 2.4.6) | 0 | 5297 passed, 1 skipped, 257 deselected |
| `pytest`, no extras (numpy 2.5.5, scratch venv) | 0 | 5294 passed, 4 skipped, 257 deselected |

Both suites ran through the shared host line (`--ram-mb 4096`, host check first inside the slot).
The extras skip is `test_console_script_smoke_skipped` (torch is installed); the four no-extras
skips are `test_engine_keying` fairchem tests. The main checkout also collects one untracked
installer scaffold test.

## E2E (acceptance record, no re-run)

| Run | Seen |
|---|---|
| UMA, `tests/e2e/test_case_studies.py` | 1 test, 0 skipped (`engines.uma.junit`) |
| UMA rows | 3 pass, 0 fail, 3 reported, 1 missing (the GFN2 plan's row) |
| GFN2 plan | 3 pass, 0 fail, 3 reported, 1 missing; run by command, not as a test. Its passes are the UMA rows carried into the comparison; both GFN2 transition states failed |
| Stalls | 0 (`stalls.stall_count`) |

`K1`, ΔΔG‡ `TS_cis` minus `TS_trans` on UMA, is +5.35 kcal/mol against the paper's 12.59, and `K5`,
ΔΔE‡, is +2.42 against 10.78: both gate the sign only. `K2`, ΔG‡ to `TS_trans`, is 15.92 kcal/mol
inside [14.4, 20.0] (paper 18.94). Eta's free energies are quasi-RRHO: Grimme, S. *Chem. Eur. J.*
**2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). Case: Martínez, J. P.;
Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720-732, DOI
[`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336). The record's `eta_version`
is 0.10.2: the runs were made before this version bump.
