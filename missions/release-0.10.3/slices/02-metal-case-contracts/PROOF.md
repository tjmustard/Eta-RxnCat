# PROOF - OPR.0.10.3.2 Metal case contracts and the per-TS identity threshold (G-A, G-B, G-C)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All items are in `proof/01-execute.md` (builder evidence, not a QA verdict).

| Proof contract item | Section |
|---|---|
| Pins written and green at the base, green after | Proof contract |
| G-C per node at both gate kinds; both numbers; the path | What was built; Proof contract |
| G-A and G-B tests, refusals; `case check` on CPA and NHC | Proof contract |
| Mutations | Mutation checks |
| ruff, format, mypy, pytest, scrub | Oracle, suites, scrub |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: both numpy forks exit 0; no pin edited; mutations caught
- proof/02-qa.md - qa PASS: auditor: both forks exit 0 (5251/1, 5248/4); 0 pin edits; 30 mutations, one node-id test gap noted

## Residue / caveats

No engine ran: the per-TS threshold is exercised on stub surfaces only; a real Ru TS at 0.35 first
appears in this mission's engine slices. The auditor's own mutation checks are not part of this proof.
Deviations are listed in `proof/01-execute.md`, "For the auditor to rule on".
