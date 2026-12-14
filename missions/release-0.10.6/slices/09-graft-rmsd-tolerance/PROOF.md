# PROOF - OPR.0.10.6.9 the tests allow 1e-9 Å on the graft's alignment RMSD

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: old helper +3 ULP fails exactly the 12, new passes +-3 ULP and +2 ULP apply, fails +-2e-9; extras and no-extras suites exit 0, 0 Ir or NHC skips; scrub 0
- proof/02-qa.md - qa PASS: Of every float in the six plans only the graft RMSD gained a tolerance; old helper +3 ULP and new helper +-2e-9 fail exactly the 12, each on the RMSD, in both numpy forks; GitHub-style suite exit 0

## Residue / caveats

[What is not covered, and where it is tracked]
