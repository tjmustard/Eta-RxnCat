# PROOF - OPR.0.10.7.3 the recipe, the 35 starts and the private scans

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: 35 starts from the committed recipe; 195 tests, 13 of 13 mutants caught; private scans 0 hits
- proof/02-qa.md - qa PASS: 35 starts rebuilt clean from the recipe commit byte-identical; --check 0.000000 A; suites +195, 0 new skips; private scans 0 unexpected on HEAD, main, 17 tags

## Residue / caveats

[What is not covered, and where it is tracked]
