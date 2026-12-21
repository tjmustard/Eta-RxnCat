# PROOF - OPR.0.10.7.2 the CPA structures leave the repository (external SI)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All in `proof/01-builder.md`: inputs (section 1), outside sha256s (2), graph, digests and case check (3), the diff (4), both suites (5), what GitHub no longer checks (6), the breaks (7), the three pins (8), the scrub refusals and the private guard (9), the gates (10).

## Artifacts

- proof/01-builder.md - guard CLEAR: 37 files out of git; digests unchanged; suites 6036p/1s with SI, 5896p/141s without (57 new skips, all CPA); guard and scrub 0 hits; one host-line overrun
- proof/02-builder.md - guard CLEAR: old CPA graph on the withdrawn list (33 entries); scrub refuses 37 of 37 under new names; suites 6036p/1s and 5896p/141s; guard 0 hits
- proof/03-qa.md - qa PASS: fix 59f26b8: scrub refuses 37/37 at old paths and 37/37 renamed; scrub tests 149p both envs, mutant caught; guard 0 hits; 21 nodes reconciled

## Residue / caveats

Making the four files from the paper's SI by hand was not tried. Deviations and the host-line overrun: sections 12 and 13. GitHub green on the branch is the lead's gate.
