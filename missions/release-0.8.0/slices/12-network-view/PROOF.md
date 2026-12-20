# PROOF - OPR.0.8.0.12 Read-only network view — vendored Cytoscape.js 3.35.0, `networkView`, static tables, M12

> A slice is not done until this file maps every `## Proof contract` item of its SPEC.md to
> evidence under `proof/`. Add each C1 artifact with `hyper_spec.py proof`, which writes the
> artifact's header and lists it under "Artifacts"; never place evidence by hand.

## What this proves

Proof contract items 1 to 8 are mapped one by one in `proof/12-execute.md` ("Proof contract").
Browser results, drivers and screenshots are in `proof/m12/`.

## Artifacts

- proof/12-execute.md - guard CLEAR: builder evidence only: full pytest 3570 passed; ruff, format oracle, mypy exit 0; M12 Chrome and Firefox 0 CSP violations on stub and real bundle
- proof/12-qa.md - qa PASS: Pinned Cytoscape 3.35.0 bytes re-verified from npm; M12 0 CSP violations Chrome 158 + Firefox 159; v0.7.0 index.html byte-equal to 303bfaa; pytest 3570 passed

## Residue / caveats

Headed browsers, hardware WebGL, Safari and large graphs are not covered (Confidence Mandate).
M12 is a recorded smoke, not a pytest. TJ judges the view at Phase 3 (slice 16).
> 2026-12-14: the 3 screenshots in `proof/m12/` were removed unopened, because some may show structures that can't be shared. The drivers and the text results stay.
