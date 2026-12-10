---
slice: OPR.0.10.5.3
candidate_sha: bba20b6c71b39a4bbd528da186e04e6d14d651e8
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: dump_stability before exit 1, after exit
  0 both forks (260p/6s); COUNTS 74/29/87/29 from the tree (40ac927 promotion)"
---

# Builder evidence: OPR.0.10.5.3 fix round (R-13), the record counts

This is builder evidence only; the verdict is the auditor's. Start is `952321f83cbedc9e304e55c09ec654a15983950c` (resolve's
replan, which recorded TJ's Phase 3 and added this task). `<scratch>` is the builder's scratch directory.

## The promotion record

- TJ's Phase 3, 12-10 (advisor relay ~16:24Z): "1 confirm · 2 confirm · P: A · G: A".
- The lead's commit `40ac927` ("Promote v0.10.5 S_N2 case fixtures (TJ's Phase 3)") added the 38 files under
  `tests/fixtures/v0.10.5/`. The lead checked that every blob equals the one at `30d2fec`. This builder did not
  re-check the blobs.

## The counts, measured from the tree at Start

The test counts `rglob` matches under `tests/fixtures` and `tests/e2e/data`. No untracked file sits under those roots
(`git status` at Start).

| File | Before (`COUNTS`) | Tracked at Start | Of which in `tests/fixtures/v0.10.5/` |
|---|---|---|---|
| `plan.json` | 74 | 74 | 0 |
| `run_data.json` | 28 | 29 | 1 (`*.uma/review/`) |
| `scheduler_run.json` | 85 | 87 | 2 (`*.uma/`, `*.gfn2/`) |
| `summary.json` | 27 | 29 | 2 (`*.uma/summary/`, `*.gfn2/summary/`) |

The promoted GFN2 run has no `review/` directory, so `run_data.json` goes up by 1, not 2.

## The change

`tests/unit/test_dump_stability.py`: `COUNTS` now reads 74 / 29 / 87 / 29. The docstring gains a v0.10.5
promotion paragraph (commit `40ac927`) in the style of the v0.10.4 one. Nothing else changes.

## Commands

| Command | Exit | Result |
|---|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 | `index: ok` |
| `hyper_spec.py progress --slice <slice> --event executing --detail-file …` (Start, `escape_tracking: v1`) | 0 | executed → executing |
| `uv run --no-sync pytest -q tests/unit/test_dump_stability.py` (**before**) | **1** | 1 failed (`test_the_record_files_are_all_there`), 252 passed, 4 skipped |
| `uv run --no-sync pytest -q tests/unit/test_dump_stability.py tests/unit/casestudy/test_case_dump_pins.py` (extras fork, numpy 2.4.6, **after**) | **0** | 260 passed, 6 skipped |
| `<scratch>/noextras/bin/python -m pytest -q -p no:cacheprovider` (same two files; no-extras fork, numpy 2.5.5, **after**) | **0** | 260 passed, 6 skipped |
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1608 files already formatted |
| `hyper_ledger.py ensure-node --from-spec <slice>/SPEC.md` | 0 | `eta_rxncat_species_runner: no change`; the same skipped globs and scaffold-owned files as the first build |
| `hypergraph_updater.py --from-diff 952321f… --apply --slice OPR.0.10.5.3 --json` (run once) | 0 | dirty `eta_rxncat_core` (owns the test file) and `eta_rxncat_scaffold`; radius 21 nodes; `lore_stale_candidates` []; `unmapped` = this round's mission and slice PROGRESS.md and SPEC.md, plus untracked working-tree paths |

- The no-extras venv was built with `uv export --frozen --no-emit-project --no-hashes`, `uv venv --python 3.12`,
  `uv pip install -r`, then `uv pip install --no-deps -e .`. `python -I -c "import eta_rxncat"` resolves to the
  checkout.
- The full suite and mypy were not run. This round changes one test file, and the lead's row did not ask for them.
- The scrub runs after this proof; its result is in the handoff, as is the count commit's sha.
