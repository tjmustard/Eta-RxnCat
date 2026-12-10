# PROOF - OPR.0.10.5.4 the mirror check moves onto the pairing; `PairingError` caught once in `EnsemblePairing` (TJ Q-D3 B, page 4A; red team M-3, M-4)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-builder.md - guard CLEAR: replay at 6d78f69: 0 of 362 decisions changed (252 g + 110 partner), 162/181 entries, 0 refusals; suites extras 5847p/1s, no-extras 5844p/4s exit 0; T1-T7 green; 3/3 mutations caught; only pre-ruled pin move (mirror_method on water)
- proof/02-qa.md - qa PASS: audit re-ran at 2c2f9cf: replay 0 of 362 changed (162/181, 0 refusals, identical per entry to the builder); extras 5846p/1s, no-extras 5843p/4s; ruff/format/mypy/scrub 0; 10 mutations caught incl. amended tests both ways

## Residue / caveats

[What is not covered, and where it is tracked]
