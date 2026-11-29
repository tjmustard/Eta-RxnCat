---
slice: OPR.0.8.0.7
candidate_sha: 6d6c452369bb57cd537566bfac1e75e46227a172
artifact_type: guard
verdict: BLOCKING
money_evidence: "builder evidence only: tasks 1-3 pass (pytest 3271, ruff,
  format oracle, mypy exit 0); requirement 4 (Tier 4 parity) blocked on spec
  contradictions"
---


# Execute proof (partial, blocked): OPR.0.8.0.07 plan binder

Builder record, not a QA verdict. Start `5b2764e`; code commit `6d6c452`. Tasks 1-3 are done;
the Tier 4 converter and parity test (requirement 4) are blocked.

## Requirement 1: refusals, one per code through its entry point

All in `tests/unit/orchestrator/test_run_plan.py`.

- `load_run_plan`: `test_load_run_plan_refuses[unbound_node|unknown_level|ts_binding_missing_rank1|`
  `cycle_not_alternating|cycle_unknown_node]`.
- Agreement: `test_model_refuses_the_same_mapping[<the same five>]`.
- `bind_plan`: `test_bind_plan_duplicate_level`, `_duplicate_cycle`, `_duplicate_binding[ts|species]`,
  `_binding_atom_order_mismatch[...]` and `_atom_order_of_the_right_molecule`,
  `_charged_run_not_supported`, `_composition_mismatch[...]`, `_reactant_priority_after_ts`.
- `test_codes_are_the_closed_set`; `test_bind_valid_plan_constructs_no_engine_and_opens_no_store`.
  No test uses `model_construct`.

## Requirement 2

`test_load_run_plan_embeds_graph_and_seeds[.yaml|.json]`: the dump holds none of `graph_path`,
`seed_xyz`, the input folder, the seed file name or the tmp path.

## Requirement 3

`tests/unit/orchestrator/test_run_plan_candidate.py` (v0.7.0 ethyl candidate).

## Requirement 4: NOT met. Offline probe (not committed)

`~/.cache/eta-rxncat-tmp/exec-080-07-parity-probe.py`, exit 0, fake engine identities, a prototype
converter, `t4_endo_exo_unmapped.yaml`:

| engine | item | spec fields | first-stage keys |
|---|---|---|---|
| xtb, uma | cyclopentadiene, cyclopropene | all equal | equal |
| xtb, uma | TS1a_n, TS1a_x | differ: `reference`, `reference_map`; core and reactant_key equal | `constrained_preopt`, `ts_opt` equal |

xtb keys: TS1a_n preopt `e24cdeab9e0e`, ts_opt `730606ad72d7`; TS1a_x `474f07f68842`,
`af8b85a9a95c`. uma: `dfcc59a08f26`, `9d9977ea5a0d`; `8ca6b738a707`, `5865b2c3d2be`.
Conformer keys: cyclopentadiene `a3292771b7d1` / `907126a62a7b`; cyclopropene `7ea476b3e85f` /
`e08b406987a6` (xtb / uma). Mapped fixture: not converted (see the handoff).

## Requirement 5 (on the committed code, before the ledger update)

`uv run ruff check .` 0; format oracle 0 (979 files); `uv run mypy` 0; `uv run pytest -q` 0:
3271 passed, 203 deselected (`ETA_RXNCAT_XTB` set).

## Ledger

`eta_rxncat_scheduler` description 467 -> 659 characters (rewritten for slice 07).
Updater ran once from `5b2764e`.
