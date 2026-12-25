# PROOF - OPR.0.10.7.7 the unit and integration tests switch to our structures

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-guard.md - guard PASS: 82 modules switched; hidden-23 fails only e2e + ruled five_tier exception; suites 6388/6251 passed, exit 0; mix2 514 passed input-only; 3 never-run modules exit 0
- proof/02-qa.md - qa PASS: iteration 4: U2 met (103-hit sweep, every displacement/RMSD/cost site has a verdict; pairing.py:1102 distance margin noted); iteration 2 suites 6256/6396/6259 pass reused, no code in range; scrub 0, lint ok; 21 nodes reconciled

## Residue / caveats

[What is not covered, and where it is tracked]
