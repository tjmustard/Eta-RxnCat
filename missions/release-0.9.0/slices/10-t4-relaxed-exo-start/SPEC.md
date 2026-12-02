---
id: OPR.0.9.0.10
slice: 10-t4-relaxed-exo-start
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-02 against scaffold (hyper_scope slice create)"
created: "2026-12-02"
intent: "Make the five-tier harness run Tier 4's pruned plan with TS1b_x starting from the exo graft relaxed on that run's engine by t4.grafted_exo_start, exactly as v0.8.0 did, never the pure graft from the committed yaml, with the Tier 4 rows unchanged and strict."
depends_on: [OPR.0.9.0.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: null
parent: null
hacf_touches: [tests/e2e/five_tier.py, "tests/unit/**", tests/e2e/data/e2e9/SOURCES.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Tier 4's pruned run starts TS1b_x from the engine-relaxed exo graft, as v0.8.0 did

## Intent

The five-tier harness runs Tier 4's pruned plan with TS1b_x starting from the exo graft **relaxed on
that run's engine** by `t4.grafted_exo_start` (core `[1, 2, 3, 5]`, `maxiter` 200), exactly as the
v0.8.0 run that produced TJ's promoted fixture did. The harness never feeds the pure graft from the
committed plan yaml straight into a run. The row `t4.ts_topology_records_allowed_forming` stays
strict (mission R33, T18; lead rulings, 12-02).

Context the builder needs:
- **The defect (slice 06's t4-gfn2 run, 12-02):**
  - Row `t4.ts_topology_records_allowed_forming` (R19 T4, `obs_ts_topology`,
    `tests/e2e/five_tier.py:1205`) failed on GFN2. Every audited TS node matches
    (allowed == forming == `[[1,2],[3,5]]`). The `False` comes from TS1b_x in the pruned run: status
    `failed`, `all_templates_failed`, and its one attempt fell through on
    `seed:ts_search_failed:no_reaction_mode` at wall 0.0 s, so it has no `ts_sample` audits.
  - TJ's promoted v0.8.0 fixture `tests/fixtures/v0.8.0/t4_pruned.xtb` has TS1b_x `computed`.
  - Evidence: `<home>/.cache/eta-rxncat-tmp/exec090-06/` (outside the repo; read-only).
- **The cause (builder's root cause, 12-02):**
  - `no_reaction_mode` is raised in `optimize/prfo.py:_choose_mode` when no Hessian mode at the
    **start** geometry overlaps the forming-bond stretch above `min_initial_overlap`. It is a
    property of the start.
  - `five_tier.committed_plan_paths("t4", …)["pruned"]` points at
    `tests/e2e/data/e2e8/t4_mapped_selectivity_pruned.<engine>.plan.yaml`, and `tier_commands`
    loads it as-is. That file holds the **pure graft** for TS1b_x. `tests/e2e/data/e2e8/SOURCES.md`
    says so: it "is not the start the harness runs: `grafted_exo_start` relaxes this graft on the
    engine first".
  - v0.8.0 did that relaxation (`tests/e2e/test_v080_tier4.py` `test_exo_start`, then
    `test_t4_pruned` builds the plan with `plans.harness_to_plan(..., starts={"endo": …, "exo":
    relaxed})`). `five_tier.py` never calls `grafted_exo_start`.
  - Diffing the v0.8.0 fixture plan against v0.9.0's candidate plan: TS1b_x's coordinates differ in
    every atom, the cyclobutene (atoms 15–20) by up to ~1 Å.
  - No v0.9.0 product commit touches the seed path. Slice 08's window is applied only after
    optimisation (`thermo/ts.py` `validate_transition_state`), so it cannot cause a seed-time
    `no_reaction_mode`.
  - The builder's both-ways engine check (overlap at the pure graft vs at the relaxed graft) is
    running at compile time. Its result goes into this slice's proof as context if it lands; this
    slice does not depend on it (see Confidence).
- **Which plans carry TS1b_x (checked at `9aebfb2`):** only the two pruned plans
  (`t4_mapped_selectivity_pruned.{gfn2,uma}.plan.yaml`: TS1b_n, TS1b_x). The unmapped plans carry
  TS1a_n and TS1a_x, which start from committed XYZ files and are unchanged. So the fix applies to
  the pruned command on **both engines**, and the unmapped command is unchanged.
- **The fix (harness-only, `tests/e2e/five_tier.py`):**
  - **Reuse, never reimplement:**
    - The relaxed start comes from calling `t4.grafted_exo_start(fixture, recipe)` with
      `fixture = fixtures.t4("t4_mapped_selectivity_pruned.yaml")` and
      `recipe = e2e_env.recipe_for(plans.ENGINE_NAMES[engine])` (`gfn2` → `xtb`, `uma` → `uma`).
    - The pruned plan is built as v0.8.0's `test_t4_pruned` built it: `plans.harness_to_plan(
      plans.MAPPED_YAML, engine, starts={"endo": fixture.pathway("endo").start_state(
      plans.ENGINE_NAMES[engine]), "exo": <relaxed>}, conformer_options={"P1b_x":
      plans.P1B_OPTIONS})`.
    - Do not write a second graft or relax routine. Do not change `t4.py`, `plans.py` or any e2e8
      plan yaml.
  - **When and where it runs:**
    - Once per Tier 4 × engine run, before the pruned command, on that run's engine.
    - Inside its own fresh `scratch_cwd(f"t4.{engine}.exo_start")`: geomeTRIC writes `HT.v_*` files
      into the cwd.
    - The unmapped command still runs first, as today.
  - **The seam for offline tests:** the function that makes the relaxed start is injectable (a
    keyword argument or a module attribute the test replaces). Its default **is**
    `t4.grafted_exo_start` itself.
  - **Evidence file:** the harness writes `<tier dir>/exo_start.json` with:
    - the relaxed state;
    - `grafted_exo_start`'s summary dict as returned (map, alignment RMSD, close contacts, forming-core
      RMSDs to Liu, `pre_relax` `n_steps` / `n_engine_calls` / `final_energy_hartree`);
    - the relaxation's wall in seconds.

    `walls.json` keeps its shape.
  - The pruned command's `runs/pruned/plan.json` (already written by `write_run`) then carries the
    relaxed TS1b_x start, so the run's own records show what was run.
  - **The table and docs:**
    - `TierCase.plan_paths` for Tier 4 still names the committed e2e8 files (by reference, R18).
    - The module docstring and `render_table`'s Tier 4 text say that the pruned command's TS1b_x
      start is the committed graft relaxed on the engine at run time (R33).
    - `tests/e2e/data/e2e9/SOURCES.md`'s Tier 4 row says the same, citing
      `../e2e8/SOURCES.md`.
- **The row stays strict (lead ruling):** `obs_ts_topology` and `obs_t4_ts_status` are unchanged. A
  TS node that fails for any reason still makes `t4.ts_topology_records_allowed_forming` False. Do
  not restrict it to computed nodes.
- **Tier 5 is out of scope (lead ruling; evidence at compile):**
  - GFN2's `TS_proline_O` failed with the same seed reason (both templates,
    `seed:ts_search_failed:no_reaction_mode`, 0.0 s).
  - Tier 5 starts are the committed SI structures (`tests/e2e/data/e2e9/xyz/`, R30). No earlier
    version relaxed them before the TS search, so no relaxation step is missing from the harness.
  - T16 already records that UMA P-RFO from O-Anti-10 stops with `no_reaction_mode`. The DFT
    diagnostic found that structure's only imaginary mode is not the C–O formation (overlap 0.33).
    That is a data/physics finding.
  - So `TS_proline_O` stays a D1 report row (T16). If the builder's overlap measurement shows a harness
    start problem instead, the lead amends this slice; the builder does not widen it.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:**
    - `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a lead
      ruling.
    - Proofs use the `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    - Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** none in this slice (all tests are offline, with a fake relax and a fake
    engine). Slice 06 owns the t4-gfn2 and t4-uma reruns.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; doc claims derived from records;
    contracts exactly as mission §5 Contracts names them.
  - **SR-5 Process:**
    - Environment and scripts:
      - `TMPDIR` on disk (the lead's brief names it; never /tmp).
      - Run every framework script with `python3`.
      - **Never a bare `uv sync` on the main checkout.** The only allowed form is
        `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`.
    - Ledger and checks:
      - Task 1: `python3 .agents/scripts/hyper_codegraph.py index` (prints `index: ok`).
      - After the commit, run `hypergraph_updater.py --from-diff <start> --apply` **once**
        (re-index first; a rerun needs `git restore spec/compiled/architecture.yml` and a disclosure).
      - Never edit `architecture.yml` by hand.
      - The ruff format oracle is only `uv run ruff format --check . --extend-exclude spec/archive
        --extend-exclude spec/process`.
    - Edits and staging:
      - Edits via Write/Edit only.
      - Plain literal `rm -f`; never `rm -rf` on a computed path.
      - Stage named files only.
      - No push, tag or promote.
      - Never touch older missions or `PRDs/`.
      - No new dependency.
    - Commit:
      - Commit under this machine's git identity, ending with exactly these two lines (version from
        `.agents/hacf-manifest.json` at commit time):
        - `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>`
        - `Agentic-Framework: HACF v<version> (OpenRig)`
      - No co-author trailer; never `--no-verify`.
      - Ledger description cap 2000 chars (compress above 1700, counts in the proof).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    `tests/unit/test_references.py` green. The docstring and SOURCES text cite Liu et al. 2013,
    DOI 10.1021/ja408437u, for the structures.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a
    black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.**
- The cause is read from the code at `9aebfb2`:
  - `five_tier.py` has no `grafted_exo_start` call, and `tier_commands` loads the yaml as-is;
  - e2e8's `SOURCES.md` states that the yaml start is the pure graft and is not the start to run;
  - v0.8.0's `test_t4_pruned` built its plan from the relaxed state.
- Only the pruned plans carry TS1b_x (grep of the four e2e8 Tier 4 yamls).
- The fix reuses two existing functions (`grafted_exo_start`, `harness_to_plan`) with the arguments
  v0.8.0 used, so there is nothing new to get wrong.

Residual:
- The builder's both-ways engine check had not landed at compile. If the relaxed start also gives
  `no_reaction_mode` on GFN2, the harness fix is still right (it restores v0.8.0's input), but
  slice 06's rerun will show a second cause, and that goes to the lead.
- The relaxation adds engine time (minutes at most) before the pruned command. Slice 06 records it
  from `exo_start.json`.

## Mini-requirements

1. **The pruned command starts TS1b_x from the relaxed state.** With a fake relax function that
   returns a known state (coordinates different from the pure graft, same symbols), for each engine
   in `ENGINES`:
   - the Tier 4 pruned plan's TS1b_x template state equals the fake's state (coordinates and
     `active_atom_indices`);
   - the fake was called exactly once per engine, with the `t4_mapped_selectivity_pruned.yaml`
     fixture and `recipe_for(ENGINE_NAMES[engine])`.
2. **The pure graft is never fed straight in.** For each engine:
   - the pruned plan's TS1b_x coordinates differ from `plans.pure_graft_start()`'s;
   - no Tier 4 command's plan equals the committed pruned yaml as loaded.
   - The default relax function is `t4.grafted_exo_start` (an identity check, `is`).
3. **Everything else is the committed plan.** Built with the pure graft as the "relaxed" state, the
   harness's pruned plan equals `load_run_plan` of the committed pruned yaml (model equality), for
   both engines. So TS1b_x's start is the only difference. The unmapped command's plan still equals
   its committed yaml.
4. **The run path uses it.** `run_tier("t4", engine)` with `commands` unset:
   - runs the relax inside `scratch_cwd("t4.<engine>.exo_start")`, before the pruned command;
   - writes `exo_start.json` (state, summary, wall in seconds);
   - writes `runs/pruned/plan.json` carrying the relaxed TS1b_x start.

   Test it with a fake relax and `run_plan` replaced by a recorder (no engine runs). With `commands`
   given, `run_tier` does not relax (slice 05's offline proofs are unchanged).
5. **The rows are unchanged.** `obs_ts_topology` and `obs_t4_ts_status` are byte-identical to
   `9aebfb2` (`git diff` on those functions is empty). Their existing unit tests keep their verdicts.
   One new test shows a record with a failed TS1b_x that has no audits still gives
   `t4.ts_topology_records_allowed_forming` FAIL.
6. **The existing suites pass:** `tests/unit/test_five_tier_harness.py` (every existing row keeps its
   verdict), the e2e8 plan checker `tests/e2e/test_plans_e2e8.py` (offline), and slice 01's
   plan-digest pins, with command and exit code in the proof.

## 3. Implementation Plan (Task List)

- [x] Index; confirm the cause at the start sha (grep, the e2e8 `SOURCES.md` line).
- [x] Pruned-plan construction from the relaxed start with the injectable relax; unit tests
  (requirements 1–3).
- [x] `run_tier` Tier 4 path: scratch cwd, `exo_start.json`, order; unit test (requirement 4).
- [x] Docstring, `render_table` text, e2e9 `SOURCES.md` Tier 4 row.
- [x] Strict-row test; existing suites; required checks; commit; updater once (requirements 5, 6).

## 4. The Negative Space (Constraints)

- **DO NOT** reimplement the graft or the relaxation, or change `tests/e2e/t4.py`,
  `tests/e2e/plans.py` or any `tests/e2e/data/e2e8/` file.
- **DO NOT** commit a relaxed start to any plan yaml. The start is engine output, made at run time.
- **DO NOT** change `obs_ts_topology`, `obs_t4_ts_status` or any Tier 4 row, bound or scope.
- **DO NOT** change any product code under `src/`, any Tier 1–3 or Tier 5 plan, or slice 06's files.
- **DO NOT** add a relaxation to Tier 5 or any other tier.
- **DO NOT** run any engine. Slice 06 reruns t4-gfn2 and t4-uma.

## Proof contract

- [ ] TS1b_x start equals the fake relaxed state, one call per engine, right fixture and recipe
  (requirement 1).
- [ ] The pure graft never reaches a plan; the default is `grafted_exo_start` (requirement 2).
- [ ] Pruned plan with the pure graft equals the committed yaml; unmapped unchanged (requirement 3).
- [ ] `run_tier` Tier 4 path: scratch cwd, `exo_start.json`, `plan.json`, order (requirement 4).
- [ ] Rows unchanged and a failed TS1b_x still fails the topology row (requirement 5).
- [ ] Existing suites, with command and exit (requirement 6).

## Source material

- Mission §5: R33, T18, R18 (Tier 4 by reference), R19 T4, T16 (Tier 5 report rows).
- Slice 06's t4-gfn2 triage and root cause (builder rows, 12-02).
- Code: `tests/e2e/five_tier.py`, `tests/e2e/t4.py` (`grafted_exo_start`, `exo_graft`),
  `tests/e2e/plans.py` (`harness_to_plan`, `tier4_mapped_plan`, `pure_graft_start`, `ENGINE_NAMES`,
  `P1B_OPTIONS`), `tests/e2e/test_v080_tier4.py` (`test_exo_start`, `test_t4_pruned`),
  `tests/e2e/e2e_env.py` (`recipe_for`), `tests/e2e/data/e2e8/SOURCES.md`,
  `tests/e2e/data/e2e9/SOURCES.md`, `optimize/prfo.py` (`_choose_mode`).
- Structures: Liu, Paton, Kim, Liang, Houk, *J. Am. Chem. Soc.* 2013, 135, 15642,
  DOI 10.1021/ja408437u.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.5 (the harness this slice amends).
- **Build order (lead):** build after slice 09's commit. Both edit `tests/e2e/five_tier.py` and
  `tests/unit/test_five_tier_harness.py`, so building them in order avoids a conflict; there is no
  logical dependency. Then both are audited, then slice 06 reruns t4-gfn2 and t4-uma.
