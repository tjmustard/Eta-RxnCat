# PROOF - OPR.0.10.2.1 The NHC case data, test-side tools and tutorial (offline)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All items are in `proof/01-execute.md` (builder evidence, not a QA verdict).

| Proof contract item | Section |
|---|---|
| Transcription sha256s vs the pins, command lines | Requirement 1 |
| `case check` stdout, stderr, exit code | Requirement 2 |
| M1 table and bind-test outcome | Requirement 3 |
| PM.json sources, CPA byte-equal command, both sha256s | Requirement 4 |
| `case_ts_review.py` offline test, `mode_unavailable` and failed-unit rows | Requirement 5 |
| Unit results and CPU suite counts with the `job run` line and exits | Requirements 6-7 |
| The early row body's path | Requirement 8 |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: case check lists exactly known_mismatch_unconfirmed L2; CPA PM.json re-derived byte-equal; both numpy forks exit 0
- proof/02-qa.md - qa PASS: independent R6 re-transcription equals all pins; case check exactly known_mismatch_unconfirmed L2; CPA and NHC PM.json re-derive byte-equal; both CPU suites exit 0

## Residue / caveats

- No engine was run. The UMA run, the TS review and Phase 3 are slice 02's.
- `case check` exits 1 until the person confirms L2 (R-1); every literature row is `unconfirmed`.
- The main-checkout suite count includes the untracked `tests/test_hacf_readme.py`.
- The updater marked ADR-0091 stale (impact); it is not approved or edited here.
- The points for the auditor to rule on are listed at the end of `proof/01-execute.md`.
