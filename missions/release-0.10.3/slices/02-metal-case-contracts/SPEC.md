---
id: OPR.0.10.3.2
slice: 02-metal-case-contracts
mission: release-0.10.3
status: active
stage: wip
verified: "2026-12-05 against scaffold (hyper_scope slice create)"
created: "2026-12-05"
intent: "Add three additive, digest-neutral contracts: a perceived_graph minimum in case.yaml (G-A), an SI energy in kcal/mol (G-B), and a per-TS identity overlap threshold read by both the UMA identity check and the GFN2 core gate (G-C, TJ Q-F5 A and Q-F6, ADR-0094), with every committed plan and case dump byte-equal."
depends_on: [OPR.0.10.3.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/core/ts_models.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/thermo/ts.py, src/eta_rxncat/casestudy/models.py, src/eta_rxncat/casestudy/check.py, src/eta_rxncat/casestudy/derive.py, src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/schema/run_data.v1.schema.json, tests/e2e/five_tier.py, tests/e2e/case_ts_review.py, "tests/unit/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Metal case contracts and the per-TS identity threshold (G-A, G-B, G-C)

## Intent

Add three additive, digest-neutral contracts that the Ru case (and Pd/Ir/Ni after it) needs: a minimum described
by its perceived graph in `case.yaml` (G-A), an SI energy printed in kcal/mol (G-B), and a per-TS identity overlap
threshold that every level of a plan reads (G-C, TJ Q-F5 A + Q-F6; ADR-0094 PROPOSED, amending ADR-0035 and
ADR-0047). Mission R5–R8. CPU only, no engine.

Context the builder needs (re-derived by resolve at `cbd0671`; re-derive any `~` line that moved):
- **G-C.** `TSValidationOptions.min_forming_stretch_overlap: FiniteFloat = 0.50` (`core/ts_models.py` ~207). It is
  read by the UMA identity check (`thermo/ts.py` ~174-180) and by the scheduler's GFN2 core-only gate
  (`orchestrator/scheduler.py` ~229-233, `validation.options.min_forming_stretch_overlap`). The per-TS forming window
  reaches the options through `with_forming_window` (`orchestrator/ts.py` ~110); add the overlap the same way so
  **both** readers see the per-TS value (H-1: this is TJ's "All levels"). New field
  `TSTemplateBinding.min_forming_stretch_overlap: float | None = None` (`core/run_plan_models.py` ~165), 0 < x ≤ 1,
  dropped from the dump at `None` so every committed `plan_sha256` is unchanged. The threshold used, and the
  highest non-reaction real-mode overlap, are recorded on the TS member / TS unit record and in `ts_review`
  (H-2: the two-sided stop rule needs both numbers); the extra record fields are omitted when the value is the
  default, so committed records re-dump byte-equal. If the per-TS value must also pass through
  `orchestrator/ts_ensemble.py` (node `eta_rxncat_selectivity`) to reach the seed's validation, do so there; say
  in the proof which path it took.
- **G-A.** `CaseStructure` (`casestudy/models.py` ~109) requires `smiles` on a minimum. Add
  `identity: Literal["smiles", "perceived_graph"] = "smiles"` (dropped at default) and `graph_key` (`graph:<sha256-12>`
  from `conformers.species_graph.graph_key` over `mapping.perceive_bonds` of the structure's XYZ), which `case check`
  recomputes. A `perceived_graph` minimum has no `smiles` and `index_order: si`; `perceived_graph` on a `ts`, or with a
  `smiles`, is refused with a closed message. Ru's key is `graph:04eb66afc835` on all three structures (resolve M-R2).
- **G-B.** `SIEnergy` (`casestudy/models.py` ~92) holds only `value_hartree`. Add `value_kcal_mol: DecimalString | None
  = None`, exactly one of the two (`value_hartree` becomes optional; every committed case keeps it, so dumps are
  unchanged). `CaseSpec.operands()` returns the matching unit; `derive.py`'s `difference` already takes two kcal/mol
  operands. `check.py`'s plausibility pass (~118-125) reads hartree rows only; kcal rows are skipped, a stated limit
  in the docstring. The case page (`review/bundle.py`) prints the unit.
- **Ledger.** Nodes `eta_rxncat_core`, `eta_rxncat_casestudy`, `eta_rxncat_species_runner`, `eta_rxncat_scheduler`,
  `eta_rxncat_review` (resolve's `hyper_ledger.py impact` at `cbd0671`, mission "Blast radius").
  `spec/compiled/architecture.yml` is not in `hacf_touches`. Updater once, after the commit.
- **Seat rules:** mission §5 SR-1…SR-7 are normative. SR-2: no engine; CPU suites through the host line. SR-6: none.

## 1. The Confidence Mandate

**Score: 9/10.** The three fields follow the v0.9.0 C-1 digest pattern (`model_serializer(mode="wrap")` dropping a
default), and both readers of the overlap option were found in code. Residual: a dump path that resolve did not
list; R8's digest test pins every committed plan and case before the edit, and the auditor mutates each serializer.

## Mini-requirements

1. G-C: the per-TS threshold reaches the UMA identity check and the GFN2 core gate for its node only; the threshold
   and the highest non-reaction overlap are recorded; `None` gives today's bytes.
2. G-A: a `perceived_graph` minimum loads, its graph key is recomputed by `case check`; the two refusals are closed.
3. G-B: a kcal/mol SI energy loads and computes; exactly one value field; the page prints the unit; the plausibility
   skip is documented.
4. R8: computed at the base before any edit, a test pins every committed plan's `plan_sha256`, the CPA and NHC
   `load_case` dumps, and the committed v0.10.1 `case_comparison.json`, re-derived; old run + plan pairs still export.
5. CHANGELOG `## [Unreleased]` `### Added`: the three contracts, and that a per-TS threshold applies at every level of
   its plan (ADR-0094, PROPOSED; the release waits on TJ's approval).

## 3. Implementation Plan (Task List)

- [ ] Index; progress `executing`; write the digest pins **first**, at the base (they must pass before any edit).
- [ ] G-C field, the options hand-off, the record fields; G-A; G-B; the page unit.
- [ ] Tests: each field's default path, refusals and dump; a fake-engine run where a TS with
      `min_forming_stretch_overlap` passes at an overlap below 0.50 and a second TS without it fails, **at a UMA-like
      level and at a GFN2-like (core-only gate) level**; a `perceived_graph` minimum case and a kcal/mol SI energy
      through `check_case`.
- [ ] CHANGELOG; scrub; suites through the host line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change ADR-0035's global 0.50, any other validation default, `perceive_bonds` or the topology audit.
- **DO NOT** add `breaking_bonds` or a signed reaction vector (G-E, v0.10.4+).
- **DO NOT** let any committed plan, case dump, run record or comparison change a byte.
- **DO NOT** add Ru case data here (slice 03).
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] The digest/dump pins, written and green at the base, green after.
- [ ] G-C applies only to its node, at both gate kinds; the record carries the threshold and the highest
      non-reaction overlap; the path the value took (ts.py / ts_ensemble.py) named.
- [ ] G-A and G-B tests incl. refusals; `case check` exits 0 on the committed CPA and NHC cases.
- [ ] Mutations (auditor, worktree): each new serializer's default-drop removed → the pins fail; the GFN2 hand-off
      removed → the GFN2-level test fails.
- [ ] ruff check, ruff format oracle, mypy, full pytest (counts, skips), scrub: commands and exits.

## Source material

- Mission SPEC §5 (R5–R8, T5, H-1, H-2), ADR-0094; `core/ts_models.py`, `core/run_plan_models.py`,
  `orchestrator/ts.py`, `orchestrator/scheduler.py`, `thermo/ts.py`, `casestudy/models.py`, `casestudy/check.py`,
  `review/bundle.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.3.1 (one `src/` slice at a time on the ledger).
