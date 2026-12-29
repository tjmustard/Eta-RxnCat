# PROOF - OPR.0.10.7.14 a noise-aware P-RFO accept test for DFT TS searches

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-guard.md - guard PASS: 5 of 5 v080_dft runs kept index 0 and passed; band changed 2 decisions (both accepts the ratio test would reject); prfo wall 221-227 s vs 654 s; one pre-ruled pin moved; prfo.py byte-identical
- proof/02-qa.md - qa PASS: PASS at 9eba113: three suites exit 0 (6303/6306/6443 passed), 11 of 12 mutations caught (tie case survives), pin moved only via the DFT ts_opt key, five-run table matches

## Residue / caveats

[What is not covered, and where it is tracked]
