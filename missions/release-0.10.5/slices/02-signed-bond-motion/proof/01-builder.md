---
slice: OPR.0.10.5.2
candidate_sha: 3a4911e543291c2e74891922c11afb0fa86c4418
artifact_type: guard
verdict: CLEAR
money_evidence: "suites: extras 5787p/1s exit 0, no-extras 5773p + 11 setup-only
  failures re-run green (105p); 102 shipped ts_opt keys byte-equal Start vs end;
  prfo.py sha unchanged; 6/7 mutations caught (M2c equivalent); noise 10x=0.0159
  <= 0.02"
---

# Builder evidence: OPR.0.10.5.2 G-E, the signed bond-motion TS check, in its own opt-in module

Start `ddb7628` (slice 01's audit close-out). This is builder evidence, not a QA verdict. It carries TJ Q-K1 "A as drafted (Rec)" (12-10 ~04:20–04:40Z) and the S_N2 page "1A 2A 3A 4A" (12-10 ~03:50Z). ADR-0103 is PROPOSED; no lore was edited or approved. Two seats built this slice: the first measured the noise band and wrote most of the src, then checkpointed at its context cap (mission `NOTES.md`, CHECKPOINT line). The successor wrote the tests, the key proof, the mutations and the close-out. Scratch: `<scratch>/x0105-02/` (scripts, logs, store copy, worktree at `ddb7628`). Nothing in it is committed except the four test-data files below. The only engine runs were the two GFN2 noise Hessians.

## Proof contract

### 1. `sha256(prfo.py)` and the shipped stage keys

- `sha256(src/eta_rxncat/optimize/prfo.py)` = `897c4e19cb4e738aa4ac9093065bf9418cf7f105bfff4c61539da9bdf5fd9d60` at Start (recorded in the `executing` event) and at the end. `git diff --exit-code ddb7628 -- src/eta_rxncat/optimize/prfo.py`: exit 0. `prfo_single_negative.py` and `tests/unit/orchestrator/test_stage_keys_v060.py`: `git diff --exit-code ddb7628 --`: exit 0 (both unedited).
- Shipped plans' keys. Script `<scratch>/x0105-02/keys/keys.py` (sha256 `a3587fda…`), with `ETA_RXNCAT_SI_DIR` set, run with the main `.venv` python at `PYTHONPATH=<worktree ddb7628>/src` (Start) and at `PYTHONPATH=<main>/src` (end); each run prints its import path. It loads and binds all 10 `tests/e2e/data/cases/*/plans/*.plan.yaml` and builds the scheduler's own recipe for every TS template at every level (`_Scheduler.template_recipe` at the end; Start's inline `with_min_overlap(with_forming_window(ts_recipe))`). For each, it takes the `ts_opt` stage key of the seed, of the ensemble re-search (the plan's `research_initial_mode` applied) and of refine's `_MethodOptimizer` wrapper. The engine is a fixed stub with the level's stage as given; that stub is identical in both trees.
  - Start: exit 0, "plans 10 template-levels 34 keys 102". End: exit 0, same counts.
  - `diff` of the two outputs without the import path: exit 0. Key diffs `[]`; plan-dump sha diffs `[]`; every end recipe's optimizer is `PRFOOptimizer` (no shipped template opts in). `start.json` sha256 `aaff1f37…`, `end.json` `89455e16…`.
  - Instrument check: CPA's `uma.ens.plan.yaml` re-search key differs from its seed key (ADR-0101's switch) in both trees, so the probe sees a key change when one exists.
- Unit side (T6): `with_bond_motion(recipe, breaking, None) is recipe`, so a template that does not opt in keeps its recipe object; `test_stage_keys_v060` green and unedited.

### 2. The noise re-measure (mission R-4)

- Saddle: NHC TS5RR at GFN2. CPA TS-1-major has no GFN2 saddle in any store: its GFN2 plan run failed `no_reaction_mode`, its UMA-plan GFN2 rows are single points, and the Ru GFN2 TSs failed. NHC TS5RR is the SPEC's named fallback. It declares one forming bond (C3–C71, 0-based, 2.370 Å) and no breaking bond, so the measured |Δ| covers one declared bond and the 109 undeclared perceived bonds; the undeclared ones include bonds that extend along the mode.
- Store: a copy of the NHC GFN2-plan store (v0.10.2 run) at `<scratch>/x0105-02/noise/store/nhc-gfn2.sqlite`. `ts_opt` key `7dfbc0bd3a48854d8215f9639c111b810f4f6894794fde7276458b2ee51a46de`, `frequency` key `aae793d289f0c80d6d4f0885a1b13ec65e514f2d56d54b18558ef6fc864b489d`; frequency-row geometry vs the TS max |Δ| 5.0e-6 Å; 104 atoms.
- Line: `python3 <rig spec>/bin/hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb 4096 -- bash <scratch>/x0105-02/noise/run_noise.sh` (sha256 `accdfece…`). Host check first, blocking (exit 3 refuses), then `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0`, `PYTHONPATH=<worktree ddb7628>/src`, `noise.py` (sha256 `d6cb7f18…`).
  - First submit: exit 1 on a script bug in the summary dump. Per the first seat's CHECKPOINT note, this came before any engine call.
  - Second submit: wall 2:11, peak RSS 119,844 kB, host check ok (MemAvailable 14,755 MiB). Exit 1: the summary JSON dump failed on a numpy bool after both Hessians were saved. The analysis was done offline from the saved `.npy` files (`analyze.py`, sha256 `e3189f0d…`), with no third engine run (SR-8).
- Hessians (GFN2 FD, xtb 6.8.0): 0.005 Bohr sha256 `c6b48c0755e999c5921c14750ba2056a9ad4cce6ca5219062d354af1387f03bc` (byte-equal to the stored frequency row, which was computed at 0.005); 0.010 Bohr sha256 `1032df4e25b4a6165fa1fa19c66c397e4ae95a598e8f517de71c097e9b7efcdf`. Imaginary −109.03 / −109.59 cm⁻¹.
- Per-bond score (G-E's unit, s·Δr/√2 on A2's unit Cartesian mode):

| Bond | Declared | Score @0.005 | Score @0.010 | \|Δ score\| |
|---|---|---|---|---|
| 3–71 | forming | 0.64384 | 0.64543 | 0.00159 |
| 0–2 (largest undeclared) | no | | | 0.00052 |
| 68–69 | no | | | 0.00022 |
| 68–70 | no | | | 0.00021 |

- Band rule: band ≥ 10 × the largest |Δ score| = 10 × 0.00159 = **0.0159 ≤ 0.02. Holds.** 0.02 stands; it was not lowered (`BOND_MOTION_NOISE_BAND = 0.02`, `core/ts_models.py`; `test_the_noise_band_is_tjs_mark`).

### 3. T1–T9

All of these pass in both forks (§6).

| Test | File::name | Result |
|---|---|---|
| T1 UMA real saddle | `tests/unit/thermo/test_bond_motion.py::test_t1_t2_the_real_sn2_saddle_passes_at_tjs_marks[uma]` | passes at 0.85/0.70/0.02: signed 0.9292 (PM-C1 0.929), per-bond 0.8047/0.8047 (0.805), both `ok`, reasons `[]` |
| T2 GFN2 real saddle | `…[gfn2]` | signed 0.9047 (0.905), per-bond 0.7835/0.7835 (0.784), both `ok` |
| T3 heterolysis | `test_t3_heterolysis_the_forming_bond_does_not_move` | forming score 0 → `undetermined`; `bond_motion_undetermined` |
| T4 wrong direction | `test_t4_the_breaking_bond_shortens` | breaking `wrong_direction`; `bond_wrong_direction` |
| T5 three-centre RE | `test_t5_three_centre_reductive_elimination_is_recorded` | forming-only and signed values recorded; no gate asserted |
| T6 CPA unchanged | §1 (102 keys); `tests/unit/orchestrator/test_bond_motion_wiring.py::test_t6_*` (2); `test_stage_keys_v060` unedited | green |
| T7 GFN2 core | `test_bond_motion_wiring.py::test_t7_the_gfn2_core_reads_the_signed_overlap_and_g_e_reasons` | opted in: `forming_overlap` True on the signed 0.905 (forming-only 0.784 fails 0.85), `bond_motion` gate True; at score 0.79 `bond_motion` False |
| T8 precedence | `tests/unit/optimize/test_prfo_bond_motion.py::test_t8_*` (3), `test_bond_motion_wiring.py::test_t8_*` | seed: the signed pick (mode 1) where the base picks mode 0; one negative under `single_negative`: rule `single_negative`; two negatives: falls back to `signed_bond_motion` (mode 1), not ADR-0101's forming pick (mode 0); the ensemble recipe keeps G-E with ADR-0101 first |
| T9 bind | `test_bond_motion_wiring.py::test_t9_*` (4 tests, 11 cases) | `bond_motion_without_breaking_bonds:T:a` (2 cases), `bond_motion_partial_opt_in:T:a` (2 cases); full opt-in binds; CPA's shape (breaking only) and nothing bind; score outside (0, 1] or non-finite refused |

T1/T2 data: `tests/data/bond_motion_sn2/{uma,gfn2}/ts_forming_only.{xyz,hessian.npy}`, copied from `<home>/.cache/eta-rxncat-tmp/r0105/pmc1/`; sha256 equal to the SPEC's (`85c83d2b…`, `ca7555ba…`, `c59522a4…`, `8247a5dd…`); provenance and citations in `tests/data/bond_motion_sn2/SOURCES.md`. Licence: eta-rxncat's own computed outputs, so no third-party code or data was read (SR-7).

Also in the new files: the sign fix reads the whole declared set (`test_the_sign_fix_reads_the_whole_declared_set`, red team M-7 iii); scores are invariant to the mode's arbitrary sign (3 cases); a symmetric stretch is `undetermined` as a whole; an opted-out validation is byte-unchanged and the forming-only 0.80 alone fails 0.85; input errors; the signed-vector signs; full search convergence with the base identity; and `stage_key_options` for both forms. New tests: 44 (thermo 15, optimize 10, orchestrator wiring 19).

### 4. Mutations

Script `<scratch>/x0105-02/mut/mutate.py`. Each mutation was applied alone; the three new test files ran; the file was restored and its sha256 checked (all three src files `sha256sum -c`: OK).

| Mutation | File | pytest exit | Caught by |
|---|---|---|---|
| M1 drop the sign fix | `thermo/ts.py` | 1 (9 failed) | `test_the_scores_do_not_depend_on_the_modes_arbitrary_sign`, T1/T2, T4, … |
| M2a breaking takes the forming sign (A2) | `thermo/ts.py` | 1 (8 failed) | T1/T2, T4, the whole-set sign test |
| M2b breaking takes the forming sign (P-RFO vector) | `prfo_bond_motion.py` | 1 (4 failed) | T8 seed/fallback, the signed-vector test |
| M2c forming and breaking signs both swapped | `thermo/ts.py` | 0 | **equivalent mutant**: every score negates, the whole-set sign fix flips them back, and \|⟨v,d⟩\| is sign-blind; no test can tell |
| M3 drop the band | `thermo/ts.py` | 1 (4 failed) | T3 (`undetermined` asserted, not `ok`), the symmetric-stretch test |
| M4 key the value instead of the switch | `orchestrator/ts.py` | 1 (1 failed) | `test_t6_the_switch_is_keyed_and_the_value_is_not` |
| M5 drop the switch from the key | `prfo_bond_motion.py` | 1 (2 failed) | T6 key test, `test_stage_key_options_name_the_switch_and_never_a_value` |

The SPEC's "swap forming/breaking signs" is caught in its live form (M2a, M2b). 6/7 caught; the one survivor is equivalent.

### 5. Record fields and pins

- New fields, each omitted at its default (so every shipped record keeps its bytes):
  - `TSTemplateBinding.min_bond_motion_score`
  - `TSUnitRecord.min_bond_motion_score`
  - `TSValidation.bond_motion` (`BondMotionCheck` with `BondMotion` rows)
  - `TSEnsembleMember.bond_motion`
  - `InitialModePick.signed_overlap_{followed,best,best_index}`, plus rule value `signed_bond_motion`
  - RunData `TSIdentity.bond_motion` and `RecordRun.bond_motion_by_template`
  - `ts_review` rows in `tests/e2e/five_tier.py` include `bond_motion` when set
- Schema `run_data.v1.schema.json` regenerated (additive), with one `CHANGES` line.
- Pins, counted at Start by the first seat (test functions): `test_dump_stability` 8, `test_case_dump_pins` 3, `test_plan_compat_v090` 9, `test_no_embedding_plan` 11, `test_stage_keys_v060` 1. None was edited (`git diff --name-only ddb7628 -- tests/` lists no pin file), and all pass in both full suites.
- Amended tests (vocabulary and stubs, no pin):
  - `test_ts_models.py::test_validation_reason_vocabulary`: the three G-E reasons are in the vocabulary, and each one without measures is rejected.
  - `test_run_data.py`: the `_hartree_per_bohr2` suffix and ten unitless G-E names.
  - `test_run_plan.py` `CLOSED_CODES`: the two new codes.
  - `test_scheduler_wiring.py` `validation()` and `test_refine_scheduler.py` stubs: `bond_motion=None` and `template_recipe`.
  - A real `TSValidation` always carries these attributes; the `SimpleNamespace` stand-ins did not.

### 6. Gates

- `uv run --no-sync ruff check .`: exit 0 ("All checks passed!").
- `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0 (1590 files already formatted).
- `uv run --no-sync mypy`: exit 0 (no issues in 116 source files). The three new test files also pass `mypy` on their own (exit 0).
- Full suite through the line: `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-02-suite --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/x0105-02/suite.sh`. The host check ran first and blocking (ok, MemAvailable 14,723 MiB, cooperating pids excluded); the slot waited ~25 min on another rig's lock first. New files were staged before the run.
  - Extras fork (main `.venv`): `uv run --no-sync pytest -q -p no:cacheprovider -rs`: exit 0, 5787 passed, 1 skipped (`test_cli.py:229`, torch installed; long-standing), 271 deselected; wall 19:15; peak RSS 2,766,292 kB.
  - No-extras fork (CI's `uv sync --locked` fork; scratch venv from `uv export --frozen --no-emit-project`, numpy 2.5.5, `PYTHONPATH=<main>/src`): exit 1, 5773 passed, 11 failed, 4 skipped (fairchem not installed); wall 16:37; peak RSS 2,078,172 kB. All 11 failures were my setup, not the product: the project was not installed in the scratch venv, so there was no `eta-rxncat` console script and `python -I` subprocesses could not import `eta_rxncat`. After `uv pip install --no-deps -e .` into that venv, the three files holding them (`tests/unit/cli/test_cli.py`, `tests/unit/cli/test_review_bundle_cli.py`, `tests/unit/conformers/test_crest_sampler.py`) ran: exit 0, 105 passed. Every G-E test passed in the no-extras fork's full run.
- `python3 tools/publish_scrub.py`: exit 0 (5031 tracked files, 0 violations); rerun after this proof is written, before the commit.

## Deviations for the auditor

1. `tests/e2e/five_tier.py` is outside `hacf_touches`. The SPEC's Records paragraph puts G-E fields on `ts_review` rows "only for an opted-in template", and that writer lives in this file. The change is one `include` key; shipped rows are unchanged (the field is omitted at `None`).
2. Builder changes to code inside touches that the SPEC does not name line by line:
   - `orchestrator/ts.py` `overlap_record` keeps `bond_motion` even when a G-E template sets the overlap threshold to exactly the 0.50 default (before this, the record would have dropped it).
   - `orchestrator/ts_ensemble.py`: the re-search recipe choice moved into `_research_recipe` (same rule) so T8's ensemble side is testable.
   - `_Scheduler.template_recipe` now composes window, threshold and G-E in one place.
3. New dependency edge: `thermo/ts.py` imports `prfo_basis_mode` from `optimize/prfo_bond_motion.py` (thermo → optimize, for the P-RFO-basis record values). There is no cycle (optimize and engines never import thermo). The ledger's `depends_on` for `eta_rxncat_thermo` lists core only and is not hand-edited; the updater marked both nodes dirty.
4. The noise saddle declares no breaking bond (see §2).
5. `ts_fallback`'s grafted templates carry no breaking bonds, so G-E does not apply on that path (it is not in touches). This is for slice 03 or the lead.
