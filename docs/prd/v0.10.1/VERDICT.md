# v0.10.1 verdict

Written by hand from the runs below; v0.10.1 has no verdict generator. No engine ran for this
verdict: the engine results are those of the acceptance record,
[ACCEPTANCE_RESULT.json](ACCEPTANCE_RESULT.json).

**Status: suites pass; the rebased tree passed its audit and TJ reviewed its reruns.** After the
verdict slice started, TJ paused v0.10.1 until a new v0.10.0 landed under it. The sections up to
"The first run, red" are for the tree at `f35df3c7721615b91a733ea32f6ed5672926771e`, before the
rebase onto v0.10.0; the last two sections are for the rebased tree.

## TJ's Phase 3 answer (2026-12-03, after a page review of the bundle), verbatim

> "The geometries look good. The TS looks good. Seems like the energy difference may be due to a
> conformational change in A-1 or the method used. Approve these."

The answer is A: the 29 candidates of `8ad7883` are promoted to `tests/fixtures/v0.10.1/` (commit
`5092806`), and the windows K1 [21.9, 28.4] and K2 [-10.7, -5.2] kcal/mol are accepted. TJ's remark
on the energy difference is recorded in the CHANGELOG as an observation, not a finding.

## Checks at `f35df3c`

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1222 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 109 source files |
| `python3 tools/publish_scrub.py` | 0 | 3466 tracked files, 0 violations |
| `uv run --no-sync pytest`, extras (numpy 2.4.6) | 0 | 4562 passed, 1 skipped, 249 deselected |
| `pytest`, no extras (numpy 2.5.5, scratch venv) | 0 | 4559 passed, 4 skipped, 249 deselected |

The extras skip is `test_console_script_smoke_skipped` (torch is installed); the four no-extras
skips are `test_engine_keying` fairchem tests. The main checkout also collects one untracked
installer scaffold test.

## E2E (acceptance record)

| Run | Seen |
|---|---|
| UMA, `tests/e2e/test_case_studies.py` | 1 test, 0 skipped (`engines.uma.junit`) |
| UMA rows | 2 pass, 0 fail, 4 reported, 5 missing (the GFN2 plan's rows) |
| GFN2 plan | 2 pass, 0 fail, 6 reported, 3 missing; run by command, not as a test |
| Stalls | 0 (`stalls.stall_count`) |

K1 is 27.27 and K2 is -6.38 kcal/mol, both inside their windows. Eta's free energies are
quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). Case: Falcone, B. N.; Grayson,
M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI
[`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a). The record's `eta_version` is 0.9.0:
the runs were made before this version bump.

## The first run, red

At `2545ba8` both suites exited 1 with one failure each,
`test_every_cited_doi_is_in_the_readme_references`: the exported Draft PRD names the DOI of Wang et
al. 2020, whose only README mention had left with the Roadmap's v0.10.1 line (extras 4561 passed,
no extras 4558). `f35df3c` lists it in README References. No verdict is taken from that run.

## After the rebase onto v0.10.0 (2026-12-04)

The commits were cherry-picked onto released v0.10.0 (`fbf1462`) as
`feature/eta-rxncat-v0.10.1-rebased`. On that branch `f35df3c` is `ba659c6`, the candidate commit
`8ad7883` is `8c5aa8d` and the promotion `5092806` is `4570da0`. The checks below are for the tree
at `38ac4613439005fa2fc9c95638df6907c0131305`.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1343 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 112 source files |
| `python3 tools/publish_scrub.py check` | 0 | 4207 tracked files, 0 violations |
| `python3 tools/publish_scrub.py --range main..HEAD check` | 0 | 0 violations |
| `uv lock --check` | 0 | only eta's own version line differs from v0.10.0's lock |
| `uv run --no-sync pytest`, extras (numpy 2.4.6) | 0 | 5152 passed, 1 skipped, 255 deselected |
| `pytest`, no extras (numpy 2.5.5, scratch venv) | 0 | 5149 passed, 4 skipped, 255 deselected |

### CPA case reruns

The commands of the acceptance runs, into scratch. The promoted fixtures are unchanged.

| Run | Seen |
|---|---|
| UMA, `tests/e2e/test_case_studies.py` | 1 passed, 0 skipped, 467 s |
| GFN2 plan, by command | `run`, `summary` and `case compare` each exit 0 |

- **New fields**: `sampler_used: seeds_only` on species conformer sets and on UMA transition states
  (the GFN2 transition states fail at the seed check, before sampling, and carry none);
  `frozen_atoms` on transition states; `samplers` in `summary.json` and `samplers.csv`; the review
  page's sampling table.
- **GFN2**: no energy, node, candidate, selectivity or topology value differs from the fixtures.
- **UMA**: free energies differ by at most 9.6e-6 hartree. K1 27.268 to 27.276 and K2 -6.385 to
  -6.380 kcal/mol, both still inside their windows; K3 2.082 to 2.080 kcal/mol; ee 94.22 to 94.20 %.
  Every row keeps its verdict; imaginary frequencies move by under 0.02 cm⁻¹. The optimiser's step
  counts differ. This is read as GPU run-to-run variation (see the CHANGELOG's Known issues), since
  the CPU run did not move.
- **Review page**: the licence line no longer repeats "and the cited printed values".

The acceptance record still describes the runs made before the rebase.

## TJ's answer on the rebased reruns (2026-12-04, after a page review), verbatim

> "Done with the eta page, A"

Both rebased UMA transition states were confirmed (`t1@TS-1-major`, −229.12 cm⁻¹, and
`t1@TS-1-minor`, −226.76 cm⁻¹). The answer is A: the promoted fixtures in `tests/fixtures/v0.10.1/`
stay as they are, nothing is promoted from the reruns, and the printed values (K1 27.27 kcal/mol)
stand. The page presented the GPU run-to-run reading as an inference, not a proof.
