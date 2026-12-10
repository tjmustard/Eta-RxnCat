# PROOF - OPR.0.10.4.16 CI green on main with test-only fixes (fetch-depth 0, sha256 asset pins, 1e-9 Å graft coordinates)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: SI set 5706 passed 1 skipped exit 0; SI unset 5654 passed 53 skipped exit 0; CI-like clone 5650 passed exit 0; mutation 2 ULP passes new/fails old, 2e-9 fails all 13
- proof/02-qa.md - qa PASS: audit rerun: 2ULP new 19 pass / old 13 fail; 2e-9 new 13 fail; asset pins fail changed/missing/new; worktree SI set 5705p exit 0, unset 5653p exit 0; CI-like clone 5650p exit 0; depth-1 own venv case_section pass

## Residue / caveats

[What is not covered, and where it is tracked]
