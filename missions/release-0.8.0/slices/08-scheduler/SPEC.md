---
id: OPR.0.8.0.8
slice: 08-scheduler
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Run a bound plan serially and deterministically under a sidecar run lock: optimisation tiers with typed gates and ranked fallbacks, refinement and cycle phases, lazy released engines, a canonical SchedulerRun and its result projection."
depends_on: [OPR.0.8.0.3, OPR.0.8.0.6, OPR.0.8.0.7]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/_runlock.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/__init__.py, "tests/unit/orchestrator/test_scheduler*.py", src/eta_rxncat/core/run_plan_models.py, "tests/unit/core/test_run_plan_models*.py", src/eta_rxncat/orchestrator/energetic_span.py, "tests/unit/orchestrator/test_energetic_span*.py", src/eta_rxncat/engines/base.py, src/eta_rxncat/engines/_fairchem_bridge.py, src/eta_rxncat/engines/uma_direct.py, src/eta_rxncat/engines/esen_omol25.py, src/eta_rxncat/engines/mace.py, src/eta_rxncat/engines/rdkit_ff.py, src/eta_rxncat/engines/xtb_subprocess.py, src/eta_rxncat/engines/pyscf_gpu_cpu/engine.py, src/eta_rxncat/orchestrator/species.py, "tests/unit/engines/test_engine_keying*.py", src/eta_rxncat/orchestrator/run_plan.py, "tests/unit/orchestrator/test_run_plan*.py", tests/e2e/plans.py, "tests/e2e/test_plans*.py", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Scheduler — task order, gates, fallbacks, engine lifecycle, run lock, SchedulerRun

## Intent

Add `run_plan(plan, store)` in `orchestrator/scheduler.py`: a serial, deterministic scheduler that
binds the plan, takes the sidecar run lock, runs Phase A (optimisation levels tier by tier with the
typed pathway gates between tiers and ranked template fallbacks), Phase B (refinement levels, via
slice 09's hook) and Phase C (the energetic-span analyzer), with lazy, released engines, and returns
a canonical `SchedulerRun` plus its `result_projection` (mission R2, R7–R10, R22, R24, R28, R36,
R37, R39, R44, R47; G3, G4 (lock), G8; US-004).

Context the builder needs:
- **Inputs:** a `RunPlan` (core, slice 02) bound by `bind_plan` (slice 07, `BoundPlan`). Species
  nodes run `run_species` (`orchestrator/species.py:540`); TS nodes run the TS ensemble path:
  each TS node whose templates are a candidate's grafts calls `run_ts_with_fallback`
  (`orchestrator/ts_fallback.py:263`) unchanged, with `plan.candidate` (mission R60; below); other
  TS nodes walk their bound templates in rank order, falling through only when
  `falls_through(reason)` (`ts_fallback.py:70`, the v0.7.0 R4 allow-list) is true, recorded as the
  same `FallbackRecord`. The selectivity scoring and the typed rule evaluation reuse
  `score_selectivity` (`selectivity.py:110`) and `evaluate_pathway_pruning` (`:191`) unchanged.
- **Two plan inputs (mission R60; replan 8).** Both are additive core fields in
  `core/run_plan_models.py` (already in this slice's touches for R53).
  - **`RunPlan.candidate: EnumeratedCandidate | None = None`.** `plan_from_candidate`
    (`orchestrator/run_plan.py:628`) sets it. The RunPlan validator requires, when it is set:
    - `candidate.status == "ok"`;
    - `plan.graph`'s node ids, in order, and its edges equal `candidate.graph`'s;
    - every TS node whose templates all end `__<candidate_id>` equals `candidate.graph`'s node of
      that id.

    The scheduler hands it to `run_ts_with_fallback` for exactly those nodes. Every other TS node
    takes the generic rank walk.
  - **`RunPlan.selectivity_kind: SelectivityKind | None = None`.** It is required when the graph's
    TS nodes carry ≥ 2 distinct `pathway` labels, and refused (`ValidationError`) otherwise. The
    scheduler passes it as `score_selectivity(kind=…)`.
    - `tests/e2e/plans.py` `harness_to_plan` passes the YAML's `selectivity: kind:`.
    - `plan_from_candidate` keeps `base_plan`'s.
  - **Tests:**
    - Each validator, passing and refusing.
    - JSON and YAML round trips with both fields set.
    - Every existing plan stays valid with the defaults.
    - Slice 07's tests (`tests/unit/orchestrator/test_run_plan*.py`, `tests/e2e/test_plans*.py`)
      still pass. Adjust only a dump comparison that the two new `null` keys change, and say which
      ones.
    - A candidate plan's TS node reaches `run_ts_with_fallback`, with a fake recording the call.
- **Readings settled (mission R60).**
  - **Energy level:** `energy_level_id=None` with cycles means the last refine level, else the
    last opt level. It is recorded in `EnergeticSpanResult.energy_level_id`.
  - **Several opt levels:** each opt level runs from the bound seeds and template starts, **not**
    from level k−1's geometry. A seeded start is R15's `reoptimize`/`ts_refine`.
    - A node not computed at level k−1 (failed, stopped, pruned or unbound) is `skipped_upstream`
      at k.
    - Each level walks templates by rank on its own.
    - A golden variant covers two opt levels.
  - **`optimizer_options`:** they go only to the optimizer the level names (`geometric`: every
    geomeTRIC call at the level; `prfo`: the P-RFO at the level). They pass through the runners'
    existing optimizer and recipe arguments, so they enter keys by the existing `opt.` prefix
    (`species.py:11`, `ts.py:275`). With `optimizer: None`, `optimizer_options` must be empty:
    `run_plan` raises `ValueError` naming the level before the lock or any engine call.
  - **Level group:** a maximal run of consecutive tasks at one level. It is released on a level
    change.
  - **Per-stage task metrics:** a pass-through `ArtifactStore` subclass records each get/put
    (stage kind, key) and delegates everything else unchanged. Engine calls are attributed to the
    last stage looked up. Test: a run with and without the wrapper leaves the same rows, keys and
    bytes, and each task's `engine_calls` sums to the engine total. Every TS ensemble call takes `member_gates`, a
  callable (`ts_ensemble.py:102`). Production code takes it from the caller, and only the test
  harness builds one (`tests/e2e/t4.py:90`, TJ Q-TJ4 A). `BoundPlan` carries none.
  - Add `member_gates_for(level)` in `scheduler.py`, keyed by the level's engine. For
    `xtb_subprocess` (GFN2): mode count, active core and the identity core (the forming-stretch
    overlap at the validator's threshold, forming bonds in phase). For `uma_direct` and any other
    engine: mode count, active core and the full identity. That is `t4.py:90`'s rule exactly; the
    other engines get the stricter branch, stated in the docstring.
  - A test asserts it gives the same `{check: passed}` as `t4.member_gates("gfn2"/"uma")` on
    validation results that pass and fail each check. The scheduler never imports `tests/`; the
    test may.
- **Order (R7, normative):** Phase A — for tier p ascending (node `priority`), for level in
  `opt_level_ids`, for node in id order, for template in rank order (only while falling through),
  the node's stages at that level. After tier p, at `gate_level_id` (default: the last opt level),
  every typed `PathwayPruningRule` whose pathways all lie in tiers ≤ p is evaluated **once**; a
  pathway with no valid member gives v0.6.0's `no_valid_member:<p>` (`selectivity.py:235`) and
  prunes nothing; pruned nodes get `pruned` and no task. TS nodes run in their own tier at any
  priority (this owns v0.7.1 known issue R35). Phase B — for level in the refine levels, every
  computed, unpruned node in (tier, id) order, through `refine.run_refinement(…)` (slice 09; until
  then a stub raising `NotImplementedError` behind a guard that only fires if a plan has refine
  levels — slice 09 replaces it). Phase C — each `CycleSpec` → `analyze_cycle` (slice 03) at
  `energy_level_id`, G_state per R37 from `GraphNodeResult.g_hartree_by_level` (an intermediate's
  `ensemble_gibbs_hartree`, a TS's `G_pathway_hartree`). Pass every keyword of the built signature
  (mission §5 Functions, R54): `composition_by_node` (per node, the element symbols and summed
  charge of its `template_id_used`'s components, from the graph; never inferred from G),
  `energy_level_id`, `thermo_config` (the one the bound species recipes computed those G with),
  `temperature_k=thermo_config.temperature_k` (anything else raises `ValueError`), and
  `sink_node_ids` (the graph's `off_cycle_sink` nodes). Untyped `PruningRule`s are inert and listed
  in `SchedulerRun.inert_pruning_rule_ids`. The task sort key is `(phase, tier, level index, node
  id, template rank, component index, stage index)`, and `SchedulerRun.tasks` is in that order.
- **Gate level (R8):** if `gate_level_id` is a refinement level, that level's refinement for tiers
  ≤ p runs in Phase A with `phase: "A"` and gets no Phase B task.
- **Species fallback (R10):** one table classifying every species drop reason as template fault
  {`not_a_minimum`, the optimisation-failure reason}, benign {`energy_window`,
  `duplicate_after_push`, the mirror-partner reason}, host/engine fault {`scf_convergence`,
  `optimizer_stall`, anything unknown}. Find every reason string the species runner can emit
  (`species.py:550-610` and helpers). Fall through to the next ranked template only when
  `run_species` raises `EnsembleEmptyError`, ≥ 1 reason is a template fault and every non-benign
  reason is a template fault; else the node is `stopped:<reason>`. A test enumerates the emitted
  reasons and fails on an unclassified one. `EngineError` propagates out of `run_plan`.
  `OptimizerWorkerDiedError` stops the node `stopped:optimizer_worker_died` (slice 06).
- **Engine lifecycle (R9, R36, R47):** one engine per level group, built lazily at the group's first
  cache miss (an all-hit rerun constructs none), released before the next group: `close()` if
  present, drop every scheduler reference (including counting wrappers and recipes), `gc.collect()`,
  `torch.cuda.empty_cache()` if `torch` is in `sys.modules`, and cupy's default and pinned pools
  `free_all_blocks()` if `cupy` is in `sys.modules`. Resolve PM3 measured this release in both
  directions (VRAM passes; torch keeps one 64 MiB block after a full UMA release — record it, do not
  chase it here). No per-level child process: host RAM is handled by running mixed UMA/DFT plans as
  two commands (mission R36), which the lazy-engine rule makes cheap. A weakref test proves the released
  engine is dead.
- **Keying without construction (mission R59; replan 7).** The runners build their engine before
  their first cache lookup (`species.py:297, :448`, `ts.py:255`, `ts_ensemble.py:329, :444`, all
  through `species.build_engine` at `species.py:270`). Construction is expensive:
  `_fairchem_bridge.py:157` loads the predict unit, `mace.py` loads the model, and
  `pyscf_gpu_cpu/engine.py:214` queries the GPU. Before the lookup the runners read only
  `engine.stage` and `engine.identity` (through `CountingEngine`). So:
  - **(1) `Engine.keying(stage, **runtime) -> EngineKeying(stage, identity)`**, a classmethod on
    every engine. It returns exactly the resolved keyed stage and identity a constructed engine
    would hold, and it never loads a model, imports `torch`/`cupy`, or touches the GPU.
    - base: the abstract hook. Every concrete engine implements it, and an engine without one is
      a test failure, never a silent construct.
    - `rdkit_ff`: the stage and `library_version("rdkit")`.
    - `xtb_subprocess`: the same checks as `__init__` and the `xtb --version` subprocess its
      identity already runs (cheap, no compute).
    - `pyscf_gpu_cpu`: `__init__`'s stage rules (the basis-derived `ladder_small_basis`, dropping
      `cartesian_basis=False`, the option checks, the xc check), without `gpu_modules()` or
      `memGetInfo`. The per-state `resolved_stage_for` is already pure, and it stays the engine's.
    - `FairchemEngine` (UMA, eSEN): `_resolve` and the method, solvation and option checks.
      `model = <METHOD>@sha256(checkpoint)`, `options.atom_refs_sha256` and
      `options.form_elem_refs_sha256` come from **hashing those files without loading them**, as
      `__init__` already does before `_load`. Content pinning holds because it is the same hash of
      the same file.
    - `mace`: `sha256(weights)` with the pin check, without `torch.load`.
    - Checks that need the loaded model (fairchem's direct-force or missing-task refusal, a load
      error) still run at construction, on the first miss. An all-hit rerun's rows were written by
      a run whose engine passed them.
  - **(2) A scoped provider seam in `species.build_engine`:** a private `ContextVar` that is
    unset by default, so `build_engine` is byte-for-byte today's code outside the scheduler, and
    `run_species`/`run_ts`'s public contracts are unchanged. Inside `run_plan` the scheduler sets
    it for each level group.
    - `build_engine(stage, runtime)` then returns the group's shared `LazyEngine` (memoised on the
      exact `(stage, runtime)`). It answers `stage`/`identity` from `keying` and constructs the
      real engine on the first `evaluate` (that is, the first cache miss).
    - Any other attribute access also constructs. The all-hit test is the guard that no runner
      reads one before its lookup.
    - Release (R9) drops the lazy wrapper and the real engine. The weakref test covers the real
      engine when one was built.
  - **`_engine_factory` (R44) is fixed as `Callable[[StageConfig], type[Engine]] | None`**: it maps
    a stage to an `Engine` subclass. The scheduler calls that class's `keying` for keys and its
    `from_stage` only on a miss.
    - A fake engine is an `Engine` subclass with a counting constructor and its own `keying`
      classmethod, which returns a fixed identity.
    - So the all-hit rerun test counts 0 constructions through the real seam.
  - **Tests** (`tests/unit/engines/test_engine_keying*.py`, offline):
    - Per engine, `keying(stage, **runtime)` equals the constructed engine's `(stage, identity)`
      field by field, and the stage keys built from both are byte-equal. Fairchem and MACE run
      with `_load`/`_load_model` patched to a stub, and real weights files are hashed when present.
    - With `_load`, `_load_model`, `gpu_modules` and `torch` import patched to raise, `keying`
      still succeeds.
    - An all-hit rerun through `run_plan` with real engine classes (loaders patched to count)
      constructs 0.
    - Outside a scheduler scope, `build_engine` returns a constructed engine as today.
- **Run lock (R22, R39):** `orchestrator/_runlock.py`. `acquire(store_path)` opens
  `<store>.lock` with `O_CREAT|O_RDWR|O_CLOEXEC` and takes `fcntl.flock(LOCK_EX|LOCK_NB)`; on
  `BlockingIOError` raise `StoreInUseError` immediately. Taken **before** `ArtifactStore` opens,
  released after it closes (an open behind another writer blocks then raises `StoreBusyError`:
  resolve PM7 side finding). Never flock the SQLite file; never pass the fd in `pass_fds`. Refuse a
  store on nfs/nfs4/cifs/smb3/fuse.sshfs (`/proc/self/mountinfo`) with
  `UnsupportedStoreFilesystemError`. Tests: second run `StoreInUseError` in < 1 s; SIGKILL of a
  holder subprocess releases the lock; the fd is non-inheritable and a Popen child does not hold
  it; acquire/release order around the store. `run_plan(plan, store)` takes a store **path** so it
  owns the order (document it).
- **Record (R24, R28):** `SchedulerRun` (core) serialises canonically; wall times, host load and VRAM
  samples only in `timings`; `plan_sha256` = sha256 of the canonical plan JSON; `eta_version` from
  the package. `result_projection(run)` per mission R28 (status `computed`/`cached` → `done`).
  A fully selective run's `selectivity.ratio` is +inf (`selectivity.py:142-143`): the record and
  the projection's canonical JSON write it as `"Infinity"` and it reads back as inf (mission R50,
  slice 02's serializer); test one such run. Every other float is finite.
- **Test seam (R44):** `run_plan(plan, store_path, *, _engine_factory=None)`: a private,
  keyword-only hook (underscore, documented test-only, not in `__all__`) that lets tests supply
  fake engines (counting constructor, counting calls, raising on call k). No other test flag. Its
  signature and the fake's keying are as in "Keying without construction" (R59).
- **Golden tests** (`tests/unit/orchestrator/test_scheduler*.py`, fake engine, offline): a toy graph
  with two tiers, two competing TS pathways and one typed rule gives a committed golden `tasks` list;
  variants: R8 moved gate level; a rule with a failed pathway (`no_valid_member:<p>`, nothing
  pruned); a pruned node has 0 engine calls; species fallback on and off the table; TS fallback via
  `falls_through`; `EngineError` propagates; an all-hit rerun has 0 rows, 0 calls, 0 engines
  constructed; the G8 toy cycle (one free substrate, one free product, distinct prime G values)
  runs graph → scheduler → analyzer exactly against a hand-computed oracle (R37).
- **ΔG_r on an early refusal (mission R53; replan 2).** Before the scheduler writes any
  `SchedulerRun`, make `EnergeticSpanResult.delta_g_rxn_kcal_mol` `FiniteFloat | None` in
  `core/run_plan_models.py`, with a model validator refusing None while `refused_reason` is None.
  In `orchestrator/energetic_span.py` (slice 03's, closed; this slice owns the change) the
  `missing_state` return and the two `non_finite_result` returns before a finite ΔG_r exists (a
  non-finite input G, a non-finite ΔG_r) pass None; every other return is unchanged, and the module
  docstring's "0.0 if it could not be computed" sentence says None instead. Tests: in
  `tests/unit/core/test_run_plan_models.py`, a refused result with None round-trips through JSON
  as `null`, and None with no `refused_reason` is refused; in
  `tests/unit/orchestrator/test_energetic_span.py`, `missing_state` and both early
  `non_finite_result` cases give None, and `composition_mismatch` and `not_exergonic` keep a finite
  ΔG_r. Slice 03's published-example tests and their data stay byte-unchanged and green. The
  record and `result_projection` write the field as `null` (slices 10 and 11 read it so).
- **Ledger:** scheduler (≤ 1500). Core is above the R21 1700 mark since slice 02, so if this
  slice's core change makes the updater dirty core, compress core's description first (before and
  after counts in the proof). The engines node (1683 chars) goes dirty with R59. Compress it first,
  then add the keying sentence, with the before and after counts in the proof. `apply-review`
  refuses over 2000.
- **Ledger runs on the resumed build (replan 7, kept as the builder deferred them):** `ensure-node`
  and `hypergraph_updater.py --apply` run **once** over `b08e08c..` the resumed build's last code
  commit (the updater `--from-diff b08e08c`), with no earlier run to restore.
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

**Score: 9/10.** Every reused function was read at `9bc070c`; order, gating, fallbacks and the lock
are specified normatively, and the lock design was measured (PM7). Residual: slice size — Phase B is
a hook filled by slice 09 and the CLI is slice 11's, which keeps this slice bounded.

## Mini-requirements

1. `run_plan` produces the golden `tasks` order for the toy graph and each variant.
2. Gates are evaluated once per rule between tiers; pruned nodes cost 0 calls; `no_valid_member`
   prunes nothing.
3. TS and species fallbacks follow `falls_through` and the R10 table; the table test fails on an
   unclassified reason; `EngineError` propagates.
4. Engines are lazy and released (weakref dead); an all-hit rerun constructs none. Every engine's
   `keying` equals its constructed stage and identity, and the keys are byte-equal (R59).
5. The sidecar lock refuses a second run in < 1 s, releases on SIGKILL, and is not inherited.
6. `SchedulerRun` is canonical and `result_projection` matches R28; the G8 cycle is exact.
7. `delta_g_rxn_kcal_mol` is None exactly on the R53 early refusals, in the core model, the
   analyzer and the record; `analyze_cycle` is called with every keyword (R54).
8. `RunPlan.candidate` and `selectivity_kind` exist with their validators; candidate TS nodes reach
   `run_ts_with_fallback`; the five R60 readings hold as stated, each with a test.
9. The default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] R53 first: the core field, the analyzer's None returns, their tests.
- [ ] `_runlock.py` and its tests.
- [ ] `scheduler.py`: phases, order, gates, fallbacks, lifecycle, record, projection.
- [ ] R59: `Engine.keying` per engine, the `build_engine` provider seam, `LazyEngine`, their
  tests.
- [ ] R60: the two `RunPlan` fields and validators, `plan_from_candidate` and `harness_to_plan`
  setting them, the readings, their tests.
- [ ] Golden and variant tests; the R10 enumeration; the G8 oracle.
- [ ] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** let reaction-graph edges order tasks or run anything in parallel.
- **DO NOT** change `score_selectivity`, `evaluate_pathway_pruning`, `run_ts_with_fallback`,
  `falls_through` or `run_species`'s contract.
- **DO NOT** flock the SQLite file, or open the store before the lock.
- **DO NOT** add a public test flag to `run_plan`.
- **DO NOT** change any stage key, identity value, keyed option, `ENGINE_IMPL`, or `run_species`'s
  or `run_ts`'s public contract (R59). `keying` must reproduce today's values, never redefine them.
- **DO NOT** load a model, import `torch`/`cupy` or query the GPU in any `keying`, or patch a
  module global in place of the scoped `ContextVar`.

## Proof contract

- [ ] The golden `tasks` file and each variant's test id (requirements 1–3).
- [ ] The lifecycle and weakref tests, the constructor count on an all-hit rerun, and the per-engine
  keying-equality table with the hashed files named (requirement 4).
- [ ] The lock tests with timings (requirement 5).
- [ ] The projection test and the G8 oracle comparison (requirement 6).
- [ ] The R53 test ids (core and analyzer), the `git diff` of `energetic_span.py` limited to the
  early returns and the docstring sentence, and the Phase C call's keywords (requirement 7).
- [ ] The R60 test ids (validators, round trips, the candidate call, two opt levels, the energy
  default, empty options, the store wrapper's row/key equality) and any slice 07 dump test
  adjusted, with the reason (requirement 8).
- [ ] The required checks exit 0 (requirement 9).

## Source material

- Mission R2, R7–R10, R22, R24, R28, R36, R37, R39, R44, R47, R50, R53, R54, R58, R59, R60; the BLOCKED reports
  `qitem-20261129081947-025f23c6…` and `qitem-20261129084033-12f80f61…`; ADR-0046, ADR-0050, ADR-0002 (sidecar
  supersede proposal); `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM127.md` (PM7).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.3 (analyzer), OPR.0.8.0.6 (cure codes), OPR.0.8.0.7 (binder).
