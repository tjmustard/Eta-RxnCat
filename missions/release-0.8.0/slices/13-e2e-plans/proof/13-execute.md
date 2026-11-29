---
slice: OPR.0.8.0.13
candidate_sha: dd8bb6c
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3611 passed with TMPDIR and
  ETA_RXNCAT_XTB set; ruff, format oracle, mypy exit 0; 6 plans bind and
  regenerate byte-identically"
---

# Execute proof: OPR.0.8.0.13 E2E plans and the tests/e2e carry-forwards

Builder record, not a QA verdict. Start `dc99fd9`; code commit `dd8bb6c`. No engine was run.

## Required checks (at dd8bb6c's tree)

| Command | Exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1028 files) |
| `uv run mypy` | 0 (101 source files) |
| `uv run pytest -q -p no:randomly`, TMPDIR and ETA_RXNCAT_XTB **unset** (my error) | 0: 3610 passed, 5 skipped, 203 deselected |
| `TMPDIR=… ETA_RXNCAT_XTB=… timeout 3600 uv run pytest -q` (rerun, the check of record) | 0: 3611 passed, 4 skipped, 203 deselected |

## Plans, binding and regeneration (requirements 1-2)

`uv run pytest tests/e2e/test_plans_e2e8.py -v`: 28 passed. Each file below passes
`..._regeneration_gives_the_committed_bytes`, `..._loads_binds_and_round_trips` (also the
scheduler's `_check_plan`) and `..._holds_no_absolute_path`.

| `tests/e2e/data/e2e8/*.plan.yaml` | Bound species / TS | Levels | sha256 |
|---|---|---|---|
| `t4_endo_exo_unmapped.gfn2` | Cp, cyclopropene / TS1a_n, TS1a_x | gfn2 | `9c9bc35d…e186` |
| `t4_endo_exo_unmapped.uma` | Cp, cyclopropene / TS1a_n, TS1a_x | uma | `5012e9f2…9fb6` |
| `t4_mapped_selectivity_pruned.gfn2` | Cp, cyclobutene, downstream_exo_minor / TS1b_n, TS1b_x | gfn2 | `b8366279…8e6e` |
| `t4_mapped_selectivity_pruned.uma` | same | uma | `92792b16…1d96` |
| `t3_ts1a_n_dft` | Cp, cyclopropene / TS1a_n | uma, m062x | `1b6c06db…c9e3` |
| `hf13_ts1b_x_graft.uma` | Cp, cyclobutene / TS1b_x | uma | `d79d65b7…7e37` |

- DFT ladder (`test_dft_plan_has_the_r15_r35_ladder`): opt `uma`; `reoptimize` then `ts_refine`
  with `only_lowest_bool: true` at `m062x` (`pyscf_gpu_cpu`, `m06-2x`, `6-31g*`, cartesian,
  `def2-universal-jkfit`, grids 3, conv_tol 1e-10, `cuda`); energy level `m062x`; the window is
  not in the plan.
- First-stage key parity with the harness, identities faked: the four Tier 4 plans and the HF-13
  plan (conformer, opt, pre-relax, ts_opt); the DFT plan's UMA level against the Tier 3 harness
  (conformer, opt, ts_opt; Tier 3 has no pre-relax).

## checked_record_text (requirement 3)

`tests/e2e/test_v070_stalls.py`: `test_an_infinite_ratio_is_written_as_infinity_and_reads_back`,
`test_a_nan_ratio_is_refused`, and `test_the_finite_v070_records_reserialise_byte_identically`
(all 15 promoted v0.7.0 `*.runrecord.json`, read in place). -inf cannot be held by a valid
`SelectivityResult` (`ratio >= 1`), so only +inf is tested.

## t3.py (requirement 4)

```diff
 ENERGY_SOURCE_BOUND_KCAL_MOL = 0.01
-GFN2_REPORT_ONLY_FIXTURE = "e2e5_t3_ts4a_mapped"
 """Lead's slice 08 rule: ... (slice 06's energy-source note)."""
+GFN2_REPORT_ONLY_FIXTURE = "e2e5_t3_ts4a_mapped"
+"""The one Tier 3 fixture GFN2 reports but never gates: GFN2's TS4a is no reaction TS (TJ Q-TJ4 A,
+R32)."""
 REACTANT_STAGES = (...)
```

`test_t3_helpers.py` and `test_t3_gated_on.py` pass.

## R57 stall-aware helpers (requirement 5)

In `tests/e2e/test_v070_stalls.py`:

- `test_stall_codes_are_the_four_of_r57`
- `test_a_stalled_sample_without_a_row_is_counted_from_its_stall`
- `test_a_missing_row_without_a_stall_still_raises[no_stall|another_samples_stall]`
- `test_a_timeout_or_stall_attempt_is_counted[<the 2 timeout and 4 stall codes>]`

The v0.7.0 record byte-compare is the 15-file test above; `test_v070_samples.py` and
`test_acceptance_record_v070.py` pass unchanged.

## Limits and deviations

1. **Exo and HF-13 start = pure graft.** The mapped and HF-13 plans start TS1b_x from
   `t4.exo_graft`'s product, not `grafted_exo_start`'s UMA/GFN2-relaxed state (R58 for Tier 4).
   The SPEC calls the HF-13 plan the unit the replan-3 runs used; a committed plan cannot hold
   their run-time start. SOURCES.md says so. Slice 14 as written relaxes the start for Tier 4 only.
2. `plans.py` now imports `t4.exo_graft` and the fixture loader for the committed builders;
   `harness_to_plan` is unchanged and uses neither.
3. The Tier 4 mapped and HF-13 byte-identical regeneration includes graft coordinates computed by
   SVD; checked on this host only.
4. SOURCES.md cites no Paton, B3LYP or Kozuch-Shaik paper: none of these plans uses their
   numbers. Every cited paper was already in README References; README is unchanged.
5. No ledger description edit.
