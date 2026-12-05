---
id: OPR.0.10.3.4
slice: 04-ru-e2e-phase3
mission: release-0.10.3
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "Apply TJ's early-row confirmations, run the Ru tutorial on UMA and the GFN2 harness plan as the release's only heavy work, write each TS's start-to-end record before reading any gate, run the case TS review, and commit the candidates, bundle, fail-closed acceptance record and Phase 3 body."
depends_on: [OPR.0.10.3.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_integration
parent: null
hacf_touches: [tests/e2e/data/cases/ru-metathesis-martinez2022/case.yaml, tests/unit/casestudy/test_ru_case.py, "docs/prd/v0.10.3/**", "tests/candidate_outputs/v0.10.3/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Ru heavy E2E, TS review and the Phase 3 body (the record slice)

## Intent

Apply TJ's early-row answers, then run the Ru tutorial on UMA and the GFN2 harness plan as the only heavy work of
the release, read each TS's start → end record before any gate, run the case TS review, and commit the candidates,
the bundle, the fail-closed acceptance record and the Phase 3 body for TJ (mission R15–R18; ADR-0027).

Context the builder needs:
- **R15 first, offline:** the early row's answers go into `confirmation` blocks only (never a value, quote or index);
  `eta-rxncat case check` exits 0; commit `case.yaml` (and `test_ru_case.py`'s committed-state assertion) alone
  before any engine run. Unanswered → stop and report.
- **Runs (SR-2).** UMA first: `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout --signal=ABRT
  --kill-after=30 <T> uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k ru-metathesis-martinez2022 -v
  -rs -p no:cacheprovider --basetemp=<scratch>/uma-basetemp --junitxml=<scratch>/uma-junit.xml`, pytest output to its
  own file, under `/usr/bin/time -v`. `<T>` = 2 × (H-5's slot wall + 2 × 270 s for TS_trans and the minimum + 3 ×
  35 s FD Hessians), floor 1800 s (resolve's figure: 2 × (500 + 540 + 105) s ≈ 2400 s). Reservation: `--ram-mb 7168` (max(7168, H-5's 5,271 MiB + 1 GiB); PM1 peaked at 6,814 MiB). Then GFN2: `eta-rxncat run
  plans/gfn2.plan.yaml` + `summary` + `case compare` (with both summaries) in `systemd-run --user --scope -p
  MemoryMax=3G -p MemorySwapMax=0`, timeout 5400 s, `--ram-mb 4096`, `ETA_RXNCAT_XTB` set; check the GFN2 rows
  ran (and that the UMA run's `gfn2_alpb_toluene` refine rows ran).
- **The order (v0.10.2's slip, lead ruling 5).** After the UMA job read only its exit, wall and peak RSS. Then
  `case_ts_review.py` on a copy of the kept store, and write each TS's start → end record to scratch with a
  timestamp: C1–C94, C1–C95, Ru0–C94, Ru0–C95, Ru0–S73, N75–H79, Ru0–H79, ν, the reaction overlap, the threshold
  (0.35), the highest non-reaction overlap. Only then read the junit, the pytest log, the summary and the comparison.
- **Stop rules (never tune, never re-run to change an outcome):** int4atrans fails to converge, keeps an imaginary
  mode, loses ethene (Ru–C94/95 and C94–C95 vs the SI's) or moves H79 from N75 to Ru on UMA (H-3); a TS fails identity
  at 0.35; the two-sided rule (0.35 ≥ 0.05 below the reaction overlap and ≥ 0.03 above the highest non-reaction
  overlap, at each E2E TS) breaks (H-2); K1, K2 or K5 `missing` or `fail`; peak RSS above the reservation (L-3);
  a timeout, cap kill or OOM. Each is stop-and-report to the lead. Exit 75 or 3 is a re-submit (3 also wakes the lead).
- **Expected (do not tune):** K1 and K5 positive (cis above trans); K2 inside [14.4, 20.0] (H-5's relaxed TS_cis and
  PM2's TS_trans suggest a relaxed ΔΔE‡ near +2.4 kcal/mol and a relaxed ΔΔG‡ near +5.4, mixed `cbd0671` / `e946532` sources); the GFN2 TS rows `missing` (labelled so ahead of the run,
  H-3 (4)); GFN2 int4atrans may move N–H to Ru (record-only metal audit keeps it; K2g/K3g are not defined).
- **TS review, candidates, bundle, record (R17):** as v0.10.2 slice 02: candidates to
  `tests/candidate_outputs/v0.10.3/<case>.<engine>/` with `ts_review/`, committed alone; junit `hostname` replaced;
  one bundle with the case page, manifest verified; `acceptance_record_case.py --case ru-metathesis-martinez2022
  --version 0.10.3` → `docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`, fail-closed.
- **Phase 3 body (R18)** from this slice's own scratch outputs, per mission R18 (Q-C8 columns, the identity margins,
  the N75–H79 track, PM1 forces, node E in plain words with both definitions, the E2E ΔE‡ beside L6, the vertical
  S–T gaps, TJ's seed lines and by-eye check labelled). Every ΔG cites Grimme 2012.
- **Ledger.** Node `eta_rxncat_integration`. Not `architecture.yml` in touches.
- **Seat rules:** mission §5 SR-1…SR-7 are normative.

## 1. The Confidence Mandate

**Score: 9/10.** H-5 ran TS_cis through this very pipeline path at `cbd0671` (converged, 161 steps, ν −346.5 cm⁻¹, overlap 0.519), the plans bind, and the
UMA E2E of v0.10.2 ran a 104-atom pair under the same reservation. Residual: the E2E is a new trajectory for
TS_trans and the minimum on this code, read under the stop rules.

## Mini-requirements

1. R15 applied and committed alone; `case check` exits 0 before any engine run.
2. UMA E2E and GFN2 plan run with skips = 0; every `job run` line and exit recorded.
3. Each TS's start → end record written before any gate is read; every stop rule checked and named.
4. K1, K2, K5 present and `pass`, or stop-and-report.
5. TS review, candidates (committed alone), bundle, `ACCEPTANCE_RESULT.json` fail-closed.
6. The Phase 3 body written for the lead.

## 3. Implementation Plan (Task List)

- [ ] Index; progress `executing`; R15 and its commit.
- [ ] UMA job; exit/wall/RSS only; TS review; start → end records; then the rest.
- [ ] GFN2 job; its review.
- [ ] Candidates commit; bundle; acceptance record; Phase 3 body; scrub; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change a value, threshold, window, step budget or plan to make a row pass; never re-run to change an
  outcome.
- **DO NOT** read the junit, summary or comparison before the start → end records exist.
- **DO NOT** pass `--gpu`; never lower a floor; never retry larger after a cap kill.
- **DO NOT** promote; never read `spec/archive/` or `tests/candidate_outputs/` (write only); never open Eta_Scripts/nMap.

## Proof contract

- [ ] R15 commit sha; `case check` exit 0.
- [ ] Each `job run` line, exit, wall, peak RSS; host check output; GFN2 rows ran.
- [ ] The start → end record table with its timestamp, before the K-row table.
- [ ] K1, K2, K5 values and verdicts; the two-sided margins per TS.
- [ ] Candidates commit (alone); bundle manifest; `ACCEPTANCE_RESULT.json` fail-closed.
- [ ] Phase 3 body path; ruff, ruff format oracle, mypy, pytest (counts, skips), scrub: commands and exits.

## Source material

- Mission SPEC §5 (R15–R18, comparisons, M-R4), `missions/release-0.10.2/slices/02-nhc-e2e-phase3/` (the shape),
  `tests/e2e/case_ts_review.py`, `tests/e2e/acceptance_record_case.py`.

## Intent visual

N/A (non-visual slice; the Phase 3 page is built by the advisor from this slice's body).

## Status

- compiled

## Dependencies

- OPR.0.10.3.3 (audited) and TJ's early transcription row.
