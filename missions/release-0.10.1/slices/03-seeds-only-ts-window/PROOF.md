# PROOF - OPR.0.10.1.3 Opt-in seeds-only search and a per-TS-node forming window

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

- Species and TS seeds-only tests with call counts: proof/01-execute.md, "Requirements 1–2".
- Window tests on the direct and ensemble paths: proof/01-execute.md, "Requirement 3".
- Digest pins, stage-key byte-equality and default-record equality: proof/01-execute.md,
  "Requirements 4–5".

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: full suites exit 0 in both numpy forks; default digests, keys and records byte-equal to Start
- proof/02-qa.md - qa PASS: 17/17 wiring mutations caught; digests, stage keys and records byte-equal at Start in both numpy forks; full suites exit 0 in both forks

## Residue / caveats

- `review/export.py` re-validates with default thresholds, so a windowed node would read out of
  window in the review bundle (proof/01-execute.md, open point 2; NOTES.md).
- `plan_from_candidate` does not carry a template's window onto grafted templates (open point 3).
- A GFN2 level gates no forming distance (ADR-0047; NOTES.md).
- Default-record equality was compared by a scratch dump in the extras fork only.
