# PROOF - OPR.0.10.0.10 CREST provisioning, options and cache

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | evidence under `proof/` | state |
|---|---|---|
| Options and validation tests, byte-equality, no `plan_sha256` moved | 01 section 1 | shown |
| Binary, error-code, tmpfs, writer and parser tests | 01 section 2 | shown |
| Runner tests: group kill, cleanup, memory-cap prefix, runtime knobs | 01 sections 2, 4, 6 | shown |
| `StageKind` diff and the amended test's both-ways check | 01 section 3 (`git show 2f046ee`) | shown |
| Cache tests with search counts | 01 section 4 | shown |
| Fixture shas, `SOURCES.md` | 01 section 5 | shown |
| E2E job lines and exits, acceptance trap, L-10 | 01 section 6 | shown |
| Licence row and quoted runtime licence texts | 01 section 7 | shown |

## Artifacts

- proof/01-execute.md - guard CLEAR: CREST options, runner, cache built; real-binary E2E 3 passed uncapped and capped; both suites 1 failed (pre-existing 8fb5f8a scrub hit, fixed 0b02254; that file 140 passed)
- proof/02-qa.md - qa PASS: Audit 10 PASS at 68d20ea: both suites exit 0, CREST E2E uncapped+capped exit 0, 19 mutations as expected; ledger patch carried to audit 11

## Residue / caveats

- CREST is not wired into the TS ensemble (slice 11); until then a `sampler: crest` plan would run
  ETKDG starts labelled `crest` (01, deviation 1).
- The full suites were not rerun after the pre-existing scrub fix `0b02254` or after the one
  test-data rename (01 section 8).
- No UMA search ran; CREST runs on UMA are slice 12.
