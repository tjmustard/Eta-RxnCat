# CREST mechanism inputs

These files are **unreviewed slice 05 output, a mechanism input, not a fixture of record**: they
feed tests of eta's reading, placing and caching of CREST output. No test pins CREST's counts as a
result.

- CREST 3.0.2, commit `af7eb99`, the v3.0.2 GNU static binary (not committed, not vendored).
- CREST: Pracht, P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.;
  Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller, F.
  *J. Chem. Phys.* **2024**, *160*, 114110, DOI
  [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); its search method: Pracht, P.; Bohle, F.;
  Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI
  [`10.1039/C9CP06869D`](https://doi.org/10.1039/C9CP06869D).
- Command, in a directory holding `seed.xyz` and `constr.inp`:
  `crest seed.xyz --gfnff --cinp constr.inp --subrmsd --chrg 0 --uhf 0 -T 8`
- Copied byte for byte from the spec-architect's probe scratch
  `<home>/.cache/eta-rxncat-tmp/crest-probe/` (v0.10.0 CREST probe P0).

## Frozen lists (`$fix`; `$metadyn` is every other atom)

| Block | Frozen, 0-based | `$fix` line, 1-based |
|---|---|---|
| proline_N | 3, 4, 6, 7, 8, 9, 10, 11, 12 | `4-5,7-13` |
| proline_N loose | 7, 8, 9, 10, 11, 12 | `8-10,11-13` |
| Cu TS | 0, 1, 78, 79, 80, 81, 85 | `1-2,79-82,86` |

## Files

| File | From (under the probe scratch) | sha256 |
|---|---|---|
| `proline_N.gfnff.crest_conformers.xyz` | `runs/proline_N/gfnff_a/crest_conformers.xyz` | `eb12b91802122da2de0cf26b9e74b0629c38a8fc4921ee05a2cd5a85e0875f0e` |
| `proline_N_loose.gfnff.crest_conformers.xyz` | `runs/proline_N_loose/gfnff/crest_conformers.xyz` | `641a85b51a1aa7eaa7d8a416633db3ee5383cd2c3a4c1688954e0df95ab6759e` |
| `cu_ts.gfnff.crest_conformers.xyz` | `runs/cu_ts/gfnff_a/crest_conformers.xyz` | `cb14c5447e1054d69e0da715218f7842caebd456e88836b796469533a4595689` |
| `TS_proline_N.N_Anti_12.uma.m1.xyz` (seed of both proline_N blocks) | `seeds/TS_proline_N.N_Anti_12.uma.m1.xyz` | `639e2605b0a259c9b31e6bdb79e6533f0ac0aef7a7e0af428d364fe6c349caac` |
| `cu_ts.cu_ts.gfn2.m0.xyz` (seed of the Cu block) | `seeds/cu_ts.cu_ts.gfn2.m0.xyz` | `4ec7f3dc3d71111e8f3f97163d5d6da3b7df058404e1d14d610825c19683bbc2` |

Charge 0, multiplicity 1 for all.
