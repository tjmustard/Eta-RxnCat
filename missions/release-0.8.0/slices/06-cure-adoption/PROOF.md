# PROOF - OPR.0.8.0.6 Adopt the out-of-process cure; retire the in-process deadline

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All in `proof/06-execute.md`:

- Test ids for requirements 2-6, failing at the start and passing after: "Requirements 2-6" (with
  the guards that already passed at the start named).
- Removed deadline tests with reasons: "Requirement 1".
- Store row counts around a stalled run: "Store row counts".
- CHANGELOG entry and provenance test: "Requirement 7".
- Required checks, Tier X junit and host checks: "Requirement 8".
- Touches extension (lead ruling A) and its diff: "Touches extension".

## Artifacts

- proof/06-execute.md - guard CLEAR: builder evidence only: stalls and worker deaths uncached with their codes; 19 new/rewritten tests fail at start; pytest 3221 passed, Tier X 6/0/0, ruff, format oracle, mypy exit 0
- proof/06-qa.md - qa PASS: auditor: worker default, deadline gone, stalls/deaths uncached with own codes, cap counts old+new; pytest 3221 passed 0 skipped, Tier X 6/0/0/0, ruff/format/mypy 0

## Residue / caveats

`proof/06-execute.md`, "Deviations and residue for the audit". No UMA, GPU or Tier 4 run in this
slice.
