# PROOF - OPR.0.10.0.9 09-hc-window-cu-uma

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

All sections are in `proof/01-execute.md`.

| Proof contract item | Where | State |
|---|---|---|
| Step 0: table diff, tests, census, mutation table, sha | §1, §3 | shown (`8e2aa4c`, before the first job) |
| `gate_diagnosis` on slice 05's stores, without and with the entry | §2 | shown, UMA and GFN2 |
| Cu UMA job line, wall, plan sha, frozen atoms, samples, members | §4 | shown: located |
| Cu minimum record, graph check, species search, plan pin | §4 | shown: computed |
| Candidate hand-over, operator's commit, check, acceptance diff | §5, §7 | shown (`cfacbb9`) |
| Phase 3 part | §6 | shown; TJ's verdicts empty |

## Artifacts

- proof/01-execute.md - guard CLEAR: H-C window 1.2-1.9 A pinned; the Cu TS is located on UMA (-943.7 and -948.8 cm-1) and the Cu minimum has no imaginary mode; candidates committed at cfacbb9; suites 4636/4633 exit 0
- proof/02-qa.md - qa PASS: Cu TS re-judged offline from the kept UMA store: seed -943.7 and openconf:3 -948.8 cm-1, one mode each, full gate passes (H79-C81 1.578 A in 1.2-1.9); Cu min 0 imaginary, graph unchanged; acceptance record byte-equal; suites 4635/4632 exit 0

## Residue / caveats

- TJ's confirm/reject of the two Cu TSs: open; slice 06 assembles the Phase 3 row.
- Candidates are not fixtures; only TJ promotes.
- The L1_R reference (1.2695 A) is under ADR-0077's 0.10 A clearance if a release commits it
  (ADR-0086, PROPOSED).
- `tests/e2e/acceptance_record_v0100.py` has no unit test.
- Deviations for the auditor: `proof/01-execute.md` §8.
