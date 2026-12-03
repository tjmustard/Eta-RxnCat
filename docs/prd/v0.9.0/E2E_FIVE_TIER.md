# eta-rxncat v0.9.0 five-tier E2E

The five-tier harness (`tests/e2e/five_tier.py`, run by `tests/e2e/test_e2e9_five_tier.py`) runs one
tier on one engine per command, on GFN2 (xtb) and on UMA. A row is `pass` or `fail` when it is gated
on that engine, `reported` when it is report-only or gated on UMA only and the engine is GFN2
(ADR-0047: a GFN2 window miss is reported, never a failure), and `not_computable` when its inputs do
not exist. Every free energy, and so every dG-dagger and ddG-dagger, is a quasi-RRHO value:
Grimme, *Chem. Eur. J.* **2012**, 18, 9955, DOI 10.1002/chem.201200497.

Every number below is read from `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json`, which
`tests/e2e/acceptance_record_v090.py` derives from the committed candidate files; none is typed from
memory. The candidates are `tests/candidate_outputs/v0.9.0/` (only the person promotes them).

## What each tier asserts

**Tier 1, conformers of cyclopentadiene.** At least two conformers; the lowest has no imaginary
mode; Boltzmann weights sum to one and no member's G is below the lowest; kept members keep their
topology. Reference structures: Liu, Paton, Kim, Liang, Houk, *J. Am. Chem. Soc.* **2013**, 135,
15642, DOI 10.1021/ja408437u. Result (GFN2 and UMA): 6 of 6 rows pass on both engines.

**Tier 2, reaction free energy.** The gas-phase dG_r is present and, on UMA, inside the window
(-42.0, -20.0) kcal/mol; the solvated dG_r (a GFN2 ALPB(dioxane) single point, derived in the
harness) is reported against -34.17; a second run reuses every gas-phase task and computes the
single points. UMA: dG_r(gas) -32.01 (inside the window), solvated -50.16 (reported). GFN2:
dG_r(gas) -52.36, outside the window and reported only (ADR-0047); solvated -49.82 (reported).
Both engines: 7 rows, no failure.

**Tier 3, the two cyclopentadiene/cyclobutenone transition states.** Both TS gates compute; on UMA
dG-dagger lies inside the windows (10.7, 24.7) for TS1a_n and (20.0, 34.0) for TS1b_n; every
forming bond is allowed by the topology audit. UMA: TS1a_n 19.58, TS1b_n 29.09 kcal/mol, 5 of 5
pass. GFN2: TS1a_n 12.94 (inside, reported), TS1b_n 18.44 (outside, reported only), no failure.
Windows: Liu et al. 2013 (DOI above); the cyclobutenone structures: Paton, Kim, Ross, Danishefsky,
Houk, *Angew. Chem. Int. Ed.* **2011**, 50, 10366, DOI 10.1002/anie.201103998.

**Tier 4, endo/exo selectivity.** Every TS gate passes; on UMA the endo pathway is major and
ddG-dagger exceeds 0.5 kcal/mol; the pruning decision is consistent with the numbers; the pruned
TS1b_x run starts from the engine-relaxed exo graft (slice 10). UMA: major endo, ddG-dagger 4.60
kcal/mol, pruning not fired; 6 of 6 gated rows pass. GFN2: major endo, ddG-dagger 3.98 (reported),
pruning fired on `downstream_exo_minor`.

**Tier 5, proline and dimethylamine nitroso-aldol cycle.** Five transition-state nodes, one command
each: the proline O-attack and N-attack TS (`TS_proline_O`, `TS_proline_N`) and three dimethylamine
TS (`TS_dma_O` with template O-13, `TS_dma_N` with N-14', and `TS_dma_N14` with N-14). Structures and
reference barriers: Cheong and Houk, *J. Am. Chem. Soc.* **2004**, 126, 13912, DOI
10.1021/ja0464746. The proline O/N pair is report-only on both engines (TJ decision 1); the
dimethylamine pair is gated on UMA only. 16 rows per engine, no failure on either.

- **UMA gated rows, all pass.** The O-13 and N-14' TS gates compute, the dimethylamine gap
  dG(N-14') - dG(O-13) is **-6.85 kcal/mol** (gated only on its sign; the literature value, -3.7, is
  reported beside it), and every spectator ring is intact. The converged dimethylamine TS have one
  imaginary mode each, with the forming bond at 1.694 A (O-13, -505 cm-1), 1.792 A (N-14', -432 cm-1)
  and 1.725 A (N-14, -523 cm-1).
- **UMA reported rows.** `TS_proline_N` computed from the N-Anti-12 template (forming C-N 1.819 A,
  -423 cm-1); `TS_dma_N14` computed (N-14). `TS_proline_O` failed with
  `all_templates_failed (seed:ts_search_failed:no_reaction_mode)` (the same outcome as the earlier
  UMA run on the code before slice 12). Because there is no O-attack TS, the proline gap, the span and
  the five cycle-wiring rows are `not_computable`.
- **GFN2.** All five TS nodes failed with `all_templates_failed`: `TS_proline_O` (both templates)
  with `no_reaction_mode`; `TS_dma_O`, `TS_dma_N` and `TS_proline_N` with `max_steps`; `TS_dma_N14`
  with `forming_overlap`. Under ADR-0047 the gated dimethylamine rows are `reported` on GFN2 (the two
  TS gates read `failed`, outside the bound) and the gap is `not_computable` (no TS energy). Only the
  summary row passes. This is a GFN2 limitation of the seeds, reported and never gated.

## Run results

Ten tier x engine runs, from the record: 82 rows, **45 pass, 0 fail, 21 reported, 16 not_computable**;
stall count 0 over 22 run records; every command exit 0. Walls, seconds (sum of the tier's commands):

| Run | Rows pass / reported / not computable | Wall (s) | Commands (wall, s) |
|---|---|---|---|
| t1.gfn2 | 6 / 0 / 0 | 87.8 | main 87.8 |
| t1.uma | 6 / 0 / 0 | 70.4 | main 70.4 |
| t2.gfn2 | 4 / 3 / 0 | 6.8 | gas 6.3, main 0.5 |
| t2.uma | 5 / 2 / 0 | 34.5 | gas 31.7, main 2.8 |
| t3.gfn2 | 3 / 2 / 0 | 181.6 | main 181.6 |
| t3.uma | 5 / 0 / 0 | 227.1 | main 227.1 |
| t4.gfn2 | 4 / 3 / 0 | 361.2 | unmapped 176.9, pruned 184.3 |
| t4.uma | 6 / 1 / 0 | 301.9 | unmapped 139.1, pruned 162.8 |
| t5.gfn2 | 1 / 6 / 9 | 500.3 | TS_proline_O 135.1, TS_proline_N 127.2, TS_dma_O 108.5, TS_dma_N 86.0, TS_dma_N14 43.5 |
| t5.uma | 5 / 4 / 7 | 3484.5 | TS_proline_O 249.8, TS_proline_N 1115.1, TS_dma_O 1905.1, TS_dma_N 111.8, TS_dma_N14 102.7 |

Tier 5 on UMA ran from the code at slice 12 (the face descriptor now judges a terminal forming end);
Tiers 1-4 are from the earlier run of the same harness, whose results the slice 12 change leaves
unchanged (its pinned suites made 2035 face and sampler calls before and after with 0 differences).

## Render check

The review bundle (22 sub-bundles, one per run, with the topology, conformer and mode-table views and
the network view; 177 files, 63,573,666 bytes; root manifest sha256
`540fb70f374d69124514e455c752f5d2293e4f1f5f2aa46ea8c6769f79a3b595`) passes the committed CSP gate
(`review_v070.csp_gate`) on 23 pages, v0.8.0's network and sink gates, manifest verification and the
publish scrub, and the M12 browser smoke from `file://` in Chrome 158 and Firefox 159: **1037 checks
passed, 0 failed, in each browser**. Counts per browser: 22 pages opened, 76 network nodes drawn of
76, 170 transition-state modes animated of 170, 626 trajectories played of 626 (7 rows with no frames
show no player error), 0 CSP violations, 0 console errors, no request but `file:`, `blob:` and
`data:`, and the three controls pass (a blocked remote image, a console error and a network
request are each caught). An earlier run of the same smoke (16 failed checks per
browser) was a driver assumption, not a defect: the page lists a candidate's frequency rows used
first, and a failed TS search stores a trajectory with no frames, so the driver now compares the
options as a multiset and expects the second canvas once a trajectory with frames is chosen.

## References

- Grimme, S. *Chem. Eur. J.* **2012**, 18, 9955-9964. DOI 10.1002/chem.201200497 (every free energy).
- Liu, F.; Paton, R. S.; Kim, S.; Liang, Y.; Houk, K. N. *J. Am. Chem. Soc.* **2013**, 135, 15642-15649.
  DOI 10.1021/ja408437u (Tiers 1-4).
- Paton, R. S.; Kim, S.; Ross, A. G.; Danishefsky, S. J.; Houk, K. N. Experimental Diels-Alder
  Reactivities of Cycloalkenones and Cyclic Dienes Explained through Transition-State Distortion
  Energies. *Angew. Chem. Int. Ed.* **2011**, 50, 10366-10368. DOI 10.1002/anie.201103998
  (cyclobutenone structures, Tiers 3-4).
- Cheong, P. H.-Y.; Houk, K. N. Origins of Selectivities in Proline-Catalyzed alpha-Aminoxylations.
  *J. Am. Chem. Soc.* **2004**, 126, 13912-13913. DOI 10.1021/ja0464746 (Tier 5).
