---
slice: OPR.0.8.0.3
candidate_sha: 3b21b10
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: published examples within printed
  precision; full pytest 3100 passed; ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.03 energetic span analyzer

Builder record, not a QA verdict. Start `b07b8bf`; code commit `3b21b10`.

## Checks (at the content of `3b21b10`)

| Command | Exit | Result |
|---|---|---|
| `uv run ruff check .` | 0 | |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 959 files already formatted |
| `uv run mypy` | 0 | |
| `timeout 3600 uv run pytest` (`ETA_RXNCAT_XTB` set) | 0 | 3100 passed, 202 deselected |
| `timeout 3600 uv run pytest tests/unit/orchestrator/test_energetic_span*.py tests/unit/test_references.py` | 0 | 69 passed |

`hyper_codegraph.py index`: `index: ok` before the build and again before the updater.

## Published examples (requirements 1 and 2)

Rule (R34): the range is the analyzer's output over inputs moved by up to half their last printed
digit; pass when the printed value, give or take half its last digit, overlaps it. The search
moves one input at a time over `-half, 0, +half`, so the range found is never wider than the true
one. Test: `test_energetic_span_examples.py::test_published_numbers_are_reproduced_within_printed_precision[...]`,
`::test_the_acr_tof_ratio_is_reproduced_within_printed_precision`,
`::test_the_acr_companion_span_tof_is_reproduced`, `::test_published_determining_states`.

| Example | Output | Printed | At printed inputs | Searched range | Verdict |
|---|---|---|---|---|---|
| JCC Table 3 | TOF sum over states, 1/h | 1.6 | 1.577 | [1.35, 1.843] | pass |
| JCC Table 3 | X_TOF I2b / I5c / I5b | 0.02 / 0.97 / 0.01 | 0.0194 / 0.9653 / 0.01231 | [0.0163, 0.0231] / [0.9591, 0.9705] / [0.0105, 0.0144] | pass |
| JCC Table 3 | X_TOF T5 | 1.00 | 0.997 | [0.9959, 0.9978] | pass |
| JCC Table 3 | X_TOF, other 12 states | 0.00 | ≤ 0.0030 | all ≤ 0.0041 | pass |
| JCC Table 3 | TDI / TDTS / before | I5c / T5 / no | same (δE 23.90) | exact | pass |
| JCC Tables 1–2 | TOF sum over states, 1/h | 530 | 524.5 | [448.8, 612.9] | pass |
| JCC Tables 1–2 | TOF span, 1/h | 610 | 608.8 | [520.9, 711.4] | pass |
| JCC Tables 1–2 | X_TOF I1 | 1.00 | 0.9945 | [0.9935, 0.9953] | pass |
| JCC Tables 1–2 | X_TOF T2 / T5 | 0.13 / 0.87 | 0.1333 / 0.8667 | [0.1162, 0.1524] / [0.8476, 0.8838] | pass |
| JCC Tables 1–2 | X_TOF, other 7 states | 0.00 | ≤ 0.0031 | all ≤ 0.0037 | pass |
| JCC Tables 1–2 | TDI / TDTS / before | I1 / T5 / no | same (δE 20.10) | exact | pass |
| ACR Fig. 1, n = 6 | TOF span, 1/h | 1.2e-16 | 1.057e-16 | [8.2e-17, 1.361e-16] | pass |
| ACR Fig. 1, n = 6 | X_TOF T_OA / T_RE | 0.7 / 0.3 | 0.7335 / 0.2665 | [0.6812, 0.78] / [0.22, 0.3188] | pass |
| ACR Fig. 1, n = 6 | TDI / TDTS / before | I4 / T_OA / **yes** | same (δE 44.10) | exact | pass |
| ACR Fig. 1, n = 3 | TOF span, 1/h | 1.2e-16 | 1.057e-16 | [8.9e-17, 1.251e-16] | pass |
| ACR Fig. 1, n = 3 | TDI / TDTS / before | I4 / T_RE / no | same (δE 44.10) | exact | pass |
| ACR Fig. 1 | TOF(n=3)/TOF(n=6), sum over states | 1.45 | 1.361 | [0.913, 2.03] | pass |
| Singh path A | δE, kcal/mol | 15.5 | 15.5 | [15.4, 15.6] | pass |
| Singh path A | TDI / TDTS / before | 2 / TS2-3 / no | same | exact | pass |

Strength of the evidence: the ACR ratio range is wide (figure labels to one decimal), so that row
is weak on its own. The published examples cannot tell the `i > j` and `i ≥ j` forms apart; that
is covered by the constructed numbering test below.

PDF confirmation: JCC pp. 980–981, ACR pp. 102 and 104, CPC p. 1417 and Singh manuscript p. 11 were
read from rendered page images (deleted afterwards); the SI S2 entries were checked with
`pdftotext`. JCC p. 979's filling rule was taken from resolve's excerpt.

## Identity and refusal tests (requirements 3 and 4), `test_energetic_span.py`

- `test_one_step_cycle_matches_the_analytic_form`
- `test_tdts_before_tdi_sum_over_states_tends_to_the_span` (constructed)
- `test_three_step_cycle_matches_kozuch_martin_eq16`
- `test_acr_and_jcc_numbering_give_the_same_results`
- `test_rotating_the_cycle_changes_nothing`
- `test_each_set_of_degrees_of_tof_control_sums_to_one` (abs 1e-12)
- `test_output_is_finite_across_the_driving_force_range` (|ΔG_r| 1e-6 … 100)
- `test_dv04_exergonic_cycle_has_a_positive_tof_where_the_starter_gives_zero`
- `test_dv05_a_huge_span_is_not_capped`
- `test_state_energy_counts_each_free_species_once`, `test_a_repeated_node_gets_its_own_key`
- Refusals: `test_refusal_missing_state`, `test_refusal_missing_free_species`,
  `test_refusal_state_composition_mismatch`, `test_refusal_overall_reaction_does_not_balance`,
  `test_refusal_not_exergonic`, `test_refusal_non_finite_input`, `test_refusal_non_finite_result`
- Notes: `test_off_cycle_sink_below_the_first_state_is_noted`,
  `test_off_cycle_sink_is_compared_on_the_first_states_composition`
- `test_every_code_matches_the_run_data_code_pattern`
- Caller errors: `test_a_bad_temperature_raises`,
  `test_a_temperature_other_than_the_thermochemistrys_raises`,
  `test_a_node_without_a_composition_raises`

## Import check (requirement 5)

`test_the_module_imports_no_numpy_engine_or_store`: a fresh interpreter importing
`eta_rxncat.orchestrator.energetic_span` loads no numpy, RDKit, torch, PySCF, geomeTRIC, sqlite3,
`eta_rxncat.engines`, `.store` or `.optimize`.

## Ledger and blast radius

- `ensure-node --from-spec`: exit 0, no change (both globs skipped as globs and already on the
  node; README.md and the ledger skipped as owned by other nodes). Node files before and after:
  `src/eta_rxncat/orchestrator/energetic_span.py`,
  `tests/unit/orchestrator/test_energetic_span*.py`,
  `tests/unit/orchestrator/data/energetic_span/**`.
- `ensure-node --id eta_rxncat_energetic_span --description-file …`: exit 0, description made
  current (686 bytes). `inputs` and `outputs` are still empty (only `apply-review` sets them).
- `hypergraph_updater.py --from-diff b07b8bf --apply --slice OPR.0.8.0.3 --json`, once: exit 0,
  `code_graph.status` ok, `lore_stale_candidates` empty.
  - dirty: `cli`, `core`, `energetic_span`, `hw_probe`, `scaffold`, `species_runner`, `store`
    (all prefixed `eta_rxncat_`). The ledger file is owned by several nodes, and
    `species_runner` owns `tests/unit/orchestrator/**`.
  - blast radius (17): the seven above plus `conformers`, `engines`, `enumerator`, `integration`,
    `mapping`, `optimize`, `review`, `scheduler`, `selectivity`, `thermo`.
  - `unmapped`: the three mission progress and SPEC files, the two untracked
    `.claude/settings.local.json.bak-*` files, and untracked `spec/archive/**` and
    `spec/process/**` paths.
- README.md is unchanged: the four papers are already in `### References` (slice 01).

## Deviations and judgment calls for the auditor

1. **Signature.** `analyze_cycle` takes three keywords the SPEC's signature does not list:
   `composition_by_node: Mapping[str, NodeComposition]` (the SPEC asks for such an argument),
   `energy_level_id` (the result model requires it) and `sink_node_ids` (default empty).
   `thermo_config` is used only to require `temperature_k == thermo_config.temperature_k`
   (`ValueError` otherwise); no standard-state correction is added.
2. **Codes beyond the SPEC.** `composition_mismatch:<cycle>:overall` (mission R13: the overall
   reaction balances), `non_finite_result:<cycle>` (F22 names no code) and the note
   `off_cycle_sink_not_comparable:<node>`.
3. **Sink comparison.** R14 says "below I₀" but does not say how a bare sink compares with an I₀
   that carries free species. The sink is compared directly when its composition equals the I₀
   state's, with I₀'s free species added when it equals the I₀ node's, and otherwise only noted.
   A sink with no G refuses as `missing_state:<node>`.
4. **`not_exergonic`** keeps the state energies and ΔG_r; δE, TDI, TDTS, TOF and X_TOF are empty.
5. **Refused ΔG_r.** `delta_g_rxn_kcal_mol` is not optional in slice 02's model, so a refusal
   before ΔG_r is known stores 0.0. This is a limit of the contract.
6. **Underflow.** A span too large for a float gives TOF 0.0 (finite, not refused); overflow
   refuses. Nothing is clamped.
7. **Missing composition** for a node with a G raises `ValueError` (a caller error, no code).
8. **Examples.** The ACR file also holds n = 3 (needed for the printed ratio 1.45). Transition
   states a source does not give (ACR Fig. 1: three; Singh: step 3 → 4) take the higher adjacent
   intermediate (JCC p. 979). Singh uses intermediates 2–6 as in SI Table S2.
9. The JCC M terms (9.95e17, 1.53e17) are printed but are not analyzer outputs, so they are not
   compared.

## For TJ at Phase 3 (`(to check)`)

- T = 323 K for JCC Table 3 (not restated there).
- T = 298.15 K for ACR Figure 1 ("room temperature").
- Singh's temperature is not used by δE; 298.15 K is a placeholder.
- DV-03 … DV-06 rows are left `open` for the audit.
