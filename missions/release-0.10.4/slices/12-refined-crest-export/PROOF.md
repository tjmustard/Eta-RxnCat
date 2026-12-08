# PROOF - OPR.0.10.4.12 A refined CREST ensemble exports without a CREST block; the ensemble E2E reports its failing block; slice 09's join test reaches site 2

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-guard.md - guard CLEAR: refined CREST ensemble exports (red on old export, green fixed, G1-G3 caught); joins test CAUGHT under M1d/M1f; Ru copy export exit 0, scheduler_run sha unchanged; full pytest 5591 passed, 2 skipped, exit 0
- proof/02-qa.md - qa PASS: refined CREST export red on old export.py, green fixed, G1-G3/E1-E2 caught; joins test CAUGHT under M1d/M1f; Ru copy export 0, summary 0, compare 1, 6/6 rows valued, scheduler_run unchanged; src diff export.py only; pytest 5591 passed 1 skipped (xtb keying ran)

## Residue / caveats

[What is not covered, and where it is tracked]
