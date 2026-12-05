---
id: OPR.0.10.3.1
slice: 01-node-electronic-energy
mission: release-0.10.3
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "Carry each node's electronic energy per level (the lowest-G member's E) into the run record and a separate node_energies summary table, and let a case compare dE through NodeDifference.energy, without changing a byte of any committed run record, summary, plan or case (TJ Q-F4 B, ADR-0093)."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/reporting.py, src/eta_rxncat/casestudy/models.py, src/eta_rxncat/casestudy/compare.py, "tests/unit/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The node electronic energy reaches summary.json (TJ Q-F4 B)

## Intent

Carry each node's electronic energy per level into the run record and `summary.json`, so a case can compare ΔE
(`NodeDifference.energy: e`) as well as ΔG, without changing a byte of any committed run record, summary, plan or
case (mission R1–R4, T8; TJ Q-F4 B; red team M-7; ADR-0093 PROPOSED). Ru's K5 (ΔΔE‡ sign gate on L2) is its first
consumer. CPU only, no engine.

Context the builder needs (re-derived by resolve at `cbd0671`; re-derive any `~` line that moved):
- **What exists.** Each member's `ThermoResult.electronic_energy_hartree` (`core/thermo_models.py` ~94). The node
  record holds only `GraphNodeResult.g_hartree_by_level` (`core/run_plan_models.py` ~523-533), filled at
  `orchestrator/scheduler.py` ~417; a refinement level's G is `Σ count × ensemble_gibbs_hartree`
  (`orchestrator/refine.py` ~311-317). The summary's `nodes` table is written in `orchestrator/reporting.py`
  (~54-60 columns, ~295-311 rows; `node["g_hartree_by_level"]` at ~307). `casestudy/compare.py` `_node_energy`
  (~135-140) reads `g_hartree` only. `NodeDifference` is at `casestudy/models.py` ~243.
- **The definition (TJ's words, ADR-0093):** E = the electronic energy of the member with the **lowest G** at that
  level, summed with the item counts as G is; ties → the lowest member index. For a refinement level, the single
  point's E of that same member. This differs from the node's G (an ensemble G) for a multi-member node; say so in
  docstrings and prove it with a two-member test (M-7 a).
- **Byte neutrality.** `e_hartree_by_level` is omitted from the dump while empty, so committed records re-dump
  byte-equal. The `nodes` table and `nodes.csv` are unchanged; the new `node_energies` table (`node_id`, `level_id`,
  `e_hartree`) and its CSV are written only when non-empty. `NodeDifference.energy` (`Literal["g", "e"] = "g"`) is
  dropped at its default, so the CPA and NHC `case.yaml` dumps and the committed v0.10.1 `case_comparison.json`
  re-derive byte-equal. `energy: e` with no E in the summary is `missing`, never 0.
- **Out of scope:** the review export (`review/run_data.py`, `review/export.py`) stays G-only; no plan field (E is
  a run output); no gate on any refinement E (ADR-0047); no change to the CPA/NHC cases (TJ: their ΔE rows stay
  report-only).
- **Ledger.** Node `eta_rxncat_scheduler` (radius casestudy, cli, integration, reporting, review, scheduler;
  `core/run_plan_models.py` is `eta_rxncat_core`, radius 20 nodes). `spec/compiled/architecture.yml` is not in
  `hacf_touches`. Updater once, after the commit.
- **Seat rules:** mission §5 SR-1…SR-7 are normative. SR-2: no engine; the full CPU suites through the host line
  (`--ram-mb 4096`, 6 GiB floor, no `--gpu`; exit 75 or 3 = re-submit, 3 also wakes the lead). SR-6: no ΔG shown.

## 1. The Confidence Mandate

**Score: 9/10.** Every symbol was read at `cbd0671`; the contract is additive and omitted at its default, the
pattern v0.9.0–v0.10.2 used for every new record field. Residual: a test that byte-pins a *freshly produced* run
record would move; R1's count finds it first, and a moved pin is stop-and-report.

## Mini-requirements

1. **Count first (R1).** Before any edit, list every test that byte-pins or hashes a run record, a summary or a
   `case_comparison.json`, with file and test name. Resolve's scan found `tests/unit/test_dump_stability.py`
   (re-dumps every committed plan, run record and summary), `tests/unit/review/test_export_forming_window.py`
   (`V090_SHA256`), `tests/unit/review/test_bundle.py` (`V070_INDEX_SHA256`); `tests/e2e/acceptance_record_case.py`
   hashes produced files without pinning. Expected pin edits: 0.
2. `GraphNodeResult.e_hartree_by_level` exists, is omitted while empty, and is filled for every opt and refinement
   level by the lowest-G member rule.
3. The summary writes `node_energies` (+ CSV) only when non-empty; `nodes` and `nodes.csv` byte-unchanged.
4. `NodeDifference.energy: g | e` (default `g`, dropped at default); `case compare` computes ΔE from `node_energies`
   for `energy: e`; a missing E is `missing`.
5. CHANGELOG `## [Unreleased]` `### Added`: the node electronic energy (additive; future re-runs of committed cases
   show the new table in candidate-vs-fixture deltas).

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; `hyper_spec.py progress --event executing`.
- [ ] R1 count; record it in the proof.
- [ ] Model field + serializer omission (`core/run_plan_models.py`).
- [ ] Fill in the scheduler (~417) and the refinement path (~311-317) with the lowest-G rule and tie-break.
- [ ] `node_energies` table + CSV in `reporting.py`; `NodeDifference.energy` + `compare.py`.
- [ ] Tests (below); CHANGELOG line; scrub; suites through the host line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** edit any byte pin, committed record, summary, fixture, plan or `case.yaml`.
- **DO NOT** add E to the `nodes` table, `nodes.csv` or the review export.
- **DO NOT** use a Boltzmann-averaged or ensemble E.
- **DO NOT** add a plan field or change a plan digest.
- **DO NOT** gate anything; no case data in this slice.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] R1's count (file, test, what it pins) with 0 pin edits.
- [ ] `tests/unit/test_dump_stability.py` green, unchanged.
- [ ] A fresh fake-engine run carries `e_hartree_by_level` equal to its lowest-G member's E, at an opt and a
      refinement level; its summary has `node_energies`.
- [ ] A two-member node: E (lowest-G member) differs from the ensemble's energy; the tie-break is tested.
- [ ] `energy: e` computes ΔE; a missing E gives `missing`.
- [ ] CPA/NHC `load_case` dumps and the committed v0.10.1 `case_comparison.json` re-derive byte-equal.
- [ ] Mutation (auditor, in a worktree): dropping the serializer omission breaks `test_dump_stability.py`.
- [ ] ruff check, ruff format oracle, mypy, full pytest (counts, skips), scrub: commands and exits.

## Source material

- Mission `missions/release-0.10.3/SPEC.md` §5 (R1–R4, T8, M-7) and ADR-0093.
- `src/eta_rxncat/core/run_plan_models.py`, `orchestrator/scheduler.py`, `orchestrator/refine.py`,
  `orchestrator/reporting.py`, `casestudy/models.py`, `casestudy/compare.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- None. Slices 02–05 depend on this slice (02 directly).
