# PROOF - OPR.0.10.5.5 pairing hard cases II, the CX₃ free-rotor rule (TJ Q-K5 B), and the RMSD-tool import ban

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: replay at ed3718b: 6 blocks, 71821 pairs, 40 merges, 0 CX3 candidates, 0 vdw_contact refusals, 0 changed; suites extras 5884p/1s, no-extras 5881p/4s exit 0; 5 hard cases + 17 CX3 tests green; M1-M5 caught; finding for TJ: CX3 on a C2+ chain refused even staggered
- proof/02-qa.md - qa PASS: audit re-ran at 76e3d24: replay 0 changed, 0 CX3 candidates (71821 pairs, 40 merges, identical to the builder); extras 5883p/1s, no-extras 5880p/4s; ruff/format/mypy/scrub 0; 11 mutations, all SPEC ones caught, amended row both ways; chain finding verified

## Residue / caveats

[What is not covered, and where it is tracked]
