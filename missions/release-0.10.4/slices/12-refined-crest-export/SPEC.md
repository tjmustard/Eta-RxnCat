---
id: OPR.0.10.4.12
slice: 12-refined-crest-export
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-08 against scaffold (hyper_scope slice create)"
created: "2026-12-08"
intent: "Let the review export accept a refined (single-point) CREST ensemble that carries sampler_used crest without its own CREST block, only at a plan refine level and otherwise fail-closed, with no record change; prove it on a scheduler-built toy run that fails before the fix and on a copy of Ru's kept slice 06 record; make the ensemble E2E report a failing block before it reads the comparison; and make slice 09's join test reach site 2."
depends_on: [OPR.0.10.4.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_review
parent: null
hacf_touches: [src/eta_rxncat/review/export.py, "tests/unit/orchestrator/**", tests/unit/test_tutorial_runner.py, tests/e2e/test_case_studies.py, tests/e2e/tutorial_runner.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: A refined CREST ensemble exports without a CREST block; the ensemble E2E reports its failing block; slice 09's join test reaches site 2

`depends_on`: [OPR.0.10.4.9]. Node: `eta_rxncat_review`. CPU only, with no engine. Slice 06 depends on this slice.

Resolve compiled this in replan on 12-08 (the lead's ruling, 12-08 11:48Z). Slice 06 stopped after its Ru job: the run finished, but its `--out` export failed. Slices 05 and 09 are audited, which is terminal, so this is its own slice.

## Intent

`eta-rxncat run --out` must export a plan whose CREST ensemble level is followed by a single-point refine level. That is the shape of all three v0.10.4 ensemble plans. The run record stays exactly as the scheduler writes it, because the record is truthful. The ensemble E2E must show the failing block's own error text. Slice 09's leftover test must reach site 2.

## Context the builder needs (re-derived by resolve at `3499742`, plus the builder's evidence)

- **The failure.**
  - Job `v0104-s06-ru-ens` (plan `uma-ens`) ran 7,799 s and wrote `run-ens/scheduler_run.json` with all 4 TS units (sha256 `c2b62e83…`; store `ens.sqlite` sha256 `e27c70a8…`). Both are kept in the builder's scratch, `<home>/.cache/eta-rxncat-tmp/s06/ru-after-copy/`. Read them only; work on a copy.
  - The export then raised a pydantic `ValidationError` for `CrestSampling`: 10 fields were `None`. It was raised at `review/export.py` ~781 `_crest_sampling`, called from `candidate()` ~713, `_resolve` ~987 and `export_scheduler_run` ~1711.
  - `ValidationError` is a `ValueError`, so `cli._run` printed only `error: ValidationError` and exited 1.
- **Root cause (resolve, from the code).**
  - The refine level builds its ensemble in `orchestrator/refine.py` `_summed` (~404). `_failed_ensemble` (~477) builds it the same way.
  - Both copy `_sampler_record(source)` (~455), which carries `sampler_used` and the other "how the samples were made" fields of the opt-level ensemble. It does **not** carry the `crest_*` block. That block is written only in `ts_ensemble.py` ~905-967, for the level whose ensemble ran CREST.
  - So the GFN2 single-point ensembles say `sampler_used: crest` with no block.
  - `_crest_sampling` (`export.py` ~777) validates a full `CrestSampling` for every ensemble whose `sampler_used` is `crest`. It therefore raises on these ensembles.
  - Resolve's dump of the kept record: UMA TS_cis and TS_trans carry the block (`crest_version 3.0.2`, `crest_block_key`, walls 622 s and 1,030 s). The two `gfn2_alpb_toluene` units carry `sampler_used: crest`, no `crest_*` key, members `seed` and `crest:35`/`seed`.
- **Which side is wrong: the export.**
  - The record is truthful. The refined ensemble's samples were made by CREST, at the opt level, so `sampler_used: crest` is right.
  - The refine level ran no CREST. Copying the block onto it would record a second CREST wall, cache hit and block key for a search that ran once.
  - The export's assumption ("a `crest` ensemble always carries its block") was never true of a refined ensemble.
  - So `scheduler_run.json`, `TSEnsemble` and `refine.py` do not change, and neither does any record, schema or pin.
- **Which slice introduced it.** Neither 05 nor 09 wrote the faulty code:
  - The assumption dates from v0.10.0 (`6688523`, "wire sampler crest into the TS ensemble", which added `_crest_sampling`).
  - `_sampler_record` is older (`b56e386`) and was last touched by slices 04 (`6415d64`) and 09 (`d9ef8d5`) for `dedup_atoms`/`sampler_dedup`, not for CREST.
  - It was **latent until v0.10.4 slice 05** (`eca6b7b`): the three `uma.ens.plan.yaml` files are the first CREST plans with a `refine_levels` entry. The v0.10.0 CREST plans had none: `e2e9/t5.crest.uma.plan.yaml` has `refine_levels: []`, and `openconf_cu/cu_ts.crest.uma.plan.yaml` has no refine level.
- **Why no test caught it.**
  - The one test that exports a CREST run (`tests/unit/orchestrator/test_crest_ensemble.py` `test_the_records_the_bundle_and_the_summary_carry_crest`) uses `crest_plan()`, a one-level toy plan. No unit test ran CREST with a refine level.
  - Slice 05's plan tests load and pin the plans but never run and export them. Slice 06's E2E is the first run.
- **Nothing else fails behind it (resolve's probe).** The probe ran on a copy of Ru's kept record and store, CPU, no engine: `<scratch>/s12-resolve/probe_export.py`. Only `_crest_sampling` was patched to return `None` for a crest-labelled ensemble without a block.
  - `export_scheduler_run` succeeded (8.28 MB `run_data.json`), and so did `write_review_bundle`.
  - `eta-rxncat summary` exited 0. `eta-rxncat case compare` ran to its verdicts (exit 1, which the E2E records as a verdict).
  - Every Ru ensemble row (K1e–K6e) has a value. Resolve read only which rows are `missing`, not their values: slice 06 reads those in its own order.
- **NHC and CPA (offline, plans only).** Both `uma.ens.plan.yaml` files have the same shape as Ru's: CREST at `uma` (`opt_level_ids: [uma]`), then `refine_levels: [{level_id: gfn2_alpb_toluene, kind: single_point}]`. So every TS unit at their gate level reaches the same `_summed` path and the same raise. The failure is deterministic; it does not depend on the data.
- **The E2E defect.** In `tests/e2e/test_case_studies.py` `test_the_case_ensemble_plan` (~117), the test reads `comparison/case_comparison.json` before it looks at the blocks.
  - `tutorial_runner.run_blocks` stops at the first failing block. So a failed `run` or `summary` block leaves no comparison, and the test dies on a bare `FileNotFoundError` without the block's stderr.
  - `case compare` exiting 1 is a recorded verdict here (Q-I6 A), not red.
- **Slice 09's leftover test defect** (slice 09's audit, `proof/03-qa.md` U2). `test_dedup_sites_ts.py` `test_the_ensemble_merges_what_the_pairing_joins` (~124) calls `force_verdict(monkeypatch, same=True)`. That patches `EnsemblePairing.compare` everywhere, so site 1 (the sampler pre-dedup) also sees "same" and drops every start before optimisation: `relax.calls == 0`, members `[0]`. The test then asserts `0 == 0` under any site-2 rule, and the auditor's M1d and M1f pass it.

## 1. The Confidence Mandate

**Score: 9/10.**
- The cause is read from the code and confirmed on the real record.
- Resolve's probe shows the one-function fix takes Ru's real record through export, bundle, summary and compare.
- The NHC/CPA reach is read from their plans.

Residual: the probe patched the export at run time. The built fix also has to thread the unit's level into the check (item 1), which the probe did not exercise.

## Mini-requirements

1. **The export accepts a refined CREST ensemble as recorded.** In `review/export.py`:
   - `_crest_sampling` returns `None` for an ensemble with `sampler_used == "crest"` only when **both** hold:
     - (a) the ensemble carries no CREST block at all: every required `CrestSampling` field is `None`;
     - (b) its unit's level is one of the plan's `refine_levels`.
   - Any other `crest` ensemble without a complete block still raises, as today (fail-closed). That covers an opt-level ensemble with no block and any partial block.
   - Thread the level (or a flag) from the per-level grouping in `export_scheduler_run` (~1644-1670) to the call in `candidate()`. Use the plan the export already holds.
   - The docstring says why: the refine level re-searches the opt level's members and ran no CREST itself; its block is on the opt level's candidate.
   - **No change** to `refine.py`, `ts_ensemble.py`, `TSEnsemble`, `CrestSampling`, the RunData schema, `bundle.py` or the page. The candidate keeps `sampler_used: crest` and `crest: null` (the schema already allows it, v0.10.0).
2. **A test that builds a refined CREST ensemble the way the scheduler does and exports it**, in `tests/unit/orchestrator/` beside `test_crest_ensemble.py` (its `crest` and `tags` fixtures).
   - Run the toy CREST plan with a `single_point` refine level through the scheduler (`run(...)`, not a hand-built `TSEnsemble`). Then `export_scheduler_run`, `write_review_bundle` and `summarize`.
   - Assert:
     - the refine-level unit's ensemble has `sampler_used == "crest"` and no `crest_*` field (the record is unchanged);
     - the opt-level candidate's `crest` is not `None`;
     - the refine-level candidate's `crest` is `None`;
     - the bundle is written.
   - **It must fail before the fix** with the `CrestSampling` `ValidationError`. Show this in the proof: run it against the old `export.py` in a worktree.
   - Add two fail-closed tests. Each must raise:
     - an opt-level `crest` ensemble with its block removed;
     - a refine-level one with a partial block (one required field set).
3. **The ensemble E2E reports the failing block before it reads the comparison.** In `test_the_case_ensemble_plan`:
   - assert that the `run` and `summary` blocks exited 0, and that `compare` exited 0 or 1, with `tutorial_runner.failure_text(results)` in the message, before `comparison/case_comparison.json` is opened;
   - a missing comparison after that is its own clear failure, also with the block text.
   - Put the decision in a small helper (in `tests/e2e/tutorial_runner.py` or the test module) and unit-test it in `tests/unit/test_tutorial_runner.py`, with fake block results: a failed `run`, a failed `summary`, `compare` at 1 (passes), and `compare` at 2 (fails).
   - Do **not** run the E2E: it is heavy, and slice 06 runs it.
4. **Slice 09's join test reaches site 2.** Force the "same" verdict only inside the TS ensemble's merge loop (site 2), and leave the sampler pre-dedup (site 1) real. For example, scope the patch to the call made from `ts_ensemble.py`'s merge, or count site-1 calls and pass them through.
   - The test asserts `relax.calls > 0`, that the sampled starts were searched, members `[0]`, and `len(merges) == relax.calls`. The docstring states what it guards.
   - **Show it fails under M1d and M1f** (slice 09's audit: the merge loop decides on the automorphism table; site 2 fully on the table), in a worktree, with the mutated lines in the proof.
   - If it cannot be made to reach site 2 honestly, delete it with the reason in the proof. `test_the_ensemble_keeps_what_the_pairing_splits` already guards M1d/M1f.
5. **Ru's export from the kept record (the re-run answer, for slice 06).** On a **copy** of `<home>/.cache/eta-rxncat-tmp/s06/ru-after-copy/`, with this slice's code:
   - export `scheduler_run.json` to `run_data.json` with the exact call `cli._run` makes (`export_scheduler_run(record, plan, store, trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET)`, then `canonical_run_data_json`), from a scratch script recorded by sha256;
   - write the bundle; run `eta-rxncat summary` and `eta-rxncat case compare` as the E2E script does.
   - Record each exit and the sha256 of `scheduler_run.json` before and after: it is unchanged (`c2b62e83…`).
   - Do **not** read or report the comparison's values. That belongs to slice 06, after its start → end records (already written at 11:46:42Z). Record only that every `K..e` row has a value.
   - Also record `git diff --name-only 3499742 <this slice's commit> -- src/`. It must list only files under `src/eta_rxncat/review/`, which the scheduler does not import (resolve: no `eta_rxncat.review` import in `orchestrator/`, `conformers/`, `core/` or `engines/` at `3499742`). This is what makes the export-only route honest for slice 06.

## 3. Implementation Plan (Task List)

- [ ] Index. Set progress to `executing`. Re-derive the cause from the code at the Start sha; if it differs from the context above, stop and report.
- [ ] Item 2's test first, red against the old export (worktree).
- [ ] Item 1 in `export.py`; item 2's tests green, plus the fail-closed pair.
- [ ] Item 3: the helper, its unit test, the E2E change.
- [ ] Item 4: the scoped verdict, M1d/M1f in a worktree (or the deletion with its reason).
- [ ] Item 5 on a copy of Ru's kept record.
- [ ] Scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change the run record: no `refine.py`, `ts_ensemble.py`, `TSEnsemble`, `CrestSampling` or schema change, and no copied CREST block. A record change would make the kept Ru record stale and force a re-run.
- **DO NOT** relax the export for an opt-level `crest` ensemble or a partial block.
- **Pins:** no pin should move (no record or RunData byte changes for any committed run, since none of them could export this shape). A pin move is stop-and-report unless its cause is stated (ADR-0098 / slice 05's additive rule).
- **DO NOT** run the E2E or any engine. Run CPU suites through the host line. Use `uv run --no-sync`, never a syncing `uv`, and never `uv` in a worktree.
- **DO NOT** modify the builder's scratch (`<home>/.cache/eta-rxncat-tmp/s06/`). Read it and copy from it.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. The licence rule holds: no third-party code is read for this slice.

## Proof contract

- [ ] The root cause as re-derived at the Start sha: file and line for `_summed`/`_failed_ensemble`/`_sampler_record`, the CREST block's write site, and `_crest_sampling`.
- [ ] Item 2's test red before the fix (worktree, old `export.py`, command, exit, the `ValidationError` line) and green after. The fail-closed pair is green.
- [ ] Item 3's unit test, with commands and exits.
- [ ] Item 4: the test's new assertions; M1d and M1f, each with its diff, command and exit, CAUGHT (or the deletion and its reason).
- [ ] Item 5: the script's sha256; each command and exit; `scheduler_run.json` sha256 before and after; the `src/` diff name list; `K..e` rows all valued (yes/no only).
- [ ] Pins: none moved (`test_dump_stability` and the snapshot tests in the full run).
- [ ] ruff check, the ruff format oracle, mypy, full pytest (CPU, through the line) and `python3 tools/publish_scrub.py check`: each with its command and exit.

## Source material

- `review/export.py` (`_crest_sampling`, `candidate()`, `export_scheduler_run`), `orchestrator/refine.py` (`_summed`, `_sampler_record`, `_failed_ensemble`), `orchestrator/ts_ensemble.py` ~905-967, `cli.py` `_run`.
- The three `tests/e2e/data/cases/*/plans/uma.ens.plan.yaml`.
- `tests/unit/orchestrator/test_crest_ensemble.py`, `tests/unit/orchestrator/test_dedup_sites_ts.py`, `tests/e2e/test_case_studies.py`, `tests/e2e/tutorial_runner.py`.
- Slice 09's audit (`missions/release-0.10.4/slices/09-dedup-wiring-regression/proof/03-qa.md`, U2).
- The builder's evidence in `<home>/.cache/eta-rxncat-tmp/s06/` (`ru-report.md`, `export_diag.py`, `ru-after-copy/`), and resolve's probe in `<home>/.cache/eta-rxncat-tmp/s12-resolve/`.

## Intent visual

N/A. This is a non-visual slice; the page does not change.

## Status

- compiled

## Dependencies

- OPR.0.10.4.9 (the wired dedup that slice 06's run used; this slice changes only the export and tests on top of it).
