---
id: OPR.0.9.0.5
slice: 05-five-tier-harness
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Build one parametrized five-tier E2E harness over a table of named assertion rows with plans for every tier and engine, each tier asserting physics, topology and its summary row, proven offline to fail on mutated records."
depends_on: [OPR.0.9.0.2, OPR.0.9.0.3, OPR.0.9.0.4, OPR.0.9.0.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: [tests/e2e/five_tier.py, tests/e2e/test_e2e9_five_tier.py, "tests/e2e/data/e2e9/**", tests/unit/test_five_tier_harness.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The five-tier harness — tier table, plans and offline proof

## Intent

Build one parametrized five-tier E2E harness over a table of tier cases whose assertions are named
rows, with plans for Tiers 1–3 and 5 and the e2e8 Tier 4 plans by reference, each tier asserting its
physics, topology and summary row, proven offline to fail on mutated records (mission R17–R22; G5;
US-008, US-009; TJ Q-E1 A, Q-C7 A, Q-R1 A; red team M-1, M-8).

Context the builder needs:
- **Tier 5 form, settled (mission T16; record both inputs verbatim in the proof):**
  - PM1 FAILED on the proline sign (UMA −3.10 vs the literature +2.5), and UMA/GFN2 found no
    O-attack saddle from the SI O-Anti-10;
  - TJ then chose Decision 1 = "A: Report-only (Rec)": the proline O/N pair is reported, never gated
    (UMA and GFN2), and the dimethylamine pair stays gated on UMA in window form (PM1: −6.75 vs −3.7,
    margin met).
- **Tier table (R17):** `tests/e2e/five_tier.py`, `TierCase`/`TierAssertion` per mission §5
  Contracts (with `kind: physics|wiring`). Bounds are TJ's windows converted 1 atm → 1 M
  (Δn·RT ln 24.46 at 298.15 K) where Δn ≠ 0, the conversion written in the row; `source` cites the
  paper (and Grimme 2012 for any ΔG).
- **Plans (R18):** `tests/e2e/data/e2e9/t1.*`, `t2.*` (gas then solvation SP), `t3.*` (TS1a_n unmapped +
  TS1b_n mapped), `t4` = the e2e8 Tier 4 plans by path reference (no copy), `t5.*` from slice 02; per
  engine (GFN2, UMA). Smallest sizes PM2 allows. v0.8.0 stall budget/cap kept (M-8a). Tier 3's
  tetrazine and N4 cases stay in their v0.5.0 tests. Every plan binds offline.
- **T5 plan amendments (mission R18, T16).** This slice amends slice 02's t5 plans and keeps slice
  02's checker and binding tests green:
  - add N-14 as a fifth TS node, reported only (TJ's early row "C: Run both"); slice 06 runs it;
  - set the ensemble sizes: UMA `n_embed` 10 / `n_perturb` 10 (unchanged), GFN2 `n_embed` 5 /
    `n_perturb` 5 (PM2: GFN2 T5 searches run up to ~136 s each; TJ Q-C7 A "small sizes");
  - give the harness a per-TS-node T5 entry point, so slice 06 can run T5 on GFN2 one TS node per
    command if one command would still exceed 5400 s.
- **Assertions (R19, R22):** exactly mission R19's rows. T5 (TJ D1 A):
  - **gated on UMA:** the dimethylamine O-13 / N-14′ TS gates, with slice 08's C–N/C–O identity
    window; the dimethylamine gap < 0 in window form; spectator rings intact;
  - **reported, never gated, on UMA and GFN2:** the proline gap, span and per-node outcomes (a
    `ts_search_failed:no_reaction_mode` at O-Anti-10 is an expected reported outcome, not a failure),
    beside the literature +2.5 and 22.2 with Grimme 2012 cited; N-14 reported only;
  - **TDI/TDTS/TOF/ΔG_r as `wiring` rows,** run on whichever engine converges the proline O-TS node,
    else recorded "not computable: no O-attack TS converged" (not a failure). On GFN2 a
    `not_exergonic` refusal is reported, not failed (M-1). GFN2 window misses are reported, never
    failures (ADR-0047).
  - Report-only rows still have an offline proof (R21): a mutated record changes the reported value,
    and the row neither fails nor passes as a gate.
- **Summary (R20):** each tier runs `eta-rxncat summary` on its run and asserts its row from the
  written files.
- **Test:** `tests/e2e/test_e2e9_five_tier.py`, parametrized tier × engine, markers `e2e` + `slow` +
  `xtb`/`mlip_uma`; under `ETA_RXNCAT_ACCEPTANCE=1` a skip fails. Each tier × engine writes its
  `scheduler_run.json`, `plan.json`, `summary/` (from `eta-rxncat summary`) and a `walls.json`
  (per command and per node wall, stall count) under the candidate directory the e2e conftest
  resolves (`ETA_RXNCAT_CANDIDATE_DIR` overrides it, `tests/e2e/conftest.py:43-46`), at
  `<dir>/v0.9.0/<tier>.<engine>/`; slice 06's generator reads exactly that layout.
- **Contract facts (mission T13, from the 05–07 sweep):** values the record does not hold are derived
  by the harness as mission "Derived values (T13)" states (ΔG‡ and ΔG_r from
  `GraphNodeResult.g_hartree_by_level`; proline gap = `SelectivityResult.signed_ddG_dagger_kcal_mol`;
  dimethylamine gap = G(N-14′ TS node) − G(O-13 TS node)); windows already labelled 1 M in
  `tests/e2e/data/e2e5/*.yaml` are never re-converted; T2's cache rows read task `status` and
  `len(stage_keys)`; TDTS is node `TS_proline_O` with `template_id_used == "O_Anti_10"`; T1 reads
  slice 04's `species_conformers` (hence the dependency on 04). Stall budget and cap are code
  constants; count stalls from `SchedulerRun.stalls`.
- **Lead rulings D1–D3 = A (mission T13):** T2's ΔG_r is G(P1a_n) − G(Cp) − G(cyclopropene) from
  `g_hartree_by_level` at the gas level, and the solvated ΔG is the same at the SP level, reported
  beside it (no cycle; v0.5.0 precedent `test_e2e5_tier2_cp_cyclopropene.py:130`). Both T2 plans
  (GFN2 and UMA) add one `single_point` refine level on `xtb_subprocess` GFN2 with
  `Solvation(model="alpb", solvent="dioxane")` (TJ's Tier 2 spec; UMA refuses implicit solvent,
  `engines/_fairchem_bridge.py:163-164`). T1's "0 imaginary modes at the lowest": at each (species,
  level), the `SpeciesUnitRecord.frequency_dispositions` row whose `frequency_key` equals
  `species_conformers[...].members[lowest_index].frequency_key` has kind `kept`. Join by key, never by
  kept-row order (mission T15; a multi-level run has one conformer set per level).
- **Offline proof (R21):** `tests/unit/test_five_tier_harness.py` drives the harness machinery on a
  fake-engine plan: every assertion row fails on one mutated record, plus one physics mutation per
  tier (e.g. swapped O/N TS energies flip the T5 gap sign; a dropped conformer weight breaks T1's sum).
- No heavy run in this slice (SR-2); the E2E is collected, not executed, except under the fake engine.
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

**Score: 9/10.** Every tier's inputs exist (e2e5, e2e8, slice 02) and the assertion set is fixed.
The T5 row forms are now settled by TJ's Decision 1 = A (mission T16). Residual: the GFN2 T5 wall at
the 5+5 ensemble, unmeasured as a whole; the per-node entry point covers it.

## Mini-requirements

1. Tier table with every R19 row, unit-converted where Δn ≠ 0, conversion written.
2. Plans for every tier × engine bind offline; Tier 4 by reference.
3. One parametrized E2E test; skip fails under acceptance.
4. Each tier asserts from its own `eta-rxncat summary` output.
5. Offline proof: each row and one physics mutation per tier fail.

## 3. Implementation Plan (Task List)

- [x] Index; record PM1's verdict and TJ's Decision 1 = A verbatim.
- [x] Amend the t5 plans (N-14 node; GFN2 ensemble 5+5) and add the per-TS-node T5 entry point;
      slice 02's checker and binding tests stay green.
- [x] `five_tier.py` tier table.
- [x] Plans + binding tests.
- [x] E2E test module (collected); summary step.
- [x] Offline harness test; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** run GFN2 or UMA E2E commands (slice 06 does).
- **DO NOT** gate GFN2 on a window, or gate ΔG_r against literature.
- **DO NOT** copy the e2e8 plans; reference them.
- **DO NOT** gate the proline O/N pair (gap, span or per-node outcome) on any engine (TJ D1 A), or
  change a T5 row's form without a lead ruling.

## Proof contract

- [x] The tier table rendered (requirement 1), with PM1's verdict and TJ's Decision 1, and the
      amended t5 plans binding (N-14 node; GFN2 5+5).
- [x] Binding outcomes (requirement 2) and the collected E2E ids (requirement 3).
- [x] Offline harness results: each mutation and the row it failed (requirements 4–5).

## Source material

- Mission §5 R17–R22, Measurements (PM1), M-1, M-8; `tests/e2e/data/e2e5/`, `e2e8/`, `e2e9/`;
  v0.8.0 slice 14's Tier 4 assertions.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.2 (Tier 5 data and plans), OPR.0.9.0.3 (`eta-rxncat summary`), OPR.0.9.0.4
  (`SchedulerRun.species_conformers`, read by T1), OPR.0.9.0.8 (the per-pair forming-distance window,
  so the Tier 5 C–N/C–O TSs can pass identity). PM1 (FAIL, mission T14) and TJ's Tier 5 Decision 1
  (A: report-only, mission T16) are both in hand. This slice also writes N-14 into the t5 plans as a
  fifth TS node, reported only (TJ's early row "C: Run both"); slice 06 runs it.
