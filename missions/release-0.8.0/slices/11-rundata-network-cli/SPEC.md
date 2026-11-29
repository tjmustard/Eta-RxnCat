---
id: OPR.0.8.0.11
slice: 11-rundata-network-cli
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Add optional network, cycles and run_summary sections to RunData v1, export them from a SchedulerRun, prove the shipped v0.7.0 reader still loads a v0.8.0 document, and add the eta-rxncat run command."
depends_on: [OPR.0.8.0.8, OPR.0.8.0.19]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_review
parent: null
hacf_touches: [src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/__init__.py, "src/eta_rxncat/review/schema/**", "tests/unit/review/**", src/eta_rxncat/cli.py, "tests/unit/cli/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: RunData network, cycles and run_summary sections; export_scheduler_run; `eta-rxncat run`

## Intent

Add the additive optional `network`, `cycles` and `run_summary` sections to RunData v1 under
ADR-0049's version rule, an exporter from `SchedulerRun`, and the `eta-rxncat run` command, and
prove the v0.7.0 lenient reader still loads a v0.8.0 document carrying every new code (mission R16,
R27; G12; US-004, US-010).

Context the builder needs:
- **RunData today:** `review/run_data.py` — strict writer models (`_Record`/`_Strict`,
  `extra="forbid"`, `allow_inf_nan=False`), `Code` (:50, `^[A-Za-z0-9_.:+=,@-]+$`), the lenient
  reader built at :748-770 (`extra="ignore"`, refuses a higher version), `CHANGES` (:47). The JSON
  Schema `review/schema/run_data.v1.schema.json` is generated (`python -m eta_rxncat.review.schema`)
  and drift-tested (`tests/unit/review/test_run_data.py`).
- **New sections (R16),** all optional top-level keys, version stays 1:
  - `network`: `nodes` (id, kind, tier, pathway, status, template_id_used, `g_hartree_by_level`),
    `edges` (from the graph, for the view only), `tiers`, `pruning` (the `PruningDecision`s).
    - id, kind, tier (the node's priority) and pathway come from `plan.graph`; status,
      `template_id_used` and `g_hartree_by_level` come from `run.nodes`.
    - **No `g_rel_kcal_mol_by_level`** (R61): the graph's nodes differ in stoichiometry, so no
      network-wide reference state exists. Relative energies are the cycles' own
      `g_rel_kcal_mol_by_state`, which cite their level.
  - `cycles`: one entry per `EnergeticSpanResult` (fields as core's, slice 02, with slice 08's
    R53 change: `delta_g_rxn_kcal_mol` is a finite number or `null`, null only with a
    `refused_reason`; the schema says so, and a refused-cycle entry with null is in the test
    document);
  - `run_summary`: task counts by status, rows created, cache hits, engine calls,
    `inert_pruning_rule_ids`, the stall records (budget kind, budget, last gap — codes and numbers
    only), taken from `run.stalls` (slice 19).
  New enums live only inside these new keys; **no existing Literal gains a member** (R27). Codes are
  `Code`; no messages, paths, timestamps, user or host names.
- `CHANGES` gains `(1, "v0.8.0: optional network, cycles and run_summary sections.")` (or the
  file's existing wording style); regenerate the schema; the drift test passes.
- **Exporter (replan 9, mission R61):** `export_scheduler_run(run: SchedulerRun, plan: RunPlan,
  store: ArtifactStore, *, trajectory_byte_budget: int | None = None) -> RunData` in
  `review/export.py`.
  - It refuses (`ExportError`) a plan whose canonical sha256 ≠ `run.plan_sha256`.
  - It builds a `RunRecord` in memory from `run` + `bind_plan(plan)` (pure) and resolves it
    through `export_run_data`'s machinery (`:699`), so the per-node content is v0.7.0's. Mapping:
    - `RecordSpecies`: one per bound species spec (`species_id`, label, state from
      `bind_plan`) and one per TS spec (`ts_id`), with ids made unique by the rule below.
    - **Species ids (mission R63, replan 11, Q2 A).** `species_id` is the node id for every
      template of a single-component node (`run_plan.py:341-343`), a shared label repeats across
      components, and a TS `ts_id` is the template id, unique only within its node. So
      `_index("species_id", …)` (`export.py:258`) can see one id twice.
      - Keep an id as is when every entry that uses it has an equal `label` and `state`, and emit
        that entry once.
      - Otherwise qualify every entry using that id: a species becomes
        `<species_id>@<node_id>.<template_id>.<component_index>` and a TS becomes
        `<ts_id>@<node_id>`.
      - `Code`/`Name` allow `@` and `.` (`run_data.py:50`).
      - Runs, samples and endpoints use the same resolved id.
      - The rule depends on the plan only, so the same plan always gives the same ids.
    - `RecordCandidate`: from `plan.candidate` when set, else none.
    - **`RecordRun`: one per (TS node, level)** (mission R63, Q1 A), merging that node's
      `run.ts_units` at that level. The scheduler writes one unit per attempted template, so one
      run per unit collides on any fall-through (`export.py:737-738`, `duplicate run`).
      - `candidate_id` is `plan.candidate.candidate_id`, else the constant `plan`.
      - `pathway` is the node's `pathway`, else its id.
      - `engine` comes from the units, which must agree, else `ExportError`. `optimizers` is the
        sorted, de-duplicated union over the units.
      - `analysis`/`validation` come from the bound recipe.
      - `samples` are every unit's samples (`SampleKeyRecord` → `RecordSample`), each with its
        own `template_id` and its template's resolved TS species id. They are sorted by
        (fallback rank, sample index). Fell-through samples therefore show as in v0.7.0.
      - `fallback` is the units' shared `FallbackRecord`. They must be equal (R61), else
        `ExportError`.
      - `ensemble` and `stall_cap_reached_bool` come from the chosen template's unit
        (`fallback.chosen_template_id`). When nothing was chosen, `ensemble` is null and
        `stall_cap_reached_bool` is true if any unit's is.
      - `species_id` is the chosen template's TS species id, else the rank-1 attempt's.
      - `endpoints` are the `species_units` of the TS binding's `reactant_node_ids` at that
        level, from every template of those nodes (`stage_keys["geometry_opt"]` → `opt_keys`,
        `["frequency"]` → `frequency_keys`, dispositions mapped field by field), each with its
        resolved species id.
    - **Run ids.** `_unit_id(candidate_id, pathway, engine)` as today, then `|<node_id>` only when
      the pathway has more than one TS node with units, then `|<level_id>` only when the node has
      units at more than one level.
    - **Tests** (each one reproduces a collision first seen in the BLOCKED report
      `qitem-20261129152151-2ab567a0`):
      - the toy plan with `endo=("two_imag","seed")` exports one run for `TSn` at `low`,
        holding both templates' samples, the chosen ensemble and the two-attempt fallback;
      - two TS nodes on one pathway get `|<node_id>` ids;
      - a node with two bound templates gets qualified species ids, while an unchanged plan's
        ids equal its `species_id`s;
      - two TS nodes sharing a template id get `<ts_id>@<node_id>`;
      - units that disagree on fallback or engine raise `ExportError`.
    - **Rulings on the builder's defaults (R63):**
      - `run_summary.cache_hits` = the number of stage keys of `cached` tasks. This is a lower
        bound (a hit inside a task that also computed is not counted), and the schema
        description and the doc say "lower bound".
      - `RecordSelectivity`: one entry when `run.selectivity` is set, with `candidate_id` as
        above, `engine` the identity of the TS units at `energy_level_id`, and `result` the run's
        selectivity. `RecordRun.dG_dagger_kcal_mol` is null; activation energies live in the
        cycles.
      - `PruningDecision.reason` is free text (`orchestrator/selectivity.py:235-266`). Export it
        as a `Code`: keep `no_valid_member:<pathway>`; otherwise use
        `ddG_dagger_above_threshold` when nodes were pruned and `ddG_dagger_not_above_threshold`
        when not. The numbers are already in the decision's own fields. The same mapping applies
        to `network.pruning` and to `selectivity.result.pruning`.
      - Network nodes are keyed `id`. Edges carry `source` and `target` only; edge labels are
        free text and are left out.
      - `run_summary` stall entries come from `run.stalls`. A graft stall known only from a
        fallback attempt code (`graft_pre_relax_stall`) is listed with its code and null
        `budget_kind`, `budget_s` and `last_gap_s`, and the schema allows null there.
      - `tests/unit/review/test_run_data.py`'s unit walk is tightened, never loosened:
        - first strip a trailing `_by_level` or `_by_state`;
        - then require a unit suffix, adding `_k`, `_s` and `_per_s`;
        - or else membership in `UNITLESS_FLOATS`, which gains only the dimensionless keys these
          sections add (such as `x_tof` from `x_tof_by_state`), each with its reason in the
          docstring;
        - no existing assertion or set member is removed. This edits a v0.7.0 test as an
          allowed tightening; the proof shows the diff.
  - The three new sections come from `run` and `plan` as above.
  - The v0.7.0 `RunRecord` path is unchanged (its tests stay green byte for byte).
  - The CLI's `--out` passes the loaded plan.
- **Split (lead question): not allowed.** This slice builds after slice 19, whole.
  `scheduler_run.json` is slice 19's record shape, so a CLI built first would be rebuilt. The R57
  RunRecord-path change is small, and one slice, one updater run keeps the graph single-writer.
- **A stalled sample's trajectory (mission R57; replan 5).** Slice 06 left a pre-relax stall
  uncached: the sample keeps its `pre_relax_key` but has no row. So `export.py:285` gives it a
  plain `TrajectoryMissing`, which reads as lost data.
  - Add an optional `missing_reason: Code | None = None` to `TrajectoryMissing`. Set it to the
    record's exclusion or attempt code when that sample, or that graft, was stopped for a stall:
    `pre_relax_failed:OptimizerStallError`, `graft_pre_relax_stall`, `optimizer_worker_died`.
  - **Omit it from the JSON when None** (as `run_data.py` already drops `validation`), so every
    document without a stall, and every v0.7.0 fixture, is byte-unchanged.
  - This is additive and optional: no Literal gains a member (R27), and the v0.7.0 lenient
    reader ignores it. Regenerate the schema.
  - Tests: an export with one stalled sample shows `status: missing` with that `missing_reason`;
    a missing row without a stall has no `missing_reason`; the v0.7.0 fixtures stay byte-equal.
  - The v0.8.0 test document of the lenient-reader test includes one such entry.
- **Lenient-reader test (R27):** a v0.8.0 document containing every new code —
  `pre_relax_failed:OptimizerStallError`, `optimizer_stall`, `graft_pre_relax_stall`,
  `optimizer_worker_died`, `geometric_other:LinAlgError`, every binder code (slice 07), every
  analyzer code (slice 03), `no_valid_member:<p>` — loads through the **v0.7.0** lenient reader.
  Get that reader from git: write `review/run_data.py` at tag `v0.7.0` (`git show
  v0.7.0:src/eta_rxncat/review/run_data.py`) into `tmp_path` and import it there (this tests the
  shipped reader, not a copy that might drift).
- **CLI:** `eta-rxncat run PLAN --store PATH [--out DIR]` in `cli.py` (subparser beside `bundle`):
  `load_run_plan` → `run_plan` (slices 07–08) → writes `scheduler_run.json` (canonical) and, with
  `--out`, `run_data.json` via `canonical_run_data_json` (`export.py:125`). Exit 0 on a completed
  run (some nodes may be pruned/failed/stopped: that is data), non-zero with a code-only message on
  `PlanBindingError`, `StoreInUseError`, `UnsupportedStoreFilesystemError`, or a propagated
  `EngineError`; a pydantic `ValidationError` from `load_run_plan` (a plan defect outside the closed
  set, mission R51) also exits non-zero, printing only the error locations and types, no input
  values. Tests on a fake-engine plan via the private factory seam (no engine in the CLI
  test: patch at the seam, not across a module boundary the integration policy guards).
- **Ledger:** review (≤ 1700 after slice 01), cli (1550).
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

**Score: 9/10.** The `Code` typing makes every new reason additive (verified at `9bc070c`); the
lenient reader is tested from the shipped tag, not a copy. Residual: the exporter's reuse of
per-node content for scheduler nodes — map it from the record, adding only the three sections.

## Mini-requirements

1. The three sections exist, optional, version 1, schema regenerated with a `CHANGES` entry.
2. No existing Literal changes; `git diff` of the schema shows only additions.
3. The v0.7.0 reader (from the tag) loads a v0.8.0 document with every new code.
4. `export_scheduler_run(run, plan, store)` refuses a mismatched plan, maps slice 19's units onto
   v0.7.0's per-node content (a fake-engine run exports TS candidates, trajectories and
   frequencies, not only the three sections), and is canonical and deterministic; the `RunRecord`
   path is byte-unchanged;
   a stalled sample's trajectory carries its `missing_reason` (R57).
5. `eta-rxncat run` writes `scheduler_run.json` (and `run_data.json` with `--out`) and maps each
   refusal to a non-zero exit with a code.
6. The default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] Models for the three sections; `CHANGES`; schema regeneration.
- [x] `export_scheduler_run` and its tests.
- [x] The v0.7.0 lenient-reader test.
- [x] The CLI subcommand and tests.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add a member to an existing Literal, rename or retype a key, or bump `schema_version`.
- **DO NOT** put a message, path, timestamp, user or host name in RunData.
- **DO NOT** change the `RunRecord` export or any v0.7.0 fixture.

## Proof contract

- [ ] The schema diff (additions only) and the drift test (requirements 1–2).
- [ ] The v0.7.0-reader load test with the code list (requirement 3).
- [ ] Exporter determinism (two exports byte-equal), the RunRecord fixtures byte-equal and the R57
  stalled-trajectory test ids (requirement 4).
- [ ] CLI test ids per exit path (requirement 5).
- [ ] The required checks exit 0 (requirement 6).

## Source material

- Mission R16, R27, R51, R52, R53, R57, R61; ADR-0049; red team F2; the BLOCKED report
  `qitem-20261129123538-85c3c3cc…`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.8 (scheduler record), OPR.0.8.0.19 (its export records, mission R61).
