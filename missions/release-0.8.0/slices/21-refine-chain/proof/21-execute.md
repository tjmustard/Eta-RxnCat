---
slice: OPR.0.8.0.21
candidate_sha: 43a1f85
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3820 passed with TMPDIR and
  ETA_RXNCAT_XTB set; ruff, format oracle, mypy exit 0; unchanged plan shapes
  digest-equal to Start"
---

# Execute proof: OPR.0.8.0.21 refinement chain from the latest changed geometry

Builder record, not a QA verdict. Start `3fc90b9`; code commit `43a1f85`. Every pytest run set
`TMPDIR=<home>/.cache/eta-rxncat-tmp`; the full run also set `ETA_RXNCAT_XTB`.

## Change

- `_Node.previous` returns the latest earlier `refined` entry for every kind, else `opt()`.
- A `single_point` outcome has no geometry (species and TS), so `state.refined` holds only
  `reoptimize` and `ts_refine` entries.
- `LevelGeometry` gains `level_id` and `specs`, set by `reoptimize`. A species `single_point`
  runs that spec at that level's recipe and a fresh minimizer of that level.

## Requirements 1-3: new tests

`tests/unit/orchestrator/test_refine_chain.py` (6 passed). Three fake refinement levels differ in
the engine's `accuracy` option; at the first, the TS search and the minimizer end on a slightly
moved geometry and the Hessian is stiffer, so the opt level's geometry and correction differ.

- `test_a_ts_refine_after_a_single_point_starts_from_the_earlier_refined_ts`: the inverted 3a
  repro. L3 `start_sha256` is L1's refined member geometry, and its `ts_opt` key is not L1's.
- `test_a_single_point_after_a_ts_refine_uses_its_geometry_and_correction`: the single-point row
  holds L1's member geometry; `G = E(L2) + (G - E_freq)(L1)`; the opt correction differs by more
  than 1e-4 Eh.
- `test_a_species_single_point_replays_the_reoptimize_and_the_next_one_is_seeded_by_it`: at L2
  the `conformer_search`, `geometry_opt` and `frequency` tasks have 0 new rows and 0 engine calls
  and L1's keys; one new single-point row for the shared water; G uses L1's correction; L3's seed
  members are L1's optimized coordinates.
- `test_an_all_hit_rerun_of_a_chain_builds_nothing[ts|species|both]` (requirement 5): all tasks
  cached, 0 rows, 0 engine calls, 0 engines built, byte-equal projection, equal units.

Same test file against the Start source (throwaway worktree, `PYTHONPATH` at its `src`, since
removed): exit 1, 3 failed (the three chain tests above), 3 passed (the reruns, which hold on
both).

## Requirement 4: unchanged shapes

A scratch script digested the stage keys, store rows (wall times removed at any depth),
`result_projection` and the species and TS units on the Start source (before any edit) and after
the change. `diff` of the two outputs: exit 0.

| Plan (`refine_plan` / two fake levels) | Rows | Keys sha256 (prefix) | Projection sha256 (prefix) |
|---|---|---|---|
| `single_point` | 12 | 59d0c537c14b | 8700e1f2a5df |
| `reoptimize` | 13 | f525da401de4 | 81ff1465add0 |
| `ts_refine` | 12 | a874da072907 | 710c883475a2 |
| `reoptimize`, `ts_refine` | 15 | dac8d787754e | fd0b030b0af2 |
| gate at `high`: `reoptimize`, `ts_refine` | 15 | dac8d787754e | ad5724ea7776 |
| gate at `high`: `single_point` | 12 | 59d0c537c14b | 6f82db305d1b |
| `single_point` twice | 14 | f220601ede53 | 26d3cb63a5a6 |
| `reoptimize` twice | 16 | a82bef568e0e | cd824b3f49ce |
| `ts_refine` twice | 14 | ccbd04260194 | f827540951dc |

Slice 09's `test_refine_scheduler.py` and `test_refine_kinds.py` and slice 10's resume tests pass
unedited.

## Requirement 5: required checks

| Command | Exit | Result |
|---|---|---|
| `uv run ruff check .` | 0 | All checks passed |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1043 files already formatted |
| `uv run mypy` | 0 | no issues in 102 source files |
| `uv run pytest -q -p no:cacheprovider` | 0 | 3820 passed, 4 skipped, 223 deselected, 480 s |
| `python3 tools/publish_scrub.py` | 0 | 0 violations (before each commit) |

No engine or E2E run, no new test output to promote, no new citation.

## Ledger

Scheduler description 1532 to 1656 characters (cap 1700, so no compression). `files` unchanged.
`ensure-node --from-spec` skipped the new test file as owned by `eta_rxncat_species_runner` (the
scheduler's `test_refine*.py` glob also covers it) and the ledger path itself. The updater ran
once, after `43a1f85`: exit 0, no lore stale candidates.
