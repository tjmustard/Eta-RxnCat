---
id: OPR.0.9.0.8
slice: 08-pair-forming-window
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Make the TS validator's forming-distance identity check use a measured default window per forming-bond element pair (C-C unchanged; C-N and C-O pending TJ's confirmation), with no plan field, the window used recorded per bond, guards against widening, and every existing plan's validation and digest unchanged."
depends_on: [OPR.0.9.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_thermo
parent: null
hacf_touches: [src/eta_rxncat/core/ts_models.py, src/eta_rxncat/thermo/ts.py, src/eta_rxncat/review/export.py, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Forming-distance window per forming-bond element pair (TS identity)

## Intent

Make the TS validator's forming-distance identity check use a measured default window per forming-bond
element pair (C–C keeps ADR-0035's [1.90, 2.90] Å; C–N and C–O get [1.55, 2.55] Å, **pending TJ's
confirmation**), with no plan field, every existing plan's validation and digest unchanged, the window
used recorded per bond, and fixed guards against widening (mission T14; TJ Tier 5 Decision 2 "A:
Default per element pair (Rec)"; v0.10.5 red team H-1, H-2, H-3, H-5).

Context the builder needs:
- **Why:** Tier 5's forming C–N/C–O bonds are 1.68–1.83 Å at the SI TSs (N-Anti-12 1.831, UMA-optimised
  1.819; O-13 1.681; N-14 1.750; N-14′ 1.775), below the validator's 1.90 Å minimum. On UMA the identity
  is gated (ADR-0047), so these TSs fail even where the physics is right. The window is a code default
  (`core/ts_models.py:205-206`) that no plan can change (`orchestrator/scheduler.py:847-856`).
- **The change (TJ Decision 2 A, his idiom from v0.10.5 Q-K3 B):** a module-level table
  `FORMING_DISTANCE_WINDOWS_ANGSTROM` next to `TSValidationOptions` in `core/ts_models.py`, keyed by the
  sorted element pair (`("C", "N")`, `("C", "O")`), value `(min, max)` in Å. In
  `validate_transition_state` (`thermo/ts.py:158-161`), each forming bond (i, j) is checked against the
  table entry for `sorted((symbols[i], symbols[j]))`, else against
  `options.forming_distance_{min,max}_angstrom` (the global default, [1.90, 2.90] Å, unchanged).
  - Entries this slice adds: C–N [1.55, 2.55] and C–O [1.55, 2.55], marked in the code and the
    proof **"pending TJ confirmation"** until the lead records TJ's confirmation (TJ, 12-01:
    "A: Default per element pair (Rec)"; the values are resolve's proposal from the measured
    distances).
  - **X–H: not set here.** v0.10.5 measures its Faiges hydride TSs and adds the X–H entry to this
    table, with its own containment test (mission T14; v0.10.5 reuses the mechanism; one owner).
  - C–C has **no** table entry: it keeps the global default by construction.
- **Distance only (H-2):** the table changes only the distance check. The overlap (≥ 0.50), in-phase
  and mode-count checks stay global and unchanged. It does not affect UMA's proline sign or the soft
  O-TS modes (mission T14).
- **Record the window used (H-3.4):** `TSValidation` gains `forming_windows_angstrom: dict[str,
  tuple[float, float]]` and `forming_window_sources: dict[str, Literal["default", "element_pair"]]`,
  keyed `"i-j"` like `forming_distances_angstrom`. Both are omitted from the dump when every bond used
  the default (the omit-when-default pattern, `core/run_plan_models.py:867-872`), so every record and
  projection of an all-C–C run is byte-equal to today's.
- **Review export (H-1):** `review/export.py:444-450` re-judges each TS by calling the same validator,
  so it applies the same table: no per-template data path is needed. Test: a fake C–N TS at 1.80 Å
  exports `TSIdentity.passed_bool == True`, and the same Hessian with the table entry removed (a
  monkeypatched table) exports `False`.
- **Guards (H-3):**
  1. Envelope at import: every entry finite, min ≥ 1.0 Å, max ≤ 3.5 Å, max − min ≤ 1.0 Å; a test
     enforces it on the table as shipped.
  2. Containment test: each entry clears every committed reference distance for its pair by ≥ 0.10 Å
     on both sides. References are read from the pinned Tier 5 files in `tests/e2e/data/e2e9/xyz/`
     (C–O: O-13 1.681, O-Anti-10 2.163, O-Syn-11 2.159; C–N: N-14 1.750, N-14′ 1.775, N-Anti-12 1.831),
     never hand-typed.
  3. A pinned-values test asserts the table equals the values TJ confirmed; changing it fails the test,
     whose message says a change needs TJ's re-approval (H-3.5).
  4. The window source per bond is recorded (above). Slice 06's `ACCEPTANCE_RESULT.json` and Phase 3
     body show it beside the default.
- **Invariance (verified by resolve, 12-01):** every committed RunPlan **outside Tier 5** forms only
  C–C bonds: 64 forming bonds across `tests/e2e/data/e2e8/*.plan.yaml` and `tests/fixtures/v0.8.0/*/plan.json`.
  The v0.5.0 harness cases are C–C per v0.5.0 HF-2. Only the Tier 5 plans form C–O (6) and C–N (4).
  Tests: the existing TS suites' verdicts and exclusion sets are unchanged; slice 01's pinned
  `plan_sha256` test stays green; a fake all-C–C run's `result_projection` and `SchedulerRun` bytes are
  equal with and without the change.
- **Lore:** ADR-0035's amendment is PROPOSED at this replan (bond-type-neutral wording, H-5). The
  slice cites it and approves nothing.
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

**Score: 9/10.** The check is one expression (`thermo/ts.py:158-161`); the record fields follow slice
01's omit-when-default pattern; invariance is measured. Residual: TJ's confirmation of the [1.55, 2.55]
Å values, carried as "pending" until recorded.

## Mini-requirements

1. The validator uses the per-pair table for C–N/C–O forming bonds and the global default otherwise;
   overlap, phase and mode-count checks unchanged.
2. `TSValidation` records the window and its source per bond, omitted when all default; all-C–C
   records, projections and plan digests byte-equal.
3. The review export re-judges with the same table (fake C–N TS passes with it, fails without).
4. Envelope, containment (≥ 0.10 Å both sides, references read from the pinned Tier 5 files) and
   pinned-values tests pass.
5. Existing TS suites' verdicts and exclusion sets unchanged.

## 3. Implementation Plan (Task List)

- [x] Index; table + validator change + unit tests (requirement 1).
- [x] Record fields + omit-when-default + byte-equality tests (requirement 2).
- [x] Export test (requirement 3); guard tests (requirement 4).
- [x] Existing TS suites; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add a plan, binding or template field for the window (TJ chose a core default).
- **DO NOT** change C–C's window, the global defaults, or the overlap, phase or mode-count thresholds.
- **DO NOT** set an X–H entry (v0.10.5 measures and owns it).
- **DO NOT** remove "pending TJ confirmation" until the lead records TJ's confirmation.
- **DO NOT** change any existing plan's validation, digest or projection.

## Proof contract

- [x] Validator unit tests per pair and default (requirement 1).
- [x] Byte-equality and digest tests (requirement 2).
- [x] Export pass/fail test (requirement 3).
- [x] Envelope, containment and pinned-values tests (requirement 4).
- [x] Existing TS suites unchanged, with command and exit (requirement 5).

## Source material

- Mission §5 T14 and Contracts; ADR-0035, ADR-0047; v0.10.5 red team H-1, H-2, H-3, H-5 (lead relay);
  `thermo/ts.py`, `core/ts_models.py`, `review/export.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.9.0.1 (slice 01's pinned-digest test and omit pattern). Slice 05 depends on this slice.
