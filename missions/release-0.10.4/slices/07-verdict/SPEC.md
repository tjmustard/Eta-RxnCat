---
id: OPR.0.10.4.7
slice: 07-verdict
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "After TJ's Phase 3 answer, set version 0.10.4, write the CHANGELOG with every expected-vs-actual and any failing ensemble verdict stated plainly, move v0.10.4 to Built with its citations and add the two pre-optimisation-window roadmap items, fill the tutorials' three-column tables, mark DISCREPANCIES, update the dump counts for promoted files, and hand back for the push once TJ has approved the three ADRs."
depends_on: [OPR.0.10.4.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [pyproject.toml, src/eta_rxncat/__init__.py, uv.lock, README.md, CHANGELOG.md, "docs/prd/v0.10.4/**", docs/tutorials/cpa-aza-cope.md, docs/tutorials/nhc-michael-wang2020.md, docs/tutorials/ru-metathesis-martinez2022.md, tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md, tests/e2e/data/cases/ru-metathesis-martinez2022/SOURCES.md, tests/unit/test_dump_stability.py, tests/unit/test_package.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Verdict: version 0.10.4, CHANGELOG, README status and Roadmap, tutorials, DISCREPANCIES

## Intent

After TJ's Phase 3 answer and his approval of the three ADRs, close v0.10.4:
- set the version to 0.10.4;
- write the CHANGELOG with every expected vs actual;
- update the README status and move v0.10.4 from Planned to Built, keeping its citations;
- add the two pre-optimisation-window roadmap items;
- finish the tutorials per TJ Q-I4 A and Q-I6 A;
- mark DISCREPANCIES and update the dump-stability counts for any promotion;
- run the suites and hand back for the push.

Mission R27–R31; G4. CPU only.

**Context the builder needs:**

- **Gate before starting.** TJ's Phase 3 answer for slice 06's batch, which includes slice 03's candidates, exists. Any promotion has been copied by the operator and committed by the lead (SR-3). The push also waits on TJ's approval of:
  - the identity ADR;
  - the dedup ADR (amended 12-07: ADR-0098, which supersedes ADR-0096; slice 09 already required it CANON). TJ approved it at `b60ec0a` on 12-08, with decision 8;
  - the pre-optimisation-window ADR.

  If any is still PROPOSED when this slice is done, say so in the hand-back. The slice does not wait on them.
- **Version (R27).** `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock` (the project's own version line only) move to 0.10.4. `tests/unit/test_package.py` asserts it.
- **CHANGELOG `[0.10.4]` (R27).** One entry per slice, with expected vs actual:
  - the identity gate and its codes;
  - the plan fields and NHC's tutorial plan change (T1);
  - slice 03's per-node outcomes;
  - the dedup fallback and the chunked RMSD (same results, memory measured), superseded within the version by the pairing (slices 08–11: D, B, B_H, the free-rotor rule (ADR-0098 decision 8, TJ b′), the regression inventory, the NHC before/after, 45 → 51 on the stored block);
  - **(replan 12-08) slice 13, stated as a user-facing change:**
    - the NHC case now needs a user-supplied SI (`ETA_RXNCAT_SI_DIR`; the tutorial's "Obtaining the SI"), and its tests skip without it;
    - the history rewrite of 12-08 and its map (`docs/history-rewrite-2026-12-08.md`);
    - CREST's launch and the E2E probe no longer inflate a job's memory (T15);
    - NHC's v0.10.4 results ship as numbers only (T16);
    - Q-I3-R's note on the Ru rows (T14).

    The tutorials' NHC three-column table is numeric only.
  - ROADMAP: the mirror/degeneracy check moving onto the pairing next version, under its own ADR (TJ Q-D3 B);
  - the ensemble options and records;
  - slice 06's values;
  - every stop-and-report and how TJ ruled.

  **Q-I6 A:** a failing ensemble row is stated plainly, with its value and gate, and does not block the release.
- **README (R28).**
  - The status section names v0.10.4.
  - **Roadmap:** move the v0.10.4 bullet from "Planned, not yet built" to "Built", keeping every citation it carries (TJ 12-04: citations move with items).
  - **Add, under the v0.11.0 bullet or beside it (R30), no new citation:**
    - "derive the pre-optimisation conformer window per chemistry and level of theory from the re-rankings every run records" (TJ 12-06 ~02:50Z);
    - **"Revisit the pre-optimisation conformer window"**, a research item (TJ 12-06 ~03:30Z). Input: the per-case re-ranking, gap and window that v0.10.4 onward records. Output: a review page for TJ. The 8.7 kcal/mol window stands until then, and changes only on TJ's word.
  - **Add under v0.10.5 (amended 12-07; the advisor accepted resolve's Eta-SymRMSD triage, 19:31Z), with no new citation.** Each line carries any citation its subject already has in README References, and only DOIs already verified there:
    - the mirror/degeneracy check moving onto the pairing, under its own ADR (TJ Q-D3 B);
    - **pairing hard cases II:** an ML6 near-spherical-cage exactness test, a BINOL-scale M/P pair, η5→η3 slippage, μ-H bridging and CF3 rotors (whether ADR-0098 decision 8's free-rotor rule should cover heavy terminal rotors; amended 12-08, TJ b′), as unit tests that use slice 10's rigid frame where a move must not be absorbed by the fit;
    - **energy and rotational-constant pre-filter:** a TJ question with numbers, decided on slice 06's ADR-0044 flag data (the merges a 0.05 kcal/mol energy gate would have refused). This version does not change the dedup;
    - **import ban:** `irmsd` and `molalignlib` in `FORBIDDEN_IMPORTS`, and a test that `src/` never imports spyrmsd, rustworkx or networkx (all dev-only);
    - **runtime scaling of the dedup:** only if slice 06 shows dedup above about 10 % of a run's wall time. Otherwise write "not needed: slice 06 measured X %".
  - `docs/ROADMAP.md` is **untracked** in the main checkout: a skeleton, never committed. Do not create, stage or commit it unless the lead rules otherwise; say in the proof which you did.
  - Every paper relied on stays in README References. `test_references.py` green.
- **Tutorials (R29, Q-I4 A).** Fill slice 05's side-by-side tables in the three tutorials from slice 06's records: shipped single-conformer value, v0.10.4 re-run value and ensemble value. Add:
  - a sentence per gated row on what moved;
  - the coverage (members, `lowest_is_seed_bool`, saturation);
  - the window (8.7 = 6.72 + 2) and the case's measured gap.

  Ru: state F-4 plainly if it held (CREST saddles above the seed, so the ensemble may equal the seed). Every ΔG cites Grimme 2012. Doc claims come from records, not memory (SR-4).
- **DISCREPANCIES (R31).** `docs/prd/v0.10.4/DISCREPANCIES.md`:
  - row 1 (slice 02, the CPA plan-bonds exemption) stays;
  - add F-4, the openconf TS-sampler finding (F-3), the CPA `ConformerInputError` (backlog, not fixed), and each slice 06 stop-and-report with TJ's ruling;
  - mark every row a slice audit satisfied.
- **Counts (R31).** After a promotion commit, run `tests/unit/test_dump_stability.py`. If the promotion added committed `plan.json`/`run_data.json`/`scheduler_run.json`/`summary.json` files, update `COUNTS` (74/27/82/24 at `b438fcd`) to the new committed totals, with each increment named by file. That is the only pin this slice moves.
- **Proof.** Export the design documents as v0.10.3's verdict did (`docs/prd/v0.10.4/`, scrubbed).
- **Ledger.** Node `eta_rxncat_scaffold`. `architecture.yml` is not in touches.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative. No push, no tag.

## 1. The Confidence Mandate

**Score: 9/10.** The slice writes down measured results under rules that shipped three times (v0.10.1–v0.10.3 verdicts).

Residual: TJ's Phase 3 answer can change what is promoted, and so the counts. The slice reads them from the tree after the promotion.

## Mini-requirements

1. The version is 0.10.4 in all three files; `test_package.py` green.
2. CHANGELOG `[0.10.4]` with expected vs actual per slice and every failing ensemble verdict stated plainly.
3. README status; v0.10.4 moved to Built with its citations; the two window roadmap items and the v0.10.5 lines (amended 12-07), with no new citation; `docs/ROADMAP.md` left as the lead rules.
4. Three tutorials with the three-column tables, coverage, window and gap; every ΔG cites Grimme 2012.
5. DISCREPANCIES rows marked. `COUNTS` updated only for promoted files. Design docs exported. Suites green.

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`. Confirm TJ's Phase 3 answer and the promotion commit (by sha).
- [x] Version files; CHANGELOG; README; tutorials; DISCREPANCIES; COUNTS.
- [x] Design export; scrub; suites through the line; commit; updater once. Hand back with the ADR approval states.

## 4. The Negative Space (Constraints)

- **DO NOT** change src behaviour, a plan, a window or a gate. **DO NOT** add a citation that is not already verified in README References.
- **DO NOT** promote, push or tag. **DO NOT** stage `tests/test_hacf_readme.py`, or `docs/ROADMAP.md` without the lead's ruling.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/` (verify promoted files by blob sha); never open Eta_Scripts/nMap.

## Proof contract

- [x] The version diff; the CHANGELOG section; the README roadmap diff showing the citations moved, the two new items and the v0.10.5 lines, with the scaling line's verdict and the percentage slice 06 measured.
- [x] Tutorial tables with their record sources (file + field).
- [x] DISCREPANCIES marks; the COUNTS change, if any, with each new file named.
- [x] ruff check, the ruff format oracle, mypy, full pytest and the scrub, each with its command and exit; the three ADR approval states at hand-back.

## Source material

- The mission SPEC (§5 R27–R31; the TJ table: Q-I4, Q-I6, Q-I8, window rule, revisit); slice 03 and 06 proofs and records; v0.10.3's verdict slice as the pattern.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.6 (the Phase 3 batch and TJ's answer). Through it, OPR.0.10.4.13 (replan 12-08).
