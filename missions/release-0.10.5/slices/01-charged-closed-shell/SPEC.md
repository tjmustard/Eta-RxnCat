---
id: OPR.0.10.5.1
slice: 01-charged-closed-shell
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "Charged closed-shell plans bind and run; open shell, neutral-only engines, charged sampling, charged candidates and graph-key charge conflicts are refused at bind; seed:no_anchor falls through."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: ["src/eta_rxncat/orchestrator/**", "src/eta_rxncat/core/**", src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/conformers/openconf_sampler.py, src/eta_rxncat/conformers/generate.py, src/eta_rxncat/engines/__init__.py, "src/eta_rxncat/review/**", "src/eta_rxncat/reporting/**", "tests/unit/**", "tests/integration/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0001, ADR-0050, ADR-0102]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: charged closed-shell species bind and run; what is not charge-safe is refused at bind

`depends_on`: none (first slice of v0.10.5). Node: `eta_rxncat_scheduler` (blast radius also `eta_rxncat_core`,
`eta_rxncat_conformers`, `eta_rxncat_openconf_sampler`, `eta_rxncat_selectivity`, `eta_rxncat_reporting`,
`eta_rxncat_review`). CPU only, with no engine.

## Intent

eta refuses every charged node at bind: `bind_plan` calls `_check_neutral_closed_shell(plan.graph)`
(`orchestrator/run_plan.py` ~245, ~398-404, code `charged_run_not_supported_v080`). The engines below already carry
charge:
- UMA and eSEN (`_fairchem_bridge`), xtb (`--chrg/--uhf`), PySCF and CREST (`crest_sampler.py` ~333-352, ~465);
- the SMILES seed check compares charge and multiplicity (`conformers/generate.py` ~175-177);
- stage keys carry charge and multiplicity (ADR-0001);
- the composition sums charges.

So the refusal is the only reason a charged closed-shell reaction cannot run. This slice lifts it for charge ≠ 0 at
multiplicity 1 (TJ Q-J1 A: "A: Neutral case gates (Rec)"). Everything not yet charge-safe gets its own refusal at
bind, before any engine call.

**Why each refusal (code facts at `ee61631`):**
- `ts_sampler.py` ~407 determines bond orders with `DetermineBonds(mol, charge=0)`, so a charged TS sampled there
  would be built neutral (C-3).
- `openconf_sampler.build_openconf_mol` (~477) never reads `state.charge`. The 12-04 red team's probe built a
  charge −1 S_N2 complex as a perceived graph into a **neutral radical** with no error (C-4).
- `engines/mace.py` ~198-201 and `engines/rdkit_ff.py` ~97-108 are neutral-only (C-2).
- `graph_key(symbols, bonds)` (`run_plan.py` ~395) has no charge, so two charge states of one graph would share a
  pool key (C-6).
- The enumeration path refuses charge at run time inside `run_ts_with_fallback` (`ts_fallback.py` ~112-120,
  `FallbackInputError`, `charged_run_not_supported_v070`). A charged plan with a candidate would pass bind and fail
  only after earlier nodes spent engine time (red team L-1 → C-5).
- `ts_sampler._anchor` (~350-373) raises `ConformerInputError` on a fragment with no usable anchor. Nothing on the
  TS path catches it (`run_ts_ensemble` catches only `EmbeddingFailedError` and `OpenconfFailedError`, ~992-997),
  so one bad template crashes the plan (C-8).

Mission R-11 and red team L-2 rule that `seed:no_anchor` has the same nature as `seed:no_embedding` (a fragment of
this template's seed cannot be placed). It falls through to the next template, which amends CANON ADR-0050's
allow-list (`_FALL_THROUGH_REASONS`, `ts_fallback.py` ~74-80).

**The changes:**
- **C-1.** `bind_plan` accepts charge ≠ 0 at multiplicity 1. Multiplicity ≠ 1 →
  `PlanBindingError("open_shell_run_not_supported_v0105", <node>)`. `charged_run_not_supported_v080` is no longer
  raised by `bind_plan`, but stays a listed closed code (the API) and stays readable where
  `tests/unit/review/test_lenient_v070.py` ~28 lists it.
- **C-2.** Engine capability at bind: a level whose engine cannot represent a node's charge or spin →
  `level_engine_neutral_only:<level>:<engine>:<node>`.
  - The neutral-only set is a frozen set beside the engine registry (`core/models.py` `EngineTag` ~29-30):
    `{"mace", "rdkit_ff"}`.
  - It enters no key and no `plan_sha256`.
  - Check every level a node runs on: opt, refine, single point.
- **C-3.** A charged TS node that would run any TS sampler (ETKDG, openconf, or CREST start placement through
  `ts_sampler`) → `charged_ts_sampling_not_supported_v0105:<node>`. Seeds-only charged TSs are allowed (the S_N2's
  `ts`).
- **C-4.** A charged `identity: perceived_graph` species whose sampler is not seeds-only →
  `charged_graph_sampling_not_supported_v0105:<node>`. Charged **SMILES** species keep their formal charges
  through openconf and ETKDG; a unit test proves it on a charged SMILES (e.g. `C[N+](C)(C)C` or `CC(=O)[O-]`).
- **C-5 (L-1).** A new `bind_plan` check: a plan with a `candidate` and any charged node →
  `PlanBindingError("charged_run_not_supported_v070", …)`.
  - The fallback's run-time check (`ts_fallback.py` ~112-120) stays.
  - Update the closed-code list in `tests/unit/orchestrator/test_run_plan.py` ~32.
- **C-6.** Two species with the same `graph_key` and different charges → `graph_key_charge_conflict:<node>:<node>`
  at bind. The key's digest never changes.
- **C-7.** Reports and the review export show each node's charge and multiplicity.
  - The fields are additive and **omitted when charge is 0 and multiplicity 1**, so every neutral record and dump
    pin keeps its bytes.
  - The builder lists the exact models touched (report and RunData export) in the proof.
- **C-8 (L-2).** `_anchor`'s `ConformerInputError` inside a TS ensemble / seed search → that template's outcome
  `seed:no_anchor`, recorded, and added to `_FALL_THROUGH_REASONS`. The plan continues.

**Digest neutrality:** every plan in the v0.9.0 digest-pin set and every shipped case plan
(`tests/e2e/data/cases/*/plans/*.yaml`) keeps its `plan_sha256` and every stage key. Prove it by recomputing both
at the Start sha and at the end.

**Lore:** one PROPOSED decision, **ADR-0102**, registered by resolve at compile. It covers both items below.
Seats never approve lore.
- "charged closed-shell runs are supported; open shell, charged sampling, charged candidates and neutral-only
  engines are refused at bind";
- the ADR-0050 allow-list amendment for `seed:no_anchor`.

## 1. The Confidence Mandate

**Score: 9/10.**

Read by the draft (12-10), re-checked by the red team (I-2) and by resolve at `ee61631`: every code site cited
above. PM-C1 (resolve, 12-10) ran the S_N2's charge −1 states on UMA and GFN2 through eta's engines with no
error, which confirms charge flows below bind.

Residuals:
- **C-7's exact field list** is the builder's to enumerate from the report and export models at the Start sha.
  The rule (omit at 0/1) is fixed.
- **C-2's levels:** if a level reaches an engine through a path other than the plan's `levels` (an internal
  `rdkit_ff` use for embedding), it is not a level and C-2 does not apply. The builder lists any such path in the
  proof as a finding. It is not refused unless it would compute a charged energy.

## Mini-requirements

1. **C-1 + C-5:** charge ≠ 0 at multiplicity 1 binds. Open shell is refused with `open_shell_run_not_supported_v0105`.
   A charged plan with a candidate is refused at bind with `charged_run_not_supported_v070`.
2. **C-2, C-3, C-4, C-6:** each refusal fires in `bind_plan`, before any engine call, with its closed code.
3. **C-7:** charge and multiplicity in reports and the export, omitted at 0/1.
4. **C-8:** `seed:no_anchor` is a recorded, fall-through outcome; the plan continues.
5. **Neutral plans unchanged:** `plan_sha256` and stage keys byte-equal for the v0.9.0 digest-pin set and every
   shipped case plan; no byte pin moves.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins and
  snapshot tests (SR-4) before building.
- [x] Record, at the Start sha, `plan_sha256` and every stage key of the v0.9.0 digest-pin set and every shipped
  case plan (a script in scratch; its output sha in the proof).
- [x] C-1 and C-5 in `run_plan.py`; the closed-code list test.
- [x] C-2: the capability set beside the engine registry; the bind check over every level of every node.
- [x] C-3, C-4, C-6 bind checks.
- [x] C-7 fields with their omit rule.
- [x] C-8: catch `ConformerInputError` from `_anchor` on the TS ensemble / seed path → `seed:no_anchor`; add it to
  `_FALL_THROUGH_REASONS`.
- [x] Tests: a fake-engine bind and run of a charged plan (−1 and +1, species and TS paths, barrier composition);
  each refusal with its code; a charged SMILES species through openconf and ETKDG keeping its formal charge; C-6;
  C-8 on a fixture with no anchor (the plan continues, the outcome is recorded, the next template runs).
- [x] Recompute the digests and keys at the end; diff against the Start record (expect no difference).
- [x] Mutations: remove each refusal and the C-8 catch in turn; each named test fails.
- [x] Gates through the line (CPU suites, `--ram-mb 4096`). Commit named files. Run the updater once. Write the
  proof. Hand back to the lead.

## 4. The Negative Space (Constraints)

- **DO NOT** lift the open-shell refusal, allow charged sampled TSs or charged graph-species sampling, or remove the
  enumeration path's run-time charged check.
- **DO NOT** change any neutral plan's `plan_sha256` or stage key, `graph_key`'s digest, `perceive_bonds`, the
  engines, or thermochemistry.
- **DO NOT** add the capability set to any key or digest.
- **DO NOT** run an engine (fake engines only). **DO NOT** start slice 02's work.
- **DO NOT** edit or approve lore.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [x] The digest and key record at Start and at the end: every plan's `plan_sha256` and stage keys, byte-equal
  (command, output sha, exit).
- [x] Each refusal with its test name, its code and the file:line of the check.
- [x] C-7's field list and the pins checked unchanged.
- [x] C-8's test: the outcome recorded, fall-through observed.
- [x] Each mutation with the test that caught it.
- [x] ruff check, the ruff format oracle, mypy, the full suite (through the line) and the scrub, each with its
  command and exit.

## Source material

- `src/eta_rxncat/orchestrator/run_plan.py` (~245, ~395, ~398-404, ~569-572); `src/eta_rxncat/orchestrator/ts_fallback.py`
  (~74-80, ~112-120, ~255); `src/eta_rxncat/core/models.py` (~29-30); `src/eta_rxncat/engines/{mace,rdkit_ff}.py`.
- `src/eta_rxncat/conformers/ts_sampler.py` (~350-373, ~385, ~407); `src/eta_rxncat/conformers/openconf_sampler.py`
  (~477-515); `src/eta_rxncat/conformers/generate.py` (~175-191); `src/eta_rxncat/orchestrator/ts_ensemble.py`
  (~992-997).
- `tests/unit/orchestrator/test_run_plan.py` (~32); `tests/unit/review/test_lenient_v070.py` (~28).
- The mission SPEC (§5 Requirements, R-11), CANON ADR-0050, ADR-0001.
- ADR-0102 (PROPOSED at compile).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. SR-2 does not apply (no heavy run).

## Status

- compiled

## Dependencies

- None. Slice 03 (the S_N2 E2E) depends on this slice.
