# PROOF - OPR.0.10.0.8 Structure identity allows H relabelling (TJ Q-C10 B)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | Evidence in `proof/01-execute.md` (builder record) |
|---|---|
| The `same_chemistry` tests and their output | section 1 |
| Site tests, unchanged exclusion codes and `ts_opt` key | section 2 |
| PM11 from the committed fixtures: table and RMSDs | section 3 |
| Fake-engine record and RunData excerpt; byte-equality test | section 4 |
| Topology-audit tests; no committed fixture's audit changed | section 5 |
| Fixtures' sha256s and SOURCES | section 6 and `tests/data/ts_h_relabel/SOURCES.md` |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: ruff, format oracle, mypy exit 0; pytest 4571 (extras) and 4568 (no extras) passed via the host line; PM11 reproduced from the 11 fixtures; 619 committed audits all intact; scrub 0
- proof/02-qa.md - qa PASS: audit PASS 8dc2f4c..bf6e359: suites 0/0 (4572 at numpy 2.4.6, 4569 at 2.5.5), PM11 11/11 vs TJ v2 from byte-equal fixtures, 10 of 11 mutants caught (refine face relabel unguarded), 03 carry + 08 ledger applied

## Residue / caveats

No engine run: the rule is exercised on stubs and on the committed geometries. Slices 05 and 06 run
it for real. Deviations for the audit are listed at the end of `proof/01-execute.md`.
