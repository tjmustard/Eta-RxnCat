---
id: OPR.0.10.4.2
slice: 02-plan-fields-case-roles
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Carry breaking_bonds (keyed when non-empty) and allowed_h_moves from new plan files to the identity rule, add plan_bonds_differ to case check, give NHC a pinned gate plan with the allowed H86 O69-N85 move as its tutorial plan (the shipped plan kept as superseded), and widen CasePlan.role, with only the NHC case dump re-pinned."
depends_on: [OPR.0.10.4.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_core
parent: null
hacf_touches: [src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/orchestrator/run_plan.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/casestudy/models.py, src/eta_rxncat/casestudy/check.py, src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/export.py, tests/e2e/acceptance_record_case.py, tests/e2e/test_case_studies.py, tests/e2e/case_ts_review.py, tests/e2e/five_tier.py, tests/e2e/data/cases/nhc-michael-wang2020/case.yaml, tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md, tests/e2e/data/cases/nhc-michael-wang2020/plans/uma.gate.plan.yaml, tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, docs/tutorials/nhc-michael-wang2020.md, docs/prd/v0.10.4/DISCREPANCIES.md, "tests/unit/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Plan fields, the plan-bonds check, the NHC gate plan and case plan roles

## Intent

This slice:
- carries `breaking_bonds` (TJ Q-I7 A, keyed) and `allowed_h_moves` (TJ Q-I1 A) from new plan files to the identity rule;
- adds `plan_bonds_differ` to `case check`;
- gives NHC a gate plan with the allowed proton move. It becomes NHC's tutorial plan, and the shipped plan stays in the case as `superseded`;
- widens `CasePlan.role` so that the ensemble plans can follow.

Mission R7–R9, T1 and T2; RT-01, RT-02, RT-05 and RT-14. CPU only, no engine.

**Context the builder needs** (re-derived by resolve at `b438fcd`; re-derive any `~` line that moved):

- **Fields.** Both go on `TSTemplateBinding` (`core/run_plan_models.py` ~166-215) and are dropped from the dump when empty, so every existing `plan_sha256` is unchanged. This is the v0.9.0 C-1 `model_serializer(mode="wrap")` pattern.
  - `breaking_bonds: list[tuple[int, int]]`
    - Validated in the binder (`orchestrator/run_plan.py`) like `forming_bonds`: each pair sorted, in range, distinct, and disjoint from forming.
    - It travels in `TSSeedSpec` / `TSSpec` (`orchestrator/ts.py` ~72) to `identity_check`'s `breaking`.
    - **It is keyed in the `ts_opt` stage when non-empty**, beside `options["opt.forming_bonds"]` (`orchestrator/ts.py` ~325). At empty it is not keyed, so every cached shipped key is unchanged.
    - v0.10.4 reads it only in the identity exemption. Never in P-RFO's mode pick, the overlap, the distance window or the in-phase check.
    - ADR-0094 item 4 (CANON), verbatim: "for a TS that also sets its per-TS share and threshold" — the signed-vector use waits for v0.10.7.
  - `allowed_h_moves: list[tuple[int, int, int]]` (`[H, X, Y]`)
    - Validated: H is element H; X and Y are N, O or S; all three are in the template's declared active atoms; X ≠ Y.
    - It reaches `identity_check`'s `allowed_h_moves`. Not keyed: it changes a verdict, not a computed value. Say so in the docstring.
  - Readers of `forming_bonds` (16 src files, grep at `b438fcd`) are touched only where the new fields must travel: `core/run_plan_models.py`, `orchestrator/run_plan.py`, `orchestrator/ts.py`, `orchestrator/ts_ensemble.py`. `optimize/prfo.py` and `thermo/ts.py` must **not** read `breaking_bonds`.
- **`plan_bonds_differ:<structure>`** (`casestudy/check.py`).
  - For each TS, case.yaml's `forming_bonds` and `breaking_bonds` (`casestudy/models.py` ~163) must equal its template's in every plan of the case that declares `breaking_bonds`, and in every plan added by v0.10.4.
  - The shipped seeds-only plans (CPA, NHC and Ru `uma.plan.yaml` / `gfn2.plan.yaml`) are exempt by name. CPA's mismatch (case `[[0, 1]]`, plans none) becomes row 1 of a new `docs/prd/v0.10.4/DISCREPANCIES.md`, and CPA's SOURCES names the exemption.
  - `allowed_h_moves` is not compared: it never appears in case.yaml (RT-01).
- **NHC gate plan (T1).**
  - `tests/e2e/data/cases/nhc-michael-wang2020/plans/uma.gate.plan.yaml` = the shipped `uma.plan.yaml` byte for byte, plus `allowed_h_moves: [[86, 69, 85]]` on TS5RR's and TS5SS's template bindings (RT-14), and a header comment naming TJ's Q-S3 (12-05 ~21:25Z) and Q-I1 A.
  - Pin it in a new `PLAN_SHA256_V0104` dict in `tests/unit/test_dump_stability.py`. `test_every_committed_yaml_plan_is_pinned` enumerates every `*.plan.yaml`, so the pin is required.
  - The record notes that TS5RR's SI H86 sits 1.089 Å from O69 and 1.382 Å from N85 (a 0.293 Å nearest-atom margin; TS5SS: on N85 at 1.033 Å).
- **Case roles (RT-02 (a), T1, T2).**
  - `CasePlan.role` (`casestudy/models.py` ~389-391) becomes `Literal["tutorial", "harness", "superseded", "gate_rerun", "ensemble"]`:
    - `superseded`: kept so released records tie to a plan in the tree; no E2E runs it.
    - `gate_rerun`: reserved for an evidence-only re-run plan; none is listed in v0.10.4.
    - `ensemble`: used from slice 05.
  - NHC's case.yaml:
    - adds plan `uma-gate` (engine `uma`, `plans/uma.gate.plan.yaml`, role `tutorial`);
    - changes the shipped `uma` plan to role `superseded`;
    - retargets every comparison row with `plan: uma` to `plan: uma-gate`.
  - The committed v0.10.2 `case_comparison.json` files are history: no test re-derives NHC's at `b438fcd`. Check that again and name the result in the proof.
  - Role readers (grep at `b438fcd`): `casestudy/models.py`, `review/bundle.py`, `review/export.py`, `tests/e2e/{acceptance_record_case,case_ts_review,five_tier,test_case_studies}.py`.
    - `acceptance_record_case.py` ~261-268: exactly one `tutorial` plan. The "two plans of the case use the engine uma" refusal and "rows differ from the tutorial's" ignore `superseded` and `ensemble` plans and their rows.
    - `test_case_studies.py` ~71-73: run the tutorial plan and assert its rows only.
- **Pre-ruled pin moves (this slice only):**
  - `CASE_DUMP_SHA256["nhc-michael-wang2020"]` (`tests/unit/casestudy/test_case_dump_pins.py`). Keep the old value `c104a6da…` in the docstring, with the reason.
  - `test_nhc_case.py` and `test_nhc_tutorial.py` assertions on the plan list, rows and tutorial plan path.
  - **Nothing else may move:** CPA `b7fc5c11…`, Ru `f89bbfd1…`, every `PLAN_SHA256*` entry, and the 74/27/82/24 re-dumps.
- **NHC tutorial.**
  - `docs/tutorials/nhc-michael-wang2020.md` runs `plans/uma.gate.plan.yaml` in its `sh eta-run` fences (~70, ~80, ~112). Add one paragraph:
    - why: TJ Q-S3 (12-05 ~21:25Z) and Q-I1 A;
    - what the allowed move is;
    - that the shipped `uma.plan.yaml` is the plan v0.10.2's released record used, kept unchanged.
  - Re-cite the papers the tutorial already cites (SR-6).
- **Ledger.** Node `eta_rxncat_core`, parent none (others: scheduler, species_runner, selectivity, casestudy, review). `architecture.yml` is not in touches. Run the updater once.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative. SR-2: no engine.

## 1. The Confidence Mandate

**Score: 9/10.**
- Both fields follow a digest-neutral pattern that has shipped four times.
- The NHC role switch is a data change behind a closed set of readers, all grepped.

Residual: a reader of `CasePlan.role` outside the grep (e.g. a doc test). The full suite and the case E2E fence test catch it.

## Mini-requirements

1. `breaking_bonds` and `allowed_h_moves` load, validate (each refusal closed and tested) and reach the identity rule. At empty they are absent from the dump and the stage key, and every committed `plan_sha256` is unchanged.
2. A non-empty `breaking_bonds` changes the `ts_opt` stage key; an empty one leaves it as it is (tested). P-RFO and the overlap never read it (a test that a P-RFO run is identical with and without it).
3. `case check` reports `plan_bonds_differ` on a new plan whose bonds differ, and is clean on the three committed cases (the shipped plans exempt by name).
4. NHC's `uma.gate.plan.yaml` is pinned. Through `identity_check` with the plan's binding, the NHC TS5RR UMA geometry (`tests/fixtures/v0.10.2/...` `ts_review` xyz, read by path) passes with `h_move` H86 O69→N85.
5. The roles work. The NHC case lists `uma-gate` (tutorial) and `uma` (superseded). Acceptance and `test_case_studies` assert the tutorial rows only. The NHC dump re-pin is pre-ruled, and no other pin moves.
6. DISCREPANCIES row 1 (the CPA plan-bonds exemption). CHANGELOG `### Added`: both fields, the check and the NHC tutorial plan.

## 3. Implementation Plan (Task List)

- [ ] Index. Set progress to `executing`. Run the pins at the base, green.
- [ ] Fields, the binder, `TSSeedSpec`/`TSSpec`, the stage key; their tests.
- [ ] `plan_bonds_differ`; the roles; acceptance and `test_case_studies`; the NHC plan, its pin, case.yaml, SOURCES, the tutorial; the NHC dump re-pin.
- [ ] DISCREPANCIES; CHANGELOG; scrub; suites through the host line (`--ram-mb 4096`); commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** edit any shipped plan file, and **DO NOT** put `allowed_h_moves` in case.yaml (RT-01).
- **DO NOT** let P-RFO, the overlap, the distance window or the in-phase check read `breaking_bonds` (Q-I7 A).
- **DO NOT** move any pin except the pre-ruled ones. **DO NOT** add an ensemble plan (slice 05).
- **DO NOT** run an engine. **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] Pins green at the base. After: the pre-ruled NHC move with old and new values; everything else unchanged.
- [ ] Field, refusal, dump and stage-key tests; the P-RFO non-reading test.
- [ ] `case check` exits 0 on all three committed cases; the `plan_bonds_differ` test.
- [ ] The NHC TS5RR allowed-move test; the role tests; the NHC tutorial fence test green.
- [ ] Mutations (auditor, worktree): `breaking_bonds` default-drop removed → a plan pin fails; stage key ignores it → the key test fails; role filter removed → the acceptance test fails.
- [ ] ruff check, the ruff format oracle, mypy, full pytest (counts, skips) and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R7–R9, T1, T2, the dispositions); ADR-0094 (CANON) item 4; ADR-0016.
- `core/run_plan_models.py`, `orchestrator/{run_plan,ts,ts_ensemble}.py`, `casestudy/{models,check}.py`, `tests/e2e/{acceptance_record_case,test_case_studies}.py`, `tests/e2e/data/cases/nhc-michael-wang2020/`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.1 (the identity rule must exist; one `src/` slice at a time on the ledger).
