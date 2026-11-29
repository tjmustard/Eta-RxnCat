# PROOF - OPR.0.8.0.18 A second functional for the Cartesian-d GPU Hessian class

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/18-execute.md - guard CLEAR: builder evidence only: B3LYP cart-d row 3.13e-5 appended (47 to 48), routes unchanged; full pytest 3430 passed; ruff, format oracle, mypy exit 0
- proof/18-qa.md - qa PASS: audit PASS: v4 generator reproduces the record, 47 rows byte-equal, B3LYP cart row 3.13e-5 within 1e-4, routes unchanged; pytest 3430 passed exit 0

## Residue / caveats

[What is not covered, and where it is tracked]
