# PROOF - OPR.0.10.6.3 the Ir case: data, plan, L1_R's record and the tutorial (offline)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

- The input check and the licence record: `proof/01-builder.md` section 1.
- `case check`, command and exit: section 2.
- The nine V values, recomputed against stated: section 3.
- The pins added, and no existing pin changed: section 4.
- The offline tutorial test: section 5.
- ruff, the format oracle, mypy, pytest and the scrub: section 6.

## Artifacts

- proof/01-builder.md - guard CLEAR: full suite 5949 passed 1 skipped (extras) and 5946 passed 4 skipped (no extras), exit 0; case check 0; no existing pin moved; format oracle fixed after the run, then exit 0
- proof/02-builder.md - guard CLEAR: full suite 5952 passed 1 skipped (extras) and 5949 passed 4 skipped (no extras), exit 0; case check 0; no pin moved
- proof/03-qa.md - qa PASS: every reported figure re-read in the article and SI and equal; 12/12 mutations caught; case, plan, graph, pins and src unmoved; both suite forks exit 0

## Residue / caveats

The real UMA run is slice 04's. L1_R has no check value (the record says why). The two full suites ran
before a one-line format fix to a test file (section 6).
