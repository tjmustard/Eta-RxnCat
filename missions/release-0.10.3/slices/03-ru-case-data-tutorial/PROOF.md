# PROOF - OPR.0.10.3.3 Ru case data, PM record, tutorial (offline)

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Builder evidence; the verdict on the slice is the auditor's.

| Proof contract item | Artifact |
|---|---|
| Transcription equality and extraction notes | proof/01-execute.md, "Proof contract" |
| `bind_plan` on both plans; dump-stability pins | proof/01-execute.md |
| CPA and NHC `PM.json` byte-equal; synthetic tests; Ru values | proof/01-execute.md |
| `case check` exit 0, every row `unconfirmed` | proof/01-execute.md |
| `test_ru_tutorial.py` green | proof/01-execute.md |
| README References, `test_references.py`, Crossref check | proof/01-execute.md |
| Early row body path | proof/01-execute.md |
| ruff, format oracle, mypy, full pytest, scrub | proof/01-execute.md, "Oracle, suites, scrub" |

## Artifacts

- proof/01-execute.md - guard CLEAR: builder evidence only: both numpy forks exit 0; no engine; CPA and NHC PM.json byte-equal; mutations caught
- proof/02-qa.md - qa PASS: audit PASS iteration 1: both CPU suites exit 0 (5291/1, 5288/4); XYZ re-transcribed equal to pins; PM.json Ru, CPA, NHC re-derived byte-equal; 10 mutations caught

## Residue / caveats

No engine ran: the tutorial is proven on a fake engine, and the UMA and GFN2 runs are slice 04's.
Every literature row is `unconfirmed` until the early transcription review. Deviations are listed in
`proof/01-execute.md`, "For the auditor to rule on".
