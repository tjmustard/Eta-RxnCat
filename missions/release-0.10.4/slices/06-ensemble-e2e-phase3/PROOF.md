# PROOF - OPR.0.10.4.6 Heavy ensemble E2E, the offline checks, and TJ's one Phase 3 batch (the record slice for part 2)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

[Each Proof contract item, mapped to the artifact that demonstrates it]

## Artifacts

- proof/01-execute.md - guard CLEAR: SI set 5685 passed 1 failed (scrub, fixed, 144 passed rerun); no-SI 5634 passed exit 0; CPA ee 28.48% major; oracle 60 pairs 0 failures; CPA minor old replay bounded
- proof/02-execute.md - guard CLEAR: proof addendum for the audit's contract: job table (18 jobs, nhc-ens over its 7936 declaration disclosed), 14 records, offline checks, candidate manifests, NHC scan table, dedup/oracle provenance, cache table and 20-row initial_mode table; no recompute
- proof/02-execute.md - guard CLEAR: proof addendum for the audit's contract: job table, records, offline checks, candidate manifests, NHC scan table, provenance, cache and initial_mode tables; gates exit 0; no recompute
- proof/03-qa.md - qa PASS: PASS it2: ee 28.48% recomputed by hand; 104/104 candidates by sha; cache misses = the 20 predicted re-search keys; 20/20 K=1; recorder reproduced byte-identical; suites 5685p/1s + 5633p/53s exit 0

## Residue / caveats

[What is not covered, and where it is tracked]
