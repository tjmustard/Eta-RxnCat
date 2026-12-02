---
id: OPR.0.9.0.4
slice: 04-bundle-views
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Add optional topology and conformer sections to RunData v1 and render topology, conformer and frequency mode tables in the review bundle under the unchanged CSP with no new JS and no spectrum plot."
depends_on: [OPR.0.9.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_review
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/bundle.py, "src/eta_rxncat/review/templates/**", "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: RunData topology and conformer sections; topology, conformer and frequency mode-table views

## Intent

Add optional `topology` and `conformers` sections to RunData v1 and render three Python-built tables
in the review bundle — topology per structure, conformers per species, and the frequency mode table —
under the unchanged CSP with no new JS (mission R11, R12; G3; US-007; TJ Q-C5 B narrowed by Q-R2 C;
red team H-5, L-2).

Context the builder needs:
- **RunData (R11, ADR-0049):** optional `topology: list[TopologyEntry]` and `conformers:
  list[ConformerSet]` per mission §5 Contracts; `SCHEMA_VERSION` stays 1 (`review/run_data.py:44`);
  `read_run_data` (`:953`, lenient via `_lenient_model` `:933`) reads committed v0.7.0 and v0.8.0
  documents unchanged (tests on real committed documents). Export fills `topology` from
  `SchedulerRun.topology_audits` and `conformers` **only** from the new
  `SchedulerRun.species_conformers` (below); the exporter never re-derives thermochemistry.
- **Record at the source (replan, mission T12, lead ruling A):** add `SchedulerRun.species_conformers`
  with `SpeciesConformerRecord`, `ConformerMemberRecord` and `DroppedConformerRecord` exactly as mission
  §5 Contracts names them, in `core/run_plan_models.py`. The scheduler writes one record per
  `SpeciesUnitRecord`, where it appends that unit (`orchestrator/scheduler.py:744`), from the
  `SpeciesResult` `run_species` already returns (`ensemble`: records, `boltzmann_weights`,
  `lowest_index`, `ensemble_gibbs_hartree`, `temperature_k`; `dropped`: `(source_id, reason)`).
  **Fix round (audit FAIL U1, mission T15):** `ConformerMemberRecord` gains `frequency_key` (mission
  §5 Contracts). `orchestrator/species.py` exposes the runner's existing `freq_key` dict (`:910`; kept
  records' `source_ids` → frequency stage key, set at `:928-933`) additively as
  `SpeciesResult.frequency_keys`. This is in-memory only; no result, key or record of the runner
  changes. The scheduler copies `frequency_keys[tuple(record.source_ids)]` into each member. Digest and projection neutrality (mission R29, C-1): add
  the field to `_omit_empty_review_lists` (`core/run_plan_models.py:867-872`); it stays out of
  `result_projection` (`orchestrator/scheduler.py:156-161`, an allowlist). Tests: every pinned e2e8
  `plan_sha256` unchanged (slice 01's pin test stays green); a fake-engine run's `result_projection` is
  byte-equal with and without the new field; a record without the field round-trips byte-equal; the
  recorded weights equal the runner's `ConformerEnsemble.boltzmann_weights` for the same run.
- **Topology view:** per structure, changed bonds named by symbol+index with kind and distances;
  allowed changes marked; intact structures summarised in one line each.
- **Conformer view:** per species and level, members with `g_rel_kcal_mol`, `boltzmann_weight` and
  disposition (`kept`, or the dropped `reason_code` incl. `topology_changed:*`), at the recorded
  `temperature_k`. These are quasi-RRHO free energies: the page cites Grimme 2012, DOI
  10.1002/chem.201200497, wherever g_rel or weights appear. A record written before this change
  (the v0.8.0 fixtures) has no `species_conformers`: the view shows "weights not recorded" for it,
  never an error, and the RunData section sets `weights_recorded_bool: false`.
- **Frequency mode table (Q-R2 C, H-5):** columns index, frequency (cm⁻¹), imaginary yes/no, and a
  link to the existing v0.7.0 mode animation (`review/assets/eta-view.js:495`); built from
  `FrequencyCompleted.frequencies_cm1` (`review/run_data.py:402`, `FrequencyEntry` alias `:427`); for
  the **lowest member of each species and each chosen TS** only. **No spectrum, no stick plot, no
  intensities.** No new RunData field for it. **Fix round (audit FAIL U1, U2; mission T15):**
  - **Selection by key:** a species' row is chosen per (species, **level**) by
    `species_conformers[...].members[lowest_index].frequency_key`, never by kept-row order. A
    multi-level run (e.g. the committed v0.8.0 `dft_ts1a_n` shape, species units at `uma` and
    `m062x`) has one conformer set per level.
  - **Every species:** products and other non-TS-reactant species get their lowest member's row too.
    The export adds any such row missing from the existing RunData `frequencies` list (no new RunData
    field), selected by the same key.
  - A record without `species_conformers` (pre-change) shows species mode rows only where the old
    path had them, labelled "weights not recorded".
- **CSP and budget:** `CONTENT_SECURITY_POLICY` (`review/bundle.py:44-47`) unchanged; no new JS in
  `eta-view.js` (no 3Dmol bond highlight, L-2); stay inside `ExportBudgetError` (`review/export.py:118`)
  on the largest committed record. A render check (0 CSP violations, the M12-style check v0.8.0 used)
  runs on a fake-engine bundle here; slice 06 repeats it on the real bundle.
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

**Score: 9/10.** Topology and mode data already exist in the records. The conformer data is
recorded at its source (mission T12) from a `ConformerEnsemble` the runner already builds, using slice
01's omit-when-empty pattern. The views are Python-rendered like the existing tables. Residual: export
budget on the largest bundle (measured).

## Mini-requirements

1. RunData sections added, optional, version 1; v0.7.0 and v0.8.0 documents read unchanged.
2. Topology, conformer and mode tables render from a fake-engine run; mode table limited to lowest
   member per species and chosen TSs; no plot.
3. CSP string unchanged; no new JS; render check 0 violations.
4. Export stays within budget on the largest committed record.
5. `SchedulerRun.species_conformers` recorded by the scheduler from the runner's ensemble; omitted
   when empty; outside `result_projection`; pinned plan digests and fake-run projections unchanged;
   recorded weights equal the runner's; a pre-change record shows "weights not recorded".
6. Fix round (mission T15):
   - each `ConformerMemberRecord` carries the `frequency_key` of its kept row, equal to the runner's
     `freq_key` for its `source_ids`;
   - mode rows are selected per (species, level) by `members[lowest_index].frequency_key`;
   - every species, including products, gets its lowest member's mode row;
   - tests cover `lowest_index != 0`, a two-level run (one set per level, each row from its own
     level), and a product species that is not a TS reactant;
   - the field stays digest- and projection-neutral.

## 3. Implementation Plan (Task List)

- [ ] Fix round: `SpeciesResult.frequency_keys` + `ConformerMemberRecord.frequency_key` + key-based
      mode-row selection per (species, level) + product rows + the three new tests (requirement 6).

- [x] Index; `species_conformers` models + scheduler write + neutrality tests (requirement 5).
- [x] RunData models + reader compatibility tests.
- [x] Export fill from records (conformers only from `species_conformers`).
- [x] Three views + render check.
- [x] Budget check; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** plot a spectrum or stick plot, or show intensities.
- **DO NOT** change the CSP or add JS or a charting library.
- **DO NOT** bump RunData's schema version.
- **DO NOT** re-derive thermochemistry or weights in the exporter (mission T12, option B rejected).
- **DO NOT** change `orchestrator/species.py`'s results, keys or records, any plan digest or any
  `result_projection` (the fix round's `SpeciesResult.frequency_keys` is additive and in-memory only).
- **DO NOT** pair a member with a frequency row by order or by position in a list (mission T15).

## Proof contract

- [x] Reader compatibility on committed v0.7.0/v0.8.0 documents (requirement 1).
- [x] Rendered table excerpts from a fake-engine bundle (requirement 2).
- [x] CSP diff (none) and render check output (requirement 3).
- [x] Budget measurement (requirement 4).
- [x] Neutrality and fidelity tests for `species_conformers`, plus the "weights not recorded"
      rendering of a v0.8.0 fixture (requirement 5).
- [ ] Fix round: the key-join tests (`lowest_index != 0`, two levels, a product species), the record
      neutrality tests re-run, and a bundle excerpt showing a product's mode row (requirement 6).

## Source material

- Mission §5 R11, R12, Contracts, H-5, L-2; TJ Q-C5 B, Q-R2 C; `review/run_data.py`, `export.py`,
  `bundle.py`, `assets/eta-view.js`.

## Intent visual

The bundle gains three tables per run page: Topology (structure → changed bonds), Conformers
(species → members, weights), Modes (structure → index, cm⁻¹, imaginary, animate link).

## Status

- compiled

## Dependencies

- OPR.0.9.0.1 (`topology_audits`, species dispositions).
