# Sources: the Ir hydrogenation case (ir-ps-hydrogenation-faiges2021)

The migratory insertion of the Ir-catalysed hydrogenation of a tetrasubstituted olefin with a P,S
ligand: the step in which one hydride moves from Ir to carbon and sets the product's hand. Four
transition states, two for each of the ligands L1 and L2, each C56H65IrO4PS, 128 atoms, charge +1,
multiplicity 1.

## Source and licence

Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. Density Functional
Theory-Inspired Design of Ir/P,S-Catalysts for Asymmetric Hydrogenation of Olefins.
*Organometallics* **2021**, *40*, 3424–3435, DOI
[`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450).

- **Crossref** (`api.crossref.org` works record, `license[0].URL`, read 2026-12-13) and **OpenAlex**
  (read 2026-12-04 and 2026-12-12) give CC BY 4.0,
  [`https://creativecommons.org/licenses/by/4.0/`](https://creativecommons.org/licenses/by/4.0/).
- **The article** prints only "© 2021 The Authors".
- **The supporting information** states no licence.

**Attribution.** The structures and energies are from the paper above, by its authors, under CC BY
4.0. This repository's authors are not endorsed by them.

**What was changed.**

- 4 of the paper's 67 structures were extracted, their line endings changed from CRLF to LF and
  their header lines normalised. The coordinates are the paper's.
- `measurements/L1_R/start.xyz` and `measurements/L1_R/saddle.xyz` are adapted from the paper's
  L1_R geometry, by relaxation on UMA.

No prose, table, figure or file of the paper is committed.

## The structures

Indices are 0-based, in the SI's atom order.

| Id | SI name | Product | Forming | Breaking | Core |
|---|---|---|---|---|---|
| `L2_S` | TSL2/re+/MIA/SulfurR | S | 51–95 | 48–51 | 48, 49, 50, 51, 90, 95, 96 |
| `L2_R` | TSL2/si-/MIA/SulfurR | R | 51–95 | 48–51 | 48, 49, 50, 51, 90, 95, 96 |
| `L1_S` | TSL1/re-/MIB/SulfurS | S | 96–97 | 92–97 | 92, 93, 94, 95, 96, 97, 98 |
| `L1_R` | TSL1/si+/MIB/SulfurS | R | 96–97 | 92–97 | 92, 93, 94, 95, 96, 97, 126 |

**The core rule** (TJ, "Ir + all Ir–H + C=C"): Ir; the moving H; every H perceived bonded to Ir; the
carbon that receives H; and the olefin's other Ir-bonded carbon. `tests/unit/casestudy/test_ir_case.py`
computes it from each structure.

## The energies

The SI prints each structure's energy in the header line of its geometry, in hartree. Its level is
**inferred**, not printed beside the values: the computational section gives B3LYP with D3,
6-31G* (LANL2DZ with its core potential on Ir) and PCM for dichloromethane for the optimisations, so
the values are taken as electronic energies at that level.

Each value was transcribed twice from the SI text, by two separate readings (a shell extraction and
a parser), with equal results. The article and the SI's document file do not print them. `case.yaml`
holds the quotes and their sha256.

| Value (R − S) | ΔΔE‡, kcal/mol | From | Confirmed |
|---|---|---|---|
| V1, ligand L2 | +4.248 | L2_R − L2_S | yes (TJ, 2026-12-13, `Q-L3`) |
| V2, ligand L1 | −1.226 | L1_R − L1_S | no |
| V3 = V1 − V2 | +5.474 | | no |

The paper's own selectivities use free energies with further single points; these three values do
not, and are compared with eta's electronic energies only.

## The gate

`V1` is the only comparison and the only gate: eta's ΔE‡ from `L2_S` to `L2_R` on UMA, window
[2.4, 4.6] kcal/mol (TJ, 2026-12-13, Q-L3), basis `measurements/V1.json`. The window comes from
eta's own two values, so a pass is a regression check and not agreement with the paper. The check
values of the plan (signed overlap 0.45, bond score 0.15) are a regression guard from eta's own
modes, not evidence for the paper. No ΔG is compared; eta's free energies are quasi-RRHO (Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

## L1_R: the two attempts, in short

- **12-12, failed.** A search from the paper's geometry with a looser first pick lost the mode.
- **12-13, passed.** From a start eta made by stretching the forming C–H on UMA, the search found a
  saddle that passed the rule written beforehand, but no check value is valid for it.

So `L1_R` is in no plan and no comparison. The whole record, with V2 and V3, is
`measurements/L1_R.json`; it was measured once and is not re-run by this case.
