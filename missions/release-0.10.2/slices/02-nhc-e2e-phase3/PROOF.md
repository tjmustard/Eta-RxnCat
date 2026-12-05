# PROOF - OPR.0.10.2.2 The NHC heavy E2E, TS review and Phase 3 body (the record slice)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

- **Requirement 1** (the early-row commits, `case check` exit 0 at the rerun's start):
  proof/01-execute.md §1; the auditor's re-check is in the QA proof.
- **Requirement 2** (`job run` lines and exits, UMA peak RSS, pass/skip counts): proof/01-execute.md §2;
  the QA proof confirms the slot records.
- **Requirement 3** (TS5RR's start → end record beside K1, record read before the junit):
  proof/01-execute.md §3; the QA proof confirms the order from file access times.
- **Requirement 4** (`ts_review.json` path and rows): proof/01-execute.md §4.
- **Requirement 5** (candidate sha, bundle manifest, acceptance record): proof/01-execute.md §6; the QA
  proof rebuilds the candidates by hash and regenerates the record byte-equal.
- **Requirement 6** (Phase 3 body path): proof/01-execute.md §7 and proof/03-execute.md (iteration 2,
  K4 label); the QA proof gives the sha256 as judged.

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: UMA E2E 1 passed 0 skipped, peak 6798 MiB, K1 sign pass +3.48 read after TS5RR record; GFN2 actuals differ from L-8, report-only; suite 5198 passed
- proof/03-execute.md - guard CLEAR: fix iteration 2: K4 relabelled as a ddG-dagger with UMA qRRHO (Grimme 2012) in the Phase 3 body; no run, no number changed
- proof/04-qa.md - qa PASS: QA PASS iter 2: K1 +3.476 re-derived, 43 candidates hash-equal, record byte-equal and fail-closed, suites 5197/1 + 5194/4, K4 label fixed

## Residue / caveats

- Slice 03 carries three items, recorded in the NOTES field notes and the lead's notes:
  - the CHANGELOG's GFN2 expected-vs-actual line;
  - the tutorial's GFN2 wording ("expected not to converge"; TS5RR converged);
  - the tutorial's K4 "single-point ΔΔE" label at line 213.
- `case_ts_review.py`'s `not_run` branch is still not exercised by a run.
- TJ's TS marks and the promotion choice are pending on his Phase 3 page. Nothing is promoted.
