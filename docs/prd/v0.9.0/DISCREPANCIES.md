# v0.9.0 starter discrepancy register

**Purpose.** `PRDs/Eta-RxnCat-v0.9.0.zip` (sha256
`1063cacd994a7adcc232a9c77e4518ffe1864f3232422ab08c91e2d37a91160d`) ships a starter implementation,
unpacked here under `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/` (45 files, byte-identical to the zip, plus the
gate file `.ruff.toml`, which is not part of the starter and keeps the pre-commit lint off it). The
plan copy inside it, `Eta-RxnCat-v0.9.0/Eta-RxnCat_Living_Master_Plan.md`, has sha256
`ea483e29098fe9e327b71a6ae0f66ddbe4ff8c924e29e82b1bdf1148148e3cb6`, identical to the authoritative
`PRDs/` plan (so `docs/prd/PLAN_DISCREPANCIES.md` has no v0.9.0 row of its own). The starter is
reference only: the code in `src/` and `tests/` is written fresh from the mission's slice specs, and no
code is copied from it. This register records every difference between the starter and the rewrite, so
each one can be reviewed and fixed if needed.

TJ, Q2 (v0.3.0, standing): "B use it as reference only. Keep a list of the discrepancies so that if
needed, we can go through each of them and fix any issues that arise."

**Clean room.** The starter's code was not read to write this register: rows DV-01 to DV-13 take their
text from mission §5 "Starter and plan discrepancies" of `missions/release-0.9.0/SPEC.md`, and DV-14
from the slice 01 probe.

## Scope

The rows of mission `missions/release-0.9.0/SPEC.md` §5 "Starter and plan discrepancies", plus DV-14.
Starter paths are relative to `docs/prd/v0.9.0/Eta-RxnCat-v0.9.0/`. R-, G- and PD-numbers cite the
mission SPEC and `docs/prd/PLAN_DISCREPANCIES.md`.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. The Slice column
names the implementing slice or slices. An audit lists a row in its PASS handoff when its slice
satisfies it, and the scribe closes it at v0.9.0 docs time.

## Starter files (sha256, sorted by path)

```
be9a8b1192d13313be459dfc026e2119d60ade8e0d708080a999509792d8401b  Eta-RxnCat-v0.9.0/AGENTS.md
ea483e29098fe9e327b71a6ae0f66ddbe4ff8c924e29e82b1bdf1148148e3cb6  Eta-RxnCat-v0.9.0/Eta-RxnCat_Living_Master_Plan.md
0142d01d180d7682bb00d458f7320ca256152a2d3db06da53d6bbc37e718806a  Eta-RxnCat-v0.9.0/README.md
81d526dad8d4730a73fbe30eaba6773ca4061cf6ea1e29d81cbb24faa0770270  Eta-RxnCat-v0.9.0/pyproject.toml
3d5a2cf610734f0ee9c02192735124c1fac9a827f7530338f01ae2b2128690ff  Eta-RxnCat-v0.9.0/src/eta_rxncat/__init__.py
4c1f0353223fb5d1e5bc2bfe7c473a5d4ae7f7d95a5748311e290ade62eaf89c  Eta-RxnCat-v0.9.0/src/eta_rxncat/cli.py
463b53ab83c27dd23d0df67693a8968fba186d38a911e99007e69532e388bd08  Eta-RxnCat-v0.9.0/src/eta_rxncat/conformers/__init__.py
d3d5fb49e23d28a98d93a5b26c58f3b78186a339b0e3ee259e78b62e5263eb72  Eta-RxnCat-v0.9.0/src/eta_rxncat/conformers/ensemble.py
71af842c0cc19380273a916c4e068ce23b7c48c83a7b86ebd1d5daaa709c4d93  Eta-RxnCat-v0.9.0/src/eta_rxncat/core/__init__.py
13634dec4b731c9d85e1c6865b45d2310e1bff1c9ecdb29b24590f8d862f9fd0  Eta-RxnCat-v0.9.0/src/eta_rxncat/core/models.py
6b2b85a536e58156e7e1bf005ebe86f52595d34d5b35f8fa1e463227924a25ae  Eta-RxnCat-v0.9.0/src/eta_rxncat/core/reaction_graph.py
1a7faff35ed4f5a8487241ac2b18914b7d7be5807dd97e0988bd3a8c81beb1ed  Eta-RxnCat-v0.9.0/src/eta_rxncat/core/thermo.py
472fcbd4d8da15105307aa9aabc774c5d8b13afb8c8c6cd1daca98a02d1e5e54  Eta-RxnCat-v0.9.0/src/eta_rxncat/engines/__init__.py
23177208c1770212f3c4b74538cb230cf766ad2fa170f2ebab663cadf4e738df  Eta-RxnCat-v0.9.0/src/eta_rxncat/engines/base.py
7651aec1a626da6abb4568833d97ad0c6836c7b22cff1801863afbb8ec320156  Eta-RxnCat-v0.9.0/src/eta_rxncat/engines/mlip.py
2b214584bc6adfe6704a654b9045965bcf968f18985d28186b2d53d59076faa7  Eta-RxnCat-v0.9.0/src/eta_rxncat/engines/pyscf_engine.py
fbd24e11b4c1269abddb2db9a378a32409e8c34c03cb8486592d6c2859d73a96  Eta-RxnCat-v0.9.0/src/eta_rxncat/engines/rdkit_xtb.py
8f7611a72f269f757fb8345851dd3357d51f857034ad3df36a54007994097071  Eta-RxnCat-v0.9.0/src/eta_rxncat/mapping/__init__.py
9fd962372458dc60998b86fa5730a6dc1e53df4b837c3bcb1362267c99a101ec  Eta-RxnCat-v0.9.0/src/eta_rxncat/mapping/core_mapper.py
a13bc8851d3f133ab3db41f02c51e0a3aef888d3c08454386871c6d993920735  Eta-RxnCat-v0.9.0/src/eta_rxncat/mapping/enumerator.py
acae51005256dfe263067472a1388d44a63af9a10ba3f3173575bf1f95b67c86  Eta-RxnCat-v0.9.0/src/eta_rxncat/optimize/__init__.py
6320acfa603878c6698bd931dfe706ae577c599320d30da5cad1d01a422f42e5  Eta-RxnCat-v0.9.0/src/eta_rxncat/optimize/gs_optimizer.py
da3ac514ecafbd1829cab3e93f44f3ae3a2fc97934faf626bb1149694edc99f1  Eta-RxnCat-v0.9.0/src/eta_rxncat/optimize/ts_optimizer.py
00a569d23af4560266bf0366132139c0d441c58af6cd17e4b38be9f582713814  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/__init__.py
dd29c0208060635f0b4e0de73dc77ef9bdc715f375ef1d7a6330c1c5ff36cc24  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/energetic_span.py
1a1643ab97770a60754ba5414e2b652bcb6efa5d875824636e4a3ac0f05c7858  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/reporting.py
c5b2c7f1547df233c5ee81c866efad6bada27e2759d4fc588150a5f18d7902df  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/scheduler.py
5ddd3aa41b9337d70ce25e64f035ccf174292522e89d5785aeb13bcb1b3a9c2b  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/selectivity.py
b855a9214edb42bed4eeaf33a27697a8cade7ba9d421afff72c1eb099a756ad5  Eta-RxnCat-v0.9.0/src/eta_rxncat/orchestrator/topology_audit.py
54c757b6364550b5f5cf70d4609640067abed565b898170b229a0b595e2fdfb4  Eta-RxnCat-v0.9.0/src/eta_rxncat/store/__init__.py
893c7654b6842912c3bd6fc9e528def8ffc64623f606f03aad02f94b9d018486  Eta-RxnCat-v0.9.0/src/eta_rxncat/store/artifact_store.py
9d0cfcd002e95e69b35cb9dbbf828b18a05de0e963b7f6a22e3719d6a27ea14e  Eta-RxnCat-v0.9.0/src/eta_rxncat/utils/__init__.py
c7ff3b3fac91b73a9e5243d122ef21a3343e2ccb3687adc220b8453fae50fb0e  Eta-RxnCat-v0.9.0/src/eta_rxncat/utils/hw_probe.py
4905299ad38147ce2fc29527cd2812bf707f11187bb76bd01ac1e2830872a319  Eta-RxnCat-v0.9.0/tests/e2e/fixtures/example_reaction_graph.yaml
dedce3c9acb9c5f52c1787e9360965d70f16ccea514648013fe39baf6a876dd8  Eta-RxnCat-v0.9.0/tests/e2e/test_human_fixtures_harness.py
94edd5de4d1ec7a2d5f42a325fe21211bdf371aef0eeb407d46913a634e627e1  Eta-RxnCat-v0.9.0/tests/integration/test_v080_orchestrator.py
19daf6124b844070c4e6ad96a02dac7e17d5d89640b9b83a993708440aff02a7  Eta-RxnCat-v0.9.0/tests/unit/test_core_schemas.py
ad17d0bd4c47e724df63ad88cd62c9a5451723cef379d4411d8105d73a56ec78  Eta-RxnCat-v0.9.0/tests/unit/test_engines_v020.py
3a579cfbce91c86a4bb813ddd3a537b208d8fd77742a98e1f2c267256dcb8ca8  Eta-RxnCat-v0.9.0/tests/unit/test_hw_probe.py
1496c28244a0f8374bef60ab81328aa08c5c36190658f44a2e2c754c6fa29ef0  Eta-RxnCat-v0.9.0/tests/unit/test_v030_thermo_conformers.py
7091704036f57eb9705822095f4bbca8203d1c81c65bd6f764eb99bdd7c64107  Eta-RxnCat-v0.9.0/tests/unit/test_v040_core_mapper.py
0258f127b8059f74a49357f1270b260462d6f930ade98eb28494ed479c2f1ea8  Eta-RxnCat-v0.9.0/tests/unit/test_v050_ts_prfo.py
fff8b525139897cb6d84b8539093cb3d13de9fd8d6e9dad6630892d088455d3d  Eta-RxnCat-v0.9.0/tests/unit/test_v060_selectivity.py
177384780aa63dcb3a45498f7a26a17cbc2872271d3d38b7be7a1a67280fc7d6  Eta-RxnCat-v0.9.0/tests/unit/test_v070_enumerator.py
814715e20432ec1f44e10acdaea6ad42cb63d04f20bae5de5aa5cd180c6d115b  Eta-RxnCat-v0.9.0/tests/unit/test_v090_topology_and_reporting.py
```

## Register

| Row | Starter | Starter does | eta v0.9.0 | Slice | Status |
|---|---|---|---|---|---|
| DV-01 | `orchestrator/topology_audit.py` | hardcodes covalent radii, factor 1.25 | `perceive_bonds` only (R1, T1); no radii table. The rule is the covalent-radius sum + 0.45 A, not a covFactor (DV-14) | 01 | resolved (slice 01) |
| DV-02 | `TopologyDiffReport` | free-text `warnings` | code-only reasons (R2, Contracts) | 01 | resolved (slice 01) |
| DV-03 | audit scope | audits only edges touching a non-active atom | whole-graph diff vs the declared graph, then classify (R2, H-4) | 01 | resolved (slice 01) |
| DV-04 | `reporting.py` | CSV only | JSON + CSV (R9) | 03 | resolved (slice 03) |
| DV-05 | `WorkflowExecutionReport`, `GraphOrchestrator` | starter types | `SchedulerRun`, `run_plan` (R9, R17) | 03, 05 | resolved (slices 03, 05) |
| DV-06 | report columns | `delta_g_dagger_kcal`, `ddg_dagger_kcal`, `ee_percent`, `tof_s_inv`, `cache_misses` | `ddG_dagger_kcal_mol`, `selectivity_percent`, `tof_span_per_s`; no `cache_misses` (Contracts) | 03 | resolved (slice 03) |
| DV-07 | `MolecularState` use | `MolecularState(name=…)`, `coords_array()` | no such field or method; the real model | 01, 03 | resolved (slices 01, 03) |
| DV-08 | fixture YAML | `node_id`, `template_id`, `stage:`, engines `uma`/`pyscf`, `concentration_mol_l` | schema 1 (`id`, `kind:`, `uma_direct`, `standard_state_mol_l`) (R30, R18) | 02, 05 | resolved (slices 02, 05) |
| DV-09 | harness | one `e2e` marker, `tests/e2e/fixtures/`, no tiers | `e2e`+`slow`+engine markers; `tests/e2e/data/` (R17, R18) | 05 | resolved (slice 05) |
| DV-10 | zip `pyproject.toml` | `geometric` core dependency, one `mlip` extra, version 0.9.0 | `opt-geometric` extra, `mlip-mace` ⟂ `mlip-uma` (ADR-0010); bump in slice 07 | 07 | resolved (slice 07; not adopted) |
| DV-11 | plan PR #16 | names both modules under `orchestrator` | same | 01, 03 | resolved (slices 01, 03; adopted) |
| DV-12 | PD-011/PD-012 | zips put Tier 5 at v0.8.0 | plan puts it at v0.9.0 (Q-E1 A) | 02, 05, 06 | resolved (slices 02, 05, 06; this release) |
| DV-13 | TJ builder's O-Anti TS literal | 35 atoms | SI: 37 atoms (C14H18N2O3) (R14, SOURCES) | 02 | resolved (slice 02) |
| DV-14 | mission SPEC, slice 01 SPEC, PROPOSED ADR-0074 and ADR-0035 context, docstrings of `mapping/report.py` (`perceive_bonds`) and `mapping/graft.py` (`CONTACT_FACTOR`) | say the perceiver runs "covFactor 1.3" | `perceive_bonds` runs RDKit `DetermineConnectivity` with its defaults; with `useVdw=False` the cutoff is the covalent-radius sum + 0.45 A and a hydrogen takes one bond. `covFactor` is inert (probe, slice 01 proof). Behaviour is unchanged. The two docstrings are corrected in slice 01; the mission and slice SPEC text is resolve-owned and is not edited, and the ADR text gets a lore field note | 01 | resolved (slice 01) |

## DV-14 detail

Found by the v0.10.3 red team, confirmed by the architect, and measured in slice 01 with
`perceive_bonds` and RDKit's `DetermineConnectivity` (RDKit 2026.09.2). The measured connect distance
equals the sum of RDKit's covalent radii + 0.45 A to four decimals for every pair probed (C–C 1.970,
C–H 1.520, C–O 1.870, C–N 1.920, O–H 1.420, N–H 1.470, Pd–P 2.910, Pd–C 2.600, Cl–C 2.230 A), is
unchanged at `covFactor` 1.0 and 2.0, and differs from the sum × 1.3 for every pair (for Pd–P 3.198 A).
A hydrogen with two neighbours inside the cutoff is bonded to the nearer one only. Any tolerance or
threshold that rests on the perceiver (the M1 comparison, the topology audit) uses this rule.
