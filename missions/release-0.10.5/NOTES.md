---
mission: OPR.0.10.5
name: release-0.10.5
created: "2026-12-10"
---

# Notes - release-0.10.5

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-10 - mission scaffolded.
- 2026-12-10 - compile batch 2 (slices 06-07) done; spec/active archived by `archive_specs.py --label
  release-0.10.5`, sha256 checked before the move:
  - `spec/archive/20261209_220042_release_0_10_5/Draft_PRD.md` (sha256
    `35ef3343948f6e45859f9c0e8bc49c09ea71c35fa2f06b8299b22cb7507a805a`);
  - `spec/archive/20261209_220042_release_0_10_5/RedTeam_Report.md` (sha256
    `3b628032551d9bd0b5b72b8bcba17b8ffe639259d2aa672c34cd9069ffd69849`).
  - The planning copies (`<planning>/v0.10.5-charged/`) hold the same two files, byte-identical; slice 07's design
    export reads them, never `spec/archive/`.
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.1) import eta_rxncat.conformers.generate as m binds the package function generate, not the module; monkeypatch through importlib.import_module("eta_rxncat.conformers.generate"). anchors: none
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.1) The updater stale hook marked the five PROPOSED v0.10.5 ADRs (0102-0106) stale on slice 01 diff; refine.applies cannot be imported by run_plan (refine imports run_plan), so the node-level rule is restated there. anchors: none
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.2) CHECKPOINT (context cap) base/Start ddb7628. DONE: progress executing; codegraph index ok; sha256(prfo.py) 897c4e19...9d60 at Start; pins counted (dump_stability 8, case_dump_pins 3, plan_compat_v090 9, no_embedding_plan 11, stage_keys_v060 1 test fns). R-4 noise re-measure DONE, band HOLDS: NHC TS5RR GFN2 saddle (CPA TS-1-major has no GFN2 saddle in any store: GFN2 plan run failed no_reaction_mode, UMA-plan GFN2 rows are single points; Ru GFN2 TSs failed), store copy <scratch>/x0105-02/noise/store (ts_opt key 7dfbc0bd..., freq key aae793d2...), FD 0.005 sha c6b48c07... (== stored freq row), FD 0.010 sha 1032df4e...; max |d score| declared 3-71 0.00159, undeclared 0.00052 (109 bonds); 10x = 0.0159 <= 0.02. Job lines + analysis in <scratch>/x0105-02/noise (job-r2.log, out/analysis.json; first submit failed on a script bug before any engine call, r2 summary dump failed on a numpy bool AFTER both Hessians were saved; analysis done offline from the npy, no rerun). BUILT (uncommitted, ruff/format/mypy clean on src): core/ts_models.py (BOND_MOTION_REASONS, BOND_MOTION_NOISE_BAND 0.02 constant, BondMotion, BondMotionCheck, TSValidation.bond_motion, InitialModePick rule signed_bond_motion + signed_overlap_* omitted at None), core/__init__.py, core/run_plan_models.py (TSTemplateBinding.min_bond_motion_score, TSUnitRecord.min_bond_motion_score), core/selectivity_models.py (TSEnsembleMember.bond_motion), optimize/prfo_bond_motion.py (new), thermo/ts.py (bond_motion_check; validator breaking_bonds/min_bond_motion_score kwargs; smoke reproduces PM-C1 UMA 0.929/0.805, GFN2 0.905/0.784), orchestrator/ts.py (TSRecipe.min_bond_motion_score, with_bond_motion, overlap_record bond_motion, validator call), orchestrator/refine.py (_MethodOptimizer forwards stage_key_options), orchestrator/ts_ensemble.py (research: BondMotion.with_single_negative_first; seed candidate initial_mode), orchestrator/scheduler.py (GFN2 core gate reads signed overlap + bond_motion gate; template_recipe; bond_motion_score; unit records), orchestrator/run_plan.py (bind codes bond_motion_without_breaking_bonds, bond_motion_partial_opt_in), review/run_data.py + export.py (BondMotionOptions, RecordRun.bond_motion_by_template, TSIdentity.bond_motion, CHANGES line) + schema regenerated, tests/e2e/five_tier.py (ts_review include bond_motion: DEVIATION, path outside hacf_touches). NEXT: read result of targeted pytest (thermo, optimize, research_initial_mode, stage_keys_v060, run_plan, plan_identity_fields, run_data, dump pins); add test_run_plan CLOSED_CODES entries; write tests T1-T9 (copy PM-C1 uma/gfn2 ts_forming_only xyz+hessian into tests/data, shas in SPEC); Start-vs-end ts_opt key script over 10 shipped plans (worktree <scratch>/x0105-02/wt at ddb7628); mutations (sign fix, breaking-gets-forming-sign, band, keyed value); tick SPEC boxes; ADR-0103 check (unit + band measured); stage, full suites both forks, ensure-node, commit, updater, executed, proof, handoff. ts_fallback grafted templates carry no breaking bonds: G-E not applied there (not in touches) - note for lead. anchors: none
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.2) Swapping the forming and breaking signs together is an equivalent mutant of G-E: every score negates and the whole-set sign fix flips it back, and |<v,d>| is sign-blind; only 'breaking takes the forming sign' (A2 or the P-RFO vector) is a live mutation. anchors: none
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.2) member_gates_for and _Scheduler.ts_job are tested with SimpleNamespace stand-ins (test_scheduler_wiring validation(), test_refine_scheduler); a new attribute read there (bond_motion, template_recipe) breaks them until the stub carries it. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
