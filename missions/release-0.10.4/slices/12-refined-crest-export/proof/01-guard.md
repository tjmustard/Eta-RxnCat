---
slice: OPR.0.10.4.12
candidate_sha: 99b4a06df552492c3ca9b7d72aa1ce5e8d558d31
artifact_type: guard
verdict: CLEAR
money_evidence: refined CREST ensemble exports (red on old export, green fixed,
  G1-G3 caught); joins test CAUGHT under M1d/M1f; Ru copy export exit 0,
  scheduler_run sha unchanged; full pytest 5591 passed, 2 skipped, exit 0
---

# Builder evidence: OPR.0.10.4.12 refined CREST ensemble exports without a CREST block

Start `99b4a06df552492c3ca9b7d72aa1ce5e8d558d31`. Builder evidence, not a QA verdict. Scratch: `<home>/.cache/eta-rxncat-tmp/s12/` (scripts, logs) and `s12-wt` (throwaway worktree, main `.venv` python with `PYTHONPATH=<wt>/src`, never uv in it).

## Root cause, re-derived at Start

- `orchestrator/refine.py` `_summed` (404), `_failed_ensemble` (479) and `_sampler_record` (459): the refine ensemble copies `sampler_used` and the other sampler fields, not the `crest_*` block.
- The block is written only at `orchestrator/ts_ensemble.py` 930 (`crest_record`, `crest_block_key`), for the level whose ensemble ran CREST.
- `review/export.py` `_crest_sampling` (777), called at 713, validated a full `CrestSampling` for every `crest` ensemble. Same as the spec; nothing differed.

## Change

`export.py` only: `_crest_sampling(ensemble, *, refined)` returns `None` when `refined` and every `CrestSampling` field is `None`; otherwise as before. `refined` comes from `export_scheduler_run` (units whose level is in `plan.refine_levels`) through `_resolve(refined_unit_ids=)` to `candidate(refined=)`. No change to `refine.py`, `ts_ensemble.py`, `TSEnsemble`, `CrestSampling`, the schema, `bundle.py`.

## Item 2: red before, green after, guards mutated

Tests (`tests/unit/orchestrator/test_crest_ensemble.py`): `test_a_refined_crest_ensemble_exports_without_a_crest_block` (scheduler `run`, export, bundle, summarize), `test_an_opt_level_crest_ensemble_without_its_block_still_fails_closed`, `test_a_refined_ensemble_with_a_partial_block_still_fails_closed`. Script `s12-guards.sh`.

| Export | Inner pytest exit | Result |
|---|---|---|
| old `export.py` (HEAD) | 1 | refined test FAILED: `ValidationError: 10 validation errors for CrestSampling`; the fail-closed pair passes (they guard the fix) |
| fixed | 0 | 3 passed |
| G1 `refined=True` for every unit | 1 | opt-level test CAUGHT |
| G2 `all(...)` -> `any(...)` | 1 | partial-block test CAUGHT |
| G3 no refine level recognised | 1 | refined test CAUGHT (`ValidationError`) |

## Item 3

`tests/e2e/tutorial_runner.py` `ensemble_problems(results)`; `test_case_studies.py` asserts it is empty before it opens the comparison, and a missing comparison fails with the block text. Unit test `test_the_ensemble_blocks_are_judged_by_their_own_exit` (`tests/unit/test_tutorial_runner.py`): ok/ok/ok and compare at 1 pass; failed run, failed summary and compare at 2 report the block's own stderr; two blocks only is reported. The E2E was not run.

## Item 4

`test_the_ensemble_merges_what_the_pairing_joins` now forces "same" only on the `EnsemblePairing` that `ts_ensemble` imported (`join_at_site_two`); site 1 builds its own. It asserts `relax.calls > 0`, members `[0]`, `len(merges) == relax.calls`. Scripts `s12-mutate.py`, `s12-m1.sh`, worktree at Start:

- M1d (merge loop decides on `min_rmsds` over `permutations_atoms_basis`; `rmsd_to_seed` stays on the pairing): joins test CAUGHT, splits test CAUGHT; inner exit 1.
- M1f (M1d plus `rmsd_to_seed` on the table): joins test CAUGHT, splits test CAUGHT; inner exit 1.
- Restored: both pass, inner exit 0.

## Item 5: Ru re-export on a copy (scripts `item5.sh`, `item5_export.py`, `item5_rows.py`)

- `item5_export.py` sha256 `ee843f4b8453254eb2b3931c3cc909ce58bc47a10f98b3631f49864a125ce977`; `item5_rows.py` `27e15865018195156b5d14f99760c3321e12e6a25c2e4582682ec9d4b29c1311`.
- Copy: `ens.sqlite` sha256 `e27c70a8…`; `scheduler_run.json` sha256 before and after `c2b62e83460735b86662fbb5e4a9c14b22f5103143c805f6f53a5a285842b446`, unchanged.
- Export with the `cli._run` call: exit 0, `run_data.json` 8,281,480 bytes. 4 `crest` candidates, 2 with a block (opt level) and 2 without (refine level). Bundle written.
- `eta-rxncat summary` exit 0. `eta-rxncat case compare` exit 1 (a verdict). Every ensemble row (6) has a value: yes. No value was read.
- `git diff --name-only 3499742 <commit> -- src/`: only `src/eta_rxncat/review/export.py` (listed in the hand-back at the commit).

## Pins and oracle (inside the host line: `hacf-host.py job run --job s12-oracle --rig eta-rxncat-hacf --ram-mb 4096 -- bash s12/oracle.sh`, job exit 0; hostcheck ok, cooperating_pids excluded as logged)

- `uv run --no-sync ruff check .` exit 0.
- `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0.
- `uv run --no-sync mypy` exit 0.
- `uv run --no-sync pytest` inner exit 0: 5591 passed, 2 skipped, 271 deselected in 1112.64 s. `test_dump_stability` and the snapshot tests are inside it; no pin moved.
- `python3 tools/publish_scrub.py check`: see the hand-back.
- The 2 skips (re-found by `pytest -rs` over the files holding skip markers, 448 passed, 2 skipped; not a re-run of the full suite): `tests/unit/cli/test_cli.py:229` (torch is installed) and `tests/unit/engines/test_engine_keying.py:210` (no xtb binary: the oracle ran without `ETA_RXNCAT_XTB`, a setup gap, not a product defect; no xtb engine runs in this slice).
