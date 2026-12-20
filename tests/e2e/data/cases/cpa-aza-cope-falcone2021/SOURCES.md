# Sources: the CPA 2-aza-Cope case (cpa-aza-cope-falcone2021)

The chiral phosphoric acid-catalysed 2-aza-Cope rearrangement: the imine-acid complex (A-1), the
two lowest [3,3] transition states leading to the major and minor enantiomers (TS-1-major,
TS-1-minor) and the product complex (B-1). Each is a 123-atom complex, C63H52Br2NO4P.

## Source and licence

Falcone, B. N.; Grayson, M. N. Understanding the mechanism of the chiral phosphoric acid-catalyzed
aza-Cope rearrangement. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI
[`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a).

- Article: "Licensed under CC-BY 3.0" (p. 3656).
- Supporting information: no licence of its own is stated; it carries the Royal Society of
  Chemistry's 2021 copyright footer, as the article does.

Committed from the paper: the cited printed values with the one printed line holding each. No PDF,
no prose, table or figure of the paper or its supporting information is committed.

**The four structures and the graph are not in the repository** (v0.10.7). TJ decided on 2026-12-14,
under the rule for third-party data, to keep the structures out, and they left on 2026-12-20. The
four `xyz/*.xyz` files and `graph/cpa.graph.yaml` (which holds all four geometries) are read from a
directory you supply: `$ETA_RXNCAT_SI_DIR/cpa-aza-cope-falcone2021/<path in this directory>`.
`si.sha256` (in `sha256sum` format) pins each of the five files. What is committed instead is
`graph/cpa.graph.skeleton.yaml`, the graph without coordinates: each template names its SI file and
the order of its rows, and `tests/e2e/build_case_graph.py` writes the graph from it and your four
files. The tutorial's "Obtaining the SI" gives the steps.

| File | sha256 (`si.sha256`) |
|---|---|
| `xyz/A-1.xyz` | `2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507` |
| `xyz/TS-1-major.xyz` | `6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c` |
| `xyz/TS-1-minor.xyz` | `23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21` |
| `xyz/B-1.xyz` | `2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2` |
| `graph/cpa.graph.yaml` | `03d99fd84c942ea3a1241d63141332b680ec743a50d2a0d422852220bb6ca76b` |

The review bundles of the v0.10.1 run and of the v0.10.4 ensemble run are derived from these
structures: their `index.html` and `run_data.json` are not in the repository either. Each bundle's
`MANIFEST.sha256` still lists them (it is not edited), so two of its entries name files that are
absent; no test reads those two files. The ensemble run's `ts_review/` structures and mode files are
not in the repository either; `ts_review.json` stays.

## The four files

Each file's sha256 is reached only with this exact layout:

- line 1 is `123`;
- line 2 is the title below;
- then 123 rows, each the element symbol and three numbers with six decimals, one space between
  them;
- the file ends with a newline.

The titles (their numbers are the printed energies that `case.yaml` cites):

```text
A-1 - Falcone & Grayson OBC 2021 SI p.S206-S208 - M06-2X/6-31G* E = -8271.56668124 G = -8270.684820 Hartree
TS-1-major - Falcone & Grayson OBC 2021 SI p.S74-S76 - M06-2X/6-31G* E = -8271.53713845 G = -8270.650848 Hartree
TS-1-minor - Falcone & Grayson OBC 2021 SI p.S138-S141 - M06-2X/6-31G* E = -8271.53796019 G = -8270.651163 Hartree
B-1 - Falcone & Grayson OBC 2021 SI p.S335-S337 - M06-2X/6-31G* E = -8271.58987569 G = -8270.703401 Hartree
```

## Where each item is printed

| Item | Pages |
|---|---|
| `xyz/A-1.xyz` and its energies | SI S206-S208 |
| `xyz/TS-1-major.xyz` and its energies | SI S74-S76 |
| `xyz/TS-1-minor.xyz` and its energies | SI S138-S141 |
| `xyz/B-1.xyz` and its energies | SI S335-S337 |
| L1, L2 (ΔΔG‡, SMD), L3 (ΔG‡, printed 21.9) | article p. 3658 |
| L4 (ΔG of A to B, -11.0, read from the figure) | SI Fig. S1, p. S2 |
| L8 (er 97:3) | article Table 1, p. 3657 |
| licence line | article p. 3656 |

Derived rows (L3p, L4p, L5-L7, L9, L10 and the check rows C1, C1b, C2, C3) are recomputed from the
printed energies by `eta-rxncat case check`; they carry no quote. `L3p` and `L4p` are the mission's
L3' and L4'.

## Choices

- The supporting information lists 9 full-system TS-1-major records and 8 TS-1-minor records; the
  article reports 31 major and 32 minor transition states located. The first record of each, the
  lowest-energy one the article names, is used.
- TS-1-major-2 is a near-duplicate of TS-1-major (its printed energies differ in the sixth
  decimal place or later); TS-1-major is used.
- L3 (printed 21.9) does not reproduce from the printed energies (22.01 kcal/mol): it is recorded as
  a known mismatch (check row C2) and never gates; the derived L3p gates.
- Level of theory of the paper (named, not reimplemented): M06-2X/6-31G* geometries and thermal
  corrections in the gas phase, M06-2X/def2-TZVPP single points with SMD.

## Index order

- `xyz/*.xyz` and every index list of `case.yaml` and of the plans' TS bindings are in the SI's atom
  order, numbered from 0. In that order the forming bond is C5-C10, the breaking bond C0-C1, the
  proton H13 sits between N7 and O31 and the active atoms are 0, 1, 2, 5, 7, 10, 13, 31.
- `case check`'s `plan_bonds_differ` (v0.10.4) compares a TS's `forming_bonds` and `breaking_bonds`
  in `case.yaml` with the plans' TS bindings. The shipped seeds-only plans `plans/uma.plan.yaml` and
  `plans/gfn2.plan.yaml` are exempt by name: they declare the forming bond and no breaking bond,
  while `case.yaml` lists the breaking bond C0-C1 (`[[0, 1]]`). That mismatch is row DV-01 of
  `docs/prd/v0.10.4/DISCREPANCIES.md`. A plan added from v0.10.4 on is checked.
- The minima templates of `graph/cpa.graph.yaml` are in the `AddHs(SMILES)` order of their binding.
- The precompute records number atoms from 1 (N8-H14, H14-O32, C6-C11);
  `docs/prd/v0.10.1/measurements/PM.json` writes them from 0.
- Proton positions from the SI geometries: A-1 holds H13 on O31 (neutral acid; O31-H13 1.020,
  H13...N7 1.676 Å); B-1 holds it on N7 (zwitterion; N7-H13 1.078, H13...O31 1.540 Å).

## Transcription

The four structures and every printed value were transcribed column-aware (`pdftotext -bbox`, split
at the page mid-x; `docs/case-studies/POLICY.md`) twice and independently. For each value, `sha256_a`
and `sha256_b` in `case.yaml` are the sha256 of the quote's NFC UTF-8 bytes; `sha256_a` from the
pinned strings of the release's specification, `sha256_b` from the second extraction.

Confirmation, as `case.yaml` records it: on 2026-12-03 TJ confirmed every printed value (E1) and the
four structures with their index lists (E2). The derived and check rows are confirmed through their
SI inputs (E1). L3 keeps its Q-S1 confirmation and stays a known mismatch. L4 (read from a figure)
and L8 (experimental) are confirmed but never gate.

## Measurements

The gate windows of K1 and K2 are eta's UMA reproducibility at the paper's structures, not agreement
with the paper; their basis is `docs/prd/v0.10.1/measurements/PM.json`, derived by
`tests/e2e/derive_case_pm.py` from pre-build runs.

Topology rule (release specification, T9): optimising B-1 from its SI geometry on UMA and on
GFN2 neither breaks N7-H13 nor forms O31-H13 (`perceive_bonds` before and after, no bond
formed or broken), so the plans keep `topology_policy: gate` and K2 stays gated.

## Citations

- Methods: UMA, [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310); GFN2-xTB,
  [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176); ALPB,
  [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471).
- Eta's ΔG, ΔG‡ and ΔΔG‡ of this case are quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.*
  **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
  The literature values follow the paper's own method (its M06-2X thermal corrections, above).

All of them are in README `### References`.

## Ensemble plan (v0.10.4)

- `plans/uma.ens.plan.yaml` is the CPA case's CREST ensemble plan (role `ensemble`, never run by the tutorial): the tutorial plan plus `sampler: crest`, the GFN-FF method, `crest_energy_window_kcal_mol: 8.7` (6.72, the largest measured GFN-FF to UMA re-ranking, plus 2.0; TJ's value), a 0.50 angstrom frozen-drift ceiling and `max_research` 10. Minima: `A-1` and `B-1` seeds-only (M-2 finding: openconf overlapped the two fragments, every member `heavy_bonds_differ`). Transition states by CREST: TS-1-major and TS-1-minor. Slice 14 (TJ, 12-09): `orientation_centers [5, 10]` on both TS blocks, the two forming-bond ends, turn on the absolute orientation check, because the face tuple cannot tell a mirror-image member from the pathway's own (F8); only then does `ee` score a pathway of several members. Slice 15 (TJ C, 12-09; ADR-0101, interim until v0.11.0): `research_initial_mode: single_negative` makes each ensemble re-search follow its start's single projected Hessian eigenvalue below -1e-3 Eh/Bohr^2 instead of the forming-stretch overlap pick, because TS-1-major's near-synchronous UMA TS scores 0.568 on that pick (floor 0.60) and all ten of its re-searches failed `no_reaction_mode`.
- F-3: openconf's own transition-state sampler was found unusable on these cases, so every ensemble transition state uses CREST.
- The `K..e` rows copy their shipped row's literature id, selector and gate; `case check` refuses a copy that differs (`mirrored_gate_differs`).
- Citations, all in README `### References`: CREST (`10.1063/5.0197592`), GFN-FF (`10.1002/anie.202004239`), openconf (Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper), and Grimme 2012 (`10.1002/chem.201200497`) for every free energy.

## Ensemble run (v0.10.4)

- The ensemble run of this case is committed under `tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/` (promoted by TJ's Phase 3 answer of 2026-12-09, commit `6830230`; each file equals the candidate the run wrote).
- The files of that run that hold a structure left the repository on 2026-12-20 (decided 2026-12-14); the numbers stay.
- TJ confirmed all nine kept members (`TS-1-major` 4, `TS-1-minor` 5).
- The values, their coverage and the window are in the tutorial's "Ensemble (v0.10.4)" table; the identity re-run of the tutorial plan (`docs/prd/v0.10.4/identity/`) was not promoted.
