---
slice: OPR.0.10.5.5
candidate_sha: ed3718bb9fc6204acfeca6f47662fe7a55a8e7f9
artifact_type: guard
verdict: CLEAR
money_evidence: "replay at ed3718b: 6 blocks, 71821 pairs, 40 merges, 0 CX3
  candidates, 0 vdw_contact refusals, 0 changed; suites extras 5884p/1s,
  no-extras 5881p/4s exit 0; 5 hard cases + 17 CX3 tests green; M1-M5 caught;
  finding for TJ: CX3 on a C2+ chain refused even staggered"
---

# Builder evidence: OPR.0.10.5.5 pairing hard cases II, the CX₃ free-rotor rule (TJ Q-K5 B), the RMSD-tool import ban

Start `e857b71` (slice 04's audit close-out). Build commit `ed3718b`. This is builder evidence, not a QA verdict. It carries TJ Q-K5 "B: yes" (12-10 ~04:20–04:40Z, against the recommendation): the CX₃ free-rotor rule with the strict contact test. ADR-0098 decision 8 (CANON, TJ b′ 12-08) is the rule extended; ADR-0105 is PROPOSED, and no lore was edited or approved. Scratch: `<scratch>/exec05/` (verdict scripts, mutations), `<scratch>/x0105-05/` (suites, replay, host check), and the replay worktree `<scratch>/r0105/wt` (now at `ed3718b`, left in place for slice 06). Nothing in scratch is committed. No engine ran.

## Proof contract

### 1. The five computed verdicts, then each test

Computed first (red team M-5) from ADR-0098's numbers: RMSD < 0.125 Å over every atom with the free-rotor atoms left out, D = 0.781 Å, guard B 0.3063 Å / B_H 0.2487 Å, the ensemble operator `lt`. Scripts: `<scratch>/exec05/verdicts.py` (sha256 `05171fa9…`; run at Start, before the rule existed) and `verdicts2.py` (sha256 `0d889c0a…`, the small CX₃ models), each `uv run --no-sync python <script>`, exit 0. Each pair went through `EnsemblePairing` (the dedup sites' path), the other structure under a fixed proper rigid move.

| Case | n | RMSD Å | max disp Å | Guard (uncertain atoms) | Verdict | Test | Result |
|---|---|---|---|---|---|---|---|
| ML6 (FeF₆, F at 2.0 Å), F positions relabelled (not a rotation) | 7 | 0.0000 | 0.0000 | none | merge (exactness) | `test_ml6_ligand_permutation_is_one_structure` | pass |
| ML6, one F 0.2 Å sideways (0.2/√7 = 0.0756 Å before the fit) | 7 | 0.0589 | 0.1214 | none | merge | `test_ml6_one_ligand_moved_0_2_angstrom_merges` | pass |
| ML6, one F 0.9 Å sideways | 7 | 0.2652 | 0.548 | Fe0, F1 (Fe–F 2.193 Å vs cutoff 2.34 Å) | apart, **by RMSD**: the 7-atom fit leaves 0.548 Å, under D | `test_ml6_one_ligand_moved_0_9_angstrom_stays_apart_by_rmsd` | pass |
| BINOL, +70° biaryl dihedral vs its mirror image (−70°) | 36 | 2.6334 | 4.5963 | none | apart (proper rotations only) | `test_binol_atropisomers_are_never_merged` | pass |
| CpFeCl, η⁵ vs the metal slipped 0.652 Å (under the centroid of three adjacent C; Fe–C 1.741–2.425 Å) | 12 | 0.188 | 0.4293 | Fe0, C3, C4 (Fe–C 2.425 Å vs 2.53 Å) | apart, by RMSD | `test_cp_slip_to_eta3_is_kept_apart_by_rmsd_and_the_guard_flags_the_far_carbons` | pass |
| (CH₃)Ir(μ-H)Ir(CH₃), μ-H (1.761 Å to each Ir) vs terminal (1.60 Å) | 11 | 1.0109 | 1.9771 | H2 (h_gap 0 < 2·B_H) | apart; the bridging H is no rotor (only the six methyl H leave) | `test_bridging_and_terminal_hydride_are_two_structures_and_the_bridge_is_no_rotor` | pass |
| CX₃ on an alkyl chain: CF₃(CH₂)₃CH₃, ETKDG seed 7, CF₃ turned 60° | 17 | 0.5579 | — | none | **apart: refused `vdw_contact`** (F3···H13 2.093 Å in the turned member; 2.247 Å in the reference; vdW sum 2.70 Å) | `test_cf3_on_a_butyl_chain_is_refused_by_the_strict_test_finding_for_tj` | pass |
| the same, turned 120° (relabels the three F) | 17 | 0.0395 | — | none | merge with the F still compared | same test | pass |

The scratch RMSDs for the butyl rows (0.5188 Å / 0.0375 Å) kept every atom; the pinned values (0.5579 / 0.0395 Å) leave the chain-end CH₃ H out, as decision 8 does on the dedup path. The verdicts are the same.

**Finding for TJ (Phase 3 page, possible ADR-0105 amendment).** The SPEC's table expected the "isolated CF₃ on an alkyl chain" to merge at 60°. Under ADR-0105 as written it does not. The H on the β-carbon is four bonds from an F, so the three-bond exclusion leaves it in. In an MMFF-relaxed, all-anti, staggered chain it sits under the vdW sum (`<scratch>/exec05/anti_chain.py`, sha256 `5bb1d487…`, exit 0):

| Chain | 0° (staggered) | 60° | 120° |
|---|---|---|---|
| CF₃–CH₃ | no atom beyond 3 bonds | none | none |
| CF₃–CH₂CH₃ | F···H 2.629 Å < 2.70 | 2.518 | 2.608 |
| CF₃–(CH₂)₂CH₃ | 2.601 | 2.487 | 2.580 |
| CF₃–(CH₂)₃CH₃ | 2.595 | 2.482 | 2.574 |
| CCl₃–CH₂CH₃ | Cl···H 2.877 Å < 3.00 | 2.733 | 2.805 |
| CCl₃–(CH₂)₃CH₃ | 2.847 | 2.696 | 2.771 |

So a CX₃ on any chain of two or more carbons is refused even staggered. The rule merges only where nothing lies beyond three bonds of an X within the vdW sum: CX₃–CH₃, CX₃–CN and the like. The test pins the CANON verdict and is marked with the finding. It was not edited to merge.

### 2. The CX₃ tests and each mutation

`tests/unit/conformers/test_cx3_rotors.py` (17 tests). Models: CF₃–CN and CCl₃–CN (every atom within three bonds of each X) in the 94-atom rigid frame, frame atoms as singletons; CF₃–CH₃; three-bladed tops. Expected values come from `verdicts2.py`, computed before the tests.

| SPEC item | Test(s) | Result |
|---|---|---|
| a free CF₃ and CCl₃ merge at 60° (X compared: RMSD 0.2240/0.2883 Å, disp 1.3035/1.6770 Å, different; X left out: 0/0, same) | `test_free_cx3_turned_60_degrees_merges_only_with_the_rule[CF3, CCl3]`; 120° `test_free_cx3_turned_120_degrees_is_one_structure[CF3, CCl3]` | pass |
| an F in contact refuses `vdw_contact` (water H 2.0 Å from X: under 2.70/3.00 Å, over the CH₃ test's covalent cutoffs 1.33/1.78 Å; the 60° rotamer stays two) | `test_an_x_in_contact_with_a_donor_refuses_the_rotor_with_vdw_contact[CF3, CCl3]`; recorded through `EnsemblePairing.record()` as `RotorRefusalRecord(reason="vdw_contact", atoms=[X, H], distance 2.0, cutoff 2.70)`: `test_the_vdw_contact_refusal_is_recorded_through_the_ensemble_pairing`; any structure counts: `test_a_contact_in_one_member_alone_refuses_and_a_far_donor_does_not` | pass |
| a 1,4 neighbour within three bonds does not refuse (CF₃–CH₃: F···H 2.479, 2.525, 2.649, 2.685 Å < 2.70 Å, all within three bonds) | `test_an_atom_within_three_bonds_under_the_vdw_sum_does_not_refuse` | pass |
| CF₂Cl and CF₂H are not candidates (also CF₄, HCF₃, CBr₃, and an X bonded to a second atom) | `test_mixed_and_other_tops_are_not_cx3_candidates[5 cases]`, `test_an_x_bonded_to_a_second_atom_is_not_a_candidate` | pass |
| the uncertain fail-safe (centre or an X uncertain → `uncertain`; the substituent uncertain → still a rotor) | `test_a_cx3_whose_centre_or_x_is_uncertain_is_refused_whatever_the_geometry` | pass |
| the radii are RDKit `GetRvdw` (RDKit 2026.09.2: F 1.50, Cl 1.80, H 1.20 Å) | `test_the_cx3_rule_reads_rdkit_vdw_radii` | pass |
| CH₃ unchanged | every existing rotor test in `test_pairing.py` green and unedited, except one row: see Deviations | pass |

Targeted run at `ed3718b`: `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/conformers/test_pairing_hard_cases.py tests/unit/conformers/test_cx3_rotors.py tests/unit/test_package.py tests/unit/conformers/test_pairing.py::test_rotor_candidates`, exit 0, 89 passed.

**Mutations** (`<scratch>/exec05/mutate.py`, sha256 `4d24a800…`, `python3 mutate.py <scratch>/exec05/mutwt <repo>/.venv/bin/python`, exit 0). They ran in a throwaway worktree at `ed3718b`, each mutation applied, its test run, then restored. Clean before and after: 85 passed.

| Mutation | Caught by | Exit |
|---|---|---|
| M1 drop the vdW contact test | `test_an_x_in_contact_with_a_donor_refuses_the_rotor_with_vdw_contact` (2 failed); its files 5 failed | 1 |
| M2 covalent cutoff (+0.45 Å) instead of the vdW sum | the same contact test (2 failed); its files 5 failed | 1 |
| M3 drop the three-bond exclusion | `test_an_atom_within_three_bonds_under_the_vdw_sum_does_not_refuse` (1 failed); its files 11 failed | 1 |
| M4a remove `irmsd` from `FORBIDDEN_IMPORTS` | `test_rmsd_tool_scans_report_a_planted_import` (2 failed: the planted tmp import) | 1 |
| M4b remove `irmsd` from `COPYLEFT_RMSD_IMPORTS` | the same (2 failed) | 1 |
| M5 the CX₃ branch off (amended row, both ways) | the new `test_rotor_candidates[C-C-F-True]` fails; the old row from `e857b71`, `[C-C-F-False]`, fails on the new code | 1 / 1 |

### 3. The replay

PM-D1's harness (`<scratch>/s06/ru_replay.py`, sha256 `38a87b26…`, its monkeypatch approach) is driven by `<scratch>/x0105-05/replay05.py` (sha256 `e563eba9…`). That driver records, per build, the CX₃ candidates, the refusals and every pair whose merge verdict differs from the pre-rule rotor set. The replay ran on the worktree `<scratch>/r0105/wt` at `ed3718b` (`PYTHONPATH=<wt>/src`, CPU, `CUDA_VISIBLE_DEVICES=""`), on PM-D1's private store copies (sha256 recorded in the log), with the stores opened read-only. First a dry check on the Ru block alone (`DRY=1`), exit 0, then the full run:

`EXPECT_SHA=ed3718b… bash <scratch>/x0105-05/drive-replay.sh` → `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-05-replay-full --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/x0105-05/replay-slot.sh`. The in-slot host check ran first and blocked on its own (ok, MemAvailable 15,191 MiB). **Job exit 0, wall 2324 s.** The log is `<scratch>/x0105-05/replay-job-full.log`.

| Block (two sampler builds each) | Exit | Wall | Peak RSS | Pairs compared | Structures | F / Cl atoms | CX₃ candidates | Refusals (reason) | Rotor set changed | Changed pairs | Ensemble merges (CX₃) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CPA (`cpa-aza-cope-falcone2021`) | 0 | 14:44.7 | 116,452 kB | 17,767 (377 + 17,390) | 69 + 415 | 0 / 0 | 0 | none | no | 0 | 13 (0) |
| Ru (`ru-metathesis-martinez2022`) | 0 | 8:25.9 | 132,388 kB | 21,515 (10,564 + 10,951) | 580 + 722 | 0 / 0 | 0 | 1: CH₃ centre 41, `uncertain` (decision 5, the same before the rule) | no | 0 | 7 (0) |
| NHC (`nhc-michael-wang2020`) | 0 | 15:32.7 | 125,196 kB | 32,539 (27,081 + 5,458) | 480 + 232 | 0 / 0 | 0 | none | no | 0 | 20 (0) |

The pairs total 71,821 over the six blocks, and none changed.

Six blocks, 40 ensemble merges (13 + 7 + 20), 0 CX₃ candidates, 0 `vdw_contact` refusals, 0 changed merges. That is the expected result: no shipped SMILES carries a CX₃. The rule is therefore proven only by the unit tests (§2), as the SPEC states.

**The CX₃ store search.** No repository-tracked store exists (`git ls-files` shows no `*.sqlite` or `*.db` outside `candidate_outputs/`, which was not read). The e2e5 TS3a/TS4a CF₃ fixture (`tests/e2e/data/e2e5/t3_ts4a_mapped.yaml`) is a graph YAML. The e2e tests that consume it write pytest tmp stores, and no persisted store for it exists under `<scratch>` (no directory named for e2e5, ts3a or ts4a). The anonymous `tmp*/` stores of earlier runs in `<scratch>` were not opened. So no stored CX₃ ensemble was replayed.

**The list for TJ from the replay: none** (0 changed merges). The Phase 3 page item from this slice is the hard-case finding in §1 (CX₃ on a chain of two or more carbons is refused even when staggered).

### 4. The import ban

`tests/unit/test_package.py`: `irmsd` and `molalignlib` join `FORBIDDEN_IMPORTS`. `COPYLEFT_RMSD_IMPORTS` (the two) is also scanned over `tests/`, skipping `candidate_outputs/`. `DEV_ONLY_IMPORTS = {spyrmsd, rustworkx, networkx}` is scanned over `src/` only. Both scans read imports by AST, the existing scanner extended with a `banned` set and a `skip` list.

| Test | Result |
|---|---|
| `test_no_copyleft_imports_in_package` (existing, now with the two) | pass |
| `test_no_dev_only_rmsd_tool_is_imported_by_the_package` | pass |
| `test_no_copyleft_rmsd_tool_is_imported_by_the_tests` | pass |
| negative: `test_the_oracle_subprocess_calls_and_licence_record_pass_both_scans` (`tests/oracle/oracle_tools.py`'s `subprocess.run` of `irmsd` and the pairing `SOURCES.md` licence record pass; the oracle does import spyrmsd, which is why the dev-only scan is src-only) | pass |
| `test_rmsd_tool_scans_report_a_planted_import[6]`, `test_rmsd_tool_scans_ignore_strings_and_subprocess_arguments`, `test_the_tests_scan_skips_candidate_outputs`, `test_scanner_covers_every_banned_module[irmsd, molalignlib]` | pass |

**Licence reads (licence first; names and licences only, no code of either opened):**

| Package | Version | Licence | How read |
|---|---|---|---|
| irmsd | 0.2.0 | LGPL-3.0 | PyPI JSON `info.license` (12-10) |
| molalignlib | no PyPI release | GPL-3.0 | GitHub repository metadata, licence field (`qcuaeh/molalignlib`, 12-10) |
| spyrmsd / rustworkx / networkx | 0.9.0 / 0.18.1 / 3.7 | MIT / Apache-2.0 / BSD-3-Clause | installed metadata (permissive; dev-only by this slice's rule) |
| RDKit (`GetRvdw`) | 2026.09.2 | BSD-3-Clause | installed metadata (already a core dependency) |

Bondi 1964 (DOI 10.1021/j100785a001) was checked on Crossref (title, J. Phys. Chem. 68(3) 441–451). It is cited in README References, the `pairing.py` module docstring and the pairing `SOURCES.md`.

### 5. Gates

| Gate | Command | Exit |
|---|---|---|
| ruff check | `uv run --no-sync ruff check .` | 0 |
| ruff format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1607 files) |
| mypy | `uv run --no-sync mypy` | 0 (116 source files) |
| full suite, both forks | `python3 <rig spec>/bin/hacf-host.py job run --job exec0105-05-suite --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/x0105-05/suite.sh` (host check first and blocking, ok; new files staged first; dry check on one file first, exit 0) | 0; wall 2200 s |
| — extras (main `.venv`, numpy 2.4.6) | `uv run --no-sync pytest -q -p no:cacheprovider -rs` | 0: 5884 passed, 1 skipped (torch installed), 19:35, peak RSS 2,761,408 kB |
| — no-extras (slice 04's scratch venv from `uv export --frozen --no-emit-project`, project `uv pip install --no-deps -e <repo>`; `uv.lock` unchanged since; numpy 2.5.5) | `<venv>/bin/python -m pytest -q -p no:cacheprovider -rs` | 0: 5881 passed, 4 skipped (fairchem), 17:03, peak RSS 2,070,340 kB |
| scrub | `python3 tools/publish_scrub.py` (before the feat commit; rerun after this proof) | 0 (5092 tracked files, 0 violations) |

Byte pins (SR-4), counted before building: `test_dump_stability` (8 tests), `test_case_dump_pins`, `test_plan_compat_v090`, `test_no_embedding_plan`, and the `assert_json_close` users (`tests/json_close.py`, `test_no_embedding_plan.py`, `test_plan_compat_v090.py`, `thermo/test_ts.py`, `utils/test_json_close.py`, plus `test_five_tier_harness.py` and two e2e files). None moved: `vdw_contact` appears only where a CX₃ is refused, and no shipped record holds one.

## Deviations for the auditor

1. **One existing test row amended.** `tests/unit/conformers/test_pairing.py::test_rotor_candidates`: the `("C", "C", "F", False)` row ("CF3 out of scope, v0.10.5") becomes `True`, with its docstring. This is the one existing assertion ADR-0105 changes. The CH₃, NH₃ and SiH₃ rows are unedited. Checked both ways (M5).
2. **The X ride the existing rotor set.** `FreeRotors.hydrogens` and the record field `free_rotor_hydrogens` now also carry a free CX₃'s X; there is no new field, so no pin moved. The docstrings say so.
3. **CX₃ frame tests pass the frame atoms as singletons** (as the decision-8 frame tests do). Through `EnsemblePairing` alone, the frame's unflagged Ar form one large class, and the assignment bound refuses the pair (`PairingError`, "200000 options"). That is a property of the frame construction, not of the rule. The `EnsemblePairing` path is exercised on the unframed donor model (`test_the_vdw_contact_refusal_is_recorded_through_the_ensemble_pairing`).
4. **The hard-case table's CX₃ expectation differs from the computed verdict** (the finding above). Pinned as computed, per M-5.
5. **The ML6 0.9 Å case stays apart by RMSD, not by D** (the fit absorbs part of a single-ligand move in 7 atoms). The verdict matches the SPEC; the reason is recorded.
6. **A load-timing flake under concurrent runs**: `test_crest_sampler.py::test_a_timeout_kills_the_whole_group` failed once in a targeted `tests/unit/conformers/` run that overlapped my other test runs. It passed alone (exit 0) and in both full forks. It is outside this slice.
7. `src/eta_rxncat/core/selectivity_models.py` is owned by `eta_rxncat_core` and `README.md` by `eta_rxncat_scaffold`. `ensure-node` skipped them (as owned), and the updater marked both nodes dirty.
