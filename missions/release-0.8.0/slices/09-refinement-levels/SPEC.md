---
id: OPR.0.8.0.9
slice: 09-refinement-levels
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Fill the scheduler's refinement phase with single-point, re-optimisation and DFT TS refinement kinds that record their Hessian route and never fall back silently to a lower level."
depends_on: [OPR.0.8.0.4, OPR.0.8.0.8, OPR.0.8.0.18, OPR.0.8.0.19]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/scheduler.py, "tests/unit/orchestrator/test_refine*.py", tests/unit/orchestrator/test_scheduler.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Refinement levels — single point, re-optimisation and DFT TS refinement

## Intent

Fill the scheduler's Phase B with three refinement kinds — `single_point`, `reoptimize` and
`ts_refine` — so MLIP/xTB results are refined at a higher level up to a P-RFO TS search on DFT
Hessians, never silently falling back to a lower level (mission R15, R35, R36; G5 (inputs), G9
(path); US-007; TJ Q-B3 C).

Context the builder needs:
- **Hook:** slice 08 left `refine.run_refinement(…)` as a stub behind a guard. Replace it in
  `orchestrator/refine.py` with the three kinds, called per (refine level, node) in Phase B order.
- **`single_point`:** E at the level on the last opt-level geometry; G = E_ref + G_corr(opt level).
  Species reuse `run_species(single_points=…, energy_source="single_point")`
  (`orchestrator/species.py:540-547`). TS ensembles (new): each member refined at the level and the
  ensemble re-summed with v0.6.0's Boltzmann rule (ADR-0044; degeneracy kept; members not re-deduped,
  geometry unchanged). **Test (US-007):** on a fake engine with distinct E and G_corr values, G
  equals `E_ref + G_corr(opt)` term by term, and swapping the two fails.
- **`reoptimize`:** a species runs `run_species` at the level seeded with the previous level's kept
  geometries, **re-deduped after the geometry change** (v0.6.0 lesson); a TS is not re-optimised by
  this kind.
- **`ts_refine`:** `refine_ts_ensemble(…)`: from the previous level's TS (only the lowest member when
  `only_lowest_bool`, else every member), eta's `PRFOOptimizer` (`optimize/prfo.py`) at the level,
  seeded with the level's exact Hessian, `hessian_refresh_steps` default (5), and
  **`max_wall_time_s` set explicitly** (default 1800 s is below the 5400 s command timeout; use 5000
  and record it). Then a frequency at the level and `validate_transition_state`. Gates at DFT (R35):
  convergence, one imaginary mode and the TS identity core (ADR-0047's GFN2 gate set); windows are
  reported, not gated. `hessian_method` is recorded per Hessian call (initial and each refresh) as a
  list in the `ts_opt` payload (additive payload field; keys unchanged).
- **Failure:** a failed refinement (P-RFO failure, gate failure, SCF failure) sets the node's
  `GraphNodeResult.status = "failed"` with its code for that level; the lower level's G stays under
  its own level id and is never copied into the refinement level (`g_hartree_by_level`). An
  `EngineError` propagates.
- **Measured at resolve (PM4, `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM34.md`):** on TS1a_n at
  M06-2X/6-31G(d) Cartesian d the P-RFO converged in 4 steps with 0 refreshes (218 s); frequency 88 s;
  reactant opt+freq 24 s / 8 s. Use it only to size slice 15; this slice runs **no** engine.
- **Tests** (`tests/unit/orchestrator/test_refine*.py`, fake engines, offline): each kind's order and
  rows; the US-007 term test; re-dedup after `reoptimize`; `only_lowest_bool` picks the lowest
  member; a fake P-RFO failure marks the node failed with no lower-level fallback; `hessian_method`
  list recorded across a forced refresh; an all-hit rerun of a refined plan makes 0 rows and builds no
  engine (R47); the incremental case (an added refine level creates only its rows) is slice 10's.
- **Export records (mission R61, slice 19).** Each refinement fills slice 19's `SchedulerRun`
  records at its refine level, as Phase A does at the opt levels:
  - `ts_refine` and a TS `single_point`: a `TSUnitRecord` with the refined `TSEnsemble`, its
    engine identity from keying, the optimizers used, and a one-attempt `fallback`.
  - `reoptimize` and a species `single_point`: a `SpeciesUnitRecord` with that level's stage keys
    and frequency dispositions.
  - A test asserts one unit per refined node and level.
- **Ledger:** scheduler (`refine.py`, `test_refine*.py`).
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The reused runners were read at `9bc070c` and the DFT path was measured end to end
at resolve. Residual: the TS single-point re-sum reuses v0.6.0's Boltzmann code; the slice locates it
rather than re-implementing it.

## Mini-requirements

1. The three kinds run in Phase B order with the stated inputs and outputs.
2. A `single_point` G is `E_ref + G_corr(opt)` term by term (swap fails).
3. `reoptimize` re-dedups; `ts_refine` honours `only_lowest_bool`, sets `max_wall_time_s`, records
   `hessian_method` per call and gates per R35.
4. A failed refinement marks the node failed and never uses the lower level's energy.
5. An all-hit rerun builds no engine; the default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `refine.py`: the three kinds and `refine_ts_ensemble`; scheduler hook replaced.
- [x] Tests.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change the P-RFO algorithm, the Boltzmann rule or any stage key.
- **DO NOT** fall back silently to a lower level, or mix E and G.
- **DO NOT** run a real engine here.

## Proof contract

- [ ] Test ids per kind and the US-007 term test (requirements 1–2).
- [ ] The dedup, lowest-member, `max_wall_time_s` and `hessian_method` tests (requirement 3).
- [ ] The failure test (requirement 4).
- [ ] The all-hit constructor count and the required checks exit 0 (requirement 5).

## Source material

- Mission R15, R35, R36, R47; ADR-0041, ADR-0044, ADR-0047; `PM34.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.4 (Hessian route), OPR.0.8.0.8 (scheduler hook), OPR.0.8.0.18 (the Cartesian-d
  class's second functional, mission R55), OPR.0.8.0.19 (export records, R61).
