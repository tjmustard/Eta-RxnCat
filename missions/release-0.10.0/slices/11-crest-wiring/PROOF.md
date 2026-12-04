# PROOF - OPR.0.10.0.11 CREST wiring into the TS ensemble

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | evidence under `proof/` | state |
|---|---|---|
| Branch diff, trap test, fixture replays with drift and Cu graph-kept count | 01 section 1 (`git show 6688523`) | shown |
| Mutation table P1-P3, X1, old and new | 01 section 2 | shown |
| Bind-check line, refusal tests, run-time outcome and fallback tests | 01 section 3 | shown |
| Record fields in each surface, old-record load test | 01 section 4 | shown |
| US-10 rerun test with the search count | 01 section 5 | shown |
| `crest_vs_openconf` test | 01 section 6 | shown |
| E2E `job run` line and exit | 01 section 7 | shown |

## Artifacts

- proof/01-execute.md - guard CLEAR: CREST wired into the TS ensemble; real-binary E2E 4 passed; P1-P3 and X1 caught; both suites exit 0 (4777 and 4774 passed)
- proof/02-qa.md - qa PASS: Audit 11 PASS at bcd388b: both suites exit 0 (4776/4773 passed), 9 own mutants caught (P1-P3, X1, crest->ETKDG/openconf fallbacks, bind check), Cu drift 0.1479 A recomputed; ledger apply covers slices 10+11

## Residue / caveats

- No UMA search ran; CREST starts on UMA, and the Cu graph-kept count on the UMA seed, are slice 12.
- A capped CREST leaves the job's `MemoryMax` scope; slice 12's `--ram-mb` has to add the cap
  (01, deviation 9).
- README citations and the tutorial section for CREST are slice 07 (R33, R34).
