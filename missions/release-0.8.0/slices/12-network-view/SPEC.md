---
id: OPR.0.8.0.12
slice: 12-network-view
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Draw the reaction network and energetic-span cycles in the review bundle with vendored, pinned Cytoscape.js 3.35.0 under the unchanged CSP, with a Python-rendered static network and cycle table as the audit floor."
depends_on: [OPR.0.8.0.11]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_review
parent: null
hacf_touches: ["src/eta_rxncat/review/assets/**", src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/run_data.py, "src/eta_rxncat/review/schema/**", "tests/unit/review/**", pyproject.toml, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Read-only network view — vendored Cytoscape.js 3.35.0, `networkView`, static tables, M12

## Intent

Draw the reaction network and the energetic-span cycles in the review bundle with vendored,
pinned Cytoscape.js 3.35.0 under the unchanged CSP, with a Python-rendered static network and cycle
table as the JS-free audit floor (mission R17–R19, R40; G13; US-010; TJ Q-B4 B).

Context the builder needs:
- **Pin (resolve PM5, `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm5/README.md`):**
  `cytoscape` 3.35.0 (npm, published 2026-11-10; GitHub tag v3.35.0 = commit 72c580c2), file
  `package/dist/cytoscape.min.js`, 442752 bytes, sha256
  `71fa9ebec21a7ca2c40cff6aacc30d1f6464e363662ad4b2c197e1adc770cd94`; tarball
  `dist.integrity` `sha512-sMvBIXiGMnhkCaWz2R06FwF/27MNlS+Tqvi17foO9UhnUg3XGZccKjxsvEqQFAQYMSSZmN5SxYzUYlQ0DOJJ3g==`,
  `dist.shasum` `2049a927b5f2cf9501e23cadeb27e59d831ea750`. Download the tarball into a new empty dir
  under `TMPDIR`, verify integrity and shasum before extracting, copy the file **unmodified** to
  `src/eta_rxncat/review/assets/cytoscape.min.js`, and verify its sha256.
- **Licences:** `LICENSE-cytoscape.txt` = Cytoscape's MIT text (tarball LICENSE, byte-identical to
  the tag's, sha256 `eb319c6e…2203`) **plus** the MIT texts of the three packages bundled in the
  min.js: heap 0.2.7, lodash 4.18.1, gl-matrix 3.4.3 (PM5 `licences/`; versions from the tag's
  `package-lock.json`). Extend `assets/SOURCES.md` with a Cytoscape section in the 3Dmol section's
  shape (package, tarball URL, retrieved date, integrity, file sha256, licence inventory) and the
  **recorded and reviewed sink hits** (PM5 `sinks.txt`: lodash's `Function("return this")` global
  fallback, `new Blob` in image export, one `createElement("style")` for container positioning,
  licence-comment URLs; zero network sinks) beside the runtime zero-violation evidence. Extend the
  asset sha256 test (`tests/unit/review/test_assets.py`) and the wheel/package-data check (scaffold:
  `pyproject.toml` package data if assets are listed explicitly — check how 3Dmol is included).
- **CSP (R19):** `CONTENT_SECURITY_POLICY` (`review/bundle.py:35-38`) stays **byte-identical**
  (a test pins the string). PM5 found 0 violations under it in Chrome and Firefox; Cytoscape's
  inserted `<style>` is allowed by the existing `style-src 'unsafe-inline'`.
- **Component (R17):** `EtaView.networkView(element, runData, id) -> {update, destroy}` in
  `assets/eta-view.js`, following the v0.7.0 component contract (see the existing components and
  the helpers `make`, `empty`, `inert` at :42-105). It reads only `runData.network` and
  `runData.cycles` (slice 11). Labels via Cytoscape's canvas `label` style from element data; never
  HTML labels, never `innerHTML`-class sinks in eta's code (the existing sink scan stays forbidding
  for `eta-view.js`). Deterministic preset layout computed in JS from `network` by a fixed rule:
  cycle states on a ring in cycle order; other nodes layered by tier, ordered by id within a tier;
  no randomised or force layout. Node colour/shape by kind and status (pruned, failed, stopped
  distinct); TDI/TDTS marked. Node click calls the existing components by id. No Cytoscape
  extension is vendored or used.
- **Audit floor (R18):** `bundle.py` renders into `index.html`, in Python, a network table (node,
  kind, tier, pathway, status, template used, G_rel per level) and a cycle table (states, δE, TDI,
  TDTS, TOF_span, TOF_sos, X_TOF). The view never rests on JS alone. The bundle's host-data scan
  covers the new tables.
- **M12 smoke (R40):** extend the existing Playwright M12 (`tests/unit/review/m12_stub.py`,
  `test_m12_stub.py`; check its markers and how it is run) to register a `securitypolicyviolation`
  listener and assert **0** violations in Chrome and Firefox, on stubs and on a real bundle built
  from a 3-node toy cycle with known TDI/TDTS; assert a non-zero canvas bounding box, rendered node
  count = `len(network.nodes)`, and that a hostile label string (`<img src=x onerror=…>`) renders as
  text (no element created). Run browsers niced; no network.
- **Two export fixes from the slice 11 audit (mission R65, replan 13).** These are
  `review/export.py` code from slice 11 (closed), and the network view reads both.
  - **Pruning code from the gap alone.** `_pruning_code` (`export.py:1057-1063`) says "above"
    only when nodes were pruned. In the audit's repro (the toy plan with Dx's pathway removed:
    gap 3.9998 > threshold 1.5, nothing prunable, own reason "> threshold … pruned the 0") it
    exports `ddG_dagger_not_above_threshold`. The new rule follows the decision's own branch
    (`orchestrator/selectivity.py:248`):
    - `no_valid_member:<p>` is kept as is;
    - otherwise, `ddG_dagger_above_threshold` when `ddG_dagger_kcal_mol > threshold_kcal_mol`, else
      `ddG_dagger_not_above_threshold`.
    - Whether anything was pruned is `pruned_node_ids`, which can be empty under "above".
    - **No new code value.** `reason_code` is a `Code` pattern string, not an enum
      (`run_data.py:508`), and the shipped v0.7.0/v0.7.1 readers ignore the whole optional
      `network` key (`extra="ignore"`, the slice 11 audit's loader check). So ADR-0049's version
      rule is not engaged.
    - Update the `NetworkPruning` docstring at `run_data.py:684-689` to this rule ("above" may
      prune nothing), regenerate the schema, and keep the drift test green.
    - Test: the audit's repro gives `ddG_dagger_above_threshold` with `pruned_node_ids == []`.
      A pruning case and a below-threshold case keep their codes.
  - **The gap only on the energy level.** `export_run_data` matches a candidate's ddG‡ by
    `(candidate, pathway, engine identity)` (`export.py:845-848`). Two levels whose TS units share
    the energy level's identity (they differ only in options, as the toy `high` and `extra` do)
    would both show it.
    - `export_scheduler_run` clears the gap on every candidate whose run is not at
      `energy_level_id`, and builds `RecordSelectivity` for that level only. The v0.7.0
      `export_run_data` path is unchanged (its byte tests stay green).
    - Test: a plan whose TS has units at `high` and `extra` with one identity shows the gap on
      `high`'s run only.
- **Ledger:** review (≤ 1700 after slice 01); scaffold if package data changes.
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The pin, integrity, licences, sinks and CSP were measured at resolve (PM5) in both
browsers. Residual: headed/hardware rendering and large graphs were not measured (PM5 "not
proven"); the bundle's graphs are small.

## Mini-requirements

1. `cytoscape.min.js` is byte-identical to the pinned file (sha256 test), with its MIT texts and the
   three bundled licences, and a `SOURCES.md` section listing the reviewed sink hits.
2. The CSP string is unchanged.
3. `networkView` follows the component contract, reads only `network`/`cycles`, uses a deterministic
   layout and no HTML labels.
4. The static network and cycle tables are present in `index.html` without JS.
5. M12 shows 0 CSP violations in Chrome and Firefox on stubs and the real bundle, a non-zero canvas,
   the right node count, and an inert hostile label.
6. The default suite is green.
7. The pruning code follows the gap against the threshold (the audit's repro reads "above"), and
   only energy-level candidates carry the ddG‡ gap (R65).

## 3. Implementation Plan (Task List)

- [ ] Index.
- [ ] Fetch, verify and vendor the file; licences; `SOURCES.md`; asset tests.
- [ ] `networkView` in `eta-view.js`; layout rule.
- [ ] Static tables in `bundle.py`; host-data scan.
- [ ] M12 extensions.
- [ ] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** loosen the CSP, load anything over the network, or vendor any build but the pinned one.
- **DO NOT** use HTML labels, `innerHTML`-class sinks in eta's JS, or a Cytoscape extension.
- **DO NOT** let any Python module import the asset.

## Proof contract

- [ ] The integrity, shasum and sha256 checks and the licence files (requirement 1).
- [ ] The CSP pin test (requirement 2).
- [ ] The component and layout tests (requirement 3).
- [ ] An `index.html` excerpt of both tables with JS disabled (requirement 4).
- [ ] M12 results per browser × input (violations, canvas box, node count, hostile label)
  (requirement 5).
- [ ] The required checks exit 0 (requirement 6).
- [ ] The pruning-code repro test and the energy-level gap test, plus the schema drift test
  (requirement 7).

## Source material

- Mission R17–R19, R40; ADR-0049; `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm5/`.

## Intent visual

The network view: cycle states on a ring, other nodes layered by tier, TDI/TDTS marked, pruned nodes
distinct; beside it, the static tables. TJ judges it at Phase 3 (slice 16).

## Status

- compiled

## Dependencies

- OPR.0.8.0.11 (RunData sections).
