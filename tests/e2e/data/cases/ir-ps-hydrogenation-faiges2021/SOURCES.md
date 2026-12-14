# Sources: the Ir hydrogenation case (ir-ps-hydrogenation-faiges2021)

The migratory insertion of the Ir-catalysed hydrogenation of a trisubstituted olefin,
(E)-1-(but-2-en-2-yl)-4-methoxybenzene, with a P,S ligand: the step in which one hydride moves from
Ir to carbon and sets the product's hand. Four
transition states, two for each of the ligands L1 and L2, each C56H65IrO4PS, 128 atoms, charge +1,
multiplicity 1.

## Source and licence

Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. Density Functional
Theory-Inspired Design of Ir/P,S-Catalysts for Asymmetric Hydrogenation of Olefins.
*Organometallics* **2021**, *40*, 3424–3435, DOI
[`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450).

Read 2026-12-13, from metadata only:

- **The SI's coordinate file.** ACS's figshare record of it,
  [16782628](https://doi.org/10.1021/acs.organomet.1c00450.s001) (DOI
  `10.1021/acs.organomet.1c00450.s001`), says CC BY-NC 4.0. Its md5,
  `c7d4976635fe19b5d610c5233a7ba0e9`, is that of the file this case is made from.
- **The article.** ACS's article page and Crossref (`api.crossref.org` works record,
  `license[0].URL`) say CC BY 4.0; so does OpenAlex (read 2026-12-04 and 2026-12-12). The article
  itself prints only "© 2021 The Authors".
- **ACS's terms for supporting information** say that the article's licence "may permit other uses".

The records disagree, and this file does not say which label is right. TJ decided on 2026-12-13 to
keep the structures out of the repository.

**Attribution.** The structures and energies are from the paper above, by its authors. This
repository's authors are not endorsed by them.

Committed from the paper: the cited printed values, with the one printed line holding each. No prose,
table, figure or file of the paper is committed.

## What is not in the repository

The four `xyz/*.xyz` files and `graph/ir.graph.yaml` (which holds three of the paper's geometries,
and L1_R's with H97 moved) are read from
a directory you supply: `$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021/<path in this
directory>`. `si.sha256` (in `sha256sum` format) pins each of the five files. What is committed
instead is `graph/ir.graph.skeleton.yaml`, the graph without coordinates.

Download the paper's SI from the publisher, then, from the repository root:

```sh
python3 tests/e2e/ir_si_to_xyz.py <SI file or zip> \
  "$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021/xyz"
uv run --no-sync python tests/e2e/build_case_graph.py \
  tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021
```

| File | sha256 (`si.sha256`) |
|---|---|
| `xyz/L1_R.xyz` | `a6120933ddf0627fc2a11be33c21e74aef9e3296d83e5770be27d6d9c7999ef3` |
| `xyz/L1_S.xyz` | `ff13bba2869fa0219e28afd68dc7c92803b7352bf1b0a388f363b9a01ce52f2d` |
| `xyz/L2_R.xyz` | `d0a424a5b564efc04b18381f098aeae45d31f63f463f05785b0c633a0ade9a51` |
| `xyz/L2_S.xyz` | `5a54dcab4f4075eae8341942b71da858c9139cb462ac1e023354f3e884182b06` |
| `graph/ir.graph.yaml` | `a73b5d51cd66cf0a0deef6263dee494c4e25c327e5463d3a978f9e30c7214f9d` |

**What the converter changes.** It extracts 4 of the paper's 67 structures, changes their line
endings from CRLF to LF and normalises their header lines. The coordinates are the paper's; the
converter changes no atom.

**What the graph builder changes.** One atom, and only in L1_R: H97 moves along the line from C96
through H97 until C–H is 1.40 Å (0-based indices; the skeleton's `stretch` key). The user's two
commands above make it. If you built the graph before this change, run the build command again: it
replaces a file that doesn't match the pin.

`measurements/L1_R/start.xyz` and `measurements/L1_R/saddle.xyz`, adapted from the paper's L1_R
geometry by relaxation on UMA, are not in the repository either. Eta made them, so they cannot be
downloaded and `si.sha256` does not list them; `measurements/L1_R.json` records their sha256.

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

**Derived by us,** by subtracting these electronic energies. The paper prints none of the three:

| Value (R − S), derived | ΔΔE‡, kcal/mol | From | Confirmed |
|---|---|---|---|
| V1, ligand L2 | +4.248 | L2_R − L2_S | yes (TJ, 2026-12-13, `Q-L3`) |
| V2, ligand L1 | −1.226 | L1_R − L1_S | no |
| V3 = V1 − V2 | +5.474 | | no |

These three values are compared with eta's electronic energies only.

**What the paper reports,** beside what we derived:

| ΔΔE‡ or ΔΔG‡, R − S, kcal/mol | L1 | L2 | Whose number |
|---|---|---|---|
| ΔΔG‡, the paper's final level (article Table 1, p. 3425) | 0.1 | 0.9 | Reported |
| The same level in the SI (SI Tables S4 and S6, second column) | 0.0 | 1.2 | Reported |
| ΔΔG‡, B3LYP-D3 (SI Tables S4 and S6, first column) | −1.7 | +3.2 | Reported |
| ΔΔE‡, B3LYP-D3, electronic | −1.226 (V2) | +4.248 (V1) | **Derived:** our subtraction of the SI geometry file's energies |
| ee, calculated (article Scheme 1, p. 3426; SI Tables S5 and S7) | 3% S | 70% S | Reported |
| ee, experiment (the same places) | 2% S | 63% S | Reported |

Positive means S is favoured.

- **The paper's final level** is PBE-D2/6-311G* single points on B3LYP-D3/6-31G* geometries, with
  quasi-harmonic free energies (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)) at 298.15 K. The SI's 0.0
  for L1 has a footnote: 0.01.
- **The free energies are read from the rows of the four transition states here** (the SI's tables
  list each one relative to the lowest): `L1_R` is TSL1/si+, `L1_S` TSL1/re−, `L2_R` TSL2/si−,
  `L2_S` TSL2/re+.
- **+4.248 and −1.226 are ours.** The paper prints neither. Its own final figure for the L2 pair is
  0.9, a free energy at another level.

The paper concludes S for both ligands.

## The gate

`V1` is the only gate: eta's ΔE‡ from `L2_S` to `L2_R` on UMA, window
[2.4, 4.6] kcal/mol (TJ, 2026-12-13, Q-L3), basis `measurements/V1.json`. The window comes from
eta's own two values, so a pass is a regression check and not agreement with the paper. The check
values of the plan (signed overlap 0.45, and 0.40 for L1_R; bond score 0.15) are a regression guard
from eta's own modes, not evidence for the paper. `V2` and `V3` are comparison rows that gate
nothing. No ΔG is compared; eta's free energies are quasi-RRHO (Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

## The plan, and L1_R

The plan holds all four transition states. `L2_S`, `L2_R` and `L1_S` start from the paper's
geometry. `L1_R` starts from the paper's geometry with H97 moved by the rule above, because UMA has
no reaction mode at the paper's geometry.

Three searches for `L1_R`:

- **12-12, failed.** From the paper's geometry, with a looser first pick, the search lost the mode.
- **12-13, passed.** From a start eta made with a scan of the forming C–H on UMA.
- **12-14 (UTC), passed.** From the one-hydrogen start, at default settings. It found the same saddle
  (all-atom RMSD 0.00002 Å, energy within 0.00005 kcal/mol). **This start ships.**

**The check values** are a signed overlap of 0.45 for three transition states and 0.40 for `L1_R`,
and a bond score of 0.15 for all. 0.40 is lower because L1_R's mode is weaker, 0.474 against 0.510
and up for the others. An Ir–H stretch comes within 0.08 of it; no rule requires a gap any more
(ADR-0110). The whole record, with V2 and V3, is `measurements/L1_R.json`; the four-state plan
computes them again.
