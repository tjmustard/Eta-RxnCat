# PROOF - OPR.0.10.0.2 openconf-only minima default, recorded ETKDG fallback and `sampler_used`

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: ruff, format oracle, mypy exit 0; pytest 4489 (extras) and 4486 (no extras) passed via the host line; 122 dump-stability tests; PM7 26 failures classified (a 18, b 5, c 3); scrub 0
- proof/02-qa.md - qa PASS: audit worktree 318a4c7: ruff/format/mypy/scrub 0; host-line pytest 4488 (numpy 2.4.6) and 4485 (2.5.5) passed, exit 0; PM7 26 re-pins classified

## Residue / caveats

[What is not covered, and where it is tracked]
