---
id: OPR.0.10.4.15
slice: 15-ensemble-single-negative-mode
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-09 against scaffold (hyper_scope slice create)"
created: "2026-12-09"
intent: "On an ensemble TS re-search started from a converged seed's core, follow the start's single negative projected-Hessian mode (below -1e-3 Eh/Bohr^2) instead of the forming-only overlap pick, in a new module that leaves prfo.py and every seed, pre-relax, CREST and other-plan key untouched, opt-in through TSEnsembleOptions.research_initial_mode and declared only in CPA's ensemble plan (TJ C, 12-09), with the pick recorded per search and member and only CPA's ensemble plan pin moving."
depends_on: [OPR.0.10.4.14]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_optimize
parent: null
hacf_touches: [src/eta_rxncat/optimize/prfo_single_negative.py, src/eta_rxncat/optimize/ts_base.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/core/ts_models.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/__init__.py, tests/e2e/data/cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml, tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, tests/unit/test_dump_stability.py, "tests/unit/optimize/**", "tests/unit/orchestrator/**", "tests/unit/core/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: on an ensemble TS re-search, follow the single negative mode (TJ C; opt-in, CPA only, keys scoped)

`depends_on`: [OPR.0.10.4.14]. Nodes: `eta_rxncat_optimize` (blast radius also `eta_rxncat_selectivity`, `eta_rxncat_species_runner`, `eta_rxncat_core`). CPU only, with no engine. Slice 06 depends on this slice.

## Intent

All 10 of CPA's TS-1-major re-searches failed `ts_search_failed:no_reaction_mode` before step 0 (slice 06's CPA job at `591cfb1`). The diagnosis is spec-architect's, 12-09: `<home>/.cache/eta-rxncat-tmp/arch-cpadiag/handback.md`, `diag.json`, `ee-review/cpa-major-failed/README.md`, and `ee-review/cpa-minor/`.

- **The pick.** P-RFO's first step (`optimize/prfo.py` `_choose_mode`, ~491-531) takes the projected Cartesian Hessian eigenvector with the largest |overlap| with the **forming-only** stretch, and refuses below `min_initial_overlap` 0.60 (~509-518). `orchestrator/ts.py` ~385-390 passes only `forming_bonds`.
- **Why CPA major fails.** CPA's major UMA TS is nearly synchronous: C5–C10 1.725 Å, C0–C1 1.728 Å, and mode 0's per-bond components are +0.72/−0.71. Every re-search starts on the converged seed's frozen core (CREST around `seed_final`, `ts_ensemble.py` ~914; core-frozen pre-relax ~981), so every start scores 0.566–0.569. It is one deterministic failure, repeated 10 times.
  - The seed's projected Hessian has exactly one negative eigenvalue (−0.01852 Eh/Bohr²; the next is +2.6e-5), and the runner-up overlap is 0.392.
- **Why it matters.** Minor kept 5 members. Its crest:7 (86 % weight) is synchronous and 2.41 kcal/mol below the minor seed, which flips the ensemble ee. Major has to be searchable on equal terms.

TJ's words, 12-09, via the advisor, verbatim:
- ~04:40Z: "CPA TSs are all good." (His structure review of every CPA start, mode and face sign found no scrambling.)
- ~04:41Z: "C: fix now (~1 day)". The lead and the advisor recommended D. TJ chose C knowing the push slips about a day and that v0.11.0 replaces this code.

This slice adds **one opt-in rule**: when a TS re-search starts from a converged seed's core (the ensemble path), and the start's own projected Hessian has **exactly one** negative eigenvalue, follow that mode instead of the forming-only overlap pick. Only CPA's ensemble plan declares it, and only CPA's re-search `ts_opt` keys move.

ADR-0101 (PROPOSED 12-09 by resolve) records the decision. It is interim: v0.11.0's all-bonds TS rule replaces it. Seats never approve it.

**Context the builder needs:**

- **The rule (Mini-requirement 1).**
  - **Where it lives:** a new module `src/eta_rxncat/optimize/prfo_single_negative.py`, never `prfo.py`.
    - `prfo.py`'s bytes are the optimizer identity (`_source_identity`, ~59-63). They key every `ts_opt` row of every case (`ts.py` `ts_stage` ~364-365), and `tests/unit/orchestrator/test_stage_keys_v060.py` pins a `ts_opt` key literal that holds them.
    - **`prfo.py` is not edited by one byte.** If the rule cannot be built without editing it, STOP and hand back to the lead with the cost.
  - **The shape (resolve's reading, at `36b0345`):**
    - `SingleNegativePRFOOptimizer(PRFOOptimizer)`. Its `find_saddle` repeats the base's input checks (`resolved_options`, `_checked_pairs`, the atom count and `rigid_complement` rank, ~291-304; import, don't copy, the helpers). It then runs a `_Search` subclass that overrides `_choose_mode` **only when `previous is None`**. Every later step, the Bofill refresh path (~421-431) and every option behave as in the base.
    - It keeps the base's `identity` (`prfo`, `src-<prfo.py sha16>`) and `OPTIONS`.
    - **The Hessian is the start's own:** the first exact Hessian P-RFO evaluates at the start (`run` ~409, `_exact(self.state)`), rigid-projected by `_projected_eigen` (~213-217), at no extra engine call. The seed's Hessian is not used: the start is a different (pre-relaxed) geometry, and its own Hessian already exists at the point of the pick.
  - **What counts as negative:** a projected eigenvalue `< −1.0e-3` Eh/Bohr² (strict). This is one module constant, not a plan field.
    - **Basis** (architect's `diag.json`, from the stored frequency Hessians): the reaction eigenvalue is −0.01852 at the major seed TS, −0.01754 at the minor seed TS and −0.01686 at a minor member, and the next eigenvalue is +2.6e-5 to +3.4e-5. So the bar is about 17× below the reaction mode and about 30× above the largest measured soft eigenvalue.
    - A soft eigenvalue in (−1e-3, 0) of a core-frozen, non-stationary start is not counted.
    - The constant changes only through a new ADR. Its value is keyed through the module's sha (below).
  - **The pick at the first step:**
    - **Exactly one** eigenvalue below the bar: follow it (index 0 of the ascending eigenvalues). There is no overlap floor; the A2 identity gate and the orientation check judge the result.
    - **Zero, or more than one:** the base pick, unchanged, including its `no_reaction_mode` failure. The failure reason literal is unchanged; its message gains `"; single_negative not applied: <K> projected eigenvalues below -0.001 Eh/Bohr^2"`.
  - **What is recorded on each search.** `TSSearchResult` (`core/ts_models.py` ~119) gains `initial_mode: InitialModePick | None = None`, omitted from the dump while `None` (a wrap serializer, as `TSTemplateBinding` does), so every existing dump and cached payload keeps its bytes. Only the new optimizer sets it. `InitialModePick` (`CoreModel`):
    - `rule`: `"single_negative"` or `"forming_overlap"` (the pick used);
    - `n_negative`: the count below the bar;
    - `followed_index` and `followed_eigenvalue_hartree_per_bohr2`;
    - `forming_overlap_followed`: the followed mode's |overlap| with the forming stretch;
    - `forming_overlap_best` and `forming_overlap_best_index`: the base pick's maximum and its mode, i.e. the overlap it would have had. The best is below 0.60 when the base would have refused.
    
    It rides in the `ts_opt` payload, so a cache hit still reports it.
- **The plan setting and the keys (Mini-requirement 2).**
  - `TSEnsembleOptions` (`core/selectivity_models.py` ~235) gains `research_initial_mode: Literal["forming_overlap", "single_negative"] = "forming_overlap"`. Add it to `_TS_ADDED_KEYS` (~154), so it is omitted from a dump at its default and every other plan keeps its `plan_sha256`.
  - **Only CPA's `uma.ens.plan.yaml` declares `research_initial_mode: single_negative`.** Its `ensemble_options` block is plan-wide, so it covers both pathways (TS-1-major, TS-1-minor), as TJ asked. Add one header-comment sentence and one `SOURCES.md` sentence (what it is and why). Comments are not part of the digest.
  - **The scoping (the answer to the lead's key question):**
    - `run_ts_ensemble_detailed` searches the seed with `recipe` (`ts_ensemble.py` ~831) and each re-search with the same `recipe` (~1075). With `single_negative`, only the re-search call gets a recipe whose `ts_optimizer` is `SingleNegativePRFOOptimizer` (`dataclasses.replace`). The seed call keeps `recipe`, so the seed's `ts_opt` and `frequency` keys are unchanged.
    - `TransitionStateOptimizer` (`optimize/ts_base.py` ~19) gains a `stage_key_options` property returning `{}`. The new optimizer returns `{"opt.initial_mode": "single_negative", "opt.initial_mode_version": "src-<first 16 hex of prfo_single_negative.py's sha256>"}`.
    - `_TSRun.ts_stage` (`ts.py` ~357-369) adds `optimizer.stage_key_options` after the existing keys, as `breaking_bonds` is keyed only when declared (~367). An empty dict adds nothing, so every existing key is byte-identical.
    - The pre-relax key (`_PreRelax.stage`, ~583-593) and the CREST key (`_CrestSearch.stage`, ~714-727) read no `TSEnsembleOptions` field. They stay byte-identical, so CPA's CREST blocks and pre-relaxations stay cache hits.
    - Nothing else reads the field: `ts_fallback.py` ~450, `selectivity.py` ~398 and `scheduler.py` ~1164 pass `options` through unchanged. Refine re-optimisation (`refine.py` ~680) builds its own recipe and is out of scope. CPA's refine level is a single point.
- **Tests (Mini-requirement 3).** Use real code paths with stub or toy engines, as `tests/unit/optimize/test_prfo.py` and the ensemble tests do. Don't mock `_choose_mode`, `_projected_eigen` or the eigenvalue count.
  1. **The synchronous toy.** A toy potential whose saddle's single negative mode has a forming-stretch overlap below 0.60, and which has a strongly coupled breaking coordinate. `PRFOOptimizer` raises `no_reaction_mode`. `SingleNegativePRFOOptimizer` converges to the saddle, with `initial_mode.rule == "single_negative"`, `n_negative == 1` and `forming_overlap_best < 0.60`.
  2. **Fallback.** On a start with zero negative eigenvalues and on one with two (each below the bar), the new optimizer behaves as the base:
     - where the base pick succeeds, the trajectories (`history` energies and steps) are equal, with `initial_mode.rule == "forming_overlap"`;
     - where it fails, both raise `no_reaction_mode`, and the new message names K.
     - A start with one eigenvalue below the bar and one in (−1e-3, 0) counts as one.
  3. **Seed and single-member unchanged.** With `research_initial_mode: single_negative`:
     - the seed's `ts_opt` key equals the key without it;
     - a seeds-only ensemble's member is equal field for field;
     - every re-search's `ts_opt` key differs;
     - the pre-relax and CREST keys are equal.
     
     `test_stage_keys_v060` stays green, unedited.
  4. **Keys, both ways.**
     - CPA's re-search keys change and its seed keys don't (test 3, on a toy recipe).
     - Every committed plan under `tests/e2e/data/cases/*/plans/` except CPA's `uma.ens.plan.yaml` loads with `research_initial_mode == "forming_overlap"`. The NHC plans are checked with `ETA_RXNCAT_SI_DIR` set and skip cleanly without it.
     - `prfo.py` is unchanged against the Start sha (`git diff --exit-code <start> -- src/eta_rxncat/optimize/prfo.py`, in the proof).
  5. **Pins.**
     - The pre-ruled move is `PLAN_SHA256_V0104["cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml"]` `f6c327b37279b19e` → the new value (`tests/unit/test_dump_stability.py` ~99).
     - No `CASE_DUMP_SHA256` moves (`case.yaml` names the plan by path), and no committed record changes (the new fields are omitted while unset; no CPA ensemble candidate is committed).
     - Any other moved pin is stop-and-report. List every pin checked in the proof.
  6. **Mutations, each caught by a named test:**
     - the bar at `<= −1e-3` or at 0;
     - the count rule `== 1` → `>= 1`;
     - the override applied at every step, not only the first;
     - the key entry dropped from `stage_key_options`;
     - the re-search recipe swap applied to the seed call too.
- **Recording on the ensemble (Mini-requirement 4).**
  - `TSEnsembleMember` (~370) and `TSEnsembleExclusion` (~448) gain `initial_mode: InitialModePick | None = None`, omitted while `None` (each serializer's existing pattern). It is copied from the member's search result, for kept members and for converged members excluded later (A2, face, orientation, window, dedup).
  - A failed search's exclusion has none; its stored message carries K.
  - No other record field changes.

## 1. The Confidence Mandate

**Score: 9/10.**

Read or measured by resolve at `36b0345` before compiling:
- `_choose_mode`, `_source_identity` and `find_saddle` (`prfo.py`);
- `ts_stage` and the call (`ts.py`);
- the seed and re-search calls, the pre-relax key and the CREST key (`ts_ensemble.py`);
- `TSEnsembleOptions` and its omit-at-default serializer;
- every caller of `run_ts_ensemble_detailed` and `run_transition_state`;
- the `ts_opt` key pin (`test_stage_keys_v060.py:23`) and the plan pin (`test_dump_stability.py:99`);
- the eigenvalues in the architect's `diag.json`;
- the per-stage times in the architect's private copy of the CPA store (read-only).

Residuals:
- **The starts' own Hessians were never stored** (a failed `ts_opt` row keeps only its message), so whether each major start has exactly one eigenvalue below −1e-3 is first observed in slice 06's rerun. The basis is the seed TS's Hessian, and the starts share its frozen core exactly (core RMSD 0.0000 Å).
  - If most major starts still fall back and fail, that is a **finding** reported with each K, not a tuning. The bar changes only through an ADR.
- **There is no overlap floor on the followed mode:** a start whose single negative mode is not the reaction would climb it. A2 and the orientation check judge every result, and the record shows `forming_overlap_followed` for TJ's page.

## Mini-requirements

1. **The rule** in a new module, at the first step only, on the start's own projected Hessian, with the bar at −1.0e-3 Eh/Bohr² (strict); fallback unchanged; `prfo.py` untouched; `InitialModePick` on the search result, omitted while unset.
2. **The opt-in plan setting** `research_initial_mode`, declared only in CPA's `uma.ens.plan.yaml`; keyed only into the re-search `ts_opt` key through `stage_key_options`; the seed, pre-relax and CREST keys and every other plan unchanged.
3. **The tests:** synchronous toy, fallback (0 and 2 negatives, and the soft one), seed and single-member unchanged, keys both ways, the one pre-ruled pin, the mutations.
4. **The ensemble records:** `initial_mode` on members and on converged exclusions, omitted while unset.

## 3. Implementation Plan (Task List)

- [ ] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha.
- [ ] The new module, the base `stage_key_options`, and `ts_stage` reading it.
- [ ] `InitialModePick` and the three model fields with their omit rules.
- [ ] `research_initial_mode` on `TSEnsembleOptions`; the re-search recipe swap in `ts_ensemble.py`; the member and exclusion copy.
- [ ] Tests 1-4, then the CPA plan edit, `SOURCES.md` and the pin (test 5), then the mutations (test 6).
- [ ] Gates through the line (CPU suites, `--ram-mb 4096`): the full suite with `ETA_RXNCAT_SI_DIR` set and with it unset.
- [ ] Commit the named files only. Run the updater once. Write the proof. Hand back to the lead.

## 4. The Negative Space (Constraints)

- **DO NOT** edit `src/eta_rxncat/optimize/prfo.py`, or change the base pick, `min_initial_overlap`, any P-RFO option or the optimizer identity.
- **DO NOT** change the seed search, refine re-optimisation, the A2 identity gate, the orientation check or ε, the face check, the dedup or the weighting.
- **DO NOT** declare the setting in any plan but CPA's `uma.ens.plan.yaml`, or move any pin other than its plan pin.
- **DO NOT** make the bar a plan field, or change it without an ADR.
- **DO NOT** edit ADR-0101 or approve lore.
- **DO NOT** run an engine or any job other than CPU suites. No `--gpu`. **DO NOT** print or commit NHC coordinates (ADR-0099).
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. **DO NOT** touch slice 06's working-tree files.

## Proof contract

- [ ] `git diff --exit-code <start> -- src/eta_rxncat/optimize/prfo.py` exit 0, and `test_stage_keys_v060` green and unedited.
- [ ] The key scoping, file:line: where the seed and the re-search get their recipes; `stage_key_options` in `ts_stage`; the pre-relax and CREST keys untouched.
- [ ] Tests 1-4, each with its name and result. The plan pin, old → new, and the list of pins checked unchanged.
- [ ] Each mutation, with the test that caught it.
- [ ] ruff check, the ruff format oracle, mypy, both full suites (through the line) and the scrub, each with its command and exit.

## Source material

- `src/eta_rxncat/optimize/prfo.py` (~59-63, ~213-217, ~278-304, ~399-531); `src/eta_rxncat/optimize/ts_base.py` (~19).
- `src/eta_rxncat/orchestrator/ts.py` (~357-415); `src/eta_rxncat/orchestrator/ts_ensemble.py` (~583-593, ~714-727, ~831, ~1075-1090).
- `src/eta_rxncat/core/ts_models.py` (~119-163); `src/eta_rxncat/core/selectivity_models.py` (~154, ~235-367, ~370-470).
- `tests/unit/optimize/test_prfo.py`; `tests/unit/orchestrator/test_stage_keys_v060.py`; `tests/unit/test_dump_stability.py` (~96-101).
- CPA's `uma.ens.plan.yaml` and `SOURCES.md`.
- The architect's diagnosis: `<home>/.cache/eta-rxncat-tmp/arch-cpadiag/` (`handback.md`, `diag.json`) and `ee-review/cpa-major-failed/README.md`.
- ADR-0101 (PROPOSED). The v0.11.0 inputs: `<home>/.hacf/eta-rxncat-hacf/drafts/ts-validation-option-c/V0110-INPUTS.md` (~123-128, ~147).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.14 (the last audited slice on the branch: the orientation check and ε, which still judge every result here).
- Slice 06 (OPR.0.10.4.6) depends on this slice. Its CPA ensemble rerun recomputes only CPA's re-search stages.
