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
- The three proline_N files (the seed and the two blocks) were replaced in v0.10.7 (slice 05,
  2026-12-22) by eta-rxncat's own: the seed is our chosen N_Anti_12 TS (slice 04), and each block
  is the output of `crest-blocks` in `tests/e2e/own_plans.py` (CREST 3.0.2, GFN-FF, the same frozen
  lists, a fresh run). The seed now sits in the other ring pucker than the v0.10.0 seed (its ring
  torsions have the opposite sign): that is the data, not a bug, and two pinned numbers in
  `test_loose_pucker_diagnostic.py` follow it. The Cu files are unchanged, copied byte for byte
  from the spec-architect's probe scratch `<home>/.cache/eta-rxncat-tmp/crest-probe/` (v0.10.0
  CREST probe P0).

## Frozen lists (`$fix`; `$metadyn` is every other atom)

| Block | Frozen, 0-based | `$fix` line, 1-based |
|---|---|---|
| proline_N | 3, 4, 6, 7, 8, 9, 10, 11, 12 | `4-5,7-13` |
| proline_N loose | 7, 8, 9, 10, 11, 12 | `8-10,11-13` |
| Cu TS | 0, 1, 78, 79, 80, 81, 85 | `1-2,79-82,86` |

## Files

| File | From | sha256 |
|---|---|---|
| `proline_N.gfnff.crest_conformers.xyz` | slice 05, job `s0107-05-crest-blocks2`: `<scratch>/crest_blocks/proline_N.gfnff.crest_conformers.xyz` (our N_Anti_12 TS, `crest-blocks` of `own_plans.py`) | `05fd0f0e20a7d9db3b6f4016571094820897115bcc4ac564cec73fb3c0fa07c8` |
| `proline_N_loose.gfnff.crest_conformers.xyz` | slice 05, job `s0107-05-crest-blocks2`: `<scratch>/crest_blocks/proline_N_loose.gfnff.crest_conformers.xyz` (the loose block of the same run) | `9c4c68486dbe639a0b15b429edd53697e6000fc2fd4b6090c9996fe41598dabe` |
| `cu_ts.gfnff.crest_conformers.xyz` | the probe scratch `<home>/.cache/eta-rxncat-tmp/crest-probe/runs/cu_ts/gfnff_a/crest_conformers.xyz` | `cb14c5447e1054d69e0da715218f7842caebd456e88836b796469533a4595689` |
| `TS_proline_N.N_Anti_12.uma.m1.xyz` (seed of both proline_N blocks) | slice 05, job `s0107-05-crest-blocks2`: `<scratch>/crest_blocks/TS_proline_N.N_Anti_12.m1.xyz` (slice 04's N_Anti_12 TS, the seed of both blocks) | `a1a1ab34e4b4da562befcb0886689d593a31e28de20218be594c8fcdf68587a9` |
| `cu_ts.cu_ts.gfn2.m0.xyz` (seed of the Cu block) | the probe scratch `<home>/.cache/eta-rxncat-tmp/crest-probe/seeds/cu_ts.cu_ts.gfn2.m0.xyz` | `4ec7f3dc3d71111e8f3f97163d5d6da3b7df058404e1d14d610825c19683bbc2` |

Charge 0, multiplicity 1 for all.
