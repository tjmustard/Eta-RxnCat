---
slice: OPR.0.8.0.9
candidate_sha: 9e1dcad
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: three refinement kinds on fake engines,
  US-007 term test, all-hit rerun builds 0; full pytest 3493 passed 4 skipped;
  ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.09 Refinement levels

Builder record, not a QA verdict. Start `2b02cd3`; code commit `9e1dcad`.

All test ids below are in `tests/unit/orchestrator/`. K = `test_refine_kinds.py`,
S = `test_refine_scheduler.py`. All use fake engines or RDKit UFF; no DFT, UMA or GPU engine ran.

## Test ids per kind and the US-007 term test (requirements 1-2)

- Applicability: K `test_each_kind_applies_to_its_nodes`.
- `single_point`, US-007: S `test_single_point_species_g_is_e_ref_plus_the_opt_correction`
  (E_ref and E_opt read from their own rows, G == E_ref + G_corr(opt), the swapped sources differ);
  S `test_single_point_ts_members_are_resummed_without_dedup`;
  S `test_single_point_order_rows_and_units` (Phase B order, rows, one unit per node and level).
- `reoptimize` / `ts_refine`: S `test_reoptimize_and_ts_refine_cover_their_own_nodes`,
  S `test_a_gate_at_a_refinement_level_refines_both_entries_in_phase_a`.

## Dedup, lowest member, max_wall_time_s, hessian_method (requirement 3)

- K `test_reoptimize_runs_only_the_seeds_and_dedups_them_again` (survivors == the 2 seeds; both
  converge to 1 record).
- K `test_ts_refine_only_lowest_takes_the_lowest_member`,
  K `test_ts_refine_every_member_without_only_lowest`,
  K `test_ts_refine_never_sums_two_members_of_one_shape`.
- S `test_ts_refine_records_max_wall_time_in_the_row` (5000 default, level value 4000 honoured).
- K `test_hessian_methods_are_recorded_per_call_across_a_refresh` (real `PRFOOptimizer`,
  refresh every step; `hessian_methods` length == `n_hessian_calls` >= 2; a rerun leaves the row).
- Gates: S `test_the_dft_refinement_gates_are_the_identity_core`.

## Failure (requirement 4)

S `test_a_failed_ts_search_fails_the_node_with_no_lower_level_fallback`,
S `test_a_failed_node_is_not_refined_again`, S `test_an_scf_failure_fails_the_refined_node`,
S `test_an_engine_error_in_refinement_propagates`,
K `test_a_failed_search_or_gate_fails_the_refinement`.

## All-hit rerun and required checks (requirement 5)

S `test_an_all_hit_rerun_of_a_refined_plan_builds_nothing`: after both refined plans, reruns give
engine constructions 0, evaluations unchanged, store rows unchanged, every task `cached`, equal
projections and equal units.

| Command | Exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 |
| `uv run mypy` (101 files) | 0 |
| `timeout 3600 uv run pytest` (ETA_RXNCAT_XTB set) | 0: 3493 passed, 4 skipped, 203 deselected |

## test_scheduler.py, lead ruling A (13:31Z 11-29, row qitem-20261129133122-fa1da7d7446e9764)

`hacf_touches` widened by this one file. The whole diff:

```diff
-    def refine(bound: Any, node_id: str, refine_level: Any, store: ArtifactStore) -> Any:
+    def refine(node_id: str, refine_level: Any, store: ArtifactStore, job: Any) -> Any:
         calls.append((node_id, refine_level.level_id))
         return RefinementOutcome(g_hartree=energy)

     return refine


-def test_a_refinement_plan_needs_slice_09(tmp_path: Path) -> None:
-    """The unpatched hook raises, and the lock is released."""
-    plan = toy_plan(refine_levels=[{"level_id": "high", "kind": "single_point"}])
-    with pytest.raises(NotImplementedError, match="not built yet"):
-        run(plan, tmp_path / "s.sqlite")
-    acquire(tmp_path / "s.sqlite").release()
-
-
@@ test_gate_at_a_refinement_level
-    def refine(bound: Any, node_id: str, refine_level: Any, store: ArtifactStore) -> Any:
+    def refine(node_id: str, refine_level: Any, store: ArtifactStore, job: Any) -> Any:
```

## Readings the audit should rule on

1. `reoptimize` is "seeded only": the conformer options become n_embed 1, no torsion-free pass,
   pre-dedup radius 1e6 A, so only the previous level's geometries are optimised. These options key
   the reoptimize `conformer_search` row; no key rule changes.
2. `ts_refine`: the first failing member (index order) fails the node; nothing is excluded and
   carried on. A changed or undetermined face also fails it (ADR-0042), beyond R35's listed gates.
   Members converging to one shape and face merge (ADR-0044), then the 3 kcal/mol window.
3. TS `single_point` also applies the energy window and honours `only_lowest_bool`; species ignore
   `only_lowest_bool`. Its unit lists no optimizer; its sample keys are the opt level's rows.
4. A species `single_point` unit carries the whole run's stage keys and dispositions and the opt
   level's optimizer identity; its tasks include the opt level's cached lookups.
5. The DFT gate set applies when the refine engine is `pyscf_gpu_cpu`; other engines keep
   `member_gates_for`. Opt-level gating is unchanged.
6. `_check_plan` newly refuses a refine level that is also an opt level, or that covers a node kind
   twice (units and G would collide at the end of a run).
7. A gate at a refine level now refines every entry naming it in Phase A. An earlier refine entry at
   another level still runs in Phase B, so such a gate entry starts from the opt geometry.
8. `hessian_methods` is added by a store wrapper in `refine.py`; `prfo.py` and `ts.py` are
   unchanged. `review/export.py` validates `ts_opt` rows as `TSSearchResult` (extra="forbid") and
   will refuse a refined row until it drops the field (slice 11's file).
9. `refine.py` imports the private helpers `_digest`, `_automorphism_permutations` and
   `conformers._rmsd.min_rmsds`, as `ts_ensemble.py` does.

## Ledger and process

- `ensure-node --from-spec`: exit 0, "no change"; scheduler files 8 globs before and after.
- `hypergraph_updater.py --from-diff 2b02cd3 --apply --slice OPR.0.8.0.9`, run once after a
  re-index, exit 0. Dirty: scheduler, species_runner (it shares `test_scheduler.py`). Radius:
  engines, integration, scheduler, selectivity, species_runner. Unmapped: the SPEC and the
  pre-existing untracked `.claude` backups, `spec/archive/`, `spec/process/` names. No lore stale.
- The scheduler node description still says "stub until slice 09" (for apply-review).
- Process slips: the `executing` progress event was recorded at hand-back, not at the start. The
  full pytest's `free -g` (10 GiB available) was echoed in the same command, not a blocking check;
  another rig's job was running on the host. No new paper is relied on; `test_references.py` passes.
