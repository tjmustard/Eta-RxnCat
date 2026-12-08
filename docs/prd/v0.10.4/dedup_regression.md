# Dedup regression inventory (v0.10.4, slice 09, ADR-0098)

What the exact graph-consistent pairing (ADR-0098) changes for the records, fixtures and stored
blocks the project already holds. Nothing was re-run to make this page: every number below comes
from a committed record, or from the four stored CREST blocks run offline through the wired path.
The lead and TJ decide on any re-run. Scripts (all eta's own code; no third-party code or data was
read): `docs/prd/v0.10.4/dedup_regression/{inventory.py, inventory_b.py, blocks.py, pin_diff.py,
probe_pairs.py, repin.py}`.

## Summary

| Item | Result |
|---|---|
| (a) did a dedup run | 82 `scheduler_run.json` under `tests/fixtures`; a dedup ran in 60 (table 1) |
| (b) offline re-derivation on the kept members | 27 `run_data.json` scanned, 27 rows; **0 merges the pairing would now make**; 3 groups cannot be judged offline (table 2) |
| (c) what a re-run would take | the dropped members are in no committed record; table 1 gives each run's recorded wall time |
| (d) the four stored blocks through the wired path | **NHC 51, CPA 17, Ru TS_cis 24, Ru TS_trans 13: all four reproduce slice 11's page** (table 3) |

## (a) and (c): which records hold a dedup, and what a re-run would take

`inventory.py` reads every `scheduler_run.json`. A TS dedup ran when the record holds more than one
sample or any merge; a species dedup ran when a species ensemble holds more than one conformer.
`recorded_wall_s` is the sum of the run's committed `walls.json` (the scheduler wall time of the
command that made it, or the case command's wall time), or `n/a` where the family has no
`walls.json`.

**No record holds the coordinates of a member the old dedup dropped, nor of a pool or
`pre_dedup_survivors` set** (the field is a count and a list of indices, and the artifact store that
held the geometries is not committed). So whether the pairing would have kept a member the old rule
merged cannot be known offline for any of the 60 records: only a re-run answers it, and the wall
time in the last column is the cost of that re-run (a lower bound: a re-run with `crest` or
`openconf` adds the sampler). The new rule can only split what the table merged, never merge more,
except through the free-rotor rule (slice 11), which merges rotamers of free CH3, NH3 and SiH3
groups.

Table 1 (every `scheduler_run.json` under `tests/fixtures`):

| run | eta | ts_units | sampler | samples | members | merges | species_multi | ts_dedup_ran | species_dedup_ran | recorded_wall_s |
|---|---|---|---|---|---|---|---|---|---|---|
| v0.10.0/crest_cu_ts.uma | 0.9.0 | 1 | crest | 5 | 3 | 1 | 0 | True | False | n/a |
| v0.10.0/crest_t5.uma | 0.9.0 | 6 | -,crest | 40 | 4 | 34 | 3 | True | True | n/a |
| v0.10.0/cu_min.uma/species | 0.9.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | n/a |
| v0.10.0/cu_ts.gfn2 | 0.9.0 | 1 | openconf | 1 | 1 | 0 | 0 | False | False | n/a |
| v0.10.0/cu_ts.uma | 0.9.0 | 1 | openconf | 3 | 2 | 0 | 0 | True | False | n/a |
| v0.10.0/t1.gfn2/runs/main | 0.9.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 17 |
| v0.10.0/t1.gfn2 | 0.9.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 17 |
| v0.10.0/t1.uma/runs/main | 0.9.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 34 |
| v0.10.0/t1.uma | 0.9.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 34 |
| v0.10.0/t2.gfn2/runs/gas | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 6 |
| v0.10.0/t2.gfn2/runs/main | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 6 |
| v0.10.0/t2.gfn2 | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 6 |
| v0.10.0/t2.uma/runs/gas | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 28 |
| v0.10.0/t2.uma/runs/main | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 28 |
| v0.10.0/t2.uma | 0.9.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 28 |
| v0.10.0/t3.gfn2/runs/main | 0.9.0 | 2 | openconf | 3 | 2 | 1 | 0 | True | False | 18 |
| v0.10.0/t3.gfn2 | 0.9.0 | 2 | openconf | 3 | 2 | 1 | 0 | True | False | 18 |
| v0.10.0/t3.uma/runs/main | 0.9.0 | 2 | openconf | 5 | 2 | 3 | 0 | True | False | 57 |
| v0.10.0/t3.uma | 0.9.0 | 2 | openconf | 5 | 2 | 3 | 0 | True | False | 57 |
| v0.10.0/t4.gfn2/runs/pruned | 0.9.0 | 2 | openconf | 4 | 2 | 2 | 0 | True | False | 39 |
| v0.10.0/t4.gfn2/runs/unmapped | 0.9.0 | 2 | openconf | 3 | 2 | 1 | 0 | True | False | 39 |
| v0.10.0/t4.gfn2 | 0.9.0 | 2 | openconf | 3 | 2 | 1 | 0 | True | False | 39 |
| v0.10.0/t4.uma/runs/pruned | 0.9.0 | 2 | openconf | 6 | 2 | 4 | 0 | True | False | 65 |
| v0.10.0/t4.uma/runs/unmapped | 0.9.0 | 2 | openconf | 4 | 2 | 2 | 0 | True | False | 65 |
| v0.10.0/t4.uma | 0.9.0 | 2 | openconf | 4 | 2 | 2 | 0 | True | False | 65 |
| v0.10.0/t5.gfn2/runs/TS_dma_N | 0.9.0 | 1 | - | 1 | 0 | 0 | 0 | False | False | 456 |
| v0.10.0/t5.gfn2/runs/TS_dma_N14 | 0.9.0 | 1 | - | 1 | 0 | 0 | 0 | False | False | 456 |
| v0.10.0/t5.gfn2/runs/TS_dma_O | 0.9.0 | 1 | - | 1 | 0 | 0 | 0 | False | False | 456 |
| v0.10.0/t5.gfn2/runs/TS_proline_N | 0.9.0 | 1 | - | 1 | 0 | 0 | 1 | False | True | 456 |
| v0.10.0/t5.gfn2/runs/TS_proline_O | 0.9.0 | 2 | - | 2 | 0 | 0 | 3 | False | True | 456 |
| v0.10.0/t5.gfn2 | 0.9.0 | 2 | - | 2 | 0 | 0 | 3 | False | True | 456 |
| v0.10.0/t5.uma/runs/TS_dma_N | 0.9.0 | 1 | openconf | 2 | 1 | 1 | 0 | True | False | 265 |
| v0.10.0/t5.uma/runs/TS_dma_N14 | 0.9.0 | 1 | openconf | 2 | 1 | 1 | 0 | True | False | 265 |
| v0.10.0/t5.uma/runs/TS_dma_O | 0.9.0 | 1 | openconf | 2 | 1 | 1 | 0 | True | False | 265 |
| v0.10.0/t5.uma/runs/TS_proline_N | 0.9.0 | 1 | openconf | 2 | 1 | 1 | 1 | True | True | 265 |
| v0.10.0/t5.uma/runs/TS_proline_O | 0.9.0 | 2 | - | 2 | 0 | 0 | 3 | False | True | 265 |
| v0.10.0/t5.uma | 0.9.0 | 2 | - | 2 | 0 | 0 | 3 | False | True | 265 |
| v0.10.1/cpa-aza-cope-falcone2021.gfn2 | 0.9.0 | 2 | - | 2 | 0 | 0 | 0 | False | False | 575 |
| v0.10.1/cpa-aza-cope-falcone2021.uma | 0.9.0 | 4 | - | 4 | 4 | 0 | 0 | False | False | n/a |
| v0.10.2/nhc-michael-wang2020.gfn2 | 0.10.1 | 2 | -,seeds_only | 2 | 1 | 0 | 0 | False | False | 3583 |
| v0.10.2/nhc-michael-wang2020.uma | 0.10.1 | 4 | seeds_only | 4 | 4 | 0 | 0 | False | False | n/a |
| v0.10.3/ru-metathesis-martinez2022.gfn2 | 0.10.2 | 2 | - | 2 | 0 | 0 | 0 | False | False | 2295 |
| v0.10.3/ru-metathesis-martinez2022.uma | 0.10.2 | 4 | seeds_only | 4 | 4 | 0 | 0 | False | False | n/a |
| v0.8.0/dft_ts1a_n | 0.7.1 | 2 | - | 12 | 2 | 9 | 0 | True | False | n/a |
| v0.8.0/hf13_01.uma | 0.7.1 | 1 | - | 11 | 1 | 9 | 0 | True | False | n/a |
| v0.8.0/hf13_02.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_03.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_04.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_05.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_06.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_07.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_08.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_09.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_10.uma | 0.7.1 | 1 | - | 11 | 1 | 9 | 0 | True | False | n/a |
| v0.8.0/hf13_11.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_12.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/hf13_13.uma | 0.7.1 | 1 | - | 11 | 1 | 10 | 0 | True | False | n/a |
| v0.8.0/kill_resume_mid_job.xtb | 0.7.1 | 2 | - | 22 | 2 | 19 | 0 | True | False | n/a |
| v0.8.0/t4_pruned.uma | 0.7.1 | 2 | - | 22 | 2 | 20 | 0 | True | False | n/a |
| v0.8.0/t4_pruned.xtb | 0.7.1 | 2 | - | 22 | 2 | 20 | 0 | True | False | n/a |
| v0.8.0/t4_unmapped.uma | 0.7.1 | 2 | - | 22 | 2 | 19 | 0 | True | False | n/a |
| v0.8.0/t4_unmapped.xtb | 0.7.1 | 2 | - | 22 | 2 | 19 | 0 | True | False | n/a |
| v0.9.0/t1.gfn2/runs/main | 0.8.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 88 |
| v0.9.0/t1.gfn2 | 0.8.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 88 |
| v0.9.0/t1.uma/runs/main | 0.8.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 70 |
| v0.9.0/t1.uma | 0.8.0 | 0 | - | 0 | 0 | 0 | 1 | False | True | 70 |
| v0.9.0/t2.gfn2/runs/gas | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 7 |
| v0.9.0/t2.gfn2/runs/main | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 7 |
| v0.9.0/t2.gfn2 | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 7 |
| v0.9.0/t2.uma/runs/gas | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 34 |
| v0.9.0/t2.uma/runs/main | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 34 |
| v0.9.0/t2.uma | 0.8.0 | 0 | - | 0 | 0 | 0 | 0 | False | False | 34 |
| v0.9.0/t3.gfn2/runs/main | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 182 |
| v0.9.0/t3.gfn2 | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 182 |
| v0.9.0/t3.uma/runs/main | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 227 |
| v0.9.0/t3.uma | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 227 |
| v0.9.0/t4.gfn2/runs/pruned | 0.8.0 | 2 | - | 22 | 2 | 20 | 0 | True | False | 361 |
| v0.9.0/t4.gfn2/runs/unmapped | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 361 |
| v0.9.0/t4.gfn2 | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 361 |
| v0.9.0/t4.uma/runs/pruned | 0.8.0 | 2 | - | 22 | 2 | 20 | 0 | True | False | 302 |
| v0.9.0/t4.uma/runs/unmapped | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 302 |
| v0.9.0/t4.uma | 0.8.0 | 2 | - | 22 | 2 | 19 | 0 | True | False | 302 |

82 records; a dedup ran in 60; none holds member coordinates.

## (b): the kept members through the wired path

`inventory_b.py` takes each ensemble a record kept (a TS at one level, or a species at one level),
reads the final geometry of every kept member from `run_data.json`, builds one `EnsemblePairing`
over them (guard, then the free-rotor set; reference graph the perceived bonds of the first member)
and runs the greedy first-kept pass with `compare(..., 0.125, "lt")`. A pair it would merge is a
decision that changes: the old dedup kept both members. There are none.

Two corrections of earlier drafts, recorded because they changed the reading:

* `run_data.json` lists a frequency for every optimised sample, including the ones the ensemble then
  merged away (t5: 40 samples, 4 members, 34 merges), so grouping its geometries by `species_id`
  compared the old dedup's own merges. Groups are now the ensembles the record kept
  (`scheduler_run.json`; the candidates' `members` where there is none beside it).
* v2's `TS1a_n` pair with "dG +72.3 kcal/mol" was two levels mixed into one group: `dft_ts1a_n` holds
  the same TS at `m062x` (M06-2X/6-31G*, pyscf, G -310.4321 E_h) and at `uma` (G -310.5474 E_h), and
  `run_data.json` gives both the species id `TS1a_n`. Each level's ensemble has one member. v3
  groups per node and level, so the pair no longer exists.

Table 2 (27 scanned, 27 shown). A group of one is count first: nothing is built or compared. The
released case reviews v0.10.1, v0.10.2 and v0.10.3 are seeds-only (`sampler: seeds_only`, or no
sampler) and each of their four candidates holds one kept member.

Table 2:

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

## (d): the four stored blocks through the wired path

`blocks.py` runs each stored CREST block the way a TS site now does (`EnsemblePairing.build` over
the saddle and every member, then the greedy first-kept pass at 0.125 A with the operator `lt`),
through the host line (`hacf-host job run`, `--ram-mb 4096`, hostcheck first). Result fields, not
file bytes, are compared: the timing fields differ run to run. Run 12-08 against HEAD `0b472df`
with the slice's working tree.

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
