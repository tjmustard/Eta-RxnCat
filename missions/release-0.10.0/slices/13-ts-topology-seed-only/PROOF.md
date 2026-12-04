# PROOF - OPR.0.10.0.13 TS topology row over existing audits, seed-only TSs reported

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | evidence under `proof/` | state |
|---|---|---|
| Diff of `obs_ts_topology`, `ts_topology_scan`, the rows | 01 section 1 (`git show d17e834`) | shown |
| Tests (a)-(f), pins M1-M4, old and new digests | 01 section 2 (plus test (g), pin M5) | shown |
| Input shas, row statuses, companion values, t1/t2/t5 byte-equality | 01 section 3 | shown |
| Generator command, exit, record diff summary | 01 section 4 (diff), 02 section 2 (committed record) | shown |
| Operator commands, MANIFEST, operator commit verified; Phase 3 block | 01 sections 5 and 8, 02 section 1 | shown |

## Artifacts

- proof/01-execute.md - guard CONCERNING: TJ's topology rule built; t3/t4 GFN2 fail->pass, t1/t2/t5 byte-equal; suites 4665/4662 exit 0; candidates await the operator, record not yet regenerated
- proof/02-execute.md - guard CLEAR: operator commit 4880eb8: 8 blobs equal the staged files; ACCEPTANCE_RESULT.json regenerated, equal to the preview; 191 tests, scrub 0
- proof/03-qa.md - qa PASS: independent re-judge: t3/t4 GFN2 fail->pass (TS1a_n seed-only), t1/t2/t5 byte-equal, record 02fdc3e8 byte-equal; suites 4664/4661 exit 0; ledger covers slices 06+13

## Residue / caveats

- The Phase 3 block (01 section 8) is appended to slice 06's Phase 3 row by the lead's routing, not
  by this slice.
- The 248 deselected tests (e2e, slow, gpu, xtb, MLIP) were not run; the slice is offline.
