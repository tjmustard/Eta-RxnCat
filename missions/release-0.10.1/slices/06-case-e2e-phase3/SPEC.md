---
id: OPR.0.10.1.6
slice: 06-case-e2e-phase3
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Run the CPA case tutorial on UMA and the GFN2 case plan as the release's only heavy slice, commit candidates alone, build the review bundle with the case page, write the acceptance record fail-closed with the parametrized recorder, and write the Phase 3 row body from this slice's own outputs."
depends_on: [OPR.0.10.1.4, OPR.0.10.1.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_integration
parent: null
hacf_touches: [tests/e2e/acceptance_record_case.py, tests/e2e/test_case_studies.py, "docs/prd/v0.10.1/**", "tests/candidate_outputs/v0.10.1/**", "tests/unit/**", tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The CPA case heavy E2E, candidates, bundle, acceptance record and Phase 3 body

## Intent

Run the CPA case tutorial on UMA and the GFN2 case plan as the release's only heavy slice, commit the
candidates alone, build one review bundle with the case page, write
`docs/prd/v0.10.1/ACCEPTANCE_RESULT.json` fail-closed with the parametrized recorder, and write TJ's
Phase 3 row body from this slice's own outputs (mission R18–R20; G6; US-009; carry-in H-5; ADR-0027).

Context the builder needs:
- **Preconditions:** slices 04 and 05 audited; TJ's Q-V1 value applied in the plans; PM2b in
  `PM.json`. If any is missing, stop and report.
- **FIRST: apply TJ's early-row confirmations (lead scope fix 12-03; before any engine run).** TJ answered
  the early transcription row at about 06:24Z 12-03: E1 "A: All confirmed" (every printed value) and E2
  "A: Confirmed" (the four structures and their index lists). R8 refuses to gate an unconfirmed value
  (`unconfirmed_not_gated`), so in `tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml` set every
  literature row's `confirmation` that is still `unconfirmed` to `{status: confirmed, confirmed_on:
  2026-12-03, confirmation_ref: E1}`:
  - **Printed rows** (`reported`, `experimental`; L1, L2, L4, L8): `E1`. L4 (`method: figure`) and L8
    (`experimental`) are then confirmed but still never gate (R8).
  - **Derived rows, check rows included** (L3′, L4′ = ids `L3p`, `L4p`; L5–L7, L9, L10, C1, C1b, C2,
    C3): `E1` as well.
    A derived row has no printed line of its own (A1 a). What a person can confirm is its inputs, the
    `SIEnergy` printed values, which E1 covers; its arithmetic is recomputed by `case check`, not
    confirmed. So a derived row is confirmed by the confirmation of its inputs, and cites it.
  - **Q-S1 rows keep Q-S1:** L3 (`known_mismatch`) stays `confirmation_ref: Q-S1`, and only gains
    `confirmed_on: 2026-12-03` if it lacks one.
  - **E2 (structures and index lists):** `CaseStructure` and `SIEnergy` have no `confirmation` field
    (mission §5 Contracts, A1), and this slice adds none (that would be a slice 02 contract change). E2
    is recorded in this slice's PROOF and in the Phase 3 body: E2, the four XYZ sha256s and the active
    atom/forming-bond lists it confirmed.
  - Change nothing else in `case.yaml`: no value, quote, sha256, derivation or field order. The proof
    shows the diff of `case.yaml`, limited to `confirmation` blocks. Then run `eta-rxncat case check
    tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml`, which must exit 0, and commit `case.yaml`
    alone (named; scrub 0) before the first heavy run. The plans and their `plan_sha256`s are separate
    files and do not change. If `case check` fails, stop and report; never edit a value to pass.
- **Runs (R18, SR-2):** UMA first. (1) `tests/e2e/test_case_studies.py` for
  `cpa-aza-cope-falcone2021` (the tutorial's blocks on the UMA plan, with the GFN2 ALPB(toluene)
  refinement level) with `ETA_RXNCAT_ACCEPTANCE=1`, junit XML out; (2) `eta-rxncat run` on
  `plans/gfn2.plan.yaml`, then `summary` and `case compare` for the GFN2 rows. One engine per
  command, each through `hacf-host.py job run --rig eta-rxncat-hacf --ram-mb <6144 UMA | 3072 GFN2>
  -- bash -c '<host check> && <command>'` (UMA 8 GiB floor, TJ C1; GFN2 under `MemoryMax=3G`, 6 GiB
  floor). Timeouts: 2 × the summed PM2/PM2b walls of that plan's nodes (floor 900 s, ceiling 5400 s);
  the proof shows the arithmetic. A cap kill or timeout is stop-and-report. `PYTHONFAULTHANDLER=1`
  for UMA; `ETA_RXNCAT_XTB` set (else the xtb run silently skips).
- **Expected outcomes (do not tune):** K1 inside its window if the pipeline matches PM2 (26.86
  projected); K2 per T9. GFN2 TS nodes may end `ts_search_failed:wall_time_exceeded` (PM2: four
  ~1650 s parts did not converge; mission T10): record it, GFN2 rows `missing` (report-only), never
  raise `max_wall_time_s`. A UMA TS identity failure, a missing gated row, or a gated `fail` is
  reported in the Phase 3 body as it is; never change a window, threshold or plan to pass.
- **Candidates (R18, ADR-0027):** copy the outputs (`scheduler_run.json`, `summary.json` and CSVs,
  `case_comparison.json`, `comparison.csv`, junit, per-command walls) into
  `tests/candidate_outputs/v0.10.1/<case>.<engine>/`, committed in a candidates-only commit checked
  with `git show --stat`. Never read them after that commit (SR-3).
- **Bundle:** one review bundle from the UMA run with `export_scheduler_run(...,
  case_comparison=...)` and `write_review_bundle`; verify `MANIFEST.sha256`; 0 CSP violations; the
  case page present. The bundle goes in the candidates commit under `review/`.
- **Record (R19, H-5):** `tests/e2e/acceptance_record_case.py --case <id> --version 0.10.1
  <candidates_root> <out.json>` with the refusal rules of `tests/e2e/acceptance_record_v090.py`
  (missing file, gated `fail`, unknown status, command without a wall, row without a pass, bundle not
  matching its manifest → `RecordError`, nothing written). Output
  `docs/prd/v0.10.1/ACCEPTANCE_RESULT.json` with `inputs` sha256s, citations (Falcone 2021, Grimme
  2012). Unit tests for each refusal on synthetic inputs.
- **Phase 3 body (R20):** from this slice's scratch outputs and the record, before the candidates
  commit: the comparison table (eta, literature, delta, verdict); K1/K2 windows for TJ's approval with
  the T11 arithmetic; Q-V1's applied value and each TS's validation (ν, KE fraction, overlap, d(C5–C10));
  any unconfirmed transcriptions; topology records for the four structures (and T9's policy); GFN2
  values and outcomes; the ALPB(toluene) ΔΔG‡ beside 1.21; walls and peak memory. ΔG values re-cite
  Grimme 2012. Path named in the proof; the lead sends it.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
    carry no queue ids, seat addresses or home paths. No PDF, PDF file name or SI text (a `quote` is
    the one printed line holding the number).
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). `hacf-host.py job run --rig
    eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`; UMA `--ram-mb 6144` with an
    8 GiB `MemAvailable` floor (TJ C1); GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; exit 75 = busy, re-submit; a cap kill or timeout is
    stop-and-report; never lower a floor or retry larger.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them; `uv run --no-sync`.
  - **SR-5 Process:** `TMPDIR` on disk (never /tmp); every framework script with `python3`; Task 1
    `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`); `hypergraph_updater.py
    --from-diff <start> --apply` **once** after the commit (re-index first; a rerun needs `git restore
    spec/compiled/architecture.yml` and a disclosure); never edit `architecture.yml` by hand; ruff
    format oracle only `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude
    spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote; never touch older
    missions or `PRDs/`; no new dependency; never a bare `uv sync`. Commit under this machine's git
    identity ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model
    <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (version from
    `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify`. Ledger description cap
    2000 chars (compress above 1700).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in the tutorial and E2E docs;
    verified DOIs only; `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** PM2 measured every UMA step at this size (≤ 153 s per TS). Residual: B-1 and
TS-1-minor are measured only by PM2b, and the GFN2 TS outcome is expected to fail (T10).

## Mini-requirements

0. Before any run: every unconfirmed `case.yaml` literature row is confirmed (E1; Q-S1 kept), only
   `confirmation` blocks change, `case check` exits 0, and `case.yaml` is committed alone; E2 is recorded.
1. The UMA tutorial E2E and the GFN2 plan run under SR-2 with skips = 0; host checks and walls kept.
2. Candidates committed alone; bundle verified; 0 CSP violations.
3. `acceptance_record_case.py` writes the record fail-closed; refusal unit tests pass.
4. The Phase 3 row body is written from this slice's outputs.

## 3. Implementation Plan (Task List)

- [x] Index; confirmations (E1/E2) in `case.yaml`; `case check` 0; commit `case.yaml` alone.
- [x] `acceptance_record_case.py` + unit tests; commit (code).
- [ ] UMA run (host check, slot, timeout); GFN2 run; summaries and comparisons.
- [ ] Bundle + manifest check; record; Phase 3 body.
- [ ] Candidates-only commit; record commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change a window, a threshold, a plan or `max_wall_time_s` to make a row pass.
- **DO NOT** run DFT, or any engine command outside the host line.
- **DO NOT** mix candidates with any other file in a commit; never read them back.
- **DO NOT** promote anything.

## Proof contract

- [ ] The `case.yaml` confirmation diff (confirmation blocks only), `case check` exit 0, its commit sha,
  and the E2 record (requirement 0).
- [ ] Host checks, slot commands, timeouts arithmetic, walls and exit codes (requirement 1).
- [ ] `git show --stat` of the candidates commit; manifest check; CSP result (requirement 2).
- [ ] The record and the refusal tests (requirement 3).
- [ ] The Phase 3 body path and its table (requirement 4).

## Source material

- Mission §5 R18–R20, Measurements, T9–T11, SR-2; `tests/e2e/acceptance_record_v090.py`,
  `tests/e2e/test_case_studies.py`, `review/bundle.py`, the case directory.

## Intent visual

N/A (non-visual slice; the bundle's page is slice 05's).

## Status

- compiled

## Dependencies

- OPR.0.10.1.4 (case data, plans, PM.json), OPR.0.10.1.5 (tutorial, E2E, page); TJ's Q-V1 answer.
