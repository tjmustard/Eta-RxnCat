# PROOF - OPR.0.8.0.21 Refinement chain from the latest changed geometry

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All four are builder evidence in `proof/21-execute.md`, awaiting audit.

- Inverted 3a test and single-point-after-`ts_refine` term test: "Requirements 1-3".
- Species chain test with 0 new opt rows: "Requirements 1-3".
- Unchanged-shape key and projection comparison, slice 09's tests unedited: "Requirement 4".
- All-hit counts and required checks exit 0: "Requirements 1-3" (reruns) and "Requirement 5".

## Artifacts

- proof/21-execute.md - guard CLEAR: builder evidence only: full pytest 3820 passed with TMPDIR and ETA_RXNCAT_XTB set; ruff, format oracle, mypy exit 0; unchanged plan shapes digest-equal to Start
- proof/21-qa.md - qa PASS: audit PASS iter 1: full pytest 3820 passed; ruff, format oracle, mypy, publish_scrub exit 0; 11 unchanged plan shapes byte-equal Start vs HEAD; chain tests fail on Start

## Residue / caveats

- A conformer that stalled during a `reoptimize` wrote no row, so a following species
  `single_point` replay retries it (as a replay of the opt level does). Not tested; in the
  mission `NOTES.md`.
