---
id: OPR.0.8.0.7
slice: 07-plan-binder
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Bind and load a RunPlan before any engine call with a closed refusal set, build plans from v0.7.0 candidates, and convert the v0.6.0 Tier 4 harness YAMLs to plans whose bound specs and first-stage keys match the harness byte for byte."
depends_on: [OPR.0.8.0.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/run_plan.py, "tests/unit/orchestrator/test_run_plan*.py", tests/e2e/plans.py, "tests/e2e/test_plans*.py", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Plan binder, plan loader and v0.6.0 key parity

## Intent

Add `bind_plan`, `load_run_plan` and `plan_from_candidate` in `orchestrator/run_plan.py`, which
validate a `RunPlan` before any engine call and refuse from a closed code set, plus a tested
converter from the v0.6.0 Tier 4 harness YAMLs to graph + plan whose bound specs reproduce the
harness's `SpeciesSpec`/`TSSpec` and stage keys byte for byte, offline (mission R1, R11, R26, R38,
R41; G2; US-003).

Context the builder needs:
- **Contracts** are slice 02's (`eta_rxncat.core` run-plan models; mission §5 "Contracts").
  `BoundPlan` is this slice's frozen dataclass (not a core model): per node the resolved
  `SpeciesSpec` (`orchestrator/species.py:101`) or TS inputs (`TSSpec`, `orchestrator/ts.py:59`;
  `PathwayInputs`, `orchestrator/selectivity.py:269`), per level the resolved `StageConfig` with
  `kind` set by stage, tiers by node priority, and the cycle specs. Choose its fields to be exactly
  what slices 08–09 need to run; document each.
- **Closed refusal set** (mission §5, `PlanBindingError(code)`): `unbound_node:<id>`,
  `unknown_level:<id>`, `binding_atom_order_mismatch:<node>:<template>:<i>`,
  `charged_run_not_supported_v080:<node>` (R11: any template component charge ≠ 0 or multiplicity
  ≠ 1), `cycle_not_alternating:<cycle>`, `cycle_unknown_node:<cycle>:<node>`,
  `composition_mismatch:<cycle>:<state>`, `ts_binding_missing_rank1:<node>`,
  `reactant_priority_after_ts:<ts>:<species>` (R38: a reactant node with higher priority than its
  TS), and from replan 1 (R52) `duplicate_level:<id>`, `duplicate_cycle:<id>`,
  `duplicate_binding:<node>` (two `TSBinding`s for one node, or two `SpeciesBinding`s for one
  `(node, template, component)`). The codes match RunData `Code` (`:` separators, never `/`).
  Binding is pure (no engine, no store).
- **Where each code is raised (R51).** Slice 02's validated `RunPlan` already refuses five of these
  defects as a pydantic `ValidationError`, so `bind_plan(RunPlan)` can never see them:
  - `load_run_plan` raises these five as `PlanBindingError(code)` from the **raw mapping**, after
    `graph_path`/`seed_xyz` are resolved and embedded and before `RunPlan.model_validate`, in this
    order, first failure wins: `unknown_level:<id>` (an `opt_level_ids`, `refine_levels[*].level_id`,
    `gate_level_id` or `energy_level_id` value not in `levels[*].id`); `unbound_node:<id>` (graph
    node order: a TS node with no `TSBinding`, or a non-TS node whose lowest-rank template has an
    unbound component, as slice 02 reads §5); `ts_binding_missing_rank1:<node>` (the first bound
    template is not the node's lowest-rank template, or none is bound); then per cycle in list order
    `cycle_not_alternating:<cycle>` (fewer than 2 states, or not I, T, … ending on T) and
    `cycle_unknown_node:<cycle>:<node>` (a state, free-species or overall node not in the graph).
    Parse the embedded graph with `ReactionGraph.model_validate` first (a bad graph is a
    `ValidationError`). A raw field of the wrong shape is skipped by the code check and left to
    `model_validate`. The checks must agree with slice 02's validators: for each of the five
    defects, `RunPlan.model_validate` on the same mapping raises `ValidationError`.
  - `bind_plan(RunPlan)` raises the other seven: the three duplicates first (R52), then
    `binding_atom_order_mismatch`, `charged_run_not_supported_v080`, `composition_mismatch`,
    `reactant_priority_after_ts`.
  - Any other plan defect (a wrong type, an unknown template, a binding to a missing node, a
    rank-order break) stays slice 02's `ValidationError` from `load_run_plan`; it is not a code.
    Do not add codes beyond the twelve, and do not change slice 02's models.
  - **One test per code**, through the entry point that raises it: the five via `load_run_plan` on a
    plan file in `tmp_path`, the seven via `bind_plan` on a validated `RunPlan`. No
    `model_construct` to reach a code.
- **Atom order (SpeciesBinding):** `AddHs(smiles)` element order equals the graph component's
  `symbols`, and the perceived bond graph at the declared charge equals the component's
  (RDKit, as eta's conformers module already uses it; find the existing helper rather than writing
  a new perception).
- **Loader:** `load_run_plan(path)` reads YAML or JSON; `graph_path` and every `seed_xyz` are
  resolved relative to the plan file and **embedded** (`RunPlan.graph`,
  `SpeciesBinding.seed_geometries`); no path survives into the model or any record (R1, R26).
- **`plan_from_candidate(candidate, enumeration_plan, base_plan)`** reuses
  `enumerated_pathway_inputs` (`orchestrator/ts_fallback.py:204`) for forming bonds, core and
  expected face; it does not change the `EnumerationPlan` contract (`+` in ids stays deferred).
- **Harness converter (R26)** `tests/e2e/plans.py`: `harness_to_plan(fixture_path, engine, *,
  starts=None, conformer_options=None) -> RunPlan` (signature per mission R58, replan 6) for
  the v0.6.0 Tier 4 YAMLs `tests/e2e/data/e2e5/t4_endo_exo_unmapped.yaml` and
  `t4_mapped_selectivity_pruned.yaml` (`schema: 1`, `fixture:`, `species:` with `seed_xyz` and
  `conformer_options`, `pathways:` with `start_xyz`, `forming_bonds`, `active_atom_indices`; the
  pruned one adds `pruning_rule:` at :64). Read how the harness builds its specs today:
  `tests/e2e/t4.py` (`run_pair` :142, `mapped_graph` :579, `run_mapped_pair` :613, `_template`
  :575) and the fixture loader it imports (`tests/e2e/fixtures.py`). The converter builds the graph
  (TS templates from `start_xyz` as `TemplateGeometry`; the pruned fixture's typed
  `PathwayPruningRule`) and the plan (GFN2 and UMA levels as in `tests/e2e/e2e_env.py`).
- **Replan 6 (mission R58): the inputs the YAML does not hold are caller arguments, never
  converter constants.**
  - `engine` (`"gfn2"` or `"uma"`) picks the level definitions.
  - `starts: Mapping[str, MolecularState] | None` holds a TS start per pathway label, for a pathway
    whose YAML entry has no `start_xyz`. A pathway with neither a `start_xyz` nor a supplied start
    raises `ValueError` naming it. For the pruned fixture:
    - The endo start is per engine. The parity test loads it with the harness's own
      `start_from_fixture` (`tests/fixtures/v0.4.0/m1_relaxed.{xtb|uma}.json`) and passes it in.
    - The exo start is relaxed on the engine at run time (`t4.py` `grafted_exo_start`), so none
      exists offline. The parity test passes the **pure graft** (the unrelaxed `start_grafts`
      state), labelled as a supplied start. Its keys are compared against the harness's keys for
      that same supplied start, never against a real run. Slice 14 checks the real exo start on the
      engine.
  - `conformer_options: Mapping[str, ConformerOptions] | None` holds per-species options for a
    species whose YAML entry has none. It falls back to the YAML's `conformer_options`, else to
    eta's default. The P1b_x parity case passes `ConformerOptions(n_embed=10, seed=42)`, the value
    `t4.py` `run_mapped_pair` hardcodes, in the test, citing that line. Slice 13's committed plans
    state it as plan data.
  - No fixture or YAML changes. The converter copies no harness constant.
- **Parity gate (offline, this slice):** for both YAMLs and both engines' level definitions,
  `bind_plan(harness_to_plan(…))` gives `SpeciesSpec`s and TS inputs equal field by field to what
  the harness code builds, with **one stated exception (R58): `TSSpec.reference` and
  `reference_map`**. Those are report-only connectivity, unkeyed, and have no plan field (slice 02's
  `TSBinding` is closed). Assert them equal to `None`/empty on the bound side, and list the
  exception in the parity table. The first-stage keys from `store/keys.py:104 build_stage_key` (the
  conformer/opt keys of each species from its seeds, the TS pre-relax/ts_opt keys from the start
  geometry) are byte-equal. Use engine identities without constructing engines (the identity the
  harness uses; find how `tests/unit/orchestrator/test_stage_keys_v060.py` does it). A mismatch is
  **stop-and-report** naming the differing payload field — never adjust the converter to hide it.
  (Later-stage keys depend on computed geometry and are slice 14's, within bounds: TJ Q-PM1 A.)
  The cases: unmapped reactants and TS1a_n/TS1a_x (YAML starts); mapped reactants including P1b_x
  with its supplied conformer options; endo with the per-engine fixture start; exo with the
  supplied pure-graft start, labelled. Each case is run for GFN2 and for UMA.
- **Member gates are not plan data (R58).** The harness's `member_gates(recipe_name)` is a
  callable (`t4.py:90`, Q-TJ4 A), and `BoundPlan` carries none. Slice 08 builds them. The parity
  test does not compare gates.
- **Fix round after the block (lead ruling, replan 6).** Tasks 1-3 are committed (6d6c452,
  b964b1e), and their updater run is committed too. After the fix round's code commit, run
  `hypergraph_updater.py --from-diff 5b2764e --apply` **once more, without** `git restore` (the
  first run is history, not a dirty tree). State that in the proof as a disclosed second run.
- **Ledger:** scheduler (new, ≤ 1500); species_runner owns `tests/e2e/**` (≤ 1700 after slice 01).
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

**Score: 9/10.** F1 (Critical) is answered by embedding seed geometries, and the parity is gated
offline against the harness's own builders before any E2E. Residual: the harness may build a field
the plan does not carry (e.g. a conformer option default); the gate names it and the fix goes to
the plan model through the lead, not into the converter.

## Mini-requirements

1. Each of the twelve closed codes is refused, with a test, by the entry point R51 assigns it
   (five by `load_run_plan` from the raw mapping, seven by `bind_plan`); `bind_plan` binds a valid
   plan with no engine or store.
2. `load_run_plan` embeds graph and seeds; no path in the model.
3. `plan_from_candidate` produces a plan that binds, from a v0.7.0 enumerated candidate.
4. The converter + binder reproduce both Tier 4 harness specs field by field (except
   `reference`/`reference_map`, R58; exo on a supplied start) and their first-stage
   keys byte for byte, for GFN2 and UMA level definitions.
5. The default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `orchestrator/run_plan.py`: `BoundPlan`, `bind_plan`, `load_run_plan`, `plan_from_candidate`.
- [x] Refusal tests (`tests/unit/orchestrator/test_run_plan*.py`).
- [x] `tests/e2e/plans.py` converter and the offline parity test.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** construct an engine or open a store in `bind_plan`.
- **DO NOT** change `ReactionGraph` schema 1, `EnumerationPlan`, any key builder or any fixture.
- **DO NOT** make parity pass by editing the converter to copy harness internals; it builds from the
  YAML as a user would.

## Proof contract

- [ ] The refusal test ids, one per code, each naming its entry point, and the five
  `ValidationError` agreement tests (requirement 1).
- [ ] The loader test and a dump showing no path in the model (requirement 2).
- [ ] The candidate-plan test (requirement 3).
- [ ] The parity table: per YAML × engine × case, spec fields equal (the R58 exception listed) and
  key hex equal, with each supplied start or option marked (requirement 4).
- [ ] The second updater run's command and exit, disclosed (replan 6).
- [ ] The required checks exit 0 (requirement 5).

## Source material

- Mission R1, R11, R26, R38, R41, R51, R52, R58, §5 Contracts; the BLOCKED report
  `qitem-20261129075121-0bd10515…` and `proof/07-execute.md`; red team F1, F13, F17;
  `tests/e2e/t4.py`; slice 02 audit iteration 1 (items 1, 5).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.2 (contracts).
