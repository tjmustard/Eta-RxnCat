---
id: OPR.0.10.5.2
slice: 02-signed-bond-motion
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "G-E, the signed bond-motion TS check, in its own opt-in module prfo_bond_motion.py with TJ's per-bond score; prfo.py byte-unchanged and no shipped key moves."
depends_on: [OPR.0.10.5.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_optimize
parent: null
hacf_touches: [src/eta_rxncat/optimize/prfo_bond_motion.py, src/eta_rxncat/thermo/ts.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/run_plan.py, src/eta_rxncat/orchestrator/ts_ensemble.py, "src/eta_rxncat/core/**", "src/eta_rxncat/review/**", "tests/unit/**", "tests/data/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0034, ADR-0035, ADR-0047, ADR-0094, ADR-0095, ADR-0101, ADR-0103]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: G-E, the signed bond-motion TS check, in its own opt-in module (TJ Q-K1 A; per-bond score per TJ's 12-08 rule)

`depends_on`: slice 01. Node: `eta_rxncat_optimize` (blast radius also `eta_rxncat_thermo`, `eta_rxncat_core`,
`eta_rxncat_scheduler`, `eta_rxncat_selectivity`, `eta_rxncat_review`). CPU only. The one heavy step is two GFN2 FD
Hessians for the noise re-measure (SR-2).

## Intent

ADR-0094 item 4 (CANON) specifies G-E. For a TS that declares `breaking_bonds` and sets its per-TS values:
- P-RFO's first-step mode pick and the identity overlap use the **signed** reaction vector (forming pairs contract,
  breaking pairs extend);
- every declared bond must move the declared way with a minimum per-bond score (TJ Q-T1 "Each bond must move right
  (Rec)", Q-T2 C "Per-TS (Ru rule)");
- the distance window and the in-phase check stay forming-only.

TJ chose to build it here: Q-K1, 12-10 ~04:20–04:40Z, "A as drafted (Rec)". The red team's H-1 fix applies, and
TJ marked the S_N2's values on 12-10 ~03:50Z: "1A 2A 3A 4A".

**Where it lives (H-1, mission R-1).**
- `optimize/prfo.py`'s bytes are the optimizer identity of every cached `ts_opt` row (`_source_identity` ~60-63),
  so **`prfo.py` is not edited by one byte**.
- G-E's pick lives in a new module, `src/eta_rxncat/optimize/prfo_bond_motion.py`, on ADR-0101's pattern
  (`prfo_single_negative.py`: a `PRFOOptimizer` subclass that keeps the base identity and names itself through
  `stage_key_options`, read by `orchestrator/ts.py` ~369).
- The switch enters the `ts_opt` key (`opt.initial_mode: signed_bond_motion` plus the module's source sha) **only
  when a template opts in**.
- The per-TS values are **not keyed** (red team L-3; the `allowed_h_moves` precedent, `run_plan_models.py`
  ~196-198). Re-marking a value never reruns a search.

**Opt-in.** A template uses G-E only when it declares `breaking_bonds` **and** sets both `min_forming_stretch_overlap`
(exists) **and** a new `TSTemplateBinding.min_bond_motion_score` (0 < x ≤ 1, omitted at `None`).
- CPA's shipped `uma.ens.plan.yaml` declares `breaking_bonds [0, 1]` and sets neither, so it stays off, and its
  keys and records are byte-unchanged.
- A template with a score but no `breaking_bonds`, or one value without the other, is a bind error (a closed code
  the builder names).

**Precedence with ADR-0101 (`research_initial_mode: single_negative`).**
- **Seed search and refine re-optimisation:** `single_negative` never applies (ADR-0101's scope), so an opted-in TS
  uses the signed pick with the base 0.60 floor.
- **Ensemble re-search** of a plan that declares `single_negative`: ADR-0101's rule goes first (exactly one
  projected eigenvalue < −1e-3 → follow it, no floor).
  - When it does not fire, an opted-in TS falls back to the **signed** pick, not the forming-only one.
  - One optimizer class (or a composition) carries both behaviours. Each search records which rule picked
    (ADR-0101's `InitialModePick`, extended with a `signed_bond_motion` rule value).

**The measures (mission R-2; TJ page 2A: Cartesian).**
- **d:** A2's imaginary normal mode as a unit Cartesian displacement (`thermo/ts.py`, `normal_modes`, column 0;
  the validator's own basis).
- **Per declared bond (i, j):** Δr = (d_j − d_i)·u_ij, with u_ij the unit i→j vector, and s = −1 forming, +1
  breaking.
- **The mode's sign** is fixed so Σ s·Δr > 0 over the **whole** declared set (red team M-7 iii: not by the forming
  set alone).
- **Per-bond score** = s·Δr/√2. For one bond this equals that bond's signed forming-stretch overlap, so the score is
  ADR-0035's measure, made signed and per bond.
- **Signed overlap** = |⟨v, d⟩|, where v is the unit sum of unit per-pair vectors (forming contracting, breaking
  extending).
- **Three-state direction** against the noise band b:
  - a bond with |s·Δr/√2| < b is `undetermined`;
  - s·Δr < 0 is `wrong_direction`;
  - else `ok`.
  - If |Σ s·Δr/√2| < b, the whole TS is `undetermined`.
- **Identity reasons** (closed, additive): `bond_motion_undetermined`, `bond_wrong_direction`,
  `bond_score_below_threshold`, plus the existing `forming_overlap_below_threshold` read against the signed overlap.
- **Recorded beside it, never gating:**
  - the forming-only overlap;
  - the max-normalised share (each score ÷ the largest);
  - the mass-weighted signed cosine;
  - the P-RFO-basis values (the lowest rigid-projected Cartesian Hessian eigenvector);
  - the highest non-reaction signed overlap (ADR-0094 item 5).
- **The two-sided rule stays** (ADR-0094 item 2, CANON). v0.11.0's ADR supersedes it (TJ's 12-08 rule drops the
  positive-mode side).

**TJ-marked values (page 1A, 12-10 ~03:50Z).** These are for the S_N2 TS only; slice 03 writes them into its plan.
- Signed-overlap threshold **0.85**, per-bond score **0.70**, noise band **0.02**.
- They were set from PM-C1's own saddle by ADR-0094's rule, so they are a **regression guard**. The independent test
  is the Q-K3 energy check (advisor note, lead ruling). The ADR says so.

**The noise band re-measure (mission R-4).**
- 0.02 was set on an exactly symmetric saddle (PM-C1: FD noise ≤ 2.3e-5), which under-reads noise.
- Before building the three-state check, measure FD noise on a **stored non-symmetric GFN2 saddle with a declared
  form/break pair**:
  - first choice: CPA TS-1-major at GFN2 (forming [5, 10], breaking [0, 1]), if a store holds its geometry;
  - else Ru TS_trans or NHC TS5RR at GFN2.
- **Method:**
  - two FD Hessians on that geometry, at 0.005 and 0.010 Bohr, through the host line (GFN2, `--ram-mb 4096`);
  - per declared bond, |Δ score| between the two;
  - also |Δ| of the undeclared bonds' scores.
- **Rule, written now:** the band must be ≥ 10 × the largest measured |Δ score|.
  - If that exceeds 0.02, it is **stop-and-report to the lead and TJ** before the build continues.
  - The measurement never lowers 0.02.
- Record the store, the keys and both Hessians' sha256 in the proof.

**Where the options reach.** `orchestrator/ts.py` (the recipe and key), `thermo/ts.py` (A2), `orchestrator/scheduler.py`
~238 (the GFN2 identity core reads the same options, ADR-0047), `orchestrator/refine.py` (pass-through) and the
review export. G-E never requires the breaking bond to be perceived (Ir red team M-1); it reads the declared pairs.

**Records (red team M-2).** The G-E fields appear on TS members, TS unit records and `ts_review` rows **only for an
opted-in template**. Otherwise they are omitted, so CPA and every shipped record keep their bytes. This slice
pre-rules no pin moves.

## 1. The Confidence Mandate

**Score: 9/10.**

Resolve read at `ee61631`:
- `prfo.py` (`_source_identity`, `_choose_mode` ~491-531, `find_saddle` ~278-304);
- `prfo_single_negative.py` (~17, ~134-150) and `ts.py` ~357-415, ~369;
- `thermo/ts.py` ~70-205 (A2: unit Cartesian d, the stretch, the in-phase check, `max_non_reaction_overlap` under a
  per-TS threshold).

Resolve measured in PM-C1 (12-10, worktree `ee61631`) with a scratch prototype of exactly these measures
(`<home>/.cache/eta-rxncat-tmp/r0105/scripts/pmc1.py`, sha256 `610c47b3…`):
- **UMA:** signed 0.929; per-bond 0.805 / 0.805; non-reaction 0.003; step-0 signed 0.996.
- **GFN2:** signed 0.905; per-bond 0.784 / 0.784; non-reaction 0.016; step-0 signed 0.992.
- Every pick converges to the same saddle.

Residuals:
- **The noise re-measure may raise the band** (a stop to TJ, R-4). That is the one open number.
- **The composed precedence** (signed fallback under `single_negative`) has no stored case that exercises it. An
  analytic test covers it.

## Mini-requirements

1. **The module and its key:** `prfo_bond_motion.py`, opt-in, keyed through `stage_key_options` only when declared.
   `sha256(src/eta_rxncat/optimize/prfo.py)` equals the base. Every shipped case plan's stage keys are byte-equal.
2. **The opt-in field and its bind rules:** `min_bond_motion_score`, omitted at `None`, unkeyed.
3. **The measures and the identity verdict:** the signed overlap, per-bond scores, three-state direction, records on
   opted-in templates only, at every level (UMA and the GFN2 core).
4. **The precedence:** the seed and refine use the signed pick; the ensemble re-search applies `single_negative` →
   signed fallback; recorded per search.
5. **The noise band:** re-measured, written, and ≤ 0.02 or stopped to TJ.
6. **Tests** (below).

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha and `sha256(prfo.py)`.
  Count the byte pins (SR-4).
- [x] **The noise re-measure first** (host line, GFN2). Write the band rule's result into the proof. If 10 × noise
  > 0.02, stop and hand back.
- [x] `min_bond_motion_score` and the bind rules (`core/run_plan_models.py`, `run_plan.py`).
- [x] `prfo_bond_motion.py`: the signed first-step pick; `stage_key_options`; the composed precedence with
  ADR-0101.
- [x] A2 (`thermo/ts.py`): the signed overlap and per-bond scores when opted in; reasons; record fields (omitted
  otherwise). The GFN2 core (`scheduler.py` ~238) and refine pass the options.
- [x] Tests:
  - **T1 (real saddle):** PM-C1's UMA TS, copied as test data:
    - `ts_forming_only.xyz` sha256 `85c83d2bc7de6167d9c8fd8f8efb2c8696d84a8f5e3c776509ae1bf091875fc2`;
    - its Hessian `.npy` sha256 `ca7555bae4760961547a15f2c8e454b60337ed823415fb8556365feb3071ba43`;
    - from `<home>/.cache/eta-rxncat-tmp/r0105/pmc1/uma/`.
    - Opted in at 0.85 / 0.70 / 0.02, it passes, with signed 0.929, per-bond 0.805 (both) within 1e-3, and
      directions `ok`.
  - **T2 (GFN2 real saddle):** the same for `gfn2/ts_forming_only.{xyz,hessian.npy}` (sha256 `c59522a4…`,
    `8247a5dd…`): signed 0.905, per-bond 0.784.
  - **T3 (heterolysis):** an analytic mode where the forming bond does not move. It fails
    `bond_motion_undetermined` or `bond_score_below_threshold`: the 12-04 H-3 case.
  - **T4 (wrong direction):** the breaking bond shortens. It fails `bond_wrong_direction`.
  - **T5 (three-centre RE):** an analytic mode. Records the forming-only and signed values (Ni's evidence); no gate
    assertion beyond the record.
  - **T6 (CPA unchanged):** CPA's shipped plans' keys and records are byte-equal; `test_stage_keys_v060` is green
    and unedited.
  - **T7 (GFN2 core):** the GFN2 identity core reads the opted-in options.
  - **T8 (precedence):** a toy with one negative eigenvalue under `single_negative` follows it. With two negatives it
    falls back to the signed pick, not the forming-only one. The seed search uses the signed pick.
  - **T9 (bind):** the bind rules for partial opt-in.
- [x] Mutations: drop the sign fix; swap forming/breaking signs; drop the band; key the value instead of the
  switch. Each is caught.
- [x] `git diff --exit-code <start> -- src/eta_rxncat/optimize/prfo.py` exit 0.
- [x] Gates through the line. Commit named files. Run the updater once. Write the proof. Hand back.

## 4. The Negative Space (Constraints)

- **DO NOT** edit `src/eta_rxncat/optimize/prfo.py` or `prfo_single_negative.py`'s behaviour for plans that do not
  opt in.
- **DO NOT** change the global 0.50 overlap, P-RFO's global `min_initial_overlap` 0.60, the distance window, the
  in-phase check (forming-only), the active-core KE check or the mode count.
- **DO NOT** key the per-TS values, or turn G-E on for a template that does not set all three opt-in items.
- **DO NOT** lower the noise band, or change 0.85 / 0.70 / 0.02 except by TJ's mark.
- **DO NOT** declare G-E in any shipped plan (slice 03 adds the S_N2's).
- **DO NOT** run any engine job other than the two GFN2 noise Hessians. **DO NOT** edit or approve lore.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [x] `sha256(prfo.py)` at Start and end, equal. Every shipped case plan's stage keys are equal (command, exit).
- [x] The noise re-measure: store, keys, the two Hessians' sha256, the per-bond |Δ| table, the band rule's result.
- [x] T1–T9 with names and results. T1/T2 values against PM-C1's.
- [x] Each mutation with the test that caught it.
- [x] The record fields added (opted-in only) and the pins checked unchanged.
- [x] ruff check, the ruff format oracle, mypy, the full suite (through the line) and the scrub, each with command
  and exit.

## Source material

- ADR-0094 (CANON; items 1, 2, 4, 5), ADR-0101 (PROPOSED/CANON per the lore list), ADR-0034, ADR-0035, ADR-0047.
- `src/eta_rxncat/optimize/{prfo,prfo_single_negative,ts_base}.py`; `src/eta_rxncat/thermo/{ts,modes}.py`;
  `src/eta_rxncat/orchestrator/{ts,scheduler,refine}.py`; `src/eta_rxncat/core/{run_plan_models,ts_models}.py`.
- PM-C1 (resolve, 12-10): `<home>/.cache/eta-rxncat-tmp/r0105/pmc1/` and the page folder
  `<planning>/v0.10.5-charged/resolve/pmc1-page/` (values.json).
- TJ's 12-08 rule: `<planning>/ts-validation-option-c/V0110-INPUTS.md` (~147-160).
- ADR-0103, the G-E ADR (PROPOSED at compile).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. SR-2 applies to the two GFN2 noise Hessians.

## Status

- compiled

## Dependencies

- Slice 01 (OPR.0.10.5.1): the charged bind lets the S_N2 fixtures run through bind in tests.
- Slice 03 depends on this slice.
