# Dedup regression inventory (v0.10.4, slice 09, ADR-0098)

What the exact graph-consistent pairing (ADR-0098) changes for the records, fixtures and stored
blocks the project already holds. Nothing was re-run to make this page: every number below comes
from a committed record, or from the four stored CREST blocks run offline through the wired path.
The lead and TJ decide on any re-run. Scripts (all eta's own code; no third-party code or data was
read): `docs/prd/v0.10.4/dedup_regression/{inventory.py, inventory_b.py, recorded_merges.py,
verdicts.py, blocks.py, pin_diff.py, probe_pairs.py, repin.py, tree_range.py}`.

## Summary

| Item | Result |
|---|---|
| (a) did a dedup run | 82 `scheduler_run.json` under `tests/fixtures`: 22 **cannot move** (nothing was compared), 60 hold a dedup (table 1) |
| (b) the RECORDED TS-ensemble merges, taken again | **269 recorded merges** in 29 TS units (21 of the 27 `run_data.json`); all 269 re-derived with the wired pairing; **269 still merge, 0 split: unchanged** (table 2). No merge changes, so no ΔG row or node-G change exists |
| (b) the kept members | 27 `run_data.json` scanned; **0 merges the pairing would now make**; 3 species groups cannot be judged offline (table 3) |
| (c) what a re-run would take | only what no record stores: the sampler's pre-dedup drops, the species dedup drops, and the recorded merges of the records with no `run_data.json` (v0.9.0 and v0.10.0 t3 to t5). 37 distinct re-runs, 6,898 s of recorded wall time (table 4) |
| (d) the four stored blocks through the wired path | **NHC 51, CPA 17, Ru TS_cis 24, Ru TS_trans 13: all four reproduce slice 11's page** (table 5) |

## (a) Which records ran a dedup, and the verdict of each

`verdicts.py` reads every `scheduler_run.json` and joins it with `recorded_merges.py`'s result
(section (b), recorded merges). A TS dedup ran when the record holds more than one sample or any
merge; a species dedup ran when a species ensemble holds more than one conformer. The verdicts:

* **cannot move**: nothing was compared (a seeds-only run, a one-state species, a seed alone), so
  count first builds nothing and no byte can change. The released CPA, NHC and Ru case records
  (v0.10.1 to v0.10.3, GFN2 and UMA) are all here.
* **unchanged**: a recorded merge whose two samples' geometry is stored, taken again with the
  wired pairing, and still a merge.
* **needs a re-run**: only what the record does not store, named in the table: the starts the
  sampler dropped before optimisation (no geometry is kept), the conformers a species dedup dropped
  (the record names the source ids only), and the recorded merges of a record whose samples'
  geometry is in no committed file (the records without a `run_data.json`).

The projected wall time of a re-run is the wall time the run that made the record recorded (table 1:
the record's own `timings.wall_time_s`; table 4: the command's `walls.json` total where one exists,
which for the per-pathway `t5` runs is the whole command): a lower bound, since the pairing can keep
a start the table dropped and each further start adds one relaxation.

Table 1 (every `scheduler_run.json` under `tests/fixtures`; `runs/<x>` rows are copies of the
command their parent directory holds):

| record | recorded TS merges | taken again with the pairing | not stored: needs a re-run | re-run plan | engine, --ram-mb | projected wall (s) |
|---|---|---|---|---|---|---|
| v0.10.0/crest_cu_ts.uma | 1 | unchanged: 1 of 1 re-derived, all still merge | sampler pre-dedup drops (4 kept starts) | tests/fixtures/v0.10.0/crest_cu_ts.uma/plan.json | UMA, 7168 | 552 |
| v0.10.0/crest_t5.uma | 34 | unchanged: 34 of 34 re-derived, all still merge | sampler pre-dedup drops (34 kept starts); species dedup drops (3 ensembles) | tests/fixtures/v0.10.0/crest_t5.uma/plan.json | UMA, 7168 | 343 |
| v0.10.0/cu_min.uma/species | - | - | species dedup drops (1 ensembles) | tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml (written by tests/e2e/cu_minimum.py at run time) | UMA, 7168 | 236 |
| v0.10.0/cu_ts.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/cu_ts.uma | - | - | sampler pre-dedup drops (2 kept starts) | tests/fixtures/v0.10.0/cu_ts.uma/plan.json | UMA, 7168 | 440 |
| v0.10.0/t1.gfn2/runs/main | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t1.gfn2/runs/main/plan.json | GFN2, 4096 | 17 |
| v0.10.0/t1.gfn2 | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t1.gfn2/plan.json | GFN2, 4096 | 17 |
| v0.10.0/t1.uma/runs/main | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t1.uma/runs/main/plan.json | UMA, 7168 | 34 |
| v0.10.0/t1.uma | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t1.uma/plan.json | UMA, 7168 | 34 |
| v0.10.0/t2.gfn2/runs/gas | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t2.gfn2/runs/main | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t2.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t2.uma/runs/gas | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t2.uma/runs/main | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t2.uma | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t3.gfn2/runs/main | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t3.gfn2/runs/main/plan.json | GFN2, 4096 | 18 |
| v0.10.0/t3.gfn2 | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t3.gfn2/plan.json | GFN2, 4096 | 18 |
| v0.10.0/t3.uma/runs/main | 3 | not stored | the 3 recorded merges (no geometry beside the record); sampler pre-dedup drops (3 kept starts) | tests/fixtures/v0.10.0/t3.uma/runs/main/plan.json | UMA, 7168 | 57 |
| v0.10.0/t3.uma | 3 | not stored | the 3 recorded merges (no geometry beside the record); sampler pre-dedup drops (3 kept starts) | tests/fixtures/v0.10.0/t3.uma/plan.json | UMA, 7168 | 57 |
| v0.10.0/t4.gfn2/runs/pruned | 2 | not stored | the 2 recorded merges (no geometry beside the record); sampler pre-dedup drops (2 kept starts) | tests/fixtures/v0.10.0/t4.gfn2/runs/pruned/plan.json | GFN2, 4096 | 20 |
| v0.10.0/t4.gfn2/runs/unmapped | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t4.gfn2/runs/unmapped/plan.json | GFN2, 4096 | 19 |
| v0.10.0/t4.gfn2 | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t4.gfn2/plan.json | GFN2, 4096 | 19 |
| v0.10.0/t4.uma/runs/pruned | 4 | not stored | the 4 recorded merges (no geometry beside the record); sampler pre-dedup drops (4 kept starts) | tests/fixtures/v0.10.0/t4.uma/runs/pruned/plan.json | UMA, 7168 | 33 |
| v0.10.0/t4.uma/runs/unmapped | 2 | not stored | the 2 recorded merges (no geometry beside the record); sampler pre-dedup drops (2 kept starts) | tests/fixtures/v0.10.0/t4.uma/runs/unmapped/plan.json | UMA, 7168 | 32 |
| v0.10.0/t4.uma | 2 | not stored | the 2 recorded merges (no geometry beside the record); sampler pre-dedup drops (2 kept starts) | tests/fixtures/v0.10.0/t4.uma/plan.json | UMA, 7168 | 32 |
| v0.10.0/t5.gfn2/runs/TS_dma_N | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t5.gfn2/runs/TS_dma_N14 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t5.gfn2/runs/TS_dma_O | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.0/t5.gfn2/runs/TS_proline_N | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t5.gfn2/runs/TS_proline_N/plan.json | GFN2, 4096 | 134 |
| v0.10.0/t5.gfn2/runs/TS_proline_O | - | - | species dedup drops (3 ensembles) | tests/fixtures/v0.10.0/t5.gfn2/runs/TS_proline_O/plan.json | GFN2, 4096 | 95 |
| v0.10.0/t5.gfn2 | - | - | species dedup drops (3 ensembles) | tests/fixtures/v0.10.0/t5.gfn2/plan.json | GFN2, 4096 | 95 |
| v0.10.0/t5.uma/runs/TS_dma_N | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t5.uma/runs/TS_dma_N/plan.json | UMA, 7168 | 30 |
| v0.10.0/t5.uma/runs/TS_dma_N14 | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t5.uma/runs/TS_dma_N14/plan.json | UMA, 7168 | 33 |
| v0.10.0/t5.uma/runs/TS_dma_O | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts) | tests/fixtures/v0.10.0/t5.uma/runs/TS_dma_O/plan.json | UMA, 7168 | 43 |
| v0.10.0/t5.uma/runs/TS_proline_N | 1 | not stored | the 1 recorded merges (no geometry beside the record); sampler pre-dedup drops (1 kept starts); species dedup drops (1 ensembles) | tests/fixtures/v0.10.0/t5.uma/runs/TS_proline_N/plan.json | UMA, 7168 | 34 |
| v0.10.0/t5.uma/runs/TS_proline_O | - | - | species dedup drops (3 ensembles) | tests/fixtures/v0.10.0/t5.uma/runs/TS_proline_O/plan.json | UMA, 7168 | 125 |
| v0.10.0/t5.uma | - | - | species dedup drops (3 ensembles) | tests/fixtures/v0.10.0/t5.uma/plan.json | UMA, 7168 | 125 |
| v0.10.1/cpa-aza-cope-falcone2021.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.1/cpa-aza-cope-falcone2021.uma | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.2/nhc-michael-wang2020.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.2/nhc-michael-wang2020.uma | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.3/ru-metathesis-martinez2022.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.10.3/ru-metathesis-martinez2022.uma | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.8.0/dft_ts1a_n | 9 | unchanged: 9 of 9 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/dft_ts1a_n/plan.json | DFT (capped scope), 6144 | 384 |
| v0.8.0/hf13_01.uma | 9 | unchanged: 9 of 9 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_01.uma/plan.json | UMA, 7168 | 205 |
| v0.8.0/hf13_02.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_02.uma/plan.json | UMA, 7168 | 97 |
| v0.8.0/hf13_03.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_03.uma/plan.json | UMA, 7168 | 104 |
| v0.8.0/hf13_04.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_04.uma/plan.json | UMA, 7168 | 120 |
| v0.8.0/hf13_05.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_05.uma/plan.json | UMA, 7168 | 126 |
| v0.8.0/hf13_06.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_06.uma/plan.json | UMA, 7168 | 160 |
| v0.8.0/hf13_07.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_07.uma/plan.json | UMA, 7168 | 108 |
| v0.8.0/hf13_08.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_08.uma/plan.json | UMA, 7168 | 143 |
| v0.8.0/hf13_09.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_09.uma/plan.json | UMA, 7168 | 114 |
| v0.8.0/hf13_10.uma | 9 | unchanged: 9 of 9 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_10.uma/plan.json | UMA, 7168 | 221 |
| v0.8.0/hf13_11.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_11.uma/plan.json | UMA, 7168 | 132 |
| v0.8.0/hf13_12.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_12.uma/plan.json | UMA, 7168 | 108 |
| v0.8.0/hf13_13.uma | 10 | unchanged: 10 of 10 re-derived, all still merge | sampler pre-dedup drops (10 kept starts) | tests/fixtures/v0.8.0/hf13_13.uma/plan.json | UMA, 7168 | 121 |
| v0.8.0/kill_resume_mid_job.xtb | 19 | unchanged: 19 of 19 re-derived, all still merge | sampler pre-dedup drops (20 kept starts) | no stand-alone plan: tests/e2e/test_v080_tier4.py `test_kill_resume` builds it | GFN2, 4096 | 141 |
| v0.8.0/t4_pruned.uma | 20 | unchanged: 20 of 20 re-derived, all still merge | sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.8.0/t4_pruned.uma/plan.json | UMA, 7168 | 209 |
| v0.8.0/t4_pruned.xtb | 20 | unchanged: 20 of 20 re-derived, all still merge | sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.8.0/t4_pruned.xtb/plan.json | GFN2, 4096 | 218 |
| v0.8.0/t4_unmapped.uma | 19 | unchanged: 19 of 19 re-derived, all still merge | sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.8.0/t4_unmapped.uma/plan.json | UMA, 7168 | 272 |
| v0.8.0/t4_unmapped.xtb | 19 | unchanged: 19 of 19 re-derived, all still merge | sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.8.0/t4_unmapped.xtb/plan.json | GFN2, 4096 | 165 |
| v0.9.0/t1.gfn2/runs/main | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.9.0/t1.gfn2/runs/main/plan.json | GFN2, 4096 | 88 |
| v0.9.0/t1.gfn2 | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.9.0/t1.gfn2/plan.json | GFN2, 4096 | 88 |
| v0.9.0/t1.uma/runs/main | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.9.0/t1.uma/runs/main/plan.json | UMA, 7168 | 70 |
| v0.9.0/t1.uma | - | - | species dedup drops (1 ensembles) | tests/fixtures/v0.9.0/t1.uma/plan.json | UMA, 7168 | 70 |
| v0.9.0/t2.gfn2/runs/gas | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t2.gfn2/runs/main | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t2.gfn2 | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t2.uma/runs/gas | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t2.uma/runs/main | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t2.uma | - | cannot move (count first: nothing compared) | - | - | - | - |
| v0.9.0/t3.gfn2/runs/main | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t3.gfn2/runs/main/plan.json | GFN2, 4096 | 182 |
| v0.9.0/t3.gfn2 | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t3.gfn2/plan.json | GFN2, 4096 | 182 |
| v0.9.0/t3.uma/runs/main | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t3.uma/runs/main/plan.json | UMA, 7168 | 227 |
| v0.9.0/t3.uma | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t3.uma/plan.json | UMA, 7168 | 227 |
| v0.9.0/t4.gfn2/runs/pruned | 20 | not stored | the 20 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.gfn2/runs/pruned/plan.json | GFN2, 4096 | 184 |
| v0.9.0/t4.gfn2/runs/unmapped | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.gfn2/runs/unmapped/plan.json | GFN2, 4096 | 177 |
| v0.9.0/t4.gfn2 | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.gfn2/plan.json | GFN2, 4096 | 177 |
| v0.9.0/t4.uma/runs/pruned | 20 | not stored | the 20 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.uma/runs/pruned/plan.json | UMA, 7168 | 163 |
| v0.9.0/t4.uma/runs/unmapped | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.uma/runs/unmapped/plan.json | UMA, 7168 | 139 |
| v0.9.0/t4.uma | 19 | not stored | the 19 recorded merges (no geometry beside the record); sampler pre-dedup drops (20 kept starts) | tests/fixtures/v0.9.0/t4.uma/plan.json | UMA, 7168 | 139 |

82 records: {'cannot move': 22, 'recorded merges unchanged': 21, 'recorded merges not stored': 24, 'records needing a re-run': 60}

## (b) The recorded merges, taken again

`run_data.json` stores the final geometry of every optimised sample (the frequency stage), the
merged ones included, and `scheduler_run.json` beside it records each merge as `kept_index` and
`merged_index`. So each recorded decision can be taken again with the wired pairing. `recorded_merges.py`
builds the `EnsemblePairing` over the unit's samples (the guard, the rotor set, the reference graph:
`perceive_bonds` of the seed united with the plan's forming bonds, read from the plan beside the
record; where none sits beside it the perceived bonds alone, marked in the table), and compares each
recorded pair at the record's own `rmsd_dedup_angstrom` (0.125) with `lt`, as site 2 does. ADR-0044's
face equality is not decided by the pairing and is unchanged, so the RMSD and displacement verdict is
the whole change. The structures are every sample with a stored geometry: a superset of the
candidates the run's pairing was built over (the guard's spreads are taken over them).

Result: **269 recorded merges, 269 re-derived, 269 still merge, 0 split.** The merged members are
re-converged copies of one saddle (largest RMSD now 0.0011 Å, largest displacement 0.005 Å), nowhere
near 0.125 Å or D = 0.781 Å. The run is 1.4 s and 106 MB (outside the host line: a single process
over committed JSON; the disclosure is in the proof).

Table 2 (a unit appears when its record holds merges; 21 of the 27 `run_data.json` hold some):

| run_data.json | TS @ level | samples (geometry stored) | recorded merges | re-derived | still merge | split | largest RMSD now (A) | largest displacement (A) | in_gap | reference graph |
|---|---|---|---|---|---|---|---|---|---|---|
| tests/fixtures/v0.10.0/crest_cu_ts.uma/run_data.json | cu_ts @ uma | 5 (5) | 1 | 1 | 1 | 0 | 0.0011 | 0.005 | 0 | perceived + forming |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | TS_dma_N @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | TS_dma_N14 @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | TS_dma_O @ uma | 10 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | TS_proline_N @ uma | 6 (6) | 5 | 5 | 5 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/dft_ts1a_n/run_data.json | TS1a_n @ uma | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_01.uma/run_data.json | TS1b_x @ uma | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_02.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_03.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_04.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_05.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_06.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_07.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_08.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_09.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_10.uma/run_data.json | TS1b_x @ uma | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_11.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_12.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/hf13_13.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/kill_resume_mid_job.xtb/run_data.json | TS1a_n @ gfn2 | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived only |
| tests/fixtures/v0.8.0/kill_resume_mid_job.xtb/run_data.json | TS1a_x @ gfn2 | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived only |
| tests/fixtures/v0.8.0/t4_pruned.uma/run_data.json | TS1b_n @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_pruned.uma/run_data.json | TS1b_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_pruned.xtb/run_data.json | TS1b_n @ gfn2 | 11 (11) | 10 | 10 | 10 | 0 | 0.0008 | 0.001 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_pruned.xtb/run_data.json | TS1b_x @ gfn2 | 11 (11) | 10 | 10 | 10 | 0 | 0.0004 | 0.001 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_unmapped.uma/run_data.json | TS1a_n @ uma | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_unmapped.uma/run_data.json | TS1a_x @ uma | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_unmapped.xtb/run_data.json | TS1a_n @ gfn2 | 11 (10) | 9 | 9 | 9 | 0 | 0.0 | 0.0 | 0 | perceived + forming |
| tests/fixtures/v0.8.0/t4_unmapped.xtb/run_data.json | TS1a_x @ gfn2 | 11 (11) | 10 | 10 | 10 | 0 | 0.0 | 0.0 | 0 | perceived + forming |

TOTAL: 269 recorded merges in 29 TS units of 21 run_data.json; 269 re-derived; 269 still merge; 0 split; 0 not re-derivable.

SPLITS: none (no merge changes, so there is no ΔG or node-G row to report).

The zero-RMSD pairs of the first draft of this page's kept-member scan were these same recorded
merges re-deriving correctly; they were not an instrument error (section below).

## (b) The kept members through the wired path

`inventory_b.py` takes each ensemble a record kept (a TS at one level, or a species at one level),
reads the final geometry of every kept member from `run_data.json`, builds one `EnsemblePairing`
over them (guard, then the free-rotor set; reference graph the perceived bonds of the first member)
and runs the greedy first-kept pass with `compare(..., 0.125, "lt")`. A pair it would merge is a
decision that changes: the old dedup kept both members. There are none.

Two corrections of earlier drafts, recorded because they changed the reading:

* `run_data.json` lists a frequency for every optimised sample, including the ones the ensemble then
  merged away (t5: 40 samples, 4 members, 34 merges), so grouping its geometries by `species_id`
  compared the old dedup's own merges: pairs at RMSD 0.000, the recorded merges re-deriving. That was
  not an instrument error. It is the recorded decisions, which the section above takes again on
  purpose (269 of them, all still merging). This scan asks a different question, so its groups are the
  ensembles the record kept (`scheduler_run.json`; the candidates' `members` where there is none
  beside it): would the pairing now merge two members the old dedup kept apart?
* v2's `TS1a_n` pair with "dG +72.3 kcal/mol" was two levels mixed into one group: `dft_ts1a_n` holds
  the same TS at `m062x` (M06-2X/6-31G*, pyscf, G -310.4321 E_h) and at `uma` (G -310.5474 E_h), and
  `run_data.json` gives both the species id `TS1a_n`. Each level's ensemble has one member. v3
  groups per node and level, so the pair no longer exists.

Table 3 (27 scanned, 27 shown). A group of one is count first: nothing is built or compared. The
released case reviews v0.10.1, v0.10.2 and v0.10.3 are seeds-only (`sampler: seeds_only`, or no
sampler) and each of their four candidates holds one kept member.

Table 3:

| run_data.json | groups | most kept members in a group | kept members | merges now | why |
|---|---|---|---|---|---|
| tests/fixtures/v0.10.0/crest_cu_ts.uma/run_data.json | 1 | 3 | 3 | 0 | 1 group(s) with 2 or more kept members |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | 11 | 10 | 25 | 0 | 3 group(s) with 2 or more kept members |
| tests/fixtures/v0.10.0/cu_min.uma/species/run_data.json | 1 | 6 | 6 | 0 | 1 group(s) with 2 or more kept members |
| tests/fixtures/v0.10.0/cu_ts.gfn2/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.10.0/cu_ts.uma/run_data.json | 1 | 2 | 2 | 0 | 1 group(s) with 2 or more kept members |
| tests/fixtures/v0.10.1/review/run_data.json | 4 | 1 | 4 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.10.2/review/run_data.json | 4 | 1 | 4 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.10.3/review/run_data.json | 4 | 1 | 4 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/dft_ts1a_n/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_01.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_02.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_03.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_04.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_05.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_06.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_07.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_08.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_09.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_10.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_11.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_12.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/hf13_13.uma/run_data.json | 1 | 1 | 1 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/kill_resume_mid_job.xtb/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/t4_pruned.uma/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/t4_pruned.xtb/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/t4_unmapped.uma/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |
| tests/fixtures/v0.8.0/t4_unmapped.xtb/run_data.json | 2 | 1 | 2 | 0 | every group holds at most one kept member: count first, nothing to compare |

scanned 27 run_data.json; shown 27 rows above.

| run_data.json | group | kept members | merges the pairing would now make | cost |
|---|---|---|---|---|
| tests/fixtures/v0.10.0/crest_cu_ts.uma/run_data.json | TS cu_ts @ uma | 3 | none (all kept apart) | 3 rotor H, 1 uncertain, 3 pairs, 0.1 s |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | species product @ uma #0 | 10 | geometry not stored for the kept members | - |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | species proline_enamine @ uma #0 | 7 | none (all kept apart) | 3 rotor H, 0 uncertain, 21 pairs, 0.1 s |
| tests/fixtures/v0.10.0/crest_t5.uma/run_data.json | species propanal @ uma #0 | 2 | geometry not stored for the kept members | - |
| tests/fixtures/v0.10.0/cu_min.uma/species/run_data.json | species cu_min @ uma #0 | 6 | geometry not stored for the kept members | - |
| tests/fixtures/v0.10.0/cu_ts.uma/run_data.json | TS cu_ts @ uma | 2 | none (all kept apart) | 3 rotor H, 1 uncertain, 1 pairs, 0.0 s |

The three groups marked "geometry not stored for the kept members" (`crest_t5` product and
propanal, `cu_min`) are species ensembles whose `run_data.json` stores fewer geometries than the
record holds members; they cannot be judged offline, and they are minima of 10, 2 and 6 kept
conformers whose merges the pairing could change only on a re-run.

## (c) What a re-run would take

Nothing here is re-run. Each row names the plan and the projected wall time; the command is the same
for all, through the host line with the engine's `--ram-mb` (UMA 7168, GFN2 4096, DFT 6144 inside its
capped scope; hostcheck first inside the slot; `ETA_RXNCAT_XTB` set for GFN2):

```
hacf-host.py job run --job <name> --rig eta-rxncat-hacf \
  --ram-mb <N> -- bash -c '<hostcheck> && eta-rxncat run <plan> --store <scratch>/<name>.sqlite --out <scratch>/<name>'
```

What a re-run answers, for every row: which starts the pairing's pre-dedup keeps that the table
dropped (and so whether the ensemble gains a member, with its ΔG and the node G), and for the
species rows which conformers the pairing keeps. For the rows with no `run_data.json` it also
re-derives the recorded merges, which sit in no committed geometry. The recorded merges that a
`run_data.json` holds are NOT in this list: they are unchanged (table 2).

Table 4:

| record | plan | engine, --ram-mb | projected wall (s) |
|---|---|---|---|
| v0.10.0/crest_cu_ts.uma | tests/fixtures/v0.10.0/crest_cu_ts.uma/plan.json | UMA, 7168 | 552 |
| v0.10.0/crest_t5.uma | tests/fixtures/v0.10.0/crest_t5.uma/plan.json | UMA, 7168 | 343 |
| v0.10.0/cu_min.uma/species | tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml (written by tests/e2e/cu_minimum.py at run time) | UMA, 7168 | 236 |
| v0.10.0/cu_ts.uma | tests/fixtures/v0.10.0/cu_ts.uma/plan.json | UMA, 7168 | 440 |
| v0.10.0/t1.gfn2 | tests/fixtures/v0.10.0/t1.gfn2/plan.json | GFN2, 4096 | 17 |
| v0.10.0/t1.uma | tests/fixtures/v0.10.0/t1.uma/plan.json | UMA, 7168 | 34 |
| v0.10.0/t3.gfn2 | tests/fixtures/v0.10.0/t3.gfn2/plan.json | GFN2, 4096 | 18 |
| v0.10.0/t3.uma | tests/fixtures/v0.10.0/t3.uma/plan.json | UMA, 7168 | 57 |
| v0.10.0/t4.gfn2 | tests/fixtures/v0.10.0/t4.gfn2/plan.json | GFN2, 4096 | 39 |
| v0.10.0/t4.uma | tests/fixtures/v0.10.0/t4.uma/plan.json | UMA, 7168 | 65 |
| v0.10.0/t5.gfn2 | tests/fixtures/v0.10.0/t5.gfn2/plan.json | GFN2, 4096 | 456 |
| v0.10.0/t5.uma | tests/fixtures/v0.10.0/t5.uma/plan.json | UMA, 7168 | 265 |
| v0.8.0/dft_ts1a_n | tests/fixtures/v0.8.0/dft_ts1a_n/plan.json | DFT (capped scope), 6144 | 384 |
| v0.8.0/hf13_01.uma | tests/fixtures/v0.8.0/hf13_01.uma/plan.json | UMA, 7168 | 205 |
| v0.8.0/hf13_02.uma | tests/fixtures/v0.8.0/hf13_02.uma/plan.json | UMA, 7168 | 97 |
| v0.8.0/hf13_03.uma | tests/fixtures/v0.8.0/hf13_03.uma/plan.json | UMA, 7168 | 104 |
| v0.8.0/hf13_04.uma | tests/fixtures/v0.8.0/hf13_04.uma/plan.json | UMA, 7168 | 120 |
| v0.8.0/hf13_05.uma | tests/fixtures/v0.8.0/hf13_05.uma/plan.json | UMA, 7168 | 126 |
| v0.8.0/hf13_06.uma | tests/fixtures/v0.8.0/hf13_06.uma/plan.json | UMA, 7168 | 160 |
| v0.8.0/hf13_07.uma | tests/fixtures/v0.8.0/hf13_07.uma/plan.json | UMA, 7168 | 108 |
| v0.8.0/hf13_08.uma | tests/fixtures/v0.8.0/hf13_08.uma/plan.json | UMA, 7168 | 143 |
| v0.8.0/hf13_09.uma | tests/fixtures/v0.8.0/hf13_09.uma/plan.json | UMA, 7168 | 114 |
| v0.8.0/hf13_10.uma | tests/fixtures/v0.8.0/hf13_10.uma/plan.json | UMA, 7168 | 221 |
| v0.8.0/hf13_11.uma | tests/fixtures/v0.8.0/hf13_11.uma/plan.json | UMA, 7168 | 132 |
| v0.8.0/hf13_12.uma | tests/fixtures/v0.8.0/hf13_12.uma/plan.json | UMA, 7168 | 108 |
| v0.8.0/hf13_13.uma | tests/fixtures/v0.8.0/hf13_13.uma/plan.json | UMA, 7168 | 121 |
| v0.8.0/kill_resume_mid_job.xtb | no stand-alone plan: tests/e2e/test_v080_tier4.py `test_kill_resume` builds it | GFN2, 4096 | 141 |
| v0.8.0/t4_pruned.uma | tests/fixtures/v0.8.0/t4_pruned.uma/plan.json | UMA, 7168 | 209 |
| v0.8.0/t4_pruned.xtb | tests/fixtures/v0.8.0/t4_pruned.xtb/plan.json | GFN2, 4096 | 218 |
| v0.8.0/t4_unmapped.uma | tests/fixtures/v0.8.0/t4_unmapped.uma/plan.json | UMA, 7168 | 272 |
| v0.8.0/t4_unmapped.xtb | tests/fixtures/v0.8.0/t4_unmapped.xtb/plan.json | GFN2, 4096 | 165 |
| v0.9.0/t1.gfn2 | tests/fixtures/v0.9.0/t1.gfn2/plan.json | GFN2, 4096 | 88 |
| v0.9.0/t1.uma | tests/fixtures/v0.9.0/t1.uma/plan.json | UMA, 7168 | 70 |
| v0.9.0/t3.gfn2 | tests/fixtures/v0.9.0/t3.gfn2/plan.json | GFN2, 4096 | 182 |
| v0.9.0/t3.uma | tests/fixtures/v0.9.0/t3.uma/plan.json | UMA, 7168 | 227 |
| v0.9.0/t4.gfn2 | tests/fixtures/v0.9.0/t4.gfn2/plan.json | GFN2, 4096 | 361 |
| v0.9.0/t4.uma | tests/fixtures/v0.9.0/t4.uma/plan.json | UMA, 7168 | 302 |

37 distinct re-runs; recorded wall time summed by engine: DFT (capped scope) 384 s; GFN2 1684 s; UMA 4830 s.

## (d): the four stored blocks through the wired path

`blocks.py` runs each stored CREST block the way a TS site now does (`EnsemblePairing.build` over
the saddle and every member, then the greedy first-kept pass at 0.125 A with the operator `lt`),
through the host line (`hacf-host job run`, `--ram-mb 4096`, hostcheck first). Result fields, not
file bytes, are compared: the timing fields differ run to run. Run 12-08 against HEAD `0b472df`
with the slice's working tree.

Table 5:

| Block (sha256 prefix) | Members | Kept | Page (slice 11) | Free-rotor H | Refused rotors | Pairs | Wall | RSS |
|---|---|---|---|---|---|---|---|---|
| NHC TS5RR (c95651da778e9223) | 165 | **51** | 51 | 12 | none | 3689 | 109.2 s | 91 MiB |
| CPA TS-1-major (46aabc98c6327852) | 95 | **17** | 17 | 0 | none | 444 | 21.9 s | 93 MiB |
| Ru TS_cis (7ea43e6fda24038f) | 24 | **24** | 24 | 21 | 1 (`uncertain`) | 276 | 5.9 s | 88 MiB |
| Ru TS_trans (ce1e7c724a974fad) | 13 | **13** | 13 | 24 | none | 78 | 1.6 s | 88 MiB |

All four match; no contact refusal on any block (the one refusal, Ru TS_cis, is the fail-safe
`uncertain`, allowed). NHC ran in 109 s (the host-line projection was 385 s; the cause of the difference is not
measured). Result fields: `<scratch>/v0104-s09/
blocks_<name>.json`.

## What the old fallback code means for the NHC "before" column

`pairing_measure/measure.py before` and `body.py` replayed today's table dedup, including ADR-0096's
heavy-atom fallback on NHC (1,990,656 automorphisms). That fallback is deleted, so at HEAD the NHC
"before" column can no longer be regenerated; the numbers stay in slice 08's page as measured.
