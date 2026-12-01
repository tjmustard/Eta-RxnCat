# PROOF - OPR.0.9.0.3 Summary reports, candidate ranking and the eta-rxncat summary command

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: full pytest 4000 passed 4 skipped; ruff, format oracle, mypy, publish_scrub, ledger validate exit 0; summary byte-identical across 4 orders on real records
- proof/02-qa.md - qa PASS: independent: G2 on t4_pruned uma+xtb, 5 variants byte-identical and equal to the builder's sha256s; full pytest 4000 passed at 1c83ba5; one apply-review for slices 01-03 (7 nodes)

## Residue / caveats

[What is not covered, and where it is tracked]
