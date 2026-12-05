---
slice: OPR.0.10.3.2
candidate_sha: 3405597134259d0b97e50bc855dce4fc85b1b8ab
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: both numpy forks exit 0; no pin edited;
  mutations caught"
---

# Slice 02 builder evidence (not a QA verdict)

Code commit `3405597`, Start `8ddb82c`. CPU only: no engine was run. `<scratch>` is the builder's
scratch directory under `<home>`.

## What was built, and the path the threshold takes

`TSTemplateBinding.min_forming_stretch_overlap` -> `orchestrator/ts.py` `with_min_overlap` (the
recipe's `TSValidationOptions`, as the forming window goes) -> applied by the scheduler for the opt
level (`run_ts_node`) and refinements (`ts_job`), and by `ts_fallback.py` for candidate nodes. The
UMA identity check (`thermo/ts.py`) and the GFN2 core gate (`member_gates_for`) both read it from
the options. `ts_ensemble.py` carries the numbers onto each member (`overlap_record`); `refine.py`
does so for a refined member. `run_plan.py` is unchanged: the scheduler reads `plan.ts`.

## Proof contract

- Pins: `tests/unit/casestudy/test_case_dump_pins.py` (CPA and NHC `load_case` dump sha256) was
  written and run at unchanged source (283 passed together with `test_dump_stability.py`,
  `test_node_energy_compare.py`, `test_export_forming_window.py`, `test_bundle.py`, exit 0) and
  passes at `3405597`. Plan digests and record re-dumps are pinned in `test_dump_stability.py`, the
  committed v0.10.1 comparison in `test_node_energy_compare.py`; no pin was edited.
- G-C per node, both gate kinds, both numbers recorded:
  `tests/unit/orchestrator/test_overlap_threshold.py` (a stub mode of overlap 0.427 passes at 0.35;
  `TSx` at the default fails). Member, TS unit, `ts_review`, export and page text are asserted.
- G-A and G-B with refusals: `tests/unit/casestudy/test_metal_contracts.py`. The page prints a
  literature row's unit already (`review/bundle.py`, `test_case_section.py`), so G-B needed no page
  change.
- `.venv/bin/eta-rxncat case check` on the committed CPA and NHC cases: `OK`, exit 0 each.

## Mutation checks (builder; the auditor repeats its own)

A detached worktree with the working tree copied in; main `.venv` python, `PYTHONPATH=<wt>/src`,
the imported package checked to be the worktree's; baseline exit 0 (570 passed). Worktrees removed.

| Mutation | Result |
|---|---|
| default-drop removed: validation, member, binding, TS unit, review identity, SI energy, structure identity | each caught |
| GFN2 core gate reads 0.50 | caught (GFN2-level test) |
| no hand-off in `run_ts_node`; in `ts_job`; seed member numbers dropped | caught |
| refined member numbers dropped (`refine.py`) | caught |
| `ts_fallback.py` ignores the value; scheduler passes none to it | caught |
| export ignores the value; leaves the identity value empty; names the default | caught |
| page drops the unit; graph key unchecked; each of two refusals removed; two values allowed; kcal read as hartree | caught |
| slice 01 gap: refined E taken from the first result | caught |

The validation's default-drop first **survived** (no committed pin re-dumps a bare validation); a
test was added (`test_a_validation_names_the_second_number_only_off_the_default`) and the mutation
then failed it.

Amended tests, old (at Start) and new, each against one mutation of the guarded source:
`test_ts_job_gates_the_identity_core_only_on_the_dft_engine`, `test_casestudy_check.py` (closed
codes) and `test_run_data.py` (unit suffixes): all six caught it.

Amendments: `test_refine_scheduler.py` mock gains `min_overlap`; `test_casestudy_check.py` gains a
mutation for the new code `graph_key_mismatch`; `test_run_data.py` lists the two overlaps as
unitless.

## Slice 01 audit gap (lead ruling, slice 01 audit gap)

`test_node_energies.py::test_a_ts_refine_whose_second_member_is_lowest_takes_that_members_e`: the
refined lowest-G member is not the first result. Test only, no source change.

## Outside touches (lead rulings)

- `review/export.py`: lead ruling (2026-12-05 11:52Z), needed by H-2.
- `orchestrator/refine.py`, `orchestrator/ts_fallback.py`: lead ruling (2026-12-05 11:53Z), needed
  by ADR-0094 item 5 / every level.

Byte-neutral at the default: `test_export_forming_window.py` (`V090_SHA256`), `test_bundle.py`
(`V070_INDEX_SHA256`) and the committed bundles pass unchanged in both full suites.

## Oracle, suites, scrub

On the staged tree that became `3405597`: `uv run --no-sync ruff check .` 0;
`uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`
0 (1403 files); `uv run --no-sync mypy` 0 (112 files); `python3 tools/publish_scrub.py` 0
(4406 files, 0 violations).

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <job> \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> || exit 3; cd <repo> && <command>'
```

| Job | Command | job exit | Result | Host check |
|---|---|---|---|---|
| v0103-s02-suite (12:18Z-12:37Z, waited on the lock) | `timeout 3000 uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | 5252 passed, 1 skipped, 256 deselected | ok, 15326 MB |
| v0103-s02-suite-none (12:37Z-12:48Z) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5249 passed, 4 skipped, 256 deselected | ok, 15237 MB |

`ETA_RXNCAT_XTB` and `TMPDIR` were set as the run record says.

## Ledger

- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0, `written`. `eta_rxncat_casestudy.files`
  gained `casestudy/models.py`, `check.py`, `derive.py` (already inside `casestudy/**`); both globs
  are kept. No other node's files changed. It skipped `tests/unit/**` and files owned by other nodes.
- `hyper_codegraph.py index --if-stale`: exit 0, `8ddb82cef2bc -> 340559713425`.
- `hypergraph_updater.py --from-diff 8ddb82c --apply --slice OPR.0.10.3.2 --json`: exit 0, run once.
  Dirty: `eta_rxncat_casestudy`, `_core`, `_review`, `_scaffold`, `_scheduler`, `_selectivity`,
  `_species_runner`, `_thermo` (the SPEC named five; `_scaffold`, `_selectivity`, `_thermo` come
  from `CHANGELOG.md`, `ts_ensemble.py`, `thermo/ts.py`). Radius: 21 nodes. `unmapped`: the mission
  progress, spec and NOTES files, `architecture.yml` and untracked files already in the work tree.
  `lore_stale_candidates`: empty.

## For the auditor to rule on

1. The three files outside touches (above).
2. A `single_point` refinement copies its source members, so they carry the source level's overlap
   fields.
3. A failed TS unit has no members, so it records only the threshold; the overlaps are readable
   from the stored Hessian and the review export.
4. The numbers appear in the static page; `eta-view.js` is unchanged.
5. "Highest non-reaction overlap" is the maximum over real modes other than the first with
   frequency above zero.
6. An early targeted run (2574 tests, about 7 minutes) ran outside the host queue, and some early
   edits were made by script rather than the edit tools. Neither affects the result above.
