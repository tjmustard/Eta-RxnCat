---
slice: OPR.0.10.6.1
candidate_sha: 8d23d338f5650de09d0d168594718991c3b46c26
artifact_type: guard
verdict: CLEAR
money_evidence: full suite 5917 passed 1 skipped (extras) and 5914 passed 4 skipped
  (no extras), exit 0; 10/10 mutations caught; 29 plans and 249 stage keys
  byte-equal Start vs End; no pin, value or assertion edited
---

# Builder evidence: OPR.0.10.6.1 a declared breaking partner is not a face reference

Start `06fb5cd9c3d6b245e4722344c2c8633d74747219`, build commit `8d23d33`. Builder evidence, not a QA verdict. ADR-0107 is PROPOSED; no lore was written or approved by hand. Scratch: `<scratch>` (scripts, logs, tables); nothing from it is committed. No engine ran: the run tests use a stub or a fake engine. No third-party code or dependency was added or read.

## What changed

- `conformers/ts_sampler.py`: `_others` leaves out a declared breaking partner when at least two other neighbours remain, else returns today's list. `forming_bond_configuration` and `frozen_atoms` take `breaking_bonds`; `search_ts_samples` takes it by keyword and passes it at both face calls. Pairs are matched in either order; the choice reads declared pairs and the graph, never coordinates.
- `orchestrator/ts_ensemble.py` (seed face, `search_ts_samples`, member face), `refine.py`, `run_plan.py` (`_bind_frozen`) pass it: seven passing sites with the two in `ts_sampler.py`.
- `orchestrator/ts.py`, `core/run_plan_models.py`: the `breaking_bonds` docstrings. `orchestrator/ts_fallback.py`: one comment (`ADR-0102 PROPOSED` to `ADR-0102`); its two calls are unchanged, as the SPEC says.
- Tests: additions to `test_ts_sampler.py` and `test_frozen_atoms.py`; new `test_face_breaking_partner.py` and `test_shipped_plan_keys_v0106.py`; three test doubles accept the new argument.

## Lead ruling: a third test double (A, 2026-12-13)

The SPEC names two doubles (`judge` in `test_ts_ensemble.py` and `test_ts_fallback.py`). The first full-suite run (exit 1) showed a third: `freeze_core_only.core_only` in `tests/unit/orchestrator/test_scheduler.py`, a fixed five-argument replacement for `run_plan.frozen_atoms`, also imported by `test_plan_compat_v090.py` and `test_no_embedding_plan.py`. `_bind_frozen` now passes a sixth argument, so it raised `TypeError`.

Failed tests, the same 5 in both forks (extras 5 failed, 5912 passed, 1 skipped; no extras 5 failed, 5909 passed, 4 skipped):

- `test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[default]` and `[fallback]`
- `test_the_projection_is_byte_equal_to_the_base[default]`, `[fall_through]`, `[two_levels]`

I stopped and asked. Probe in a scratch worktree with only that signature changed: the three files, 46 passed, exit 0. The lead ruled A: the double accepts the argument and ignores it; nothing else in that file or its two importers changes. Applied so; the three files then gave 46 passed, exit 0. My targeted runs had not included these three files.

## Red at Start, green at the end

- Red: a worktree at Start with `tests/unit` from `8d23d33`, `PYTHONPATH=<scratch>/wt/src <main .venv python> -m pytest` on `test_ts_sampler.py`, `test_frozen_atoms.py`, `test_face_breaking_partner.py`, `test_shipped_plan_keys_v0106.py`: exit 1, 12 failed, 42 passed. The 12 include `test_a_breaking_partner_inside_the_cutoff_is_no_face_reference` and the run test (`seed:face_undetermined`). The shipped-plan tests pass at Start.
- Green: the same four files at `8d23d33`, `uv run --no-sync pytest -q -p no:cacheprovider`: exit 0, 54 passed.

## The runs and the planar case

- `test_the_gfn2_plan_gives_one_member_with_face_minus_one`: the shipped GFN2 S_N2 plan with its TS template at the stored saddle, seeds only, stub engine holding the stored GFN2 Hessian: one member, face [-1].
- `test_a_sampled_member_is_judged_without_the_breaking_partner` (a sample added by replacing `search_ts_samples`) and `test_a_refined_member_is_judged_without_the_breaking_partner` (`refine_ts_ensemble`): the sampled and refined members keep the face.
- `test_the_sampler_judges_seed_and_members_without_the_breaking_partner`: through `search_ts_samples` with a hand-made CREST block (ETKDG raises `NoAnchorError` on the lone Cl2 fragment).
- `test_a_planar_centre_is_refused_without_its_breaking_partner`: on the SPEC's geometry the centre without its breaking partner is planar, so the face is refused (undetermined). This is the stated limit (R-7).

## Plan digests, frozen atoms and stage keys

`test_shipped_plan_keys_v0106.shipped_table()` over every `*.plan.yaml` under `tests/e2e/data/`, printed as JSON (`<scratch>/table.py`; Start through a worktree at Start with the final test module), `ETA_RXNCAT_SI_DIR` unset.

- Start exit 0, End exit 0, `cmp` exit 0; both files sha256 `90cae55f18e640b8cbcd342d7eab05f85fef9bd777a18b3c36102e2ee4a594e7`.
- The keys are the pre-engine stage keys (`geometry_opt`, `constrained_preopt`, `ts_opt`, `frequency`) under one fixed engine identity. Keys that depend on an engine's output, such as per-sample keys, are not covered.
- Not bound (`SIDataError`, the supporting information is not in the repository): the four NHC plans, `cases/nhc-michael-wang2020/plans/{gfn2,uma.ens,uma.gate,uma}.plan.yaml`. None declares breaking bonds (`test_no_plan_left_unbound_declares_breaking_bonds`).

Columns are 12-hex prefixes: `plan_sha256`, sha256 of the frozen-atom map, sha256 of the stage keys. The values are the Start values; "End" says whether the End row equals them.

| plan (under `tests/e2e/data/`) | `plan_sha256` | frozen atoms | stage keys | n | End |
|---|---|---|---|---|---|
| `cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml` | `51a7f9580114` | `fa2b2a29c47c` | `5d3960cedd50` | 8 | same |
| `cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml` | `0b1693ce6ace` | `fa2b2a29c47c` | `804f8b7c628d` | 16 | same |
| `cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml` | `71572a881a03` | `fa2b2a29c47c` | `fde9307029ec` | 16 | same |
| `cases/ru-metathesis-martinez2022/plans/gfn2.plan.yaml` | `52f8c79c9986` | `0dab57d42691` | `fd2974f1c5cf` | 7 | same |
| `cases/ru-metathesis-martinez2022/plans/uma.ens.plan.yaml` | `bb9511329885` | `0dab57d42691` | `65fd20cde359` | 14 | same |
| `cases/ru-metathesis-martinez2022/plans/uma.plan.yaml` | `1bb0112b4797` | `0dab57d42691` | `65fd20cde359` | 14 | same |
| `cases/sn2-cl-identity-parthiban2001/plans/gfn2.plan.yaml` | `328534c33331` | `2d1f67a48b4e` | `4f54a089b1d7` | 4 | same |
| `cases/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml` | `c215aaaa7840` | `2d1f67a48b4e` | `99a0e81edcd3` | 4 | same |
| `e2e8/hf13_ts1b_x_graft.uma.plan.yaml` | `ac534e5893f5` | `10e72107b2eb` | `cfcb612d163c` | 5 | same |
| `e2e8/t3_ts1a_n_dft.plan.yaml` | `78af1daad63e` | `a9ba9109726f` | `d0aae92d059a` | 10 | same |
| `e2e8/t4_endo_exo_unmapped.gfn2.plan.yaml` | `f2408075bd22` | `d76316bf39b0` | `4181cb0d8253` | 8 | same |
| `e2e8/t4_endo_exo_unmapped.uma.plan.yaml` | `f4a446926dec` | `d76316bf39b0` | `a8d1787a16f0` | 8 | same |
| `e2e8/t4_mapped_selectivity_pruned.gfn2.plan.yaml` | `f5c56caf3894` | `42e155ba3e58` | `3738be46e491` | 9 | same |
| `e2e8/t4_mapped_selectivity_pruned.uma.plan.yaml` | `31f88e7fd6be` | `42e155ba3e58` | `d6cd7d5c62a9` | 9 | same |
| `e2e9/t1.gfn2.plan.yaml` | `6ab60da7434c` | `44136fa355b3` | `5181b6c68978` | 1 | same |
| `e2e9/t1.uma.plan.yaml` | `3ab318dcf436` | `44136fa355b3` | `8d451cd2f426` | 1 | same |
| `e2e9/t2.gfn2.gas.plan.yaml` | `f28ba0b62d46` | `44136fa355b3` | `d422f6e22987` | 3 | same |
| `e2e9/t2.gfn2.plan.yaml` | `53c0449d99a0` | `44136fa355b3` | `51d4503c9d15` | 6 | same |
| `e2e9/t2.uma.gas.plan.yaml` | `e7e6abbe2cbc` | `44136fa355b3` | `e9caf9b80289` | 3 | same |
| `e2e9/t2.uma.plan.yaml` | `5c78a04fdc56` | `44136fa355b3` | `025bb134e06f` | 6 | same |
| `e2e9/t3.gfn2.plan.yaml` | `8c43918f4aa9` | `e4e78d812fa5` | `dd1c75d35aa1` | 9 | same |
| `e2e9/t3.uma.plan.yaml` | `31d5ccdcf066` | `e4e78d812fa5` | `ae16114db20a` | 9 | same |
| `e2e9/t5.crest.uma.plan.yaml` | `0c6e30fae99e` | `6732f148c45d` | `2f861abf25b3` | 23 | same |
| `e2e9/t5.gfn2.plan.yaml` | `482978951c21` | `6732f148c45d` | `9b1cf6feb353` | 23 | same |
| `e2e9/t5.uma.plan.yaml` | `64d7c0ec3728` | `6732f148c45d` | `2f861abf25b3` | 23 | same |
| `openconf_cu/cu_min.uma.plan.yaml` | `2fa6d9756dae` | `44136fa355b3` | `a8e72c4e0dbe` | 1 | same |
| `openconf_cu/cu_ts.crest.uma.plan.yaml` | `4f5c7cc77cd6` | `fd1531d8c6c1` | `2b786d35caad` | 3 | same |
| `openconf_cu/cu_ts.gfn2.plan.yaml` | `9e5201a56973` | `fd1531d8c6c1` | `f7d5f3d6fc67` | 3 | same |
| `openconf_cu/cu_ts.uma.plan.yaml` | `90177e5a5186` | `fd1531d8c6c1` | `2b786d35caad` | 3 | same |

29 plans bound, 249 stage keys.

## Mutations

`<scratch>/mutate.py`: one exact snippet per mutant in a worktree at `8d23d33`, the four files above, restore. Exit 0; every mutant exit 1.

| Mutant | Tests that failed |
|---|---|
| sampler seed face | `test_the_sampler_judges_seed_and_members_without_the_breaking_partner`, `test_the_gfn2_plan_gives_one_member_with_face_minus_one`, `test_a_sampled_member_is_judged_without_the_breaking_partner`, `test_a_refined_member_is_judged_without_the_breaking_partner` |
| sampler member face | `test_the_sampler_judges_seed_and_members_without_the_breaking_partner` |
| ensemble seed face | `test_the_gfn2_plan_gives_one_member_with_face_minus_one`, `test_a_sampled_member_is_judged_without_the_breaking_partner`, `test_a_refined_member_is_judged_without_the_breaking_partner` |
| ensemble `search_ts_samples` argument | the same three |
| ensemble member face | `test_a_sampled_member_is_judged_without_the_breaking_partner` |
| `refine.py` | `test_a_refined_member_is_judged_without_the_breaking_partner` |
| `run_plan.py` | `test_the_binder_freezes_the_atoms_the_face_reads` |
| no "at least two remain" floor | `test_a_breaking_partner_stays_when_fewer_than_two_others_remain[pair0]`, `[pair1]` |
| pair order ignored, face | `test_the_breaking_partner_leaves_in_either_order[pair1]` |
| pair order ignored, frozen atoms | `test_the_frozen_atoms_follow_the_face_past_a_breaking_partner` |

## Gates

On the Start commit with the build staged (the tree committed as `8d23d33`), through the line: `python3 <rig spec>/bin/hacf-host.py job run --job exec0106-01-gates --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/gates-job.sh`, exit 0 (host check ok).

- `uv run --no-sync ruff check .`: exit 0.
- `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0 (1637 files).
- `uv run --no-sync mypy`: exit 0 (116 source files).
- `uv run --no-sync pytest -q -p no:cacheprovider -rs` (extras): exit 0, 5917 passed, 1 skipped, 272 deselected; 19:09; peak RSS 2,759,860 kB.
- `<scratch>/noextras/bin/python -m pytest -q -p no:cacheprovider -rs` (no extras): exit 0, 5914 passed, 4 skipped, 272 deselected; 15:58; peak RSS 2,071,088 kB.
- `python3 tools/publish_scrub.py`: exit 0 (5167 tracked files, 0 violations); exit 0 again before the build commit and after this proof was written.
- The first run of the same job exited 1 on the 5 tests above (ruff, format, mypy and scrub exit 0). An earlier launch of it was stopped before it ran, because its command timeout was too short.

## Pins

Collected before building (`--collect-only`, `ETA_RXNCAT_SI_DIR` set), 366 in all: `test_dump_stability` 257, `test_case_dump_pins` 9, `test_plan_compat_v090` 11, `test_no_embedding_plan` 12, `test_plan_digest_pins` 7, `test_stage_keys_v060` 1, `thermo/test_ts` 47, `utils/test_json_close` 22. None of those files was edited and no promoted fixture changed; all pass in the full suite.

## Ledger and lore

- `hyper_codegraph.py index`: `index: ok`, exit 0, at Start and before the updater.
- `hyper_ledger.py ensure-node --from-spec`: exit 0, `eta_rxncat_conformers: no change` (`tests/unit/**` and files other nodes own are skipped).
- `hypergraph_updater.py --from-diff 06fb5cd --apply --slice OPR.0.10.6.1 --json`, run once after the build commit: exit 0. Dirty: `eta_rxncat_conformers`, `_core`, `_scaffold`, `_scheduler`, `_selectivity`, `_species_runner`; 21-node blast radius; code graph ok. `unmapped` is the mission and slice record files plus untracked files. It marked `STORY-0006` and `ADR-0107` stale (written by the script, staged as written).

## For the auditor

1. The third test double, under the lead ruling above.
2. The pin test covers pre-engine stage keys under a fixed engine identity, and not the four NHC plans.
3. `test_face_breaking_partner.py` and `test_shipped_plan_keys_v0106.py` are new files under `tests/unit/**`.
4. The sampler run test uses a hand-made CREST block; the sampled-member test replaces `search_ts_samples` to add its sample.
5. Two commits (build, then proof and records), as in earlier slices.
6. `uv sync --locked` and the licence gate were not run: no dependency changed.
