---
slice: OPR.0.10.2.1
candidate_sha: 21edc42
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: case check lists exactly
  known_mismatch_unconfirmed L2; CPA PM.json re-derived byte-equal; both numpy
  forks exit 0"
---

# Slice 01 builder evidence (not a QA verdict)

Code commit `21edc42`, Start `3b6d17b`. Offline only: no engine was run. PM results were read from the
precompute runner's records. `<scratch>` below is the builder's scratch directory under `<home>`.

## Requirement 1: transcription

- From the planning copies of the article and SI whose sha256s equal the mission pins
  (`4fe1bd17...562c` SI, `0395d286...0795` article), column-aware per POLICY.md R6
  (`pdftotext -bbox`, split at the page mid-x), never `-layout`, no other seat's extract read:
  `python3 -I r6.py <planning>/<SI copy> 1 94 > si.tsv`,
  `python3 -I r6.py <planning>/<article copy> 1 10 > art.tsv`,
  `python3 -I extract.py si.tsv art.tsv <xyz dir>` (scratch scripts), each exit 0.
- XYZ sha256, each equal to its pin: M4 `22024f20...ccfeef`, R2 `ba4f37a4...3cb45`,
  TS5RR `6d7e96a3...29577`, TS5SS `e4add27b...2a720`. No unexpected line in any block.
- All 15 quote sha256s equal the mission's. `sha256_a` is from the mission's pinned strings,
  `sha256_b` from this extraction; `test_transcription_hashes_are_of_the_quote_bytes` recomputes the
  13 that `case.yaml` carries.

## Requirement 2: case check

`uv run --no-sync eta-rxncat case check tests/e2e/data/cases/nhc-michael-wang2020/case.yaml`:
stdout `known_mismatch_unconfirmed`, stderr `known_mismatch_unconfirmed: L2`, exit 1. Exactly R-1.
Every row of the committed case is `unconfirmed`.

## Requirement 3: M1 and binding

`uv run --no-sync python m1.py <case dir>` (scratch), exit 0:

| Structure | Result |
|---|---|
| M4 | `CC(C)(C)C[C@H]1CCC2=NN(c3ccccc3)/C(=C(O)\C=C\c3ccccc3)N21`; 1 component, neutral, centre atom 5 R; perceived bonds (AddHs order) = SMILES graph, 61 bonds |
| R2 | `Cc1ccc(S(=O)(=O)Nc2ccccc2C(=O)/C=C/c2ccccc2)cc1`; 1 component, neutral; perceived = SMILES graph, 48 bonds |
| TS5RR | H86 bonded to O69 (1.0889 A), not N85 (1.3821); C3-C71 2.2913; elements = M4 + R2 |
| TS5SS | H86 bonded to N85 (1.0329 A), not O69 (1.8391); C3-C71 2.2050; elements = M4 + R2 |

Both plans load and bind offline, `reactant_key` M4 + R2 once each, and each seeds-only pool is the
seed alone (`test_nhc_case.py`: `test_plan_binds_offline_with_seeds_only_and_two_reactants`,
`test_a_seeds_only_pool_is_exactly_the_seed`, passed).

## Requirement 4: PM.json and the CPA proof command

CPA re-derivation, byte-equal. Sources are the paths listed in the committed
`docs/prd/v0.10.1/measurements/PM.json` (`sources[].path`, `<home>` expanded), in that order:

```
python3 tests/e2e/derive_case_pm.py cpa-aza-cope-falcone2021 <15 source result.json> --out <scratch>/cpa_PM.json \
  --structures A-1,TS-1-major,TS-1-minor,B-1 --basis K1=TS-1-major:A-1 --basis K2=B-1:A-1 --gate K1=window --gate K2=window --projection 'd{X}_dagger=TS-1-major:A-1' --projection 'dd{X}_minor_vs_major=TS-1-minor:TS-1-major' --projection 'd{X}_r=B-1:A-1' --solvation ddE_minor_vs_major=TS-1-minor:TS-1-major --drop-non-numeric-distances
```

Derive exit 0, `cmp` exit 0. Output sha256 = committed sha256 =
`c700da16ccf045c579f138a059aa849b8ff4f0bd3fdd266ba3c4b4410e5e8c79`.

NHC (`docs/prd/v0.10.2/measurements/PM.json`, sha256
`cd0fe09836f1de9c859babad28fc914c61cf8a9977330d7a38c6ad379b7f1098`, re-derived byte-equal):

```
python3 tests/e2e/derive_case_pm.py nhc-michael-wang2020 <9 source result.json> --out <path> \
  --structures M4,R2,TS5RR,TS5SS --basis K1=TS5SS:TS5RR --gate K1=sign --projection 'd{X}_dagger=TS5RR:M4,R2' --projection 'dd{X}_ss_vs_rr=TS5SS:TS5RR' --solvation ddE_ss_vs_rr=TS5SS:TS5RR --distances O69-H86,N85-H86,C3-C71 --relaxation TS5RR,TS5SS --pm2-label 'standalone P-RFO (precompute runner, eta `e946532`)'
```

K1 `[0.4871, 3.5476]`; relaxation TS5RR -8.906, TS5SS -4.4412; PM1 ddE ss_vs_rr -1.0611 kcal/mol;
PM1 TS max forces 0.0198 / 0.0212 Eh/bohr; no window (sign gate).

Source sha256s, CPA then NHC:

```
ee99354cbff46c9bdb1d4bc313c367400436eb6f2f36096743ed338f0ab8b758 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2-min-A-1/part1/result.json
d23aa4a460738b79a60df4a73b0a21f36d1f1ae85e06152de1d08c7947bed48b <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2-prfo-TS-1-major/part1/result.json
7eaa92e203864ac708e375c693bbe9840e918abfe73c882881ec70059c008026 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2-prfo-TS-1-major/part2/result.json
a57149c68880b757bd06aea7cb30e119efaa0ce5ae6ec8b0161afe843b45d680 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2-prfo-TS-1-major/part3/result.json
08903bc5deb0e49b94ff612c28388915d33787a1c6a0d92222584a5f4ac32de3 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2-prfo-TS-1-major/part4/result.json
52d2c3c0d37a4e91dc5b594b4e8d1ff17d5bf4cf6eb9894437f4159cf699b4d2 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261203/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm2b-min-B-1/part1/result.json
a25a32444e81ca02e30c3b1cc65571ad0752ef14f5f074490e6109178116e0da <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-gfn2-pm3-sp/part1/result.json
f4d001404bb970c7859407429a33a81dd0a618ba6144d4244eed07d8ad7b6ebf <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm1-A-1/part1/result.json
e58e5b2d72a8e88700823bd3db457c287a1b49ba3f61817805cd2472e3507488 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm1-B-1/part1/result.json
631eb969094b579781a87e68c2372150e0a49ddf76d1cc02ead45abc039ad7b0 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm1-TS-1-major/part1/result.json
bb21219068af791eaa9ef3d2bb830015507b59e4d4a8675486f3d5e3204ceacf <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm1-TS-1-minor/part1/result.json
3bc1f716fbc33d164f4cb7e249e6182242d13d947a9c7a2547a6314f3a904640 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm2-min-A-1/part1/result.json
a95acb401f4211a6d0963c1b19e266b3ed076595c688abc8b5cd419a973bcfa5 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm2-prfo-TS-1-major/part1/result.json
ac94fe2cf637a58e54649e9854182e4f9651b4386fc506241b057884cd9902a5 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261203/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm2b-min-B-1/part1/result.json
c72ccb981407d9d6ddcf7c5751e35d87bfb8c25c6d3e126f35ef498df3004025 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261203/v0.10.1-cpa-aza-cope-falcone2021/v0101-uma-pm2b-prfo-TS-1-minor/part1/result.json

c12b5f55ab1e8338ab995b6e6d1db04659767508c49031eae261c87126aa9b71 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm1-M4/part1/result.json
22a3ec22beb6c4e581ad8efb8abc6e6af17edaf63883538c80bbfe6cf480e060 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm1-R2/part1/result.json
91ba28da68d082b8fbcd7ec1297aa94f30c613ba1124f979d0d750bcb8d7a837 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm1-TS5RR/part1/result.json
24e49cfbb371e45e50820d9c4f5b9ed3993140e5c47004e5f8e1a3a2f50f7676 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm1-TS5SS/part1/result.json
61bc331222382af29cc96d491fb572e4b6d24afed2844e005e274046d4ddd6b1 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm2-min-M4/part1/result.json
7a3bcf64503bd574f4d7df7749bd4bf4794d605235ec2afa905be0b933061432 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm2-min-R2/part1/result.json
6c8432a7900de1f10fc3c88ecd9af437c0da952be53c3d4c9e8867a1d811a646 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm2-prfo-TS5RR/part1/result.json
e2d8892a328d4723a8b7b27fe0ef57d6a867d08e3f168fa30546c8dcc30f2dfd <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-uma-pm2-prfo-TS5SS/part1/result.json
359ef7c254ba3d967c64ac099284c7babc7e0cde7f5196743a6ba0d2d393e948 <home>/.cache/eta-rxncat-tmp/precompute-v010/20261202/v0.10.2-nhc-michael-wang2020/v0102-gfn2-pm3-sp/part1/result.json
```

## Requirement 5: case_ts_review.py

`tests/unit/casestudy/test_nhc_tutorial.py`, on the store its own tutorial run produces:
- `test_every_block_runs_and_the_ts_review_reads_the_run`: rows
  `(TS5RR|TS5SS, uma|gfn2_alpb_toluene)` all `ok` with `start_vs_end`, start and end distances and
  H8's kinetic-energy share; on a copy of the store with the frequency rows deleted, all four rows are
  `mode_unavailable` (no `end` distances).
- `test_a_failed_ts_unit_has_a_row_with_its_reason`: `TS5SS.t1.uma.failed`, `failed_unit`,
  `seed:ts_search_failed:max_steps`.

## Requirements 6-7: tests and suites

Both CPU suites through the host line, each in its own slot with the host check first and blocking:

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job eta-0102-01-<fork> \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> <out> 6 || exit 3; <command>'
```

with `TMPDIR` on disk and `ETA_RXNCAT_XTB` set. Both ran on the tree that became `21edc42`.

| Fork | Command | job exit | Result | Host check |
|---|---|---|---|---|
| extras (`.venv`, numpy 2.4.6) | `uv run --no-sync pytest -q -p no:cacheprovider -rs` | 0 (ended 01:51Z) | 5197 passed, 1 skipped, 256 deselected | HOST FREE, avail 12G |
| no-extras (scratch venv, numpy 2.5.5) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` | 0 (ended 02:06Z) | 5194 passed, 4 skipped, 256 deselected | HOST FREE, avail 12G |

Earlier submits, kept for the record:
- extras, first run: job exit 1; 1 failed, 5194 passed, 1 skipped.
  `test_every_committed_yaml_plan_is_pinned`: the two NHC plans were not pinned. Fixed in this
  slice (`PLAN_SHA256_V0102`: gfn2 `8a2f6c3385699042`, uma `c3690d133d25f577`).
- no-extras, first submit: exit 75 after 3600 s behind another rig's job; not a verdict.

Static checks on the committed files: `uv run --no-sync ruff check .` 0;
`uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` 0;
`uv run --no-sync mypy` 0 (112 files); `python3 tools/publish_scrub.py` 0 (4268 files, 0 violations);
`git diff --cached --name-only` held no PDF.

## Requirement 8: early TJ row body

`<home>/.cache/eta-rxncat-tmp/build-0102-01/early-tj-row.md` (not sent; the lead sends it). Generated
from `case.yaml` and the 12-04 seed-verdict export; asks explicitly for L2 and L4.

## Ledger

- `hyper_codegraph.py index`: run at the start; `--if-stale` after the commit re-indexed
  `3b6d17b -> 21edc42`, exit 0.
- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0; see item 4 below. Net ledger change: none.
- `hypergraph_updater.py --from-diff 3b6d17b --apply --slice OPR.0.10.2.1 --json`: exit 0, once.
  Dirty: casestudy, core, scaffold, species_runner. `lore_stale_candidates`: ADR-0091 (marked stale).

## For the auditor to rule on

1. The lead's note named another PDF as the article; that file is the out-of-scope 2025 paper. The
   article copy whose sha256 equals the mission pin was used.
2. `derive_case_pm.py` has one flag the SPEC does not name, `--drop-non-numeric-distances`. The
   default raises `ValueError` as required; the committed CPA record needs the flag, because some CPA
   records hold error strings that it silently left out.
3. `v0102-gfn2-pm2-prfo-TS5RR` is not a PM source: it has no `MANIFEST.json`, part 1 ended
   `ts_search_failed:wall_time_exceeded` and part 2 has no result.
4. `ensure-node --from-spec` appended `spec/compiled/architecture.yml` to the node's files (the spec
   lists it in `hacf_touches`). v0.10.1 slice 01 removed exactly that from five nodes, so the one
   uncommitted line was reverted with `git checkout -- spec/compiled/architecture.yml`.
5. The hyper-execute step 4 orientation sub-agent was not used; the files were read directly.
6. The Chi 2014 reference carries no title (not verified from a copy). L8's `citation_key` is
   `wang2020`, where the number is printed.
7. `case_ts_review.py` writes one row per TS unit, so a TS has one row at the `uma` level and one at
   the `gfn2_alpb_toluene` refinement level (as `ts_review` does). A planned TS with no unit gets a
   `not_run:<status>` row.
8. K1's description sentence is in the tutorial and `SOURCES.md`; the comparison model of `case.yaml`
   has no description field and `src/` was not to change.
