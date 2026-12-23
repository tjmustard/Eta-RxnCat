---
slice: OPR.0.10.7.6
candidate_sha: 0501844
artifact_type: guard
verdict: PASS
money_evidence: "97 old fixtures: 94 removed, 96 numbers files, 0 scan hits; suites +54 on slice 05 (6384/6247/6244 passed); 3 files kept with their slices"
---

# Slice 06 (OPR.0.10.7.6): old results stop holding geometry

Start `2ba0d40`. Code commit `0501844` (215 files; no `src/` change; nothing pushed). HACF v0.6.18.
Every command ran as a host-line job at 4096 MiB, `--wait-s 3600`, unless it says otherwise.

## 1. The 97 files

| What | Count | Where |
|---|---|---|
| Geometry left, a `<name>.numbers.json` beside it, the old name not reused | 96 (JSON) | `tests/fixtures/v0.3.0` to `v0.9.0` |
| Geometry left, no numbers (an XYZ, `ts1a_n.m062x.xyz`) | 1 | removed |
| Removed (`git rm`) | 94 | the 97 less the 3 kept |
| Kept as an input until its slice | 3 | below |

By release: v0.3.0 4, v0.4.0 3, v0.5.0 8, v0.6.0 4, v0.7.0 15, v0.8.0 41, v0.9.0 22.
The 97 are exactly the 97 files the private guard flags among the 264 files of v0.3.0 to v0.9.0.
Each numbers file holds `numbers_of`: the original name, its sha256, its git blob id, where
geometry was removed, and the script (`tests/e2e/old_numbers.py`). All 96 `original_sha256` equal
the sha256 of the file at the Start sha, taken before any change. No `ACCEPTANCE_RESULT.json`
changed.

Kept as inputs (a test needs the geometry as an input):

| File | Kept until | Read by |
|---|---|---|
| `tests/fixtures/v0.4.0/m1_relaxed.xtb.json`, `m1_relaxed.uma.json` | slice 08 | test_plans, test_plans_e2e8, t3_helpers, t3_inputs, t4_inputs, t4_mapped_helpers, v080_tier4_hf13, five_tier_harness, acceptance_record_v0100 |
| `tests/fixtures/v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json` | slice 07 | ts_fallback_seed_checks (species topology), test_export, test_ts_models, test_v070_stalls (counts) |

Nothing is listed in `tests/withdrawn.sha256` here (slice 10).

### The 18 numbers files and the private scan (lead ruling 11:35Z, 12-23)

18 numbers files hit the private scan: three consecutive numbers of a frequency list read as an
atom row, and the fingerprint set holds eta's own old outputs. In those 18 only, the lists
`frequencies_cm1` and `lowest_frequencies_cm1` are dropped; each carries the note "private scan:
frequency triples match the fingerprint set". `n_imaginary` and `lowest_frequency_cm1` stay as
scalars, and the scalars did not hit. The 18: the four v0.3.0 `e2e5_*`; seven of the eight v0.5.0
`t3_*` (not `t3_ts4a.xtb`); the four v0.6.0 `t4_*`; the v0.8.0 `run_data` of
`kill_resume_mid_job.xtb`, `t4_pruned.xtb` and `t4_unmapped.xtb`. The other 78 keep their lists.
What the tests compare instead: the scalar count of imaginary modes and the lowest frequency; the
full lists are no longer compared in these 18.

Scan result: the guard `text` mode on all 96 numbers files exits 0 (no file reaches 3 matching
rows). Two files each match one row of the Liu set (`v0.8.0/hf13_07.uma/run_data.numbers.json`,
`v0.8.0/t4_pruned.uma/run_data.numbers.json`); that is below the threshold of 3 and is disclosed.
The new scripts, tests, synthetic files and `SOURCES.md` scan the same.

## 2. The measurement and the 25 modules

Hidden-97 run (job `s0107-06-hidden97`, host rc 0): a throwaway clone at `2ba0d40` without the 97
files, SI on: 121 failed, 17 errors, 6152 passed, 3 skipped, 267 deselected, 25 modules (1152 s).
Resolve's run at `2d4e405`: 120 failed, 17 errors, 5767 passed, 4 skipped, 273 deselected, 25
modules. Three differences, ruled by the lead (11:20Z): `test_own_structures_searches` (1) joins;
`test_acceptance_record_v050` goes 8 to 9 failing tests; `test_geometric_worker` (1)
leaves (environmental, out of scope). Both joiners are in scope.

| Module (tests failing before) | Route | Now |
|---|---|---|
| five_tier_harness (37), acceptance_record_v0100 (17) | v0.10.7 fixtures; `read_records` reads the v0.9.0 side by record only; `m1_relaxed` kept | pass |
| reporting (15), node_energies, summary_cli (4) | v0.10.7 pairs (with E and samplers); an E-less copy is made in the test | pass |
| v080_tier4_helpers (10), acceptance_record_v060 (2) | numbers file; heavy RMSD compared, not recomputed | pass |
| plans_e2e8 (10), plans (4), t3_inputs (2), t3_helpers, t4_inputs, t4_mapped_helpers, v080_tier4_hf13 (2) | `m1_relaxed` kept (slice 08) | pass |
| export_forming_window (8), seeds_only_window | v0.10.7 plans; pins re-derived (section 4) | pass |
| acceptance_record_v050 (9) | numbers file `numbers_of` sha256 and blob id | pass |
| views_v090 (2) | a synthetic v0.8.0-shaped run built in the test | pass |
| v070_stalls (3), export, seed_check_models (2), ts_models, ts_fallback_seed_checks (2) | synthetic old-format files plus the kept run record | pass |
| dump_stability | `COUNTS` moved (section 4) | pass |
| own_structures_searches | the old energy is read from the `.numbers.json` (compare, not recompute) | pass |

## 3. Synthetic old-format files (F6)

`tests/data/old_format/make_synthetic.py` writes four files from three- and four-atom toy
molecules whose coordinates are invented: `v0.6.0/synthetic_v060_ensemble.json`,
`v0.7.0/synthetic_v070_ensemble_and_fallback.json`, `synthetic_v070_a.runrecord.json`,
`synthetic_v070_b.runrecord.json`. `SOURCES.md` says they are invented. sha256: `1fb21176f42ab860` ensemble (v0.6.0), `932e9e1ce437be4f`
ensemble and fallback, `c457eee798e9182f` run record a, `7a66d3ca90e972008` run record b (first 16 hex). `tests/unit/test_old_numbers.py`
runs the script again and compares every file byte for byte.

## 4. What is no longer recomputed, per release

- v0.9.0: the byte pins of the export, computed by released v0.10.0 (8 runs); the 8 old plan digests
  (now the 10 v0.10.7 plans); the v0.9.0 plans in the tier delta (the old side reads the records only).
- v0.8.0: the old-shaped reporting and summary tables (now v0.10.7 pairs); the old `run_data` read
  unchanged (now a synthetic v0.8.0-shaped run); the real `t4_pruned` pairs.
- v0.6.0: the heavy-atom RMSD of the seed TS against the old fixture (`compare_pair` writes
  `heavy_rmsd_status: not_recomputed`); old records reserialise (synthetic).
- v0.7.0: the byte reserialisation of 14 old run records (3 remain: 1 real kept, 2 synthetic).
- v0.5.0 and v0.6.0: the promoted-file sha256 is checked through `numbers_of`, not the file.
- The 18 files: the two frequency lists (section 1).

Moved counts and re-derived pins (each with its reason):

- `test_dump_stability` `COUNTS`: `plan.json` 74 to 66, `run_data.json` 27 to 8, `scheduler_run.json`
  89 to 120, `summary.json` 31 to 41. The promotion (`2ba0d40`) moved 74 to 104, 89 to 120, 31 to
  41, and left `run_data.json` at 27; this slice removes 38 old `plan.json` (18 v0.8.0, 20 v0.9.0) and
  19 old `run_data.json` (v0.8.0). Counted from the tree.
- `test_export_forming_window`: the 8 `V090_SHA256` pins are recomputed from today's code on the
  v0.10.7 fixtures (`8f687e85`, `34ba667d`, `f7b7f985`, `d7d2b6f2`, `619f46ae`, `c62056ed`,
  `36170ed3`, `bee754cf`, first 8 hex); they are not the released-v0.10.0 bytes.
- `test_seeds_only_window`: the 10 v0.10.7 `t[1-5].*/plan.json` replace the v0.9.0 digest pins.

## 5. The 11 relabelling examples (D2, TJ: drop them)

`tests/data/ts_h_relabel/` (11 `.xyz` and `SOURCES.md`) is removed. The commit before removal is `2ba0d40`;
sha256 (first 16 hex) of the 11 files there: N_Anti_12 s3 `a45ebad71a84a45c`, s4 `7d6cf6678e937802`,
s7 `736fbb149a30c0f3`, s8 `762d8c51794bb555`, s9 `f20abd9bb83f3cdd`; O_13 s10 `87e60186daa7e522`,
s2 `003e4705d41424c4`, s4 `313436e47f90a0fd`, s6 `b8cdca21e0a50516`, s7 `6eae271cbc657e64`,
s8 `1dacd77864e6f2d1`. `test_h_relabel` goes from 50 to 36 tests. One new test,
`test_two_of_our_n_anti_12_geometries_are_exact`, compares two of our own N_Anti_12 geometries
(v0.10.7): the result is `exact` and `moved == []`. No swap and no geometry by hand.

Coverage lost, by name:

- `test_the_fixtures_are_the_recorded_files` (the 11 sha256s): no longer exists with its files.
- `test_pm11_accepts_and_rejects`: the 3 `h_relabel`, 2 `h_count_differs` and 4 `heavy_bonds_differ`
  cases on O_13 (6 cases) and N_Anti_12 (3 cases), and the O_13 exact case. The rules themselves
  are still checked on invented data by `test_each_reason_is_closed_and_moves_nothing` and
  `test_a_minimum_with_a_swapped_methyl_h_stays_intact`; the real-data cases are not.
- `test_pm11_dedup_and_face_after_relabelling` (O_13 s2, s10, s6): no real-data equivalent remains.
  This is the case most likely to have lost coverage.

## 6. Slice 05's proof, corrected in words

`proof/03-corrections.md` of slice 05 lists five corrections (15 runs ran, not 17; TS_proline_O was a
slow step; `2dced28` holds 260 candidate files, 309 is the `SHA256SUMS` total; host rc 0 for two jobs;
`own_plans.py` rode in `cf1f5c9` too). `01-guard.md` and `02-qa.md` are unedited. `hyper_spec.py lint` of slice 05: `lint: ok`, exit 0. In place:
the CREST `SOURCES.md` "From" column, and the `info.note` of `O_Anti_10.try2_link.json` (a rerun of
`own_plans.py link` on slice 04's store copy is byte-identical to the corrected file).

## 7. Runs and gates

| Command | Result |
|---|---|
| targeted: v0100 and five_tier_harness (job `s0107-06-ft`) | 198 passed, exit 0 |
| targeted: own_structures_searches, old_numbers, dump_stability, v050, plans, plans_e2e8, ts_fallback_seed_checks, t3_inputs, t3_helpers, t4_inputs, t4_mapped_helpers, hf13 (`s0107-06-grp2`) | 679 passed, 19 deselected, exit 0 |
| hidden-kept (`s0107-06-hiddenkept`, the 3 kept files removed, at `0501844`) | 61 failed, 17 errors, 6304 passed, 1 skipped; all in the slice 07 and 08 modules above (file not found for the kept files, or a count that includes the kept record) |
| pytest, SI on (`s0107-06-suite-si`) | 6384 passed, 1 skipped, 267 deselected, exit 0 (slice 05: 6330/1/267; +54) |
| pytest, no SI (`s0107-06-suite-nosi`) | 6247 passed, 138 skipped, 267 deselected, exit 0 (slice 05: 6193/138/267; +54) |
| pytest, no extras, no SI (`s0107-06-suite-noextras`) | 6244 passed, 141 skipped, 267 deselected, exit 0 (slice 05: 6190/141/267; +54) |
| `ruff check .` | All checks passed |
| `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 1775 files already formatted |
| `mypy` | Success: no issues found in 116 source files |
| `hyper_lore.py validate` | ok |

The suites include the untracked `tests/test_hacf_readme.py` (one test above a worktree run).
`test_geometric_worker` (one failing test in resolve's run, none in mine) is environmental and out of
scope (lead, 11:20Z).

## 8. Deviations

- Three files kept as inputs, each with its slice (section 1).
- Pins re-derived from today's code in `test_export_forming_window`; `test_reporting` and
  `test_summary_cli` expectations changed to the v0.10.7 pairs.
- `compare_pair` no longer recomputes the heavy RMSD.
- Synthetic coverage replaces the old real records of v0.6.0 and v0.7.0.
- Two small test runs went outside the line (a 36-test `test_h_relabel` run and one probe).
- Two numbers files match one Liu row each (below the threshold).
