# PROOF - OPR.0.10.6.6 L1_R in the shipped Ir plan, checked at 0.40 (offline)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | Where in `proof/01-builder.md` |
|---|---|
| The five input sha256s | §1 |
| Built L1_R against the start that ran | §2 |
| Graph sha256s, NHC's pin | §3 |
| `case check` | §4 |
| Skeleton and plan diff | §5 |
| The eight values | §6 |
| Pins and tests that changed | §7 |
| Offline tutorial test and sweep | §8 |
| Both suite states, with 0 Ir and NHC skips | §9 |
| ruff, format, mypy, pytest, scrub | §9 |

## Artifacts

- proof/01-builder.md - guard CLEAR: L1_R built equals the start that ran (0 differing numbers), case check exit 0, four suite states and gates exit 0, 0 Ir or NHC skips with SI
- proof/02-qa.md - qa PASS: L1_R from the two documented commands equals the start that ran (0 differing numbers); all eight check values hold; four suite states exit 0, 0 Ir or NHC skips with the SI

## Residue / caveats

The four-TS plan has been bound, not run: slice 04 runs it. The ledger description of
`eta_rxncat_species_runner` still describes three TSs; the SPEC gives it to the audit.
