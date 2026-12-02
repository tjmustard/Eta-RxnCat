---
id: OPR.0.9.0.9
slice: 09-ts-no-embedding-outcome
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-02 against scaffold (hyper_scope slice create)"
created: "2026-12-02"
intent: "Make a TS node whose sampler cannot embed a fragment (seed:no_embedding) or a species node whose conformer generation cannot embed (no_embedding) a recorded outcome that falls through to the next template instead of a crash, so the plan continues and writes scheduler_run.json, with successful runs byte-equal and the Tier 5 harness reporting the attempt reason."
depends_on: [OPR.0.9.0.5, OPR.0.9.0.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/refine.py, tests/e2e/five_tier.py, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: A TS node whose samples cannot embed is a recorded outcome, never a crash

## Intent

When the TS sampler cannot embed a fragment, the ensemble fails with the reason `seed:no_embedding`.
When a species' conformer generation cannot embed, the species run fails with the reason
`no_embedding`. Either way the node gets a recorded outcome, and the plan carries on with its other
nodes and writes `scheduler_run.json`. Runs whose embedding succeeds are byte-identical to today's
(mission R32, T17; lead ruling A, 12-02; minima added by the lead's ruling, 12-02 06:47Z).

Context the builder needs:
- **The defect (slice 06's stop, 12-02 06:41Z):** the first UMA Tier 5 run died after 473 s on
  `EmbeddingFailedError: no conformer embedded in any ETKDG pass (failure counts {'fragment': (0,)})`.
  The traceback:
  - raised at `conformers/ts_sampler.py:349` in `sample_ts_conformers`;
  - called from `run_ts_ensemble_detailed` (`orchestrator/ts_ensemble.py:563`);
  - called from `Scheduler.run_ts_node` (`orchestrator/scheduler.py:1046`).

  The seed was a C–N forming TS (forming (8, 10)), with n_embed 10, n_perturb 10 and seed 42. Nothing
  catches the error, so it escapes `run_plan` and no `scheduler_run.json` is written. The evidence is
  in `<home>/.cache/eta-rxncat-tmp/exec090-06/logs/t5-uma.log`, outside the repo.
- **Where the catch goes: `run_ts_ensemble_detailed`, around the one `sample_ts_conformers(...)`
  call at `:563`.**
  - On `EmbeddingFailedError`, return `fail("seed:no_embedding", seed_result)`, the existing local
    helper (`:476-490`). The failed ensemble then keeps `sample_keys`, the seed's TS-opt and frequency
    keys, and the seed result, as every other `seed:` failure does.
  - All four callers already read `ensemble.failed_reason`, so this one catch covers them all:
    - `Scheduler.run_ts_node` (`scheduler.py:1065`);
    - `run_ts_with_fallback` (`ts_fallback.py:396-416`);
    - the selectivity runner (`selectivity.py:378-394`);
    - `run_ts_ensemble` (`ts_ensemble.py:829`).
  - Catch `EmbeddingFailedError` only. The sampler's other raises (`ConformerInputError`: no anchor,
    or the automorphism cap; `FaceDescriptorError`) are out of scope (T17). The lead carries the
    automorphism cap into the v0.10.3/4/5 drafts.
- **The minima path (same crash class, added by the lead's ruling):**
  - Where it is raised: `conformers/generate.py:220` raises `EmbeddingFailedError` when neither ETKDG
    pass embeds.
  - Where it escapes: `run_species` calls `generate` through `_Runner.conformer_search()`
    (`orchestrator/species.py:880`) and catches only `EnsembleEmptyError` there, so the error escapes
    `run_plan` as the TS one does.
  - **Catch it in the two callers that already list failure reasons,** in the same way as
    `OptimizerWorkerDiedError`:
    - `Scheduler.run_species_node` (`scheduler.py:968-975`): add `except EmbeddingFailedError:
      reason, falls = "no_embedding", True`. The template is then tried as `fell_through`; with none
      left, the node fails `all_templates_failed`. The species unit is recorded with no result, as on
      the worker-died path.
    - The refinement runner (`refine.py:289-301`): add `reason = "no_embedding"`, beside
      `scf_convergence` and `optimizer_worker_died`.
  - Add `"no_embedding": "template"` to `SPECIES_REASONS` (`scheduler.py:122-130`): an unembeddable
    SMILES or template is the template's fault, so it falls through. Today an unlisted reason counts
    as `host`.
  - Leave unchanged:
    - `run_species` and `generate` themselves.
    - The selectivity runner's downstream `run_species` (`selectivity.py:428`). It catches nothing
      today, not even `EnsembleEmptyError`, and is out of scope (T17).
- **Reason and fall-through:** add `"seed:no_embedding"` to `_FALL_THROUGH_REASONS`
  (`orchestrator/ts_fallback.py:62-66`).
  - It is a property of the template's seed geometry, like `seed:seed_clash`, so the next template is
    tried.
  - With no template left, `run_ts_node` already ends with `fail(state, "failed",
    "all_templates_failed")`. The attempt list records `fell_through` / `seed:no_embedding`, and
    `ts_units` holds the failed ensemble.
  - Name it in the module docstring or comment beside the R4 allow-list. The reason string is exactly
    `seed:no_embedding` (mission §5 Contracts).
- **No other behaviour change:**
  - Do not shrink the ensemble to the seed or keep perturbation-only samples (T17 rejects that: it is
    TJ's call).
  - Add no record field and no plan field.
  - Leave the sampler unchanged.
- **Harness (slice 05's `tests/e2e/five_tier.py`, `_t5_node_outcome` at `:1272`):** today
  `detail = reason or ensemble_reason`, so a failed node shows only `failed:all_templates_failed`.
  - Change it so that, when the node's `reason_code` and the TS unit's ensemble `failed_reason` both
    exist and differ, the outcome reads `<status>:<reason> (<ensemble reason>)`, e.g.
    `failed:all_templates_failed (seed:no_embedding)`.
  - Every other form is unchanged.
  - No gate row changes: `t5.TS_dma_O/N.node_status == "computed"` already FAILs on a failed node
    (UMA, gated), and the proline/N-14 outcome rows stay report rows (T16).
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:**
    - `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without a lead
      ruling.
    - Proofs use the `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    - Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** none in this slice (all tests are fake-engine/offline). Slice 06 owns the
    heavy reruns.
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
    `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a
    black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.**
- The raise site, the four callers and the existing `fail(...)` path were read at `a60f385`.
- The fall-through set is a frozenset of literals.
- The harness already reads the ensemble reason, so the change is one string format.

Residual: which Tier 5 node fails, and why ETKDG cannot embed that fragment. Slice 06's per-node runs
answer the first. The second is a finding for the Phase 3 notes, not this slice.

## Mini-requirements

1. **The ensemble catches the error.** With `sample_ts_conformers` raising `EmbeddingFailedError`, the
   ensemble has `failed_reason == "seed:no_embedding"`, no members, and the seed's keys and result.
2. **The plan continues.** In a toy plan with two TS nodes on the fake engine, where the sampler raises
   for one node only:
   - that node is `failed`, with `all_templates_failed` and a `fell_through` / `seed:no_embedding`
     attempt;
   - the other node is computed;
   - `run_plan` returns and `scheduler_run.json` is written and loads.
   - With two templates, the second is tried after the first's `seed:no_embedding`.
2a. **Species nodes behave the same way.** In a toy plan with a species node whose `generate`
   raises `EmbeddingFailedError` (a monkeypatched fake):
   - that node fails `all_templates_failed`, with a `fell_through` / `no_embedding` attempt;
   - with two templates, the second is tried;
   - the other nodes run, and `scheduler_run.json` is written and loads;
   - a refinement level whose `run_species` raises it records `failed_reason == "no_embedding"`;
   - `SPECIES_REASONS["no_embedding"] == "template"`.
3. **Successful runs are unchanged.** For a toy run whose sampling embeds, the `scheduler_run.json`
   bytes and `result_projection` sha256 equal values pinned at the start sha, computed by the builder
   before any edit and recorded in the proof. Slice 01's plan-digest pins stay green.
4. **The harness reports and gates the outcome.** `_t5_node_outcome` gives
   `failed:all_templates_failed (seed:no_embedding)` on a mutated record. On that record:
   - the dimethylamine gate row FAILs;
   - the proline and N-14 rows stay report rows.
   Every existing row of `tests/unit/test_five_tier_harness.py` keeps its verdict.
5. **The existing suites pass unchanged:** TS ensemble, fallback, selectivity and scheduler (command
   and exit code in the proof).

## 3. Implementation Plan (Task List)

- [ ] Index; pin the toy run's bytes and projection sha256 at the start sha (requirement 3).
- [ ] Catch + reason + allow-list entry; unit tests (requirements 1, 2).
- [ ] Species and refinement catches + `SPECIES_REASONS` entry; unit tests (requirement 2a).
- [ ] Harness outcome format + harness unit tests (requirement 4).
- [ ] Byte-equality test; existing suites; required checks; commit; updater once (requirements 3, 5).

## 4. The Negative Space (Constraints)

- **DO NOT** catch anything but `EmbeddingFailedError`, or catch it anywhere but these three places:
  around the `sample_ts_conformers` call, in `run_species_node`, and in the refinement runner.
- **DO NOT** change `generate`, `run_species` or the selectivity runner's downstream species call.
- **DO NOT** turn a no-embedding node into a seed-only or perturbation-only ensemble.
- **DO NOT** add a record, plan or binding field, or change any existing reason string.
- **DO NOT** change the sampler, its options or seeds, or any Tier 5 plan.
- **DO NOT** run any heavy command; slice 06 reruns Tier 5.

## Proof contract

- [ ] Ensemble unit test with a raising fake sampler (requirement 1).
- [ ] Toy-plan test: other node computed, run record written; two-template fall-through
  (requirement 2).
- [ ] Species-node and refinement tests (requirement 2a).
- [ ] Byte-equality and projection sha256 vs the start-sha pins (requirement 3).
- [ ] Harness outcome string and gate/report verdicts (requirement 4).
- [ ] Existing suites, with command and exit (requirement 5).

## Source material

- Mission §5: R32, T17, Contracts (`seed:no_embedding`), T16 (Tier 5 report/gate split).
- Slice 06's stop report (lead row, 12-02).
- Code: `orchestrator/ts_ensemble.py`, `orchestrator/ts_fallback.py`, `orchestrator/scheduler.py`,
  `orchestrator/selectivity.py`, `orchestrator/species.py`, `orchestrator/refine.py`,
  `conformers/ts_sampler.py`, `conformers/generate.py`, `tests/e2e/five_tier.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.5 (the harness this slice amends) and OPR.0.9.0.8 (built; the validator that Tier 5 uses).
- **When it builds:** only after slice 06's current Tier 1–4 runs and GFN2 per-node runs finish.
  Code must not change under a running E2E. Slice 06 resumes UMA Tier 5 only after this slice is
  audited (mission checklist).
