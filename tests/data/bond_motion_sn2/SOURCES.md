# G-E test saddles: the gas-phase S_N2 TS (v0.10.5, slice 02)

Two transition-state geometries and their Cartesian Hessians of Cl⁻ + CH₃Cl (`ClC.[Cl-]`, charge −1,
singlet), 0-based atom order Cl0, C1, Cl2, H3, H4, H5 (Angstrom; Hessians in Eh/Bohr², 18 × 18,
`numpy.save` float64). Forming bond C1–Cl2, breaking bond Cl0–C1.

## Provenance

- eta-rxncat's own outputs: the resolve stage's PM-C1 measurement for the v0.10.5 compile (12-10),
  the `ts_forming_only` saddle at each level (a P-RFO search from the forming-only pick, then the
  frequency Hessian at the converged geometry). No paper geometry or SI file is used.
- `uma/`: engine `uma_direct` 2.26.0, model `uma-s-1p2p1`. Wood, B. et al. UMA: A Family of
  Universal Models for Atoms. *Adv. Neural Inf. Process. Syst.* **2025**, *38*, 143528–143564. DOI:
  [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310).
- `gfn2/`: engine `xtb_subprocess`, xtb 6.8.0, GFN2-xTB. Bannwarth, C.; Ehlert, S.; Grimme, S.
  GFN2-xTB—An Accurate and Broadly Parametrized Self-Consistent Tight-Binding Quantum Chemical
  Method with Multipole Electrostatics and Density-Dependent Dispersion Contributions. *J. Chem.
  Theory Comput.* **2019**, *15*, 1652–1671. DOI:
  [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176).
- Copied byte for byte from the planning scratch `<home>/.cache/eta-rxncat-tmp/r0105/pmc1/<level>/`;
  each sha256 below equals the one the slice SPEC names.

## Files

| File | sha256 |
|---|---|
| `uma/ts_forming_only.xyz` | `85c83d2bc7de6167d9c8fd8f8efb2c8696d84a8f5e3c776509ae1bf091875fc2` |
| `uma/ts_forming_only.hessian.npy` | `ca7555bae4760961547a15f2c8e454b60337ed823415fb8556365feb3071ba43` |
| `gfn2/ts_forming_only.xyz` | `c59522a4dee973b2bfedcc4c1e0bc6f08d6115d71b76f0b8d4a00a9ad56a58ae` |
| `gfn2/ts_forming_only.hessian.npy` | `8247a5dd788a824d90cc9bd8a2f07b764fde53d135a74914d3baffcc8bc8f365` |

## Read by

`tests/unit/thermo/test_bond_motion.py` (T1, T2) and `tests/unit/orchestrator/test_bond_motion_wiring.py`
(T7): opted in to G-E at TJ's marks (signed overlap 0.85, per-bond score 0.70, noise band 0.02), the
saddle passes with PM-C1's values: UMA signed 0.929, per-bond 0.805; GFN2 0.905, 0.784.
