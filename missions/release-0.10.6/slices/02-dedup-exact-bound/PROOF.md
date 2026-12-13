# PROOF - OPR.0.10.6.2 an exact RMSD bound in place of the moments pre-filter

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Every item is in `proof/01-builder.md`:

- Skip test red at Start and green at the end: "Red at Start, green at End".
- Property test numbers: "Property test".
- Nearly flat pair, eigenvalue form, both numpy versions: "Nearly flat pair".
- Mutations: "Mutations".
- Tests that moved and the `moved` list: "Tests that moved, against the pre-ruled table".
- Both replays: "Replays".
- Report and shares: `docs/prd/v0.10.6/dedup_exact_bound.md`, summarised under "Replays".
- Crossref check of the Mirsky entry: "Crossref check".
- ruff, format, mypy, both suites and the scrub: "Checks at `9d32e12`".

## Artifacts

- proof/01-builder.md - guard CLEAR: full suite 5920 passed 1 skipped (extras) and 5917 passed 4 skipped (no extras), exit 0; replays: 0 wrong skips, merges byte-identical, 38-58 % of sampler pairs skipped; 9/9 mutations caught
- proof/02-qa.md - qa PASS: 0 of 34,243 skipped pairs merged by the full-pairing before run; 16/16 mutations caught; exact SF6 check 4,000 pairs, 0 wrong skips; both suite forks exit 0

## Residue / caveats

Not replayed: NHC's R2 species dedup (both levels) and the pool pre-dedup's raw input. The time saved is measured in the replay, not in a full case run. ADR-0108 (and 0109) were marked stale by the updater; approval is TJ's and gates the push.
