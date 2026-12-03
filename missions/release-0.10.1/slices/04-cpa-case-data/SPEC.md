---
id: OPR.0.10.1.4
slice: 04-cpa-case-data
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Re-transcribe the four Falcone and Grayson 2021 SI structures and cited values byte-equal to the mission pins and build the case directory, seeds-only UMA and GFN2 plans, SOURCES, PM record, licence rows, README References and the early TJ transcription row body, with case check green."
depends_on: [OPR.0.10.1.2, OPR.0.10.1.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: ["tests/e2e/data/cases/cpa-aza-cope-falcone2021/**", tests/e2e/derive_case_pm.py, "docs/prd/v0.10.1/measurements/**", docs/licence-inventory.md, README.md, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The CPA 2-aza-Cope case data, plans and the early transcription row

## Intent

Re-transcribe the four Falcone & Grayson 2021 SI structures and the cited printed values
independently, byte-equal to the mission's pins, and build the case directory (`case.yaml`, XYZ,
graph, UMA and GFN2 seeds-only plans, SOURCES), the PM records, the licence-inventory rows, README
References and the early TJ transcription row body, with `case check` green (mission R10–R13; G4;
US-006; red team H-2, H-3, M-2, M-3, M-5, M-9, L-1; Q-D2, Q-D4).

Context the builder needs:
- **Transcription (R6, R11):** from TJ's planning copies of the article (DOI 10.1039/d0ob02458a) and
  its ESI (sha256s in mission §5 Case pins; the lead's brief names the folder), with the column-aware
  procedure exactly as mission R6, **without reading resolve's transcription or anyone's extracts**.
  Write `xyz/{A-1,TS-1-major,TS-1-minor,B-1}.xyz` in the pinned format; compare their sha256s with
  the pins; a mismatch is stop-and-report, never "fix to match". Quotes as mission §5's quote table;
  each value's canonical-JSON sha256 is `transcription.sha256_b` against the mission-derived
  `sha256_a` (the slice computes `sha256_a` from the mission's pinned strings with the same canonical
  JSON rule and records how).
- **Values:** mission §5 Literature values table (L1–L10, C1, C1b, C2, C3), written to the A1
  contract (mission §5): nested derivations (the L3′ example), `SIEnergy` ids
  `<structure id>.<quantity>` (`_dbe`/`_tol` on `e_sp`) each with its own `transcription`, values as
  strings with their printed digits, C rows `check_only_bool: true` with `checks_id`, derived rows with
  `quote: null` and `transcription: null`. `case check` recomputes every derived value; L3′/L4′ and
  C-rows must come out as listed. C2 is `known_mismatch`, confirmed
  (Q-S1, `confirmation_ref` "Q-S1"); every other value `unconfirmed` until TJ's early row.
  L5–L7, L9, L10 carry `conformers` "M06-2X/6-31G* gas at A-1/TS-1-major/TS-1-minor/B-1" (M-2).
- **M1 + graphs (R12, M-9):** derive A-1 and B-1 SMILES from the SI geometry (`DetermineBonds(charge=0)`,
  `AssignStereochemistryFrom3D`); record whether H13 is on O31 (A-1 expected) or N7 (B-1 expected);
  write the minima templates in AddHs(SMILES) order through the `_check_seed` match
  (`conformers/generate.py:138-183`) while `xyz/*.xyz` stay byte-identical; TS templates keep SI
  order with active atoms `[0, 1, 2, 5, 7, 10, 13, 31]` and forming bonds `[[5, 10]]` (SI order). Name
  the order beside every index list. Any failure of `DetermineBonds`, `_check_seed`,
  `_check_atom_order` (`orchestrator/run_plan.py:266-286`) or a perceived-vs-SMILES graph difference
  is stop-and-report; never hand-edit.
- **Plans (R13):** `plans/uma.plan.yaml` (level `uma`: `uma_direct`, P-RFO for TSs, FD frequency;
  refinement level `gfn2_alpb_toluene` on all four nodes, report-only), `plans/gfn2.plan.yaml` (level
  `gfn2`, `xtb_subprocess`). Pathways `major`/`minor` from A-1, `kind: ee`, single members (DV-08
  holds under seeds-only; say so in a plan comment, L-4). `seeds_only_bool: true` on every species
  binding's `conformer_options` and in `ensemble_options`; every TS binding sets
  `forming_window_angstrom` to TJ's Q-V1 value (if Q-V1 is unanswered when the rest is done, stop and
  report); `topology_policy` per mission T9 from PM2b. Test: `load_run_plan` + `bind_plan` succeed on
  both plans offline.
- **Comparisons and gates:** K1…K6 and K1g…K5g as mission §5. K1 `window` per T11 with basis
  `docs/prd/v0.10.1/measurements/PM.json`; K2 per T9/T11 once PM2b is in; all others `reported`.
- **PM records:** `docs/prd/v0.10.1/measurements/PM.json`, derived by a committed script
  (`tests/e2e/derive_case_pm.py`, stdlib only, taking the case id and the result files as arguments)
  from the precompute `result.json` files the lead names (PM1, PM2, PM2b, PM3), recording each source
  file's sha256, the eta sha `e946532`, the values in mission §5 Measurements, and
  `values_kcal_mol` per gated comparison (T11 basis). Paths as `<home>` placeholders.
- **SOURCES.md, licences, README:** SOURCES cites DOI + page ranges only (no file names), the licence
  facts (article "Licensed under CC-BY 3.0", p. 3656; ESI: none stated, © RSC footer as on the
  article), TS-1-major-2 as a near-duplicate, the 31 + 32 / 9 + 8 counts (L-1); add a "Third-party
  data" table to `docs/licence-inventory.md` (M-5); add Falcone & Grayson 2021 to README `###
  References` (it is only in the roadmap line at `2f7b09c`).
- **Early TJ row body (Q-D4, non-blocking):** written to the slice's scratch and named in the proof:
  every transcribed value with quote and locator, the index lists with their order, M1's proton
  positions, the T9 decision and PM2b evidence, Q-V1's applied value, the proposed K1/K2 windows (for
  Phase 3), and the confirmations requested. The lead sends it.
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
    carry no queue ids, seat addresses or home paths. No PDF, PDF file name or SI text (a `quote` is
    the one printed line holding the number).
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). `hacf-host.py job run --rig
    eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`; UMA `--ram-mb 6144` with an
    8 GiB `MemAvailable` floor (TJ C1); GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; exit 75 = busy, re-submit; a cap kill or timeout is
    stop-and-report; never lower a floor or retry larger.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them; `uv run --no-sync`.
  - **SR-5 Process:** `TMPDIR` on disk (never /tmp); every framework script with `python3`; Task 1
    `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`); `hypergraph_updater.py
    --from-diff <start> --apply` **once** after the commit (re-index first; a rerun needs `git restore
    spec/compiled/architecture.yml` and a disclosure); never edit `architecture.yml` by hand; ruff
    format oracle only `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude
    spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote; never touch older
    missions or `PRDs/`; no new dependency; never a bare `uv sync`. Commit under this machine's git
    identity ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model
    <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (version from
    `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify`. Ledger description cap
    2000 chars (compress above 1700).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in the tutorial and E2E docs;
    verified DOIs only; `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** The pins, indices and PM numbers are measured. Residual: PM2b and Q-V1 are external
inputs; the slice stops and reports if either is missing when the rest is done.

## Mini-requirements

1. Four XYZ files byte-equal to the pins; every quote and value transcribed independently.
2. `eta-rxncat case check …/case.yaml` exits 0; C1, C1b, C3 match; C2 confirmed known mismatch.
3. M1 recorded; minima templates in SMILES order; both plans bind offline.
4. PM.json derived by a committed script with source sha256s; K1 (and K2) windows per T11.
5. SOURCES, licence inventory, README References; `test_references` green.
6. The early TJ row body written.

## 3. Implementation Plan (Task List)

- [x] Index; independent transcription; sha256 comparison with the pins.
- [x] M1; graph templates; case.yaml values; `case check`.
- [x] Plans (after PM2b and Q-V1); bind tests.
- [x] PM.json script; SOURCES, licence inventory, README; required checks; row body; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** read resolve's, the architect's or the red team's extracts; never `-layout`.
- **DO NOT** hand-edit a SMILES, a proton position, an index list or a pinned value.
- **DO NOT** commit a PDF, a PDF file name, SI prose, a figure image, or any structure beyond the four.
- **DO NOT** run an engine; M1 and bind tests are offline.

## Proof contract

- [ ] Transcription sha256s vs the pins, and the procedure's command lines (requirement 1).
- [ ] `case check` output and exit code (requirement 2).
- [ ] M1 table and bind-test outcome (requirement 3).
- [ ] PM.json with its source sha256s; window arithmetic (requirement 4).
- [ ] `test_references` result; the early row body's path (requirements 5–6).

## Source material

- Mission §5 R10–R13, Case pins, Literature values, Measurements, T9, T11; `conformers/generate.py`,
  `orchestrator/run_plan.py`, `tests/e2e/data/e2e8/*.plan.yaml` (plan shape), `docs/licence-inventory.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.1.2 (the harness, `case check`), OPR.0.10.1.3 (seeds-only and the window fields);
  PM2b on the precompute runner; TJ's Q-V1 answer.
