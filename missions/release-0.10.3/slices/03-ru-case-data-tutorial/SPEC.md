---
id: OPR.0.10.3.3
slice: 03-ru-case-data-tutorial
mission: release-0.10.3
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "Re-transcribe the three Martinez 2022 SI structures byte-equal to the mission pins and build the Ru case directory, seeds-only UMA and GFN2 plans, the PM record from a default-off extension of derive_case_pm.py, the per-case and offline tutorial tests, the tutorial, README References and licence rows, and the early transcription row body, offline."
depends_on: [OPR.0.10.3.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: ["tests/e2e/data/cases/ru-metathesis-martinez2022/**", tests/e2e/derive_case_pm.py, "docs/prd/v0.10.3/measurements/**", docs/tutorials/ru-metathesis-martinez2022.md, docs/licence-inventory.md, README.md, "tests/unit/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Ru case data, PM record, tutorial (offline)

## Intent

Build the Ru case directory from an independent re-transcription that must equal the mission's pins byte for
byte, its seeds-only UMA and GFN2 plans, the PM record (with a small default-off extension of
`derive_case_pm.py`), the per-case and offline tutorial tests, the tutorial, the README References and licence rows,
and the early transcription row body (mission R9–R14). Offline: no engine.

Context the builder needs:
- **Pins, quotes, literature values, comparisons:** mission §5 "Case pins", "Literature values", "Comparisons",
  "Citations". Re-transcribe from TJ's copies (paths from the lead; never committed, never named) with POLICY R6
  **without reading resolve's files**; a mismatch is stop-and-report. The extraction notes in the pins section (the
  split ‡, the cut Table S3 rows, U+2212 kept in prose) are expected behaviour, not bugs.
- **Node ids:** `int4atrans` (a `ReactionGraph` node id must match `^[A-Za-z][A-Za-z0-9_.-]*$`; `4atrans` fails),
  `TS_trans`, `TS_cis`; the same strings are the case structure ids.
- **G-A/G-B/G-C/node E** come from slices 01–02: use the field names as built (read them at this slice's base).
- **Plans and graph:** mission R9 verbatim, including `optimizer_options: {max_steps: 300}` on the UMA TS level
  (G-D, from resolve's H-5 run) and `min_forming_stretch_overlap: 0.35` on both TS bindings in both plans. Pin both
  plans in `tests/unit/test_dump_stability.py` (v0.10.2 field note).
- **PM record (R9, R-1, R-2).** `tests/e2e/derive_case_pm.py` gains two additive, default-off options: a **sign**
  basis entry may be PM1-only when a structure has no converged PM2 (recorded `pm2: null` with the reason; a window
  entry still needs PM2), and `--basis-e ID=TO:FROM` (PM1 electronic energies) for K5. The CPA and NHC `PM.json`
  re-derive byte-equal with their original arguments (a proof command run by builder and auditor: source sha256
  list, output sha256, committed sha256); the extension is unit-tested on small synthetic `result.json` /
  `MANIFEST.json` fixtures under `tests/`. The Ru command is in mission R9. The tool's window margin stays 1.5 (R-1):
  K2 → [14.4, 20.0]. Expected: K1 [+8.583], K2 [18.489, 15.908], K5 [+6.902]; a different value is stop-and-report.
  Distances include `N75-H79` and `Ru0-H79` (H-3). PM2 is labelled "standalone P-RFO (precompute runner, eta
  `e946532`)" (H-4). The records are the 12-02 precompute (`<home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/`;
  the lead confirms the job dirs). H-5's pipeline record is cited in SOURCES with its sha256 (mission M-R4), never
  used as basis.
- **`case check` before TJ's early row (R-3):** every row is `unconfirmed`; with no `known_mismatch` (none is
  expected) `check_case` returns `[]`, so `case check` exits 0 and `case compare` would report the gated rows
  `unconfirmed_not_gated`. `test_ru_case.py` asserts every row `unconfirmed` and `check_case == []`. A
  `known_mismatch` here is stop-and-report.
- **Tutorial (R12)** and its offline proof `tests/unit/casestudy/test_ru_tutorial.py` (fake engine; a
  `perceived_graph` minimum; node E reaches `node_energies` and K5's `energy: e` selector computes).
- **Licence (R13):** re-check Crossref's `license` for 10.1021/acs.jpca.1c09336 and record it with the PDF's licence
  link; the article's extracted text names no licence.
- **Ledger.** Node `eta_rxncat_casestudy`; docs map to `eta_rxncat_scaffold`. Not `architecture.yml` in touches.
- **Seat rules:** mission §5 SR-1…SR-7 are normative. SR-1 matters most here: no PDF or SI file name anywhere
  committed. SR-6: every ΔG in the tutorial and SOURCES cites Grimme 2012.

## 1. The Confidence Mandate

**Score: 9/10.** Resolve's own transcription equals the 12-02 precompute inputs (max |Δ| 5e-9 Å), every literature
value recomputes, the graph key and Ru neighbours reproduce, and the plan shape bound offline (H-5's one-TS plan).
Residual: the PM tool extension is new; it is proven offline in this slice against the CPA and NHC bytes.

## Mini-requirements

1. The three XYZ equal the pins byte for byte (independent transcription).
2. `case.yaml` (family `ru`), graph, both plans, SOURCES exist; both plans bind; both pinned in
   `test_dump_stability.py`.
3. `PM.json` from the extended tool with the expected values; CPA and NHC re-derive byte-equal.
4. `eta-rxncat case check` exits 0 with every row `unconfirmed` (R-3).
5. `test_ru_case.py`, `test_ru_tutorial.py` green; K2g/K3g absent; K1/K5 sign, K2 window [14.4, 20.0].
6. Tutorial, README References (7 new entries), licence-inventory rows; `test_references.py` green.
7. The early row body (R14) in scratch for the lead.

## 3. Implementation Plan (Task List)

- [ ] Index; progress `executing`; re-transcribe; compare with the pins.
- [ ] Case directory, plans, graph, SOURCES; bind; dump-stability pins.
- [ ] Extend `derive_case_pm.py`; synthetic-fixture tests; CPA/NHC byte-equal proof; Ru `PM.json`.
- [ ] `test_ru_case.py`; `case check` list; tutorial + `test_ru_tutorial.py`; README; licence rows; early row body.
- [ ] Scrub; suites through the host line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read resolve's scratch transcription before your own matches or fails.
- **DO NOT** change the tool's window margin, any CPA/NHC output byte, or any `src/` file.
- **DO NOT** gate L3, L4, L6, L7, C3, any GFN2 value; never define K2g/K3g.
- **DO NOT** write "close to the paper's"; never call a G row gas-phase; never use the electron count as charge
  evidence (M-6).
- **DO NOT** hand-write a SMILES for the Ru complex; no conformer search on any node.
- **DO NOT** run an engine; no heavy command.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] Transcription equality (three sha256 vs the pins) and the extraction notes reproduced.
- [ ] `bind_plan` on both plans; the dump-stability pins added.
- [ ] CPA and NHC `PM.json` byte-equal re-derivation (commands, hashes); synthetic-fixture tests; Ru `PM.json` values.
- [ ] `case check` exit 0 with every row `unconfirmed`, asserted in `test_ru_case.py`.
- [ ] `test_ru_tutorial.py` green: a `perceived_graph` minimum, `node_energies`, K5 computed.
- [ ] README References diff; `test_references.py` green; Crossref licence check recorded.
- [ ] The early row body path (scratch).
- [ ] ruff check, ruff format oracle, mypy, full pytest (counts, skips), scrub: commands and exits.

## Source material

- Mission SPEC §5 (R9–R14, R-1…R-4, pins, values, comparisons, citations, M-R1…M-R5).
- `tests/e2e/data/cases/nhc-michael-wang2020/` (the shape), `tests/e2e/derive_case_pm.py`,
  `tests/unit/casestudy/test_nhc_case.py`, `test_nhc_tutorial.py`, `docs/tutorials/cpa-aza-cope.md`,
  `docs/case-studies/POLICY.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.3.2 (the contracts the case uses), and through it OPR.0.10.3.1.
