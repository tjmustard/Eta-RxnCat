---
slice: OPR.0.10.7.8
candidate_sha: e2c0762
artifact_type: guard
verdict: PASS
money_evidence: "hidden-23: only test_e2e9_tier5_data (50, slice 09) fails; digests == slice 05, keys re-taken input-only both ways; suites 6396/6259/6256 passed, exit 0, no new skip; accept_v030-v060 8 pass; v080_dft command 2 failed on our TS1a_n here (3 runs); result: slice 14 proof 9eba113 (audited PASS 24f447b), jobs s0107-14-r1..r5 all exit 0, 5/5 kept index 0, all three commands pass (slices 13 and 14, TJ B 12-27 and A 12-28)"
---

# Slice 08 (OPR.0.10.7.8): Liu 2013, the e2e plans, fixtures and tests run on our own structures

Start `88863d7`. Code commits `5dd8b20` (60 files) and `e2c0762` (4 fixture files, six `ts_opt` key lines); no `src/` change (`git diff 88863d7 HEAD -- src` is empty); nothing pushed. HACF v0.6.18.
Every pytest and engine run was a host-line job (`python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job s0107-08-<label> --rig eta-rxncat-hacf --ram-mb <N> --wait-s 3600 [--gpu] -- bash -c "<host check> && pytest -m e2e ..."`): CPU and xtb jobs 4096 MiB, UMA jobs `--gpu` at 22528 MiB (lead ruling 12-25 13:55Z, after job g070 measured 17,802 MB over its 16384 declaration), `ETA_RXNCAT_ACCEPTANCE=1` for the accept and five-tier modules. Scratch is `<scratch>/s08/`. No coordinate is printed in this file; old values below are numbers only.

## 1. Hidden-23 run at Start, and the module map

- **At Start** (throwaway worktree, the 23 Liu files removed, `--continue-on-collection-errors`, job `hid23`): 5921 passed, 201 failed, 48 errors, 1 skipped. Every failing module is in the module map below (the 23 are the 14 `e2e5/xyz` and 9 `e2e9/xyz` Liu files).
- **After** (clean worktree at `e2c0762`, same 23 hidden, SI, job `fhid`, exit 1 as expected): **6346 passed, 50 failed, 1 skipped, 261 deselected.** The 50 are `test_e2e9_tier5_data` and nothing else; they read the Tier 5 `e2e9/xyz/*` files, which are slice 09's. The one skip is the torch-installed CLI test, present at Start.
- **Module map** (each e2e module that failed or errored at Start, plus the unit module the plan change touches; passed/failed/errored before to after; owner slice 08 unless named):

| module | before | after |
|---|---|---|
| test_acceptance_record_v0100 (reads Tier 5 files; redirect bridge to 09, section 8) | 0/0/0 (collection error) | 21/0/0 |
| test_acceptance_record_v050 | 29/10/0 | 39/0/0 |
| test_acceptance_record_v060 | 54/7/0 | 61/0/0 |
| test_e2e9_tier5_data (**slice 09**) | 4/50/0 | 4/50/0 |
| test_m1_acceptance | 0/14/0 | 14/0/0 |
| test_m1_graft | 0/6/0 | 6/0/0 |
| test_plans | 1/7/0 | 8/0/0 |
| test_plans_e2e8 | 1/27/0 | 28/0/0 |
| test_t3_gated_on | 3/8/0 | 11/0/0 |
| test_t3_helpers | 21/3/0 | 24/0/0 |
| test_t3_inputs | 9/39/0 | 48/0/0 |
| test_t4_flexible_helpers | 17/19/0 | 36/0/0 |
| test_t4_helpers | 0/0/0 (collection error) | 21/0/0 |
| test_t4_inputs | 6/31/0 | 37/0/0 |
| test_t4_mapped_helpers | 0/0/0 (collection error) | 11/0/0 |
| test_v070_inputs | 1/17/0 | 18/0/0 |
| test_v070_samples | 0/1/0 | 1/0/0 |
| test_v070_stalls | 10/3/0 | 13/0/0 |
| test_v080_dft (offline tests) | 18/1/0 | 19/0/0 |
| test_v080_tier4_hf13 | 0/2/0 | 2/0/0 |
| tests/unit test_five_tier_harness (bridge to 09) | 0/0/0 (collection error) | 177/0/0 |

Modules that passed both ways with the 23 hidden (unchanged counts): test_acceptance_record (8), _v040 (26), _v070 (25), _v080 (33), _v090 (13), test_e2e_helpers (43), test_gated_outcome (15), test_review_v070_helpers (34), test_t3_regression (12), test_v080_tier4_helpers (21), unit test_e2e5_smiles_derivation (5). The module-by-module list is `<scratch>/s08/modmap_final.txt`.

## 2. Plan digests and stage keys

Digest = sha256 of the canonical JSON of the plan model; the 14 plans now embed our seeds and render to slice 05's digests. Frozen-plan digests did not move. First 8 hex.

| plan | digest old | digest new (== slice 05) | stage key (one stage) old to new |
|---|---|---|---|
| e2e8 hf13_ts1b_x_graft.uma | 02b09fa9 | a1e8fa02 | 1e8b84d8 to bb1e58b0 |
| e2e8 t3_ts1a_n_dft | 763efe80 | bdb6f4ca | 4f350e87 to 3c72bde1 |
| e2e8 t4_endo_exo_unmapped.gfn2 | 458105e4 | 338d39f7 | 236efcb8 to 20c799e3 |
| e2e8 t4_endo_exo_unmapped.uma | 83df7c72 | ef3e79bc | 2285bf05 to b98e07a9 |
| e2e8 t4_mapped_selectivity_pruned.gfn2 | 6dd5c988 | 377caeff | 4bb7b743 to 0e02e22a |
| e2e8 t4_mapped_selectivity_pruned.uma | f3322a2d | 0cade34c | 61f8c209 to c534ebd7 |
| e2e9 t1.gfn2 | 46a8c483 | ff0d3dae | e5ff69d2 to f5bc804d |
| e2e9 t1.uma | 5df0d633 | bda98a6f | 4b10d587 to 21ae196f |
| e2e9 t2.gfn2.gas | f08a3630 | 6bc5b5c9 | 68bf3245 to 110acf47 |
| e2e9 t2.gfn2 | ee1bda41 | 5ae5f807 | 69975b05 to eb1c925f |
| e2e9 t2.uma.gas | 8f1a1597 | 32ac35fc | 98566f3a to 6ea9992a |
| e2e9 t2.uma | a89813ff | 2abc25c9 | 7cd5d5c7 to c917b2f0 |
| e2e9 t3.gfn2 | 6fce7041 | 25f96f97 | 41e8875c to a9db3870 |
| e2e9 t3.uma | b77a64cc | 91b4f619 | 16ad0864 to 0b7b0d8d |

- **Input-only both ways.** The same `src/` run on the Start tree reproduces every old pin (digest and key), and on our tree gives the new ones (`s08/keys_both_ways.txt`, `retake_keys.out`; the Tier 3 key rendered from `head/src` and `hid23/src` at the same 26 stages: 41e8875c on Start's inputs, a9db3870 on ours). The 42 digest substitutions and the `shipped_plan_keys` keys column were re-taken once.

## 3. R30: the expected values that moved (old / new / reason: our structure replaces Liu's; no limit, window or tolerance moved)

- HF-2 forming distances (Å, tol 1e-3, window 1.9–2.7): TS1a_n 2.336/2.336 to 2.294/2.281; TS1b_n 2.241/2.241 to 2.207/2.207; TS3a 2.274/2.274 to 2.195/2.215; TS4a 2.378/2.378 to 2.302/2.309. HF-1 forming distances: TS1a_x 2.353 to 2.306/2.358; TS1b_x 2.266 to 2.206/2.26.
- M1 graft (cyclobutene on TS1a_n): alignment RMSD 0.11573 to 0.10470 (tol 1e-4); forming-core 0.04976 to 0.04331, active 0.04220 to 0.03636, full 0.7794 to 0.6503; contact set {(0,15),(0,17),(4,16),(4,20)} to {(0,15),(0,18),(4,16),(4,20)} with distances 1.9598/1.1218/1.9611/1.1251 to 1.8544/1.0179/1.8557/1.0264 (the 1.3 factor stays; same move in `test_m1_relax.py:102`, lead ruling 12-25 04:40Z); junction volume −0.0006 to −0.0174 (tol 1e-4); TS1b_n junctions ±0.8505 to +0.9005/−0.9071.
- TS4a dual graft (C7H4F6N4): 0.1462/0.1463 to 0.1525/0.1624, forming core 0.0599 to 0.0592 (tol 1e-3, in two modules).
- Exo graft on TS1a_x: RMSD to TS1b_x 0.046 to 0.0518 (tol 0.002, bound 0.10).
- v0.7.0 inputs: anti angles TS1a_n/TS1a_x 179.9/163.5 to 179.545/163.31; fits (0.033,0.035)/(0.046,0.049) to (0.031,0.033)/(0.045,0.048); mirror fits (0.491,0.494) to (0.492,0.495); reactant fits ethyl/npropyl 0.0525/0.0496 to 0.05270/0.04992; shortest contact 1.078 to 1.0743; refused rank-1 fit 0.888 to 0.8816.
- sha256 pins of seven files (TS3a, TS4a and two more in `test_t3_inputs`; TS1a_x, TS1b_x, P1b_x in `test_t4_inputs`): Liu's file to ours; Liu's sha stays in `HF1_SHA256` and SOURCES.md.
- Header G (`test_header_g_gives_liu_ddg` to `test_literature_g_gives_liu_ddg`; the YAML test renamed): Liu's printed G now read from the YAMLs and SOURCES.md (to 1e-6), since our files carry no Liu header; ddG +4.273 and +1.849 unchanged.
- Loader-copy depth (copies keep `tests/e2e/data/e2e5` depth), `test_e2e5_smiles_candidate` reads our structures, seed paths `../e2e5/xyz/` to embedded `seed_geometries` (no path may remain).
- `test_r9_pyscf_reproduces_liu_energy` removed (it reproduces Liu's printed energies on Liu's coordinates; lead ruling 12-24 20:2xZ); `R9_PROOF` kept. It was `e2e`-marked, so it was never in the default suite counts.
- **v0.6.0 `ts_opt` keys in the t4 fixtures** (commit `e2c0762`, lead ruling 12-27 00:3xZ, route (c); reason: the seed input is our structure). Only the six `"ts_opt"` lines changed. First 8 hex:

| fixture | field (`pathways.<p>.seed_ts.keys.ts_opt`) | old | new |
|---|---|---|---|
| t4_mapped.xtb.numbers.json | endo | 1e36f19f | 76703acd |
| t4_mapped.uma.numbers.json | endo | 3959634f | a115e722 |
| t4_unmapped.xtb.numbers.json | endo | bff7c082 | 428d9a20 |
| t4_unmapped.xtb.numbers.json | exo | 22b31658 | df9ff3bf |
| t4_unmapped.uma.numbers.json | endo | ee49ff59 | 7a2af1ab |
| t4_unmapped.uma.numbers.json | exo | 67be1528 | 8ebba119 |

  The lead's five conditions: input-only both ways (`s08/fs_keys.py`: the Start tree reproduces all six pinned keys byte for byte, our tree gives the new ones, which also appear in the g080r run records); only the compared fields changed; the fixtures hold no coordinates (a redaction string replaces them), answer "no"; this table; unmapped and pruned rerun on both engines (jobs g080s and g080t: `test_exo_start` ×2, `test_t4_pruned` ×2 and the unmapped pair pass, g080t exit 0, 12-27 00:33Z).

## 4. By-hand modules (SPEC §4): job, exit, result, against Start

Start baselines were run on the pristine Start tree (`base1`–`base5`). "Pre-existing" means the identical failure at Start.

| module(s) | job (exit) | result |
|---|---|---|
| test_hf1_butane, test_hf2_diels_alder | g030 (1) | hf1[uma] pass; hf1[xtb], hf2[xtb], hf2[uma] fail the `regression` gate; **pre-existing**: Start job base1 (1) fails the same three with the same messages |
| test_e2e5_tier1_dimethoxybutadiene, test_e2e5_tier2_cp_cyclopropene | g030 | 4 pass (both engines) |
| test_e2e5_smiles_candidate, test_m1_relax | g030b (0), g040 (1) | smiles_candidate pass; m1_relax[xtb] and [uma] pass in g030b (first xtb run in g040 failed `d4_close_contacts` on the Liu contact set; moved by lead ruling 12-25 04:40Z, section 3) |
| test_accept_v030/v040/v050/v060 | g030, g040, g050, g060 (1 each); `acc` (0) | the first runs failed only for the dirty tree ("produced at a clean, committed tree"); **`acc` at the clean worktree `e2c0762`: 8 passed, exit 0** (a first `acc` attempt failed from my setup, the output folder was not created; fixed in the script, rerun passed) |
| test_t3_diels_alder, test_t3_reproducibility | g050 (1) | 4 and 6 pass; `test_t3_reproducibility[uma-ts3a]` fails: tetrazine (below) |
| test_t3_cross_check | g050 (1, `geometric` module not in the venv: environment), `xc` (1) | `xc` at `e2c0762` with `.venv-accept-uma`: all 8 case tests pass; `test_t3_cross_check_fragment` fails `assert len(records) == 10` with 8 records (4 cases × 2 engines; the test still expects 10); test file identical at Start (`git diff 88863d7 HEAD` is empty): **pre-existing** |
| test_t4_flexible | g060 (1) | 6/6 fail `distinct_members_at_least_2` (1 member); **pre-existing**: Start job base2 (1), 6 failed, same gate. Per lead ruling 12-25 09:00Z the plan stands |
| t4_unmapped ×2, t4_mapped ×2, t4_reproducibility ×4 | g060 | 8 pass |
| test_v070_enumeration, test_v070_fallback, test_review_v070 | g070 (1), g070r (1) vs Start base3 (1) | the same assertion (`member.start_sha256 == drawn[...]`) fails on both trees, but the failing set moves between g070, g070r and base3: **flaky, not ours** (lead rule); `test_review_v070` fails everywhere (no fallback run record) |
| test_v080_tier4, test_v080_tier4_hf13 | g080r (1), g080s, g080t (0) | `test_exo_start` ×2 and `hf13_unit` ×13 pass; t4_unmapped/pruned first failed `first_stage_keys` (ours, fixed by the section 3 re-take; pass in g080t); `test_kill_resume` fails (child exit 0, not SIGKILL): **pre-existing** (base4) |
| test_e2e9_five_tier (Tiers 1–4, t5 node) | g5tr (1) | 10 tier + 10 `t5_node` pass on both engines; `test_t5_assemble` ×2 fail (an extra `main` entry in `runs/`): **pre-existing** (base5, identical) |
| test_v080_dft | dftb (0, Start), dft1, dft2, dft3 (1 each) | section 6 |

Setup-error runs, not verdicts: `g080` and `g5t` (5.5 s and 0.4 s, `ETA_RXNCAT_ACCEPTANCE=1` not set), rerun as g080r and g5tr. Wake-ups missed: I read the lead's 12-27 go for dft3 about 19 h late (disclosed on the row); every chain now ends with a `rig send` to me.

**Tetrazine (known fails, TJ 12-24 (A), no marker, no test change).**

| row | engine | outcome | value / reason |
|---|---|---|---|
| `test_t3_tetrazine` TS3a row | xtb | fails (job g050) | `SpeciesEnsembleEmptyError`: every one of 21 conformers of the dimethyltetrazine seed dropped as `not_a_minimum` |
| `test_t3_tetrazine` TS3a row | uma | fails (job g050) | same error: 1 conformer dropped as `not_a_minimum`; the TS3a barrier is never computed, so the ordering checks are not evaluated |
| `test_t3_reproducibility[uma-ts3a]` | uma | fails | same error |
| TS4a (bis-CF3) | xtb | fails (job `ts4a-xtb`, exit 1) | `tetrazine_4` is imaginary at −112.4 and −155.3 cm⁻¹ |
| TS4a | uma | by hand, job `ts4a-uma` exit 0 | ΔG‡(1 M) 13.440678728 kcal/mol, inside [0.7, 14.7]; TS gates pass; the ordering row is not evaluated (no TS3a barrier) |

TJ's reason (12-24, A): the tetrazine rows are recorded as known fails on our TS3a seed; the limits stay. The other TS3a rows are listed as not evaluated.

## 5. The two `m1_relaxed` files

`<scratch>/s08/m1_demo.out`: sha256 at Start of `m1_relaxed.xtb.json` b3ed5680…df73 and `m1_relaxed.uma.json` ff3eb5b5…ccab equal the `original_sha256` of their numbers files. Both are `git rm`'d. `REMOVED['v0.4.0']` has both entries with the same shas (97 entries in all, 95 before). Putting the Start copies back: `returned()` lists both and `refuse_returned()` raises "withdrawn original is back in v0.4.0" (tested in `test_the_97_removed_originals_are_gone_and_their_numbers_name_their_sha256`). Readers of the name `m1_relaxed`: 14 files at Start and 14 at HEAD (remaining mentions are docs and `removed_originals`; the readers that opened the file now read our structures). With the 23 hidden, none fails.

## 6. v080_dft: command 2 failed on our TS1a_n here; **result: passes in slice 14's five runs (slices 13 and 14; TJ B 12-27, A 12-28)**

`test_v080_dft` runs three ordered commands (uma, dft, rerun), each after a real host check; the wall gate is 3× the PM4 wall (cyclopentadiene refine 72 s, P-RFO 654 s). Start (`dftb`) passes all three. On our tree, command 1 passes in all runs and command 2 fails in all three attempts (command 3 never ran):

| run | cyclopentadiene refine (limit 72 s) | TS1a_n P-RFO (limit 654 s) | result |
|---|---|---|---|
| dftb (Start) | 37.4 s | 215.3 s (refine 291.8 s) | all three pass |
| dft1 | 136.4 s (one first evaluation 93.5 s) | 220.8 s | fail: refine wall |
| dft2 | 44.8 s | 697.0 s | fail: P-RFO wall |
| dft3 (lead go (a), host load logged) | — | 778.0 s, no final TS | fail: `ts_search_failed:too_many_rejections` (6 rejections in a row over 8 steps) |

| run | evaluations (with Hessian) | mean s per evaluation, no Hessian / Hessian |
|---|---|---|
| dftb | 6 (2) | 34.3 / 77.3 |
| dft1 | 6 (2) | 36.7 / 77.3 |
| dft2 | 14 (6) | 37.0 / 80.5 |
| dft3 | 14 (6) | 36.9 / 80.5 |

The per-evaluation time is the same in every run; the runs differ in how many evaluations the P-RFO needs. The cause is upstream, in command 1: the TS1a_n ensemble keeps one member and it flips between runs.

| run | kept member (index, start hash) | G (Eh) |
|---|---|---|
| dft1 | 0, d59e5917 | −310.547398997 |
| dft2 | 1, 4bf52f5e | −310.547399038 |
| dft3 | 1, 4bf52f5e | −310.547399225 |

The two members' G differ by 4e-8 Eh, last-bit UMA GPU noise, so the pick is a near tie. The DFT search start geometry differs (hash fdbd7294 Start, 7a1ed460 dft1, 8800d245 dft2, 8506c132 dft3).

| run | steps | rejected | final M06-2X E (Eh) | imaginary (cm⁻¹) |
|---|---|---|---|---|
| dftb | 4 | 0 | −310.55918943 | — |
| dft1 | 4 | 0 | −310.55914013 | −389.09 |
| dft2 | 8 | 4 | −310.55914004 | −389.28 |
| dft3 | none | 6 in a row | none | none |

dft1 and dft2 reach the same TS (ΔE 9e-8 Eh); their first history entries differ by 5.5e-8 Eh. Host load for dft3 (`by/dft3/hostload.log`): other teams' CPU lanes active, load average 2.4–9 on 20 cores. **Resolution:** TJ answered B (fix inside v0.10.7): a deterministic tie-break for the TS ensemble pick, and a P-RFO recovery after repeated rejections is a backlog item. No test, limit, code or seed changed here and no fourth run was made.

**Result (fix round 1, 12-30; no rerun here).** The module's result line is in slice 14's evidence. Slice 13 (the tie-break, TJ B 12-27) kept the seed but the module still failed, because the DFT P-RFO ratio test decided by noise; slice 14 (a noise-aware accept on `pyscf_gpu_cpu` levels only, TJ A 12-28) fixed that. Proof `missions/release-0.10.7/slices/14-noise-aware-accept/proof/01-guard.md` at `9eba113`, audited PASS at `24f447b` (`proof/02-qa.md`). The five jobs `s0107-14-r1` to `s0107-14-r5` (22528 MiB, `--gpu`) all exited 0; 5 of 5 runs kept index 0, and all three commands (uma, dft, rerun) passed in every run. This slice's tree has none of that code; the module's pass is shown on slice 14's tree.

## 7. Final suites at `e2c0762` (clean worktree, 4096 MiB each, CPU, `uv run --no-sync` env)

| suite | passed | skipped | deselected | slice 07 | job exit |
|---|---|---|---|---|---|
| SI + extras (`fsi`) | 6396 | 1 | 261 | 6397 / 1 | 0 |
| no SI (`fnosi`) | 6259 | 138 | 261 | 6260 / 138 | 0 |
| no extras, numpy 2.5.5 fork (`fne`) | 6256 | 141 | 261 | 6257 / 141 | 0 |

Each is one below slice 07 and no skip is new. Accounting by test id against slice 07's last SI run: 11 ids are one-for-one renames or repoints (5 `test_t4_inputs` ids, 4 smiles-derivation ids, one `test_ts_models` index, the 95 to 97 removed-originals test), and the one missing test is `tests/test_hacf_readme.py::test_hacf_readme`, untracked and so absent from a worktree (the known one-below offset). `test_t3_inputs` marked tests (6, including the five that were `e2e`-marked): see section 9.

## 8. Deviations, rulings and what is not done

- **Redirect bridge to slice 09** (lead ruling 12-24 21:1xZ): `tests/conftest.py` and `tests/our_structures.py` keep a redirect for paths under `tests/e2e/data/e2e9/xyz/` so `test_five_tier_harness` and `test_acceptance_record_v0100`, which read the Tier 5 files, pass; slice 09 removes it. `hacf_touches` gained those two files (ruling 12-24 21:3xZ).
- **Tier 5 data** (`test_e2e9_tier5_data`, 50 tests) fails with the 23 hidden: slice 09's.
- **R9 test removal** (ruling 12-24 20:2xZ); **tetrazine known fails** (TJ 12-24 (A)); **m1_relax contact set** (ruling 12-25 04:40Z); **UMA reservation 22528 MiB** (ruling 12-25 13:55Z); **t4_flexible plan stands** (ruling 12-25 09:00Z); **v0.6.0 key re-take** (ruling 12-27 00:3xZ); **v080_dft to TJ, B** (ruling 12-28 02:1xZ).
- **e2e pin re-sweep**: 28 `-m e2e` modules profiled; no other paper-derived pin remains.
- **ensure-node** ran once: no change (the skipped files belong to other nodes). **Updater** ran once after the commit: exit 0, 5 nodes dirty, blast radius 21, 131 unmapped; `spec/compiled/architecture.yml` is its output.
- Not done by choice: no candidate promoted; no test, limit, window or tolerance loosened; no skip added.

## 9. Gates and the by-hand run

Gates, run at the tree that holds commits `5dd8b20`, `e2c0762` and this proof (all through `uv run --no-sync` or `python3`):

- `ruff check .`: "All checks passed!", exit 0.
- `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: 1791 files already formatted, exit 0.
- `mypy`: no issues in 116 source files, exit 0.
- `python3 .agents/scripts/hyper_lore.py validate`: "validate: ok", exit 0 (it also prints old anchor warnings, among them ADR-0040's `t3_n4_unmapped.yaml` anchor, which slice 08 does not touch).
- `python3 tools/publish_scrub.py`: 4777 tracked files, 0 violations (rerun after this proof was written).
- Private coordinate scan (`scan_coords`, `ref.git` as argument 3) of the 59 added or modified files under `tests/` in `88863d7..HEAD`: 15128 fingerprint triples from 10 blobs, 59 blobs scanned, no hit.

The marked `test_t3_inputs` tests (the coverage check had found six marked tests never run by hand): job `s0107-08-t3in` (4096 MiB, `-m 'not oracle'`, the 23 hidden, tree `e2c0762`) exit 0, **48 passed** in 1.4 s. That is the same 48 as the module map. The six marked tests were the `test_r9_pyscf_reproduces_liu_energy` cases, which this slice removed (section 3), so no marked test is left in the module.
