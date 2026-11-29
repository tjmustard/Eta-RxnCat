# PROOF - OPR.0.8.0.20 Projection without wall times, and stale worker dirs swept

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/20-execute.md - guard CLEAR: builder evidence only: full pytest 3648 passed with TMPDIR and ETA_RXNCAT_XTB set; ruff, format oracle, mypy exit 0; fallback projections equal across two stores
- proof/20-qa.md - qa PASS: audit: full pytest 3648 passed (exit 0); sweep probe 22/22; TMPDIR unchanged outside pytest basetemp; projections byte-equal across stores

## Residue / caveats

[What is not covered, and where it is tracked]
