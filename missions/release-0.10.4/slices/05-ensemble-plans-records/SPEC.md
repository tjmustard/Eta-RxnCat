---
id: OPR.0.10.4.5
slice: 05-ensemble-plans-records
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Add the 0.50 A frozen-drift refusal, CREST's keyed 8.7 kcal/mol pre-optimisation window with a crest.impl bump, CREST energies as sampling-level provenance, coverage and window records with page flags, one pinned CREST ensemble plan per case, and gate-equal mirrored rows with their own acceptance block, moving only the pre-ruled pins."
depends_on: [OPR.0.10.4.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/conformers/crest_sampler.py, src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/orchestrator/reporting.py, src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/schema/run_data.v1.schema.json, src/eta_rxncat/review/assets/eta-view.js, src/eta_rxncat/casestudy/models.py, src/eta_rxncat/casestudy/check.py, tests/e2e/acceptance_record_case.py, tests/e2e/test_case_studies.py, tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml, tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md, tests/e2e/data/cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml, tests/e2e/data/cases/nhc-michael-wang2020/case.yaml, tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md, tests/e2e/data/cases/nhc-michael-wang2020/plans/uma.ens.plan.yaml, tests/e2e/data/cases/ru-metathesis-martinez2022/case.yaml, tests/e2e/data/cases/ru-metathesis-martinez2022/SOURCES.md, tests/e2e/data/cases/ru-metathesis-martinez2022/plans/uma.ens.plan.yaml, docs/tutorials/cpa-aza-cope.md, docs/tutorials/nhc-michael-wang2020.md, docs/tutorials/ru-metathesis-martinez2022.md, "tests/unit/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Ensemble options, coverage and window records, one CREST ensemble plan per case, and the case tooling

## Intent

Make the CREST TS ensembles of slice 06 possible and auditable:
- a frozen-drift refusal (0.50 Å, lead 12-06);
- CREST's pre-optimisation window as a keyed option set to 8.7 kcal/mol (TJ Q-I8 A), with a `crest.impl` bump;
- CREST energies kept as sampling-level provenance;
- coverage and window records (TJ Q-I5 A, Q-I8 A);
- one pinned CREST ensemble plan per case;
- mirrored, gate-equal comparison rows with their own acceptance block (TJ Q-I6 A).

Mission R14–R22, T3, T6 and T7; RT-02, RT-04, RT-10 and RT-16; F-1 and F-3. CPU only, no engine.

**Context the builder needs** (re-derived by resolve at `b438fcd`; re-derive any `~` line that moved):

- **T7 (resolve ruling at compile).**
  - The run records each CREST start's energy **relative to its block's lowest**, in kcal/mol, at CREST's level: cheap, and straight from `crest_conformers.xyz`.
  - The **re-ranking per member against the seed**, (UMA G − seed G) − (GFN-FF E − seed GFN-FF E), needs the seed's GFN-FF energy, which the run never computes. Slice 06 measures it offline by resolve's M-7 method and records it in a committed measurement file shown on the page.
  - So this slice adds no xtb call to the run.
- **R14 frozen drift.**
  - In `search_ts_samples`' CREST branch (`conformers/ts_sampler.py` ~668-680), `place_and_reset` already returns per-conformer `drift`. A conformer whose drift exceeds `frozen_drift_max_angstrom` (a `TSEnsembleOptions` field, default `None` = off, so every shipped record and key is unchanged) is refused as `frozen_drift`. The check runs **before** `crest_check`, so the bond reason is honest.
  - Count `crest_excluded_frozen_drift`, and record every start's drift (a list on the CREST record; omitted when the field is off).
  - `CrestStartRefusal` and `_EXCLUSION_REASON` gain `frozen_drift`.
  - Every ensemble plan of this slice sets **0.50**. Basis, to go in the SPEC's docstring and SOURCES:

    | Starts | Frozen-set drift (Å) |
    |---|---|
    | Ru | max 0.294 (TS_cis) and 0.246 (TS_trans) |
    | CPA, 95 | max 0.121 |
    | NHC passing today, 148 | top 0.305–0.346, then 0.429, then **0.595** |
    | NHC refused today, 17 | 0.570–0.739 |

    0.50 sits in the gap 0.429–0.570, 0.21 Å above Ru's maximum. It refuses the one 0.595 passer, which is the same artefact: CREST moved the frozen core, and `place_and_reset` snapped it back and stretched C2–H4 (and, in some starts, C71–C74), whose partners are unfrozen.
  - The frozen set does **not** gain H atoms (lead 12-06).
- **R15 window (T3).**
  - `TSEnsembleOptions.crest_energy_window_kcal_mol: PositiveFiniteFloat | None = None` (`core/selectivity_models.py` ~201-260).
  - When set, `build_argv` (`conformers/crest_sampler.py` ~326-350) adds `-ewin <value>`, and the CREST stage options (`orchestrator/ts_ensemble.py` ~575-583) key `crest.ewin_kcal_mol`. At `None` there is no flag and no key.
  - **`CREST_IMPL` 1 → 2** (`crest_sampler.py` ~40). Pre-ruled: `tests/unit/orchestrator/test_crest_cache.py` ~127 `"crest.impl": 1` → 2, and any argv-template assertion in `tests/unit/conformers/test_crest_wiring.py`.
  - The value **8.7 is TJ's** (Q-I8 A, 12-06 ~03:25Z): the largest measured GFN-FF→UMA re-ranking, 6.72 (resolve M-7, Ru TS_cis), + 2.
- **R16 energies.**
  - `CrestOutput.energies_hartree` (`crest_sampler.py` ~131) is parsed today and dropped: `ts_sampler.py` ~679 passes `None`.
  - Carry each CREST sample's energy relative to the block's lowest, in kcal/mol (`HARTREE_KCAL_MOL`), as `sampling_energy_rel_kcal_mol` on the sample, `SampleKeys` and the member audit. It is omitted for non-CREST samplers.
  - **It is never weighted, never windowed by eta and never thermo-used** (ADR-0087's other clauses stand). The pre-optimisation-window ADR (registered PROPOSED at compile; approval row at this slice's PASS) amends only ADR-0087's "never reported".
- **R17 coverage (Q-I5 A).** Per TS node and level, on the ensemble record; additive and omitted at defaults:
  - `crest_conformers`, eta-distinct starts, `starts_searched`, `max_research_reached` (T6: `max_research` stays 10);
  - exclusions by reason (`frozen_drift`, `identity_changed:*`, `clash`);
  - `members_kept`, `members_in_window`, `lowest_is_seed_bool`;
  - the automorphism count and the dedup basis on the graph actually used (RT-16).

  Minima: the openconf pool size and `pre_dedup_survivors`, which exist today, and `lowest_is_seed_bool`.
- **R18 window records.** On the ensemble record per node and level, and in the summary: `pre_opt_window_kcal_mol` (= the option, 8.7), `pre_opt_window_basis_kcal_mol` (6.72), `pre_opt_window_margin_kcal_mol` (2.0), `sampling_level` (`gfnff`), `gated_level` (the plan's).
  - The basis and margin come from two further optional `TSEnsembleOptions` fields recorded but **not keyed** (they change no computation). Say so in the docstring.
- **Page (RunData / case page).**
  - Per TS node: coverage, window records, each start's drift and sampling energy, and the exclusions by reason.
  - **Flags (RT-10):**
    - a gated row whose ensemble kept ≤ 1 member;
    - a gated row that lost more than half its searched members to identity;
    - a gated row whose ensemble value moved by more than its margin vs the shipped value;
    - a node that hit `max_research`.
  - Files: `review/{run_data,bundle,export}.py`, `review/schema/run_data.v1.schema.json`, `review/assets/eta-view.js`.
- **R19 plans.** One file per case, `plans/uma.ens.plan.yaml`. It is a copy of the case's **tutorial** plan (CPA and Ru: `uma.plan.yaml`; NHC: slice 02's `uma.gate.plan.yaml` with its `allowed_h_moves`). Header comment: provenance, TJ Q-I2 A, Q-I8 A, and the lead's 12-06 rulings.
  - `ensemble_options`:
    - `sampler: crest`, `crest_method: gfnff`;
    - `crest_energy_window_kcal_mol: 8.7`, basis 6.72, margin 2.0;
    - `frozen_drift_max_angstrom: 0.5`;
    - `max_research: 10`, `seeds_only_bool: false`;
    - `energy_window_kcal_mol` 3.0, `rmsd_dedup_angstrom` 0.125, `pre_dedup_rmsd_angstrom` 0.125 (defaults; unchanged).
  - TS templates declare `breaking_bonds` equal to case.yaml (CPA `[[0, 1]]`; `plan_bonds_differ` must be clean).
  - Species:

    | Case | Minima | Why |
    |---|---|---|
    | Ru | int4atrans openconf (`seeds_only_bool: false`) | resolve M-2: 8 sampled, all identity-exact |
    | CPA | A-1, B-1 **seeds-only** | M-2: openconf overlapped the two fragments, every member `heavy_bonds_differ`; RT-04 plan-time rule |
    | NHC | M4, R2 openconf | M-2: 24 and 12, all exact |

  - Pin each plan in `PLAN_SHA256_V0104` (3 new entries).
  - Frozen sets are eta's own (`BoundTSTemplate.frozen_indices`, F-1): Ru `[0, 1, 2, 94, 95]`; NHC `[2, 3, 5, 69, 70, 71, 73, 85, 86]`; CPA `[0, 1, 2, 5, 7, 10, 11, 13, 14, 31]`. Assert them in a plan-binding test.
- **R20 mirrored rows.** case.yaml gains plan `uma-ens` (engine `uma`, role `ensemble`) and the rows:

  | Case | Gated | Reported |
  |---|---|---|
  | Ru | K1e, K2e, K5e | K3e, K4e, K6e |
  | CPA | K1e, K2e | |
  | NHC | K1e | |

  - Each copies its row's literature id, selector, gate kind and window **exactly**.
  - `casestudy/check.py` gains `mirrored_gate_differs:<row>`: an ensemble row's gate must equal the row it mirrors. The mirror relation is the id with an `e` suffix.
  - `tests/e2e/test_case_studies.py` gains an ensemble parametrization (`-m e2e`). It runs `uma-ens` and asserts every ensemble row **has a value**; `missing` is red.
  - `tests/e2e/acceptance_record_case.py` gains an ensemble block that records each ensemble row's verdict and never fails on `fail` (Q-I6 A). The tutorial assertion stays on tutorial rows only.
- **R20a: the acceptance recorder reads the plans actually run, in the per-case layout** (amended by the lead's ruling, 12-07 ~03:15Z).
  - **Why.** Slice 03 found three limits in `tests/e2e/acceptance_record_case.py` at `45625b1` (fail-closed, so nothing wrong was written). CPA's and NHC's identity records could not be written; Ru's was.
    1. It keys run dirs `<case>.<plan.engine>` (`build_record` ~268, ~274), but NHC's tutorial dir is `nhc-michael-wang2020.uma-gate`.
    2. It requires a dir for every plan outside `unrun_plan_ids` (~136-138, ~273), so the un-run GFN2 harness plans of CPA and NHC block it.
    3. It reads one bundle at `<root>/review/` (`REVIEW`, `bundle_block` ~223), while slice 03 (and slice 06) make one bundle per case.

    The ensemble plan hits the same limits: `uma-ens` is role `ensemble`, which is in `unrun_plan_ids`; its engine `uma` is the tutorial's, so engine keying collides; and its dir is `<case>.uma-ens/`.
  - **Do (resolve's design; the smallest change that keeps every committed record re-derivable):**
    - **Dir key = `<case>.<plan.id>`.** Every plan shipped before v0.10.4 has `id == engine` (`uma`, `gfn2`), so the v0.10.1–v0.10.3 layouts read unchanged.
    - **`--plans <id>[,<id>…]`** (optional). Without it the plan set is today's (every plan outside `unrun_plan_ids`), and the record is unchanged. With it the record covers exactly those plan ids, in that order with the tutorial first:
      - an unknown id, a missing dir, or a non-ensemble plan sharing another selected plan's engine is a `RecordError`;
      - a harness plan selected without the tutorial is a `RecordError` (its comparison reads the tutorial's summary);
      - `superseded` and `gate_rerun` plans may not be selected (they are evidence, not acceptance);
      - the record lists the case's other plans as `plans_not_run` (key present only when `--plans` is given, so older records stay byte-equal).
    - **Ensemble plans** are recorded only when selected, in their own block `ensemble: {<plan id>: …}`, not in `engines`. Every row verdict is recorded; `fail` does not raise (Q-I6 A); `missing` raises. They are left out of the "rows differ from the tutorial's" and "no row passed" checks, which apply only when the tutorial is selected. An ensemble-only selection (slice 06) is allowed.
    - **`--bundle-plan <id>`** (optional). The bundle is read from `<root>/<case>.<id>/review/`, and its case section is compared with that plan's rows. Without it, the bundle is read from `<root>/review/` against the tutorial's rows, as today.
  - **Tests (`tests/unit/test_acceptance_record_case.py`), each failing under the named mutation (the auditor runs them in a worktree):**
    1. A tree with a tutorial dir and no harness dir records with `--plans <tutorial>`; it lists the harness plan in `plans_not_run`. *Mutation:* ignore `--plans` → refused for the missing harness dir.
    2. An NHC-shaped tree (tutorial id `uma-gate`, engine `uma`) records from `<case>.uma-gate/`. *Mutation:* key by engine → refused.
    3. A per-case bundle at `<case>.<id>/review/` verifies with `--bundle-plan`. *Mutation:* read `<root>/review/` → refused.
    4. An ensemble-only selection records a `fail` row without raising and refuses a `missing` row. *Mutation:* treat `fail` as a refusal → test fails.
    5. A selected unknown plan, a selected harness without its tutorial, and a selected `superseded` plan are each refused, with nothing written.
    6. The existing tests pass unchanged (the default path, the v0.10.1 tree); state this in the proof.
- **R20b: a failed TS's last frame reaches the export and the page** (lead ruling, 12-07 ~03:20Z; slice 03's deviation in the mission NOTES).
  - **Cause, read at `7cd34ec`.** `export_scheduler_run` (`review/export.py` ~1508) builds each node and level's `RecordRun` in `_shared_run` (~1108). It takes `ensemble` only from the chosen template's unit (~1135-1136, ~1181: `ensemble=None if chosen is None else chosen.ensemble`). When every template fails (both Ru GFN2 TSs in slice 03), `chosen` is `None`, so `_last_frame` (~716) gets no ensemble and `last_frame_identity` (run_data.py ~763) is omitted. The scheduler's run record keeps it on the failed units' `ensemble` (`ts_units[*].ensemble.last_frame_identity`).
  - **Do.**
    - When no template was chosen, the export takes `last_frame_identity` from the failed unit of the **first-ranked attempt** (`_shared_run`'s `first`). Only that field is taken; the rest of the `RecordRun` keeps `ensemble=None` as today.
    - When a template was chosen, nothing changes.
    - The field stays omitted when absent. Every shipped record predates it, so the v0.10.1–v0.10.3 bundles and run data re-export byte-equal (74/27/82/24 and the snapshots unchanged).
    - The page (`review/assets/eta-view.js`) shows it in the identity panel for a failed TS: reason and `h_moved` as `[H, reference parent, found parent]` labels, under "Last frame (failed search)". `run_data.py` and the schema already carry the field (schema ~147), so no schema change is expected. If one is needed, regenerate and state it in the proof.
  - **Tests (`tests/unit/review/`):**
    1. A scheduler run whose every template failed with a `last_frame_identity` on its first-ranked unit exports it on that node and level. *Mutation:* keep `ensemble=None`'s path (drop the fallback) → the test fails.
    2. The same run with no `last_frame_identity` exports a candidate without the key, byte-equal to today's output.
    3. A run with a chosen template is unchanged.
- **R21 pre-ruled pin moves (this slice only):**
  - `CASE_DUMP_SHA256` for Ru (`f89bbfd1…`), CPA (`b7fc5c11…`) and NHC (slice 02's value). Old values go in the docstring.
  - `tests/unit/casestudy/test_node_energy_compare.py`'s CPA re-derive (~90-107) compares the shipped rows only: filter the case to plans with role `tutorial`/`harness`.
  - The `test_cpa_case.py`, `test_nhc_case.py`, `test_ru_case.py` and `test_*_tutorial.py` assertions on plan and row lists.
  - `test_crest_cache.py`'s `crest.impl`.
  - The two `eta-view.js` sha256 pins, added in slice 01 after compile (lead ruling A): `ETA_VIEW_JS_SHA256` in `tests/unit/review/test_case_section.py` (~48) and in `tests/unit/review/test_views_v090.py` (~267-274). Each moves **once**, at the end of the slice, covering R20b's last-frame panel and the coverage, window and flag panels together. Old and new values go in the docstrings and the proof.
  - Nothing else: 74/27/82/24 re-dump byte-equal, and every older `PLAN_SHA256*` entry is unchanged.
- **R22 docs.**
  - Each tutorial (`docs/tutorials/{cpa-aza-cope,nhc-michael-wang2020,ru-metathesis-martinez2022}.md`) gains an "Ensemble (v0.10.4)" section:
    - sampler, frozen set, window (8.7 = 6.72 + 2, TJ's), drift ceiling, `max_research`;
    - CPA minima seeds-only and why;
    - a side-by-side table (shipped, v0.10.4 re-run, ensemble), with blanks for slice 06;
    - RT-12's sentence for NHC: the ensemble probes rotors outside the frozen core, not the proton site.
  - SOURCES gain the same, plus the openconf-TS-sampler finding (F-3) and the M-2 CPA finding.
  - Re-cite the README's existing verified entries: CREST (`10.1063/5.0197592`), GFN-FF (`10.1002/anie.202004239`), openconf, Grimme 2012 for every ΔG. **No new paper.**
- **Ledger.** Node `eta_rxncat_selectivity` (others: conformers, crest_sampler, core, casestudy, review, reporting). `architecture.yml` is not in touches.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative. SR-2: no engine; CPU suites through the line.

## 1. The Confidence Mandate

**Score: 9/10.** Every value is either measured by resolve (drift, M-1/M-6; windows, M-7; species samplers, M-2/M-3) or TJ's (8.7), and every field follows the default-drop pattern. All pin moves are named.

Residual: the size of the slice (src + three cases). The task list orders it so the src half is green before any case data lands.

## Mini-requirements

1. **`frozen_drift`.** Refuses above the ceiling, is checked before the bond check, records every drift, and is off by default (tested with the NHC 17 and the 0.595 passer from resolve's block geometry, or a synthetic equivalent).
2. **`crest_energy_window_kcal_mol`.** Adds `-ewin` and keys `crest.ewin_kcal_mol` only when set. `CREST_IMPL` is 2, and the pre-ruled cache test moves.
3. CREST samples carry `sampling_energy_rel_kcal_mol`. Nothing weights or windows it (a test that the Boltzmann sum is unchanged with and without it).
4. Coverage and window records are written, omitted at defaults, and shown on the page with the four flags.
5. **Three ensemble plans,** pinned. Their bindings give the F-1 frozen sets, and `case check` is clean, including `mirrored_gate_differs`.
6. **Ensemble rows.** Mirrored exactly. The ensemble E2E parametrization exists, and acceptance records ensemble verdicts without failing on `fail`.
6a. **The acceptance recorder (R20a)** keys dirs by plan id, records the selected plans (`--plans`), reads a per-case bundle (`--bundle-plan`), and keeps every older record re-derivable unchanged; tests 1–6 green.
6b. **A failed TS's last frame (R20b)** is exported from the first-ranked failed unit and shown in the identity panel; omitted when absent; tests 1–3 green.
7. **Pin moves.** Exactly the pre-ruled ones, old and new values in the proof.
8. Tutorials and SOURCES carry the sections. CHANGELOG `### Added`.

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`. Run the pins at the base, green.
- [x] src: options and their validation; `frozen_drift`; `-ewin` + key + `CREST_IMPL`; energies; coverage/window records; page; their unit tests. Full suite green **before** any case data.
- [x] Data: three plans + pins; case.yaml plans and rows; `mirrored_gate_differs`; the E2E parametrization and the acceptance block; R20a (recorder plan selection, plan-id keys, per-case bundle) with its tests; R20b (the failed TS's last frame in the export and on the page) with its tests; the pre-ruled pin moves.
- [x] Tutorials, SOURCES, CHANGELOG; scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change 8.7, 0.50, 3.0, 0.125, `max_research` 10, ADR-0094's threshold or `perceive_bonds`.
- **DO NOT** weight, window (in eta) or thermo-use a CREST or openconf energy. **DO NOT** add an xtb call to the run (T7).
- **DO NOT** add H to a frozen set. **DO NOT** edit a shipped plan. **DO NOT** move a pin that is not pre-ruled.
- **DO NOT** add an openconf TS ensemble plan (F-3). **DO NOT** run an engine.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [x] Pins at the base. The pre-ruled moves with old and new values; all else unchanged.
- [x] Unit tests for R14–R18, including the Boltzmann-unchanged test and the default-off byte tests.
- [x] Plan-binding tests (frozen sets, `breaking_bonds`, options); `case check` exits 0 on all three cases; `mirrored_gate_differs` refuses a changed gate.
- [x] Mutations (auditor, worktree): drift check after the bond check → the reason test fails; `-ewin` unkeyed → the key test fails; an energy fed to the Boltzmann sum → the test fails; the mirror check removed → its test fails; R20a's four mutations (ignore `--plans`, key by engine, root `review/`, `fail` refused) → each test fails; R20b's fallback dropped → its test 1 fails.
- [x] ruff check, the ruff format oracle, mypy, full pytest and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R14–R22, T3, T6, T7, the frozen-set table, the resolve measurements); ADR-0044, ADR-0087, ADR-0094.
- `core/selectivity_models.py`, `conformers/{crest_sampler,ts_sampler}.py`, `orchestrator/{ts_ensemble,species,reporting}.py`, `review/*`, `casestudy/{models,check}.py`, the three case directories.

## Intent visual

N/A (non-visual slice; the page additions are tables and flags).

## Status

- compiled

## Dependencies

- OPR.0.10.4.4 (the dedup fallback and chunked RMSD must exist before an NHC/CPA ensemble plan can run).
