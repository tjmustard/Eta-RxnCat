# Sources: the Tier 5 structures and plans (v0.9.0 slice 02; ours since v0.10.7 slice 09)

The proline- and dimethylamine-catalysed α-aminoxylation of propanal with nitrosobenzene, and the
three Tier 5 `RunPlan` files built on it. No engine was run to make any file here. Indices are
0-based, in the atom order of eta's recipe (`tests/e2e/data/structures/RECIPE.md`).

- **The reaction and its numbers:** Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**,
  *126* (43), 13912–13913, DOI [10.1021/ja0464746](https://doi.org/10.1021/ja0464746). The paper's
  Supporting Information is not committed and neither is any text extracted from it.
- **The structures are ours.** Since v0.10.7 no structure in Tier 5 is the paper's. The three seeds
  (`proline_enamine`, `nitrosobenzene`, `dimethylamine_enamine`) are relaxed structures of ours and
  the five TS templates (`O_Anti_10`, `O_Syn_11`, `N_Anti_12`, `N_14`, `N_14_prime`) are the
  searched results of v0.10.7 slice 04, all under `tests/fixtures/v0.10.7/structures/` and read
  through `tests/our_structures.py`. Each has a record (SMILES, DOI, recipe values, start, settings,
  result and sha256) under `docs/prd/v0.10.7/structures/`. The atom order of a TS is the paper's
  numbering, so the active sets, forming bonds and spectator rings below stay as TJ set them.
- **O-13 has no structure of ours.** TJ dropped it (2026-12-21), so `TS_dma_O` is not in any plan.
  The paper's printed numbers for O-13 stay in the table below, with the DOI, as literature.
- **Energies as printed.** The paper prints the SCF energy and the *thermal corrections* (ZPE,
  H, G), not total enthalpies or free energies, and states no level of theory in any block. The
  table repeats them as printed (Hartree); `H(corr)` is the line printed `Enthalpy (H)` and
  `G(corr)` the line printed `Gibbs Free Energy (G)`. No total is computed here. Gas phase. Our
  files carry none of them: `tests/e2e/test_e2e9_tier5_data.py` holds the same numbers as
  `LITERATURE`, and a test checks that the table and `LITERATURE` agree.

| Role | Paper page | SCF E (Eh) | ZPE | H(corr) | G(corr) |
|---|---|---|---|---|---|
| `proline_enamine` | 10–11 | −517.868176899 | 0.206776 | 0.218746 | 0.169482 |
| `nitrosobenzene` | 11 | −361.539779377 | 0.097589 | 0.104709 | 0.067192 |
| `O_Anti_10` | 1 | −879.400303424 | 0.305039 | 0.323387 | 0.258334 |
| `N_Anti_12` | 5 | −879.397947055 | 0.307137 | 0.324801 | 0.262614 |
| `O_Syn_11` | 2–3 | −879.394276680 | 0.304734 | 0.323064 | 0.257437 |
| `dimethylamine_enamine` | 11 | −251.879305004 | 0.154548 | 0.163283 | 0.123352 |
| `O_13` | 10 | −613.392845232 | 0.254069 | 0.269234 | 0.213138 |
| `N_14` | 10 | −613.369373235 | 0.253959 | 0.269223 | 0.212086 |
| `N_14_prime` | 10 | −613.399741147 | 0.254954 | 0.269840 | 0.214511 |

The structures of ours, with the sha256 that `test_e2e9_tier5_data.py` pins for each:

| Role | File of ours | Atoms, formula | sha256 |
|---|---|---|---|
| `proline_enamine` | `proline_enamine.relaxed.xyz` | 24, C8H13NO2 | `397a222cc02f7e02d57f5170180ca6bac536eeb0c75e9514e3bd495f01c6a15b` |
| `nitrosobenzene` | `nitrosobenzene.relaxed.xyz` | 13, C6H5NO | `77cbc5bab2e2331900c91b0b73b10f0d4962d7ff52c0b6758cf8507b246b13a7` |
| `O_Anti_10` | `O_Anti_10.result.xyz` | 37, C14H18N2O3 | `1d94f5fe7567e2d2e33ca6d7acffb320e5b92e04c204ac4b9f1d98b9325407af` |
| `N_Anti_12` | `N_Anti_12.result.xyz` | 37, C14H18N2O3 | `851ca83676db99e8718047b6cd4479050afa4df42cda164a4b7c1a1e189963cf` |
| `O_Syn_11` | `O_Syn_11.result.xyz` | 37, C14H18N2O3 | `d14d0748161fce641e46db0688157dd914b9216a42c55387344e295cc6274a0a` |
| `dimethylamine_enamine` | `dimethylamine_enamine.relaxed.xyz` | 17, C5H11N | `8455e2492665e75d3aa64f4d3c0748ad336c4155441e16aec31b7876ed77fbc6` |
| `N_14` | `N_14.result.xyz` | 30, C11H16N2O | `30eaf66d83b14f63bfc283d4fbe395a2e6f22eba155d501a996cfe3149dcec63` |
| `N_14_prime` | `N_14_prime.result.xyz` | 30, C11H16N2O | `c944c72dd75202dd31f10b09a3e646e7e08489cfb39ee05102c9bbd4742acdc8` |

`tests/e2e/test_e2e9_tier5_data.py` asserts the sha256s, the formula, that every H has one perceived
bond and every C at least three (`perceive_bonds`), the fragment counts and SSSR rings, and TJ's
active sets. Perceived fragments and rings (file order): the enamine has one fragment and the
pyrrolidine `[0, 1, 3, 5, 11]`; nitrosobenzene one and `[2..7]`; O-Anti-10 two (the forming C–O is
not perceived) with `[3..7]` and `[24..29]`; N-Anti-12 one with `[0, 6, 23, 26, 29]` and
`[12, 13, 15, 17, 19, 21]`; O-Syn-11 two with `[3..7]` and `[21..26]`; the dimethylamine enamine one,
no ring; N-14 and N-14′ one each with `[8..13]`. All are the same on our files as they were on the
paper's (R30, slice 09).

## What moved when our structures replaced the paper's (R30, slice 09)

No window, limit or tolerance moved. Measured on our files, the forming-bond distances inside the
unchanged window 1.6–2.2 Å are O-Anti-10 1.984 Å (was 2.163), N-Anti-12 1.859 Å (was 1.831), O-Syn-11
1.999 Å, N-14 1.808 Å (was 1.750) and N-14′ 1.833 Å (was 1.775). The sha256 of each file moved from
the paper's to ours (the table above). The paper's files had these sha256 values, kept here as the
record of what was replaced:

| Role | sha256 of the paper's file |
|---|---|
| `proline_enamine` | `03d92e7812a5cf79aa34cd51fc2c6bfd8a7e53c9e51e5f59fba15cf6a6efb386` |
| `nitrosobenzene` | `a67a13c8ce5b6d23c82b360a3b131219ffd482a5a20444a7a2860669456bce7d` |
| `O_Anti_10` | `2cd7d2049e5f22a449131957639376e5c79ec29ab8020002b5ee27bcc23c363d` |
| `N_Anti_12` | `8409539283a881a74e85c7045e707a79d4286a53aa29f5089cc6419b2041508e` |
| `O_Syn_11` | `37b8745e9a9478cefff0799588adef9aebdc791fc3e923d0a17815b6033b9d4a` |
| `dimethylamine_enamine` | `c5a0d7307043e7b567e9a24d0965fff8d4ba233379478feb3052634a4fede2ab` |
| `O_13` | `e1c85604ba71b1a89752a0b24a0a6fd9599f0e1489e1f1ec42282cc958830319` |
| `N_14` | `d8654c8696079b53314bf3f5dc1288cd891869b12c75c0f61781f54992a9a21d` |
| `N_14_prime` | `0988c3cd15dc9c913823544e752881ebb837d08c947de30866111bcd311174cf` |

The plans moved once: their digests and stage keys are in the slice 09 proof, equal to the ones
slice 05 rendered. Every other plan pin stayed.

## What differs from TJ's builder (DV-13)

TJ's bundle builder holds an O-Anti TS literal with **35 atoms**. The paper's (R)-O-Anti-10 has
**37** (C14H18N2O3), and so has ours. The builder and its YAMLs are not committed and are reference
only.

## N-14 and N-14′ (R31)

The paper's N-selective dimethylamine block is headed `N-14′` and the block after it `N-14`.
Gas-phase header arithmetic at 1 atm from the table above (kcal/mol, 627.5094740631 per Eh, SCF E
plus G(corr); ΔG per Grimme, *Chem. Eur. J.* **2012**, *18*, 9955, DOI
[10.1002/chem.201200497](https://doi.org/10.1002/chem.201200497)):

| Pair | ΔG |
|---|---|
| N-14′ − O-13 | −3.47 |
| N-14 − O-13 | +14.07 |

**N-14 as labelled lies 14 kcal/mol above O-13, N-14′ reproduces the paper's N-major sign.** The
plans therefore use N-14′ for the dimethylamine N pathway. `N_14` is the fourth TS node `TS_dma_N14`,
run and reported only (TJ's early row "C: Run both", added by v0.9.0 slice 05). TJ confirms the
assignment on the early confirmation row (R31). The numbers are literature: O-13 has no structure of
ours, so the test that checks them (`test_literature_g_gives_n14_prime_the_lower_dimethylamine_n_ts`)
reads `LITERATURE` and no file.

## Derived SMILES

The recipe's SMILES of the three structures that seed species:

| Species | SMILES |
|---|---|
| proline enamine of propanal | `C/C=C/N1CCC[C@H]1C(=O)O` (S at the ring carbon) |
| nitrosobenzene | `O=Nc1ccccc1` |
| dimethylamine enamine of propanal | `C/C=C/N(C)C` |

Two species have no structure of the paper's and are SMILES-bound, so eta computes them: propanal
`CCC=O` and the product 2-(phenylaminooxy)propanal `C[C@H](C=O)ONc1ccccc1` (R by RDKit's CIP
labels, consistent with the (R) labels of the transition structures). Their plan templates are
eta's own RDKit embed (ETKDGv3, seed 42, `AddHs(smiles)` order; `tests/e2e/own_plans.own_embed`),
which exist only to give the graph a starting geometry; the engine's conformer search replaces them.

## The plans (mission R30; slice 09)

`t5.gfn2.plan.yaml` and `t5.uma.plan.yaml` are rendered by `tests/e2e/test_e2e9_tier5_data.py`
(`python tests/e2e/test_e2e9_tier5_data.py` rewrites them) and checked there: they load, bind,
round-trip, hold no absolute path, and equal what the builder renders. The graph is one plan schema 1
graph, the run plan schema 1 (Q-E3 B). The seeds are embedded in the plan (`seed_geometries`), in
the `AddHs(smiles)` order a binding names; no seed is a path. The three proline TSs declare
`allowed_h_moves` (the acid proton: `N_Anti_12` `[4, 3, 11]`, `O_Anti_10` `[18, 20, 17]`, `O_Syn_11`
`[20, 19, 17]`; RECIPE.md §3). The level definitions are `tests/e2e/e2e_env.py`'s (`engine_for`):
GFN2 is `xtb_subprocess`/`gfn2` with ALPB `gsolv`; UMA is `uma_direct`/`uma-s-1p2p1`, high
precision, CUDA. The stall budget and cap are v0.8.0's defaults (no plan field).

`t5.crest.uma.plan.yaml` (v0.10.0 slice 12) is `t5.uma.plan.yaml` with `ensemble_options.sampler:
crest` and nothing else changed; the builder renders it too (`plan_text("crest.uma")`) and a test
checks that it differs from `t5.uma` in the sampler only. Its sha256 is pinned in
`tests/unit/test_dump_stability.py`. CREST: Pracht, P.; Grimme, S.; Bannwarth, C.;
Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.;
Steinbach, P.; Wesołowski, P. A.; Zeller, F. *J. Chem. Phys.* **2024**, *160*, 114110, DOI
[`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); its search method: Pracht, P.; Bohle, F.;
Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI
[`10.1039/C9CP06869D`](https://doi.org/10.1039/C9CP06869D).

| Node | Kind | Source | Notes |
|---|---|---|---|
| `proline_enamine`, `nitrosobenzene`, `dimethylamine_enamine` | reactant | our relaxed structures | conformer options `n_embed` 10, `seed` 42 |
| `propanal` | reactant | SMILES | no seed |
| `product` | product (priority 2) | SMILES | no seed |
| `TS_proline_O` (pathway `O`) | transition state | rank 1 `O_Anti_10`; rank 2 `O_Syn_11` | unmapped (Q-C3 A) |
| `TS_proline_N` (pathway `N`) | transition state | `N_Anti_12` | unmapped |
| `TS_dma_N` | transition state | `N_14_prime` | unmapped; no pathway label |
| `TS_dma_N14` | transition state | `N_14` | unmapped; no pathway label; reported only (slice 05) |

Choices the SPEC left to the builder:

- **O-Syn-11** is the **rank-2 template** of `TS_proline_O`, not a second node. The fallback tries
  it only when O-Anti-10 cannot be built, and the TS record names the template used, so it cannot
  silently replace the cycle's T0.
- **Selectivity** is `regio`. A plan scores one selectivity over one reactant set, so the proline
  TSs carry the `O` and `N` labels and the plan scores proline O against N. The dimethylamine TSs
  carry no label; their gap is read from the two TS ensembles' free energies by whoever runs the
  plan.
- **Active sets** (the constrained core): TJ's for O-Anti-10 `[1, 2, 3, 17, 18, 19, 20]` and
  N-Anti-12 `[6, 7, 8, 3, 4, 10, 11]` verbatim, each holding its transferring H (H18, H4). By the same
  pattern (enamine N and C=C, the atoms of the forming bond, the acid H and O): O-Syn-11
  `[1, 2, 3, 17, 18, 19, 20]`. With no acid, the dimethylamine TSs take the enamine N and C=C and the
  nitroso N and O: N-14 and N-14′ `[0, 1, 2, 4, 5]` (O-13 `[0, 9, 11, 13, 14]` went with its TS).
- **Forming bonds**: one per TS, the carbon–heteroatom bond (O-Anti-10 `(1, 19)`, N-Anti-12
  `(8, 10)`, O-Syn-11 `(1, 18)`, N-14 and N-14′ `(2, 4)`; O-13 `(11, 13)` went with its TS). The
  proton transfer is inside the
  active set and is not a forming bond.
- **Spectator rings**: every ring of each TS template (the pyrrolidine and the phenyl ring, in the
  atom order of the recipe) and every ring of each species (in `AddHs` order).
- **TS ensemble sizes** (slice 05, mission T16): UMA keeps `n_embed` 10 and `n_perturb` 10; GFN2
  takes 5 and 5 (TJ's Q-C7 A, "small sizes"), because its Tier 5 searches ran up to about 136 s each
  and 10 + 10 could exceed the 5400 s per-command cap. The harness also builds a per-TS-node plan
  (`five_tier.t5_node_plan`) so GFN2's Tier 5 can run one TS node per command.

## The Tier 1 to 3 plans and Tier 4 by reference (slice 05, mission R18)

`tests/e2e/five_tier.py` renders `t1.<engine>.plan.yaml`, `t2.<engine>.gas.plan.yaml`,
`t2.<engine>.plan.yaml` and `t3.<engine>.plan.yaml` (`python tests/e2e/five_tier.py` rewrites them;
`tests/unit/test_five_tier_harness.py` checks that they equal what it renders and that they bind).
Their species and seeds are eta's own since v0.10.7 (the reactions are those of Liu, Paton, Kim, Liang,
Houk, *J. Am. Chem. Soc.* **2013**, *135*, 15642, DOI
[10.1021/ja408437u](https://doi.org/10.1021/ja408437u)); seed paths
are embedded in each plan (v0.10.7: ours; slice 08). Free energies are quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*,
9955, DOI [10.1002/chem.201200497](https://doi.org/10.1002/chem.201200497)).

| Plan | Content |
|---|---|
| `t1.<engine>` | 1,3-dimethoxybutadiene at one level; the e2e5 conformer options (`n_embed` 40) |
| `t2.<engine>.gas` | cyclopentadiene, cyclopropene and P1a_n at the engine's level |
| `t2.<engine>` | the same plus one `single_point` refine level on `xtb_subprocess` GFN2 with ALPB (dioxane), in both the GFN2 and the UMA plan, because UMA refuses implicit solvation (lead ruling D2) |
| `t3.<engine>` | TS1a_n (unmapped start from its XYZ) and TS1b_n (the engine's promoted relaxed graft as the start), both with forming bonds `[1, 2]` and `[3, 5]` |
| Tier 4 | not copied: `../e2e8/t4_endo_exo_unmapped.<engine>.plan.yaml` and `../e2e8/t4_mapped_selectivity_pruned.<engine>.plan.yaml`, by path. The pruned command's TS1b_x start is not the yaml's pure graft: the harness relaxes that graft on the run's engine (`t4.grafted_exo_start`, core `[1, 2, 3, 5]`, `maxiter` 200) before the command and writes `exo_start.json`, as v0.8.0 did (see `../e2e8/SOURCES.md`; structures from Liu et al. 2013, DOI [10.1021/ja408437u](https://doi.org/10.1021/ja408437u)) |

## The minimal one-pair cycle (mission R15)

One `CycleSpec`, `minimal_one_pair_cycle`: I0 = proline enamine with one free nitrosobenzene, T0 =
`TS_proline_O` (O-Anti-10). The overall reaction is propanal + nitrosobenzene →
2-(phenylaminooxy)propanal (C9H11NO2). The states are C14H18N2O3 = enamine (C8H13NO2) +
nitrosobenzene (C6H5NO); the enamine is proline + propanal − H2O, which the checker verifies as
elements. Proline and water appear in no state or overall species (the catalyst cancels), so the
plan needs no proline or water node. With fake energies the plan binds and `analyze_cycle`'s mass
balance passes. ΔG_r is reported by a run and never gated against the literature.
