---
slice: OPR.0.9.0.3
candidate_sha: a1e9b02
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 4000 passed 4 skipped; ruff,
  format oracle, mypy, publish_scrub, ledger validate exit 0; summary
  byte-identical across 4 orders on real records"
---

# Slice 03 builder evidence (not a QA verdict)

Start `e3177d9` (v0.9.0 branch, after the replan). Code commit `a1e9b02`. Environment:
`TMPDIR=<home>/.cache/eta-rxncat-tmp`, `ETA_RXNCAT_XTB` set; framework scripts run with `python3`.

## 1. What was built

`src/eta_rxncat/orchestrator/reporting.py` (`summarize`, `write_summary`, `load_pairs`, `pair_runs`,
`plan_digest`, `SummaryReport`) and `eta-rxncat summary RUN_JSON... --plan PLAN... --out DIR`
registered beside `run` in `cli.py`. Ranking: `ddG_dagger_kcal_mol` descending, then `candidate_id`
(mission T11); a run with a candidate but no selectivity ranks last. `summary.json` carries
`ranking_key`, `ranking_direction`, `csv_columns` and `references` (Grimme 2012,
DOI 10.1002/chem.201200497).

## 2. Proof contract

| item | evidence |
|---|---|
| Determinism (req. 2) | `test_reporting.py::test_two_writes_and_both_argument_orders_are_byte_identical` and `test_summary_cli.py::test_every_argument_order_and_a_second_write_give_the_same_bytes` (five argument variants, equal sha256 per file). By hand on `tests/fixtures/v0.8.0/t4_pruned.{uma,xtb}`: four `eta-rxncat summary` runs (both run orders, both plan orders) exit 0; the six files have identical sha256 in all four outputs: `summary.json` `89e8baf9622945838c93c1f75c16701f1095abfc33f84c129d51492e3ce15749`, `nodes.csv` `65f1441fd018b67ffea54d0035d1813dc6ceac5ece56c3e18c5f25f3be09ab6e`, `selectivity.csv` `05b51f62f96222305f3a5e1a0eee94fbea7931e0120f8fdda5bf0582dbd0fe39`, `cycles.csv` `9e05f457ab54671b801f318774ac7f3c1fc91f0bae4d8e5a85f04f115536b23b`, `topology.csv` `a94d14e8f9bc84e8b523028535e70b6cf211e6de7bce6a976e37b1e386966d69`, `candidates.csv` `7e4c8ebd92c794fdc124415a81612a8571e5ed8c11f339f85230ac87dc7b15c5`. |
| Contract, pairing, ranking, non-finite (req. 1, 3-5) | `test_reporting.py` (16 tests): column lists exactly as mission section 5 Contracts; digest pairing, `unmatched_run`, `unmatched_plan`, `duplicate_plan`, `duplicate_run`; ranking on synthetic records (5 runs: ties by `candidate_id`, no-value last, order-free); NaN refused with nothing written; `Infinity` equals `SchedulerRun`'s serializer text; float cell equals `repr`, `json.dumps` and `report_text`. Mutation check: flipping the ranking sign failed the ranking test, restored. |
| CLI on real records (req. 6) | see section 3 |

## 3. CLI on real records (`tests/fixtures/v0.8.0/t4_pruned.uma` and `.xtb`)

`eta-rxncat summary <uma run> <xtb run> --plan <uma plan> --plan <xtb plan> --out <scratch>/a` exit 0,
`OK <scratch>/a`. Listing: `candidates.csv` 60 B, `cycles.csv` 186 B, `nodes.csv` 1234 B,
`selectivity.csv` 452 B, `summary.json` 6212 B, `topology.csv` 151 B. `selectivity.csv` rows:
`de,endo,1.4102559995424995,exo_vs_endo=1.4102559995424995,10.807489471986848,83.06159827840642,298.15`
and `de,endo,1.7532247362693965,exo_vs_endo=1.7532247362693965,19.280693451260195,90.13840426706058,298.15`.
`cycles`, `topology` and `candidates` are header-only (these v0.7.1-shaped records have no cycles, no
topology audits, and the plans have no candidate).

## 4. Ledger

`ensure-node --from-spec` exit 0 (`no change`; skipped glob `tests/unit/**`, `cli.py` owned by
`eta_rxncat_cli`, the ledger file owned by five nodes). `ensure-node --id eta_rxncat_reporting
--description-file` (stale "major pathway dG_dagger" text replaced; 892 chars) and `--depends-on
eta_rxncat_scheduler,eta_rxncat_species_runner` exit 0. `files` before and after: `reporting.py`,
`tests/unit/test_reporting*.py` (unchanged); adding `tests/unit/orchestrator/test_reporting.py` was
refused (owned by `eta_rxncat_species_runner`), and `--allow-shared` was not used. `validate: ok`.
Updater `--from-diff e3177d9 --apply --slice OPR.0.9.0.3` exit 0 once after re-index (`index: ok`):
dirty `eta_rxncat_cli, core, hw_probe, reporting, scaffold, species_runner, store`; `unmapped` is
only mission/slice docs, `spec/archive/**` and two `.claude` backups.

## 5. Checks

| command | exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1104 files) |
| `uv run mypy` | 0 (104 source files) |
| `python3 tools/publish_scrub.py` | 0 (0 violations) |
| `hacf-host.py job run --job exec090-03-full --rig eta-rxncat-hacf --ram-mb 4096 -- bash <scratch>/exec090-03-fullsuite.sh` | job run 0 (waited about 16 min behind a foreign lock) |
| in the slot: host check (MemAvailable 13550 MB, floor 6144; no foreign engine; no large pytest), then `timeout 5400 uv run pytest -q -p no:cacheprovider` | 0: 4000 passed, 4 skipped, 226 deselected, 430.30 s |

## 6. Deviations for the auditor

1. `signed_ddG_dagger_kcal_mol` is a mapping in `SelectivityResult`, one cell in the contract. Written
   as `<key>=<value>` sorted by key, `;`-joined (`exo_vs_endo=1.41...`).
2. `summary.json` run rows are the CSV rows (including `plan_sha256`); `eta_version` at the top is
   the version of the tool that wrote the report; the contract has no per-run `eta_version`, so none
   is added (the sort key still uses the record's).
3. Duplicate rule: the same plan twice or the same record file twice is refused; two different
   records of one plan are allowed and both pair with it (needed for the M-4a sort key to matter).
4. `change_kinds` is the sorted unique kinds of a record's changes; `n_changes` is the count.
5. Error codes carry the full digest (`unmatched_run:<sha256>`); invalid file content is
   `invalid_run_or_plan`.
6. `reporting.py` imports `_check_floats` from `orchestrator/report.py` (a private helper) to reuse
   the NaN/infinity rule.
7. `tests/unit/orchestrator/test_reporting.py` is not on the reporting node's `files` (the
   species-runner node owns that glob). No `--allow-shared`.
8. Seat slip (no product effect): one inline `python3` heredoc edited docstrings in four files in one
   call; all other edits via Write/Edit.
9. The updater run dirtied seven nodes including scaffold, store, hw_probe and core (the ledger file
   is on five nodes' `files`), as in earlier slices.
