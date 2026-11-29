---
slice: OPR.0.8.0.9
candidate_sha: 081e5a4
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: fix round 1 (U1 refusal, U2 seed-graph
  face); full pytest 3501 passed 4 skipped; ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.09 Refinement levels

Builder record, not a QA verdict. Start `2b02cd3`; code commits `9e1dcad` and `081e5a4` (fix round 1).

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

## All-hit rerun (requirement 5)

S `test_an_all_hit_rerun_of_a_refined_plan_builds_nothing`: after both refined plans, reruns give
engine constructions 0, evaluations unchanged, store rows unchanged, every task `cached`, equal
projections and equal units.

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

## Readings of round 0 (audit iteration 1 ruled them; reading 7 was U1, fixed below)

1. `reoptimize` is "seeded only": n_embed 1, no torsion-free pass, pre-dedup radius 1e6 A, so only
   the previous level's geometries are optimised.
2. `ts_refine`: the first failing member fails the node; a changed or undetermined face also fails
   it (ADR-0042). Members converging to one shape and face merge (ADR-0044), then the window.
3. TS `single_point` applies the energy window and honours `only_lowest_bool`; species ignore it.
4. A species `single_point` unit carries the whole run's stage keys and the opt level's optimizer.
5. The DFT gate set applies when the refine engine is `pyscf_gpu_cpu`.
6. `_check_plan` refuses a refine level that is also an opt level, or covers a node kind twice.
7. (superseded by U1) a gate entry after another refine level started from the opt geometry.
8. `hessian_methods` is added by a store wrapper in `refine.py`; `review/export.py` will refuse a
   refined `ts_opt` row until it drops the field (slice 11's file).
9. `refine.py` imports the private helpers `_digest`, `_automorphism_permutations`, `min_rmsds`.

## Fix round 1 (audit iteration 1 FAIL; lead row qitem-20261129135453-6adc179311faa29e)

Code commit `081e5a4` on top of `1297cd3`.

- U1 (lead ruling, remedy a): `_check_plan` refuses, before the lock, a gate refine level preceded
  in `refine_levels` by another refine entry covering the same node kind, with a plain `ValueError`
  naming the gate level and the earlier level. No binder code added. Phase B chaining unchanged.
  Tests: S `test_a_gate_refinement_preceded_for_its_node_kind_is_refused_before_the_lock` (4 cases,
  no lock file), S `test_a_gate_refinement_preceded_only_for_another_node_kind_is_accepted`.
- U2 (ADR-0042): `refine_ts_ensemble` judges the face on the seed graph: perceived from the opt
  member's start geometry (equal to the seed's by the opt-level connectivity gate) and passed to
  later refinements in `LevelGeometry.bonds`. Test: K
  `test_the_refined_face_is_judged_on_the_seed_graph` (the refined geometry breaks two bonds of a
  forming-bond end, so its own graph gives no face; the refinement passes, also when chained).
- Audit note 5 (optional): S `test_ts_job_gates_the_identity_core_only_on_the_dft_engine`.

| Command | Exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` (1005 files) | 0 |
| `uv run mypy` (101 files) | 0 |
| targeted pytest: refine_kinds, refine_scheduler, scheduler | 0: 57 passed |
| `timeout 3600 uv run pytest -q -p no:cacheprovider` (TMPDIR, ETA_RXNCAT_XTB set) | 0: 3501 passed, 4 skipped, 203 deselected (272 s) |

The full run followed a separate host check (10 GiB available, no pytest or xtb listed; 1-minute
load 15).

### Noticed, not changed (outside the two findings; for the audit to rule on)

- A chain `[ts_refine, single_point, ts_refine]` (species: `[reoptimize, single_point,
  reoptimize]`) starts the last entry from the opt geometry: `single_point` reads the opt level and
  leaves that geometry as the "latest earlier refinement". From reading the code; no test run on it.
- `_merge_shapes` still takes automorphisms from `perceive_bonds` of the first refined geometry,
  where `ts_ensemble.py` uses the seed graph.

## Ledger and process

- Round 0: `ensure-node` "no change"; updater `--from-diff 2b02cd3 --apply` once. Dirty: scheduler,
  species_runner.
- Fix round: `ensure-node --from-spec` exit 0, "no change" (skips the glob, `test_scheduler.py` and
  the ledger path); scheduler files unchanged.
- Fix round: after a re-index, `hypergraph_updater.py --from-diff 2b02cd3 --apply --slice
  OPR.0.8.0.9 --json` once more, without `git restore` (lead's instruction). Exit 0. It marked dirty:
  cli, core, hw_probe, scaffold, scheduler, species_runner, store. Of these, cli, core, hw_probe,
  scaffold and store have no source or test change since `2b02cd3`: the range now includes the
  committed `spec/compiled/architecture.yml`, which those nodes list in `files`. The radius covers
  17 nodes. Unmapped: mission files of this slice, the untracked `.claude` backups and
  `spec/archive/`, `spec/process/` names (listed by the updater, not read). `lore_stale_candidates`
  empty.
- The scheduler node description still says "stub until slice 09" (for apply-review).
- No new paper is relied on.
