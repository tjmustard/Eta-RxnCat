# RedTeam_Report: eta v0.8.0 Draft PRD (plan ahead)

**For:** `/hyper-resolve` (spec-resolve), which triages these findings into the v0.8.0 mission after
the v0.7.0 push and v0.7.1. **Row:** `<queue-item>`.

**Input:** `spec/active/Draft_PRD.md`, sha256
`be6037438bcbbbe73d4547833a3376087a85f2a3f225e6b9200c6fce79d7fdd5` (checked before starting; it matched).
**Code read at:** `feature/eta-rxncat-v0.7.0` HEAD `9af416e`, with slice 03 in the working tree.
`missions/release-0.7.0/SPEC.md` was read for what v0.7.0 will deliver. Resolve re-verifies everything at
the v0.7.1 base.

**Out of bounds for this attack:** TJ's decisions Q-B1 A, Q-B2 A, Q-B3 C and Q-B4 B. These findings
attack how the draft carries them out, not the decisions themselves.

## Evidence base

- **Lore:** `hyper_lore.py list --json` returns 53 nodes, all `PROPOSED`, all `origin: agent`. Under
  R23, **no lore node is binding**: there is no CANON, no stale CANON and no `user-decision` node, and
  the graveyard is empty. ADR ids are cited below as context, not as binding constraints. The binding
  constraints are TJ's verbatim rows in the draft's table.
- **Ledger:** `hyper_ledger.py impact --nodes eta_rxncat_optimize` gives
  `[eta_rxncat_enumerator, eta_rxncat_mapping, eta_rxncat_optimize, eta_rxncat_selectivity, eta_rxncat_species_runner]`.
- **Code graph:** `hyper_codegraph.py search` returned `status: ok` with backend `codebase-memory-mcp`
  0.12.1. I used grep and direct reads for the rest.
- **Measured, read-only and CPU-only:** `.venv/bin/python -I -c "import eta_rxncat.optimize"` loads 168
  modules. These include `eta_rxncat.engines` and every engine module in it (`mace`, `uma_direct`,
  `pyscf_gpu_cpu.*`, `xtb_subprocess`, `_fairchem_bridge`), plus `pydantic` and `numpy`. No torch,
  rdkit or pyscf library is loaded.
- **HF-13 evidence** (`<planning>`):
  - The stall is geomeTRIC-internal numpy work, with no engine frame in any dump.
  - The trigger is "the run-to-run noise of the UMA (CUDA) energies/gradients"; the same inputs pass
    10 of 13 times.
  - OpenBLAS runs 20 threads by default.
- **Host:** `stress-ng` is not installed (`which stress-ng` → not found).

**Severity scale:**
- **Critical:** a goal is unachievable as written.
- **High:** a likely wrong result or an unsafe state.
- **Medium:** an ambiguity the builder would have to guess.
- **Low:** hygiene.

## Findings index

| # | Sev | Section | One line |
|---|---|---|---|
| F1 | Critical | §5 Contracts / G2 / G10 | `SpeciesBinding` has no seed geometries, so keys cannot equal v0.6.0's. The Tier 4 input is a harness fixture, not a `ReactionGraph`. |
| F2 | High | §5 R16 / R5 / G12 | R5 adds new reason values to *existing* RunData fields, which contradicts R16 ("existing enums gain no members") and may break G12's lenient-reader load. |
| F3 | High | §5 R4 / PM2 | PM2 measures request-to-request gaps, which include the parent's engine time. At DFT, `20 × gap` makes the watchdog useless. |
| F4 | High | §5 R3 | The child-import rule cannot hold for a worker under `eta_rxncat/optimize/` (measured), or under `multiprocessing` spawn's re-import of the main module. |
| F5 | High | §5 R3 / R5 / R10 | No classification for a worker that dies (EOF, OOM-kill, segfault) or raises a non-geomeTRIC exception, and no rule for re-raising the parent's `EngineError` as its real class. |
| F6 | High | G4 / R24 | "`SchedulerRun` byte-equal to an uninterrupted run" is false by construction: the `TaskOutcome` status, `engine_calls` and `rows_created` fields differ between `computed` and `cached`. |
| F7 | High | §5 R22 / PM7 | Closing any extra fd on the SQLite file drops that process's SQLite POSIX locks. PM7 as designed does not test this. |
| F8 | High | §5 R12 / §6 | R12 writes a recalled δE rule, which §6 forbids. δG′ᵢⱼ is unspecified, and no test ties the δE convention to the TOF_sos convention. |
| F9 | High | G9 / R15 / PM4 | The cost of "ensemble (or TS)" is unbounded. The CPU fallback is an FD Hessian (6N gradients). The GPU analytic class was never measured at `cartesian_basis=True`. The window is "gated as UMA" or "reported". |
| F10 | Medium | §5 R9 / PM3 | The engine-release recipe omits CuPy's memory pool (GPU4PySCF), and PM3 measures one direction only. |
| F11 | Medium | §5 R5 / R6 / PM1 | Thread mode and persistent-worker reuse are not part of the PM1 gate design. Byte-equality is defined against an unstated baseline. |
| F12 | Medium | R5 / Out of scope | Stall rows are cached immutably, but HF-13 stalls are noise-triggered (evidence). G11 and the replay need a stated store rule. |
| F13 | Medium | §5 R7 / R2 | Tier order versus reactant dependencies: no task edge or bind check ensures a TS's reactants are computed by the time ΔG‡ is needed. |
| F14 | Medium | §5 R13 | G_state with free species is not defined (counts × G, standard state). The source of a TS node's G is not named. |
| F15 | Medium | R17 / R19 / PM5 | A CSP need for styles cannot be found by grep. The sink scan conflicts with vendored minified code. |
| F16 | Medium | R4 | One inactivity budget covers spawn, import and IC build as well as steady-state think time. |
| F17 | Medium | G10 | "Pruning decisions equal v0.6.0's" for `t4_endo_exo_unmapped`, which has no pruning rule. The pruned fixture is `t4_mapped_selectivity_pruned`, in harness format. |
| F18 | Low | R6 (v0.7.0) / R5 | The stall cap keyword and strings: old `PreRelaxTimeout` rows and new stall rows must both count. |
| F19 | Low | Blast radius / lore_refs | The enumerator is in optimize's measured blast radius but listed "untouched". Conformers are listed in the blast radius but are not in it. ADR-0053 is missing from `lore_refs`. |
| F20 | Low | PM2 / heavy-run | `stress-ng` is not installed. |
| F21 | Low | §5 Functions | `run_plan(..., kill_after_engine_calls=)` puts a test hook in an API meant to last to v1.0. |
| F22 | Low | R12 | Numerical form: the numerator overflows or loses precision without `expm1`/log-space. |
| F23 | Low | G3 | "0 engine calls" on an all-hit rerun does not say whether engines are *constructed* (UMA model load, GPU). |

No finding needs a TJ question. Each one is a resolve or lead decision. Where a finding touches a TJ
decision (F9 and Q-B3 C), it gives a reading of his text that resolve can adopt, and it names the
existing conditional PM4 row as the escalation path.

---

## Intent / TJ decisions Analysis

* **Clarifying Questions:**
  - Q-B3 C says "full DFT TS refinement (P-RFO on DFT Hessians) on TS1a_n". G9 says "UMA TS1a_n
    ensemble (or TS)". Which is the acceptance: every ensemble member refined, or the lowest member?
    See F9.
  - Q-B1 A says "Measure byte-identity before the build". Byte-identical to which in-process
    configuration: today's default 20-thread OpenBLAS, or a capped one? See F11.
* **What-If Scenarios:**
  - PM1 passes on a single fresh child, but the shipped persistent worker reuses one interpreter for
    hundreds of optimisations. Any module-level state in geomeTRIC or numpy would then make the
    shipped path differ from the measured one (F11).
* **Points for Improvement:**
  - Name the in-process baseline for PM1 explicitly. Name `only_lowest_bool` for G9 (F9).

## §1 Introduction & Goals Analysis

* **Clarifying Questions:**
  - **G2/G10 (F1, Critical).** How does a `RunPlan` reproduce v0.6.0 keys when `SpeciesBinding`
    carries only `smiles` and `conformer_options`?
    - v0.6.0's `SpeciesSpec` has `seed_geometries` (`orchestrator/species.py:116`), and the Tier 4
      fixture seeds each species from XYZ (`t4_endo_exo_unmapped.yaml`:
      `seed_xyz: [xyz/1_cyclopentadiene.xyz]`).
    - Keys hash the geometry (`store/keys.py:114`, `geometry_payload(state)`). Without the seeds, the
      conformer set differs, and so do the keys.
    - The Tier 4 input is a harness file (`schema: 1`, `fixture:`, `species:`, `pathways:` with
      `start_xyz`), **not** a `ReactionGraph`. Slice 12 must author a graph whose template geometry
      bytes equal those XYZs, and nothing in §5 says how.
  - **G4.** Does "byte-equal" mean the whole `SchedulerRun` minus `timings`? See F6.
  - **G9.** Is the window `[10.7, 24.7]` gated or reported? R15 says "Gates are those of the level's
    engine family (DFT gates as UMA does, ADR-0047)", and ADR-0047's UMA gates include windows. G9 says
    "Reported". See F9.
  - **G11.** Is N counted on a fresh store per command? A stall row is cached as `COMPLETED`
    (`ts_ensemble.py:213-222`), so on a shared store, repeats 2…N are cache hits. See F12.
* **What-If Scenarios:**
  - The slice 06 key-parity gate runs `build_stage_key` over states built from SMILES, while v0.6.0
    used seed XYZs. Parity fails on every species key, and the builder then has to invent the missing
    field mid-slice.
  - G10 compares the pruning decisions of a fixture with no `pathway_pruning_rules`. The gate passes
    vacuously (F17).
* **Points for Improvement:**
  - **F1:** add `seed_xyz: list[...]` (or embedded seed states) to `SpeciesBinding`. Add a TS start
    geometry to `TSTemplateBinding`, or state that it is the graph template's `TemplateGeometry`. Make
    slice 12 convert each v0.6.0 harness YAML into a graph plus plan through a tested converter whose
    output reproduces the harness's `SpeciesSpec`/`TSSpec` field by field. Gate that offline before
    any E2E.
  - Give G10 two inputs: `t4_endo_exo_unmapped` (selectivity) and `t4_mapped_selectivity_pruned`
    (pruning).

## §2 Confidence Mandate / Pre-build measurements Analysis

* **Clarifying Questions:**
  - **PM2 (F3, High).** "the max gap between consecutive requests" includes the parent's
    `engine.evaluate` time. At UMA this is milliseconds, but a DFT gradient takes tens of seconds or
    more, and a pre-relax at DFT (R15 `reoptimize`) would set `20 × max gap` to many minutes. What is
    measured: request-to-request, or child think time (reply sent → next request received)?
  - **PM1 (F11).** Which byte-equality is the gate?
    - child@default vs inline@default;
    - child@4 vs inline@4;
    - or child@4 vs inline@default?

    OpenBLAS's blocked `eigh`/`svd` results can depend on the thread count, so the third comparison is
    likely to fail for reasons unrelated to IPC.
  - **PM1.** Is the persistent worker measured, or a fresh child per case? R3 ships "one persistent
    worker per run".
  - **PM4 (F9).** The CPU path for a KS Hessian is `finite_difference`: `HESSIAN_SUPPORT` and
    `_hessian_method` (`pyscf_gpu_cpu/engine.py:62-70, 622-633`) mean 2×3N = 108 M06-2X gradients per
    Hessian for 18 atoms. Is the CPU number measured with eta's default `hessian_refresh_steps` (5)
    (`prfo.py:230`)?
  - **PM4.** The GPU analytic KS Hessian is trusted per `GPU_ANALYTIC_KS_HESSIAN_CLASSES`
    (`gpu.py:28-42`), keyed `(scf_type, solvation, ecp, grids_level)`, with **no `cartesian_basis`
    dimension**. Was the analytic-vs-FD agreement ever recorded at `cartesian_basis=True`?
  - **PM7 (F7).** Does the test close the lock fd while an `ArtifactStore` in the same process has an
    open transaction?
  - **PM2.** When the HF-13 stall is replayed from the v0.6.0 replan-3 inputs, does it recur
    deterministically? The evidence says the trigger is CUDA noise, so a single replay may simply pass.
* **What-If Scenarios:**
  - PM1 passes in default-thread mode, but the build ships capped threads to tame the 1700 % burn the
    evidence recorded. The shipped path is then never measured, and G10's promoted bounds silently
    absorb the drift.
  - PM4 runs on the GPU and fits. In the E2E, the UMA process still holds VRAM (F10), so the engine
    falls back to the CPU and to an FD Hessian. Each refresh becomes 108 DFT gradients and the
    `timeout 5400` fires. That is stop-and-report, but only after hours of host time.
* **Points for Improvement:**
  - **PM2:** timestamp `reply_sent_k` and `request_received_k+1` in the parent, and size the budget
    from child think time only. Report the engine time separately.
  - **PM1:** a 2×2 matrix (inline/child × default/capped), with the persistent worker running the
    three cases back to back in one child, ladder retries included. The gate is child@T == inline@T
    for the T that ships. Record whether inline@shipped-T equals inline@default (if not, it is a
    reproducibility note, not an IPC failure).
  - **PM4:** add (6), a GPU analytic vs FD Hessian comparison at `cartesian_basis=True` on TS1a_n
    (max |ΔH|, ν_imag), before the analytic path is trusted. Measure the CPU path with the real
    refresh count. Report the projected wall for both `only_lowest` and the full ensemble.
  - **PM2:** replay the stall K times (K from the 3/13 rate, e.g. ≥ 10) or record "not reproduced in
    K". Its determinism decides F12.

## §3 Scope Analysis

* **Clarifying Questions:**
  - Slice 05 "retires the in-process async guard". `_deadline.py` and `PreRelaxTimeout` stay
    importable for old rows (R5). Is the `PyThreadState_SetAsyncExc` code also kept, or only the
    exception class? §6 bans `PyThreadState_SetAsyncExc` "in new code", which leaves the old module
    ambiguous.
  - The merge "09 into 07": the G4 harness needs the full scheduler, the lock and the worker (slices
    04-07). Does the merged slice also own the subprocess-SIGKILL harness?
* **What-If Scenarios:**
  - Slices 13, 14 and 15 are all GPU E2Es on one host under "one DFT Hessian at a time". Nothing in the
    scope orders 14 (DFT) after 13's UMA runs have released the card.
* **Points for Improvement:**
  - State that `_deadline.deadline` is deleted and that `PreRelaxTimeout` stays importable for old
    rows (or the reverse).
  - Name the order of the GPU E2E slices in the mission.

## §4 User Stories Analysis

* **Clarifying Questions:**
  - US-005, "a killed run resumes to the same answer": "answer" should be defined as the projection
    in F6, not the full record.
  - US-013 is "MACE env save/restore … if v0.7.1 has not done it". Who checks, and against what? The
    checker should be a named test at the base.
* **What-If Scenarios:**
  - US-007's "species and TS single-point refinement tested on a fake engine" passes, while the real
    TS single-point path re-sums an ensemble whose `G_corr` comes from a different engine. A unit-mixing
    bug (Eh vs kcal/mol, or E vs G) shows up only at G9.
* **Points for Improvement:**
  - Add to US-007 a unit test that a `single_point` refinement's G equals `E_ref + G_corr(opt)`, term
    by term, on a fake engine with distinct E and G_corr values, so that swapping them fails.

## §5 Technical Specifications Analysis

### R1-R2 Input shape and the task DAG

* **Clarifying Questions:**
  - **F13 (Medium).** R2 lists the task edges: level k−1 → k, stage → stage, opt → refine, tier → gate,
    states → cycle. It has **no edge from a TS node to its `reactant_node_ids`**. R7 orders by tier,
    and ΔG‡ (and G9's "DFT//DFT ΔG‡ with DFT-optimised reactants") needs the reactants. What happens
    when a reactant species node has a higher `priority` than its TS?
  - Does `plan_from_candidate` produce species seeds (F1)? The v0.7.0 candidate carries grafted
    geometry for TS nodes only.
* **What-If Scenarios:**
  - A user graph puts reactants at priority 2 (they are "downstream" in the declared tiers). Tier 1's
    TS runs and the gate evaluates ΔΔG‡ (no reactants needed), but the TS ΔG‡ is reported as missing,
    or computed from reactants run later at another level group.
* **Points for Improvement:**
  - Add a binder refusal, `reactant_priority_after_ts:<ts>/<species>`, or add the reactant edge to the
    task DAG. Put the refusal in the closed refusal set.

### R3 Cure shape

* **Clarifying Questions:**
  - **F4 (High).** Where does the worker module live?
    - The measured import of `eta_rxncat.optimize` loads every `eta_rxncat.engines.*` module, because
      `optimize/__init__.py` imports `geometric_impl`, which imports `eta_rxncat.engines`. A worker at
      `eta_rxncat/optimize/_worker.py` therefore imports the engines package in the child, and R3's
      isolation test ("imports nothing from `engines`") fails at once.
    - `multiprocessing`'s spawn start method also re-imports the parent's `__main__` in the child
      (as `__mp_main__`). For the `eta-rxncat` console script, or for pytest, that main module imports
      `eta_rxncat.cli` and its graph, before the worker runs a line.
  - **F5 (High).** What crosses the pipe on a failure, and what does the parent raise?
    - Today an arbitrary exception from geomeTRIC (a `LinAlgError`, a `ValueError` in IC construction)
      propagates out of `minimize` unclassified, and `_PreRelax.run` catches only
      `CoreDisplacementError`, `OptimizationFailedError`, `ScfConvergenceError` and
      `EngineRuntimeError` (`ts_ensemble.py:197-208`).
    - `failed(kind, detail_code)` needs a closed `kind` set: `retryable`
      (`GeomOptNotConvergedError`/`GeomOptStructureError`, which feed the ladder in
      `geometric_impl.py:259-263`), `geometric_other:<ExcName>`, and so on.
  - **F5.** When the parent's `engine.evaluate` raises (`ScfConvergenceError`, `EngineRuntimeError`,
    `EngineUnavailableError`), does the parent re-raise **the original exception object** after it
    tells the child to stop? Reconstructing it from `engine_error(code)` would lose its class, and the
    class is what the `except` chains dispatch on.
  - **F5.** What is a worker that dies? That covers pipe EOF with no `done`, a negative exit code,
    `MemoryError` in the child, or the kernel OOM-killer. None of these is a stall, and none is a
    template fault.
  - Is `PR_SET_PDEATHSIG` set from the thread that will outlive the child? The death signal fires when
    the *thread* that created the child exits, not the process. Is `getppid()` re-checked after
    `prctl`, to close the race where the parent dies before the call?
* **What-If Scenarios:**
  - The child is OOM-killed by a co-tenant job. The parent sees EOF, and if this maps to
    `pre_relax_failed:<something>` it is cached as a **completed** row (immutable, ADR-0002), so a
    host fault becomes a permanent template exclusion.
  - Under R10 (species), an unclassified worker death matches no allow-list entry, so it stops the
    node. That is correct, but only if it is recorded with a reason code rather than raised as a bare
    `RuntimeError`.
  - The parent gets `ScfConvergenceError` mid-optimisation, sends `engine_error`, and then waits on
    the child's acknowledgement. If the child is itself stuck in numpy, the parent waits forever:
    the watchdog must also run on the abort path.
* **Points for Improvement:**
  - **F4:**
    - Put the worker at a top-level module (e.g. `eta_rxncat/_geometric_worker.py`;
      `eta_rxncat/__init__.py` is one line).
    - Launch it with `subprocess.Popen([sys.executable, "-I", "-m", "eta_rxncat._geometric_worker"], pass_fds=…)`,
      or with a `multiprocessing` context whose main-module fixup is neutralised.
    - Make the isolation test assert on the **child's** `sys.modules` after launch from the real
      console script (not from a test-only entry), forbidding `eta_rxncat.engines*`, `torch`, `rdkit`,
      `fairchem`, `pyscf` and `cupy`.
  - **F5:** a closed failure table.

    | Event | Raised in the parent | Pre-relax reason | Species reason | Cached? |
    |---|---|---|---|---|
    | Retryable geomeTRIC error | — | next ladder step | — | — |
    | Ladder exhausted | `OptimizationFailedError` | (today's behaviour) | | |
    | Other geomeTRIC exception | typed `OptimizerWorkerError(kind)` | | | |
    | Worker died (EOF/exit) | `OptimizerWorkerDiedError` | — | — | **not cached** (host fault), and it stops like `graft_pre_relax_timeout` |
    | Inactivity | `OptimizerStallError` | (R5) | (R5) | (R5) |
    | Engine error in the parent | the original object | | | |

    Add a unit test per row with a fake child.
  - Run the watchdog on every parent wait, including after `engine_error` is sent. Then SIGKILL the
    child and re-raise the engine's exception.

### R4 Watchdog

* **Clarifying Questions:**
  - **F3.** Does the `poll(inactivity_budget_s)` timer start when the parent **sends** the result (the
    child's turn), and only then? If it starts at the child's last message, a long DFT gradient in the
    parent counts as child inactivity.
  - **F16 (Medium).** Is there a separate `startup_budget_s` for spawn → first `eval`? That span covers
    interpreter start, `import geometric, numpy` and the IC build (TRIC on a large graft can be seconds
    to tens of seconds), which is a different distribution from steady-state think time.
  - Which budget applies when the parent is at DFT, where think time is unchanged but the host is
    loaded by the parent's own threads?
* **What-If Scenarios:**
  - The budget is sized from PM2's request-to-request gaps at UMA (small), then reused for a DFT
    `reoptimize` level. If the timer covers the parent's engine time, every healthy DFT optimisation
    is killed as a "stall" and cached as a completed failure.
  - Conversely, the budget is sized at DFT. A real numpy stall then burns
    `20 × (DFT gradient time)` per member, which is HF-13's time loss again.
* **Points for Improvement:**
  - State normatively that the timer measures child think time only. Record `startup_budget_s` and
    `inactivity_budget_s` separately per row. Add a G6 unit test: a fake engine that sleeps
    `2 × inactivity_budget_s` in the parent must **not** trigger a stall.

### R5-R6 Cure adoption, records and keys

* **Clarifying Questions:**
  - **F2 (High).** R5 adds `optimizer_stall` to the species drop reasons, `graft_pre_relax_stall` to
    the fallback runner's stop reasons, and `pre_relax_failed:OptimizerStallError` to exclusion
    reasons. In v0.7.0's RunData v1 (slice 07, not yet built), are these fields typed as free `str`,
    a regex pattern, or a `Literal`?
    - v0.7.0 R12: "A **new enum value is a version bump**". The lenient reader validates the fields it
      keeps (`extra="ignore"` drops only unknown *keys*).
    - So if any of these is a `Literal` or closed pattern in the RunData v1 model, G12 ("the lenient
      v0.7.0 reader loads a v0.8.0 document") fails, and R16's "Existing enums gain no members" is
      false.
  - **F18 (Low).** v0.7.0 R6's cap counts `pre_relax_failed:PreRelaxTimeout` exclusions under the
    keyword `max_pre_relax_timeouts`. After the cure, does it count both strings? Old cached rows
    still replay `PreRelaxTimeout`.
* **What-If Scenarios:**
  - The v0.7.0 view (`candidateTable`) renders reason codes through a closed lookup table. A new code
    renders as blank or throws, and TJ's audit misses every stall.
* **Points for Improvement:**
  - **F2:** resolve reads RunData v1's model at the base and lists every field whose value set R5
    extends. Each is either a pattern-typed `str` with its pattern unchanged (then R16 holds), or
    v0.8.0 bumps to RunData v2 with a reader for both. Add a G12 test that loads a v0.8.0 document
    containing every new reason code through the v0.7.0 lenient reader.
  - **F18:** count both `PreRelaxTimeout` and `OptimizerStallError` exclusions toward the cap, with a
    test on a store holding one of each. Keep the keyword name, so v0.7.0 callers are unchanged.

### R7-R8 Scheduler order and gate level

* **Clarifying Questions:**
  - When `gate_level_id` is a refinement level, R8 "moves that level's tier-1 refinement into Phase A".
    Is it then skipped in Phase B, or run again as cache hits? Is the move written into
    `SchedulerRun.tasks` with `phase: "A"`? The golden `tasks` list (G3) needs one answer.
  - Untyped `PruningRule`s are reported `rule_not_executable`. That is a reason code in
    `PruningDecision.reason`, which is a free `str` (`selectivity_models.py:247`). Confirm it is not a
    new value of a closed RunData enum (F2).
* **What-If Scenarios:**
  - A pathway's tier-1 TS fails (`stopped:*`), so the typed rule's pathways are never "complete". Is
    the rule then skipped, recorded, or does it prune the other pathway? ADR-0046 says it is evaluated
    "once every priority-1 pathway has its TS ensemble".
* **Points for Improvement:**
  - Add a G3 golden case: a rule with one failed pathway, giving `PruningDecision` reason
    `pathway_incomplete:<p>` (or v0.6.0's existing code) and no pruning.

### R9 Engines in one process

* **Clarifying Questions:**
  - **F10 (Medium).** The release recipe names `torch.cuda.empty_cache()`. GPU4PySCF allocates through
    **CuPy's** memory pool, which `torch.cuda.empty_cache()` does not touch
    (`cupy.get_default_memory_pool().free_all_blocks()` and the pinned pool). Releasing a PySCF engine
    before a UMA level needs that call.
  - PM3 measures UMA → PySCF only. A plan whose gate level is a DFT refinement (R8), followed by a
    UMA level, or two refine levels on different engines, exercise PySCF → UMA. Is that measured, or
    refused at bind time?
  - Do the CUDA context of torch and that of CuPy both persist (a few hundred MB each) after release?
    The 6,979,321,856 B budget (ADR-0008, 6.5 GiB) must hold with both resident.
* **What-If Scenarios:**
  - The UMA level releases, but the fairchem predictor is still referenced by a cached `CountingEngine`
    wrapper (`_PreRelax.engine`, `ts_ensemble.py:166`) or a closure. `del` frees nothing, PySCF's
    estimator sees too little VRAM, and the engine falls back to CPU with an FD Hessian (F9), with no
    error.
* **Points for Improvement:**
  - Extend R9's release to the CuPy pools. Have PM3 measure both directions. Record `memory_reserved`
    and the `nvidia-smi` peak in `SchedulerRun.timings` for G9. Add a unit test that the scheduler
    holds no reference to a released engine (a `weakref` to the engine is dead after release).

### R10-R11 Species fallback and charge

* **Clarifying Questions:**
  - Are `energy_window`, `duplicate_after_push` and the mirror-partner reason
    (`species.py:552, 631, 568`) in the drop-reason enumeration of R10's test? They appear in
    `dropped` alongside real failures. If `EnsembleEmptyError` can carry them (e.g. all but one
    dropped as duplicates, then the last one `not_a_minimum`), is the fallback allowed?
* **What-If Scenarios:**
  - Every conformer but one is dropped `duplicate_after_push`, and the survivor is `not_a_minimum`.
    "Every dropped conformer's reason is in {not_a_minimum, optimization_failed}" is then false, the
    node stops, and a template fault is reported as a host fault.
* **Points for Improvement:**
  - Classify every member of the drop-reason set as one of {template fault, benign, host/engine
    fault}. Fall through when all non-benign reasons are template faults and at least one is present.
    The R10 enumeration test fixes this table.

### R12-R14 Energetic span

* **Clarifying Questions:**
  - **F8 (High).** R12 states "δE is the max over (Tᵢ, Iⱼ) of `Tᵢ − Iⱼ` when i ≥ j, else
    `Tᵢ − Iⱼ + ΔG_r`". That is a formula from memory, which §6 forbids ("DO NOT recall energetic-span
    formulas … from memory"). R12's TOF_sos also uses `δG′ᵢⱼ` without defining it.
    - In the published sum-over-states form, the condition on (i, j) for δG′ and its sign depend on
      the paper's indexing of Tᵢ relative to Iⱼ.
    - If δE and δG′ are transcribed from different statements, or with different index origins,
      TOF_sos and TOF_span disagree exactly in the TDTS-before-TDI case, and the DV-04-class sign
      error returns.
  - Is ΔG_r the paper's sign (negative = exergonic, as R13's `ΔG_r ≥ 0 → not_exergonic` implies)?
* **What-If Scenarios:**
  - All transcribed examples have the TDTS after the TDI. The ΔG_r branch is then never exercised by
    G7, and a sign error in δG′ ships.
* **Points for Improvement:**
  - In R12, replace the written δE rule with "δE, δG′ᵢⱼ and the index convention as printed in PM6's
    source (page and equation cited)".
  - Add an identity test that fails on a convention mismatch. On a constructed cycle where
    **TDTS precedes TDI** and one term dominates, `ln TOF_sos → ln TOF_span` within 1e-6 (relative).
  - Require PM6 to select at least one worked example with the TDTS before the TDI, or construct one
    and mark it "constructed, not transcribed".
  - **F22 (Low):** compute the numerator as `expm1(−ΔG_r/RT)` and the whole TOF_sos in log space
    (`log TOF = log(k_BT/h) + log(expm1(x)) − logsumexp(…)`). This is finite for |ΔG_r| from 1e-6 to
    100 kcal/mol, which a test covers.

### R13 Cycle mass balance

* **Clarifying Questions:**
  - **F14 (Medium).** Is a state's G defined as `G(node) + Σ countₖ·G(free speciesₖ)`, at the energy
    level? Each G includes its own `standard_state_correction_hartree` (`thermo_models.py:86`), so a
    bimolecular step's 1 M/1 atm term enters once per free species. That should be stated, not left
    to be inferred.
  - For a TS node, is G the pathway's Boltzmann-summed `G_pathway_hartree` or the lowest member's?
    For an intermediate, is it the species ensemble G or the lowest conformer's?
* **What-If Scenarios:**
  - States are summed without the free species. Composition passes (it is checked separately), but
    G_rel is off by whole molecules, and δE is meaningless while every check is green.
* **Points for Improvement:**
  - Write the G_state formula into §5 Contracts. Add a G8 oracle case with one free substrate and one
    free product whose G values are distinct primes, so a missing term changes δE.

### R15 Refinement levels

* **Clarifying Questions:**
  - **F9 (High).** For G9, is `ts_refine` applied to every ensemble member or to `only_lowest_bool`?
    Each member costs a P-RFO with a DFT Hessian seed, refreshes every 5 steps, and a DFT frequency.
    PM4 measures one TS. Q-B3 C's text names "TS1a_n", a TS. I recommend that resolve set
    `only_lowest_bool: true` for G9 and say so in the plan; the full ensemble would need its own PM4
    projection.
  - Are DFT gates "as UMA does" (with windows, ADR-0047) or are windows reported (G9)? These two
    statements contradict each other.
  - The fallback for the GPU analytic Hessian is FD on the CPU, or FD on the GPU when the class is not
    listed. Does a fallback mid-P-RFO (an OOM on a refresh) change `hessian_method` within one TS
    search, and is that recorded per refresh?
* **What-If Scenarios:**
  - The GPU analytic M06-2X Hessian at `cartesian_basis=True` has never been validated (the class
    table has no basis dimension). P-RFO follows a wrong mode, converges to a second-order saddle,
    and the identity gates catch it, but only after hours.
  - P-RFO at DFT seeded from the UMA TS fails (`mode_lost`). R15 says it is "recorded per node and
    never silently replaced". Does the node's `GraphNodeResult.status` become `failed`, and does G9
    then fail the release? It should.
* **Points for Improvement:**
  - Bound G9 with `only_lowest_bool: true`. Add PM4 step 6 (F9: analytic vs FD at
    `cartesian_basis=True`). Make the window "reported" everywhere for DFT in v0.8.0, consistent with
    G9 and TJ's "bounds set at Phase 3", and say so in R15. Record `hessian_method` per Hessian call in
    the `ts_opt` payload.

### R16-R19 RunData additions, network view, audit floor, CSP

* **Clarifying Questions:**
  - **F2** (above) is the main R16 issue. The draft's own reading ("New enums inside **new** keys are
    additive") is sound for the new sections. That holds because the v0.7.0 lenient reader ignores
    unknown keys, but it does not cover the R5 values that land in **existing** keys.
  - **F15 (Medium).** PM5 finds CSP needs by grep. Cytoscape.js draws on canvas but also creates DOM
    containers and sets styles. Styles set through CSSOM (`el.style.x =`) are allowed, but
    `setAttribute('style', …)` or injected `<style>` elements need `style-src 'unsafe-inline'`, and no
    grep finds that reliably. How is a CSP violation observed?
  - **F15.** R17 says "the R14 sink scan extends to it". Does that mean `networkView` in
    `eta-view.js`, or the vendored `cytoscape.min.js` too? Minified libraries commonly contain
    `innerHTML` and `Function("return this")` idioms, so the vendor file would fail the scan as
    written.
* **What-If Scenarios:**
  - The view works in a dev page without the CSP, but in the bundle the browser blocks an inline style
    and the graph renders at 0×0. The JS smoke "passes" because the element exists.
  - A node label carries a hostile string from a graph id. The view uses Cytoscape's `label` style
    (canvas text, inert), but a tooltip or extension path uses HTML.
* **Points for Improvement:**
  - Make M12 register a `securitypolicyviolation` listener and assert zero violations, in Chrome and
    Firefox, on stubs and on the real bundle. Assert that the rendered canvas has a non-zero bounding
    box and that the node count equals `network.nodes`.
  - Scope the sink scan explicitly: it is **forbidding** for eta's own JS, and for the vendor file it
    is **recorded and reviewed**, with the matches listed in `SOURCES.md` next to the runtime
    zero-violation evidence (as 3Dmol's download URLs were handled in v0.7.0 R20).
  - Ban Cytoscape extensions (none vendored) and HTML labels in §6, as the draft does, and test that
    no element `data` key is rendered as HTML.

### R20-R21 Graph and ledger caps

* **Clarifying Questions:**
  - **F19 (Low).** The measured `impact --nodes eta_rxncat_optimize` includes `eta_rxncat_enumerator`
    and does not include `eta_rxncat_conformers`. The draft's "Measured context" lists conformers, and
    its "Untouched" list includes the enumerator. Which is right at the base?
  - Does the scheduler need an `enumerator` edge for `plan_from_candidate`? `EnumeratedCandidate` is
    in core, but `enumerated_pathway_inputs` is in `orchestrator/ts_fallback.py` (v0.7.0), which node
    owns that?
* **What-If Scenarios:**
  - The optimize change (worker) flags the enumerator dirty, slice 01 has not budgeted its
    description, and `apply-review` rejects it at 2000 characters mid-slice.
* **Points for Improvement:**
  - Resolve re-runs `impact` at the base and lists the enumerator as touched for audit purposes. Add
    ADR-0053 to `lore_refs`: R3 changes its temp-cwd/chdir-lock clause (the lock "stays as defence",
    and that is an amendment).

### R22-R23 Run lock and store carry-forward

* **Clarifying Questions:**
  - **F7 (High).** SQLite on Unix uses POSIX advisory (`fcntl`) locks, and POSIX semantics release
    **all** of a process's fcntl locks on a file when **any** fd on that file is closed. SQLite's
    documentation warns against opening the database file with a separate fd for exactly this reason.
    The R22 lock fd is such an fd.
    - If it is closed (lock release, a GC'd file object, an exception path) while that process's
      `ArtifactStore` connection is mid-transaction, SQLite's locks vanish silently and a concurrent
      reader or writer can corrupt the WAL or the database.
    - `flock` itself does not conflict with the fcntl locks on Linux local filesystems, but the close
      does the damage.
  - Is "independent on macOS" verified? PM7 runs on Linux only. On NFS, Linux emulates `flock` with
    fcntl byte-range locks, which **do** interact with SQLite's.
  - Is the lock fd `O_CLOEXEC`? The xtb subprocess engine or the geomeTRIC worker must not inherit it,
    or a hung child keeps the store locked after the parent dies. Python's `os.open` is
    non-inheritable by default, but this should be asserted.
* **What-If Scenarios:**
  - `run_plan` finishes, and `_runlock.release()` closes the lock fd **before**
    `ArtifactStore.close()`. A concurrent `review-bundle` export in another process (allowed under
    ADR-0015) acquires a lock the first process still believes it holds.
* **Points for Improvement:**
  - Prefer the sidecar `<store>.lock` file (an ADR-0002 amendment), which has none of these
    close-semantics hazards. If the in-file `flock` is kept:
    - acquire before `ArtifactStore` opens and release after it closes, with the fd held by the
      scheduler, never by a temporary object;
    - PM7 adds a trial that closes the lock fd with a write transaction open in the same process while
      another process writes, and runs `PRAGMA integrity_check` afterwards;
    - refuse a store on a network filesystem (`os.statvfs`/`/proc/mounts` check), or state it as a
      limit.

### R24 Determinism and the record

* **Clarifying Questions:**
  - **F6 (High).** G4 says "`SchedulerRun` byte-equal (timings excluded) to an uninterrupted run".
    - In the resumed run, the tasks completed before the kill are `status: "cached"` with
      `engine_calls: 0, rows_created: 0`. In the uninterrupted run they are `"computed"` with non-zero
      counts.
    - `run_summary` (R16) then differs too. Byte-equality is false by construction.
* **What-If Scenarios:**
  - The builder makes G4 pass by collapsing `cached` into `computed`. That loses G3's
    "rerun all hits" evidence, which reads the same fields.
* **Points for Improvement:**
  - Define a `result_projection(SchedulerRun)` in §5: `nodes`, `selectivity`, `pruning`, `cycles`,
    and per task `(task_id, phase, node_id, template_id, level_id, stage_kind, status ∈ {done, pruned,
    failed, stopped, skipped_upstream}, reason_code, stage_keys)`, where `done` covers computed and
    cached. G4 and G10 compare the projection byte for byte. G3 and G5 compare the raw counts.
  - **F21 (Low):** move `kill_after_engine_calls` off the public `run_plan` signature into a private
    test seam (an engine-factory hook used by the harness), so the v1.0-frozen API carries no test
    flag.
  - **F23 (Low):** state that engines are constructed lazily, at the first cache miss of their level
    group, so an all-hit rerun (G3, and G9's "all-hit rerun") loads no model and touches no GPU. Test
    it with a fake engine whose constructor counts.

### Heavy-run rule

* **Clarifying Questions:**
  - **F20 (Low).** PM2 names `stress-ng --cpu $(nproc) --nice 10`, and `stress-ng` is not installed
    on this host. Is the load generator the lead's niced pytest, or a stdlib busy-loop script, and is
    it pinned?
* **What-If Scenarios:**
  - A builder installs `stress-ng` with `sudo apt` mid-slice. That is a host change nobody approved.
* **Points for Improvement:**
  - Name a stdlib load generator under `$TMPDIR/pm2/load.py`
    (`nice -n 10 python -c 'while True: pass'` × `nproc`), killed by PID at the end, with its PIDs in
    the proof.

### Starter discrepancies (DV rows)

* **Clarifying Questions:**
  - DV-04: is the starter's row backed by a test case that reproduces the starter's TOF = 0 on an
    exergonic cycle, and eta's positive value, on the same input?
* **What-If Scenarios:**
  - None beyond F8, which covers the sign conventions.
* **Points for Improvement:**
  - Tie DV-04 and DV-05 to the F8 test cycle (TDTS before TDI, large |ΔG_r|), so one constructed case
    pins all three conventions.

## §6 Negative Constraints Analysis

* **Clarifying Questions:**
  - "DO NOT call an engine in the geomeTRIC child, import torch/rdkit/fairchem/eta engines there" is
    unachievable with the current package layout (F4). Should it name the module location and the
    launch method?
  - "DO NOT keep a wall-time budget on geomeTRIC". The outer `timeout 3600`/`5400` is a wall budget on
    the *command*. Confirm that it is out of this rule's scope.
* **What-If Scenarios:**
  - A builder satisfies "no orphan worker" with `atexit` alone, which does not run on SIGKILL. The G4
    `ps` check catches it only if it runs after **every** k.
* **Points for Improvement:**
  - Add: "DO NOT cache a worker-death outcome as a completed row" (F5).
  - Add: "DO NOT close the lock fd while a store connection is open" (F7), or adopt the sidecar.

## §7 Risks & Mitigation Analysis

* **Clarifying Questions:**
  - "Watchdog kills a healthy slow run under load: PM2 ≥ 20× margin". That holds only if the gap is
    child think time (F3). Is the risk restated on that measure?
* **What-If Scenarios:**
  - The risk table does not cover these, which F5, F7 and F9 cover:
    - the worker dying from the OOM-killer;
    - lock-fd close semantics;
    - the GPU analytic Hessian being untrusted at `cartesian_basis=True`.
* **Points for Improvement:**
  - Add three rows: worker death (F5 table, not cached), SQLite fd-close (F7 sidecar or ordering
    test), and the analytic Hessian at Cartesian d (F9 PM4 step 6).

## §8 Success Metrics Analysis

* **Clarifying Questions:**
  - G4's "for every engine-call index k on the toy graph": how large is the toy graph's k range, and
    is the subprocess harness's total runtime bounded for CI?
  - G6's "native busy call (`ctypes` libc `pause`)": `pause()` blocks rather than spins. Is a
    CPU-spinning native call (`ctypes` into a C loop, or numpy `eigh` on a huge matrix) also tested?
    That is the HF-13 shape: 1700 % CPU in numpy.
* **What-If Scenarios:**
  - G11 runs N commands on one store. After the first, each is a cache hit, so "0 command timeouts"
    is trivially true (F12).
* **Points for Improvement:**
  - **F12 (Medium):** G11 gets a fresh store per command, or `ArtifactStore.invalidate` on the stall
    keys between commands, stated. R5 says whether a stall row is cached at all:
    - if PM2 shows that a replayed stall is not deterministic (the evidence suggests CUDA noise),
      caching a stall as `COMPLETED` freezes a noise event into an immutable row;
    - in that case, prefer *not caching* stall rows (the node or member is retried on the next run),
      which also removes "Retrying cached stall rows" from the stated limits.
  - Add to G6 a spinning native-call test.
  - Add the F6 projection to G4/G10, the F8 TDTS-before-TDI identity to G7, and the F14
    free-species oracle to G8.

---

**Next:** run `/hyper-resolve` to triage these vulnerabilities into the v0.8.0 mission, after the v0.7.0
push and v0.7.1, as the lead scheduled.
