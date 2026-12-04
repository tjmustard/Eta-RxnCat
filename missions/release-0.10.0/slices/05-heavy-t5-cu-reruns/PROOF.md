# PROOF - OPR.0.10.0.5 Heavy run 1 — Tier 5 with the proline_N check, the Cu TS re-location and the Cu minimum

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All sections are in `proof/01-execute.md`.

| Proof contract item | Where | State |
|---|---|---|
| Tier 5 job lines, exits, walls, `tier_delta.json` | §2, §3 | shown (the delta's v0.9.0 side is empty; compared with the v0.9.0 record) |
| `proline_n_openconf` row and when sent | §4 | shown: not handled |
| Cu TS re-location records, frozen atoms, ensemble | §5 | GFN2 re-located; UMA **failed** |
| Cu minimum record, graph check, openconf search | §5 | **not run** (PM4b stop) |
| `git show --stat` of each candidate commit | §8 | **pending**: the operator commits the sets |
| `ts_review` rows per run in the Phase 3 part | §6 | shown |
| Step 0 tests, mutation table, sha, Cu sha256s and sample counts | §1 | shown |
| Per Cu TS run: samples generated, searched, members, wall | §2, §5 | shown |

## Artifacts

- proof/01-execute.md - guard CONCERNING: Tier 5 ran on both engines and proline_N is not handled; the Cu TS passes on GFN2 and fails on UMA on the H-C window; Cu minimum not run
- proof/02-qa.md - qa PASS: Step 0 mutants all caught; Tier 5 statuses equal v0.9.0 on both engines; Cu GFN2 located, Cu UMA and minimum deferred by ruling (Q-HC1); af02175 verified 85/85; suites 4620/4617 exit 0

## Residue / caveats

- Cu TS on UMA and the Cu minimum: unmet. The H-C forming window is with TJ; the fix and the Cu
  reruns go into the CREST replan (lead ruling 2026-12-04 01:29Z).
- Candidate commit: pending the operator (lead ruling 2026-12-04 00:44Z).
- `tests/e2e/acceptance_record_v0100.py` has no unit test.
