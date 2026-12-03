---
slice: OPR.0.10.0.2
candidate_sha: d5f0b9b
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0; pytest
  4489 (extras) and 4486 (no extras) passed via the host line; 122
  dump-stability tests; PM7 26 failures classified (a 18, b 5, c 3); scrub 0"
---

# Execute proof: OPR.0.10.0.2 openconf minima default, ETKDG fallback and `sampler_used`

Builder record, not a QA verdict. `Start` is `e909056`; the code commit is `d5f0b9b`. The task
ticks, field note, progress rows and ledger flags follow in the closing commit. No push, no tag.
`<home>` stands for the home directory, `<tmp>` for the seat's disk scratch.

## 1. Dump stability (requirement 1)

`uv run --no-sync pytest -p no:cacheprovider tests/unit/test_dump_stability.py -q`: 122 passed,
exit 0. It covers 104 committed JSON records re-dumped byte-equal (38 `plan.json`, 39
`scheduler_run.json`, 19 `run_data.json`, 8 `summary.json`), 16 YAML run plans whose
`plan_sha256` is pinned at the value computed at `e909056`, and 2 list-completeness tests. The
round-trip baseline was also recorded before the source change and compared after it: identical
(`diff` exit 0).

## 2. ETKDG stage options (requirement 2)

`test_etkdg_stage_options_are_v090s_byte_for_byte` passes against this literal (v0.9.0,
`2f7b09c`):

```
{"energy_window_kcal_mol":6.0,"include_h_in_rmsd":true,"max_automorphisms":100000,
 "n_embed":50,"pre_dedup_rmsd_angstrom":0.125,"rmsd_dedup_angstrom":0.125,"seed":42,
 "torsion_free_pass":true}
```

`sampler` is in no stage options (`test_openconf_stage_options_add_the_effective_values`).

## 3. `sampler_used` in record, RunData, bundle and summary (requirement 3)

`tests/unit/orchestrator/test_sampler_records.py` (fake engine, real conformer search):
`test_record_run_data_bundle_and_summary_state_the_sampler[False|True]` (openconf and forced
fallback: record, RunData round trip, bundle columns "Sampler" / "Fallback reason",
`samplers.csv` rows and header), `test_the_result_and_payload_state_openconf` (payload, with the
supplement name and sha256), and the legacy load
`test_a_record_without_the_sampler_reads_etkdg_in_every_view` and
`test_a_v090_record_reads_etkdg_and_keeps_its_bytes`. With `test_minima_sampler.py`: 43 passed,
exit 0.

## 4. Fallback and metal failure (requirement 4)

`test_an_organic_species_falls_back_to_etkdg_and_records_why` (all five trigger codes),
`test_a_metal_species_never_falls_back`, `test_an_install_or_plan_fault_never_falls_back` (three
codes), `test_an_input_error_never_falls_back`,
`test_a_metal_species_run_fails_with_the_code`,
`test_a_metal_failure_fails_the_node_and_the_plan_continues`: all pass.

## 5. diene_v1, coverage audit, PM7 (requirement 5)

s-cis members (|phi| < 90 deg) of total pool, seed 42. Identical in both forks (numpy 2.4.6 and
2.5.5):

| Species | Preset | diene_v1 | none | etkdg (defaults) |
|---|---|---|---|---|
| `C=C(/C=C/OC)OC` | ensemble | 8 / 10 | 0 / 2 | 30 / 100 |
| `C=C(/C=C/OC)OC` | rapid | 4 / 5 | 0 / 5 | 30 / 100 |
| butadiene | ensemble | 1 / 2 | 0 / 1 | 26 / 100 |
| butadiene | rapid | 1 / 2 | 0 / 1 | 26 / 100 |

Supplement sha256: `6d39843e963a12d3ffd58415691fb9aff554840b18bd6ee036dcd67d6df7c963`. Guard:
`test_a_library_without_the_rule_is_refused[removed|renamed|other_smarts]`.

### Coverage audit

Every species of the committed `e2e8` / `e2e9` plans; rotors from `openconf.build_rotor_model`
whose bond RDKit marks conjugated; `TorsionLibrary.match_rotor` on the supplemented library.

| Species | Tiers | Conjugated rotor: rule (angles) |
|---|---|---|
| `C=C(/C=C/OC)OC` | t1 | C1-C2: `crystalff_205` (180, 40, -40), the supplement; C1-O6 and C3-O4: no rule |
| `C/C=C/N(C)C` | t5 | C2-N3: no rule |
| `C/C=C/N1CCC[C@H]1C(=O)O` | t5 | C2-N3 and C8-O10: no rule |
| `C[C@H](C=O)ONc1ccccc1` | t5 | N5-C6: `crystalff_151` (0, 180, 298.2, 61.8, 118.2, 241.8) |
| `O=Nc1ccccc1` | t5 | N1-C2: no rule |
| cyclopropene, cyclobutene, cyclopentadiene, propanal, `C1=C[C@H]2C[C@@H]1[C@H]1C[C@H]12`, `C1=C[C@H]2C[C@@H]1[C@@H]1CC[C@@H]12` | t2, t3, t4, t5, hf13 | none |

"No rule" means openconf's generic 60 / 180 / 300 angles apply: `diene_v1` covers the diene
C-C single bond only, not enol ether C-O, enamine C-N, acid C-OH or nitrosoarene C-N rotors.

Extra check, not in the SPEC (report only): with default options each of these species used
openconf with no fallback, and no pool member contradicted the stereo its SMILES states.

### PM7

First CPU suite after the flip (host line, job `exec0100-02-pm7`): 26 failed, 4463 passed, 1
skipped, 248 deselected. No failure was a product defect.

| Tests (count) | Why they failed on openconf | Class | Change |
|---|---|---|---|
| `test_conformers_generate.py`: `test_torsion_free_pass_samples_s_cis_side` (2), `test_without_torsion_free_pass_no_s_cis_side` (2), `test_members_in_smiles_atom_order`, `test_embedding_failure_is_typed`, `test_pre_dedup_keeps_distinct_and_drops_duplicates`, `test_seed_is_reordered_and_always_survives` (8) | ETKDG passes, counts, ids and errors | a | `sampler: etkdg` |
| `test_option_defaults_and_stage_options` (1) | its literal is ETKDG's stage options; openconf's default literal is pinned in `test_minima_sampler.py` | a | `sampler: etkdg` |
| `test_frequency_dispositions.py` (3), `test_species_topology.py` (3), `test_push_rededup.py` (1), `test_cure_adoption.py` (1) | they count the two records and the call order of a 4-embed ETKDG butane pool; openconf finds anti and both gauche, so one is dropped `mirror_partner` | a | `orchestrator_helpers.butane()` is `sampler: etkdg` |
| `test_species_runner.py::test_constrained_point` (1) | start geometry was ETKDG's first member; openconf's is anti, and holding it at 0 deg broke UFF bond perception | a | the start uses the spec's (ETKDG) options |
| `test_no_embedding_plan.py` byte pins (2), `test_plan_compat_v090.py` projections (3) | pins taken before v0.10.0 (start geometry moves G by about 1e-5 relative) | b | `etkdg_plan()` test-side; the pins are unchanged |
| `test_reporting.py` (2), `test_five_tier_harness.py` (1) | the summary now writes `samplers.csv` | c | file list gains `samplers.csv` |

Class c, for TJ's Phase 3 row: the summary writes one more file, `samplers.csv`.

In the b-class no-embedding test, two differences are asserted and then set to the pinned form
before the comparison: `plan_sha256` (the plan now carries `sampler: etkdg`) and
`species_conformers[].sampler_used`. `test_seed_survives_even_when_duplicating_an_embedding`
passed but asserted ETKDG ids, so it also got `sampler: etkdg` (not one of the 26).

## Full checks

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1198 files |
| `uv run --no-sync mypy` | 0 | 105 source files |
| host line job `exec0100-02-extras`: `pytest -q -p no:cacheprovider` | 0 | numpy 2.4.6; 4489 passed, 1 skipped, 248 deselected |
| host line job `exec0100-02-noextras` (scratch venv) | 0 | numpy 2.5.5; 4486 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` | 0 | 3360 tracked files, 0 violations |

Host line command: `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job
<name> --rig eta-rxncat-hacf --ram-mb 4096 -- bash <tmp>/suite.sh <label> <repo> <python>`. The
script's first step is the blocking host check (passed for the PM7 run and both final runs); it
then runs `timeout 5400 <python> -m pytest -q -p no:cacheprovider` with the disk `TMPDIR` and
`ETA_RXNCAT_XTB`. This is the form in which the oracle's `pytest` was run (the venv's Python, so
nothing syncs). The 248 deselected tests (e2e, slow, gpu,
xtb, MLIP) were not run, including `test_e2e5_tier1_dimethoxybutadiene.py`; it is unedited, and
its both-classes gate now applies to the openconf default (slice 05 reruns the heavy tiers).

The no-extras venv: `uv export --frozen --no-emit-project`, `uv pip install --offline -r`, then
`uv pip install --offline --no-deps -e <repo>`.

## Ledger and progress

- `ensure-node --from-spec` exit 2 (no `node_id` in the SPEC). No new source file, so no new node;
  `ensure-node --id eta_rxncat_conformers --spec-refs OPR.0.10.0.2` exit 0, `validate` ok.
- `hyper_codegraph.py index` exit 0, then `hypergraph_updater.py --from-diff e909056 --apply
  --slice OPR.0.10.0.2 --json` exit 0, run once. Dirty: cli, conformers, core, hw_probe,
  openconf_sampler, reporting, review, scaffold, scheduler, species_runner, store.
  `lore_stale_candidates` empty. Unmapped: mission files, untracked files, and the new
  `tests/unit/test_dump_stability.py`.
- The ledger moved mid-slice: slice 01's audit closed in this checkout with `2ad7c51`
  (apply-review and slice 01 records) while this slice's suites ran. Nothing was rebased; this
  slice's ledger steps ran on top of it, and the `--from-diff e909056` range therefore lists slice
  01's mission files too.

## Deviations and judgment calls for the audit

1. `orchestrator/scheduler.py` was edited outside `hacf_touches` (four lines: the record could not
   carry `sampler_used` without it).
2. A metal species that openconf cannot build ends `stopped` with reason
   `stopped:openconf_failed:<code>`: the scheduler's class for a fault that is not the template's.
   The scheduler was not changed for this.
3. The fallback's `conformer_search` row is keyed with the openconf stage options and the first
   ETKDG member, so it collides with neither other path.
4. `torsion_supplement_sha256` is written for `diene_v1` only; a fallback pool carries no torsion
   fields.
5. `DIENE_V1` is the function `torsion_library("diene_v1")` plus `DIENE_V1_SHA256`, so a mismatch
   raises at the call, not at import. The adapter's `OpenconfSettings.torsion_supplement` defaults
   `none`; `ConformerOptions` defaults `diene_v1`.
6. `refine.py` is unchanged: a `reoptimize` refine level on default options runs openconf and then
   keeps only the seeds (wasted work; it records `openconf`).
7. RunData's conformer set carries `sampler_used` and the reason, not the torsion fields. A legacy
   set reads `etkdg`. `samplers` has one row per record (components can repeat identical rows).
   `SUMMARY_SCHEMA` stays 1.
8. Under openconf the seed members' ids start at m (the openconf count), not 2n.
9. YAML plans are checked by pinned `plan_sha256`, not byte-equality (a hand-written file has no
   canonical bytes).
10. No CHANGELOG or README entry (not in the touches); the release notes need the new default.
11. Seat slips: one `grep -l` over `tests` also searched `tests/candidate_outputs/` (SR-3; file
    names only were printed, no content read), and `conformers/generate.py` was edited once through
    a written Python script instead of Edit.
