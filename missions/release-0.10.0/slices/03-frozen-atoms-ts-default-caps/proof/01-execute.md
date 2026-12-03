---
slice: OPR.0.10.0.3
candidate_sha: b56e386
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0; pytest
  4529 (extras) and 4526 (no extras) passed via the host line; xtb TS seams 6
  passed; PM2 max delta 3.7e-10 A across forks; PM7 47 classified (a 35, b 6, c
  6); scrub 0"
---

# Execute proof: OPR.0.10.0.3 frozen atoms, openconf TS default, recorded caps

Builder record, not a QA verdict. `Start` is `45447bf`; the code commit is `b56e386`. The task
ticks, field note, progress rows and ledger flags follow in the closing commit. No push, no tag.
`<home>` stands for the home directory, `<tmp>` for the seat's disk scratch.

Targeted command used below: `OMP_NUM_THREADS=1 uv run --no-sync pytest -p no:cacheprovider -v
tests/unit/conformers/test_ts_openconf.py tests/unit/orchestrator/test_frozen_atoms.py
tests/unit/test_openconf_sampler.py tests/unit/test_dump_stability.py`: 185 passed, exit 0.

## 1. Frozen atoms (requirement 1)

- Reasons and contract: `test_frozen_atoms_name_every_reason`,
  `test_frozen_atoms_refuse_an_atom_out_of_range[forming|core|selectivity]`,
  `test_the_frozen_contract_refuses_a_malformed_set[unordered|mismatch|reason_order|no_reason]`.
- Bind codes: `test_the_bind_codes[range|duplicate|cover_all]` give
  `selectivity_atom_out_of_range:T:a:4`, `selectivity_atom_duplicate:T:a:0`,
  `frozen_atoms_cover_all:T:a`.
- Use sites: `test_the_record_and_every_view_state_the_frozen_atoms` (the sampler receives the
  frozen set; record, RunData, bundle table, `samplers.csv`),
  `test_pre_relaxation_holds_the_frozen_atoms`; graft pre-relaxation in `test_ts_fallback.py`.
- Declared atoms: `test_a_declared_selectivity_atom_is_frozen_and_not_active`,
  `test_a_plan_without_selectivity_atoms_dumps_no_key`.
- P-RFO takes no frozen set (no change to the TS search call).

Fake-engine record excerpt (`ts_units[0].frozen_atoms`):

```
{"indices": [0,1,2,3,4,5,6,7], "reasons": {"0": ["active","face_closure"], "1": ["active","face_closure"],
 "2": ["active","face_closure"], "3": ["active","face_closure"], "4": ["active","face_closure"],
 "5": ["active","face_closure"], "6": ["face_closure"], "7": ["face_closure"]}}
```

The RunData candidate for the same run carries `"sampler_used":"openconf"` and the identical
`frozen_atoms` object.

## 2. TS default and byte stability (requirement 2)

- `test_default_ts_options_dump_as_v090`: the default `TSEnsembleOptions` dump equals v0.9.0's
  literal; `sampler: etkdg` adds that one key.
- `test_a_ts_ensemble_without_new_fields_dumps_none_of_them`; the committed-record and 16 YAML
  `plan_sha256` pins of slice 02 pass unchanged.
- openconf ensemble sources are `seed` and `openconf:<k>` only (asserted on every toy TS unit;
  real GFN2 on TS1a_n gave `(0,'seed'), (1,'openconf:0')`). ETKDG path:
  `test_etkdg_sampling_has_no_openconf_source`.

## 3. Fallback and metal stop (requirement 3)

`test_an_organic_failure_falls_back_to_etkdg`, `test_a_metal_failure_stops`,
`test_a_host_fault_never_falls_back`,
`test_a_metal_failure_stops_the_node_with_openconfs_code`
(`stopped:openconf_failed:openconf_no_conformers`, not on the ADR-0050 allow-list).

## 4. Caps and metal dedup (requirement 4)

- `test_metal_dedup_suppresses_hydrogens`: CuCl(PtBu3), 43 atoms: 1296 permutations over the
  heavy atoms.
- `test_the_cap_is_reached_by_a_large_metal_complex`: Cu(PtBu3)2+, 81 atoms:
  `DedupCappedError`. This is the "about 100 atoms" case (81).
- Recorded outcome: `test_a_capped_ts_seed_fails_dedup_capped`,
  `test_a_capped_node_is_recorded_and_the_plan_continues`,
  `test_a_capped_species_is_recorded_and_the_plan_continues`.
- `rmsd_heavy_atom_only`: `test_a_metal_ensemble_is_heavy_atom_and_records_the_truncation` (TS) and
  `test_a_metal_species_record_states_heavy_atom_rmsd[Cu-True|C-None]` (species).

## 5. PM1, proline_N, PM2 (requirement 5)

### PM1

CPU, numpy 2.5.5, seed 42, one thread, `diene_v1`, `N_Anti_12`. Frozen
`[3,4,6,7,8,9,10,11,12]` (3, 4, 6 active; 7, 8, 10, 11 active and face closure; 9, 12 face
closure). 96 automorphisms, face `(1,)`. Every run: frozen drift 0, no face lost.
Cells are returned / pool / distinct after pre-dedup against the seed.

| Preset | window 10 | window 100 | preset's own window | wall s (10 / 100) |
|---|---|---|---|---|
| rapid | 2/2/1 | 5/5/4 | 2/2/1 | 0.0 / 0.1 |
| ensemble | 1/2/1 | 1/6/1 | 1/2/1 | 0.2 / 0.2 |
| spectroscopic | 1/2/1 | 1/6/1 | 1/2/1 | 0.3 / 0.3 |
| docking | 2/2/1 | 5/5/4 | 2/2/1 | 0.2-0.3 / 0.4 |
| analogue | 1/2/1 | 1/6/1 | 1/2/1 | 0.1 / 0.2 |
| macrocycle | 1/3/1 | 1/9/1 | 1/9/1 | 0.9 / 0.9 |
| transition_metal | 2/2/1 | 3/3/2 | 3/3/2 | 0.2 / 0.2 |

Choice: `rapid` (best distinct count over windows 10 and 100; it ties `docking` at 4 and has the
smaller wall).

### proline_N offline

`test_proline_gives_a_distinct_openconf_sample` prints (source, face, force-field energy):
`[('openconf:0', (1,), 54.990229182431285)]`. Frozen atoms are byte-equal before the reset
(`test_the_proline_search_keeps_the_frozen_atoms_before_any_reset`).

### PM2 (Cu TS `search_from_pose`, transition_metal, seed 42, window 100)

| Fork | Conformers | Two calls byte-equal |
|---|---|---|
| numpy 2.4.6 (`.venv`) | 10 | yes |
| numpy 2.5.5 (scratch venv) | 10 | yes |

Max |delta| across forks over 10 x 95 x 3 coordinates: 3.7e-10 Angstrom (limit 1e-6). The within-fork
test `test_the_cu_ts_search_is_byte_equal_within_this_numpy` ran in both full suites.

## 6. Donor-metal bonds (requirement 6, R10c)

Same Cu TS file and settings; "before" loads `openconf_sampler.py` as of `45447bf`.

| | P0-Cu78 | P1-Cu78 | C80-Cu78 | C81-Cu78 | Cu78-H79 | Radicals | Samples |
|---|---|---|---|---|---|---|---|
| before | SINGLE | SINGLE | DATIVE | DATIVE | SINGLE | one on P0, one on P1 | 7 |
| after | DATIVE | DATIVE | DATIVE | DATIVE | SINGLE | none | 10 |

(Before, RDKit's own cleanup already made the two carbene bonds dative.) Sanitize, planarity
(< 0.1 Angstrom) and sampling all pass, so nothing stopped. Re-pinned in
`test_the_cu_ts_builds_and_searches_with_planar_aryl_rings`: radicals `[P 1, P 1]` to none, 7 to 10
samples. New: `test_the_cu_ts_donor_bonds_are_dative_and_cu_hydride_is_single`.

## PM7 (TS part)

Counted from the failures this seat saw after the flip (subset runs of
`tests/unit/{conformers,core,orchestrator}` plus the xtb seam run). Not product defects, except
that some of them also hit a bug in this slice's own new code (`FrozenAtoms.reasons` did not
survive a JSON round trip), fixed in `core/selectivity_models.py`.

| Tests (count) | Why | Class | Change |
|---|---|---|---|
| `test_ts_ensemble.py` (12), `test_ts_ensemble_guards.py` (4), `test_ts_topology_record.py` (2), `test_cure_adoption.py` (4) | they count ETKDG and perturbation samples | a | `sampler: etkdg` |
| `test_scheduler_units.py` (1), `test_ts_fallback.py::test_the_fallback_passes_the_stall_cap` (1) | same | a | `sampler: etkdg` |
| `test_ts_fallback_seed_checks.py` (3), `test_no_embedding_ensemble.py` (3), `test_no_embedding_plan.py` cannot-embed (3) | they test the ETKDG path and patched the old sampler entry point | a | `sampler: etkdg`; patch `search_ts_samples` |
| `test_seams_ts_gfn2.py` TX2, TX3 (2, xtb) | they need an extra ETKDG sample (below) | a | `sampler: etkdg` |
| `test_plan_compat_v090.py` (4), `test_no_embedding_plan.py` byte pins (2) | pins taken before v0.10.0 | b | `etkdg` and core-only freeze test-side; pins unchanged |
| `test_ts_fallback.py` graft pre-relax key (2) | the graft pre-relaxation now holds the frozen set | c | the tests build the key over that set |
| `test_run_plan.py::test_codes_are_the_closed_set` (1) | three new bind codes | c | 12 to 15 codes |
| `test_sampler_records.py` legacy (1) | TS ensembles now state a sampler; the summary has `ts` rows | c | re-pinned |
| `test_scheduler_wiring.py` species reasons (1) | `run_species` split for `dedup_capped` | c | scans `_run_species` too |
| `test_terminal_face_ensemble.py` (1) | patched the old sampler entry point | c | patches `search_ts_samples` |

Totals: a 35, b 6, c 6. Besides these, `test_openconf_sampler.py`'s Cu TS pins moved by design (T18,
section 6). Class c for TJ's Phase 3 row: graft pre-relaxation and its cache key now hold core plus
face closure; three new bind codes; `samplers.csv` gains `kind=ts` rows.

`freeze_core_only` (test_scheduler.py) is needed for the b pins because no plan option restores the
core-only freeze (US-6).

What TX2 and TX3 saw on openconf (real GFN2, job `exec0100-03-diag`):

- TX2 (TS1a_n): the one `openconf:0` sample re-converged onto the seed's saddle (RMSD 9e-7 Angstrom,
  dG 3e-6 kcal/mol) and, a hair lower, kept the merge; the seed index is not a member.
- TX3 (ethyl candidate, endo): openconf returned no sample distinct from the seed; the ensemble is
  the seed alone.

Both used `n_embed=1, n_perturb=1, max_research=1`. The selectivity seam (TX4, TX5) passes on the
openconf default, unedited.

## Full checks (at `b56e386`'s content)

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1203 files |
| `uv run --no-sync mypy` | 0 | 105 source files |
| host line job `exec0100-03-seams`: `pytest -m xtb` on the two TS seam files | 0 | 6 passed |
| host line job `exec0100-03-extras`: `pytest -q -p no:cacheprovider` | 0 | numpy 2.4.6; 4529 passed, 1 skipped, 248 deselected |
| host line job `exec0100-03-noextras` (scratch venv) | 0 | numpy 2.5.5; 4526 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` (files staged) | 0 | 3367 tracked files, 0 violations |

Host line command: `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job
<name> --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <tmp>/suite.sh <label> <repo>
<python> <timeout> [args]`. The script's first step is the blocking host check (passed every time);
it then runs `timeout <s> <python> -m pytest -p no:cacheprovider -q` with the disk `TMPDIR`,
`ETA_RXNCAT_XTB` and one thread. The first seam run exited 1 (the TX2 and TX3 failures above).
The other deselected tests (e2e, slow, gpu, MLIP, other xtb files) were not run.

## Ledger and progress

- The ledger moved mid-slice: slice 02's audit closed in this checkout with `b42f3f8`. Nothing was
  rebased; this slice's ledger steps ran on top of it.
- Ledger commands and results are in the closing commit and the hand-back.

## Deviations and judgment calls for the audit

1. PM1 rule reading: "most distinct" was taken as the best count over windows 10 and 100. Summing the
   two windows would also tie `rapid` with `docking`; at each preset's own window
   `transition_metal` has the most (2), so that reading would pick it.
2. `plan_from_candidate` (EnumerationPlan templates) does not carry `selectivity_atoms`: those get
   frozen-atom parts 1 and 2 only (mission T8).
3. `orchestrator/selectivity.py::run_selectivity` is not a listed site and is unchanged.
4. The SPEC's `TSEnsembleResult` fields are on `TSEnsemble` (the record model). Refined TS units carry
   no `frozen_atoms`.
5. `sampler_used` is `None` when nothing was sampled (seed failure, `dedup_capped`, metal stop).
6. `ff_energy_kcal_mol`, `generated_before_truncation` and `truncated_by_ff_energy` are TS-only;
   `rmsd_heavy_atom_only` is on TS ensembles and species records, not in RunData or the summary.
7. A species stopped by `dedup_capped` records the reason only (its stalls and audits are dropped).
8. `samplers.csv` gets `kind=ts` rows only for records that state a TS sampler, so older summaries
   keep their bytes.
9. ETKDG embeds nothing for `N_Anti_12`'s 24-atom fragment, with v0.9.0's core-only anchor too. So an
   organic openconf failure on proline_N would end `seed:no_embedding`. Not changed here; ETKDG-path
   tests use TS1a_n.
10. The `core_indices` parameter of the ensemble runner keeps its name and now receives the frozen set.
11. No CHANGELOG, README, ADR or lore edit (ADR-0043's proposed amendment is not part of the tasks).
12. Seat slip: the first two background host jobs (seams, diag) did not end with the
    `rig send` wake to the lead; the final batch does.
