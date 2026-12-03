# PROOF - OPR.0.10.0.3 Frozen atoms, the openconf TS default and recorded automorphism caps

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | Evidence in `proof/01-execute.md` (builder record) |
|---|---|
| Frozen-atom tests per reason and code; record and RunData excerpt | section 1 |
| Extended byte-equality test; openconf ensemble sources | section 2 |
| Fallback and stop tests | section 3 |
| Cap and metal-dedup tests | section 4 |
| PM1 table and choice; proline_N output; PM2 within and across forks | section 5 |
| Cu TS bond types and radicals before and after; re-pinned tests | section 6 |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: ruff, format oracle, mypy exit 0; pytest 4529 (extras) and 4526 (no extras) passed via the host line; xtb TS seams 6 passed; PM2 max delta 3.7e-10 A across forks; PM7 47 classified (a 35, b 6, c 6); scrub 0
- proof/02-qa.md - qa PASS: audit PASS 45447bf..b875e31: suites 0/0 (4528 at numpy 2.4.6, 4525 at 2.5.5), xtb seams 6 passed, TX2/TX3 mutants caught both ways, PM1 rapid reproduced, PM2 3.68e-10 A across forks, T18 radicals 2->0 and samples 7->10, ledger patch carried to slice 08

## Residue / caveats

[What is not covered, and where it is tracked]
