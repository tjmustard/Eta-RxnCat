# PROOF - OPR.0.9.0.4 RunData topology and conformer sections; topology, conformer and frequency mode-table views

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: full pytest 4039 passed 4 skipped; ruff, format oracle, mypy, publish_scrub exit 0; headless Chrome 0 CSP violations (control 1)
- proof/02-execute.md - guard CLEAR: builder evidence only: fix round 1; full pytest 4084 passed 4 skipped; ruff, format oracle, mypy, publish_scrub clean; key-join tests fail on the start commit
- proof/03-qa.md - qa PASS: two-level and lowest_index=1 decoy probes exact per (species, level); product rows present; full suite 4083 passed (5th skip = unset xtb env, passes with it); CSP 0 violations

## Residue / caveats

[What is not covered, and where it is tracked]
