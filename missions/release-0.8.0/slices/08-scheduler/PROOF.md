# PROOF - OPR.0.8.0.8 Scheduler — task order, gates, fallbacks, engine lifecycle, run lock, SchedulerRun

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/08-execute.md - guard NOT-CLEAR: builder evidence only, partial: R53 and run lock committed; pytest 3296, ruff, format oracle, mypy exit 0; scheduler.py blocked on R47
- proof/08-execute.md - guard NOT-CLEAR: builder evidence only, partial: R59 keying committed; pytest 3348, ruff, format, mypy exit 0; scheduler.py blocked, RunPlan lacks the candidate and the selectivity kind
- proof/08-execute.md - guard CLEAR: builder evidence only: scheduler built and tested (golden order, gates, fallbacks, lifecycle, lock, G8, R60); pytest 3426 passed, ruff, format oracle, mypy exit 0
- proof/08-qa.md - qa PASS: audit PASS iter 1: pytest 3426 passed + Tier X 6 passed; keys equal old-constructed/new/keying for 8 requests; fairchem keying = registry hashes, no torch

## Residue / caveats

[What is not covered, and where it is tracked]
