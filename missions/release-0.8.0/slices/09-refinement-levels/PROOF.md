# PROOF - OPR.0.8.0.9 Refinement levels — single point, re-optimisation and DFT TS refinement

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/09-execute.md - guard CLEAR: builder evidence only: three refinement kinds on fake engines, US-007 term test, all-hit rerun builds 0; full pytest 3493 passed 4 skipped; ruff, format oracle, mypy exit 0
- proof/09-execute-fix1.md - guard CLEAR: builder evidence only: fix round 1 (U1 refusal, U2 seed-graph face); full pytest 3501 passed 4 skipped; ruff, format oracle, mypy exit 0
- proof/09-execute-fix2.md - guard CLEAR: builder evidence only: fix round 2 (U4 seed-graph merge automorphisms); full pytest 3502 passed 4 skipped; ruff, format oracle, mypy exit 0
- proof/09-qa.md - qa PASS: audit PASS iter 3: pytest 3502 passed; U4 seed-graph merge both directions (builder test + audit inverse repro fail on ed79e6f, pass on 6daa079)

## Residue / caveats

[What is not covered, and where it is tracked]
