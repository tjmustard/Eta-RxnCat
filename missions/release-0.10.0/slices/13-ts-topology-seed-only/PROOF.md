# PROOF - OPR.0.10.0.13 TS topology row over existing audits, seed-only TSs reported

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | evidence in `proof/01-execute.md` | state |
|---|---|---|
| Diff of `obs_ts_topology`, `ts_topology_scan`, the rows | section 1 (`git show d17e834`) | shown |
| Tests (a)-(f), pins M1-M4, old and new digests | section 2 (plus test (g), pin M5) | shown |
| Input shas, row statuses, companion values, t1/t2/t5 byte-equality | section 3 | shown |
| Generator command, exit, record diff summary | section 4 (preview from the re-judged root) | **open**: committed record not yet regenerated |
| Operator commands, MANIFEST, operator commit verified; Phase 3 block | sections 5 and 8 | **open**: operator commit pending |

## Artifacts

- proof/01-execute.md - guard CONCERNING: TJ's topology rule built; t3/t4 GFN2 fail->pass, t1/t2/t5 byte-equal; suites 4665/4662 exit 0; candidates await the operator, record not yet regenerated

## Residue / caveats

- The operator's candidates commit and its blob-sha check, then the regeneration of
  `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`, are tracked on the hand-off row to the lead and in
  SPEC task box 5.
- The 248 deselected tests (e2e, slow, gpu, xtb, MLIP) were not run; the slice is offline.
