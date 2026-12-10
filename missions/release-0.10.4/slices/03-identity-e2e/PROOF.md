# PROOF - OPR.0.10.4.3 Identity E2E: the shipped plans re-run under the gate (the record slice for part 1)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: 5 heavy jobs exit 0 (UMA peaks 5.3 GiB); every gated verdict equals shipped, max drift 0.079 kcal/mol; identity outcomes as expected; candidates b8880ad alone; Ru acceptance record written, CPA/NHC deferred by ruling
- proof/02-qa.md - qa PASS: audit PASS: per-node identity, drift (max 0.079), candidates (103 by sha) and Ru record (byte-equal) re-derived from raw records; gates exit 0 (5371 passed)

## Residue / caveats

[What is not covered, and where it is tracked]
