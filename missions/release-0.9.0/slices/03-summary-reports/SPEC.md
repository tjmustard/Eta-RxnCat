---
id: OPR.0.9.0.3
slice: 03-summary-reports
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Add orchestrator/reporting.py and eta-rxncat summary to derive a canonical summary.json and fixed-column CSVs from scheduler_run.json files paired with their plans by recomputed plan_sha256, with a stated candidate ranking."
depends_on: [OPR.0.9.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_reporting
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/reporting.py, src/eta_rxncat/cli.py, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Summary reports, candidate ranking and the eta-rxncat summary command

## Intent

Add `orchestrator/reporting.py` and `eta-rxncat summary` to derive a canonical `summary.json` and
fixed-column CSVs from `scheduler_run.json` files paired with their plans by recomputed
`plan_sha256`, with a stated candidate ranking (mission R9, R10; G2; US-005, US-006; red team M-4,
M-6).

Context the builder needs:
- **Contracts:** mission §5 Contracts (`summary.json`, CSV columns) exactly; `SUMMARY_SCHEMA = 1`.
- **Input:** only `scheduler_run.json` + the plan (mission trade-off log T6), never the store. Pair
  runs and plans by recomputing `plan_sha256` the way `orchestrator/scheduler.py:1500` does (after the
  v0.8.0 merge; `:1391` at `35175bb`); refuse an unmatched run,
  an unmatched plan or a duplicate pair with a clear error (M-4b). Sort runs by `(plan_sha256,
  eta_version, run_file_sha256)` so argument order never changes bytes (M-4a).
- **Determinism (mission trade-off log T7):** stdlib `csv` with `lineterminator="\n"`, fixed column order, floats by the same
  rule `report_text` uses; JSON canonical (sorted keys), NaN refused, `Infinity` written as the
  `SchedulerRun` serializer writes it (cite that code; ADR-0065 is only PROPOSED) (M-4f). Lists in a
  cell are sorted and `;`-joined (M-4g). `summary.json` records `csv_columns` per table (M-4h) and
  `references` (Grimme 2012, DOI 10.1002/chem.201200497, whenever a ΔG column is written; M-6).
- **Ranking (R10, M-4d/e; replanned, mission T11):** `ddG_dagger_kcal_mol` descending, then
  `candidate_id`; column `ranking_value_kcal_mol`; `ranking_key` and `ranking_direction` state exactly
  that. There is no second energy key: `per_pathway` values are `PathwaySelectivity`
  (`core/selectivity_models.py:316`) and hold no ΔG‡, and deriving one needs a reference R9 forbids. No committed plan carries a candidate (every
  e2e8 plan has `candidate: null`), so ranking is proven on synthetic multi-run records (M-4c).
- **Topology table:** reads `SchedulerRun.topology_audits` (slice 01); empty table with its header
  when a run has none.
- **CLI:** `eta-rxncat summary RUN_JSON [RUN_JSON...] --plan PLAN [--plan PLAN...] --out DIR`,
  registered beside `run` in `cli.py` (argparse subparsers, `:43`).
- **Real-file check (G2):** run it on two committed or freshly fake-engine-generated v0.8.0-shaped
  `scheduler_run.json` + plan pairs; byte-identical across two writes and both argument orders.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>` placeholders.
    Commit messages carry no queue ids, seat addresses or home paths.
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). Blocking host check in its own call,
    output in the proof; UMA 12 GiB floor; GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; cap kill or timeout = stop-and-report, never lower a floor or retry
    larger; eta gets the host first; tell the eta lead "eta heavy run starting, ~N min" before and
    "eta heavy run done" after (the eta lead tells the HACF lead).
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them.
  - **SR-5 Process:** `TMPDIR` on disk (the lead's brief names it; never /tmp); every framework
    script with `python3`; Task 1 `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`);
    `hypergraph_updater.py --from-diff <start> --apply` **once** after the commit (re-index first; a
    rerun needs `git restore spec/compiled/architecture.yml` and a disclosure); never edit
    `architecture.yml` by hand; ruff format oracle only `uv run ruff format --check .
    --extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit; plain literal
    `rm -f`, never `rm -rf` on a computed path; stage named files only; no push, tag or promote; never
    touch older missions or `PRDs/`; no new dependency. Commit under this machine's git identity,
    ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)` (version from `.agents/hacf-manifest.json` at
    commit time); no co-author trailer; never `--no-verify`. Ledger description cap 2000 chars
    (compress above 1700, counts in the proof).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in E2E docs; verified DOIs only;
    `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP; geomeTRIC stays a
    black box through eta's wrapper.

## 1. The Confidence Mandate

**Score: 9/10.** Inputs and serializers exist; the contract is fixed field by field. Residual: the
`report_text` float rule must be reused, not re-implemented differently (check by a round-trip test).

## Mini-requirements

1. `summarize`/`write_summary` produce the contract's JSON and five CSVs with unit-suffixed headers.
2. Byte-identical output across two writes and any argument order.
3. Pairing by recomputed digest; unmatched/duplicate refused.
4. Ranking by `ddG_dagger_kcal_mol` descending on synthetic records, ties by `candidate_id`
   (mission T11).
5. NaN refused; `Infinity` as the serializer writes it; `references` present with a ΔG column.
6. `eta-rxncat summary` works end to end on real records.

## 3. Implementation Plan (Task List)

- [x] Index; models and `summarize`.
- [x] Writers (JSON, CSV) and determinism tests.
- [x] Pairing/refusal tests; ranking tests.
- [x] CLI + end-to-end test on real records; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read the store or invent a network-wide energy reference.
- **DO NOT** add pandas or any CSV library.
- **DO NOT** pair runs and plans by argument position.

## Proof contract

- [x] Determinism: two writes and two orders, sha256s equal (requirement 2).
- [x] Contract, pairing, ranking and non-finite tests (requirements 1, 3–5).
- [x] The CLI run on real records with its output listing (requirement 6).

## Source material

- Mission §5 R9, R10, Contracts, M-4, M-6; `orchestrator/scheduler.py`, `core/run_plan_models.py`,
  `orchestrator/report.py` (`report_text`), `cli.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.1 (`topology_audits`).
