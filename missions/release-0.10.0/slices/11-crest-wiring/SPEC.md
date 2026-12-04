---
id: OPR.0.10.0.11
slice: 11-crest-wiring
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Wire sampler: crest into the TS ensemble so CREST samples are Kabsch-placed, frozen-reset and graph/clash-checked through one call site before the unchanged tail, refuse a CREST plan without a usable binary before the lock, stop a failed search with no fallback, record what ran, and add the offline crest_vs_openconf step."
depends_on: [OPR.0.10.0.10]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: [src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/run_plan_models.py, "src/eta_rxncat/review/**", "tests/unit/**", "tests/integration/**", tests/e2e/five_tier.py, tests/e2e/test_crest_stage.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0016, ADR-0022, ADR-0042, ADR-0044, ADR-0045, ADR-0049, ADR-0050]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: CREST wiring into the TS ensemble

## Intent

Wire `sampler: crest` into the TS ensemble so a plan that asks for it gets CREST-sourced samples that
are Kabsch-placed on the frozen atoms, frozen-reset and graph/clash-checked before eta's unchanged tail;
refuse a CREST plan before the lock when the binary is missing; stop a failed search without any
fallback; record what ran; and add the offline `crest_vs_openconf` review step (mission R27, R28, R29;
T23, T26, T27, T30, T32; G8; TJ CREST Q1 A; lead CREST-Q5, R6-H1, R6-M6; red team H-1, M-1, M-3, M-8,
L-3, L-7).

Context the builder needs:
- **Start gate.** Slice 10 committed (its audit may run in parallel; per the pipelined-audit rule the
  auditor diffs the ledger against the judged sha before apply-review).
- **The branch (R27, T23).** In `run_ts_ensemble_detailed` (`orchestrator/ts_ensemble.py:625` at
  `8e2aa4c`; re-derive if moved), under `sampler: crest`, slice 10's `_CrestSearch` returns the **raw**
  block for `seed_final` and the frozen set (cache or run). It is passed to `search_ts_samples`, which
  stays pure. Today `search_ts_samples` has `if used != "openconf": candidates = _etkdg_candidates(...)`
  (`conformers/ts_sampler.py:557–558`), so widening `TSSampler` alone would run ETKDG silently under
  `crest` (M-1). Rewrite it as an explicit `match` on the sampler. Under `crest`:
  1. `place_and_reset` (R28) on every conformer;
  2. the post-reset check (T32) on every placed start;
  3. the shared tail unchanged: eta pre-dedup (`min_rmsds` over automorphisms, 0.125 Å; heavy-atom and
     H-suppressed for metal inputs, T10), face per sample, `TSSample` list with sources `crest:<k>` (k =
     CREST's order index) and `ff_energy_kcal_mol` None (T30).
  Then unchanged: `max_research`, `_PreRelax`, P-RFO, gates, `same_chemistry` (ADR-0085), face check
  (ADR-0042), merge (ADR-0044), window, weights. Organic and metal seeds both run; CREST reads only XYZ,
  charge and multiplicity, so C-1's per-ligand build is not used. ETKDG and openconf are never called
  under `crest`.
- **Placement and reset (R28, T26; lead CREST-Q5).** One pure `place_and_reset(block, seed, frozen) ->
  (coords, drift)` in `conformers/ts_sampler.py`, called only in the `crest` branch, so a fresh run, a
  cache hit and slice 12's diagnostic all use it. Per conformer, in order: Kabsch fit on the frozen
  atoms onto the seed (proper rotation + translation; `_kabsch`, `:371`) applied to all atoms; drift =
  frozen-atom RMSD after the fit, before the reset; frozen atoms reset to the seed exactly. A frozen set
  with fewer than 3 atoms or collinear (`_collinear`, `:280`) gets a translation-only fit, recorded.
  Unconditional, also at 0 drift.
- **Post-reset check (T32; lead R6-H1).** On the plan path `run_ts_node` calls
  `run_ts_ensemble_detailed` without `seed_checks` (`scheduler.py:1079–1092`; default False at
  `ts_ensemble.py:492`), so `find_clash` and the `bond_changed:*` checks never run on samples. Under
  `crest`, after placement and reset and **before** pre-dedup and the `max_research` cut, every start is
  checked whatever `seed_checks` says: `same_chemistry` (`orchestrator/topology_audit.py:63`, ADR-0085's
  rule) against the seed's `perceive_bonds` graph with the forming pairs excluded, and `find_clash`
  (`ts_ensemble.py:240`) with the run's settings. A failing start is excluded and counted
  (`crest_excluded_bond_changed`, `crest_excluded_clash`). If the check needs the orchestrator's helpers,
  pass them as pure callables; `search_ts_samples` must stay free of I/O.
- **Tests pin mechanism only (R6-M6).** Replaying slice 10's fixtures through the fake binary:
  - a synthetic structure, rotated and translated, is recovered to 1e-9 Å by the fit;
  - proline_N: every sample's frozen atoms are byte-equal to the seed; faces equal the seed's;
  - Cu fixture: every sample's frozen atoms are byte-equal to the seed; the recorded drift maximum
    equals a recomputation (report the value; PM13 measured 0.27 Å). The count that keep the seed graph
    is **reported in the proof, not pinned** (slice 12 reports it on the UMA seed);
  - a start with a broken bond and one with a clash are excluded and counted;
  - `search_ts_samples(sampler="crest")` yields no `openconf:`, `perturb:` or `fragment_embed:` source,
    and the ETKDG candidates function is not called (the M-1 trap);
  - **mutation pins**, in a throwaway worktree (`PYTHONPATH=<wt>/src`, main `.venv`), each caught, old
    and new results in the proof: **P1** the `place_and_reset` call removed; **P2** the fit removed
    (reset only); **P3** the reset removed (fit only); **X1** the post-reset check removed.
- **Bind check (R29, T27; M-3).** A sibling of `_check_plan` (`scheduler.py:560`), called next to it at
  `scheduler.py:1567` before the lock and any engine call, resolves the CREST binary, its version and
  the temp root when any TS binding's effective options say `crest`, and raises slice 10's
  `CrestUnavailableError` with its code. `bind_plan` stays pure (`run_plan.py:1–9`). Name the exact line
  it lands on in the proof. Tests: each code refused with no scheduler record, no lock and no stage row
  (US-9).
- **Run-time outcomes (T27).** A binary missing at run time propagates as `CrestUnavailableError`, as
  xtb's `EngineUnavailableError` does (ADR-0045, ADR-0050). A `CrestRunError(code)` stops the node with
  `seed:crest_failed:<code>`, `<code>` ∈ {`exit_<n>`, `timeout`, `no_output`, `parse`,
  `atom_order_changed`}. A test asserts `falls_through(...)` (`ts_fallback.py:83`) is False for each,
  that the node stops under `ts_fallback_bool: true` without trying the next template (US-14), and that
  no openconf or ETKDG candidates are produced. `dedup_capped` applies to CREST samples unchanged.
- **Records (R29; L-7).** `TSEnsemble` (`selectivity_models.py:405`, built at `ts_ensemble.py:821–851`)
  gains, each omitted at None: `sampler_used: "crest"`, `crest_version`, `crest_binary_sha256`,
  `crest_method`, `n_crest_conformers`, `crest_wall_s` (the original run's, also on a hit),
  `crest_cache_hit`, `crest_frozen_drift_max_angstrom`, `crest_excluded_bond_changed`,
  `crest_excluded_clash`, `crest_runtime` (threads, timeout, memory cap). The scheduler record, RunData
  v1 (additive, ADR-0049) and the bundle's TS table carry them; `eta-rxncat summary`'s `samplers` table
  already prints `sampler_used`. Every committed record still loads (test).
- **US-10 (M-8).** A second run of a CREST plan on the same store: the ensemble projection minus
  {`crest_cache_hit`, timings} is byte-equal, and the fake binary counts 0 searches (the `--version`
  probe still runs).
- **Review (R29).** `ts_review` rows and the bundle show `crest:<k>`; the five-tier `tier_delta` step
  needs no change. A `crest_vs_openconf` step (CPU, no engine) in the five-tier harness reads two runs'
  records and writes `crest_vs_openconf.json` per TS template: members by origin, ΔG‡ per member (Grimme
  2012 cited where shown), heavy-atom RMSD of each member to the seed, `identity_rule`, each run's
  Boltzmann-weighted selectivity and the change. A template missing from either run or stopped is a
  row with its reason, never dropped. Tested offline on fake-engine records.
- **E2E.** Extend slice 10's real-binary `crest` E2E (CPU, through the host line, `--ram-mb 4096`):
  eta's CREST branch end to end on the proline_N seed through `search_ts_samples` with the fake engine
  for the tail, asserting frozen atoms byte-equal and sources `crest:`; counts only.

## 1. The Confidence Mandate

**Score: 9/10.**
- The seam is one branch in a pure function with one shared tail; the trap at `:557` is known and
  closed by a test.
- Placement and reset are measured on the probe's fixtures (PM13) and pinned by mutation.
- The bind site exists (`scheduler.py:1566–1567`) and already runs before the lock.
- Residual: where exactly the post-reset check's helpers come from without adding I/O to the sampler.
  The builder decides and says which.

## Mini-requirements

1. Under `sampler: crest`, a TS ensemble's samples come only from CREST (`crest:<k>`), each placed,
   reset and checked before pre-dedup; no ETKDG or openconf call is made.
2. `place_and_reset` is the single call site; P1–P3 and X1 are caught.
3. A CREST plan without a usable binary, the right version or an on-disk temp root is refused before
   the lock with its code; at run time a missing binary propagates.
4. A failed search stops the node with `seed:crest_failed:<code>`, never falls through or back.
5. The `TSEnsemble` CREST fields are in the scheduler record, RunData and the bundle, omitted at None;
   every committed record loads.
6. A rerun is a cache hit with a byte-equal projection and no search.
7. `crest_vs_openconf.json` is written per template, tested offline.

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`.
- [ ] Rewrite the sampler branch as a match; `place_and_reset`; the post-reset check; the trap test.
- [ ] Wire `_CrestSearch` in `run_ts_ensemble_detailed`; fixture replays; US-10 test.
- [ ] The pre-lock check and its tests; run-time outcome codes and the fallback tests.
- [ ] `TSEnsemble` fields, scheduler record, RunData, bundle; old records load.
- [ ] `crest_vs_openconf` step and its offline test.
- [ ] Mutation pins P1–P3, X1 in a worktree; the CPU `crest` E2E through the line.
- [ ] Five oracles; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** skip placement, reset or the post-reset check for any CREST conformer, even at 0 drift.
- **DO NOT** fall back from CREST to openconf or ETKDG, or add a CREST code to ADR-0050's allow-list.
- **DO NOT** put I/O into `search_ts_samples`, or move the bind check into `bind_plan`.
- **DO NOT** put CREST energies into `ff_energy_kcal_mol` or any reported quantity.
- **DO NOT** pin CREST counts or the Cu graph-kept count in a unit test.
- **DO NOT** change any TS gate, `constrained_core` or the frozen-atom definition.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts or nMap.

## Proof contract

- [ ] The branch diff, the trap test and the fixture-replay results with the reported drift and Cu
      graph-kept count (requirements 1, 2).
- [ ] The mutation table P1–P3, X1, old and new (requirement 2).
- [ ] The bind-check line and its refusal tests; the run-time outcome and fallback tests
      (requirements 3, 4).
- [ ] The record fields in each surface and the old-record load test (requirement 5).
- [ ] The US-10 rerun test with the search count (requirement 6).
- [ ] The `crest_vs_openconf` test (requirement 7).
- [ ] The E2E `job run` line and exit.

## Source material

- Mission §5 R27–R29, T23, T26, T27, T30, T32; replan 6 dispositions H-1, M-1, M-3, M-8, L-3, L-7.
- ADR-0016, ADR-0022, ADR-0042, ADR-0044, ADR-0045, ADR-0049, ADR-0050 (CANON); ADR-0085 and PROPOSED
  ADR-0087, ADR-0088.
- `src/eta_rxncat/conformers/ts_sampler.py`, `src/eta_rxncat/orchestrator/{ts_ensemble,scheduler,
  ts_fallback,topology_audit,run_plan}.py`, `src/eta_rxncat/core/selectivity_models.py`,
  `src/eta_rxncat/review/run_data.py`, `tests/e2e/five_tier.py`, slice 10's fixtures.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.10 (options, binary, runner, `_CrestSearch`, fixtures, fake binary).
