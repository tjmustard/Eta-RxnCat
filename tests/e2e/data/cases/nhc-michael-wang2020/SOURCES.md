# Sources: the NHC Michael-addition case (nhc-michael-wang2020)

The C-C bond formation of an N-heterocyclic-carbene-catalysed reaction: a homoenolate (`M4`) adds to
an aminochalcone (`R2`) in a Michael addition, through the competing transition states `TS5RR` and
`TS5SS`. The reactants are 58 and 46 atoms; each transition state is 104 atoms, C47H48N4O4S.

## Source and licence

Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. Unveiling the Chemo- and Stereoselectivities of NHC-Catalyzed
Reactions of an Aliphatic Ester with Aminochalcone. *J. Org. Chem.* **2020**, *85*, 8437-8446, DOI
[`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769). The experiment: Fu, Z.;
Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506-6510, DOI
[`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620).

- Article: "© XXXX American Chemical Society" (article p. A).
- Supporting information: no licence of its own is stated.

Committed from the paper: the cited printed values with the one printed line holding each. No PDF,
no prose, table or figure of the paper or its supporting information is committed.

**The four structures and the graph are not in the repository** (v0.10.4). The article is closed and
the SI is available from the publisher for research use, so the four `xyz/*.xyz` files and
`graph/nhc.graph.yaml` (which holds all four geometries) are read from a directory you supply:
`$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/<path in this directory>`. `si.sha256` (in `sha256sum`
format) pins each of the five files. What is committed instead is `graph/nhc.graph.skeleton.yaml`,
the graph without coordinates: each template names its SI file and the order of its rows, and
`tests/e2e/build_case_graph.py` writes the graph from it and your four files. The tutorial's
"Obtaining the SI" gives the steps.

| File | sha256 (`si.sha256`) |
|---|---|
| `xyz/M4.xyz` | `22024f202ab58752116375f78123cb5176f3857fb1539a791cb911ab98ccfeef` |
| `xyz/R2.xyz` | `ba4f37a479525238a9432e00a4af392cdb18f51a4c843cbb679df2911fc3cb45` |
| `xyz/TS5RR.xyz` | `6d7e96a39d8362ee7b2053a429d7d9fd7a492fbd17876052d320cb48a1929577` |
| `xyz/TS5SS.xyz` | `e4add27b0feae32164eca41ebd1688f1dd561524f6405d5e71712c501b72a720` |
| `graph/nhc.graph.yaml` | `dbea2fd68d914fb36bf21ac9bbe40d61d57cef692096882f33d8ec516157d1b4` |

The v0.10.2 review bundle's `index.html` and `run_data.json` are derived from these structures and
are not in the repository either. Its `MANIFEST.sha256` still lists them (it is not edited), so two
of its entries name files that are absent; no test reads that bundle.

## Where each item is printed

| Item | Pages |
|---|---|
| `xyz/M4.xyz` and its energies | SI S34-S35 |
| `xyz/R2.xyz` and its energies | SI S21 |
| `xyz/TS5RR.xyz` and its energies | SI S35-S36 |
| `xyz/TS5SS.xyz` and its energies | SI S39-S40 |
| L1 (ΔΔG‡ 4.6) | article p. F |
| L2 (ΔΔG‡ 4.4) | SI p. S13 |
| L3rr, L3ss (ΔG‡ 6.9, 11.5) | article p. D |
| L8 (94% ee) | article p. B |
| licence line | article p. A |

Derived rows (L4-L7, L6p and the check rows C1, C2) are recomputed from printed numbers by
`eta-rxncat case check`; they carry no quote. `L6p` is the mission's L6' (1 M).

The SI also prints the imaginary frequencies of its transition states (no row of `case.yaml`):

- TS5RR, SI p. S35: "Imaginary frequency= -254.83 cm -1"
- TS5SS, SI p. S39: "Imaginary frequency= -330.71 cm -1"

## Choices

- The case holds one conformer of each structure: the SI's. The SI's conformer table (its Table S1)
  lists, for both RR and SS, another conformer 0.7 kcal/mol above the one used; the case does not
  carry it.
- TS5RS, TS5SR, the chemoselectivity and the other indices of the paper are not part of the case.
- Plausibility limit: the SI prints no electronic energy line, so no `e_opt` row exists and
  `case check`'s energy plausibility test passes with nothing to compare.
- Level of theory of the paper (named, not reimplemented): M06-2X/6-31G(d,p) with IEF-PCM(toluene)
  geometries and thermal corrections (level L1), M06-2X-D3/6-311++G(2df,2pd) single points with
  IEF-PCM(toluene) (level L2). The barriers L1-L3 and the checks are at L2//L1; the SI energies and
  L4-L7 are at L1, never gas phase.
- The SI prints no temperature or pressure for its free energies: 298.15 K and 1 atm (the 1 M row
  by the standard-state shift) are Gaussian 09 defaults, **assumed, not printed**. One inference
  supports this and is not a printed value: the SI's 18480 J/mol and the population ratio of 1735.3
  it computes from it (SI p. S13) imply a temperature of about 298.0 K.
- L2: the SI states 6.9 and 11.5 and then uses 4.4 (18480 J/mol); 11.5 − 6.9 = 4.6; the SI does not
  say where 4.4 comes from. L2 is a known mismatch (check row C2) and never gates.
- L8 (experimental) is never gated, and no temperature is printed with it.

## Index order

- `xyz/*.xyz` and every index list of `case.yaml` and of the plans' TS bindings are in the SI's atom
  order, numbered from 0. A transition state lists `M4`'s 58 atoms (0-57), then `R2`'s 46 (58-103).
  The forming bond is C3-C71 and the active atoms are C3, O69, C71, N85 and H86.
- The minima templates of `graph/nhc.graph.yaml` are in the `AddHs(SMILES)` order of their binding.
- The precompute records number atoms from 1; `docs/prd/v0.10.2/measurements/PM.json` writes them
  from 0.
- Proton positions in the SI geometries: TS5RR holds H86 on O69 (O69-H86 1.089, N85-H86 1.382 Å);
  TS5SS holds it on N85 (N85-H86 1.033, O69-H86 1.839 Å).

## Transcription

The four structures and every printed value were transcribed column-aware (`pdftotext -bbox`, split
at the page mid-x; `docs/case-studies/POLICY.md`) twice and independently. For each value,
`sha256_a` and `sha256_b` in `case.yaml` are the sha256 of the quote's NFC UTF-8 bytes: `sha256_a`
from the pinned strings of the release's specification, `sha256_b` from the second extraction. The
second extraction's four XYZ files equal the pinned sha256s byte for byte.

The person's transcription review confirmed the rows on 2026-12-05 (item `E1`): the twelve literature
and check rows of `case.yaml` (L1, L2, L3rr, L3ss, C1, C2, L4, L5, L6, L6p, L7, L8) each record
`status: confirmed`, `confirmed_on: '2026-12-05'`, `confirmation_ref: E1`. L2 stays a
`known_mismatch` and never gates.

## The symmetry numbers

Each transition state has more than 100000 graph automorphisms (methyl, tert-butyl and phenyl
permutations), so eta records σ = 1 and a **provisional** G for it.

## Measurements

`K1` is a sign gate on the **UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in both)**,
with no window, because the value at the printed geometries is within 1 kcal/mol of zero. Its basis
is `docs/prd/v0.10.2/measurements/PM.json` (+0.49 at the printed geometries, +3.55 after
optimisation), derived by `tests/e2e/derive_case_pm.py` from pre-build runs. The optimised values
(and the proton positions and relaxation energies) come from the standalone P-RFO (precompute
runner, eta `e946532`).

In those runs the relaxation moved H86 from O69 to N85 in TS5RR (O69-H86 1.693, N85-H86 1.039 Å) and
lowered the UMA energy by 8.91 kcal/mol; TS5SS kept H86 on N85 and went down by 4.44 kcal/mol. At the
printed geometries UMA gave ΔΔE‡ -1.06 kcal/mol, on structures that are not stationary points of
its surface (largest forces 0.020 and 0.021 Eh/bohr).

## Citations

- Methods: UMA, [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310); OMol25,
  [`10.48550/arXiv.2505.08762`](https://doi.org/10.48550/arXiv.2505.08762); GFN2-xTB,
  [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176); ALPB,
  [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471).
- Eta's ΔG, ΔG‡ and ΔΔG‡ of this case are quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.*
  **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
  The literature values follow the paper's own method (above).

## Plans (v0.10.4)

- `plans/uma.gate.plan.yaml` is the tutorial plan: the shipped `plans/uma.plan.yaml` plus
  `allowed_h_moves: [[86, 69, 85]]` on TS5RR and TS5SS, because TJ judged the acidic proton H86,
  shared between O69 and N85, "doesn't change anything" (Q-S3, 2026-12-05) and approved declarable
  moves with tight limits (Q-I1 A). In the SI structure of TS5RR, H86 sits 1.089 Å from O69 and
  1.382 Å from N85 (a 0.293 Å nearest-atom margin); in TS5SS it sits on N85 at 1.033 Å.
- `plans/uma.plan.yaml` is the plan the v0.10.2 released record used. It is unchanged, role
  `superseded`: kept so that record ties to a plan in the tree, and no E2E runs it.
- `allowed_h_moves` is never listed in `case.yaml`; `plan_bonds_differ` does not compare it.

All of them are in README `### References`.

## Ensemble plan (v0.10.4)

- `plans/uma.ens.plan.yaml` is the NHC case's CREST ensemble plan (role `ensemble`, never run by the tutorial): the tutorial plan plus `sampler: crest`, the GFN-FF method, `crest_energy_window_kcal_mol: 8.7` (6.72, the largest measured GFN-FF to UMA re-ranking, plus 2.0; TJ's value), a 0.50 angstrom frozen-drift ceiling and `max_research` 10. Minima: `M4` and `R2` by openconf (24 and 12 sampled, all identity-exact). Transition states by CREST: TS5RR and TS5SS, with `allowed_h_moves [[86, 69, 85]]`. Slice 14 (TJ, 12-09): `orientation_centers [3, 71]` on both TS blocks, the two forming-bond ends, turn on the absolute orientation check, because the face tuple cannot tell a mirror-image member from the pathway's own (F8); only then does `ee` score a pathway of several members.
- F-3: openconf's own transition-state sampler was found unusable on these cases, so every ensemble transition state uses CREST.
- The `K..e` rows copy their shipped row's literature id, selector and gate; `case check` refuses a copy that differs (`mirrored_gate_differs`).
- Citations, all in README `### References`: CREST (`10.1063/5.0197592`), GFN-FF (`10.1002/anie.202004239`), openconf (Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper), and Grimme 2012 (`10.1002/chem.201200497`) for every free energy.

## Ensemble run (v0.10.4)

- The ensemble run of this case is committed under `tests/fixtures/v0.10.4/nhc-michael-wang2020.uma-ens/` (promoted by TJ's Phase 3 answer of 2026-12-09, commit `6830230`; each file equals the candidate the run wrote); numeric files only, no coordinates (the SI is closed and stays outside the repository).
- TJ confirmed both kept members (TS5RR, TS5SS), numbers only.
- The values, their coverage and the window are in the tutorial's "Ensemble (v0.10.4)" table; the identity re-run of the tutorial plan (`docs/prd/v0.10.4/identity/`) was not promoted.
