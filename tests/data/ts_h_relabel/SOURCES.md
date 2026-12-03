# H-relabel identity fixtures (v0.10.0, slice 08)

Eleven transition-state geometries, 0-based atom order as stored, one XYZ file each (Angstrom;
neutral singlets). Forming bonds: C11–O13 (`O_13`), C8–N10 (`N_Anti_12`).

## Provenance

- eta-rxncat's own outputs: the v0.9.0 Tier 5 UMA runs `t5.uma__TS_dma_O` (`O_13`) and
  `t5.uma__TS_proline_N` (`N_Anti_12`).
- Their seeds were transcribed from Cheong, P. H.-Y.; Houk, K. N. Origins of Selectivities in
  Proline-Catalyzed α-Aminoxylations. *J. Am. Chem. Soc.* **2004**, *126*, 13912–13913. DOI:
  [`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746).
- Engine: UMA. Wood, B. et al. UMA: A Family of Universal Models for Atoms. *Adv. Neural Inf.
  Process. Syst.* **2025**, *38*, 143528–143564. DOI:
  [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310).
- Copied from the planning inventory `ts_inventory_v2.json` (sha256
  `af782109c178d1328c3f6685b9127e0b347d33785eb5d620b7ebd9ddd37cec5a`), the `atoms` of each
  `<family>@uma-v0.9.0-s<k>` row. Each file was read back and compared with its row: symbols equal,
  max |Δ| = 0.
- Verdicts: the project owner's review, `tj_verdicts_v2.json` (sha256
  `1ab8c00c91e025ceaa6dbe158faf369f0083df7995179de6aeaa88c12c0f0f1d`).

## Files

| File | Inventory id | Verdict | Reviewer's note, verbatim | sha256 |
|---|---|---|---|---|
| `O_13_s2.xyz` | `O_13@uma-v0.9.0-s2` | good | "IRC or the cheap nudge TS in both directions and optimize would confirm correct chemical structure for intermediates before and after." | `003e4705d41424c48f9d3a2cbb8769520c2a8e6f44bc2164ea8f6b3375f8b1c9` |
| `O_13_s4.xyz` | `O_13@uma-v0.9.0-s4` | bad | (none) | `313436e47f90a0fdfa69b4d991b88401d9cf2f1f45bd9887216b68071c6e8b32` |
| `O_13_s6.xyz` | `O_13@uma-v0.9.0-s6` | good | "IRC or the cheap nudge TS in both directions and optimize would confirm correct chemical structure for intermediates before and after." | `b8cdca21e0a50516d3d34b2c53a231f4c001cf5c0f6bb79efa62da43dc301fdd` |
| `O_13_s7.xyz` | `O_13@uma-v0.9.0-s7` | good | "IRC or the cheap nudge TS in both directions and optimize would confirm correct chemical structure for intermediates before and after." | `6eae271cbc657e64f738ff7639d827e9359fa1476a478602eec0fc6dcf72ccd7` |
| `O_13_s8.xyz` | `O_13@uma-v0.9.0-s8` | bad | (none) | `1dacd77864e6f2d12ee497e0ed0798a174ada28bdbaf0ad201e12d05f208646f` |
| `O_13_s10.xyz` | `O_13@uma-v0.9.0-s10` | good | (none) | `87e60186daa7e522ac9879512435eac7a395e0334d374a7ce2f6ba4af94d4135` |
| `N_Anti_12_s3.xyz` | `N_Anti_12@uma-v0.9.0-s3` | bad | "Good TS frequency, but not the right transition state. Hydrogen is transferred to oxygen when it shouldn't have" | `a45ebad71a84a45ca37b29a9ae7bf1f3e2b21567cedab61edc0d4437063b2b6f` |
| `N_Anti_12_s4.xyz` | `N_Anti_12@uma-v0.9.0-s4` | bad | "Good transition state frequency. Bad structure Therefore, wrong transition state" | `7d6cf6678e937802740b612da328c61c2b8970daddb189921255d4f5b15c81fd` |
| `N_Anti_12_s7.xyz` | `N_Anti_12@uma-v0.9.0-s7` | bad | "Wrong transition state structure, Wrong chemistry" | `736fbb149a30c0f3f171802797ce8fcc9357ba3f1836f338c69014248364bcec` |
| `N_Anti_12_s8.xyz` | `N_Anti_12@uma-v0.9.0-s8` | good | "Good transition state frequency, good chemical structure" | `762d8c51794bb555b8a104e4d01e085118854db95e7a06dff37ac7b26eba3876` |
| `N_Anti_12_s9.xyz` | `N_Anti_12@uma-v0.9.0-s9` | bad | "Wrong structure, wrong chemistry" | `f20abd9bb83f3cdda8c1c84b021da9f8efb52f703c4c00ed4bb1ce263cd3a87b` |
