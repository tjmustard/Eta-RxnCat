---
id: OPR.0.10.3.5
slice: 05-verdict
mission: release-0.10.3
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "After TJ's Phase 3 answer, set version 0.10.3, write the CHANGELOG with every expected-vs-actual, add the README case-study entry and move v0.10.3 Planned to Built under TJ's citation rule, mark DISCREPANCIES, export the scrubbed design documents, run the suites, and hand back for the push only once TJ has approved ADR-0094."
depends_on: [OPR.0.10.3.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.3/**", tests/e2e/data/cases/ru-metathesis-martinez2022/SOURCES.md, docs/tutorials/ru-metathesis-martinez2022.md, tests/unit/test_dump_stability.py, tests/unit/test_package.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: v0.10.3 verdict (release files, Roadmap move, design export, lore gate)

## Intent

After TJ's Phase 3 answer, set the version to 0.10.3, write the CHANGELOG with every expected-vs-actual stated
honestly, add the README case-study entry and move v0.10.3 from Planned to Built under TJ's citation rule, mark
DISCREPANCIES, export the scrubbed design documents, run the CPU suites, and hand back for the push only once TJ has
approved ADR-0094 (mission R19–R21; H-1). No heavy re-run (the v0.10.1 slice 07 / v0.10.2 slice 03 precedent).

Context the builder needs:
- **Release files (R19):** 0.10.3 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`; CHANGELOG `[0.10.3]`
  keeps slices 01–02's `[Unreleased]` lines word for word, and states expected vs actual for: the GFN2 TS outcomes
  (expected `missing`); σ provisional (true σ = 1); the per-TS threshold 0.35 with each TS's margins (ADR-0094); node
  E (additive; future candidate deltas show the new table); GFN2's minimum moving the N–H proton to Ru; the metal
  bond rule deferred to v0.10.4; G-E deferred; TJ's Phase 3 record (his words, the page doc id, the date, any
  promotion sha). README pitch/Features and a "Case studies" entry for the Ru tutorial. DISCREPANCIES marked. The
  verdict block from real CPU suite runs (counts, skips); E2E skips read from slice 04's record.
- **Touches include `tests/unit/test_dump_stability.py` and `tests/unit/test_package.py`** (a Phase 3 promotion
  adds counted records; the version pin) — v0.10.2 field note.
- **Roadmap (R20; TJ 12-04, lead ruling 6):** v0.10.3 Planned → Built citing only Martínez 2022, the citation
  **copied from README at `cbd0671`** (`git show cbd0671:README.md`), never re-typed; Peschek is not on the Built line.
  The Planned list keeps TJ's Q-O1 order minus v0.10.3 (v0.10.4 charged, v0.10.5 Ir, v0.10.6 Pd, v0.10.7 Yu, v0.10.8
  Ni, v0.10.9 Rh, v0.11.0, the Eta-TSOpt line); renumber nothing. Quote the Roadmap and References diffs in PROOF.
- **Design export (R21):** `python3 tools/publish_scrub.py export` of the archived Draft_PRD and RedTeam_Report (paths
  and hashes in the mission NOTES.md) into `docs/prd/v0.10.3/design/`, one call per file; sweep the exported copies
  for `\.pdf\b`, `\.zip\b`, `_si_` and SI/PDF `.xyz` file names (repo paths such as `xyz/int4atrans.xyz` stay, L-2),
  replace each with its citation, record both counts; `test_references.py` green after the export.
- **Lore gate (H-1, TJ Q-F6):** `python3 .agents/scripts/hyper_lore.py list --json` shows ADR-0094 `CANON` before the
  hand-back for the push. If it is still PROPOSED, the slice finishes everything else and stops at "ready, waiting on
  TJ's lore approval of ADR-0094"; the seat never approves lore.
- **Ledger.** Node `eta_rxncat_scaffold`. Not `architecture.yml` in touches.
- **Seat rules:** mission §5 SR-1…SR-7 are normative; SR-6: every ΔG in CHANGELOG/README cites Grimme 2012.

## 1. The Confidence Mandate

**Score: 9/10.** The verdict follows v0.10.2 slice 03's proven shape. Residual: TJ's Phase 3 answer and his lore
approval set its timing, not its content.

## Mini-requirements

1. 0.10.3 everywhere; CHANGELOG `[0.10.3]` with every expected-vs-actual; README case-study entry.
2. R20's four Roadmap gates, with the citation copied from `cbd0671`.
3. DISCREPANCIES marked; verdict block from real suite runs.
4. Design export with 0 PDF/SI names (both sweep counts); scrub exit 0; `test_references.py` green.
5. ADR-0094 CANON before the hand-back for the push, or the slice stops waiting on it.

## 3. Implementation Plan (Task List)

- [x] Index; progress `executing`; release files; CHANGELOG; README; Roadmap move; DISCREPANCIES.
- [ ] Design export + sweep; suites through the host line; lore check; scrub; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** re-run any heavy E2E; never re-type a citation; never renumber a Planned line.
- **DO NOT** approve lore, push, tag or promote.
- **DO NOT** write that UMA reproduces or is close to the paper's values (H-4).
- **DO NOT** read `spec/archive/` except through `publish_scrub.py export` of the two named files; never read
  `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] Version diff; CHANGELOG `[0.10.3]` text with the expected-vs-actual rows.
- [ ] README Roadmap and References diffs; the `cbd0671` source line of the copied citation.
- [ ] Export commands, both sweep counts, scrub exit 0, `test_references.py` green.
- [ ] The lore list line for ADR-0094 (CANON, or the stop).
- [ ] ruff, ruff format oracle, mypy, full pytest (counts, skips), scrub: commands and exits.

## Source material

- Mission SPEC §5 (R19–R21), `missions/release-0.10.2/slices/03-verdict/` (the shape), README at `cbd0671`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.3.4 (audited), TJ's Phase 3 answer, and TJ's approval of ADR-0094 before the push.
