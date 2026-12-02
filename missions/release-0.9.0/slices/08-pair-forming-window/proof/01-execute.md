---
slice: OPR.0.9.0.8
candidate_sha: dade9ea
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 4078 passed 4 skipped; ruff,
  format oracle, mypy, publish_scrub exit 0; C-N/C-O values pending TJ
  confirmation"
---

# Slice 08 builder evidence (not a QA verdict)

Start `782b326`. Code commit `dade9ea`. Environment: `TMPDIR=<home>/.cache/eta-rxncat-tmp`,
`ETA_RXNCAT_XTB` set; framework scripts run with `python3`.

**C-N and C-O window values [1.55, 2.55] Å: pending TJ confirmation.** The pinned-values test
(`tests/unit/core/test_ts_windows.py::test_pinned_values_need_tjs_reapproval`) is where his approval lands.

## 1. What was built

- `core/ts_models.py`: `FORMING_DISTANCE_WINDOWS_ANGSTROM` (C-N, C-O only; no C-C, no X-H), the
  envelope check `check_forming_window_table` (run at import), `forming_window_for`;
  `TSValidation.forming_windows_angstrom` and `forming_window_sources`, omitted from the dump when
  every bond used the default.
- `thermo/ts.py`: each forming bond is checked against its pair's window, else the options' global
  window. Overlap, phase and mode count are untouched.
- `review/export.py`: NOT edited. It already re-judges by calling `validate_transition_state`, so it
  applies the table with no change (the spec lists it under touches).
- No plan, binding or template field; no plan digest input.

## 2. Proof contract

1. Per pair and default (req 1): `tests/unit/thermo/test_ts_pair_windows.py` (C-N/C-O either order at 1.80 A pass;
   edges 1.55/2.55 inclusive; C-C, N-O, H-N, C-H keep the global window; table-removed C-N fails;
   overlap, phase and mode count still fail inside the table window).
2. Byte equality and digest (req 2): `tests/unit/orchestrator/test_pair_window_invariance.py` (toy all-C-C run:
   projection, SchedulerRun without wall times, store rows and plan_sha256 equal with the shipped and an emptied
   table; no verdict carries a window field); `test_ts_windows.py` (v0.8.0 key set; round trip); slice 01's
   `test_plan_digest_pins.py` green in the full suite.
3. Export (req 3): `tests/unit/review/test_export_pair_window.py` (fake C-N at 1.80 A: `TSIdentity.passed_bool` True;
   table emptied: False with `forming_distance_out_of_window`; C-O 1.68 passes; C-C 1.80 fails).
4. Guards (req 4): envelope (shipped table and six refusing cases), containment >= 0.10 A both sides with
   distances read from `tests/e2e/data/e2e9` plan and xyz files (O_13 1.681, O_Anti_10 2.163, O_Syn_11 2.159,
   N_14 1.750, N_14_prime 1.775, N_Anti_12 1.831), pinned values.
5. Existing suites (req 5): full suite below; one existing test changed (deviation 1).

## 3. Commands and exits

| Command | Exit |
|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 (`index: ok`) |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1118 files) |
| `uv run mypy` | 0 (104 files) |
| `python3 tools/publish_scrub.py` | 0 (0 violations) |
| `hacf-host.py job run --job eta-090-08-pytest --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && uv run pytest -q'` | 0: 4078 passed, 4 skipped, 226 deselected |
| `hyper_ledger.py ensure-node --from-spec <SPEC>` | 0 |
| `hypergraph_updater.py --from-diff 782b326 --apply --slice OPR.0.9.0.8 --json` | 0 |

The first submission of the full suite exited 1: my host check's engine regex matched `claude` processes and
refused (a setup defect, not a product verdict); the regex was narrowed and the job resubmitted.

## 4. Ledger

`eta_rxncat_thermo` files: before `[thermo/**, tests/unit/thermo/**]`; after the same plus
`src/eta_rxncat/thermo/ts.py` (redundant with the glob; appended by the merge). Marked dirty: cli, core, hw_probe,
review, scaffold, species_runner, store, thermo; their radius needs_review. No lore stale candidates.
`unmapped` held only spec, mission and archive/process paths (no source path).
