---
slice: OPR.0.8.0.12
candidate_sha: 3a2d8ce
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 3570 passed; ruff, format
  oracle, mypy exit 0; M12 Chrome and Firefox 0 CSP violations on stub and real
  bundle"
---

# Execute proof: OPR.0.8.0.12 network view, static tables, M12

Builder record, not a QA verdict. Start `303bfaa`; code commits `3f1f97a` (vendoring, blocked) and
`3a2d8ce` (the rest). The range also holds resolve's replan 14 (`e3104b2`).

## Required checks (at 3a2d8ce's tree)

| Command | Exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1023 files) |
| `uv run mypy` | 0 (101 source files) |
| `timeout 3600 uv run pytest -q` (TMPDIR and ETA_RXNCAT_XTB set) | 0: 3570 passed, 4 skipped, 203 deselected |
| `timeout 3600 uv run pytest tests/unit/review -q` | 0: 184 passed |

## Proof contract

1. **Pin and licences.** `sha256sum`: cytoscape.min.js `71fa9ebe…cd94`, LICENSE-cytoscape.txt
   `b69b6681…37ce` (re-run this session). The tarball integrity `sha512-sMvB…J3g==` and shasum
   `2049a927…a750` were verified before extraction in the first session (`3f1f97a`) and are
   recorded in `assets/SOURCES.md`; this session did not download the tarball again.
   Tests: `test_assets.py` (build sha and size, four MIT texts, SOURCES section and sink hits,
   wheel contents). No pyproject change: `artifacts` already ships `review/assets/*`.
2. **CSP.** `CONTENT_SECURITY_POLICY` unchanged; `test_bundle.py::test_policy_is_the_stated_one_and_first`.
3. **Component and layout.** `EtaView.networkView`; browser checks (`m12/checks.txt`): nodes drawn =
   `len(network.nodes)`, first state at the top of the ring, a second mount gives identical
   positions, destroy empties the element, labels are canvas labels. The sink scan on eta-view.js
   passes (`test_bundle_scans.py`).
4. **Static tables, JavaScript off.** `m12/chrome-real-nojs.png`; both browsers, both inputs:
   "tables readable with JavaScript off". Excerpt of the real bundle's page text:

       Reaction network: Node | Kind | Tier | Pathway | Status | Template used | G / Eh (low)
       TSx | transition_state | 1 | exo | computed | TSx1 | -99.83240733
       Catalytic cycles: c (low, 298.15 K) | R 0.00, TSx 4.00, R@2 0.00, TSn 0.00 | dE 4.00 |
       TDI R | TDTS TSx | TOF_span 7.27e+09 | TOF_sos 7.23e+09 | X_TOF R 0.998, TSx 0.998, ...
5. **M12** (`m12/checks.txt`, `total failed: 0`). Playwright 1.65.2 throwaway under TMPDIR, niced,
   headless, file://, bypass_csp never set.

| Browser | Input | CSP violations | Canvas (3 layers) | Nodes drawn / document | Hostile label |
|---|---|---|---|---|---|
| Chrome 158.0.8127.36 | stub | 0 | 1352x520 | 6 / 6 | canvas text; 0 images, 4 scripts, no dialog |
| Chrome 158.0.8127.36 | real toy run | 0 | 1352x520 | 5 / 5 | n/a |
| Firefox 159.0 (Playwright build) | stub | 0 | 1352x520 | 6 / 6 | same as Chrome |
| Firefox 159.0 (Playwright build) | real toy run | 0 | 1352x520 | 5 / 5 | n/a |

   Each page also had a negative control (a remote image is blocked and reported). Real bundle:
   toy scheduler run on the fake engine, cycle R, TSx, R@2, TSn (three distinct nodes), TDI R,
   TDTS TSx. The toy graph has no edges, so edge drawing is shown on the stub only (6 edges).
   The v0.7.0 smoke driver rerun on the v0.7.0 stub bundle passes every check except one,
   "frequency options" (expects 2; the stub has had 5 rows since v0.7.0 slice 16); the same single
   failure occurs on a bundle built at `303bfaa` (`m12/v070-driver-*.txt` are the 3a2d8ce runs).
6. Required checks: the table above.
7. **R65.** `test_scheduler_export.py::test_a_gap_above_the_threshold_with_nothing_to_prune_reads_above`,
   `::test_only_the_energy_levels_units_carry_the_gap`; the existing above, below and
   no_valid_member cases and the schema drift test pass.
8. **R66.** `::test_state_keys_keep_the_plan_order_through_canonical_bytes` (with the `R@2`
   repeat), `::test_a_refused_cycle_still_has_state_keys`,
   `::test_a_key_outside_state_keys_is_refused`,
   `::test_a_document_without_state_keys_loads_and_leaves_the_key_out`; `test_bundle.py`: both
   layouts, the v0.7.0 stub's file set and `index.html` sha256 `6a57f2c4…5d5fa17` (computed from a
   worktree at `303bfaa`), table without `state_keys`, cycles without a network.

## Ledger

`ensure-node --from-spec` added `review/bundle.py` to `eta_rxncat_review` (globs skipped;
pyproject.toml and the ledger skipped as owned elsewhere; no entry dropped). `apply-review`
description 1402 -> 1635 chars (`jq` count of the patch; cap 1700), run before the updater, so it
stamped the node audited and clean until the updater marked it dirty. The updater ran once from
`303bfaa`, exit 0; no lore stale marks.

## Residue

1. M12 stays a throwaway recorded smoke (drivers in `m12/*.py.txt`), not a pytest.
2. Not covered: headed browsers, hardware WebGL, Safari, large graphs.
3. The first browser run used a degenerate cycle (all G_rel 0); it was fixed and rerun. Only the
   rerun's checks and screenshots are kept.
