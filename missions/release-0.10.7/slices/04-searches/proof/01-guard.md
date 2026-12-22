---
slice: OPR.0.10.7.4
candidate_sha: ccedb8a
artifact_type: guard
verdict: CLEAR
money_evidence: "11 TSs found (TS3a and the recovered O_Anti_10 after TJ's answers), 2 grafts converged, 49 candidates sha-equal; O_13 dropped by TJ, dimethyltetrazine a flagged exception; both suite states pass against slice 03 plus 88 new tests"
---


# Slice 04 builder evidence

Start `4543f49`. The slice stopped at TJ's call on 2026-12-21 and resumed on 2026-12-22 after TJ's
answers (see "Resume after TJ's answers"). The four decisions were: O_13 (dropped), dimethyltetrazine
and TS3a (accept as a flagged exception, search TS3a), O_Anti_10 (count the recovered saddle), and
the 2 h GPU limit (accepted). No file under `src/` changed. Nothing was pushed. `<scratch>` is the
builder's scratch directory; the run folder is `<scratch>/s04/run`, outside the repository. No
coordinate, distance or atom row from an old file is printed here.

## Commits, in order

1. `bcb003c` (C1): `tests/e2e/own_structures.py`, `tests/unit/test_own_structures_searches.py`,
   and `test_own_structures.py` importing `RESULT_RULES` from the script. Committed 07:14Z on 12-21,
   before the first engine run (07:15Z). ADR-0112 is CANON (TJ's approval is recorded in the
   slice 03 evidence).
2. `9d0d83a` test: the `--other-methyl` remedy (a lead deviation, added after the first engine run).
3. `b6667fd` test: a try with no verdict is recorded with its reason (engine failure or held).
4. `65117b8` docs: 25 records, numbers and sha256 only.
5. `cc76688` candidates, alone, 43 files.
6. `9d324df`, `a813294`, `7ee27d2`: the proof to the stop, O_13 dropped, the stored O_Anti_10 saddle judged.
7. `90a288d` the TS3a record; `7454662` its 3 candidate files, alone.
8. `cc107cc` the O_Anti_10 record (recovered saddle counts); `ccedb8a` its 3 candidate files, alone.
9. The close-out commit (this file, NOTES, progress).

## Lead deviations and disclosures (dated, for the auditor)

- **12-21 06:36Z, disclosure.** While inspecting plan structure I printed about 150 characters of
  the old TS1a_n template node from an old plan file (about three digits of one old coordinate row).
  I told the lead at once. It was never an input or a comparison. From then on I read plan and model
  structure only from code or by listing keys. Same weight as ADR-0112 gives the architect's read.
- **12-21 07:14Z, `--gpu`.** Every UMA job was submitted with `--gpu` (the line books the GPU lane).
  Mission SR-2 and ruling M-e say no `--gpu`; the lead kept it as a named lead deviation.
- **12-21 07:19Z, 16384 MiB.** `mol2` peaked 14769 MB over its 14336 reservation, so our rig ran
  alone until 12-28 07:16Z. Every UMA job then reserved 16384 MiB. `search1b` peaked 15037 MB, under it.
- **12-21 07:16Z, option B.** After dimethyltetrazine kept an imaginary mode, the lead ruled one more
  remedy (turn the other methyl 60 degrees, relax, frequencies). It failed too: three results below.
- **12-21 09:5xZ, the 11 searches go ahead** while dimethyltetrazine goes to TJ (SPEC line 86 by
  analogy). `search1` was submitted, then stopped within 24 s before any search wrote output
  (peak 10665 MB, exit 143, my kill); resubmitted as `search1b`.
- **12-21 12:3xZ, O_Anti_10 rerun once.** A stall is an engine failure, not a miss. It stalled again.
- **`mol3` withdrawn** before it started and resubmitted as `mol3b`.
- **`RECIPE.md` unchanged** (lead 06:16Z). Its dangling "See section 8" stays; the rules live once in
  `RESULT_RULES`, and a test pins them one to one to the RECIPE.md section 3 table.
- **The optimizer cannot continue from a last geometry.** Non-convergence raises
  `OptimizationFailedError` with no geometry, so the SPEC's "continue once for 200 more" was never
  possible. Both grafts converged, so it did not arise.
- **bis_cf3_tetrazine counts only by eta's own imaginary-mode cut-off.** Attempt 2 reports a lowest
  frequency of -19.1 cm-1 and n_imaginary 0; attempt 1 was -24.5 cm-1 (one imaginary) and the 60-degree
  turn fixed it. TJ should know it sits close to the cut-off.

## The host line (every job)

Kit 0.6.18. `wait` = queue wait, `held` = run time, `peak` = peak RSS (host log).

| job | reserve MiB | lane | waited s | held s | peak MB | exit |
|---|---|---|---|---|---|---|
| s0107-04-t1 | 4096 | cpu | 2413 | 1.5 | 143 | 1 (rule-name reader bug, fixed) |
| s0107-04-t2 | 4096 | cpu | 422 | 3.3 | 149 | 1 (15 test bugs, fixed) |
| s0107-04-t3 | 4096 | cpu | 60 | 3.6 | 148 | 0 (281 passed) |
| s0107-04-mol2 | 14336 | gpu | 20 | 42.5 | 14769 (over budget) | 4 (dimethyltetrazine) |
| s0107-04-relax1 | 4096 | cpu | 607 | 111.4 | 316 | 0 (12 GFN2 first starts) |
| s0107-04-mol3b | 16384 | gpu | 3450 | 185.3 | 10705 | 0 (8 molecules) |
| s0107-04-t4 | 4096 | cpu | 2513 | 3.6 | 148 | 0 (282 passed) |
| s0107-04-molB | 16384 | gpu | 2910 | 23.8 | 10557 | 4 (option B failed) |
| s0107-04-search1 | 16384 | gpu | 1103 | 24.1 | 10665 | 143 (stopped by me) |
| s0107-04-search1b | 16384 | gpu | 3148 | 670.1 | 15037 | 0 (11 searches, each exit 0) |
| s0107-04-batch2 | 16384 | gpu | 2077 | 5527.8 | 13900 | 0 (see steps) |
| s0107-04-batch3 | 16384 | gpu | 3120 | 2880.3 | 10726 | 0 job, search exit 124 |
| s0107-04-t5 | 4096 | cpu | 0 | 5.1 | 145 | 0 (283 passed) |
| s0107-04-ts3a-t1 (12-22) | 16384 | gpu | - | 41.9 | 14143 | 0 (TS3a try 1 found) |
| s0107-04-a10-barrier2 (12-22) | 4096 | cpu | - | 1.3 | 139 | 0 (no engine call) |
| s0107-04-uma-tet (12-22) | 16384 | gpu | - | 25.7 | 13455 | 0 (UMA Hessians of the two tetrazines) |
| s0107-04-rec2, -recover (12-22) | 4096 | cpu | - | 0.4, 0.8 | 41, 103 | 0 (records, candidates, the recovered saddle) |
| s0107-04-suites2 (12-22) | 4096 | gpu | - | 108.2 (stopped by me, exit 143, to add O_Anti_10 first), 2619.1 | 1713, 2817 | 143, 0 (gates and the with-SI and without-SI suites) |
| s0107-04-noextras (12-22) | 4096 | cpu | - | 1068.1 | 1671 | 0 (no extras, no SI) |

Exit 75 or 3 only occurred as a resubmit (t4 once, batch3 once); never a verdict.
**GPU-lane time held: 9354 s, 2.60 h** (mol2 42.5, mol3b 185.3, molB 23.8, search1 24.1,
search1b 670.1, batch2 5527.8, batch3 2880.3). Almost all of it is the two O_Anti_10 stalls
(2920 s and 2880 s) and the O_Syn_11 second try (2438 s), mostly at 0% GPU. The slice's 2 h GPU stop
has passed; TJ accepted it on 12-22 (2.60 h against 2 h; 0.99 h without the two stalls). (My row to the
lead said 2.29 h from the three long searches alone; the lane total is the number above.)
**Resume round, 12-22 (lead's budget 1.5 h): GPU-lane time held 2795 s, 0.78 h**: ts3a-t1 41.9,
uma-tet 25.7, and the two suites2 runs 108.2 + 2619.1, because the suite job was booked with `--gpu`
(the with-extras suite needs the GPU); the TS3a search and the tetrazine Hessians took 68 s. Slice total
12149 s, 3.37 h. No stall in the resume round.

## The 23 (no coordinate; step 3 judged by R15 from the records)

Overlap is `-` for every row: the seed starts carry no forming-stretch overlap check
(`seed_checks` off). "dE" is our G (or dG-dagger for TS4a) minus the old stored result, reported
after the choice; more than 0.1 kcal/mol is MARKED for TJ; N_14 and O_Syn_11 are not compared.

| name | tries | result | freq cm-1 | forming A | rule | dE kcal/mol | marked |
|---|---|---|---|---|---|---|---|
| TS1a_n | 1:found | found | -453.2 | 2.29, 2.28 | counts | -0.00 | no |
| TS1a_x | 1:found | found | -444.1 | 2.31, 2.36 | counts | -0.00 | no |
| TS1b_n | 1:found | found | -577.2 | 2.21, 2.21 | counts | -0.00 | no |
| TS1b_x | 1:found | found | -553.4 | 2.21, 2.26 | counts | +0.00 | no |
| TS3a | 1:found (12-22) | found (dimethyltetrazine is a flagged exception) | -461.1 | 2.19, 2.22 | counts | not compared (no stored node energy) | - |
| TS4a | 1:found | found | -315.1 | 2.30, 2.31 | counts | -3.05 | MARKED |
| O_13 | 1:miss, 2:miss | stop (nine: must STOP); dropped by TJ 12-21 | - | - | - | - | - |
| N_14_prime | 1:found | found | -403.6 | 1.83 | counts | +5.78 | MARKED |
| N_14 | 1:found | found | -363.5 | 1.81 | counts | not compared | - |
| N_Anti_12 | 1:found | found | -396.3 | 1.86 | counts, proton ok | +4.17 | MARKED |
| O_Anti_10 | 1:miss, 2:engine failure, saddle recovered | found (recovered; TJ counted it 12-22; expected miss) | -343.5 | 1.98 | counts, proton ok | not compared (no stored node energy) | - |
| O_Syn_11 | 1:miss, 2:found | found (expected miss) | -218.5 | 2.00 | counts, proton ok | not compared | - |

Eight TSs found on try 1; O_Syn_11 found on try 2 after 2438 s; TS3a found on try 1 on 12-22; O_Anti_10's
recovered saddle counts (TJ, 12-22): eleven are found in all. O_13 is dropped; none is left open.
The O_Anti_10 free energy is eta's `ts_thermochemistry` replayed on the stored Hessian (plan thermo
block): dG-dagger 29.14 kcal/mol at 1 M (reactants from the N_Anti_12 run's same two molecules); the
same replay on O_Syn_11's store gives its recorded G and 25.59 exactly.
Molecules (step 1; frequency of the last attempt): cyclopentadiene 341.2, dimethoxybutadiene 73.6,
bis_cf3_tetrazine -19.1 (see above), cyclopropene 602.3, cyclobutene 316.2, proline_enamine 43.1,
dimethylamine_enamine 131.7, nitrosobenzene 98.4, P1a_n 307.4, P1b_x 190.2: all meet the four
conditions. **dimethyltetrazine FAILED** (counts false): attempt 1 -31.9 cm-1 (-374.98205729 Eh),
attempt 2 after turning the moving methyl 60 degrees -30.7 cm-1 (-374.98205709), attempt 3 (option B,
the other methyl) -31.8 cm-1 (-374.98205728): same energy within 2e-7 Eh, same soft mode.

### The two O_Anti_10 stall dumps (eta frames only)

Both runs, SIGABRT with `PYTHONFAULTHANDLER=1` (first by me, second by its 48-minute timer, exit 124),
show the same stack, innermost first: `optimize/worker_client._read` <- `_receive` <- `_turn` <-
`_exchange` <- `run` <- `optimize/geometric_impl._run` <- `minimize` <- `mapping/relax.
relax_constrained_core` <- `orchestrator/ts_ensemble.run` (line 626) <- `run_ts_ensemble_detailed`
<- `scheduler.run_ts_node` <- `run_opt` <- `phase_a` <- `run_plan` <- `own_structures.search_start`.
CPU time was 3.5 min in 48 min, GPU at 0%. O_Syn_11 try 2 also ran 2438 s with low GPU and then
succeeded, so a slow run is not always a stall.

## The two grafts (TS1b_n from our TS1a_n and our cyclobutene; core atoms 1, 2, 3, 5 held; max 200)

| engine | steps | converged | pure graft sha256 | relaxed sha256 |
|---|---|---|---|---|
| gfn2 | 20 | yes | `97cfc21b2b8a5c2f37d355eee063c3cfe856e0b4faf8c5d6582fafc9aaf131e8` | `b43c161407defd373ceec7b7a34a76e506b1125bc03a3ae548bde8b30c196ece` |
| uma | 19 | yes | same pure graft | `2062f2bdc19723f7de2612efce222c493ca3947687cb3623ea685ae23e14f74c` |

Lists sha256 `b08d7960651ce04bc1dc4f40673f3a08e2e8da3ec2591da9ffd30a31f0c3661d`.

## Scans (private guard, no coordinate printed)

Fingerprints: Liu 179 files / 132 ids / 71697 atom rows; Cheong 59 / 56 / 56623; Paton 4 / 4 / 220;
CPA 36 / 31 / 136937; 23 paper files for the distance scan. `text` over all 48 xyz in the run
folder: exit 0, 0 hits in atom rows and 0 near the paper files. `text` over the 18 mode files:
exit 0, 0 hits. `text` over the 25 records: 0 hits. Range scan `HEAD 4543f49`: 75 files, tree 4208
files judged, unexpected hits 0, exit 0.

## The candidates (commit `cc76688`, alone, after the code)

43 files, none read by this seat: the relaxed molecules (11, including the failed dimethyltetrazine),
the nine found TSs' `result.xyz` and `result.mode.json` (eight first tries plus O_Syn_11), their relaxed
starts (the first start of the 11 TSs that were searched, plus the second start of O_Syn_11), and the two
grafts. `SHA256SUMS` stays in the run folder with 43 lines; all 43 candidate sha256s equal it
(mismatch 0, extra 0). The relaxed first starts of O_13 and O_Anti_10 are in it for slice 05. Nothing was
promoted.

After TJ's answers, 6 more files (commits `7454662` and `ccedb8a`, each alone, none read by this seat):
TS3a's result, mode and relaxed start, and O_Anti_10's recovered result, mode and relaxed second start.
`SHA256SUMS` in the run folder now has 49 lines; all 49 candidate sha256s equal it (mismatch 0, by hash only).
Nothing was promoted.

Resume round scans: `text` on the 6 TS3a files and the 4 new O_Anti_10 files (result.xyz, result.mode.json,
judge.json, the record), the decision page, and the two tetrazine mode files: exit 0, 0 hits in atom rows and
0 near the paper files.

## Gates

Final (HEAD `ccedb8a`, job `s0107-04-suites2`, log `<scratch>/s04/suites2.log`): ruff check "All checks
passed!" exit 0; ruff format oracle exit 0; mypy "no issues found in 116 source files" exit 0;
`publish_scrub.py check` exit 0; full suite with the SI: **6319 passed, 1 skipped, 267 deselected**,
exit 0 (slice 03: 6231 / 1 / 267, plus 88 new tests = 6319); no extras, no SI (slice 03's no-extras
venv, `env -u ETA_RXNCAT_SI_DIR`, job `s0107-04-noextras`): **6179 passed, 141 skipped, 267 deselected**,
exit 0 (slice 03: 6091 / 141 / 267, plus 88 = 6179). Both totals equal slice 03 plus the 88 new tests.
My first no-SI run used the main venv (torch present): 6182 / 138 / 267, exit 0; it is not the
comparable state, and I list it so the three extra torch-gated tests are not a surprise.

Earlier gates (before the stop):

- Unit tests through the host line: `s0107-04-t5`, 283 passed, exit 0 (195 slice 03 plus 88 new).
- ruff check: "All checks passed". ruff format oracle with `--extend-exclude spec/archive
  --extend-exclude spec/process`: "1766 files already formatted". mypy: "Success: no issues found
  in 116 source files". `hyper_lore.py validate`: ok. `hyper_spec.py lint` of the slice: ok.
  `hyper_stories.py --mission missions/release-0.10.7 --require`: "every story is covered".
  `publish_scrub.py`: 4208 tracked files, 0 violations. I read these from the printed result lines;
  the exit codes were not captured by the shell wrapper (all printed success lines).
- (Before the stop the full suites were not run; they were run at the close, above.)
- Ledger: `ensure-node --from-spec` wrote `eta_rxncat_species_runner` with one file added,
  `tests/e2e/own_structures.py`; five globs from `hacf_touches` were skipped by the tool.

## Resume after TJ's answers (2026-12-22)

| Step | Command (host line; `--gpu` and 16384 MiB for UMA) | Exit |
|---|---|---|
| TS3a try 1 | `own_structures.py search --ts TS3a --try 1`, 48-min abort timer | 0, 42 s, found, -461.1 cm-1, forming 2.19 and 2.22 A |
| O_Anti_10 barrier | replay of eta's `ts_thermochemistry` on the stored Hessian, CPU, no engine call | 0, dG-dagger 29.14 kcal/mol |
| UMA tetrazine Hessians | one process, both molecules | 0, 26 s |
| the recovered saddle into the run folder | CPU, judge and thermochemistry, then `records` and `candidates` | 0 |

- TS3a: one imaginary mode, eta's gates pass, the slice's judge counts it. eta gives no barrier (the reactant
  fails the minimum rule); the 18.3 kcal/mol above is information only.
- UMA's own Hessian at eta's stored structures: dimethyltetrazine lowest -31.8 cm-1 (92% hydrogen, a methyl
  twist), next +23.4 (100% hydrogen); bis_cf3_tetrazine -19.1 (69% ring N) and -14.0 (99% F, a CF3 twist).
- O_Anti_10: both stored points are one saddle; the chosen point is the lower free energy (index 1,
  G -879.1331072589 Eh). The record keeps the engine failure of the two stalled runs inside the try.
  The replay method was checked on O_Syn_11's store (its recorded G and 25.59 kcal/mol, exactly).
- The order of events was: the lead's relay of TJ's O_Anti_10 answer read "A = count it" while the page's "A"
  was "not found"; I computed the barrier but did not count it until the lead relayed TJ's confirmation
  ("A meant count the recovered saddle", 2026-12-22). A first suites run was stopped by me (exit 143,
  108 s) before it finished so the suites would run once with O_Anti_10 included.

## Residue

- Decided 2026-12-21 (TJ, via the lead): **O_13 is dropped from this release's tests.** Reason, TJ's words:
  "It likely needs DFT level of theory to capture this TS." The Phase 3 page says: not found from our
  own starts; likely needs DFT-level theory. No more O_13 searches.
- Lead deviation, 2026-12-21 (ruled after the stall): O_Anti_10's try 2 had converged two stationary
  points and cached their Hessians before it hung. Judged on the CPU with no engine call, by eta's
  `validate_transition_state` (defaults) and the slice's `judge_member`: both are the same saddle
  (one imaginary mode, -343.5 cm-1, forming overlap 0.755, forming bond 1-19 at 1.984 A, in phase),
  both pass the eta gate, the SMILES bond check, the proton rule (H 18 bonded to atom 20, 1.67 A from
  atom 17) and the recipe's rule; the private scan found 0 hits. The SPEC has no rule for a point
  recovered from a hung run, so TJ decided: **counted** on 2026-12-22 (below).
- Decided 2026-12-22 (TJ, via the lead): dimethyltetrazine accepted as a flagged exception and TS3a
  searched; O_Anti_10's recovered saddle counts (TJ: "A meant count the recovered saddle"); the 2 h GPU
  limit accepted after the fact (2.60 h; 0.99 h without the two stalls). A decision page with the
  structures, modes and trajectories was built outside git (2026-12-21, rebuilt 2026-12-22).
- Flagged for the Phase 3 page: dimethyltetrazine counts=false (UMA's lowest mode -31.8 cm-1, 92% hydrogen
  motion, a methyl twist; eta's cut-off is -20); bis_cf3_tetrazine counts at -19.1; TS3a has no eta barrier
  (its reactant has no free energy); for information only, with the -31.8 mode left out of the reactant's
  free energy, dG-dagger would be about 18.3 kcal/mol at 1 M, not a result. O_Anti_10 and O_Syn_11 are
  both found though the recipe expected no TS; O_Anti_10 is recovered from a try that stalled twice and
  is marked so. O_13 is dropped.
- The hang is a separate bug for the backlog: the optimizer worker stalls inside
  `relax_constrained_core` (stack above); not fixed in this slice (no `src/` change).
- Every TS is judged: 11 found, O_13 dropped (TJ). dimethyltetrazine is the one molecule that does not count.
- RECIPE.md "See section 8" dangles (unchanged by ruling).
