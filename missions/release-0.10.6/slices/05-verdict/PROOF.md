# PROOF - OPR.0.10.6.5 the verdict: version 0.10.6, CHANGELOG, README and Roadmap, design export

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | Where in `proof/01-builder.md` |
|---|---|
| The version in all three files; `test_package.py` | §2 |
| Every CHANGELOG and README number with its record | §3 |
| The five ADR states | §1 |
| The marker sweep and the `ts_models.py` diff | §4 |
| The suite with the SI, Ir and NHC skips 0 | §8 |
| Design export sha256s and placeholders | §5 |
| `COUNTS` before and after | §6 |
| ruff, format, mypy, pytest, scrub | §8 |

## Artifacts

- proof/01-builder.md - guard CLEAR: version 0.10.6, CHANGELOG, README, tutorials, design export; extras and no-extras suites exit 0, 0 Ir or NHC skips; scrub 0
- proof/02-qa.md - qa PASS: Every release number traced to its record; 30 of 30 promoted blobs equal; 0 Ir structures in range; both suites exit 0, 0 Ir or NHC skips with the SI

## Residue / caveats

Builder evidence only; no QA verdict. The push waits on the lead's `push_range_check.py` (exit 0) after the audit; it was not run here.
