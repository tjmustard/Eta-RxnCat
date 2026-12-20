---
slice: OPR.0.10.7.2
candidate_sha: 529f9a54928767cac8ea6d33a604491c347f484e
artifact_type: guard
verdict: CLEAR
money_evidence: "37 files out of git; digests unchanged; suites 6036p/1s with SI, 5896p/141s without (57 new skips, all CPA); guard and scrub 0 hits; one host-line overrun"
---

# Builder proof, OPR.0.10.7.2: the CPA structures leave the repository

Start `816c355`, code commit `21a9ead`, ledger commit `529f9a5`. No coordinate was printed, logged or committed. `<planning>` is the team's drafts folder, `<scratch>` a folder outside the repository, `<si>` the user's SI folder (`ETA_RXNCAT_SI_DIR`).

## 1. Inputs

`sha256sum -c SHA256SUMS_resolve`: 3 FAILED (the planning copies `SPEC_01`, `SPEC_02`, `MISSION_SPEC_BODY`, edited for format later); every script the slice names was OK. `sha256sum -c SHA256SUMS_resolve_v2`: all 3 OK. Not treated as a stop (deviation 1).

```
9567ceb3e0c94ffa078c836a1cc84b79aae2cf55e0d2d2a1212082a82d1ee035  <planning>/v0.10.7-precompile/proto_cpa.py
7b3b19e6bb7ee20f44be373e2ea8c801d448a430a821a8ad2f8084694bf87d18  <planning>/v0.10.7-precompile/check_cpa.py
7b13a3c91c385f578de0aef00e8be65db0b04f9087bbd008c9f0abaa9f96dc99  <planning>/v0.10.7-precompile/patch_toy.py
f53f34b48129b5fbbd61410b1c743777802a1f7950c00729d352264ab945ce46  <planning>/v0.10.7-precompile/twin_check.py
eb664ac9774e155090c4433f13762afdacffbf1d91417c854cda613ae803465f  <planning>/v0.10.7-precompile/structure_guard.py
3b242eda4ca80466271d5b5a1b36d1826b1bcd118c570664ebc20017def788af  <planning>/v0.10.7-precompile/make_paths.py
ad70d93e5297eecd2129575e67f094eb900feddcf0bcea7d347232d9f72f9266  <planning>/v0.10.7-precompile/removed_candidate_paths.txt
```

## 2. The 36 files outside, hashed before the removal

The outside copies matched git, 36 of 36, before `git rm`.

```
2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507  tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/A-1.xyz
6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c  tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/TS-1-major.xyz
23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21  tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/TS-1-minor.xyz
2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2  tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/B-1.xyz
2b0dc111b9636fa840cd4e4accabe1b2f7b5e6a0c3513dccec53fa842a298354  tests/fixtures/v0.10.1/review/run_data.json
8b29f512e02af91147812d3e3a17e0f87a01ad6d3c6fa6540ac06c8e316ba0a9  tests/fixtures/v0.10.1/review/index.html
fa7c6860f9f25088bb57ec0d910ef547ed62f63165bbd6259b0e4e136b5a2d92  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/review/run_data.json
bb4761455e9767cb86ca04e05c381479f628547cc5a26f5ea02be71530673743  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/review/index.html
aa2bf11ad116c75463cfd8147429a19fdbb7d3bd1f523dd3087a2a99a2dd47f9  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m10.mode.json
47ce81d3dadef46650f5dfc2797dc67b6eb2c1f0c5bc7b584f74668190e35731  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m10.xyz
04037ce22da687f5e76a0b8ef0511c0d57b8583c20b866e756a0ba7b5ca8e167  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m2.mode.json
554e61818f415ce7eb1d7106ad6316e6dfbb1809c80d06e8cc83297248e372d6  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m2.xyz
4d9c56701c206510faaba26e8bff30efd98a920e79c5eb2a5a062c61442ac89d  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m3.mode.json
bca369114f8c3158a5246b574e92db15bb57b8a84d90195503e2fa3a49db5688  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m3.xyz
9303b5abeb1d15afe814a2abf5e9b2b746cc0a7c120659593996a1d4eee5cc00  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m8.mode.json
579d3e06900f6717335e1675a938264531f922e06487640f6e344d23c40667fb  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m8.xyz
aa2bf11ad116c75463cfd8147429a19fdbb7d3bd1f523dd3087a2a99a2dd47f9  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m10.mode.json
f24fc1cc1488c59093bf0dc6f9cdb231817d9f773a0da61452a62be42d36408e  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m10.xyz
04037ce22da687f5e76a0b8ef0511c0d57b8583c20b866e756a0ba7b5ca8e167  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m2.mode.json
1563905ff222bf9ced951f1d65c92e53dc219284a82115525bc6b3df1d91ba54  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m2.xyz
4d9c56701c206510faaba26e8bff30efd98a920e79c5eb2a5a062c61442ac89d  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m3.mode.json
3479793a4637ed05472e22edb2dbf032eb95ae8499cec7b241a2ad0e5cbc8ba5  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m3.xyz
9303b5abeb1d15afe814a2abf5e9b2b746cc0a7c120659593996a1d4eee5cc00  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m8.mode.json
fa45c5043f60c60a28784f0e24121d9e9c6691d51bd1010e2a66886adc11d9ea  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m8.xyz
21ca14e46521685ebecf94277efb8ca3656e8ff3c4e0da2334fead9b8f363fc8  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.gfn2_alpb_toluene.m7.mode.json
654cad5608da743e2c14e1fd32509322a107da780d1f811a9e743ec04511a896  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.gfn2_alpb_toluene.m7.xyz
9962f890ae132bae714ede487eb821c634c0d39c2fbf422710c5add90b4e2999  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m1.mode.json
40c1d3cc0cca941beb1f1e482e41dff21718e41c9d8dcbd594e7cd3c96fe3ebd  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m1.xyz
e933450e568764060cf49cc6490c7d9cb58d2c05a24d72bdce28b00b05cc66b9  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m2.mode.json
b28cda070aaf96842fd742739e349ee195bbc1a1310bb39eb7fe859694e79ea0  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m2.xyz
2a428f45ba2815d22af8d13ef9a3bdcc346aa8a6d7c342e1cdcf00adb1ed0d26  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m3.mode.json
d9cbc4bc07dc6c25dbd7299285f848e44933171a32ab2d1aed9db27ff97d8e5d  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m3.xyz
21ca14e46521685ebecf94277efb8ca3656e8ff3c4e0da2334fead9b8f363fc8  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m7.mode.json
a7339af1e0e27da18b538e24ad07ebf2b6222f7a750b7d847ce39db8f26cf056  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m7.xyz
eaf214031edb34457acac63a637ed6fabc6df8a11a26c2591a370cb0985131ee  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m8.mode.json
997c7b8e03a99a1c81f20339b75b772dc0b5fd705d4f8f56557b7bd56bc9b330  tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m8.xyz
```

## 3. Graph, digests, case check

`<si>` pins (`si.sha256`):

```
2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507  xyz/A-1.xyz
6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c  xyz/TS-1-major.xyz
23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21  xyz/TS-1-minor.xyz
2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2  xyz/B-1.xyz
03d99fd84c942ea3a1241d63141332b680ec743a50d2a0d422852220bb6ca76b  graph/cpa.graph.yaml
```

The graph was built anew: old sha256 starts `fe8754d3`, new `03d99fd8`. `check_cpa.py` after the removal, exit 0: `gfn2` `51a7f95801142018`, `uma` `71572a881a03935a`, `uma.ens` `0b1693ce6aced967`, all unchanged; `case check` 0 findings. The skeleton holds 0 numbers with 3 or more decimals. The four xyz files match the tutorial's layout (atom count line, title, 123 rows of 6 decimals, final newline, no CR).

## 4. The diff

`git diff --name-status --no-renames 816c355..529f9a5`: 37 D, 3 A, 25 M (one of the M is the ledger). Nothing under `src/`.

```
M	CHANGELOG.md
M	README.md
M	docs/case-studies/POLICY.md
M	docs/licence-inventory.md
M	docs/tutorials/cpa-aza-cope.md
M	missions/release-0.10.7/PROGRESS.md
M	missions/release-0.10.7/slices/02-cpa-external-si/PROGRESS.md
M	missions/release-0.10.7/slices/02-cpa-external-si/SPEC.md
M	spec/compiled/architecture.yml
M	tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md
M	tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml
A	tests/e2e/data/cases/cpa-aza-cope-falcone2021/graph/cpa.graph.skeleton.yaml
D	tests/e2e/data/cases/cpa-aza-cope-falcone2021/graph/cpa.graph.yaml
A	tests/e2e/data/cases/cpa-aza-cope-falcone2021/si.sha256
D	tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/A-1.xyz
D	tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/B-1.xyz
D	tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/TS-1-major.xyz
D	tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/TS-1-minor.xyz
D	tests/fixtures/v0.10.1/review/index.html
D	tests/fixtures/v0.10.1/review/run_data.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/review/index.html
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/review/run_data.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m10.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m10.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m2.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m2.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m3.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m3.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m8.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.gfn2_alpb_toluene.m8.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m10.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m10.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m2.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m2.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m3.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m3.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m8.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-major.t1.uma.m8.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.gfn2_alpb_toluene.m7.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.gfn2_alpb_toluene.m7.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m1.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m1.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m2.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m2.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m3.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m3.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m7.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m7.xyz
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m8.mode.json
D	tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/ts_review/TS-1-minor.t1.uma.m8.xyz
M	tests/si_data.py
M	tests/unit/casestudy/test_case_dump_pins.py
M	tests/unit/casestudy/test_cpa_case.py
M	tests/unit/casestudy/test_node_energy_compare.py
M	tests/unit/casestudy/test_plan_bonds.py
A	tests/unit/conformers/invented_graph.py
M	tests/unit/conformers/test_dedup_fallback.py
M	tests/unit/conformers/test_min_rmsds_chunked.py
M	tests/unit/orchestrator/test_identity_check.py
M	tests/unit/orchestrator/test_research_initial_mode.py
M	tests/unit/orchestrator/test_shipped_plan_keys_v0106.py
M	tests/unit/test_dump_stability.py
M	tests/unit/test_publish_scrub.py
M	tests/unit/test_tutorial_runner.py
M	tests/withdrawn.sha256
```

## 5. Suites (tree `529f9a5`)

Each was one host-line job at 4096 MB, host check first and blocking, `ETA_RXNCAT_XTB` set, `TMPDIR` on disk.

- With extras: `ETA_RXNCAT_SI_DIR=<si> uv run --no-sync pytest -rs -p no:cacheprovider` (after a CUDA probe). Exit 0: **6036 passed, 1 skipped**, 267 deselected. The one skip is the torch-installed case: **0 CPA, NHC and Ir skips**.
- No extras, as GitHub runs it: `uv sync --frozen` into `<scratch>/venv-noextras` (exit 0), then `env -u ETA_RXNCAT_SI_DIR <scratch>/venv-noextras/bin/python -m pytest -rs -p no:cacheprovider`. Exit 0: **5896 passed, 141 skipped**, 267 deselected.

Against slice 01's finals (6014 p / 1 s and 5931 p / 84 s): 22 more tests; 57 more skips without the SI, all CPA "SI not supplied". The other skip lines differ only by line numbers.

## 6. What GitHub no longer checks

The 57 new skips without the SI, by test id (collection only, same tree and environment):

```
tests/unit/casestudy/test_case_dump_pins.py::test_a_released_case_keeps_its_dump[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_case_dump_pins.py::test_a_released_case_still_checks_clean[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_case_schema2.py::test_the_shipped_cases_stay_schema_1[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_cpa_case.py::test_case_check_passes
tests/unit/casestudy/test_cpa_case.py::test_structures_match_the_pins[A-1]
tests/unit/casestudy/test_cpa_case.py::test_structures_match_the_pins[B-1]
tests/unit/casestudy/test_cpa_case.py::test_structures_match_the_pins[TS-1-major]
tests/unit/casestudy/test_cpa_case.py::test_structures_match_the_pins[TS-1-minor]
tests/unit/casestudy/test_cpa_case.py::test_the_structures_share_one_element_order
tests/unit/casestudy/test_cpa_case.py::test_plan_binds_offline_with_seeds_only_and_the_window[uma]
tests/unit/casestudy/test_cpa_case.py::test_plan_binds_offline_with_seeds_only_and_the_window[gfn2]
tests/unit/casestudy/test_cpa_case.py::test_a_seeds_only_pool_is_exactly_the_seed[A-1-uma]
tests/unit/casestudy/test_cpa_case.py::test_a_seeds_only_pool_is_exactly_the_seed[A-1-gfn2]
tests/unit/casestudy/test_cpa_case.py::test_a_seeds_only_pool_is_exactly_the_seed[B-1-uma]
tests/unit/casestudy/test_cpa_case.py::test_a_seeds_only_pool_is_exactly_the_seed[B-1-gfn2]
tests/unit/casestudy/test_cpa_case.py::test_m1_proton_position_and_minimum_templates[A-1-31-0-0]
tests/unit/casestudy/test_cpa_case.py::test_m1_proton_position_and_minimum_templates[B-1-7--1-1]
tests/unit/casestudy/test_cpa_case.py::test_pm_record_indices_are_si_zero_based
tests/unit/casestudy/test_ensemble_plans_v0104.py::test_the_plan_freezes_the_f1_set_and_breaks_the_cases_bonds[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_ensemble_plans_v0104.py::test_the_plan_sets_the_ensemble_options_of_the_spec[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_ensemble_plans_v0104.py::test_the_cpa_minima_are_seeds_only_and_the_others_are_not[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_ensemble_plans_v0104.py::test_every_ensemble_row_mirrors_a_shipped_row[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_node_energy_compare.py::test_a_released_case_dumps_no_energy_key[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_node_energy_compare.py::test_the_committed_comparison_re_derives_byte_equal[uma]
tests/unit/casestudy/test_node_energy_compare.py::test_the_committed_comparison_re_derives_byte_equal[gfn2]
tests/unit/casestudy/test_plan_bonds.py::test_case_check_is_clean_on_the_committed_cases[cpa-aza-cope-falcone2021]
tests/unit/casestudy/test_plan_bonds.py::test_the_cpa_mismatch_is_what_the_exemption_hides
tests/unit/conformers/test_dedup_fallback.py::test_a_graph_under_the_cap_keeps_its_hydrogens
tests/unit/conformers/test_min_rmsds_chunked.py::test_the_large_set_has_the_expected_shape[cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_min_rmsds_matches_the_unchunked_reference_on_123_atoms[cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[1-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[1-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[2-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[2-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[5000-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[5000-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65535-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65535-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65536-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65536-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65537-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[65537-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[100000-1-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_every_chunk_shape_is_byte_identical_on_123_atoms[100000-2-cpa]
tests/unit/conformers/test_min_rmsds_chunked.py::test_a_trailing_one_pair_chunk_joins_the_one_before_it[cpa97]
tests/unit/conformers/test_min_rmsds_chunked.py::test_the_working_set_stays_within_the_budget[cpa]
tests/unit/orchestrator/test_identity_check.py::test_the_cpa_ts_breaking_c0_c1_pair_is_exempt_only_when_declared
tests/unit/orchestrator/test_research_initial_mode.py::test_only_cpas_ensemble_plan_declares_the_rule[cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml]
tests/unit/orchestrator/test_research_initial_mode.py::test_only_cpas_ensemble_plan_declares_the_rule[cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml]
tests/unit/orchestrator/test_research_initial_mode.py::test_only_cpas_ensemble_plan_declares_the_rule[cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml]
tests/unit/orchestrator/test_shipped_plan_keys_v0106.py::test_a_cpa_plan_keeps_its_frozen_atoms_and_keys[cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml]
tests/unit/orchestrator/test_shipped_plan_keys_v0106.py::test_a_cpa_plan_keeps_its_frozen_atoms_and_keys[cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml]
tests/unit/orchestrator/test_shipped_plan_keys_v0106.py::test_a_cpa_plan_keeps_its_frozen_atoms_and_keys[cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml]
tests/unit/test_dump_stability.py::test_a_later_yaml_plan_keeps_its_sha256[cases/cpa-aza-cope-falcone2021/plans/gfn2.plan.yaml]
tests/unit/test_dump_stability.py::test_a_later_yaml_plan_keeps_its_sha256[cases/cpa-aza-cope-falcone2021/plans/uma.ens.plan.yaml]
tests/unit/test_dump_stability.py::test_a_later_yaml_plan_keeps_its_sha256[cases/cpa-aza-cope-falcone2021/plans/uma.plan.yaml]
tests/unit/test_tutorial_runner.py::test_the_real_case_check_block_passes_offline
```

## 7. The breaks

Made in memory; no file edited. Job `s0107-02-breaks2`, exit 0. Each stand-in (invented input, F-(CH2)16-(C)73-Cl, 123 atoms, 65,536 automorphisms) fails exactly where the CPA version fails, and both pass intact.

| test | break | CPA | stand-in |
|---|---|---|---|
| `min_rmsds` | none | all pass | all pass |
| `min_rmsds` | no layout fix | 2 of 14 chunk shapes fail | 2 of 14 |
| `min_rmsds` | last chunk only | default budget and 10 of 14 fail | same |
| `min_rmsds` | budget ignored | working set fails | same |
| `min_rmsds` | no span join | trailing chunk fails (seed 0) | fails (seed 1) |
| dedup fallback | every graph heavy-only; cap halved | fails | fails |
| identity check | breaking pairs not exempt; one declared pair exempts its atoms | fails | fails |

## 8. The three pins (no other moved)

- `test_case_dump_pins.py`, CPA: `ade85691bcf12e3ad018d0a29348e91ce1e93eda1e0ba08aab70575b61a89d10` to `3fb6769473b6fd19e355049ef24220bd0f771c7a0eb3db71faaf74676e41320a`.
- `test_dump_stability.py`, `run_data.json` count: 29 to 27.
- `test_publish_scrub.py`, `WITHDRAWN`: a second group, `2026-12-20: DOI 10.1039/d0ob02458a`, 27 unique sha256 of the 32 calculated files (none before).

## 9. Scrub refusal and private guard

Throwaway worktree (removed after): `B-1.xyz` back at its old path: `external_si_path`, exit 1. The same bytes as `tests/renamed-probe.txt`: `external_si_content`, exit 1.

`structure_guard.py` at `529f9a5`: `fingerprints: 36 files, 31 ids, 136937 atom rows, 1119 paths`.

| mode | exit | files | hits path / id / atoms |
|---|---|---|---|
| `tree HEAD` | 0 | 4059 | 0 / 0 / 0 |
| `range HEAD 816c355` | 0 | 4059 tree, 28 in range | 0 / 0 / 0 |

## 10. Gates (at `529f9a5`)

| check | command | exit | result |
|---|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 | passed |
| format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1730 files formatted |
| mypy | `uv run --no-sync mypy` | 0 | 116 source files |
| lore | `python3 .agents/scripts/hyper_lore.py validate` | 0 | `validate: ok`; warnings below |
| scrub | `python3 tools/publish_scrub.py` | 0 | 4059 tracked files, 0 violations |
| stories | `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` | 1 | `uncovered stories: US2, US5, US7, US8` (the lead's named deviation: held slices) |

Lore warnings, not fixed here: the ADR-0027 and ADR-0040 missing anchors (both from earlier slices) and gated `impact` stale reviews.

## 11. Ledger

- `ensure-node --from-spec` exit 0: `no change`. It skipped the glob touches and paths other nodes own. `tests/withdrawn.sha256` already belongs to `eta_rxncat_scaffold`.
- `hypergraph_updater.py --from-diff 816c355 --apply --slice OPR.0.10.7.2 --json` exit 0, once: nodes casestudy, conformers, core, review, scaffold, species_runner dirty; blast radius 21 nodes. The only tracked `unmapped` paths are the mission and slice records.

## 12. Host-line jobs

| job | exit | held | peak MB | note |
|---|---|---|---|---|
| `s0107-02-targeted-si` | 0 | 211.9 s | 1934 | 701 passed, 0 skipped |
| `s0107-02-targeted-nosi` | 0 | 119.6 s | 2046 | 628 passed, 73 SI skips |
| `s0107-02-breaks` | 124 | 600.1 s | 1907 | my 600 s timeout, buffered output; no result |
| `s0107-02-breaks2` | 0 | 240.8 s | **4555** | **over budget** |
| `s0107-02-extras` | 0 | 1366.1 s | 2789 | |
| `s0107-02-noextras` | 0 | 1124.7 s | 2019 | |
| `s0107-02-ids` | 0 | 0.7 s | 40 | collection of the skip ids |

**Overrun.** Job `s0107-02-breaks2` peaked at 4555 MB against its 4096 MB reservation. Cause: my script ran two break processes at once, and the budget-ignored break alone allocates about 2.3 GiB. The host line made the rig run alone until 2026-12-27T16:41:48Z. From now on: one break process per job, or a reservation for the sum.

Other waits: admission needs 6144 MB available and a browser session held most of the host's memory for hours; Claude Code's low-memory reaper stopped waiting shells several times. None of those jobs had started, so none is a verdict.

## 13. Deviations and notes for the audit

1. The `SHA256SUMS_resolve` mismatches of section 1.
2. SPEC section 3's texts say "left on 2026-12-14"; the files left on 2026-12-20. I wrote "decided 2026-12-14, left 2026-12-20" (mini-requirement 6: every text is true).
3. I read files directly instead of using the skill's orientation sub-agent, so no sub-agent could print coordinates.
4. An early recovery commit (`21a9ead`) before the suites, on the lead's instruction.
5. Targeted runs were split into two processes inside one job.
6. CPA test ids changed: tests renamed `*_on_123_atoms` / `*_large_set_*` and parametrized CPA and invented.
7. Making the four files from the paper's SI by hand, by the tutorial's steps, **was not tried**.

No third-party code was read. No push, tag, history rewrite, `git gc` or reflog change.
