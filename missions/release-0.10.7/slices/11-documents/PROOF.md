# PROOF - OPR.0.10.7.11 the documents and the release record

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All six items are in `proof/01-guard.md`:

- The record (command, exit, `cmp`, the test's parts and refusals, golden values at Start beside `151905d`): section 1.
- Each changed number and its source: section 2.
- The three searches and the "as of this date" list with file and line: sections 3 and 4.
- Every sentence about a return of the removed files: section 5.
- The reference sweep and `test_references.py`: section 6.
- The suites against slice 10, the tool checks and the scrub: sections 7 and 8. The `src/` diff is empty, not "the version line only": the version bump moved to slice 12 (section 0, ruling C).
- Beyond the contract: the three amended tests with the mutation check (section 0, ruling B).

## Artifacts

- proof/01-guard.md - guard PASS: Record regenerates byte-identically (76 inputs); suites exit 0 at bec7fa5: 6434/1, 6297/138, 6294/141; golden values re-measured at Start match 151905d; scrub 0 violations
- proof/02-qa.md - qa PASS: PASS iter 1: record rerun 76 inputs cmp 0 (125,967 B); ruling-B mutation both ways caught; si 6434/1, nosi 6297/138, noextras 6294/141 exit 0; prepush fail=0 15128, guard 0, content-only 0; apply-review 9 nodes

## Residue / caveats

Version bump, badge and the three README release entries go to slice 12 (draft saved in the lead's drafts folder, `v0.10.7-s12-carry/README_entries.md`). Two older release documents still mention the papers' SI structures (not edited). The touches of the three amended tests could not be added: `hyper_spec.py` has no verb for it. Details in `proof/01-guard.md`, section 9.
