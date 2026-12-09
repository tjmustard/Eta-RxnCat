---
id: OPR.0.10.4.14
slice: 14-ee-over-ensembles
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-09 against scaffold (hyper_scope slice create)"
created: "2026-12-09"
intent: "Turn on the existing absolute orientation check in the CPA and NHC ensemble plans (centres [5, 10] and [3, 71]; TJ A), prove it excludes a reflected member the face check misses, let kind ee score multi-member pathways only when that check covered every pathway (TJ b; refused otherwise, naming F8 and DV-08) with the shared Boltzmann sum unchanged, and add the near-flat orientation_ambiguous rule once TJ sets its threshold, moving only the two ensemble plan pins."
depends_on: [OPR.0.10.4.13]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/selectivity.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/core/selectivity_models.py, tests/e2e/data/cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml, tests/e2e/data/cases/nhc-michael-wang2020/plans/uma.ens.plan.yaml, tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md, tests/unit/test_dump_stability.py, "tests/unit/orchestrator/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: ee over TS ensembles (TJ b), covered by the absolute orientation check (TJ A) on CPA and NHC

`depends_on`: [OPR.0.10.4.13]. Nodes: `eta_rxncat_selectivity` (blast radius also `eta_rxncat_scheduler`). CPU only, with no engine. Slice 06 depends on this slice.

## Intent

Slice 06's CPA ensemble job (at `591cfb1`, `uma.ens.plan.yaml`) ran 57 min, then exited with `SelectivityInputError`. `selectivity.py` ~93-97 refuses `kind="ee"` when a pathway has more than one member (DV-08). CREST now keeps several members per CPA TS. NHC has the same latent defect: its ensemble plan is also `ee`, and it passed only because each pathway kept one member.

The guard exists because of v0.6.0 RedTeam F8 (`docs/prd/v0.6.0/design/RedTeam_Report.md:44`): a mirror-image conformer belongs to the other enantiomeric pathway, and nothing assigned members to the right one. Resolve's reading at `591cfb1` (12-09) found that this was still true:
- **The face check can't tell the pathways apart.** It runs on every member (`ts_ensemble.py` ~1124-1131). When both forming-bond ends are defined, it compares `sign V_i * sign V_j` (`conformers/ts_sampler.py` ~193-269), and a reflection leaves that product unchanged. On CPA's SI seeds, TS-1-major and TS-1-minor both give face `(-1,)`.
- **The absolute check is off.** `orientation_centers` (`ts_ensemble.py` ~1133, `_orientation_signs` ~504-524) is empty in both plans (CPA `uma.ens.plan.yaml` lines 70 and 82; NHC lines 75 and 86).
- **The other gates don't see faces.** `expected_face` is null; the identity gates compare bond graphs only; the dedup's proper-rotation rule never merges a mirror image, but doesn't assign one to a pathway either.

TJ's decisions, verbatim:
- 12-09 ~02:00Z: "(b) allow ee over ensembles";
- 12-09 ~02:05Z, on resolve's options: "A: turn the existing check on".

This slice:
1. turns the existing absolute check on in the two ensemble plans;
2. tests that it excludes a reflected member;
3. lets ee run over multi-member pathways only when that check covered every scored pathway;
4. adds the near-flat rule at TJ's threshold, ε = 0.5 Å³ absolute (amended 12-09; item 3 below).

ADR-0100 (PROPOSED 12-09 by resolve) records the decision. Seats never approve it.

**Context the builder needs:**

- **Orientation centres (Mini-requirement 1).**
  - CPA: `orientation_centers: [5, 10]` on both TS blocks (TS-1-major, TS-1-minor), i.e. C5 and C10, the forming-bond ends.
  - NHC: `orientation_centers: [3, 71]` on both TS blocks (TS5RR, TS5SS), i.e. C3 and C71.
  - Ru: unchanged. Ru has no selectivity kind.
  - Both centres of each case are forming-bond atoms, so they are already in the frozen set (F-1). The frozen set and every stage key stay the same.
  - **What `_orientation_signs` needs.** At least 3 neighbours in the seed's perceived bonds (`ts_ensemble.py` ~517 raises below 3). It uses the three lowest-index ones.
    - At CPA's SI seeds, the forming C5-C10 bond is perceived (1.81 Å major, 1.77 Å minor), so each centre has **4** neighbours:
      - C5: C2, C10, H14, H15 (frame `[2, 10, 14]`);
      - C10: C5, N7, C11, H12 (frame `[5, 7, 11]`).
    - That is valid for the check. The lead's 02:03Z wording "exactly 3" is replaced by "≥ 3, with the frame recorded" (resolve, 12-09; flagged in the hand-back).
  - **Precondition (the builder checks it before editing; counts and frames only).**
    - For every pathway's seed, each declared centre has ≥ 3 neighbours in `perceive_bonds` of the seed, and the |V| over its frame is at least ε = 0.5 Å³ (amended 12-09).
    - Run it on the SI seed, and also on the run's located seed if the kept slice 06 store copy has one (the check uses the located seed's bonds; `ts_ensemble.py` ~852 and ~861).
    - NHC is checked through `ETA_RXNCAT_SI_DIR`. Print counts, frame indices and volume magnitudes only, **never coordinates** (ADR-0099).
    - **If a centre fails, stop and hand back to the lead.**
  - Resolve's CPA measurement (script `<home>/.cache/eta-rxncat-tmp/resolve-0104-s14/cpa_orient.py`, sha256 `6ab8061446560590446a7c55b4be320d273a01c99a5d65fc4b9a25749517aab6`, `.venv/bin/python <script> tests/e2e/data/cases/cpa-aza-cope-falcone2021`, exit 0). Signed volumes over the frames, in Å³:

    | Seed | C5 | C10 | Signs |
    |---|---|---|---|
    | TS-1-major | −2.35 | −2.78 | `[-1, -1]` |
    | TS-1-minor | +2.29 | +2.75 | `[+1, +1]` |

    The check separates the two pathways at both centres. The builder reproduces this table with its own script.
  - **Plan digests.** `orientation_centers` is in the plan model (`run_plan_models.py` ~204), so `plan_sha256` moves. Pre-ruled pin moves, and only these:
    - `PLAN_SHA256_V0104["cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml"]` `5c8e6bfd3800286f` → the new value;
    - `PLAN_SHA256_V0104["cases/nhc-michael-wang2020/plans/uma.ens.plan.yaml"]` `a23605e6eeba2555` → the new value, measured with the SI supplied.

    Both are in `tests/unit/test_dump_stability.py` ~96-101; they are slice 05's plan pins. No `CASE_DUMP_SHA256` moves: `case.yaml` names the plan by path. No committed record carries these plans' digests, because no CPA or NHC ensemble candidate is committed. Any other pin that moves is stop-and-report.
  - **Stage keys.** `orientation_centers` reaches only the member verdict (`ts_ensemble.py` ~861 and ~1133; passed through `scheduler.py` ~1178 and ~1250 and `ts_fallback.py` ~467). By resolve's grep it is in no stage key. Show it with a test: the TS ensemble's stage keys (CREST block, pre-relaxation, `ts_opt`) are equal with and without the centres on a toy template.
  - Update each plan's header comment and `SOURCES.md` line (one sentence: the centres and why). Comments are not part of the digest.
- **The reflected-member test (Mini-requirement 2).**
  - Use the real check path: `run_ts_ensemble_detailed` with a stub engine or optimizer, as the existing ensemble tests do.
  - Make a sample the exact mirror image of the seed: reflect every coordinate through a plane. It has the same graph, so it passes every identity gate.
  - With centres declared, it is excluded as `orientation_mismatch`. With centres empty, it is kept, which pins the gap F8 described.
  - **Also show that the face check misses it:** on a toy whose forming-bond ends are both defined, the mirror has the same `forming_bond_configuration`.
  - Don't mock `_orientation_signs` or the sign.
- **The near-flat rule (Mini-requirement 3), amended 12-09: ε = 0.5 Å³, absolute.** TJ, 12-09 ~02:15Z, verbatim, via the advisor: "A: absolute 0.5 Å³ (Rec)". The HOLD is lifted.
  - **Today's behaviour.** `_orientation_signs` (`ts_ensemble.py` ~522-523) is `int(np.sign(np.linalg.det(...)))`. There is no threshold and no dead-band.
    - A volume of exactly 0 gives sign 0. It doesn't equal the seed's ±1, so the member is excluded as `orientation_mismatch`, with nothing saying it was flat.
    - A volume within float noise of 0 gets an arbitrary sign. The member is kept or excluded silently.
    - A seed at 0 makes every member that is not flat mismatch.
  - **Basis for ε.** CPA's SI seed |V| over the check's own frames is 2.29–2.78 Å³ (table above), so ε = 0.5 Å³ is about 20 % of the smallest. It is one absolute value, applied at every declared orientation centre of every plan. It is not a plan field and not per case.
  - **The contract, ε = 0.5 Å³:**
    - **A member.** If `|V| < ε` (strict) at any declared centre, the member is excluded with its own reason, `orientation_ambiguous`. The record lists each such centre and its `|V|`, and the member shows on TJ's page. This test runs **before** the sign comparison, so a flat centre is never reported as `orientation_mismatch`.
    - **The seed.** If `|V| < ε` at any centre of the seed, the ensemble fails `seed:orientation_ambiguous` and the node stops.
    - **At exactly `|V| = ε`**, the member is not ambiguous; its sign is compared as usual. Resolve sees no reason to treat the boundary otherwise: the boundary is a measure-zero case, and strict `<` matches the wording "inside ε".
    - Nothing is kept silently and nothing is dropped silently. `sign(0)` and float noise both fall inside ε.
    - Many members inside ε is a **finding**, reported to the lead with the counts. It is never tuned away; ε changes only on TJ's word.
  - **Tests (ε = 0.5 Å³):**
    - a member with `|V| = 0.25` at one centre → `orientation_ambiguous`, recording the centre and |V|;
    - a member at exactly 0 → `orientation_ambiguous`, not `orientation_mismatch`;
    - a member at `|V| = 1.0` with the seed's sign → kept; at 1.0 with the opposite sign → `orientation_mismatch`;
    - a seed with `|V| < 0.5` at a centre → `seed:orientation_ambiguous`.
    - Build each geometry by moving one atom of a real frame toward the plane of the other three; don't mock `_orientation_signs`.
    - Mutate the rule (`<` → `<=`, ε → 0, the ambiguity test moved after the sign comparison): the tests catch each mutation.
  - **Pre-ruled pin.** The new reason extends `selectivity_models.py`'s exclusion pattern (~42, which already lists `orientation_mismatch`). Any pin that moves because of that literal is pre-ruled, and the proof lists it. No committed record changes, since no committed record has an ambiguous member. Any other moved pin is stop-and-report.
  - Slice 06's reruns record every member's |V| at each centre and count the members inside ε per pathway (slice 06 amendment).
- **ee over ensembles (Mini-requirement 4).**
  - **The rule.**
    - `score_selectivity` gains a keyword-only `orientation_checked: bool = False`.
    - `kind="ee"` with any multi-member pathway is allowed only when `orientation_checked` is `True`.
    - Otherwise it raises `SelectivityInputError`, and the message names F8 and DV-08, e.g. `"kind='ee' over multi-member ensembles needs every pathway's members checked for absolute orientation (orientation_centers; F8, DV-08): pathway 'x' has n members"`.
    - de and regio are unchanged.
  - **The weighting is unchanged and shared.** `_pathway_free_energy_hartree` (~52-59), `G_p = -RT ln Σ g_i exp(-G_i/RT)`, is already what de and regio use. There is no ee-specific weighting.
  - **The scheduler** (`Scheduler.score`, ~1320-1327) passes `orientation_checked=True` exactly when, for every scored pathway, the chosen template of that pathway's node at the gate level declares non-empty `orientation_centers`.
    - A node's templates already share one centre set (`scheduler.py` ~645).
    - Check that a refine gate level reuses the members the checked opt level searched, and say so in the proof.
  - `run_selectivity` (`selectivity.py` ~380) declares no centres. It passes nothing and keeps the refusal.
  - **Resolve's ruling on the no-centres case** (the lead's lean, agreed): it stays refused. Nothing else covers F8 there, and an ee over unchecked members can sum the wrong enantiomer silently.
  - **No record field changes.**
    - The member exclusions (`orientation_mismatch`, later `orientation_ambiguous`) already show the check's effect.
    - `SelectivityResult`'s fields and dump stay the same.
    - Every committed record re-dumps byte-equal (`test_dump_stability`).
  - **Tests:**
    1. **Hand-calculated ensemble ee**, T = 298.15 K, RT = 0.5924849497 kcal/mol (eta's `R_GAS`, `J_PER_MOL_TO_HARTREE` and `HARTREE_KCAL_MOL`).
       - Members, with G relative to a common base in kcal/mol:
         - pathway A: (0.0, g=1) and (0.5, g=1);
         - pathway B: (1.0, g=1) and (1.2, g=2).
       - Expected: G_A = −0.2119286225, G_B = +0.4746656930, ddG = 0.6865943154 kcal/mol, ee = 52.2243166627 %.
       - The lowest-member-only values would be ddG 1.0 and ee 68.787 %, so the test also shows the members matter.
       - Write the expected numbers in the test as literals, with the hand derivation in the docstring. Tolerance: `abs=1e-6` on ddG (kcal/mol) and on ee (percent).
    2. **Single-member ee is byte-identical:** the `SelectivityResult` JSON for a two-pathway single-member ee, with both `orientation_checked` values, equals a literal pinned from the code at slice start.
    3. **No centres:** multi-member ee with `orientation_checked=False` raises, and the message names F8.
    4. **Scheduler:** a toy plan with two multi-member ee pathways is scored when its templates declare centres, and refused when they don't.
    5. Mutate the guard (drop the `orientation_checked` condition; drop the multi-member condition): each of tests 2-4 catches it.
- **The ADR.** ADR-0100 is PROPOSED, and the builder does not edit it. Resolve added the near-flat rule (ε = 0.5 Å³) to its body on 12-09, in the same commit as this amendment.

## 1. The Confidence Mandate

**Score: 9/10.**

Measured or read by resolve before compile, at `591cfb1`:
- the guard (`selectivity.py` ~93-97) and the shared weighting (~52-59);
- the face descriptor's reflection invariance, from its code (`ts_sampler.py` ~209-210) and measured on CPA's seeds;
- the absolute check and its 3-neighbour requirement (`ts_ensemble.py` ~504-524);
- CPA's centre counts and volumes;
- `orientation_centers` absent from every stage key (grep across `src`);
- the plan pins (`test_dump_stability.py` ~96-101);
- the call sites of the scorer (`scheduler.py` ~1325, `selectivity.py` ~403).

Residuals:
- **NHC's centre counts** are not measured (its SI is outside the repo). The precondition has a stop rule.
- **Mini-requirement 3's ε** (0.5 Å³, TJ 12-09) is set from CPA's SI seeds only. The members' |V| distribution is first measured in slice 06's reruns.

## Mini-requirements

1. **Centres declared:** CPA `[5, 10]` and NHC `[3, 71]` on every TS block of the two ensemble plans, after the precondition passes. Only the two pre-ruled plan pins move. The stage-key equality test.
2. **The reflected-member test:** excluded with centres, kept without them, and the face check blind to it.
3. **The near-flat rule at ε = 0.5 Å³, absolute and strict `<`:** `orientation_ambiguous` for a member (checked before the sign comparison), `seed:orientation_ambiguous` for the seed, the four tests and the mutations.
4. **ee over ensembles:**
   - `orientation_checked`, with the refusal message naming F8 and DV-08;
   - the scheduler's derivation;
   - `run_selectivity` unchanged;
   - the hand-calculated test, the byte-identity test, the no-centres test, the scheduler test and the guard mutations;
   - no record field change.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha.
- [x] The precondition (CPA from the tree; NHC through `ETA_RXNCAT_SI_DIR`; counts, frames and volume magnitudes only). Stop on a failure.
- [x] The plan edits, SOURCES.md, the two plan pins, the stage-key test.
- [x] The reflected-member test.
- [x] `orientation_checked` in the scorer and the scheduler; the tests and mutations.
- [x] Mini-requirement 3 at ε = 0.5 Å³; its tests and mutations.
- [x] Gates through the line (CPU suites, `--ram-mb 4096`): the full suite with `ETA_RXNCAT_SI_DIR` set (the NHC plan pin runs) and with it unset.
- [x] Commit the named files only. Run the updater once. Write the proof. Hand back to the lead.

## 4. The Negative Space (Constraints)

- **DO NOT** change the weighting, de or regio, `SelectivityResult`'s fields, any record writer, the frozen set, `expected_face`, or any stage key.
- **DO NOT** move any pin other than the two named plan pins (and, under Mini-requirement 3, the pins it names in the proof).
- **DO NOT** change ε (0.5 Å³) or make it per plan. It changes only on TJ's word.
- **DO NOT** edit ADR-0100, approve lore, or edit the Ru plan.
- **DO NOT** print or commit NHC coordinates (ADR-0099). **DO NOT** run an engine or any job other than CPU suites. No `--gpu`.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] The precondition table per case, per pathway seed and per centre: neighbour count, frame, |V| (NHC without coordinates). The script's sha256, command and exit.
- [ ] Both plan pins, old → new. A statement that no other pin moved (the `test_dump_stability` run).
- [ ] The stage-key equality test. The reflected-member test. The face-blind test.
- [ ] The hand-calculated test's numbers against the expected literals. The byte-identity, no-centres and scheduler tests. Each mutation, with which test caught it.
- [ ] Whether a refine gate level reuses the checked members (file:line).
- [ ] Mini-requirement 3's tests and mutations, and which test caught each. Any pin moved by the `orientation_ambiguous` literal.
- [ ] ruff check, the ruff format oracle, mypy, both full suites (through the line) and the scrub, each with its command and exit.

## Source material

- `src/eta_rxncat/orchestrator/selectivity.py` (~52-59, ~93-97, ~110-130, ~380-405); `src/eta_rxncat/orchestrator/ts_ensemble.py` (~504-524, ~745-880, ~1110-1135); `src/eta_rxncat/conformers/ts_sampler.py` (~193-269); `src/eta_rxncat/orchestrator/scheduler.py` (~645, ~1160-1180, ~1310-1360); `src/eta_rxncat/core/run_plan_models.py` (~168-230).
- `tests/unit/test_dump_stability.py` (~96-101); `tests/unit/orchestrator/test_selectivity_score.py`.
- The two ensemble plans and their SOURCES.md.
- `docs/prd/v0.6.0/design/RedTeam_Report.md:44` (F8); DV-08; ADR-0100 (PROPOSED); ADR-0099.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.13 (the last audited slice on the branch; `ETA_RXNCAT_SI_DIR` for the NHC precondition and the NHC plan pin).
- Slice 06 (OPR.0.10.4.6) depends on this slice.
