# PROOF - OPR.0.10.3.1 The node electronic energy reaches summary.json (TJ Q-F4 B)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All items are in `proof/01-execute.md` (builder evidence, not a QA verdict).

| Proof contract item | Section |
|---|---|
| R1 count with 0 pin edits | R1 count |
| `test_dump_stability.py` unchanged and green | Proof contract; Oracle, suites, scrub |
| A fresh run carries E and `node_energies` | Proof contract |
| Two members, tie-break | Proof contract; Mutation checks |
| `energy: e`; a missing E | Proof contract |
| CPA/NHC dumps and the committed comparisons byte-equal | Proof contract |
| ruff, format, mypy, pytest, scrub | Oracle, suites, scrub |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: both numpy forks exit 0; 0 pin edits; mutations caught
- proof/02-qa.md - qa PASS: auditor: both forks exit 0 (5218/1, 5215/4); 0 pin edits; 13 mutations, one ts_refine test gap noted

## Residue / caveats

No engine ran: E is exercised on fake engines only; a real-engine E first appears in this mission's
engine slices. The auditor's own mutation checks are not part of this proof. Deviations are listed in
`proof/01-execute.md`, "For the auditor to rule on".
