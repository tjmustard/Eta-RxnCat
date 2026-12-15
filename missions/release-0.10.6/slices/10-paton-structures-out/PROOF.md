# PROOF - OPR.0.10.6.10 the Paton 2011 structures leave the current version

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: eight files gone, 0 removed blob ids in HEAD; guard exits 1 with external_si_path or external_si_content on six returns; no-extras suite 5930 passed, main suite 6014 passed, 0 Ir or NHC skips; scrub 0
- proof/02-qa.md - qa PASS: Paton blobs 6->0 at 44d5fea; scrub refuses return; no-extras 5930p/84s exit 0; main+SI 6013p/1s exit 0; README says tags v0.5.0-v0.10.6 hold them

## Residue / caveats

[What is not covered, and where it is tracked]
