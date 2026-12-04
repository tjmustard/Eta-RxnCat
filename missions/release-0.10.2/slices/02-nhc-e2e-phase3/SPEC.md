---
id: OPR.0.10.2.2
slice: 02-nhc-e2e-phase3
mission: release-0.10.2
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Apply the early-row confirmations, run the NHC tutorial on UMA and the GFN2 harness plan as the only heavy work, read TS5RR start-to-end record before judging K1, run the case TS review, commit candidates alone, build the bundle, write the acceptance record fail-closed and the Phase 3 body with the TS table and proton panel."
depends_on: [OPR.0.10.2.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_integration
parent: null
hacf_touches: [tests/e2e/data/cases/nhc-michael-wang2020/case.yaml, tests/unit/casestudy/test_nhc_case.py, "docs/prd/v0.10.2/**", "tests/candidate_outputs/v0.10.2/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The NHC heavy E2E, TS review and Phase 3 body (the record slice)

## Intent

Apply TJ's early-row answer to the case's confirmation blocks, then run the NHC tutorial on UMA through the
parametrized case E2E and the GFN2 harness plan as the release's only heavy work, read TS5RR's start → end
record before judging K1, run the case TS review, commit candidates alone, build the review bundle, write
the acceptance record fail-closed and write TJ's Phase 3 body with the Q-C8 TS table and the labelled
proton panel (mission R12–R16; G2; US-003; red team H-1 (3, 4), M-4, L-8; Q-E5 A). This slice is audited
before TJ's wait (ADR-0027).

Context the builder needs:
- **R12 first, offline:** apply TJ's early-row answer to `confirmation` blocks only (`status`,
  `confirmed_on`, `confirmation_ref` = the early row's id such as `E1`, never a queue id); never change a
  value, quote or index. `eta-rxncat case check …/nhc-michael-wang2020/case.yaml` then exits 0 (resolve
  measured `[]` with L2 confirmed). Commit `case.yaml` alone, then update `test_nhc_case.py`'s pinned
  finding list in the same or the next commit, before any engine run. If the early row is unanswered, or TJ
  rejects a value, stop and report.
- **R13 runs (SR-2), UMA first:**
  - `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout 1200 uv run --no-sync pytest
    tests/e2e/test_case_studies.py -k nhc-michael-wang2020 --basetemp <scratch> --junitxml <scratch>/junit.xml`
    inside `hacf-host.py job run --job v0102-e2e-uma --rig eta-rxncat-hacf --ram-mb 7168 -- bash -c '<host
    check> && <command>'` (timeout floor 900 s; PM2's slot walls were 27 + 25 + 197 + 236 s);
  - then the GFN2 plan: `eta-rxncat run plans/gfn2.plan.yaml` + `summary` + `case compare` with **both**
    summaries (a v0.10.1 field note), under `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, `--ram-mb 4096`, `timeout 5400`, `ETA_RXNCAT_XTB` set. Expected: GFN2 TS rows
    `missing` (`wall_time_exceeded` or `seed:ts_search_failed:no_reaction_mode`), report-only (L-8);
  - **stop rule (H-1 (3)):** read TS5RR's start → end record (R14) **before** judging K1. A K1 `fail`, or
    H86 ending on O69, is stop-and-report to the lead: a finding, never tuned, never re-run for a better
    outcome. Expected (do not tune): H86 on N85 in both TSs, K1 `pass` near PM2's +3.55;
  - exit 75 or 3 = re-submit, never a verdict (3 also wakes the lead); a timeout, cap kill or OOM is
    stop-and-report.
- **R14 TS review:** `python3 tests/e2e/case_ts_review.py` (with the venv) on the UMA run's plan, scheduler
  record and kept store, and on the GFN2 run (failed units listed with reasons) → `ts_review.json`, xyz and
  mode files. Each UMA TS row carries ν, the bond-distance changes along the mode (0-based), the xyz/mode
  paths, G-2's start → end audit, the O69–H86 / N85–H86 / C3–C71 distances at start and end and H86's mode
  KE share.
- **R15 candidates, bundle, record:** candidates to `tests/candidate_outputs/v0.10.2/nhc-michael-wang2020.<engine>/`
  (including `ts_review/`), committed alone; replace the junit `hostname` attribute before committing. One
  review bundle with the case page (`review/bundle.py` case section); verify its manifest.
  `acceptance_record_case.py --case nhc-michael-wang2020 --version 0.10.2` →
  `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`, fail-closed (skips = 0).
- **R16 Phase 3 body** (scratch; the lead sends it to the advisor, who builds TJ's page), from this
  slice's own outputs only:
  - each TS (Q-C8): id, ν, mode count, bond-distance changes along the mode, xyz + mode paths, G-2's record,
    an empty confirm/reject column; GFN2 TSs labelled "expected `missing`" with their failure reasons;
  - M4 and R2: lowest frequencies, topology audit;
  - the comparison table (K1, K3, K4, K1g, K3g) with the literature beside it; the C2 known mismatch in the
    L-3 wording; K1 named "UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in both)";
  - **the proton panel (Q-E5 A, H-1 (4)), clearly labelled:** both geometries (SI start and eta's relaxed
    TS5RR; TS5SS for contrast), O69–H86 / N85–H86 / C3–C71 at each, the UMA relaxation split (TS5RR −8.91
    vs TS5SS −4.44 kcal/mol, PM.json), PM1's ΔΔE‡ −1.06 at the SI geometries and the caveat that PM1's
    thermal term is evaluated at non-stationary points (TS max force 0.020 / 0.021 Eh/bohr);
  - TJ's 12-04 seed lines as "unsure, provisional"; every ΔG re-cites Grimme 2012.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; placeholders in proofs; no
    queue ids, seat addresses or home paths in commits; no PDF names or SI prose.
  - **SR-2 Heavy runs:** `python3 <rig spec>/bin/hacf-host.py job run --job <name>
    --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`, host check first and blocking
    inside the slot. UMA `--ram-mb 7168` (8 GiB floor); GFN2 `--ram-mb 4096` + `MemoryMax=3G` scope (6 GiB
    floor); CPU suites `--ram-mb 4096`. **No `--gpu`.** `--wait-s` ≤ 3600. **Exit 75 (queue) or 3 (in-slot
    hostcheck refusal) means re-submit, never a verdict; a chain also re-submits on 3 and wakes the lead.**
    A timeout, cap kill or OOM is stop-and-report; never retry larger, never lower a floor. `TMPDIR` on disk;
    `PYTHONFAULTHANDLER=1` for UMA; `ETA_RXNCAT_XTB` set. Record each `job run` line and exit in the proof; a
    background run ends with a wake to the lead.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; commit candidates alone;
    only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; doc claims derived from records; SI 0-based indices;
    `uv run --no-sync` in the main checkout.
  - **SR-5 Process:** as slice 01 (index first; updater once; named-file staging; the two footer lines; no
    `--no-verify` / `--amend`; no push, tag or promote).
  - **SR-6 Citations:** Grimme 2012 on every ΔG; verified DOIs only.
  - **SR-7 Clean room:** never open Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** Size, walls and memory are measured (PM2: 176 / 215 s TS searches, 0.51 GB VRAM, 5.14 GiB
peak RSS). The residual is H-1: the scheduler path at `d3df4ca` may not reproduce the standalone runner's
proton move. The stop rule turns that into a report, never a tuned pass.

## Mini-requirements

1. Early row applied to confirmation blocks only; `case check` exits 0; `case.yaml` committed alone first.
2. UMA tutorial E2E and GFN2 plan run through the host line with skips = 0.
3. TS5RR's start → end record read before K1; a K1 fail or O-bound H86 stops the slice.
4. `ts_review.json` with ν, modes, G-2 records and failed-unit rows.
5. Candidates committed alone; bundle with the case page; `ACCEPTANCE_RESULT.json` fail-closed.
6. The Phase 3 body with the TS table and the labelled proton panel.

## 3. Implementation Plan (Task List)

- [ ] Index; apply the early row; `case check`; commit `case.yaml`; update the pinned finding list.
- [ ] UMA E2E via the host line; read TS5RR's record; judge K1 (or stop).
- [ ] GFN2 plan via the host line; `case compare` with both summaries.
- [ ] TS review on both runs.
- [ ] Candidates (junit hostname replaced) committed alone; bundle; acceptance record.
- [ ] Phase 3 body; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change a value, quote, index, plan or tolerance after a run; a surprise is stop-and-report.
- **DO NOT** re-run a heavy job to change a TS outcome (H-1).
- **DO NOT** gate any GFN2, ALPB, barrier or ΔΔE row; do not window K1.
- **DO NOT** write "UMA reproduces the paper's sign", "as the paper does" or "the full pipeline".
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`; never promote; no `--gpu`; no DFT.

## Proof contract

- [ ] The early-row diff (confirmation blocks only) and `case check` exit 0 (requirement 1).
- [ ] Each `job run` line, its exit and the E2E's pass/skip counts (requirement 2).
- [ ] TS5RR's start → end record quoted beside K1's verdict (requirement 3).
- [ ] `ts_review.json` path and its row list (requirement 4).
- [ ] Candidate commit sha, bundle manifest check, `ACCEPTANCE_RESULT.json` (requirement 5).
- [ ] The Phase 3 body's path (requirement 6).

## Source material

- Mission §5 R12–R16, Comparisons, Finding dispositions (H-1), Slice rules; slice 01's case, tools and PM.json;
  `tests/e2e/test_case_studies.py`, `tests/e2e/acceptance_record_case.py`, `src/eta_rxncat/review/bundle.py`;
  the v0.10.1 slice 06 field notes (junit hostname, both summaries to `case compare`).

## Intent visual

N/A (non-visual slice; the Phase 3 page is the advisor's).

## Status

- compiled

## Dependencies

- OPR.0.10.2.1 (audited). External: TJ's early transcription row answered.
