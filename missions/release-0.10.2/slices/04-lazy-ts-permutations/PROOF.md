# PROOF - OPR.0.10.2.4 A seeds-only TS ensemble builds no relabelling table (lazy permutations)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All items are in `proof/01-execute.md` (builder evidence, not a QA verdict).

| Proof contract item | Section |
|---|---|
| The `ts_ensemble.py` diff and its line count | Requirements 1, 2 |
| The new test, M1-M3, the unchanged capped test | Requirement 3 |
| The CHANGELOG diff | Requirement 4 |
| Oracle, `job run` lines and counts, scrub, updater | Requirement 5 |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: new seeds-only cap test passes; M1-M3 as the spec predicts; both numpy forks exit 0
- proof/02-qa.md - qa PASS: independent: M1-M3 as the SPEC predicts; both numpy forks green in a 7bd04bb worktree (5197/1, 5194/4)

## Residue / caveats

- No engine was run; slice 02's rerun checks the NHC TS nodes.
- A sampled ensemble on such a graph still fails `dedup_capped`; the broader fix is planned for
  v0.11.0.
- The updater marked ADR-0092 stale (impact); it is not approved or edited here.
