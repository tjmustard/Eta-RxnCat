---
slice: OPR.0.10.7.6
candidate_sha: 3c84c82
artifact_type: guard
verdict: PASS
money_evidence: "fix round 1: withdrawn originals refused, old-layout synthetic files catch M5/M7, samplers check restored; 3 suites pass, hidden-kept failures only in slice 07/08 modules"
---

# Slice 06 (OPR.0.10.7.6), fix round 1 (audit FAIL, iteration 1 of 5)

Base `45b6421`. Fix commit `3c84c82` (tests, synthetic files, the removed-originals list; no `src/`
change). `01-guard.md` is the first round's proof; where this file differs, this file is right.
Every pytest run went through the host line at 4096 MiB (jobs `s0107-06-fx1` to `fx3`, `mutate`,
`fix-si`, `fix-nosi`, `fix-noextras`, `fix-hiddenkept`).

## U1. The removed originals are withdrawn

`tests/e2e/removed_originals.py` lists the 94 removed originals by release (v0.3.0 4, v0.4.0 1,
v0.5.0 8, v0.6.0 4, v0.7.0 14, v0.8.0 41, v0.9.0 22) with the sha256 each had at `2ba0d40`. The
three kept inputs are not listed (`v0.4.0/m1_relaxed.xtb.json`, `m1_relaxed.uma.json`,
`v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json`); they join when slices 07 and 08 remove them.
`acceptance_record_v050.py` and `acceptance_record_v060.py` call `refuse_returned` first in
`promotion_evidence`: an original that is back with those bytes raises `withdrawn original is back`,
so a numbers file can no longer verify a returning original. `stood_for()` stays for reading a
numbers file. The refusal goes by the recorded bytes, not the name, because the record tests write
stand-in files under the old names (a name test would refuse them).

New tests: `test_a_removed_original_that_is_back_is_refused_not_verified` in each script's test
module, and two in `tests/unit/test_old_numbers.py` (all 94 gone with their numbers file naming the
listed sha256; `returned` and `refuse_returned` go by bytes). No `ACCEPTANCE_RESULT.json` changed
(`git diff 2ba0d40 -- '*ACCEPTANCE_RESULT.json'` is empty).

Mutation, both ways (job `s0107-06-mutate`, host rc 0; a throwaway clone of `3c84c82`):
- U1a, the script no longer calls `refuse_returned` (v0.5.0, then v0.6.0): the new test of that script
  fails (1 new failure each), control 0.
- U1b, the refusal goes by name instead of by bytes: 9 new failures (both new tests, and the
  verdict tests that write stand-in files), control 0.

## U2. The synthetic files are old-format files

`tests/data/old_format/make_synthetic.py` now builds plain dictionaries in the old layout and refuses
one the model would change when it writes it back: ensemble `members[]`, `merges[]`, `excluded[]`,
`options`; run record `species[]`, `candidates[].records[]`, `gates[]`, `runs[]` (`samples[]`,
`endpoints[]`, `fallback`, `ensemble`, `validation`) and `selectivity[]`. Key names came from the key
paths of the numbers files; every value is invented (four-atom toy molecules, made-up numbers, sha256
of invented labels). None of the later optional fields is present: that is what makes a file old.
The four files regenerate byte for byte (`test_the_synthetic_files_regenerate_byte_for_byte`), and
the guard `text` scan of the script and the four files exits 0.

Mutation, old and new (job `s0107-06-mutate`; the new clone is at `3c84c82` with the three kept
files deleted, the old one at `2ba0d40`; the test sets are `test_seed_check_models`,
`test_v070_stalls`, `test_export`; the control failures of the new clone, 2 in the files that read
the kept inputs, are subtracted):

| Mutation | New, kept files hidden | Old (`2ba0d40`) |
|---|---|---|
| M5: a member's `bond_motion: null` is not omitted (`selectivity_models.py`) | 4 new failures: `test_old_records_reserialise_byte_equal[v0.6.0]` and `[v0.7.0]`, `test_a_finite_v070_record_reserialises_to_its_bytes` for the two synthetic run records | 18 failures |
| M7: an empty `bond_motion_by_template` is not omitted (`run_data.py`) | 3 new failures: `[v0.7.0]`, and the two synthetic run records in `test_export` | 17 failures |

So old-format reserialisation stays tested once slice 07 removes the kept record. The v0.6.0 ensemble
is caught by M5 through the synthetic file alone.

## U3. Samplers

`test_reporting.py` gets `without_samplers` (the v0.10.7 pairs with the species conformer records
and each ensemble's `sampler_used` removed, as a run before v0.10.0 recorded them) and
`test_a_run_without_samplers_omits_the_table_and_keeps_the_file`: no `samplers` key per run, the
contract still lists the table, `samplers.csv` is a header only, and the unchanged pairs do state
samplers. M1 (`reporting._omit_empty_tables` no longer omits an empty `samplers` table): the new
test fails (1 new failure, control 0). The other items on the list: M2, M3 and M4 were caught on
both sides by the audit; the old-shaped `run_data` read is the synthetic v0.8.0-shaped run
(`test_views_v090`); I found no other check lost the same way.

## Minor items

- Correction to `01-guard.md` section 5 and the first handback: of the 9 non-exact PM11 cases,
  O_13 has **5** (s2, s4, s6, s8, s10) and N_Anti_12 has **4** (s3, s4, s7, s9), not 6 and 3.
- The out-of-line runs: the 36-test `test_h_relabel` run (CPU, python, no engine, no RSS taken) and a
  scan probe, which was not a pytest run: it ran the private-scan guard on copies of one numbers file
  with and without the frequency lists, to find the two keys that made the 18 hits (CPU, a few MB;
  RSS not taken). Neither held geometry in any log.
- The three progress files the audit left are committed with the fix round; fix-round events are
  `executing` (this round) and `executed`.

## Runs

| Command | Result |
|---|---|
| targeted `fx1`, `fx2`, `fx3` (old_numbers, reporting, node_energies, summary_cli, v050, v060, v080 helpers, seed_check_models, v070_stalls, export, ts_models, ts_fallback) | pass; one test bug in my new `test_old_numbers` test fixed (a basename, the one XYZ without a numbers file) |
| `s0107-06-mutate` | exit 0, results above |
| full suite, SI on (`s0107-06-fix-si`) | 6389 passed, 1 skipped, 267 deselected, exit 0 (round 1: 6384) |
| full suite, no SI (`s0107-06-fix-nosi`) | 6252 passed, 138 skipped, 267 deselected, exit 0 (round 1: 6247) |
| full suite, no extras (`s0107-06-fix-noextras`) | 6249 passed, 141 skipped, 267 deselected, exit 0 (round 1: 6244) |
| full suite at `3c84c82` with the three kept inputs deleted, SI on (`s0107-06-fix-hiddenkept`) | 61 failed, 17 errors, 6309 passed, 1 skipped, 267 deselected; host rc 0. The same 61 + 17 as round 1 (6304 passed then; +5 = the new tests). All sit in modules that read the three kept inputs, which slices 07 and 08 remove: `test_five_tier_harness`, `test_acceptance_record_v0100` (17 errors), `test_plans_e2e8`, `test_plans`, `test_v080_tier4_hf13`, `test_t3_inputs`, `test_t4_inputs`, `test_t3_helpers`, `test_t4_mapped_helpers`, `test_ts_fallback_seed_checks` (2), `test_export`, `test_ts_models[v0.4.0-2]`, `test_v070_stalls`. None is a withdrawn-original test. |
| `ruff check .` / `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` / `mypy` | all passed / 1778 files formatted / no issues in 116 source files |
| `hyper_lore.py validate` / `publish_scrub.py check` | ok / 4766 tracked files, 0 violations (rerun after this proof is staged) |
| `hyper_spec.py lint` slices 05 and 06 | ok, ok |
| private guard `range . HEAD 2ba0d40` | exit 0; 146 files in range, 0 unexpected hits |
| `git diff 2ba0d40 HEAD -- src` and `-- '*ACCEPTANCE_RESULT.json'` | both empty |

Updater and ledger: not rerun. No `src/` file moved and no ledger-mapped non-test file moved in this
round; the round 1 `ensure-node` and updater runs stand.
