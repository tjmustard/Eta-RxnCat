---
mission: OPR.0.8.0
name: release-0.8.0
created: "2026-11-29"
---

# Notes - release-0.8.0

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-11-29 - mission scaffolded.
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.1) Adding a node with test globs under tests/unit/orchestrator/ needs ensure-node --allow-shared (species_runner owns tests/unit/orchestrator/**); without it ensure-node exits 2. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.1) Most method papers eta uses have no full citation in repo text; README References marks them (to check). A later slice that confirms one edits that entry, and tests/unit/test_references.py requires every DOI in docs, SOURCES.md, src and e2e/integration tests to be listed there. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.2) RunPlan refuses unbound nodes and unknown ids at model level (ValidationError), so slice 07 can only reach unbound_node/unknown_level through model_construct or model_copy, or by checking raw input before validation; SelectivityResult allows ratio=inf but SchedulerRun refuses it (R14), so slice 08 must not build a run with an overflowed ratio. anchors: src/eta_rxncat/core/run_plan_models.py
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.3) analyze_cycle takes keyword composition_by_node, energy_level_id and sink_node_ids; slice 08 must pass them, and its temperature_k must equal thermo_config.temperature_k or it raises ValueError anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.3) EnergeticSpanResult.delta_g_rxn_kcal_mol is not optional, so a refusal before dG_r is known stores 0.0; read it only when refused_reason is None, not_exergonic or composition_mismatch anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.3) Singh path A gives dE 15.5 only with SI Table S2 state set 2 to 6; ACR Figure 1 has no TS for three association steps, filled by the JCC p. 979 higher-neighbour rule anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.4) GPU KS HessianClass is a 5-tuple (cart last); functional and basis are not in the class, so any cart=True RKS/gas/no-ECP/grid-3 KS functional routes analytic on the one M06-2X/6-31G(d) measurement; slices 09/15 should read that scope. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.4) README engines bullet (near line 109) still says the GPU analytic-Hessian class does not include cartesian_basis; outside slice 04 touches, for the v0.8.0 doc refresh (slice 17). anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.5) worker == inline holds only at one BLAS thread count: on the UFF T1 constrained dihedral, inline at 20 threads took 98 calls and the 4-thread worker 128 (geometries diverge up to 3.5 A mid-path); with the parent capped at 4 they are byte-equal. Any cross-mode or cross-run comparison (slices 06, 14) must fix the parent thread count. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.5) A SIGKILLed child can show state Z in /proc/PID/stat while its other threads still exit and waitpid reports nothing; liveness checks must scan /proc/PID/task. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.6) Slice 06: geometric stalls/deaths are uncached; TSEnsembleRun.stalls is the new in-memory record (TSEnsembleExclusion in core is unchanged). tests/e2e/t4_flexible.py used the deleted deadline (outside touches; lead ruling A, qitem-20261129070254). _geometric_worker.py:129 comment still names the asynchronous deadline (file outside touches). anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.7) Raw e2e5 species XYZ and P1b_x files are not in AddHs(smiles) atom order; a graph component bound by a SpeciesBinding must be reordered first (run_plan.smiles_ordered), while seed geometries stay raw. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.7) t4_mapped_selectivity_pruned.yaml has no start_xyz: the endo start is a per-engine promoted JSON, the exo start is engine-relaxed at run time, and the downstream conformer options (n_embed 10, seed 42) live only in tests/e2e/t4.py. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.7) tests/e2e/plans.py names engines gfn2|uma but e2e_env and the v0.4.0 start_from_fixture path templates use xtb|uma; callers loading a harness start for gfn2 must pass xtb (slices 13, 14). anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.8) Every runner builds an engine before its first cache lookup (the stage key needs engine.stage and identity), so R47 lazy engines and R9 one-engine-per-group need a seam at species.build_engine and a construction-free keyed identity in engines/ anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.8) fairchem's pretrained_mlip imports torch; eta reads its pretrained_models.json and _config.CACHE_DIR directly so Engine.keying stays torch-free (91aaac7) anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.8) conformer_search keys omit engine options, so a second opt level hits the first level pool row anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.8) FOR SLICES 09-11: import run_plan from eta_rxncat.orchestrator.scheduler (package name run_plan is the binder submodule); refine.run_refinement returns RefinementOutcome anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.11) SchedulerRun keeps no graph, SampleKeys, TSEnsemble, engine identity or PreRelaxStall records, and SpeciesResult carries no stall budget fields; an exporter from (SchedulerRun, store) cannot build RunData candidates, network or stall records anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.18) A second cartesian_basis row breaks any record test that unpacks "the one Cartesian row"; select rows by xc or by own limit instead. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.19) Candidate TS nodes record ensemble, samples and stalls only for the chosen template: run_ts_with_fallback returns no run or stall budgets for other attempts (slices 11, 16) anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.19) tests set ImaginaryUFF.imaginary_calls on the class and never restore it; a test using it must set it itself anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.9) FOR SLICE 11: a refined ts_opt row carries an extra hessian_methods field, so review/export.py TSSearchResult.model_validate(row) (lines ~216 and ~387) refuses it unless the exporter drops the field first anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.9) FOR SLICES 13/15: reoptimize and ts_refine may share one refine level id (they cover different node kinds); a refine level equal to an opt level, or covering a node kind twice, is refused before the lock anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.9) A later TS refinement judges faces on the seed graph carried in LevelGeometry.bonds; a single_point entry between two refinements resets the geometry the later one starts from to the opt level (not changed in slice 09). anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.9) A refined TS can perceive another graph than the seed (no connectivity gate), so every refine-side atom matching takes LevelGeometry.bonds, never perceive_bonds of a refined geometry. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.10) result_projection keeps cached TS pre-relax wall times in nodes[*].fallback.attempts, so a plan with a TS fallback gives different projections in two separate stores (equal in one store); the resume toy plan has only a species fallback (wall 0.0). anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.10) A SIGKILLed run leaves its eta-geometric-worker-* job directory in TMPDIR when the kill lands during an optimization (the parent TemporaryDirectory never unwinds); no process survives. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.11) SchedulerRun has one TSUnitRecord per attempted template, so one RecordRun per unit repeats _unit_id(candidate, pathway, engine); bound species ids repeat across a node's templates and TS template ids are unique only within a node anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.11) export_run_data requires a RecordCandidate for every run, so a scheduler run without plan.candidate needs an in-memory stand-in (id plan) anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.12) The v0.7.0 M12 driver (slice 09) fails its 'frequency options' check (expects 2, stub has 5 rows since slice 16) at 303bfaa and at 3a2d8ce alike; a toy cycle whose states sum the same species has all g_rel 0, so its TDI/TDTS are ties, not known answers. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.13) The committed hf13_ts1b_x_graft.uma plan starts TS1b_x from the unrelaxed pure graft; the v0.6.0 runs that stalled started from t4.grafted_exo_start (relaxed on UMA, core [1,2,3,5]), which a plan cannot hold, so slice 14 must relax and rebuild the start if its 13 commands are to repeat that unit. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.20) The geomeTRIC worker's stale-dir sweep runs on the first WorkerClient.run of every process, so ordinary tests and runs also sweep the real TMPDIR; it removes only owner.json-marked dirs whose owner pid is gone. anchors: none
- 2026-11-29 [field-note] (agent:hyper-execute, slice OPR.0.8.0.14) hypergraph_updater --from-diff marks scaffold/core/store/hw_probe/cli dirty whenever ensure-node edited architecture.yml first, because that file is owned by those nodes; SchedulerRun.tasks is sorted by task id, not execution order, so find an interrupted task by partial engine_calls, not by position. anchors: none
- 2026-12-01 [field-note] (agent:hyper-execute, slice OPR.0.8.0.21) A species single_point after a reoptimize replays that level spec and recipe; a conformer that stalled there wrote no row, so the replay retries it (as a replay of the opt level already did). anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
