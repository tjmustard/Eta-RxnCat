# PROOF - OPR.0.10.4.8 The exact graph-consistent pairing (HNA), its fail-safe guard, the hard cases, the measured D, B and B_H, and the offline before/after for TJ's approval

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All items are in `proof/01-guard.md` (builder evidence, not a QA verdict):

- Licence log: its "Licence log" table; the GPL and LGPL sources were never read.
- Tests, commands, exits, per-hard-case route: "Tests" and `tests/unit/conformers/data/pairing/SOURCES.md`.
- Mutations: "Mutations", run by the builder in throwaway copies (the SPEC says auditor, in a worktree), all seven caught; several by more than one test, one first caught only by a hang.
- D, B, B_H, bias, cost against M-6c, the body's path and sha256, the scripts' sha256: "D, B, B_H, bias, cost".
- Oracles: "Oracles" and "Venv and install safety" (iRMSD under TJ's Q-O1 B, spyrmsd, molalign could not run, the `oracle` marker run, the default suite's count).
- ruff, format oracle, mypy, full pytest through the line, the scrub: "Suites".

## Artifacts

- proof/01-guard.md - guard CLEAR: builder evidence: 7 mutations caught (refinement by 22 assertions after a hang); iRMSD equals eta on 31 of 32 block pairs; D ends cross (0.536 vs 0.321 A); full pytest 5531 passed; ruff, format, mypy, scrub exit 0
- proof/02-qa.md - qa PASS: auditor reran 26-test baseline + 9 named mutations + bound mutations at 4155601 (all caught); full suites exit 0 (5530 passed); Appendix A and B/B_H match stored JSON

## Residue / caveats

- **D has no separating value** on the measured data (the ends cross: 0.536 A against 0.321 A). This is a finding for TJ, not a defect of the build: the pairing returns the displacement and moved atom, and the limit stays an argument. It decides ADR-0098's approval and slice 06's wiring.
- The 77 kept for NHC TS5RR (against 45) depends on the midpoint D used so a number exists; the page says so.
- The SPEC's start list was widened (fit starts, a symmetric-top turn grid, an icosahedral rotation grid) to meet exactness; the refinement uses a neighbour multiset, finer than the paper's sets.
- Mutations were run by the builder in throwaway copies, not by an auditor in a worktree.
- spyrmsd cannot run on the four blocks, the OH pair or int4atrans (automorphism count over 5,000); molalign/conformsd could not run (no binary).
- `uv.lock` dropped two `cuda_bindings` win_amd64 wheel lines on the re-lock (no version moved).
- The SPEC and ADR-0098 cite a ChemRxiv preprint DOI that does not resolve; it appears in no file of this slice.
- The page's "no released number moves" rests on the released plans being seeds-only; nothing is wired.
