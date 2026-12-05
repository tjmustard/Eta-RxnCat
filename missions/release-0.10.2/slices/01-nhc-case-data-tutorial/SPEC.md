---
id: OPR.0.10.2.1
slice: 01-nhc-case-data-tutorial
mission: release-0.10.2
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Re-transcribe the four Wang et al. 2020 SI structures byte-equal to the mission pins and build the NHC case directory, seeds-only plans, PM record from a generalized derive_case_pm.py, the case TS-review helper, the per-case and offline tutorial tests, the tutorial, README References, licence rows and the early TJ transcription row body, all offline."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: ["tests/e2e/data/cases/nhc-michael-wang2020/**", tests/e2e/derive_case_pm.py, tests/e2e/case_ts_review.py, "docs/prd/v0.10.2/measurements/**", docs/tutorials/nhc-michael-wang2020.md, docs/licence-inventory.md, README.md, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The NHC case data, test-side tools and tutorial (offline)

## Intent

Re-transcribe the four Wang et al. 2020 SI structures and the cited printed lines independently,
byte-equal to the mission pins, and build the case directory (`case.yaml`, XYZ, graph, seeds-only UMA and
GFN2 plans, SOURCES), the PM record from a generalized `derive_case_pm.py`, the generic case TS-review
helper, the per-case and offline tutorial tests, the tutorial, README References, the licence rows and the
early TJ transcription row body (mission R1–R11; G1; US-001…US-004; red team H-1 (1, 5), M-2, M-3, L-2,
L-3, L-4, L-5; resolve R-1). Offline only: no engine runs.

Context the builder needs:
- **Transcription (R2):** from TJ's copies of the article and SI (sha256s in mission §5 Case pins; the
  lead's brief names the folder), with POLICY.md R6 exactly, **without reading resolve's, the architect's
  or the red team's extracts**. Write `xyz/{M4,R2,TS5RR,TS5SS}.xyz` in the pinned format (line 2 = the
  structure id, L-5); compare sha256s with the pins; a mismatch is stop-and-report, never "fix to match".
  Quotes are the pinned one-line strings; `sha256_b` is this slice's own NFC hash, `sha256_a` the mission's.
- **Values (R3):** mission §5 Literature values, written to the A1 contract: `SIEnergy` ids
  `<structure>.g_opt` / `<structure>.g_corr`; derived rows with `quote: null`, `transcription: null`;
  C1/C2 `check_only_bool: true`; L6 / L6p with `temperature_k: 298.15` and `standard_state` "1 atm" / "1 M",
  L6p `delta_n: -1`, both labelled "assumed, not printed" (Q-E7 A, L-2); L2 `known_mismatch`,
  `recomputed_value: "4.6"`. **Every** row `confirmation: unconfirmed` (TJ's early row confirms them in
  slice 02). Level strings and `conformers` exactly as mission R3. K1's description is "UMA gas-phase
  ordering of the relaxed TS pair (H86 on N85 in both)" (H-1 (1)).
- **`case check` gate (R-1):** with L2 unconfirmed, `eta-rxncat case check …/case.yaml` must print exactly
  the one code `known_mismatch_unconfirmed` (stderr `known_mismatch_unconfirmed: L2`) and exit 1. Any other
  finding is a defect to fix (or stop-and-report if it needs a value change). Resolve measured exactly this
  outcome on its scratch case (mission M-R4).
- **M1 + graph (R1, R5):** SMILES from the pinned geometry; minima templates in AddHs(SMILES) order through
  `orchestrator.run_plan.smiles_ordered`; TS templates in SI order with `active_atom_indices`
  [3, 69, 71, 85, 86]; expected SMILES in mission R5. Any failure of `DetermineBonds`, `smiles_ordered`,
  `_check_atom_order` or a perceived-vs-SMILES difference is stop-and-report; never hand-edit.
- **Plans (R4):** as mission R4; `load_run_plan` + `bind_plan` succeed offline on both; each TS's
  `reactant_key` holds M4 and R2 once each.
- **PM record (R6, M-2):** generalize `tests/e2e/derive_case_pm.py` (stdlib only):
  - `--structures`, `--basis <id>=<to>:<from>` (K1 = `TS5SS:TS5RR`), `--distances O69-H86,N85-H86,C3-C71`,
    and the gate kind per basis entry; `windows_kcal_mol` only for window gates (K1 has none);
  - distances from geometry files (PM1: the precompute inputs; PM2: `*.final.xyz`), SI 0-based; a
    non-numeric distance in a record raises `ValueError` (the NHC records' `named_distances_*` are error
    strings such as `"label mismatch (atoms are C69, N86)"`);
  - PM2 named "standalone P-RFO (precompute runner, eta `e946532`)", never "the full pipeline" (H-1 (5));
  - record the relaxation split (TS5RR −8.91, TS5SS −4.44 kcal/mol), PM1's ΔΔE‡ −1.061 and the PM1 TS max
    forces (0.020 / 0.021 Eh/bohr) for slice 02's proton panel;
  - write `docs/prd/v0.10.2/measurements/PM.json` from the precompute records the lead names; expected
    `values_kcal_mol.K1` = [+0.487, +3.548] (resolve, from the records); paths as `<home>` placeholders;
  - **proof command (M-2 (a)):** re-derive the CPA `docs/prd/v0.10.1/measurements/PM.json` with the CPA
    arguments, byte-equal; record the source sha256 list, the output sha256 and the committed sha256. The
    auditor runs the same command;
  - **unit test:** the generalized logic on small synthetic `result.json` / `MANIFEST.json` fixtures
    committed under `tests/` (no read under `<home>`, no skip): structures, basis, window-only-for-window,
    the `ValueError` on a non-numeric distance.
- **TS-review helper (R7, G-2, G-3, L-4):** `tests/e2e/case_ts_review.py CASE_YAML PLAN SCHEDULER_RUN STORE
  --out DIR` as mission R7. Its offline test runs it on the store `test_nhc_tutorial.py` produces; a store
  without Hessian rows gives `mode_unavailable` rows, asserted, never skipped; a failed TS unit gives a row
  with its `failed_reason`.
- **Per-case test (R8):** `tests/unit/casestudy/test_nhc_case.py` as mission R8, including the R-1 finding
  list and "K1 has no window".
- **Tutorial (R9, M-3):** `docs/tutorials/nhc-michael-wang2020.md` per mission R9 (content, wording rules,
  citations). Offline proof: new `tests/unit/casestudy/test_nhc_tutorial.py`, a two-reactant toy
  (`reactant_node_ids: [M4, R2]`) with the fake engine, after `tests/unit/test_tutorial_runner.py`'s
  pattern; leave `test_tutorial_runner.py` unchanged (mission T5). The toy confirms L2 in its own copy so
  that the tutorial's `case check` block passes; the committed case stays unconfirmed.
- **SOURCES, licences, README (R10):** as mission R10, including the L-3 sentence and the Table S1 note.
- **Early TJ row body (R11):** written to the slice's scratch and named in the proof: every printed value
  with quote and locator; the structures, index lists and active set; M1's proton positions; the explicit
  confirmation request for L2 as a known mismatch and for L4 (the K1 anchor); TJ's 12-04 seed lines as
  "unsure, provisional". The lead sends it.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise without
    a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages carry no queue
    ids, seat addresses or home paths. No PDF, PDF file name, SI prose or download stamp.
  - **SR-2 Heavy runs:** none in this slice. The full CPU suite goes through the host line: `hacf-host.py
    job run --job <name> --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<host check> && <command>'` (6 GiB
    floor; no `--gpu`). Exit 75 or 3 means re-submit, never a verdict (3 also wakes the lead).
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`.
  - **SR-4 Lessons:** unit-suffixed keys; order-free lists; doc claims derived from records; SI 0-based
    indices (the precompute's 1-based labels converted in one place, tested against the committed
    geometry); `uv run --no-sync`.
  - **SR-5 Process:** `TMPDIR` on disk; every framework script with `python3`; Task 1 `python3
    .agents/scripts/hyper_codegraph.py index`; `hypergraph_updater.py --from-diff <start> --apply` once after
    the commit; never edit `architecture.yml` by hand; ruff format oracle with `--extend-exclude spec/archive
    --extend-exclude spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote; never touch older missions or
    `PRDs/`; no new dependency. Commit ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness)
    · model <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (from
    `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify` or `--amend`.
  - **SR-6 Citations:** every ΔG shown cites Grimme 2012 (DOI 10.1002/chem.201200497); every paper relied on
    is in README `### References` and re-cited in the tutorial; verified DOIs only; `test_references` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** Resolve measured the pins, M1, A2, plan binding and the `case check` outcome on a scratch
case (mission M-R1…M-R5). Residual: the generalized PM script must still re-derive the CPA record byte for
byte, and the bimolecular toy is new; both are proven in this slice before commit.

## Mini-requirements

1. Four XYZ files byte-equal to the pins; every quote transcribed independently (R2).
2. `case.yaml` per R3; `case check` gives exactly `known_mismatch_unconfirmed: L2` (R-1).
3. M1 recorded; graph templates per R1/R5; both plans bind offline (R4).
4. `derive_case_pm.py` generalized; PM.json written; CPA byte-equal proof command; synthetic-fixture test (R6).
5. `case_ts_review.py` with G-2's start → end audit, failed-unit rows and its offline test (R7).
6. `test_nhc_case.py` (R8) and `test_nhc_tutorial.py` green; the tutorial written (R9).
7. SOURCES, licence inventory, README References; `test_references` green (R10).
8. The early TJ row body written (R11).

## 3. Implementation Plan (Task List)

- [ ] Index; independent transcription; sha256 comparison with the pins.
- [ ] M1; graph; plans; bind tests; `case.yaml`; `case check` (R-1 outcome).
- [ ] `derive_case_pm.py` generalization; PM.json; CPA proof command; synthetic-fixture test.
- [ ] `case_ts_review.py` and its offline test; `test_nhc_case.py`.
- [ ] Tutorial; `test_nhc_tutorial.py`; SOURCES, licence rows, README References.
- [ ] Early row body; required checks; CPU suites through the host line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read resolve's, the architect's or the red team's extracts or scratch; never `-layout`.
- **DO NOT** hand-edit a SMILES, a proton position, an index list or a pinned value; do not mark any row
  confirmed in the committed case.
- **DO NOT** write "UMA reproduces the paper's sign", "as the paper does", "close to" or "the full pipeline"
  (H-1).
- **DO NOT** change `src/` or `tests/unit/test_tutorial_runner.py`.
- **DO NOT** commit a PDF, a PDF file name, SI prose, a figure, or any structure beyond the four.
- **DO NOT** run an engine.

## Proof contract

- [ ] Transcription sha256s vs the pins, and the procedure's command lines (requirement 1).
- [ ] `case check` stdout, stderr and exit code (requirement 2).
- [ ] M1 table and bind-test outcome (requirement 3).
- [ ] PM.json with its source sha256s; the CPA byte-equal proof command, its output sha256 and the committed sha256 (requirement 4).
- [ ] `case_ts_review.py` offline test result, naming the `mode_unavailable` and failed-unit rows (requirement 5).
- [ ] Unit test results and CPU suite counts with the `job run` line and exit (requirements 6–7).
- [ ] The early row body's path (requirement 8).

## Source material

- Mission §5 R1–R11, Case pins, Literature values, Comparisons, Resolve measurements, Finding dispositions.
- `tests/e2e/data/cases/cpa-aza-cope-falcone2021/**` (shape), `tests/unit/casestudy/test_cpa_case.py`,
  `tests/unit/test_tutorial_runner.py`, `tests/e2e/derive_case_pm.py`, `tests/e2e/five_tier.py:1971`
  (`ts_review`), `src/eta_rxncat/orchestrator/run_plan.py` (`smiles_ordered`, `bind_plan`),
  `src/eta_rxncat/casestudy/`, `docs/case-studies/POLICY.md`, `docs/tutorials/cpa-aza-cope.md`,
  `docs/licence-inventory.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- None inside the mission. External: the precompute records the lead names (12-02, eta `e946532`); TJ's
  copies of the article and SI.
