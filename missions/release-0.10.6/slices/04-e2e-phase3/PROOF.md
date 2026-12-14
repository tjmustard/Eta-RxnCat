# PROOF - OPR.0.10.6.4 the heavy runs (Ir, and the S_N2 case again) and the Phase 3 row

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

| Proof contract item | Where in `proof/01-builder.md` |
|---|---|
| Each `job run` line with exit, wall, peak, resubmits | §1 |
| Start → end record per TS, with timestamp | §2 |
| The seven stop rules | §3 |
| V1 to V3, four faces, S_N2 barriers and frequencies | §2 to §4 |
| Staging check and the Ir files | §5 |
| Suite with the SI, Ir and NHC skips 0 | §8 |
| Candidates commit, bundle manifests, records | §6 |
| Phase 3 body's path | §7 |
| ruff, format, mypy, pytest, scrub | §8 |

## Artifacts

- proof/01-builder.md - guard CLEAR: Ir four TSs one member each, V1 pass +3.492; S_N2 UMA 14.202, GFN2 10.60; all 7 stop rules clear; staging check exit 0; suites exit 0, 0 Ir or NHC skips
- proof/02-qa.md - qa PASS: Six TSs and V1-V3 recomputed from the stored Hessians and energies match; all 7 stop rules clear unrounded; staging check 0 refused; both suites exit 0, 0 Ir or NHC skips

## Residue / caveats

The six TSs and three promotions await TJ's Phase 3. L2_R's Ir-H score clears its stop by 0.008. The Ir job's line tree peak was over its reservation (proof §1).
