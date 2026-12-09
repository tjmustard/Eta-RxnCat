---
slice: OPR.0.10.4.6
candidate_sha: 80d0796116d72ca4dcbe9145e58ac5f6ce5edbe6
artifact_type: guard
verdict: CLEAR
money_evidence: "proof addendum for the audit's contract: job table, records,
  offline checks, candidate manifests, NHC scan table, provenance, cache and
  initial_mode tables; gates exit 0; no recompute"
---

# Proof addendum: OPR.0.10.4.6, fix round 1 (the audit's proof contract)

This addendum answers the audit FAIL iteration 1 (proof contract only; the auditor recomputed every number and they hold). No recompute, no heavy job, no candidate, record or source change. Every figure below was read from scratch files or the job logs; scratch is `<scratch>/s06/`. Every ΔG cites Grimme, S. *Chem. Eur. J.* **2012**, 18, 9955.

**SR-3 disclosure:** commit `b1674e7` committed the candidates together with the Phase 3 body, the acceptance records and the first proof, not alone. It stays as committed (no rewrite).

## 1. Job table (every job through the line)

`ram-mb` is the job's declaration (the projection the admission used). Over-budget rule (lead ruling 12-08 19:32Z): the stop rule is cgroup `memory.peak` or summed Pss above the declared value; max RSS of the time wrapper and the tree-summed smaps Rss (double-counts copy-on-write pages in forked workers) are disclosure only.

| job | `job run` line (last attempt) | attempts / exits | wall | timeout (s) | max RSS (MiB) | cgroup `memory.peak` (MiB) | summed Pss peak (MiB) | over declared? |
|---|---|---|---|---|---|---|---|---|
| `v0104-s06-ru-ens` | `job run --job v0104-s06-ru-ens --rig eta-rxncat-hacf --ram-mb 7936` (2026-12-08T09:00:55Z) | 1 / 1 | 2:10:02 | 15600 | 5,290 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-ru-ens-before` | `job run --job v0104-s06-ru-ens-before --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-08T22:05:46Z) | 1 / 1 | 2:16:15 | 15600 | 5,287 | 6,128 | 3267 | no |
| `v0104-s06-nhc-ens` | `job run --job v0104-s06-nhc-ens --rig eta-rxncat-hacf --ram-mb 7936` (2026-12-08T18:26:27Z) | 1 / 0 | 1:45:39 | 23800 | 6,821 | 8,515 | n/a | YES: cgroup 8,515 > 7936 |
| `v0104-s06-nhc-ens-before` | `job run --job v0104-s06-nhc-ens-before --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-08T20:16:42Z) | 1 / 1 | 1:43:39 | 23800 | 6,665 | 7,472 | n/a | no |
| `v0104-s06-cpa-ens` | `job run --job v0104-s06-cpa-ens --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-09T00:27:59Z) | 1 / 1 | 57:15.23 | 12000 | 5,258 | 6,052 | 3250 | no |
| `v0104-s06-cpa-diag` | `job run --job v0104-s06-cpa-diag --rig eta-rxncat-hacf --ram-mb 9216` (line from cpa-diag-job.sh (the log has no echo of it)) | 0 / 0 | 15:31.04 | 3000 | 808 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-cpa-rerun` | `job run --job v0104-s06-cpa-rerun --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-09T04:12:47Z) | 1 / 64 | 15:09.48 | 5400 | 811 | 1,142 | 649 | no |
| `v0104-s06-cpa-rerun2` | `job run --job v0104-s06-cpa-rerun2 --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-09T04:34:32Z) | 1 / 0 | 15:30.96 | 5400 | 797 | 2,237 | 433 | no |
| `v0104-s06-cpa-rerun3` | `job run --job v0104-s06-cpa-rerun3 --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-09T07:27:40Z) | 1 / 0 | 34:04.56 | 9000 | 5,374 | 5,684 | 5288 | no |
| `v0104-s06-nhc-rerun` | `job run --job v0104-s06-nhc-rerun --rig eta-rxncat-hacf --ram-mb 9216` (2026-12-09T04:13:07Z) | 1 / 0 | 16:14.64 | 5400 | 457 | 1,075 | 328 | no |
| `v0104-s06-gap-ru` | `job run --job v0104-s06-gap-ru --rig eta-rxncat-hacf --ram-mb 4096` (2026-12-09T00:22:27Z) | 4 / 75,75,75,0 | 8:28.69 | - | 128 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-gap-nhc` | `job run --job v0104-s06-gap-nhc --rig eta-rxncat-hacf --ram-mb 4096` (2026-12-09T00:22:23Z) | 4 / 75,75,75,0 | 15:31.68 | - | 120 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-gap-cpa` | `job run --job v0104-s06-gap-cpa --rig eta-rxncat-hacf --ram-mb 4096` (2026-12-09T08:35:22Z) | 1 / 0 | 16:51.49 | - | 112 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-cpa-replay-old-major` | `job run --job v0104-s06-cpa-replay-old-major --rig eta-rxncat-hacf --ram-mb 2048` (2026-12-09T09:40:18Z) | 1 / 0 | 5:17.77 | 3000 | 501 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-cpa-replay-old-minor` | `job run --job v0104-s06-cpa-replay-old-minor --rig eta-rxncat-hacf --ram-mb 2048` (2026-12-09T09:48:27Z) | 1 / 124 | 1:00:00 | 3600 | 483 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-oracle-real` | `job run --job v0104-s06-oracle-real --rig eta-rxncat-hacf --ram-mb 2048` (line from oracle-line.sh) | 0 / 0 | see log | 3600 | n/a (see replay/ oracle/ .time files) | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-gates-static` | `job run --job v0104-s06-gates-static --rig eta-rxncat-hacf --ram-mb 4096` (2026-12-09T11:48:12Z) | 1 / 0 | 19:44.59 | 5400 | 2,685 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |
| `v0104-s06-gates-nosi` | `job run --job v0104-s06-gates-nosi --rig eta-rxncat-hacf --ram-mb 4096` (2026-12-09T12:07:58Z) | 1 / 0 | 18:54.27 | 5400 | 2,699 | n/a | n/a | n/a (no cgroup or Pss reading in this job's log) |

The `cpa-diag` job is the diagnostic that located the CPA pick defect (run, then v1 killed: `v0104-s06-cpa-diag-v1-killed.log`); its `diag.sh` result was a diagnosis, not a candidate input. Exit meanings: `ru-ens`, `ru-ens-before`, `nhc-ens-before`, `cpa-ens` exit 1 = the case test's own result (a red junit from unconfirmed or failed rows, not a setup failure); `cpa-rerun` exit 64 = my would-compute guard (nothing computed, never resubmitted); the gap jobs exited 75 three times (host busy, resubmitted) then 0; `cpa-replay-old-minor` exit 124 = my own 3600 s timeout (bounded result); `gates-static` pytest exit 1 = the scrub test (fixed, see proof 01).

**`v0104-s06-nhc-ens` (the NHC after job): declared 7936 MiB, cgroup `memory.peak` 8,928,387,072 B = 8,515 MiB: over its declaration by 579 MiB.** That was the T15 stop-and-report (a cap overrun, reported to the lead, not retried larger on my own). The lead's ruling (12-08 19:32Z): UMA jobs run at `--ram-mb 9216` from then on; the stop rule is cgroup `memory.peak` or summed Pss over the declared value; tree peak is disclosure only, because it double-counts copy-on-write pages in forked workers. Every later UMA job (`ru-ens-before`, `nhc-ens-before`, `cpa-ens`, reruns) declared 9216 and stayed under it (largest cgroup peak among them 7,472 MiB, `nhc-ens-before`).

**The bare-process replay slip.** The old-code CPA replays were first started as bare processes (`cpa-replay.sh` from about 08:37Z, `cpa-replay-major.sh` from about 09:37Z), outside `hacf-host.py job run`. The lead caught it at 09:39Z; I stopped both (the first had run about 62 minutes, the major-only one about 2 minutes) and resubmitted them through the line (`v0104-s06-cpa-replay-old-major`, `-minor`). The bare runs' partial output was discarded (the major `.time` file deleted); the through-the-line results are the ones used.

**Attestations.** CPA: the computation is the first job's (`v0104-s06-cpa-ens`, the run record `scheduler_run.json` of that job's stores for the seeds, the CREST block and every stage not re-searched); the scoring is the rerun's (`cpa-rerun3`: the 20 re-searches, their frequencies and single points on the original store, with every other stage a cache hit; section 6). Ru: the candidate is the first job's computation re-exported with the case section (`bundle_with_case.py`, which asserts `scheduler_run.json` byte-unchanged); no Ru stage was recomputed after the export. NHC: the computation is `nhc-ens`'s; the numeric candidate files are the cached `nhc-rerun`'s scoring.

## 2. Start → end records (14 files in `s06/records/`)

| file | written (UTC) | sha256 |
|---|---|---|
| `records/cpa-rerun-minima-records.json` | 2026-12-09T08:35:32Z | `8dbc2276cbfa5e5ab272d45a31bd89a1a0d1faa63e509cca5025c0f4947e29bc` |
| `records/cpa-rerun-start-end-records.json` | 2026-12-09T08:35:32Z | `264c06dd0f9444d47109b7b146db60d9a1ccc5f9b658672c4f845c299e9dfed5` |
| `records/nhc-after-minima-records.json` | 2026-12-08T20:17:08Z | `98cff6027363b473c49429a34776c44c996d87a71d89eb241082f4731aca14cd` |
| `records/nhc-after-start-end-records.json` | 2026-12-08T20:17:01Z | `4de50bb73a9117264691c6bd184c894c86eb7313e77ca280bd980383f797c72b` |
| `records/nhc-before-minima-records.json` | 2026-12-08T22:05:36Z | `ba21f661ad5780f81d7276fece98b4922376e00b3141703bcc9dfc5a4a784a31` |
| `records/nhc-before-start-end-records.json` | 2026-12-08T22:05:32Z | `a443b2046afae6e31416109b8d8fe7386d0e8e0741e3c79575e7f318d5483241` |
| `records/nhc-rerun-minima-records.json` | 2026-12-09T08:35:32Z | `c99ae2403cbc697645c880b0578876a3416b92e66a667bcbd44f1b0157f494af` |
| `records/nhc-rerun-start-end-records.json` | 2026-12-09T08:35:32Z | `6238749fdcc3a2b45a1acbf016fe9d65e079ed15db45133c77a347c1d469f030` |
| `records/ru-after-minima-records.json` | 2026-12-08T13:44:09Z | `d536701c3e0f719e54911e96cbcff7ff8817543f61f2eae18f40448d894478e0` |
| `records/ru-after-start-end-records.json` | 2026-12-08T11:46:42Z | `342f29e38ef8ba720bb8297da4d40c027545f5bdaf3ccb951d86a3f316d416e1` |
| `records/ru-before-minima-records.json` | 2026-12-09T01:20:48Z | `833849945528f28e2964192816ab6d4a72b62f8a447cfae6074a665937b71f4f` |
| `records/ru-before-start-end-records.json` | 2026-12-09T01:20:48Z | `5d5ab564a384dc1d73d6b7a3af9df6ecccb8eae1a79f4198ff07fe9e0d163c0a` |

## 3. Offline checks

| script (scratch) | sha256 |
|---|---|
| `window_gap.py` | `5e5df5e282b78e16758a111f95fc987d5eef5a70cc01a5ad57c13c7f3bb837ae` |
| `per_ts_table.py` | `4caeb0dfa74408cd14dfeae944baa7acdc7f1a5c6ac23025726f2b34665fbb2f` |
| `write_records.py` | `3d24bdb9425a6a9ebe91d00d68d9289e3ac78e931eeba171dd2ad4bde8d812e3` |
| `write_minima_records.py` | `75caf1e6502b83fe45e3b8ad24f04cde65e1e4cbdba1aff8e33fbeefb957f5f4` |
| `scan_nhc_fp.py` | `c26dfab5bb34c84b104ff4746d9a37696b23d804dae13442fc8e46be057ff894` |
| `ru_replay.py` | `38a87b26088ad799a87aa040b318763cbd4097b33e9b934fad2d8a2d70a26039` |
| `oracle_real.py` | `0c4f571106c747e26c13c21452aa0987b4e98758c0f7d9f35ef9f7333468aabb` |
| `rerun_cached3.py` | `3935ef4065491cf22d207e47157e038ce08e4dd1cfac49d70e7d507201fc651f` |
| `bundle_with_case.py` | `c60e6a84aa9d88970176021a9bf504f47c431e2bcf7b30261d051e0856750b27` |
| `assemble_cand.py` | `e0ac96bc2af0f3f60296efac6c79d47bf050e6616c7a3e6efa625f28ca5cde5d` |
| `body_members.py` | `fc88e24a6e979b30e5737ccbbd5f86e3b916ca1aa1156a4d84325e4a63b86ad5` |
| `ee_review_export.py` | `1ee060de5a9e555b9852742632833940e68ae33a13b03ce359d6d59611b461ef` |
| `identity_copy.py` | `e7a5b514f16486ad44b54b4bd793b25dccf67044853ac2ce870f5fb9c6c0ce03` |
| `make_body.py` | `4bfe3ca6768f7fb8887c84214d1021761915d8ac4ead2a85181e305b524ad1fa` |
| `make_proof2.py` | `9b00d61b8bb70c16006168911d2b14e04729dcb0b19f1af5426975e81515540e` |

Commands and exits (through the line unless stated): `window_gap.py` per case (`gap-ru` exit 0, `gap-nhc` exit 0, `gap-cpa` exit 0; largest re-ranking Ru 2.993, NHC 4.769, CPA 3.344 kcal/mol, limit 6.72); `write_records.py` and `write_minima_records.py` per run (the 14 files above); `per_ts_table.py` exit 0 (`checks/per-ts-table.json`); `ru_replay.py` replays and the CPA replays (exits in section 5).

**Identity re-checks (failures / records checked):**

| file | result |
|---|---|
| `checks/cpa-rerun-identity-recheck.json` | failures 0 / members checked 14; disagreements 0 |
| `checks/nhc-identity-recheck.json` | failures 0 / members checked 4; disagreements 0 |
| `checks/nhc-rerun-identity-recheck.json` | failures 0 / members checked 4; disagreements 0 |
| `checks/ru-identity-recheck.json` | failures 0 / members checked 8; disagreements 0 |

**Q-I3 (Ru, the old rule):** 27 judged, 6 breaks (all on TS_cis, listed in the Phase 3 body 3.1); ruled "B: report with a note" (TJ Q-I3-R, 12-08 15:06Z).

## 4. Candidates

Per case: file count and the sha256 of the sorted `<path>:<sha256 of file>` list (the manifest digest). Repo files were hashed in place (git blob ids equal the staged ones).

| candidate | files | manifest digest (sha256) |
|---|---|---|
| `ru-metathesis-martinez2022.uma-ens` | 39 | `229bee1db160993bfa73996e199fc5486f5773c295bde4282a604fcdc5cfcde6` |
| `cpa-aza-cope-falcone2021.uma-ens` | 50 | `8d394f4cba29ebdc5b9ceedcfdf64764fd070641ca169109e1e07713a75734a9` |
| `nhc-michael-wang2020.uma-ens` | 15 | `38267df4da7db7506205c1a2a75764a568f64bceeb7f8fc424a37ef3434e8372` |

NHC candidate files (numeric only; sha256 each):

- `case_comparison.json` `c433334702f255f9eb292f3fa1b8b09a0e6e2aaf0bdada84260be80d29b0f2d6`
- `comparison.csv` `b60c758291e985e9e151ee8ffa8d6eec8f7d055cff052b13253b56cbc6594d93`
- `junit.xml` `fd21d157d8a14244f285cef180f983f4ddbfd87195db00da13bd30fc039101e5`
- `scheduler_run.json` `ec2a93480801829124a7ac2575774d69744a7ea2a3052f269e70ae550b99fccf`
- `summary/candidates.csv` `7e4c8ebd92c794fdc124415a81612a8571e5ed8c11f339f85230ac87dc7b15c5`
- `summary/cycles.csv` `9e05f457ab54671b801f318774ac7f3c1fc91f0bae4d8e5a85f04f115536b23b`
- `summary/ensemble.csv` `b803ad1d4283fbf05a2a9d0e869376fbfa3898e1786e883ee1c21a805fbba59a`
- `summary/identity.csv` `5ebb7d1841f005a7502baa3c175cf76b31065b8d7aefe87827e82b19388dd66a`
- `summary/node_energies.csv` `d0fcc26a695c61f04d331c74c652fffa02a4150b84233f253abdc4ec95fea7e8`
- `summary/nodes.csv` `5cc9ae4b8f51edc2a6fecde09580fae13fc3fe65c4dc0d9a332d7da77a175199`
- `summary/samplers.csv` `6e672cb8b19f180a990f0ae4d8d75662e307f56f2b1ef63444ffe2b070fd427b`
- `summary/selectivity.csv` `ad0f3a490ffda93617a31cb56ede24e1d5c92824d78ac65460226a2b78587b7a`
- `summary/summary.json` `02cfd8371ea7bb57e402480cc1b0208bb117ecda145e39fafe8df73e6f4397e8`
- `summary/topology.csv` `79d5a4b446f40c336fb380c5991a8c7d7aada6111c422acf67bd4e9af787b496`
- `ts_review/ts_review.json` `2a80e66ac4dbda351b4ebf312e8a9953c379c53d99c9cc022496f853a48cad39`

- Review bundle manifest `ru-metathesis-martinez2022`: 7 files listed, 0 mismatches (`MANIFEST.sha256` checked against the files).
- Review bundle manifest `cpa-aza-cope-falcone2021`: 7 files listed, 0 mismatches (`MANIFEST.sha256` checked against the files).

Recorder: `tests/e2e/acceptance_record_case.py --case <case> --version 0.10.4 --plans uma-ens --bundle-plan uma-ens ... docs/prd/v0.10.4/ensemble/ACCEPTANCE_RESULT.<case>.json` on the scratch candidate directories (the exact ensemble command lines were not saved to a script; the identity records' lines are in `identity_record.sh`, same program, `--plans uma` / `uma-gate`). Outputs (`rec-<case>.out`): each `wrote ACCEPTANCE_RESULT.<case>.json; stall_count 0`. NHC needed `ETA_RXNCAT_SI_DIR` (a first attempt without it refused `si_not_supplied`), and all three first attempts refused "the bundle has no case section of this case" until `bundle_with_case.py` rebuilt the bundles with the case section.

**NHC coordinate-fingerprint scan** (`scan_nhc_fp.py`; a hit = at least 3 distinct fingerprint triples; fingerprint 251,106 triples from the 18 SI xyz files plus the NHC stores for the final scan, 441,444 for the first):

| file | hits | committed |
|---|---|---|
| `cand/nhc-michael-wang2020.uma-ens/ts_review/TS5RR.t1.gfn2_alpb_toluene.m5.xyz` | 104 | **no** (never staged; local only) |
| `cand/nhc-michael-wang2020.uma-ens/review/run_data.json` | 157814 | **no** (never staged; local only) |
| 15 numeric NHC candidate files (first scan, `checks/nhc-fp-scan-cand.out`) | 0 | yes (the 15 numeric files) |
| the 15 staged NHC candidate files + proof 01 (final scan, 16 files) | 0 | yes |
| `PHASE3_BODY.md`, 6 acceptance records, `per-ts-table.json`, `oracle-real.json` (9 files) | 0 | yes (the first three kinds; the two json files are scratch) |
| positive control: SI `TS5SS.xyz` | 104 | n/a (control) |

## 5. Dedup and oracle provenance

- **Before jobs:** code `a8513add8c1c4ec75de292a0a4c946238e4e9a30` (slice 09's Start; `0b472df` before the cutover) in the throwaway worktree `<scratch>/s06/wt-a8513ad` (removed by its literal path at close) with slice 13's memory patch; store root `<scratch>/s06/v0104-s06-ru-ens-before-run` and the NHC one beside it, a fresh store each; `job run --job v0104-s06-ru-ens-before --rig eta-rxncat-hacf --ram-mb 9216`, `v0104-s06-nhc-ens-before ... --ram-mb 9216` (section 1 has the lines, exits, walls and memory).
- **Replay scripts:** `ru_replay.py` (sha256 in section 3) runs `search_ts_samples` on the stored CREST block with the old code (`PYTHONPATH=<scratch>/s06/wt-a8513ad/src`) and the head code; commands in `v0104-s06-cpa-replay-old-{major,minor}.inner.sh` (through the line, `--ram-mb 2048`, `timeout 3000`/`3600`). Results: `replay/cpa-before-major-a8513ad.json` exit 0 (16 = 16 distinct starts, same searched set, 52 = 52 merges); `-minor` exit 124 (bounded, user CPU 3,054 s); head `replay/cpa-head-473e4c5.json` and the Ru and NHC replays as in the body 6.2.
- **Oracle:** `oracle_real.py` through the line (`v0104-s06-oracle-real`, `--ram-mb 2048`), `timeout 3600` per case; `ETA_RXNCAT_IRMSD=<home>/.local/share/eta-rxncat/oracles/irmsd-0.2.0/bin/irmsd`, sha256 of that entry-point file `8a7f0df2fd15746a807a81133e2afb9ecafeb19238c4ce321e12f87f92c78294`; commands `irmsd compare --inversion off a.xyz b.xyz` per pair (the harness `tests/oracle/oracle_tools.py::irmsd_value`); exits: cpa 0, nhc 0, ru 0; 60 pairs, 0 non-zero iRMSD exits; stderr discarded unread, the venv never opened. A first submission exited 1 in about a second (my script read `unit['ensemble']['samples']`; fixed to `unit['samples']`).

## 6. Cache proof (`cpa-rerun3`) and the initial_mode table

Run record `run_summary`: engine_calls 219, cache_hits 36, task_counts {'cached': 18, 'computed': 6}. Store gets by stage kind (`store_gets.json`, 313 gets):

| stage kind | hits | misses |
|---|---|---|
| conformer_search | 4 | 0 |
| constrained_preopt | 49 | 0 |
| frequency | 87 | 20 |
| geometry_opt | 16 | 0 |
| single_point | 2 | 9 |
| ts_conformer_search | 2 | 0 |
| ts_opt | 104 | 20 |

The 20 `ts_opt` misses are the 20 re-search keys (10 per pathway, starts 1–10), the `frequency` misses are their 20 frequencies, the 9 `single_point` misses are the GFN2 single points of the new geometries; both seeds' `ts_opt` and `frequency` are hits. Any other miss kind would have exited 64 (the guard).

**Per-member initial_mode, all 20 re-searches** (stored `ts_opt` payloads; the same table is in the Phase 3 body):

| pathway | start | source | steps | converged | rule | n_negative | forming_overlap_followed | forming_overlap_best | followed eigenvalue (Eh/Bohr²) | disposition |
|---|---|---|---|---|---|---|---|---|---|---|
| major | 1 | crest:0 | 4 | True | single_negative | 1 | 0.569 | 0.569 | -0.01851 | merged |
| major | 2 | crest:10 | 6 | True | single_negative | 1 | 0.569 | 0.569 | -0.01850 | kept |
| major | 3 | crest:11 | 2 | True | single_negative | 1 | 0.568 | 0.568 | -0.01848 | kept |
| major | 4 | crest:12 | 2 | True | single_negative | 1 | 0.568 | 0.568 | -0.01851 | merged |
| major | 5 | crest:19 | 2 | True | single_negative | 1 | 0.569 | 0.569 | -0.01857 | merged |
| major | 6 | crest:24 | 8 | True | single_negative | 1 | 0.569 | 0.569 | -0.01856 | merged |
| major | 7 | crest:31 | 15 | True | single_negative | 1 | 0.567 | 0.567 | -0.01841 | merged |
| major | 8 | crest:34 | 15 | True | single_negative | 1 | 0.567 | 0.567 | -0.01839 | kept |
| major | 9 | crest:38 | 5 | True | single_negative | 1 | 0.569 | 0.569 | -0.01851 | merged |
| major | 10 | crest:47 | 18 | True | single_negative | 1 | 0.566 | 0.566 | -0.01838 | kept |
| minor | 1 | crest:0 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01745 | kept |
| minor | 2 | crest:1 | 3 | True | single_negative | 1 | 0.742 | 0.742 | -0.01753 | kept |
| minor | 3 | crest:3 | 5 | True | single_negative | 1 | 0.743 | 0.743 | -0.01757 | kept |
| minor | 4 | crest:4 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01758 | merged |
| minor | 5 | crest:5 | 4 | True | single_negative | 1 | 0.744 | 0.744 | -0.01750 | merged |
| minor | 6 | crest:6 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01756 | merged |
| minor | 7 | crest:7 | 40 | True | single_negative | 1 | 0.747 | 0.747 | -0.01983 | kept |
| minor | 8 | crest:9 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01748 | kept |
| minor | 9 | crest:10 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01756 | merged |
| minor | 10 | crest:11 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01754 | merged |


## 7. Gates for this round (source unchanged; no full suite rerun)

Through the line, `v0104-s06-fix1-fixgates` (`--ram-mb 4096`, `job run` exit 0, 2026-12-09T13:27:55Z): `ruff check .` exit 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0; `pytest tests/unit/test_publish_scrub.py` 144 passed, exit 0. Also: `tools/publish_scrub.py check` after this proof was written: 4,858 tracked files, 0 violations; `hyper_spec.py lint` on the slice: ok; NHC fingerprint scan of `PHASE3_BODY.md` and proofs 01 and 02: 0 hits, the positive control (SI `TS5SS.xyz`) 104 hits (`fix1-scan.out`).
