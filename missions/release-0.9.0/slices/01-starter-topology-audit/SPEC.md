---
id: OPR.0.9.0.1
slice: 01-starter-topology-audit
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Log the v0.9.0 starter as reference only, measure the perceiver against declared graphs, then add the covalent topology audit that gates minima per member before dedup and the energy window and records TS samples, with digest-neutral plan fields and SchedulerRun.topology_audits outside result_projection."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_topology_audit
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/topology_audit.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/__init__.py, src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/core/__init__.py, "tests/unit/**", "docs/prd/v0.9.0/**", docs/prd/PLAN_DISCREPANCIES.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Starter, discrepancies, the covalent topology audit and digest-neutral plan fields

## Intent

Log the v0.9.0 starter as reference only, measure the perceiver against declared graphs (M1), then
add `orchestrator/topology_audit.py` and wire it into the species path (gate per member before dedup
and the energy window), TS samples and refined TSs (record only), with digest-neutral plan fields and
`SchedulerRun.topology_audits` (mission R1–R8, R29; G1, G3; US-001–US-003; red team C-1, H-3, H-4,
M-2, M-3, L-3).

Context the builder needs:
- **Base:** stacked on v0.8.0 `35175bb`. Code facts are cited at that sha in mission §5; re-derive any
  line that moved and say so.
- **Starter (ADR-0007):** unzip `PRDs/Eta-RxnCat-v0.9.0.zip` byte-identical into
  `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/` with the starter `.ruff.toml` gate **inside** that directory;
  check with `uv run ruff check --force-exclude <paths>`. Write `docs/prd/v0.9.0/DISCREPANCIES.md` with
  mission rows DV-01…DV-13; record the zip in `docs/prd/PLAN_DISCREPANCIES.md` as the earlier versions
  did. Never edit `PRDs/`.
- **C-1 first (before any field is added):** compute and pin, in a new test, the `plan_sha256` of every
  `tests/e2e/data/e2e8/*.plan.yaml` at the base (`hashlib.sha256(canonical_json(plan.model_dump(
  mode="json")))`, `orchestrator/scheduler.py:1391`). Then add `RunPlan.topology_policy`
  (`Literal["gate","report"]`, default `"gate"`), `SpeciesBinding.spectator_rings` and
  `TSTemplateBinding.spectator_rings` (`list[list[int]]`, default empty), each dropped from the dump at
  its default by a `model_serializer(mode="wrap")` (pattern: `SchedulerRun._omit_empty_review_lists`,
  `core/run_plan_models.py:667-673`). Tests: pinned digests unchanged; `review/export.py` (`:1194-1196`)
  accepts a v0.8.0 run + plan pair (use a committed e2e8-shaped record or build one with the fake
  engine at the base); a non-default value round-trips and changes the digest.
- **M1 (R8, H-3), before any gate code:** run `perceive_bonds` over (a) every species state in the
  promoted runrecords under `tests/fixtures/v0.*/` against its declared SMILES graph (RDKit `AddHs`,
  pool atom order) and (b) every XYZ under `tests/e2e/data/e2e5/xyz/` and the e2e8 inputs against its
  declared graph (minima: SMILES; TSs: reactant graph with forming bonds and active-atom changes listed
  separately). Report the count of differing structures and each differing pair with distances. A
  differing minimum that is intact by inspection is stop-and-report; never tune the factor. Mission §5
  "Tier 5 pins" already records the Tier 5 TS perception facts; cite them, do not re-measure them here.
- **Audit module (R1, R2, contracts):** `BondChange`, `TopologyAudit`, `audit_structure`,
  `declared_bonds_from_smiles`; `perceive_bonds` is the only perceiver. Active set non-empty → any
  change touching it is `active_*` (M-2); a missing declared-ring bond is `spectator_broken` even if
  active. Records store changes, counts and fragment counts only (M-3c).
- **Species wiring (R3, H-4):** audit right after `runner.optimize` (`orchestrator/species.py:794`),
  before `dedup`/`energy_window` (`:805-808`), and after each push inside `_frequency_and_thermo`
  (push `:941`), before `_dedup_after_push` (`:823`). Under `gate` a changed member goes to `dropped`
  (`:792`) as `topology_changed:<first kind>`; under `report` it stays and its record says so. No
  intact member → the existing `SpeciesEnsembleEmptyError` path. `build_ensemble` (`:861`) weights the
  survivors (no extra re-weighting). The species member's atom order must tie to its SMILES graph; if
  it cannot (e.g. a seed in another order), stop and report.
- **TS (R4, R5, L-3):** `ts_ensemble.py` records each sample's audit vs its seed graph with
  `allowed_changes` = forming bonds; `refine_ts_ensemble` (`refine.py:538`, member loop `:574-584`)
  records refined TSs. No TS gate, code or result changes: a test asserts identical exclusion sets on
  the existing TS unit/integration suites and identical bond sets to `connectivity_changed`'s on the
  same geometry.
- **Records (R7, M-3):** `SchedulerRun.topology_audits` sorted as the contract says, added to the
  omit-when-empty serializer, **outside** `result_projection` (`orchestrator/scheduler.py:152-184`).
  Test: the e2e8-style fake-engine projections are byte-equal to the base's.
- **Ledger:** nodes `eta_rxncat_topology_audit` and `eta_rxncat_reporting` exist (added at compile).
  New tests under `tests/unit/orchestrator/` are covered by `eta_rxncat_species_runner`'s glob; do not
  move them. Use `ensure-node --id` (never `--from-spec`) for any edge you add, with before/after glob
  counts in the proof.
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

**Score: 9/10.** The insertion points, the digest formula, the serializer pattern and the projection
function were read at `35175bb`. Residual: M1 may show spurious diffs on real structures; the slice
stops and reports rather than tuning.

## Mini-requirements

1. Starter unzipped byte-identical with the gate inside; DISCREPANCIES DV-01…DV-13; PLAN_DISCREPANCIES
   row.
2. Pinned `plan_sha256` test for every e2e8 plan passes after the fields are added; v0.8.0 run + plan
   export test passes.
3. M1 table in the proof (count, pairs, distances) before any gate code.
4. Audit unit tests: Pd–P dissociation, ring opening, proton shift, intact, declared ring, active vs
   spectator classification, fragment counts.
5. Species gate: a changed member is dropped before dedup/window (push path too); `report` keeps it;
   no intact member raises the existing empty-ensemble error with the codes.
6. TS samples and refined TSs recorded only; existing TS exclusion sets identical.
7. `topology_audits` omitted when empty and outside `result_projection`; projections unchanged.

## 3. Implementation Plan (Task List)

- [x] Index; starter unzip + gate; DISCREPANCIES.
- [x] Pin e2e8 plan digests at the base (test first, failing nothing).
- [x] M1 measurement script in scratch; table into the proof; stop if a spurious minimum diff.
- [x] `topology_audit.py` + unit tests.
- [x] Plan fields + serializer + C-1 tests.
- [x] Species wiring (optimize, push) + tests; TS/refine records + tests.
- [x] `SchedulerRun.topology_audits` + projection test; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add a radii table or a second perceiver, or pass a non-default covFactor.
- **DO NOT** change any TS gate, exclusion, reason code or TS result.
- **DO NOT** change any existing plan's `plan_sha256` or any run's `result_projection`.
- **DO NOT** re-weight Boltzmann populations by hand; drop before dedup and let `build_ensemble` work.
- **DO NOT** run engines heavier than the fake engine and GFN2 unit-size cases.

## Proof contract

- [ ] Starter byte-identity and DISCREPANCIES (requirement 1).
- [ ] C-1: pinned digests and export acceptance (requirement 2).
- [ ] M1 table (requirement 3).
- [ ] Audit, species, TS and record test outcomes with commands and exits (requirements 4–7).

## Source material

- Mission §5 R1–R8, R29, Contracts, Finding dispositions (C-1, H-3, H-4, M-2, M-3, L-3), DV rows.
- `orchestrator/species.py`, `refine.py`, `ts_ensemble.py`, `scheduler.py`, `core/run_plan_models.py`,
  `mapping/report.py`, `review/export.py` at `35175bb`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- None inside the mission (base: v0.8.0 `35175bb`).
