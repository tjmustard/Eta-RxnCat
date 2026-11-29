## Context

ADR-0049 made run-data JSON v1 eta's single view contract and named Cytoscape.js (MIT) a candidate
for a later network view. TJ chose Q-B4 B: "vendor Cytoscape.js now, pinned and integrity-checked,
CSP-tight, MIT verified at the source, under the same output-asset rule as 3Dmol. Keep a JS-free
static fallback". Resolve measured (PM5) Cytoscape.js 3.35.0 with 0 CSP violations in Chrome and
Firefox under the unchanged v0.7.0 policy.

## Decision

- **Additive sections.** RunData v1 gains optional `network`, `cycles` and `run_summary`; the version
  stays 1 because new enums live only inside new keys and no existing Literal gains a member; every
  reason is a `Code` string (no `/`).
- **Vendored view.** Cytoscape.js 3.35.0 `dist/cytoscape.min.js` (sha256 `71fa9ebe…cd94`, npm
  integrity verified), MIT, with the MIT texts of the bundled heap, lodash and gl-matrix; never
  imported by Python. `networkView` reads only `network`/`cycles`, draws canvas labels from data
  (no HTML), uses a fixed preset layout, and loads no extension.
- **CSP unchanged**, and a Python-rendered network and cycle table is the audit floor.

## Consequences

- A v0.7.0 reader still loads v0.8.0 run-data.
- Cytoscape's inserted stylesheet relies on the existing `style-src 'unsafe-inline'`; tightening it
  later needs a container style in eta's CSS.
- Refines ADR-0049 (the candidate becomes the chosen view library).
