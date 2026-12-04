---
slice: OPR.0.10.0.5
candidate_sha: 9d14d1d31f692b5fe737bd32d77237191b74f546
artifact_type: guard
verdict: CONCERNING
money_evidence: Tier 5 ran on both engines and proline_N is not handled; the Cu
  TS passes on GFN2 and fails on UMA on the H-C window; Cu minimum not run
---

# Execute proof: OPR.0.10.0.5 heavy run 1 (Tier 5, proline_N, Cu TS)

Builder record, not a QA verdict. `Start` is `793647f`. Step 0 is `3891f06`, committed before any
engine job; the acceptance record is the commit after it. No push, no tag. `<home>` is the home
directory, `<tmp>` the seat's disk scratch.

**Not done:** the Cu TS did not re-locate on UMA (PM4b stop), so the Cu minimum was not run
(requirement 2 unmet on UMA, requirement 3 unmet). Lead ruling 12-04 01:29Z: record it as failed
and finish; the H-C window question goes to TJ, and the fix and Cu reruns go into the CREST
replan, not this slice. **Pending:** the four candidate sets are not yet committed
(requirement 4; section 8).

## 1. Step 0 (requirement 6)

- Code: `ts_fallback.py` pre-relax check now uses `chemistry_check` (admit-only, protected = forming
  atoms and core); an accepted start is relabelled and the identity is recorded on `FallbackAttempt`
  (omitted at defaults). Exact path byte-identical old vs new (sha256 `7e4441700cf92432…`).
- Tests: `test_refinement_reads_the_face_on_the_relabelled_structure`,
  `test_the_fallback_accepts_a_pre_relax_relabel_and_seeds_in_template_labels`,
  `test_the_fallback_still_refuses_an_h_count_change`,
  `test_the_fallback_still_refuses_a_protected_swap[core|forming]`,
  `test_an_exact_pre_relax_leaves_the_record_and_the_seed_start_as_they_were`, two model tests.

| mutant | old tests (793647f) | new tests |
|---|---|---|
| unmutated | | exit 0, 111 passed |
| P1 site reverted | exit 0 (105 passed) | 4 failed |
| P2 no relabel before face/ensemble | exit 0 | 1 failed |
| P3 core_indices dropped | exit 0 | 1 failed |
| P4 attempt record not set | exit 0 | 1 failed |
| M7 refined-face relabel removed | 1 failed | 2 failed |

- Cu plans: `openconf_preset: transition_metal`, max_out uma 4 / gfn2 1. sha256 uma
  `ff8fcae8fddb1cf7` -> `90177e5a51867941`, gfn2 `d59a7ee62b1fdfd0` -> `9e5201a5697312d4`.
- Sampler on the Cu seed: preset transition_metal, seed 42, supplement diene_v1. With the bound
  frozen set (7 atoms `[0,1,78,79,80,81,85]`): no cut 9 samples of 11 generated; max_out 10 -> 8,
  4 -> 2, 1 -> 0. With PM5's 4 atoms `[78,79,80,81]`: no cut 36 of 37; 10 -> 9, 4 -> 3, 1 -> 0.
- Suites after step 0: extras (numpy 2.4.6) 4621 passed, 1 skipped, 248 deselected; no-extras
  (numpy 2.5.5) 4618 passed, 4 skipped, 248 deselected; both exit 0.

## 2. Job lines, exits, walls (requirements 1, 2)

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <4096 gfn2 | 6144 uma> --
bash <slot script>`; the slot runs the host check first, then the command under `timeout` (GFN2 in
the 3G scope, no `--gpu`). All host checks ok; no refusal, no 75, no cap kill.

```
2026-12-04T00:32:53Z s05-t5-gfn2-TS_proline_O job_exit=0 engine_exit=0 wall_s=96
2026-12-04T00:35:47Z s05-t5-gfn2-TS_proline_N job_exit=0 engine_exit=0 wall_s=134
2026-12-04T00:37:33Z s05-t5-gfn2-TS_dma_O job_exit=0 engine_exit=0 wall_s=96
2026-12-04T00:41:32Z s05-t5-gfn2-TS_dma_N job_exit=0 engine_exit=0 wall_s=89
2026-12-04T00:42:28Z s05-t5-gfn2-TS_dma_N14 job_exit=0 engine_exit=0 wall_s=46
2026-12-04T00:42:48Z s05-t5-gfn2-assemble job_exit=0 engine_exit=0 wall_s=0
2026-12-04T00:42:48Z t5.gfn2 finished, assemble job exit 0
2026-12-04T00:46:45Z s05-t5-uma-TS_proline_O job_exit=0 engine_exit=0 wall_s=134
2026-12-04T00:47:48Z s05-t5-uma-TS_proline_N job_exit=0 engine_exit=0 wall_s=43
2026-12-04T00:51:08Z s05-t5-uma-TS_dma_O job_exit=0 engine_exit=0 wall_s=50
2026-12-04T01:02:37Z s05-t5-uma-TS_dma_N job_exit=0 engine_exit=0 wall_s=38
2026-12-04T01:03:48Z s05-t5-uma-TS_dma_N14 job_exit=0 engine_exit=0 wall_s=41
2026-12-04T01:05:19Z s05-t5-uma-assemble job_exit=0 engine_exit=0 wall_s=1
2026-12-04T01:05:19Z t5.uma finished, assemble job exit 0
2026-12-04T01:13:49Z s05-cu-ts-gfn2 job_exit=0 engine_exit=0 wall_s=358
2026-12-04T01:27:41Z s05-cu-ts-uma job_exit=0 engine_exit=0 wall_s=84
```

Tier 5 walls, s: GFN2 TS_proline_O 94.8, TS_proline_N 133.7, TS_dma_O 94.6, TS_dma_N 88.0, TS_dma_N14 44.9; total 456.1 s. UMA TS_proline_O 125.3, TS_proline_N 33.6, TS_dma_O 42.7, TS_dma_N 30.3, TS_dma_N14 33.3; total 265.3 s. Stalls: 0.
Cu TS walls: GFN2 358 s (PM5 projection 1900), UMA 84 s (projection 1870; it stopped at the seed
gate, before openconf).

## 3. Tier 5 (requirement 1)

The harness `tier_delta.json` has an **empty v0.9.0 side** on Tier 5: it compares with
`tests/fixtures/v0.9.0/t5.*`, and none exist. The comparison below is with
`docs/prd/v0.9.0/ACCEPTANCE_RESULT.json`.

- GFN2: every row's status and value equals v0.9.0. No TS computed.
- UMA: every status equals v0.9.0; the only value changes are `dma_gap_negative` and
  `dma_gap_literature`, -6.852704 -> -6.852793 kcal/mol (quasi-RRHO, Grimme, Chem. Eur. J. 2012,
  18, 9955, DOI 10.1002/chem.201200497). No pass became a fail.

GFN2 rows:

| row | status | value |
|---|---|---|
| `t5.dma_O13_ts_gate` | reported | failed |
| `t5.dma_N14p_ts_gate` | reported | failed |
| `t5.dma_gap_negative` | not_computable | None |
| `t5.spectator_rings_intact` | reported | True |
| `t5.dma_gap_literature` | not_computable | None |
| `t5.proline_gap_reported` | not_computable | None |
| `t5.proline_span_reported` | not_computable | None |
| `t5.proline_O_outcome_reported` | reported | failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) |
| `t5.proline_N_outcome_reported` | reported | failed:all_templates_failed (seed:ts_search_failed:max_steps) |
| `t5.N14_outcome_reported` | reported | failed:all_templates_failed (seed:gate_failed:forming_overlap) |
| `t5.wiring_tdi_is_enamine` | not_computable | None |
| `t5.wiring_tdts_is_O_Anti_10` | not_computable | None |
| `t5.wiring_tof_span_positive` | not_computable | None |
| `t5.wiring_tof_sos_positive` | not_computable | None |
| `t5.wiring_dG_rxn_finite` | not_computable | None |
| `t5.summary_written` | pass | True |

UMA rows:

| row | status | value |
|---|---|---|
| `t5.dma_O13_ts_gate` | pass | computed |
| `t5.dma_N14p_ts_gate` | pass | computed |
| `t5.dma_gap_negative` | pass | -6.852792633122294 |
| `t5.spectator_rings_intact` | pass | True |
| `t5.dma_gap_literature` | reported | -6.852792633122294 |
| `t5.proline_gap_reported` | not_computable | None |
| `t5.proline_span_reported` | not_computable | None |
| `t5.proline_O_outcome_reported` | reported | failed:all_templates_failed (seed:ts_search_failed:no_reaction_mode) |
| `t5.proline_N_outcome_reported` | reported | computed@N_Anti_12 |
| `t5.N14_outcome_reported` | reported | computed@N_14 |
| `t5.wiring_tdi_is_enamine` | not_computable | None |
| `t5.wiring_tdts_is_O_Anti_10` | not_computable | None |
| `t5.wiring_tof_span_positive` | not_computable | None |
| `t5.wiring_tof_sos_positive` | not_computable | None |
| `t5.wiring_dG_rxn_finite` | not_computable | None |
| `t5.summary_written` | pass | True |

GFN2 units:

| template | samples by origin | sampler_used | members | seed failure |
|---|---|---|---|---|
| `N_14_prime` | {'seed': 1} | None | none | seed:ts_search_failed:max_steps |
| `N_14` | {'seed': 1} | None | none | seed:gate_failed:forming_overlap |
| `O_13` | {'seed': 1} | None | none | seed:ts_search_failed:max_steps |
| `N_Anti_12` | {'seed': 1} | None | none | seed:ts_search_failed:max_steps |
| `O_Anti_10` | {'seed': 1} | None | none | seed:ts_search_failed:no_reaction_mode |
| `O_Syn_11` | {'seed': 1} | None | none | seed:ts_search_failed:no_reaction_mode |

UMA units:

| template | samples by origin | sampler_used | members | seed failure |
|---|---|---|---|---|
| `N_14_prime` | {'openconf': 1, 'seed': 1} | openconf | openconf:1 |  |
| `N_14` | {'openconf': 1, 'seed': 1} | openconf | seed |  |
| `O_13` | {'openconf': 1, 'seed': 1} | openconf | openconf:1 |  |
| `N_Anti_12` | {'openconf': 1, 'seed': 1} | openconf | openconf:1 |  |
| `O_Anti_10` | {'seed': 1} | None | none | seed:ts_search_failed:no_reaction_mode |
| `O_Syn_11` | {'seed': 1} | None | none | seed:ts_search_failed:no_reaction_mode |

**In Tier 5 openconf added no new TS structure.** On `O_13`, `N_14_prime` and `N_Anti_12` the
`openconf:1` member is the seed's own saddle (RMSD 6e-7 to 1.1e-5 A): the lowest-G merge kept the
openconf index. On `N_14` the sample merged into the seed (6e-5 A). A member list by source alone
would overstate openconf.

## 4. proline_N (requirement 1)

Sent to the lead by queue at 01:06Z, right after UMA Tier 5 (01:05Z) and before the Cu runs; reading
confirmed by the lead at 01:06Z. `proline_n_openconf` = **not_handled**.

| | UMA | GFN2 |
|---|---|---|
| (a) openconf samples | 1 | 0 (seed fails first) |
| (b) distinct, unmerged | 0 | 0 |
| (b') merged | 1 (it absorbed the seed) | 0 |
| members sourced openconf | 1 | 0 |
| (c) O/N gap | not computable (TS_proline_O: no_reaction_mode) | not computable |
| (e) (b) exact / h_relabel | 0 / 0 | 0 / 0 |
| (e) (b') exact / h_relabel | 1 / 0 | 0 / 0 |
| (e) openconf exclusions | none | none |

(d) slice 03 PM1 on `N_Anti_12`, distinct samples at window 10 / 100 / preset's own: rapid 1/4/1;
docking 1/4/1; transition_metal 1/2/2; ensemble, spectroscopic, analogue, macrocycle 1/1/1.

## 5. Cu TS (requirement 2)

Frozen atoms (both engines): 0 face_closure; 1 face_closure; 78, 79, 80, 81 active + face_closure;
85 face_closure. Neither `dedup_capped` nor `provisional` appears in any run output.

- **GFN2: computed.** One imaginary mode, -1315.95 cm-1. openconf generated 11, cut to
  max_out 1, which deduplicated against the seed: 0 searched. Ensemble = the seed alone.
- **UMA: failed**, `all_templates_failed (seed:gate_failed:identity)`. openconf never ran; no
  ensemble and no ts_review row. Offline re-run of `validate_transition_state` on the stored
  frequency row (saved as `gate_diagnosis.json` in the set): one imaginary mode -943.66 cm-1,
  active-core fraction 0.926, forming-stretch overlap 0.544, in phase; **only failure:
  `forming_distance_out_of_window`**: H79-C81 1.578 A < 1.9 (Cu78-C80 2.070 A is inside). H-C has
  no element-pair window (`ts_models.py` leaves X-H to v0.10.5). GFN2 passes because its gate set
  has no distance check; its H79-C81 is 1.520 A. No window, gate, preset or plan was changed.
- Cu minimum: not run. `cu_min.uma.plan.yaml` was not written, so no new pin.

## 6. Phase 3 part (this slice)

1. Tier 5 deltas: section 3. No fixture-changing row status.
2. proline_N: section 4, not handled; TJ places pinned-bounds.
3. Cu TS candidates: GFN2 computed, UMA failed on the H-C window (TJ decision). Cu minimum: none.
4. Cu sampling: the bound 7-atom frozen set leaves 9 distinct poses (36 with 4 atoms). Plans ran as
   pinned (lead ruling): GFN2 searched 0 of them, UMA none. Searching all 9 is a cheap follow-up
   TJ can request.
5. Frozen-atom design: frozen atoms are held in sampling and pre-/graft relaxation, never in P-RFO.
6. TS confirm/reject lines (every gated TS; GFN2 Tier 5 has none, Cu UMA has none). Paths are under
   `tests/candidate_outputs/v0.10.0/` once committed:

| TS id | run directory | imag. cm-1 | pair: d- / d_TS / d+ (A) | xyz, mode file | TJ verdict |
|---|---|---|---|---|---|
| `TS_dma_N.N_14_prime.uma.m1` | `t5.uma/runs/TS_dma_N` | -431.6 | C2-N4 1.876 / 1.792 / 1.709 (forming); C2-C11 2.737 / 2.689 / 2.641 (other); C2-O5 2.544 / 2.496 / 2.448 (other); C3-N4 2.770 / 2.729 / 2.688 (other) | `TS_dma_N.N_14_prime.uma.m1.xyz`, `TS_dma_N.N_14_prime.uma.m1.mode.json` | |
| `TS_dma_N14.N_14.uma.m0` | `t5.uma/runs/TS_dma_N14` | -523.4 | C2-N4 1.820 / 1.725 / 1.631 (forming); C3-N4 2.783 / 2.725 / 2.666 (other); C2-C11 2.494 / 2.449 / 2.404 (other); C2-O5 2.485 / 2.442 / 2.399 (other) | `TS_dma_N14.N_14.uma.m0.xyz`, `TS_dma_N14.N_14.uma.m0.mode.json` | |
| `TS_dma_O.O_13.uma.m1` | `t5.uma/runs/TS_dma_O` | -504.8 | C11-O13 1.774 / 1.694 / 1.614 (forming); C11-N14 2.570 / 2.525 / 2.480 (other); O13-C26 2.533 / 2.496 / 2.459 (other); O13-H29 2.846 / 2.812 / 2.778 (other) | `TS_dma_O.O_13.uma.m1.xyz`, `TS_dma_O.O_13.uma.m1.mode.json` | |
| `TS_proline_N.N_Anti_12.uma.m1` | `t5.uma/runs/TS_proline_N` | -422.8 | C8-N10 1.906 / 1.819 / 1.733 (forming); C8-C12 2.727 / 2.678 / 2.630 (other); C8-O11 2.598 / 2.552 / 2.505 (other); N10-C32 2.774 / 2.730 / 2.687 (other) | `TS_proline_N.N_Anti_12.uma.m1.xyz`, `TS_proline_N.N_Anti_12.uma.m1.mode.json` | |
| `cu_ts.cu_ts.gfn2.m0` | `cu_ts.gfn2` | -1316.0 | Cu78-C80 1.902 / 1.902 / 1.901 (forming); H79-C81 1.574 / 1.520 / 1.465 (forming); H59-H79 2.504 / 2.552 / 2.601 (other); H79-C80 2.559 / 2.520 / 2.480 (other); H79-C82 2.336 / 2.297 / 2.259 (other) | `cu_ts.cu_ts.gfn2.m0.xyz`, `cu_ts.cu_ts.gfn2.m0.mode.json` | |

## 7. Oracles

Final full suites, ruff, format, mypy and scrub: in the hand-back, run on the final tree.

## 8. Candidates (requirement 4): committed by the operator, pending

This seat's writes to `tests/candidate_outputs/` are permission-denied. Lead ruling 12-04 00:44Z:
the operator copies the sets and commits them, verified against this manifest, after the slice.
Nothing is excluded (no environment.json; no home path in any file). The copy commands are in the
hand-back. 85 files:

```
f490ab3da9874d292e5baf20782806d69e0b51897a1539e9bd5c55e8a88437bf  tests/candidate_outputs/v0.10.0/t5.gfn2/assertions.json
948f3c58bbb08f426bf56e48514d7c0dccdb0b6921a830daa74030eb4305803c  tests/candidate_outputs/v0.10.0/t5.gfn2/plan.json
52c49ef75450c0b0edf49b8de455cf664bf2303c89aa6470fae8ac3d0e94123d  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N/command.json
8ff8a3e0ca7d61a61961b6285306f7113b0cc99b549758fee7c2cf27a2960774  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N/plan.json
6b1e3d68ba41819506d813167d8284135965b0a27e21ed0d24c06d7356ce0a52  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N/ts_review.json
8f38a8e04f665f7d7a56e8ec8e2dfa2e6b1d96bef29aa20c6d396a0b58da2fdb  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N14/command.json
d96714c372f55ee49de77f1c043d0b9de4ca05ffafa0128f27887b403164f05e  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N14/plan.json
fb6f99c00ec717393185a9960af9424523b6946dba8d7e40004d40f64a0ee331  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N14/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_N14/ts_review.json
3305b5523892a958d8b2492070d367486460a77d93dbdfcbbc4af6386f4ae118  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_O/command.json
ad989ac3576ea25cf345f7ddb2ab3902592bf0285694fd421c9840afe244f401  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_O/plan.json
561b4b73f55a018f73b9967073829736dbff952c87f3a4c827323658905d1e35  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_O/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_dma_O/ts_review.json
738db9f35352bcce67d9ad310ebc14dc69d6539420a4df5773d864c832be9fe3  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_N/command.json
ce1742a95c096ba31dd174432eb3ad5d1ed84d3f1160a5060c8eacb6cfd9e0e8  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_N/plan.json
31ba3dd3e73b9b67653d1618756ec9270e3798f8aecd91dc1cca0d9d2619562e  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_N/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_N/ts_review.json
559f0fab58490c40d494a86b159c7958820cdbb011df98b4a9751d17d7317a7e  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_O/command.json
948f3c58bbb08f426bf56e48514d7c0dccdb0b6921a830daa74030eb4305803c  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_O/plan.json
6a1526ecb54cc95d1a2f30047bcd94db7bb01d85bf345adbb1692f4a604e2f55  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_O/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.gfn2/runs/TS_proline_O/ts_review.json
6a1526ecb54cc95d1a2f30047bcd94db7bb01d85bf345adbb1692f4a604e2f55  tests/candidate_outputs/v0.10.0/t5.gfn2/scheduler_run.json
7e4c8ebd92c794fdc124415a81612a8571e5ed8c11f339f85230ac87dc7b15c5  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/candidates.csv
5138392d55b8dd7052276a9f027ebfe57ba363f7ff4f05b34d44b33f6bba99be  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/cycles.csv
3bdd6f1458558bb3360d421818188be987b91f5eccb716181e469f90320b8396  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/nodes.csv
0c99925a7bc4fe6cfd233d0fed2c8804f1617eb8a114547fce7bd8fffc058059  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/samplers.csv
17003b6822ac110db969882feb92287d10a6d3b044a1ea5950d67188931bef39  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/selectivity.csv
75f4b6a974339bd09f6b3930ddd2f6bc3375b8be32313030f017fb4b0fa482da  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/summary.json
a8b5041819a762ddc9c68f3f4ab71b96f7aa375998f97b021d00b958e0a8056f  tests/candidate_outputs/v0.10.0/t5.gfn2/summary/topology.csv
8c8e97a16f83edad0d93e041a5fbe974df76091f9c8ec2dc0bfc3bb3e238ae93  tests/candidate_outputs/v0.10.0/t5.gfn2/tier_delta.json
eb9b7f6b34553201f03136848f65d950d17e271342a7ab05a20a1594439a2521  tests/candidate_outputs/v0.10.0/t5.gfn2/walls.json
7f65325db9e2153b286399cecd036793faae5e1a1cf1503939cd8ae782208b66  tests/candidate_outputs/v0.10.0/t5.uma/assertions.json
0c481fdd3ab0c47db5dffd94dd9fbae2474ee621d84789a697caa908081bdd86  tests/candidate_outputs/v0.10.0/t5.uma/plan.json
a28cd4cbf7c1299bc150cff78762e34427a0f620fe6593a9303f9aabd06e10a1  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/TS_dma_N.N_14_prime.uma.m1.mode.json
ab3fa2185de5562691cacc5b88084dc49c0385eb404feaaf50bbb9e7c018e40c  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/TS_dma_N.N_14_prime.uma.m1.xyz
4e4fafa023cf7bf71594acb6b1d81d8f5e6aca86b3e5fdbfd8357dac5fd2facf  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/command.json
dd17e45b6d257216e092349ed338ee590f04a545c5f3025ac33639535ec267db  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/plan.json
8312a5dcd47dd864859aef393972327e0544b827ee5c11e4e30b6eafd7bc5919  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/scheduler_run.json
40d45f86fd2d06d74333ca04994d7f1f56404f99aded3669bd97036c73da168e  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N/ts_review.json
6c59e6b4cf7af0144ffe367a07dbf0e0101f4edb8229fa9129f0a13ad65ef3d4  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/TS_dma_N14.N_14.uma.m0.mode.json
5ef96f6aa98e66525e85c7f1cd1f515fccb0b5458385317059b7941145eab717  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/TS_dma_N14.N_14.uma.m0.xyz
0829071dc50a78b36ce3888bc532eec67a696452a2b0075119c07dd8c6cc4109  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/command.json
ec9a2fb60120daa6cc41c2755ff64379bac63fae5431fd530ecff6074d37b3cc  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/plan.json
d8c7e82dbd0ed7b2c63615df0ae4474c2d1270f77b68412d06a717f771eb2812  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/scheduler_run.json
4ab3dd7d8334dc7a6e9c349b4d8e1d6b7883d5a0b9a573164bff5acb94bcee3b  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_N14/ts_review.json
eec6715810ceffda7f17b30fbadf150bc893ef1ecb2fa49330159961195fc563  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/TS_dma_O.O_13.uma.m1.mode.json
72777bdecf62e8c375a55134964a700cb5a5913b2da5b0ef5d809224ca5df589  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/TS_dma_O.O_13.uma.m1.xyz
d2e66a71df2b58053652704919c5c1770a02259d3ccfd2d8214eab997992df90  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/command.json
27070c88d4f2954690ad897907ba19a5fd2817646c4e72374d6e7504c30ef63b  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/plan.json
a9a68dc28e0bb4ebb4c5d93ced4b6dcefb6f1281c15147871c1f6b193097f133  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/scheduler_run.json
23f337e026d800f088eeed513e873b8b43553095ad09c43406585ee87582b956  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_dma_O/ts_review.json
701c2d28f91f09b175e1b9694aa06e197c500ce4bb092d7a0e0439a79c83d28c  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1.mode.json
639e2605b0a259c9b31e6bdb79e6533f0ac0aef7a7e0af428d364fe6c349caac  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1.xyz
37832ea19591e5be2da15622855901d0c636a234185092955dc7f978ca2c7fdd  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/command.json
a6554a4826a317da2de74523fb26f5e373c2fe034d0a8dbe1f04f8db235c5ef7  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/plan.json
48ac3d308cce2557bbb87e44db8a91aa055c86b2d27154d84ad15e1c3cba20e4  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/scheduler_run.json
90372b7d89e545c38b7f87df64e09230deef42ba1128f9d96dc0a935cf4c1447  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_N/ts_review.json
e0cfe81b11f2d62008f751a72f21338612c966de4a7edff46141358a090a677c  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_O/command.json
0c481fdd3ab0c47db5dffd94dd9fbae2474ee621d84789a697caa908081bdd86  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_O/plan.json
5ab0ea84828b4f296632e3eac53ee8fddb3b3185036145655dcb8277ef1801c1  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_O/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/t5.uma/runs/TS_proline_O/ts_review.json
5ab0ea84828b4f296632e3eac53ee8fddb3b3185036145655dcb8277ef1801c1  tests/candidate_outputs/v0.10.0/t5.uma/scheduler_run.json
7e4c8ebd92c794fdc124415a81612a8571e5ed8c11f339f85230ac87dc7b15c5  tests/candidate_outputs/v0.10.0/t5.uma/summary/candidates.csv
6f718bcfdfb99b22df589340fc57a13176b2920b4aaede1f910a7b78cbf128ff  tests/candidate_outputs/v0.10.0/t5.uma/summary/cycles.csv
98b5fd10e1af792cdb06bb72010a8d7e61732f8fdd45cab57c4467922908e408  tests/candidate_outputs/v0.10.0/t5.uma/summary/nodes.csv
25ad10b8e3dcc6d814e576e79435390eb773f5dfead2138a0f8614fdbd4832d6  tests/candidate_outputs/v0.10.0/t5.uma/summary/samplers.csv
17003b6822ac110db969882feb92287d10a6d3b044a1ea5950d67188931bef39  tests/candidate_outputs/v0.10.0/t5.uma/summary/selectivity.csv
a613fcf4456707d447a94374c8b0b7ceed6e472780b0806d3c5d0b725552d3b8  tests/candidate_outputs/v0.10.0/t5.uma/summary/summary.json
34eaa19eae2b314cc84b0ff4d4343687b21c0f8b15ed6b9849f60acc45215c77  tests/candidate_outputs/v0.10.0/t5.uma/summary/topology.csv
a777e1a6845d81a941e5bce31e8818ec4dded3be07f8110a48f7d60d6ae48b19  tests/candidate_outputs/v0.10.0/t5.uma/tier_delta.json
1859378a302daca332e1e3c471ee96960af94e3d7b2638f5cd0817edee6f3f57  tests/candidate_outputs/v0.10.0/t5.uma/walls.json
ec81be152b16e8da80f00b658a2b66ee3655c74e7b12333212c0cbd20c18a997  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/command.json
078cd046699e86cc34234d213ea820dfaefeaa0eef724b748b438d0e7535c7a1  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/cu_ts.cu_ts.gfn2.m0.mode.json
4ec7f3dc3d71111e8f3f97163d5d6da3b7df058404e1d14d610825c19683bbc2  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/cu_ts.cu_ts.gfn2.m0.xyz
9e5201a5697312d48d003f0181af56c17bd63bfad7c08060d225c77ba05746fb  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/plan.json
0fa53f2d90dbb928f60e101d17bafc2b600f9f2542b07ff18d562fc5ed523f6a  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/run_data.json
b239d5dab5259de8fc83451f386fe361c32302020c93a4643bfd8cbc40878861  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/scheduler_run.json
6af910ea0d8dc4bbc12759acc0d43cf18540e35e2a4c03428bde0c339981a16d  tests/candidate_outputs/v0.10.0/cu_ts.gfn2/ts_review.json
c5518168c3991093e26288c6946bb37b5393b7bb07410543062bcec74070ef89  tests/candidate_outputs/v0.10.0/cu_ts.uma/command.json
4ef8d05513184bdd9a8c4417e245030e535b3eae7603618d0e3aabb56ebd4b20  tests/candidate_outputs/v0.10.0/cu_ts.uma/gate_diagnosis.json
90177e5a51867941951f79a8e6a950cc0737a13cc1d237b1a688630eba69f0dd  tests/candidate_outputs/v0.10.0/cu_ts.uma/plan.json
ad23f3565919da205b844189d2feb8d4ec1bef9732708d3ef2619d6f2dc0ac53  tests/candidate_outputs/v0.10.0/cu_ts.uma/run_data.json
9e44c4588e78936ac37f9b0e307bc3a0d5e939d85e987ebad8af303189a65847  tests/candidate_outputs/v0.10.0/cu_ts.uma/scheduler_run.json
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  tests/candidate_outputs/v0.10.0/cu_ts.uma/ts_review.json
```
