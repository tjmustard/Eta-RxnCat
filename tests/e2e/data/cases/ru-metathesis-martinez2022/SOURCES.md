# Sources: the Ru metathesis case (ru-metathesis-martinez2022)

The ethene [2+2] cycloaddition step of an olefin metathesis by a Hoveyda-Grubbs-like ruthenium
complex chelated to bis(2-mercaptoimidazolyl)methane: the ethene π complex `int4atrans` (the paper's
4a trans) goes to the metallacyclobutane through the bottom-bound transition state `TS_trans` (the
paper's 5a‡ trans) or the side-bound `TS_cis` (5a‡ cis). Each structure is 100 atoms,
C40H50N6ORuS2. The paper designed the complex and assessed it computationally.

## Source and licence

Martínez, J. P.; Trzaskowski, B. Olefin Metathesis Catalyzed by a Hoveyda–Grubbs-like Complex
Chelated to Bis(2-mercaptoimidazolyl) Methane: A Predictive DFT Study. *J. Phys. Chem. A* **2022**,
*126*, 720-732, DOI [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336).

- Article: "© 2022 The Authors. Published by" American Chemical Society (article p. 720). The
  article's extracted text names no licence. CC BY 4.0 rests on Crossref's `license` field for the
  DOI and on the licence link in the article's PDF, both
  <https://creativecommons.org/licenses/by/4.0/> (read 2026-12-05).
- Supporting information: no licence of its own is stated in the PDF's own text. Two records of it
  disagree (read 2026-12-13, from metadata only): ACS's figshare record of the SI PDF, 19074058
  (DOI `10.1021/acs.jpca.1c09336.s001`, md5 `b66500f40eda4ce2e523d99eedc57f98`), says CC BY-NC 4.0,
  and PubMed Central holds the same SI in a record marked CC BY (PMC8842278). TJ decided on
  2026-12-13 that the structures stay.

Committed from the paper: the three structures' coordinates and the cited printed values with the one
printed line holding each. Attribution: Martínez & Trzaskowski 2022, cited above; changes:
re-formatted to XYZ. No PDF, no prose, table or figure of the paper or its supporting information is
committed.

## Where each item is printed

| Item | Pages |
|---|---|
| `xyz/int4atrans.xyz` (4a trans) | SI p. S17, left column |
| `xyz/TS_trans.xyz` (5a‡ trans) | SI p. S17, right column |
| `xyz/TS_cis.xyz` (5a‡ cis) | SI p. S21, left column |
| Egas, Esolv and G of the three structures | SI p. S10, Table S3 |
| L3 (ΔG‡ 18.9) | article p. 724 |
| L4 (ΔG‡ 31.2, from 4a cis) | article p. 725 |
| licence line | article p. 720 |

Derived rows (L1, L2, L3d, L6, L7 and the check row C3) are recomputed from printed numbers by
`eta-rxncat case check`; they carry no quote.

The SI also prints the imaginary frequencies (no row of `case.yaml`):

- `TS_trans`, SI p. S17: "5a ‡ (275.02i cm -1 )"
- `TS_cis`, SI p. S21: "5a ‡ (419.84i cm -1 )"

## The literature values

| Row | Value (kcal/mol) | What it is |
|---|---|---|
| L1 | 12.594 | ΔΔG‡, TS_cis minus TS_trans, from the SI's G |
| L2 | 10.777 | ΔΔE‡, TS_cis minus TS_trans, from the SI's gas Egas |
| L3 | 18.9 | ΔG‡ printed in the article, 4a trans to 5a‡ trans (check row C3) |
| L3d | 18.936 | the same step from the SI's G |
| L4 | 31.2 | ΔG‡ printed in the article from 4a cis, which is not in the case (display only) |
| L6 | 19.942 | gas ΔE‡, int4atrans to TS_trans |
| L7 | 31.530 | G(TS_cis) minus G(int4atrans): a Curtin–Hammett reference, not a quantity the paper states |

The SI's G is a composite free energy, M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\* electronic energy plus
a Poisson-Boltzmann (PBF) solvation energy in toluene plus rigid-rotor harmonic-oscillator thermal
terms at 298 K. It is never a gas-phase value. Egas is the gas electronic energy of the same level.
The G rows are recorded as `g_opt` in kcal/mol, the Egas rows as `e_sp` in hartree.

- Plausibility limit: `case check`'s energy plausibility test compares absolute hartree energies
  only, so it skips the kcal/mol G rows.
- An observation, used nowhere: G minus (Egas + Esolv + ZPE + H − 298.15 K × S), from Table S3's
  columns, is −1.497 kcal/mol for all three structures, so it cancels in every difference.

## Charge, spin and symmetry

The SI states no charge or multiplicity for these structures. The case runs the neutral singlet
model. What supports the charge is the size of the SI's PBF(toluene) solvation energies (−2.0 to
−2.4 kcal/mol), which an ion would not have. The electron count is not used as evidence of the
charge.

Vertical UMA singlet–triplet gaps (triplet single point at the singlet geometry), at the SI
geometries (kcal/mol, triplet above singlet): int4atrans 15.5, TS_trans 19.2, TS_cis 6.9.

The symmetry number of every structure is recorded as σ = 1 and **provisional**: each has more than
100000 graph automorphisms with hydrogens (1,719,926,784). The true σ of these C1 structures is 1.

## Index order

`xyz/*.xyz`, the graph's templates and every index list are in the SI's atom order, numbered from 0:
Ru0, the alkylidene carbon C1, the thione sulfur S73, the chelator nitrogen N75 and its H79, and the
ethene carbons C94 and C95. `TS_trans` forms C1-C94 and `TS_cis` forms C1-C95 (the ethene carbons
swap roles); the active set is Ru0, C1, C94, C95. All three share one perceived bond graph,
`graph:04eb66afc835`.

## Transcription

The three structures and every printed value were transcribed column-aware (`pdftotext -bbox`, split
at the page mid-x; `docs/case-studies/POLICY.md`) twice and independently. For each value,
`sha256_a` and `sha256_b` in `case.yaml` are the sha256 of the quote's NFC UTF-8 bytes: `sha256_a`
from the pinned strings of the release's specification, `sha256_b` from the second extraction. The
second extraction's three XYZ files equal the pinned sha256s byte for byte.

Table S3 spans the page width, so a quote is the right half of its row (Egas, Esolv, G). In the L3
line the ‡ extracts as its own line, so the quote reads "5a trans".

The transcription is confirmed by TJ 2026-12-05: every literature row of `case.yaml` records
`status: confirmed`. A row gates only when confirmed.

## One conformer per structure

v0.10.3's values come from one conformer per structure, the supporting information's geometry. In
TJ's words (2026-12-05): "For more accurate delta and delta delta G energies we likely need more
conformations." and "A missing conformer can make or break a energy berrier and/or selectivity"

## Measurements

Basis of the gates: `docs/prd/v0.10.3/measurements/PM.json`, derived by
`tests/e2e/derive_case_pm.py` from pre-build runs at eta `e946532`:

```
python3 tests/e2e/derive_case_pm.py ru-metathesis-martinez2022 <7 source result.json> \
  --out docs/prd/v0.10.3/measurements/PM.json --alias 4atrans=int4atrans \
  --structures int4atrans,TS_trans,TS_cis --basis K1=TS_cis:TS_trans --gate K1=sign \
  --basis K2=TS_trans:int4atrans --gate K2=window --basis-e K5=TS_cis:TS_trans \
  --distances C1-C94,C1-C95,Ru0-C94,Ru0-C95,Ru0-S73,N75-H79,Ru0-H79 \
  --pm2-label "standalone P-RFO (precompute runner, eta e946532)" \
  --projection 'd{X}_dagger=TS_trans:int4atrans' --projection 'dd{X}_cis_vs_trans=TS_cis:TS_trans' \
  --solvation dE_dagger=TS_trans:int4atrans --solvation ddE_cis_vs_trans=TS_cis:TS_trans
```

The records call the minimum `4atrans`; `PM.json` records the alias. PM1 is a UMA single point and
Hessian at the SI geometry; PM2 is the standalone P-RFO (precompute runner, eta `e946532`), or its
optimiser for the minimum.

| Gate | Quantity | Basis (kcal/mol) | Rule |
|---|---|---|---|
| K1 | UMA ΔΔG‡, TS_cis minus TS_trans | PM1 +8.58 | sign |
| K2 | UMA ΔG‡, int4atrans to TS_trans | PM1 18.49, PM2 15.91 | window [14.4, 20.0] |
| K5 | UMA ΔΔE‡, TS_cis minus TS_trans | PM1 +6.90 | sign |

K1 and K5 rest on PM1 alone: TS_cis's PM2 search ended at its step limit (`max_steps`, 100 steps).
K2's window is the tool's, the basis values widened by 1.5 kcal/mol and rounded outward; it states
reproducibility of eta's value, not agreement with the paper. PM1's structures are not stationary
points of the UMA surface: largest forces 0.014 (int4atrans), 0.024 (TS_trans) and 0.010 (TS_cis)
Eh/bohr.

### The TS_cis pipeline record (context, never a basis)

One uninterrupted UMA P-RFO of TS_cis from its SI geometry through eta's own TS path, run before the
release's contracts were compiled, at eta `cbd0671` with `max_steps` 400:

- `scheduler_run.json` sha256 `461c0647e8c02cb9386893cc021754031fdaf6c593e932e21da1a1969bc5e307`;
- store rows (payload sha256): `ts_opt`
  `a8263cfdeb6cea0a7af01e31d737e914f45d1911e3dce8a712af1a744450798d`, `frequency`
  `cc9b1c008c4ab08baef6a6b47660eb8eb88f1aa8fcb1be7c6fd1ea540adef902`;
- converged in 161 steps; one imaginary mode, −346.5 cm⁻¹; reaction overlap 0.519, highest
  non-reaction real-mode overlap 0.206; C1-C95 2.063 Å; H79 stays on N75.

Against TS_trans's PM2 values, which come from another code base, its relaxed ΔΔE‡ is +2.42 and
ΔΔG‡ +5.36 kcal/mol: the same signs, with smaller margins than PM1's.

## The GFN2 plan

`plans/gfn2.plan.yaml` is report-only. In a pre-build GFN2 optimisation of int4atrans the N75-H79
proton moved to Ru (N75-H79 1.055 to 2.318, Ru0-H79 2.215 to 1.485 Å), a different species, so no
GFN2 barrier from that minimum is compared.

## Citations

- The paper: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336). Background
  only, no data taken: Peschek, N.; Wannowius, K.-J.; Plenio, H. *ACS Catal.* **2019**, *9*, 951-959,
  [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445).
- The paper's methods: B3LYP, [`10.1063/1.464913`](https://doi.org/10.1063/1.464913),
  [`10.1103/physrevb.37.785`](https://doi.org/10.1103/physrevb.37.785),
  [`10.1021/j100096a001`](https://doi.org/10.1021/j100096a001); M06,
  [`10.1007/s00214-007-0310-x`](https://doi.org/10.1007/s00214-007-0310-x); LACVP and LACV3P core
  potentials, [`10.1063/1.448975`](https://doi.org/10.1063/1.448975); D3 benchmark,
  [`10.1039/c0cp02984j`](https://doi.org/10.1039/c0cp02984j); PBF solvation,
  [`10.1021/ja00105a030`](https://doi.org/10.1021/ja00105a030),
  [`10.1021/jp953087x`](https://doi.org/10.1021/jp953087x); Jaguar,
  [`10.1002/qua.24481`](https://doi.org/10.1002/qua.24481).
- Eta's methods: UMA, [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310); OMol25,
  [`10.48550/arXiv.2505.08762`](https://doi.org/10.48550/arXiv.2505.08762); GFN2-xTB,
  [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176); ALPB,
  [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471).
- Eta's ΔG, ΔG‡ and ΔΔG‡ of this case are quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.*
  **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
  The literature values follow the paper's own method (above).

All of them are in README `### References`.

## Ensemble plan (v0.10.4)

- `plans/uma.ens.plan.yaml` is the Ru case's CREST ensemble plan (role `ensemble`, never run by the tutorial): the tutorial plan plus `sampler: crest`, the GFN-FF method, `crest_energy_window_kcal_mol: 8.7` (6.72, the largest measured GFN-FF to UMA re-ranking, plus 2.0; TJ's value), a 0.50 angstrom frozen-drift ceiling and `max_research` 10. Minima: `int4atrans` by openconf (8 sampled, all identity-exact). Transition states by CREST: TS_cis and TS_trans.
- F-3: openconf's own transition-state sampler was found unusable on these cases, so every ensemble transition state uses CREST.
- The `K..e` rows copy their shipped row's literature id, selector and gate; `case check` refuses a copy that differs (`mirrored_gate_differs`).
- Citations, all in README `### References`: CREST (`10.1063/5.0197592`), GFN-FF (`10.1002/anie.202004239`), openconf (Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper), and Grimme 2012 (`10.1002/chem.201200497`) for every free energy.

## Ensemble run (v0.10.4)

- The ensemble run of this case is committed under `tests/fixtures/v0.10.4/ru-metathesis-martinez2022.uma-ens/` (promoted by TJ's Phase 3 answer of 2026-12-09, commit `6830230`; each file equals the candidate the run wrote), including the `ts_review/` structures.
- TJ confirmed all five kept members (`TS_cis` 2, `TS_trans` 3).
- The values, their coverage and the window are in the tutorial's "Ensemble (v0.10.4)" table; the identity re-run of the tutorial plan (`docs/prd/v0.10.4/identity/`) was not promoted.
