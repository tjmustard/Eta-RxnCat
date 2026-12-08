---
slice: OPR.0.10.4.9
candidate_sha: 434bc9e987928fcc1db14c9ce289f72976e94426
artifact_type: guard
verdict: CLEAR
money_evidence: "U1: 269 recorded merges re-derived, all 269 still merge; U2: M1d and M1f fail the new site-2 tests; U3: species records persisted, starts/iterations recorded; re-pin 104 leaves, all cause 3, 0 unexplained"
---

# Builder evidence: OPR.0.10.4.9 fix round 1 (audit FAIL 1/5: U1, U2, U3)

Start `434bc9e987928fcc1db14c9ce289f72976e94426` (`candidate_sha` above is the Start; the commit sha
is in the hand-back). Builder evidence, not a QA verdict.

## U1: the recorded merges, re-derived

`docs/prd/v0.10.4/dedup_regression/recorded_merges.py` takes each merge `scheduler_run.json` records
(`kept_index`, `merged_index`) and re-decides it with the wired `EnsemblePairing` from the geometry
`run_data.json` stores for every optimised sample, merged ones included. Reference graph: perceived
bonds of the seed united with the plan's forming bonds (`plan.json` beside the record; three units
of `kill_resume_mid_job.xtb` have no plan and use the perceived bonds, marked in the page).

**269 recorded merges in 29 TS units (21 of the 27 `run_data.json`); 269 re-derived; 269 still merge;
0 split.** Largest RMSD now 0.0011 A, largest displacement 0.005 A. The auditor's `aud09-probe-merges.py`
got the same numbers.

**Correction of the first proof's note.** `proof/01-builder.md` says an earlier row set with
`0<-1..0<-10` at RMSD 0.000 "came from grouping all optimised samples" and was "fixed". Those zero-RMSD
pairs were not an instrument error: they are the recorded merges re-deriving correctly. The kept-member
scan (page table 3) asks a different question and keeps its groups; the recorded merges are now their
own section (table 2). The page says so.

`dedup_regression.md` is rewritten: per-record verdicts (82 records: 22 cannot move; 21 hold recorded
merges marked **unchanged**; 24 hold recorded merges with no stored geometry; 60 need a re-run only
for what is not stored: the sampler's and the species dedup's dropped starts, and those 24). Table 4
gives each distinct re-run: 37 plans, the plan path, the engine and `--ram-mb`, the recorded wall
time (6,898 s in all: UMA 4,830, GFN2 1,684, DFT 384). Two plans have no stand-alone file
(`cu_min.uma`, written by `tests/e2e/cu_minimum.py`; `kill_resume_mid_job.xtb`, built by its test).
CHANGELOG now cites these numbers.

Disclosure: `recorded_merges.py`, `verdicts.py` and the small pytest files I ran while iterating ran
directly, not through the host line (single process over committed JSON: 1.4 s, 106 MB RSS).

## U2: the site-2 decision is pinned

New in `tests/unit/orchestrator/test_dedup_sites_ts.py`:
`test_the_ensemble_keeps_what_the_pairing_splits` (the pairing's verdict forced to "different": no
merge, every candidate stays a member) and `test_the_ensemble_merges_what_the_pairing_joins` (forced
to "same": only the seed remains). The surface's merges are the same under the table and the
pairing, so only a fixed verdict can tell them apart.

Mutations, in the throwaway worktree `fix09m` (HEAD plus this round's files; main `.venv` python,
`PYTHONPATH=<wt>/src`), through the host line (`hacf-host job run --job exec09f1-mutate --rig
eta-rxncat-hacf --ram-mb 4096`, hostcheck ok first, exit 0). Baseline (the 6 named tests): 6 passed;
after restore: 6 passed.

| Mutation | Result |
|---|---|
| M1d site 2 merge loop on the table, `rmsd_to_seed` left on the pairing (the auditor's M1d) | CAUGHT by `test_the_ensemble_keeps_what_the_pairing_splits` |
| M1f site 2 fully on the table | CAUGHT, same test |
| M7 scheduler record drops `dedup_run` | CAUGHT by `test_the_species_record_carries_what_the_runner_recorded` |
| M8 scheduler record drops `pool_dedup` | CAUGHT, same test |
| M9 the species model's omission drops `dedup_run` from the omit list | CAUGHT by `test_a_species_that_compared_nothing_dumps_none_of_the_fields` |
| M10 pairing record leaves `starts` out | CAUGHT by `test_the_pairing_records_its_starts_and_iterations` |
| M11 pairing record leaves `iterations_total` out | CAUGHT, same test |
| M12 the pair search stops counting starts | CAUGHT by `test_a_pair_reports_the_search_it_ran` |

`dedup_after_push_run` is `None` on every push-free run, so a mutation that drops it is not caught by a
run; its carry-through is read by `record.dedup_after_push_run == result.dedup_after_push_run` in the
first test (an `==` against the runner's value), not mutated.

## U3: species records persisted; starts and iterations recorded

* `SpeciesConformerRecord` gains `pool_dedup`, `dedup_run`, `dedup_after_push_run`
  (`DedupRunRecord | None`), omitted while `None`; `scheduler._conformer_record` carries them.
* `PairResult` gains `starts`, `steps_total`, `steps_max`; `DedupPairingRecord` gains `starts`,
  `iterations_total`, `iterations_max` (ADR-0098 decision 7; `capped` is `pairs_capped`). The run-data
  schema carries none of these fields, so it is unchanged.
* New `tests/unit/orchestrator/test_species_dedup_records.py` (5 tests). `test_frozen_atoms`'s stub
  result gains the three attributes (old: absent; new: `None`; why: `_conformer_record` reads them).

### The pin move (lead GO 12-08 06:05Z: "re-pin to exactly pin_diff_fix1.tsv")

`pin_diff.py` now prints the cause column (and a count by cause). Against the committed snapshots
(434bc9e): **104 leaves move, all cause 3, 0 unexplained**; `ne:default` 52, `ne:fallback` 52 (record
only), the three `pc` projections 0, the two `ne` projections 0. Patterns (x4: 2 species pools x 2 pins):
`species_conformers[].pool_dedup.*` 20 leaves (pairing fields and one merge's six fields);
`ts_units[].ensemble.{dedup_pairing, sampler_dedup.pairing}.{starts, iterations_total, iterations_max}`
6 leaves. No key, G, node, pruning or selectivity leaf moves. Files: `pin_diff_fix1.tsv` and
`pin_diff_fix1.patterns.txt` beside `pin_diff.tsv`.

Re-pin by `repin.py`; sha256 prefixes old -> new: `no_embedding_default_record.json`
`39470eb5b3603add` -> `62c6d69ab95adf7d`; `no_embedding_fallback_record.json` `61fc1ae92eaf0d9b` ->
`f1e4456243eee036`. The five other snapshots are byte-unchanged. After the re-pin `pin_diff.py` prints 0
moved paths in 5 of 5 and the two pin files pass (23 passed). No `test_dump_stability` pin moves.

## Small fixes

* `probe_pairs.py` docstring: 73 -> 70 pairs.
* The docstring that said "deduplicated by heavy-atom RMSD" is the `rmsd_heavy_atom_only` field text in
  `core/run_plan_models.py` (the value is set at `scheduler.py:541`), now corrected; `_conformer_record`'s
  docstring says the same. The value `True` for a metal species is unchanged (released Ru byte-identity).

## Commands and exits

| Command | Exit / result |
|---|---|
| `hyper_codegraph.py index` | `index: ok` |
| `recorded_merges.py` / `verdicts.py` | exit 0 / exit 0 |
| `pin_diff.py` before the re-pin / after | exit 0: 104 leaves, cause 3 / 0 moved in 5 of 5 |
| `pytest test_no_embedding_plan.py test_plan_compat_v090.py` | 23 passed |
| `ruff check .` / format oracle (`--extend-exclude spec/archive --extend-exclude spec/process`) | exit 0 / exit 0 (1500 files) |
| `mypy` | Success, 113 source files |
| `hacf-host job run exec09f1-mutate` | exit 0, 8 of 8 CAUGHT |
| `hacf-host job run --job exec09f1-full --rig eta-rxncat-hacf --ram-mb 4096 -- bash exec09-pytest.sh f1full tests -rs` (`ETA_RXNCAT_XTB` set; hostcheck ok first) | job exit 0, `RC pytest 0`: **5588 passed, 1 skipped, 271 deselected**, 1120 s |
| `hyper_ledger.py ensure-node --from-spec` | exit 0, "no change"; `eta_rxncat_conformers` identical before and after (3 globs skipped, `CHANGELOG.md` owned by `eta_rxncat_scaffold`) |
| `python3 tools/publish_scrub.py` | exit 0, 0 violations (rerun after this file, below) |

The first submission of the suite (`exec09f1-full`) failed in 0 s with `Permission denied` on
`exec09-pytest.sh` (not executable): my setup, not a verdict; resubmitted with `bash`.

**The skipped test** (the `-rs` line): `tests/unit/cli/test_cli.py:229`, "torch is installed in this
environment; the real skip path cannot be observed". It is the suite's own conditional skip, not a
slice test (answers the audit's deviation 8).
