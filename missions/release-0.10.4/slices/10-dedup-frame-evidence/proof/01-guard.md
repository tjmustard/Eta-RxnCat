---
slice: OPR.0.10.4.10
candidate_sha: 5e38347e75daf1ad28f6ea71396520799d8fade5
artifact_type: guard
verdict: CLEAR
money_evidence: D = 0.7808 A recomputed (0.536 / 1.026); 3 mutations caught by
  named tests; full pytest 5541 passed
---

# Builder evidence: OPR.0.10.4.10 frame hard cases and the recorded D = 0.781 A

Start d66fced (HEAD at build 40d6eab, a spec-only resolve commit). Builder evidence, not a QA verdict.

## Frame and table (reproduced)

`pairing_cases.frame_cases()`: 94 Ar from `default_rng(3).uniform(-6, 6, (94, 3)) + [12, 0, 0]`, singletons, model atoms first. Run: `.venv/bin/python` dry script, exit 0:

| Case | Atoms | RMSD (A) | Largest displacement (A) |
|---|---|---|---|
| hydride 15 | 100 | 0.0404 | 0.390 |
| hydride 30 | 100 | 0.0801 | 0.774 |
| hydride 45 | 100 | 0.1184 | 1.145 |
| hydride 90 | 100 | 0.2188 | 2.116 |
| agostic opened | 99 | 0.1036 | 1.026 |

All equal the SPEC table. Asserted to 0.002 A by `test_frame_cases_reproduce_the_recorded_table`.

## Ends and D

`measure.py ends`, exit 0: lower 0.5358 A (NHC TS5RR pair 143,164, RMSD 0.1091), upper 1.0258 A (agostic H opened; OH rotamer 1.625, hydride 45 1.145), midpoint 0.78079 A, inside 0.781 +- 0.005 (stop rule not triggered). measure.py sha256 `4ef8a5638264bd6c6626038e589359b41f00f94d02590a8998e4915a448ff9b7`. Input rows (guarded):
- after_NHC_TS5RR_g.json `617077be4a9111a951643e545c8bbfe56d8937e617405ee3e7e4416e9c9993ae`
- after_CPA_TS-1-major_g.json `338328c9adf6014c24abbad58f0433d046acb78d183f4d0470a6c2517d764d22`
- after_Ru_TS_cis_g.json `268b09b1b9dfc884ceccf75e9317a4068f9378934613644ad2417695d6f24bac`
- after_Ru_TS_trans_g.json `3154c8fc21a4495144941ad2f5667f4e863e6adbdc8ee9481fe32c9c6e64c6ac`

Kept counts by RMSD alone / D 0.537 / 0.781 / 1.025: NHC 76/76/76/76, CPA 17, Ru cis 24, Ru trans 13 (all equal).

## The page

`DEDUP_BODY_08.md` via `body.py` (run through the line, `job run --job s10-body`, exit 0). Old sha256 `341949ea3aaa...` is the slice 08 fix-round page (4155601); the SPEC's `0e1f0a9f...` is the earlier a02f733 page. New sha256 `0973e350a852bc32759eb984d1cbe57e88e1bbdb903478d052dbe6c4888faf06`. body.py sha256 `afbdd21bf51c5941b2b4ce27e77b60efa8a0b0ca2e296db79ef0fa1a18051bb4`.

Sections changed: title; 2 (D, ends, frame, gap, in_gap, counts); 3 (NHC 77 -> 76, CPA 19 -> 17, bold line, per-block CPA line: before-merges not merged 3 -> 0); 6 (five frame rows); Appendix A (CPA table empty). Section 7 is byte-identical (carried over, sha256 of the section `aa7813c5572cd5ae0406b0a68459a83deaf11177e5ac159416b663fa6b970fa1` before and after); the oracles were not re-run (new `--rerun-oracles` flag keeps the live path). Sections 1, 4, 5, 8 unchanged.

## Mutations (builder, throwaway worktree at HEAD via the line, `job run --job s10-mut`, exit 0; main .venv python, PYTHONPATH=worktree/src, resolved to the worktree)

Baseline `test_pairing.py`: 36 passed. Restored baseline after: 36 passed.
- D = 0.428: caught by `test_hydride_shifts_of_15_and_30_degrees_merge_in_a_frame` (also the table test).
- D = 1.1: caught by `test_agostic_h_opened_in_a_frame_stays_separate_by_displacement` (also the table test).
- Frame atoms unpinned (`frozenset()`): caught by `test_frame_atoms_are_singleton_classes_and_identical_in_both_structures`, plus 5 more (10 failures).

## Suites

- `uv run --no-sync ruff check .`: exit 0. `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0 (1488 files). `uv run --no-sync mypy`: exit 0 (113 files).
- Full pytest through the line (`job run --job s10-pytest`, in-slot hostcheck ok): 5541 passed, 2 skipped, 271 deselected, exit 0, 944.96 s.

## Licence

No third-party code or data read. The frame is eta's own. No oracle run; iRMSD not invoked.
