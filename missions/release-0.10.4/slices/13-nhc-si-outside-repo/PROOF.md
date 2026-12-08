# PROOF - OPR.0.10.4.13 NHC's SI is read from outside the repo (b′): one SI directory, the graph rebuilt from a committed skeleton, NHC tests that skip cleanly, the tutorial, and the history-rewrite map

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: SI absent 5575 passed 49 skipped exit 0; SI present 5623 passed 1 skipped exit 0; resolver 15 passed; skeleton rebuild byte-identical; memory probe inconclusive at peak (dwell 0.62 vs 0.32 ms)

## Residue / caveats

[What is not covered, and where it is tracked]
