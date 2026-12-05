---
id: OPR.0.10.2.2
slice: 02-nhc-e2e-phase3
mission: release-0.10.2
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Apply the early-row confirmations, run the NHC tutorial on UMA and the GFN2 harness plan as the only heavy work, read TS5RR start-to-end record before judging K1, run the case TS review, commit candidates alone, build the bundle, write the acceptance record fail-closed and the Phase 3 body with the TS table and proton panel."
depends_on: [OPR.0.10.2.1, OPR.0.10.2.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_integration
parent: null
hacf_touches: [tests/e2e/data/cases/nhc-michael-wang2020/case.yaml, tests/unit/casestudy/test_nhc_case.py, "docs/prd/v0.10.2/**", "tests/candidate_outputs/v0.10.2/**"]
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
- **Replan 1 (mission R19–R21, 2026-12-05): this slice reruns from its start.** The first run (head
  `946cc86`) stopped both UMA TS nodes `stopped:dedup_capped` after their seeds passed every check: the
  ensemble built the full H-included relabelling table (1,990,656 automorphisms, cap 100,000) with nothing to
  compare. Slice 04 fixes that in `src/`; this slice starts only once slice 04 is audited. TJ (Q-H1, 12-05):
  a run that produced no value because of a bug may be rerun once the bug is fixed, with the same stop
  rules; this does not cover rerunning for a better chemistry result. The first run's scratch is evidence
  only: never reuse its store, basetemp or verdict. Start a fresh scratch directory.
- **R12 is done; do not redo it.** The confirmation blocks are committed (`cc38982` `case.yaml` alone,
  `946cc86` `test_nhc_case.py`); task 1 stays ticked. At the slice start, confirm only:
  `eta-rxncat case check …/nhc-michael-wang2020/case.yaml` exits 0, and `git diff 946cc86 -- tests/e2e/data/cases/nhc-michael-wang2020/`
  is empty apart from what an audited slice committed since. Anything else is stop-and-report.
- **R13 runs (SR-2), UMA first:**
  - `ETA_RXNCAT_ACCEPTANCE=1 PYTHONFAULTHANDLER=1 timeout 1200 uv run --no-sync pytest
    tests/e2e/test_case_studies.py -m e2e -k nhc-michael-wang2020 --basetemp <scratch> --junitxml
    <scratch>/junit.xml` inside `hacf-host.py job run --job v0102-e2e-uma --rig eta-rxncat-hacf --ram-mb 7168
    -- bash -c '<host check> && <command>'` (timeout floor 900 s; the first run's wall was 949 s). **`-m e2e`
    is required:** pyproject `addopts` deselects the e2e marker, so the command without it collects nothing
    (the first run's deviation 1; v0.10.1 slice 06 did the same);
  - **memory:** the reservation stays `--ram-mb 7168` (the first run peaked at 6,782 MiB, before the dedup
    step). Record the post-fix peak RSS (`/usr/bin/time -v` or the slot's record). A peak above 7,168 MiB is
    disclosed and stop-and-report, even if the run finished; never retry larger without a lead ruling;
  - then the GFN2 plan: `eta-rxncat run plans/gfn2.plan.yaml` + `summary` + `case compare` with **both**
    summaries (a v0.10.1 field note), under `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, `--ram-mb 4096`, `timeout 5400`, `ETA_RXNCAT_XTB` set. Expected: GFN2 TS rows
    `missing` (`wall_time_exceeded` or `seed:ts_search_failed:no_reaction_mode`), report-only (L-8);
  - **stop rule (H-1 (3)), and its order:** read TS5RR's start → end record (R14) **before** judging K1. A K1
    `fail`, or H86 ending on O69, is stop-and-report to the lead: a finding, never tuned, never re-run for a
    better outcome. Expected (do not tune): H86 on N85 in both TSs, K1 `pass` near PM2's +3.55. **The E2E
    judges K1 itself and its junit and log carry the verdict** (the first run's order slipped this way). So:
    after the UMA job exits, record only its exit code and peak RSS; do **not** open the junit, the pytest
    log, `summary.json` or any comparison output; run `case_ts_review.py` (R14) on the kept store and read and
    record TS5RR's and TS5SS's start → end rows in the proof; only then open the junit/log for the pass/skip
    counts and K1. A new `dedup_capped` (or any other stop on a TS node) is stop-and-report, never a rerun;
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

**Score: 9/10.** Size, walls and memory are measured (PM2: 176 / 215 s TS searches, 0.51 GB VRAM; the first
scheduler run: 949 s wall, 6,782 MiB peak RSS before the dedup step). The first run settled H-1's main risk:
both TS seeds converged with H86 on N85 (TS5RR O69–H86 1.089 → 1.693 Å, N85–H86 1.382 → 1.039 Å, PM2's ends).
Residuals: a post-fix path the first run never reached (members, refine single points, selectivity), and the
memory margin (386 MiB). The stop rules turn either into a report, never a tuned pass.

## Mini-requirements

1. Early row applied to confirmation blocks only (done, `cc38982` / `946cc86`); `case check` exits 0 at the
   rerun's start.
2. UMA tutorial E2E (`-m e2e`) and GFN2 plan run through the host line with skips = 0; UMA peak RSS recorded
   and ≤ 7,168 MiB.
3. TS5RR's start → end record read and recorded before the junit/log is opened; a K1 fail, O-bound H86 or a
   TS node stop stops the slice.
4. `ts_review.json` with ν, modes, G-2 records and failed-unit rows.
5. Candidates committed alone; bundle with the case page; `ACCEPTANCE_RESULT.json` fail-closed.
6. The Phase 3 body with the TS table and the labelled proton panel.

## 3. Implementation Plan (Task List)

- [x] Index; apply the early row; `case check`; commit `case.yaml`; update the pinned finding list.
- [x] Rerun start (replan 1): slice 04 audited; `case check` exit 0; fresh scratch; index.
- [x] UMA E2E via the host line; exit and peak RSS only; TS review; read TS5RR's record; then judge K1 (or stop).
- [x] GFN2 plan via the host line; `case compare` with both summaries.
- [x] TS review on both runs.
- [x] Candidates (junit hostname replaced) committed alone; bundle; acceptance record.
- [x] Phase 3 body; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change a value, quote, index, plan or tolerance after a run; a surprise is stop-and-report.
- **DO NOT** re-run a heavy job to change a TS outcome (H-1).
- **DO NOT** gate any GFN2, ALPB, barrier or ΔΔE row; do not window K1.
- **DO NOT** write "UMA reproduces the paper's sign", "as the paper does" or "the full pipeline".
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`; never promote; no `--gpu`; no DFT.

## Proof contract

- [ ] The early-row commits (`cc38982`, `946cc86`) and `case check` exit 0 at the rerun's start (requirement 1).
- [ ] Each `job run` line, its exit, the UMA peak RSS and the E2E's pass/skip counts (requirement 2).
- [ ] TS5RR's start → end record quoted beside K1's verdict, with the order (record read, then junit) stated
      (requirement 3).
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

- OPR.0.10.2.1 (audited); OPR.0.10.2.4 (audited) before the rerun. External: TJ's early transcription row
  (answered, 2026-12-05, E1).
