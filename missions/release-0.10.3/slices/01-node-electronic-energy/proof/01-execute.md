---
slice: OPR.0.10.3.1
candidate_sha: 9a65d8b919f46b1d358822808deeff2898147380
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: both numpy forks exit 0; 0 pin edits; mutations caught"
---

# Slice 01 builder evidence (not a QA verdict)

Code commit `9a65d8b`, Start `52eafdb`. CPU only: no engine was run. `<scratch>` is the builder's
scratch directory under `<home>`.

## R1 count (before any source edit)

| File | Test | What it pins | Moves? |
|---|---|---|---|
| `tests/unit/test_dump_stability.py` | `test_a_committed_record_re_dumps_byte_equal` | 80 run records, 22 summaries, 26 run data, 74 plans | no |
| `tests/unit/review/test_export_forming_window.py` | `V090_SHA256` | review export of committed records | no |
| `tests/unit/review/test_bundle.py` | `V070_INDEX_SHA256` | review bundle index | no |
| `tests/unit/orchestrator/test_plan_compat_v090.py` | `test_the_projection_is_byte_equal_to_the_base` (3 cases) | a FRESH run's projection against 3 snapshots | **yes** |
| `tests/unit/orchestrator/test_no_embedding_plan.py` | `test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha` (2 cases) | a FRESH run's record and projection against 4 snapshots | **yes** |

The last two rows were not in the SPEC's list: the build halted (commit `9849639`). **Lead ruling A
(2026-12-05 10:27Z):** amend only those two test files so each checks E is on exactly the levels with
G, drops it, then compares; pins and all 7 snapshots stay byte-equal; no byte pin is edited. The
auditor judges against this ruling. Pin edits made: **0** (`git diff 52eafdb..9a65d8b --stat` lists
no file under `tests/fixtures`, `tests/unit/orchestrator/data` or `tests/e2e`).

Before the amendments, the targeted run (`tests/unit/orchestrator tests/unit/casestudy
tests/unit/test_dump_stability.py tests/unit/cli`) on the new source: exit 1, 12 failed, 1248
passed, 1 skipped. The 12 were exactly the 5 cases above and 7 in `test_scheduler_wiring.py`, whose
fake species and fake TS run held no E.

## Proof contract

- `test_dump_stability.py`: unchanged, passes (inside both full suites).
- Fresh fake-engine run carries E at the opt and the refinement levels, and its summary has
  `node_energies` and `node_energies.csv`:
  `test_node_energies.py::test_a_fresh_run_carries_e_at_the_opt_and_refinement_levels`
  (`single_point`, and `reoptimize` + `ts_refine`); expected values are read from the store rows.
- Two members, E differs from the weighted E and from the lowest E:
  `test_a_two_member_node_takes_the_e_of_the_lowest_g_member_count_summed` (count 2). Tie-break:
  `test_a_tie_in_g_takes_the_lowest_conformer_index`,
  `test_a_ts_ensemble_reads_the_lowest_member_and_breaks_a_tie_by_index`. Two-member refinements:
  `test_a_ts_refinement_of_two_members_takes_the_refined_lowest_members_e`.
- `energy: e` computes dE; a missing E is `quantity_missing` (a gated row fails, never 0):
  `tests/unit/casestudy/test_node_energy_compare.py`.
- CPA/NHC: `<scratch>/case_dumps.py` printed the sha256 of each case's `load_case` dump and of each
  of its plan digests with the Start source and with the new source; the two outputs are byte-equal.
  The committed v0.10.1 `case_comparison.json` and `comparison.csv` re-derive byte-equal in
  `test_the_committed_comparison_re_derives_byte_equal` (`eta_version` set to the committed value;
  the GFN2 comparison takes both summaries, as it was made).

## Mutation checks (builder; the auditor repeats its own)

Two detached worktrees: `new` (this slice) and `old` (Start source and tests). Main `.venv` python,
`PYTHONPATH=<wt>/src`, the imported package checked to be the worktree's. Both baselines exit 0
(60 passed). Every mutation below made its tests exit 1; worktrees removed afterwards.

| Mutation | Tests | new | old |
|---|---|---|---|
| serializer omission of `e_hartree_by_level` dropped | dump stability | caught (80 failed) | n/a |
| E emitted on a level with no G | the 2 amended files | caught | n/a |
| E omitted | the 2 amended files | caught | n/a |
| a node G moved 1e-9 relative | the 2 amended files | caught | caught |
| a node status changed | the 2 amended files | caught | caught |
| species opt G wrong | `test_scheduler_wiring.py` | caught | caught |
| lowest E instead of lowest G; weighted E; E not count-summed | `test_node_energies.py` | caught | n/a |
| TS E from the first member; TS tie takes the later member | `test_node_energies.py` | caught | n/a |
| single-point E from the first member; single-point E is the opt E | `test_node_energies.py` | caught | n/a |
| `ts_refine` E is G; refinement E not stored | `test_node_energies.py` | caught | n/a |
| candidate-walk E is G | `test_scheduler_wiring.py` | caught | n/a |
| `energy: e` reads G; default `energy` not dropped | `test_node_energy_compare.py` | caught | n/a |

## Oracle, suites, scrub

On the staged tree that became `9a65d8b`: `uv run --no-sync ruff check .` 0;
`uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`
0 (1398 files); `uv run --no-sync mypy` 0 (112 files); `python3 tools/publish_scrub.py` 0
(4401 files, 0 violations).

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <job> \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> || exit 3; cd <repo> && <command>'
```

| Job | Command | job exit | Result | Host check |
|---|---|---|---|---|
| v0103-s01-suite (10:42Z-10:59Z) | `timeout 3000 uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | 5219 passed, 1 skipped, 256 deselected | ok, 14692 MB |
| v0103-s01-suite-none (10:59Z-11:10Z) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5216 passed, 4 skipped, 256 deselected | ok, 15165 MB |

Neither submit returned 75 or 3. `ETA_RXNCAT_XTB` and `TMPDIR` were set as the run record says.

## Ledger

- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0, `no change`. It skipped the glob
  `tests/unit/**` and files owned by other nodes (`eta_rxncat_core`, `_reporting`, `_casestudy`,
  `_scaffold`). The scheduler node's `files` are unchanged; no touch was added to the ledger.
- `hyper_codegraph.py index --if-stale`: exit 0, `9849639f470d -> 9a65d8b919f4`.
- `hypergraph_updater.py --from-diff 52eafdb --apply --slice OPR.0.10.3.1 --json`: exit 0, run once.
  Dirty: `eta_rxncat_casestudy`, `_core`, `_reporting`, `_scaffold`, `_scheduler`,
  `_species_runner`. Radius: 22 nodes. `unmapped`: the mission progress, spec and NOTES files and
  untracked files already in the work tree. Lore: **ADR-0093 and ADR-0094 marked stale (impact)**;
  neither was approved or edited here.

## For the auditor to rule on

1. The two amended pin tests (lead ruling A). The shared check is `pop_node_energies` in
   `test_plan_compat_v090.py`, imported by `test_no_embedding_plan.py`.
2. `test_scheduler_wiring.py`: `fake_species` gained one conformer; the G8 test patches
   `refine.lowest_member_energy` and its fake run has `samples=()`; one assertion was ADDED to
   `test_a_real_fallback_gets_one_task_group_per_template` (the candidate walk's E).
3. `refine.py` gained two public helpers (`lowest_conformer_energy`, `lowest_member_energy`) that
   the scheduler calls. A TS member holds no E, so it is read from the member's `frequency` row
   through the lookup that bypasses the recording store (as `_single_point_ts` already does).
4. A refinement outcome without an E (only a test's fake) stores none.
5. `node_energies` carries a `plan_sha256` column first, as every other table does; the SPEC names
   `node_id`, `level_id`, `e_hartree`. It is kept out of `CSV_COLUMNS`/`TABLES`, and appears in
   `csv_columns` only when non-empty, so older summaries keep their bytes.
6. The ruling asked the mission NOTES to cite its queue row; the publish scrub rejects a queue id
   there, so the note cites it by date and time. The id is in the builder's handoff row.
7. The hyper-execute step 4 orientation sub-agent was not used; the files were read directly.
