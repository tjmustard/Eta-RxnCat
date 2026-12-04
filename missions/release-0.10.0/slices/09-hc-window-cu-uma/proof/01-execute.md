---
slice: OPR.0.10.0.9
candidate_sha: 41dcf4ad9ec4c547308e1b1c3e02d31ae92eeb62
artifact_type: guard
verdict: CLEAR
money_evidence: H-C window 1.2-1.9 A pinned; the Cu TS is located on UMA (-943.7
  and -948.8 cm-1) and the Cu minimum has no imaginary mode; candidates
  committed at cfacbb9; suites 4636/4633 exit 0
---


# Execute proof: OPR.0.10.0.9 (H-C forming window, then the Cu UMA TS and the Cu minimum)

Builder record, not a QA verdict. `Start` is `3048a81`. Step 0 is `8e2aa4c`, committed before any
engine job. No push, no tag. `<tmp>` is the seat's disk scratch. All structures here are derived
from openconf's Rowan example; no paper. Free energies are quasi-RRHO: Grimme, Chem. Eur. J. 2012,
18, 9955, DOI 10.1002/chem.201200497.

## 1. Step 0: table, tests, census (requirements 1, 2, 4)

- Table diff (`core/ts_models.py`): `FORMING_DISTANCE_WINDOWS_ANGSTROM` gains
  `("C", "H"): (1.2, 1.9)`, commented with TJ Q-HC1 A, PM12 and ADR-0086; the docstring now says
  X-H pairs other than C-H use the global window. Nothing in `thermo/ts.py`, the gate sets,
  `TSValidationOptions` or a plan changed. The C-N / C-O pending marker is unchanged.
- Tests: `test_pinned_values_need_tjs_reapproval` (C-H the only entry with H),
  `test_the_cu_reference_is_the_measured_h_c_forming_bond` (new),
  `test_each_entry_contains_every_reference_distance_by_a_margin` (Cu H79-C81 1.667 A added),
  `test_the_window_lookup_uses_the_table_else_the_global_default`, `test_h_c_uses_its_table_window`
  (new), `test_the_cu_plans_bonds_look_up_their_own_windows` (new),
  `test_other_pairs_keep_the_global_window` (C-H replaced by H-O).
  `test_pair_window_invariance.py` and `test_export_pair_window.py` are unchanged and green.
- Suites on the step 0 tree: extras (numpy 2.4.6) 4635 passed, 1 skipped, 248 deselected, exit 0;
  no-extras (2.5.5) 4632 passed, 4 skipped, 248 deselected, exit 0. ruff, format --check (excl.
  spec/archive, spec/process), mypy (106 files) and the scrub: 0.

Census (scratch `exec09-census.py`, `exec09-census-plans.py`; CPU): 337 tracked files under
`tests/e2e/data` and `tests/fixtures`, every forming-bond key counted, none unresolved.

| where | C-C | C-N | C-O | C-Cu | C-H |
|---|---|---|---|---|---|
| 56 loadable RunPlan files (occurrences) | 112 | 6 | 6 | 2 | 2 |
| 16 distinct plan digests | 42 | 6 | 6 | 2 | 2 |
| other records (own geometry) | 68 | 0 | 0 | 0 | 0 |
| harness input yaml naming its xyz | 10 | 0 | 0 | 0 | 0 |
| records matched by index set to every committed e2e5 TS xyz | 168 | 0 | 0 | 0 | 0 |

The only C-H forming bonds are H79-C81 of `openconf_cu/cu_ts.{uma,gfn2}.plan.yaml`. No STOP.
C-N, C-O, C-Cu and H-C equal resolve's census; resolve's 28 C-C uses a counting convention I did
not reproduce. `test_dump_stability.py`: every earlier pin unchanged; only the new plan is added.

## 2. Gate diagnosis and slice 05's stores (requirement 3)

`tests/e2e/gate_diagnosis.py` (CLI `--record --store --plan --node --out`; exit 1 if the seed row
cannot be named). It judges the unit's seed sample (index 0, source `seed`), checks the record's
`plan_sha256` against the plan, and applies both member-gate sets. Unit test
`tests/unit/orchestrator/test_gate_diagnosis.py` (10 cases).

On copies of slice 05's kept stores (`<tmp>/s05-run/state/stores/cu`):

| store | H-C entry | passed | reasons | GFN2 core set | full identity set |
|---|---|---|---|---|---|
| UMA | removed | no | forming_distance_out_of_window | pass | fail |
| UMA | present | yes | none | pass | pass |
| GFN2 | removed | no | forming_distance_out_of_window | pass | fail |
| GFN2 | present | yes | none | pass | pass |

UMA without the entry equals the committed `cu_ts.uma.failed_gate` block field for field (all six
keys). H79-C81: UMA 1.5778 A, GFN2 1.5196 A.

## 3. Mutation pins (requirement 4)

Worktree at `3048a81` plus the step 0 files, `PYTHONPATH=<wt>/src`, main `.venv`; "old" is Start's
two window test files. Unmutated: 47 passed.

| mutant | old tests | new tests |
|---|---|---|
| W1 H-C entry removed | exit 0 (33 passed) | 6 failed |
| W2 lower bound 1.1 | 4 failed | 5 failed |
| W3 upper bound 2.0 | 4 failed | 5 failed |
| W4 lookup without the sorted key | 6 failed | 5 failed |
| D1 diagnosis drops a plan forming bond | no Start test | 2 failed |
| D2 diagnosis judges another row | no Start test | 1 failed |

## 4. Heavy jobs (requirements 5, 6)

Each: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb 6144 -- bash
<tmp>/exec09-slot.sh <what> <timeout>`; the slot runs the host check first, then the command under
`timeout`, with `PYTHONFAULTHANDLER=1` and disk `TMPDIR`; no `--gpu`. HEAD at every job `8e2aa4c`.
All host checks ok; no refusal, no 75, no timeout, no cap kill.

```
2026-12-04T04:20:11Z s09-cu-ts     job_exit=0 engine_exit=0 wall_s=442   (timeout 3740)
2026-12-04T04:31:31Z s09-cu-recipe job_exit=0 engine_exit=0 wall_s=35    (timeout 1200)
2026-12-04T04:44:37Z s09-cu-search job_exit=0 engine_exit=0 wall_s=238   (timeout 1200)
```

### Cu TS on UMA: located

- Wall 442 s against PM5's 1870 s projection. Plan sha256 `90177e5a51867941` (checked in-slot).
- Node `cu_ts` computed (template chosen). Frozen atoms 0, 1, 78, 79, 80, 81, 85.
- openconf: 7 generated, cut to `openconf_max_out` 4 (`truncated_by_ff_energy`); 2 searched
  (openconf:2, openconf:3), the others removed by the pre-dedup. openconf:2 excluded
  `pre_relax_failed:CoreDisplacementError`.
- Members by origin: seed 1, openconf 1. No merges. Stalls 0.

| member | source | imag. cm-1 | G (Eh) | rel. G (kcal/mol) | weight |
|---|---|---|---|---|---|
| 0 | seed | -943.67 | -4215.500461 | +2.45 | 0.016 |
| 2 | openconf:3 | -948.84 | -4215.504361 | 0.00 | 0.984 |

openconf found a TS conformer 2.45 kcal/mol below the seed's, with the same forming distances.

- `gate_diagnosis.json` (seed row): one imaginary mode -943.67 cm-1, active-core fraction 0.926,
  overlap 0.544, in phase, H79-C81 1.5778 A in [1.2, 1.9] (`element_pair`), Cu78-C80 2.0696 A in
  [1.9, 2.9] (`default`); passed under both gate sets.
- `ts_review` (CPU) ran on the record and store before the hand-over.

### Cu minimum (R14b): computed

- Recipe from the lowest-G member (openconf:3, -948.84 cm-1), 0.10 A to the reactant side:
  **0 imaginary modes**, no bond lost or gained against the displaced graph. H79-C81: TS 1.579,
  displaced 1.689, minimum 2.667 A.
- `cu_min.uma.plan.yaml` committed and pinned `2fa6d9756daebf0b`.
- openconf species search on UMA: node `cu_min` computed, 9 samples after pre-dedup, 0 failures,
  6 members, 0 dropped, ensemble G -4215.525484 Eh. Member rel. G (kcal/mol): 0.00, 0.09, 0.33,
  1.79, 3.79, 2.58.

## 5. Acceptance record and candidates (requirement 7)

- Slice 05's accroot copied to `<tmp>/s09-run/accroot`; `cu_ts.uma` replaced, `cu_min.uma` added;
  `acceptance_record_v0100.py` run twice, byte-equal, exit 0. Script unchanged.
- Diff against the committed file: `cu_ts.uma`, `cu_min` and their `inputs` only. `tiers`,
  `proline_n_openconf` and `cu_ts.gfn2` are identical. The `inputs` entry for
  `cu_ts.uma/gate_diagnosis.json` is gone: the script reads that file only for a TS not located.
- Candidates: 13 files (`cu_ts.uma` 10, `cu_min.uma` 3), manifest `<tmp>/s09-run/derived/
  MANIFEST.sha256`; every record input matches it; no home path in any file. No `git rm` line: all
  six names of slice 05's set exist in the new set. The operator's commit and its check are in the
  final section.

## 6. Phase 3 part (requirement 8; slice 06 assembles TJ's row)

TS confirm/reject lines (from `ts_review`; pairs are 0-based, d- / d(TS) / d+ along the mode, A):

| TS id | imag. cm-1 | forming pairs | other pairs | xyz, mode file (in `cu_ts.uma/`) | identity | TJ verdict |
|---|---|---|---|---|---|---|
| `cu_ts.cu_ts.uma.m0` | -943.7 | Cu78-C80 2.072 / 2.070 / 2.067; H79-C81 1.633 / 1.578 / 1.523 | H59-H79 2.437 / 2.481 / 2.526; H79-C80 2.600 / 2.561 / 2.523; H79-C82 2.300 / 2.261 / 2.223 | `cu_ts.cu_ts.uma.m0.xyz`, `cu_ts.cu_ts.uma.m0.mode.json` | exact | |
| `cu_ts.cu_ts.uma.m2` | -948.8 | Cu78-C80 2.072 / 2.070 / 2.068; H79-C81 1.634 / 1.579 / 1.525 | H59-H79 2.451 / 2.496 / 2.541; H79-C82 2.317 / 2.278 / 2.239; H79-C80 2.606 / 2.567 / 2.529 | `cu_ts.cu_ts.uma.m2.xyz`, `cu_ts.cu_ts.uma.m2.mode.json` | exact | |

Cu minimum: computed (section 4), 6 conformers; no TJ confirm/reject line (not a TS).

H-C window check (PM12, mission NOTES "H-C window check (replan 5)"; cited, not re-derived):

- 7 good TSs list a forming H-C bond, at 1.2695-1.4351 A, all inside 1.2-1.9. The Cu TS is 1.667 A
  (eSEN seed), 1.578 A (UMA), 1.520 A (GFN2). The one H-C outside is a TJ "bad" (2.07 A).
  **No outlier.**
- The 5 NHC TS5RR/TS5SS TSs list no forming bond; they form C3-C71 (2.18-2.37 A) and relay H86
  between O69 and N85, so none has a forming H-C bond.
- L1_R paper-SI (1.2695 A, not committed) is 0.07 A above the lower bound, under ADR-0077's 0.10 A
  rule; TJ's ruling is needed when a release commits it (ADR-0086).

## 7. Candidate commit and work commit

- Candidates **committed by the operator at `cfacbb9`**. Checked from tree metadata and scratch
  copies, no candidate opened (`<tmp>/exec09-verify.py cfacbb9`, exit 0): 12 changed paths, all in
  the manifest; every blob id equals `git hash-object` of the manifest's source, whose sha256
  matches; `cu_ts.uma/plan.json` (not in the diff) holds the same blob. The commit's footer names
  `claude-opus-5-5`, where the hand-over message named this seat's model.
- `41dcf4a`: `cu_min.uma.plan.yaml`, its pin, and `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`.

`git show --stat cfacbb9` (all under `tests/candidate_outputs/v0.10.0/`):

```
 cu_min.uma/cu_min.json                 | 596 +
 cu_min.uma/species/run_data.json       |   1 +
 cu_min.uma/species/scheduler_run.json  |   1 +
 cu_ts.uma/command.json                 |   2 +-
 cu_ts.uma/cu_ts.cu_ts.uma.m0.mode.json |   1 +
 cu_ts.uma/cu_ts.cu_ts.uma.m0.xyz       |  97 +
 cu_ts.uma/cu_ts.cu_ts.uma.m2.mode.json |   1 +
 cu_ts.uma/cu_ts.cu_ts.uma.m2.xyz       |  97 +
 cu_ts.uma/gate_diagnosis.json          |  61 +-
 cu_ts.uma/run_data.json                |   2 +-
 cu_ts.uma/scheduler_run.json           |   2 +-
 cu_ts.uma/ts_review.json               | 161 +-
 12 files changed, 1007 insertions(+), 15 deletions(-)
```

## 8. Final checks, records and deviations

- Full suites through the host line (jobs `exec0100-09-final-{extras,noextras}`, `--ram-mb 4096`):
  extras (numpy 2.4.6) 4636 passed, 1 skipped, 248 deselected at `41dcf4a`, exit 0; no-extras
  (2.5.5) 4633 passed, 4 skipped, 248 deselected at `a6d239a`, exit 0. `a6d239a` is resolve's
  replan 6 (specs and lore only), committed between the two forks.
- ruff check, ruff format --check, mypy (106 files), `tools/publish_scrub.py` (3506 files, 0
  violations): exit 0.
- `hyper_codegraph.py index` exit 0. `ensure-node --from-spec` exit 2 (no `node_id` in the spec;
  nothing written). `hypergraph_updater.py --from-diff 3048a81 --apply` once, exit 0: dirty
  `eta_rxncat_core`, `_scaffold`, `_species_runner`, `_thermo` plus blast radius. It marked PROPOSED
  ADR-0086, 0087 and 0088 stale (`impact`); 0087 and 0088 are in range because `Start..HEAD` holds
  replan 6. Its `unmapped` list holds replan 6's files, the candidates, this slice's mission files
  and untracked files; no source file.

For the auditor:

1. The `ACCEPTANCE_RESULT.json` input for `cu_ts.uma/gate_diagnosis.json` is dropped, where the SPEC
   says the script keeps reading and citing the file. The script reads it only for a TS not located;
   the script is unchanged.
2. The census C-C count differs from resolve's (section 1).
3. `test_pair_window_invariance.py` and `test_export_pair_window.py` needed no edit.
4. Step 0's suites ran on the working tree that was then committed unchanged as `8e2aa4c`.
5. The `executing` progress detail was rewritten once before any commit: its first text held a queue
   id and the scrub refused it.
6. The post-TS scratch script crashed after `ts_review` on a stray print; the line was removed and the
   script rerun (exit 0). No engine job was rerun.
