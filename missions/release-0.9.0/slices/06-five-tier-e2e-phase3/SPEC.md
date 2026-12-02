---
id: OPR.0.9.0.6
slice: 06-five-tier-e2e-phase3
mission: release-0.9.0
status: active
stage: wip
verified: "2026-12-01 against scaffold (hyper_scope slice create)"
created: "2026-12-01"
intent: "Run the five-tier harness on GFN2 and UMA as the release's only heavy slice, commit candidates alone, build the review bundle, generate the acceptance record fail-closed, write the cited E2E doc and the Phase 3 row body from this slice's own outputs."
depends_on: [OPR.0.9.0.4, OPR.0.9.0.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: null
parent: null
hacf_touches: ["tests/candidate_outputs/v0.9.0/**", tests/e2e/acceptance_record_v090.py, tests/e2e/five_tier.py, "tests/unit/**", "docs/prd/v0.9.0/**", README.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The five-tier heavy E2E, candidates, review bundle, acceptance record and Phase 3 row

## Intent

Run the five-tier harness on GFN2 and UMA (the release's only heavy slice), commit the candidates
alone, build one review bundle with the new views, generate `ACCEPTANCE_RESULT.json` fail-closed,
write the five-tier E2E doc with its citations, and write the body of TJ's Phase 3 row from this
slice's own outputs (mission R23–R25; G6; US-010; red team M-6, M-7, M-8, L-6).

Context the builder needs:
- **Harness fix first (R35; replan T20, lead ruling 12-02 18:25Z):** the t5-gfn2 assemble stopped
  on `t5.dma_gap_negative` (`scope="uma"`): `not computable: no_energy:TS_dma_N@gfn2`.
  `evaluate_row` (`tests/e2e/five_tier.py:1517-1555`) returns `fail` on any `NotComputable` for a
  non-report, non-wiring row (`:1534-1539`) before its engine-scope check (`:1544`).
  - Fix in `evaluate_row` only: on a `NotComputable`, a row whose `engine_scope` is not `"all"` and
    is not `ev.engine` gives `not_computable` (note: the reason, and that the row is gated on its
    scope only, ADR-0047); on its gating engine it stays `fail`. Report and wiring rows unchanged.
  - Update the module docstring's "Row outcomes" paragraph to match. Every other function in
    `five_tier.py` stays byte-identical; slice 10's `ROW_FUNCTION_DIGESTS` test must still pass.
  - Unit tests in `tests/unit/test_five_tier_harness.py`, both directions on one `scope="uma"` row
    (`t5.dma_gap_negative` with no TS_dma_N energy): on GFN2 `not_computable`, on UMA `fail`. Plus:
    a report row and a wiring row keep `not_computable` on both engines, and the existing golden,
    mutation and not-computable tests are unchanged and green.
  - Commit the fix (code + tests, full oracle) before rerunning both T5 assembles. Engine runs do
    not call `evaluate_row`, so T5 UMA's engine run need not wait for it.
- **Runs (R23):** `-m "e2e and (xtb or mlip_uma)"` on `tests/e2e/test_e2e9_five_tier.py`, one tier ×
  engine per command, **Tier 5 UMA first** (M-8c), then the rest; `ETA_RXNCAT_ACCEPTANCE=1` (skips
  fail), `ETA_RXNCAT_XTB` set (without it the xtb E2E silently skips), `PYTHONFAULTHANDLER=1` for UMA,
  scratch cwd; `timeout` per command from PM2 (2 × measured, ≤ 5400).
  - **Tier 5 on GFN2** uses the 5+5 ensemble that slice 05 writes. Run it one TS node per command
    (slice 05's per-node entry point) if one command would exceed 5400 s.
  - **Every heavy command goes through the host queue** (TJ's host-queue rule, 12-01; it replaces the
    old announcements to the lead): `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb
    <N> -- bash -c '<host check> && <command>'`.
    - No `--gpu` flag.
    - The host check runs first INSIDE the slot, with the floors as in SR-2 (UMA 12 GiB; GFN2 6 GiB
      plus a MemoryMax=3G scope), and is not looped on.
    - Exit 75 means the host was busy: re-submit; it is never a verdict.
    - Record each `job run` line and its exit in the proof.
  - A cap kill, timeout or
  stall cap is stop-and-report with the output; never retry larger.
- **Candidates:** to `tests/candidate_outputs/v0.9.0/`, committed alone (check with `git show
  --stat`); never read afterwards (SR-3, ADR-0027).
- **Before the candidates commit (M-7):** from this slice's own scratch outputs, build the bundle
  (topology, conformer, mode-table views live), run the render check (lead D5 A: `review_v070.csp_gate`
  passing, `tests/e2e/review_v070.py:636` as `review_v080.py:612` uses it, plus the M12 browser smoke
  as v0.8.0 slice 16 ran it, console errors = 0, recorded), generate
  `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json` with `tests/e2e/acceptance_record_v090.py` (new, extend the
  v0.8.0 generator pattern; fail-closed; stalls counted), and draft the Phase 3 body. Say so in the
  proof.
- **E2E doc (M-6):** `docs/prd/v0.9.0/E2E_FIVE_TIER.md`: what each tier asserts, the run results from
  the record, and citations re-cited — Liu, Paton, Kim, Liang, Houk, JACS 2013, DOI
  10.1021/ja408437u; Paton et al., ACIE 2011, DOI 10.1002/anie.201103998; Cheong & Houk, JACS 2004,
  DOI 10.1021/ja0464746; Grimme 2012, DOI 10.1002/chem.201200497 (any ΔG); and any other paper a tier
  relies on per its SOURCES. Verified DOIs only.
- **Phase 3 row body (R25):** for the lead to send to TJ: Tier 5 transcription confirmations still
  open after slice 02's early row; the "minimal one-pair cycle" numbers vs literature (span, both
  gaps, beside 22.2, 2.5 and −3.7). Under TJ's Decision 1 = A (mission T16) the proline O/N pair is
  report-only on both engines: give its values and per-node outcomes, UMA's "no O-attack saddle"
  finding, and the DFT diagnostic's facts (the SI O-Anti-10 is stationary at B3LYP/6-31G(d), but its
  only imaginary mode, −61.7 cm⁻¹, is not the C–O formation: forming-bond overlap 0.33). The
  dimethylamine pair is the gated result. Also: N-14's reported values; whether the cycle wiring rows
  computed or were "not computable"; each TS identity verdict's window source (slice 08). GFN2
  reported misses;
  **every member the `gate` policy excluded across Tiers 1–5, with structures** (L-6, H-4c; lead D4 A:
  take each structure from this slice's own scratch store through the run's optimisation stage keys
  for that node, level and source id, since `TopologyAuditRecord` carries no geometry); v0.8.0
  Phase 3 notes this run can answer. ΔG values re-cite Grimme 2012.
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

**Score: 9/10.** PM1–PM3 size and de-risk the runs; the harness is proven offline in slice 05.
Residual: host contention and UMA stalls (stop-and-report, stall cap kept).

## Mini-requirements

1. Ten tier × engine runs, skips = 0, each with its host check and announcements in the proof.
2. Candidates committed alone.
3. Bundle with the three views; `csp_gate` passes and the M12 smoke records 0 console errors.
4. `ACCEPTANCE_RESULT.json` generated fail-closed from the runs.
5. `E2E_FIVE_TIER.md` with verified citations; `test_references` green.
6. Phase 3 row body in the proof, derived before the candidates commit.
7. R35 (T20): a `NotComputable` on a row outside its engine scope is `not_computable`, never
   `fail`; on its gating engine it is `fail`, as before; report and wiring rows unchanged. Tested
   both directions on a `scope="uma"` row on GFN2 and on UMA; every other `five_tier.py` function
   byte-identical (`ROW_FUNCTION_DIGESTS` green). Both T5 assembles run after the fix commit.

## 3. Implementation Plan (Task List)

- [ ] Index; PM2 timeouts into the run script; environment asserted.
- [ ] R35 `evaluate_row` scope fix + unit tests; full oracle; commit; then rerun both T5 assembles.
- [ ] Tier 5 UMA run (host check, announce, run, announce); then the other nine.
- [ ] Bundle + render check; record generator; Phase 3 body (all from scratch outputs).
- [ ] Candidates-only commit; docs + record commit; required checks; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read `tests/candidate_outputs/` after the commit, or promote anything.
- **DO NOT** run two heavy commands at once, overlap another eta heavy run, or lower a floor.
- **DO NOT** hand-edit the acceptance record.
- **DO NOT** run DFT.
- **DO NOT** change any `five_tier.py` function but `evaluate_row` (and the module docstring's
  "Row outcomes" paragraph), any row, bound or scope, or any product code, for R35.

## Proof contract

- [ ] Per-command host check, announcement, command, exit and wall (requirement 1).
- [ ] `git show --stat` of the candidates commit (requirement 2).
- [ ] Render check output and the record (requirements 3–4).
- [ ] The E2E doc citations and `test_references` (requirement 5).
- [ ] The Phase 3 row body (requirement 6).
- [ ] R35: the `evaluate_row` diff, the new tests' names and results, the `ROW_FUNCTION_DIGESTS`
  test green, the fix commit sha, and both T5 assembles' `assertions.json` statuses for
  `t5.dma_gap_negative` after it (requirement 7).

## Source material

- Mission §5 R23–R25, SR-2, Measurements (PM2), M-6, M-7, M-8, L-6; v0.8.0 slice 16
  (bundle/record/Phase 3 pattern); `tests/e2e/acceptance_record_v080.py`; R35, T20 (the
  `evaluate_row` scope fix).

## Intent visual

N/A (the bundle is checked by its render check; TJ reviews it at Phase 3).

## Status

- compiled

## Dependencies

- OPR.0.9.0.4 (views), OPR.0.9.0.5 (harness), and resolve's PM2/PM3 results.
