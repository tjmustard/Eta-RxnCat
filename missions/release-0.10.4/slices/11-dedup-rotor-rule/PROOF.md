# PROOF - OPR.0.10.4.11 The free-rotor rule (ADR-0098 decision 8, TJ b′) in `pairing.py`, with its tests and the re-measured page

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Every Proof contract item except the auditor's mutations is evidenced in proof/01-guard.md: the rule against decision 8 clause by clause, the tests and the table, the four blocks' counts/rotors/refusals/ends with sha256s, the page's old and new sha256 with changed sections, and the oracle commands with exits. The mutations are the auditor's.

## Artifacts

- proof/01-guard.md - guard CLEAR: counts 51/17/24/13, lower end 0.5073, agostic refused by contact; 52 targeted + 5557 full pytest passed
- proof/02-qa.md - qa PASS: auditor re-run: 51/17/24/13, lower end 0.5073, page 383ccb0b byte-identical from stored rows, 6/6 mutations caught, 5557 pytest passed

## Residue / caveats

Ru TS_cis has 7 rotors, not the SPEC table's 8: centre 41 is refused by the fail-safe (guard set; Ru0-C41 within B of the cutoff). Count unchanged at 24; recorded as a deviation. iRMSD and the other oracles are not re-run (section 7 carried over).
