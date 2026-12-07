# PROOF - OPR.0.10.4.5 Ensemble options, coverage and window records, one CREST ensemble plan per case, and the case tooling

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-guard.md - guard CLEAR: builder evidence: 13/13 mutations caught; full pytest 5501 passed; ruff, format, mypy exit 0
- proof/02-guard.md - guard CLEAR: builder evidence: fix round 1, 5/5 new mutations caught; full pytest 5506 passed
- proof/03-qa.md - qa PASS: audit i2 PASS 3003a99..34f9e7a: U1-U3 + R20c met; 15/16 mutations caught (U1c bundle-plan filter: fail-closed test gap, no shipped case); older records byte-identical; extras 5505 / no-extras 5502 passed

## Residue / caveats

[What is not covered, and where it is tracked]
