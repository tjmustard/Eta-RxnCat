# PROOF - OPR.0.10.3.4 Ru heavy E2E, TS review and the Phase 3 body (the record slice)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Builder evidence; the verdict on the slice is the auditor's.

| Proof contract item | Artifact |
|---|---|
| R15 commit sha; `case check` exit 0 | proof/01-execute.md §1 |
| `job run` lines, exits, walls, peak RSS, host checks; GFN2 rows ran | proof/01-execute.md §2 |
| Start → end records with their timestamp, before the K rows | proof/01-execute.md §3 |
| K1, K2, K5 values and verdicts; two-sided margins per TS | proof/01-execute.md §3 |
| Candidates commit; bundle manifest; `ACCEPTANCE_RESULT.json` | proof/01-execute.md §5 |
| Phase 3 body path; ruff, format oracle, mypy, pytest, scrub | proof/01-execute.md §6, §7 |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: UMA E2E 1 passed 0 skipped, peak 5292 MiB; K1 +5.35, K5 +2.42, K2 15.92 pass after the records; TS_cis gains three Ru contacts; GFN2 TS rows missing; suites 5292 and 5289 passed

## Residue / caveats

The person's Phase 3 review is open: the TS marks (relaxed TS_cis gains three Ru contacts), the K2 window and the
candidates. Nothing is promoted. No overlap exists for the GFN2 TSs (their searches failed). Deviations are in
`proof/01-execute.md` §8.
