---
id: OPR.0.8.0.2
slice: 02-run-plan-contracts
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Add the RunPlan, binding, cycle, task and SchedulerRun contracts to core/run_plan_models.py exactly as mission \u00a75 Contracts names them, beside an unchanged ReactionGraph schema 1."
depends_on: [OPR.0.8.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_core
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/core/__init__.py, "tests/unit/core/test_run_plan_models*.py", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: RunPlan and scheduler contracts in core

## Intent

Add the typed v0.8.0 contracts (`RunPlan` and its bindings, `LevelOfTheory`, `CycleSpec`,
`TaskOutcome`, `GraphNodeResult`, `EnergeticSpanResult`, `SchedulerRun`) to
`core/run_plan_models.py`, field by field as mission §5 "Contracts" names them, beside an unchanged
`ReactionGraph` schema 1 (mission R1, R24, R26, R28; G1; US-003).

Context the builder needs:
- **The contract text is mission §5 "Contracts".** Implement it exactly: every class, field, type,
  default and constraint listed there, no more. Read it from `missions/release-0.8.0/SPEC.md`; do
  not restate it here or invent fields.
- **Base classes:** `CoreModel` (`extra="forbid"`; see `core/models.py`), unit-suffixed names, no
  numpy, strict ints as `core` does (ADR-0003). Reuse existing core types by import:
  `StageConfig` (`core/models.py:148`), `MolecularState`, `ReactionGraph` (`core/graph.py`),
  `TemplateGeometry` (`core/graph.py:37`), `TSEnsembleOptions` (`core/selectivity_models.py:93`),
  `SelectivityResult`, `PruningDecision` (`core/selectivity_models.py:280`).
  `FallbackRecord` currently lives in `orchestrator/ts_fallback.py`; core must not import the
  orchestrator. If `GraphNodeResult.fallback` needs it, check where its model is defined
  (`grep -rn "class FallbackRecord" src`); if it is not a core model, type the field with a core
  model of the same JSON shape defined here and state it in the proof — do **not** move the
  orchestrator's class in this slice.
- **Validators** (at model level, cheap, no chemistry): `RunPlan` ids resolve (`opt_level_ids`,
  `refine_levels[*].level_id`, `gate_level_id`, `energy_level_id` name a `levels[*].id`; bindings
  name graph nodes/templates; cycle states name graph nodes); `opt_level_ids` and `levels` ≥ 1;
  `CycleSpec.states` ≥ 2, alternating intermediate/TS starting with an intermediate. These raise
  pydantic `ValidationError` here; the **closed refusal codes** (`unbound_node:…` etc.) belong to
  slice 07 (`load_run_plan` checks the raw mapping, `bind_plan` the rest; mission R51). Chemistry checks (atom order, composition,
  charge, reactant priority) are slice 07's.
- **Codes:** every `reason_code`/`refused_reason`/`notes_codes` value must match RunData `Code`
  (`review/run_data.py:50`, `^[A-Za-z0-9_.:+=,@-]+$`). Add a core-side pattern constant with the
  same regex (core may not import review) and a test that the two regexes are equal strings
  (the test may import both).
- **Serialisation:** canonical JSON round trip for every model (`model_dump_json` →
  `model_validate_json` equal); `RunPlan` also round-trips through YAML via eta's existing core IO
  pattern (`core/io.py`) if one exists, else JSON only and say so. `SchedulerRun` floats are
  finite, except `selectivity.ratio`, which may be +inf and is written as `"Infinity"` and read back
  as inf (v0.7.1 R38, TJ Q-71b A, ADR-0065; mission R50). NaN, −inf and every other non-finite
  float stay refused.
- **Fix round 1 (mission R50, audit iteration 1 item 7):** drop `SchedulerRun._check_finite_ratio`;
  add a JSON serializer on `SchedulerRun.selectivity` like `RecordSelectivity._infinite_ratio`
  (`review/run_data.py:221-246`; core may not import review, so write it here); add a ratio=inf
  `model_dump_json` → `model_validate_json` round-trip test (the dump holds `"Infinity"`, the
  reload equals the original); invert the refusal test at `tests/unit/core/test_run_plan_models.py:436`
  into an acceptance test, and keep a refusal test for a NaN or −inf float in the record. Nothing
  else in the slice changes.
- **Exports:** add the public names to `eta_rxncat.core.__all__`; the core import-isolation test
  (`tests/unit/core/test_core_import_isolation.py`) must still pass (no orchestrator, engines,
  numpy, rdkit imports).
- **Graph schema:** `ReactionGraph` and every existing core model are byte-unchanged
  (`git diff --stat src/eta_rxncat/core` shows only `run_plan_models.py` and `__init__.py`).
- **Ledger:** core was compressed to ≤ 1700 in slice 01; add ≤ 150 chars naming the new module.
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

**Score: 9/10.** The contract is fully specified in the mission. Residual: `FallbackRecord`'s home
(orchestrator, not core) — handled by the rule above without moving code.

## Mini-requirements

1. Every §5 Contracts class exists with exactly its listed fields, types and defaults.
2. Each model-level validator has a passing and a refusing test.
3. Every model round-trips through canonical JSON; `RunPlan` also through YAML or the proof says
   JSON only.
4. The core `Code` regex equals RunData's.
5. Core import isolation passes; no existing core model changes.
6. The default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `core/run_plan_models.py` per §5 Contracts; exports.
- [x] Validators and their tests (`tests/unit/core/test_run_plan_models.py`).
- [x] Round-trip and regex-equality tests.
- [x] Required checks; commit; updater once.
- [ ] Fix round 1 (R50): infinite ratio accepted and round-tripped as `"Infinity"`; tests; required
  checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add a field the mission does not list, or change `ReactionGraph` schema 1 or any
  existing core model.
- **DO NOT** import from `eta_rxncat.orchestrator`, `engines`, `review`, numpy or rdkit in core.
- **DO NOT** implement binding codes or chemistry checks here (slice 07).

## Proof contract

- [ ] A field-by-field table of each class against mission §5 Contracts (requirement 1).
- [ ] The test ids for validators, round trips and the regex equality (requirements 2–4), including
  the ratio=inf round trip and the NaN/−inf refusal (R50).
- [ ] The import-isolation test passing and `git diff --stat src/eta_rxncat/core` (requirement 5).
- [ ] The required checks exit 0 (requirement 6).

## Source material

- Mission §5 Contracts, R1, R24, R26, R28, R50; ADR-0003, ADR-0049 (codes), ADR-0065.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.1 (core description compressed).
