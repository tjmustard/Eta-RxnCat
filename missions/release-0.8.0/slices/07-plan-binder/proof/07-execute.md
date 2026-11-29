---
slice: OPR.0.8.0.7
candidate_sha: 0fd8789db54eee5550e95427d26d5a5856dabafb
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: Tier 4 parity (both YAMLs, gfn2 and uma)
  equal except R58 reference/reference_map; test_plans 8 passed; pytest 3279,
  ruff, format oracle, mypy exit 0"
---

# Execute proof: OPR.0.8.0.07 plan binder

Builder record, not a QA verdict. Start `5b2764e`; code commits `6d6c452` (tasks 1-3) and
`0fd8789` (converter and parity, after replan 6). The sections up to "Resume" are the first
round's record, written while requirement 4 was blocked; "Resume" supersedes them on
requirement 4 and the updater.

## Requirement 1: refusals, one per code through its entry point

All in `tests/unit/orchestrator/test_run_plan.py`.

- `load_run_plan`: `test_load_run_plan_refuses[unbound_node|unknown_level|ts_binding_missing_rank1|`
  `cycle_not_alternating|cycle_unknown_node]`.
- Agreement: `test_model_refuses_the_same_mapping[<the same five>]`.
- `bind_plan`: `test_bind_plan_duplicate_level`, `_duplicate_cycle`, `_duplicate_binding[ts|species]`,
  `_binding_atom_order_mismatch[...]` and `_atom_order_of_the_right_molecule`,
  `_charged_run_not_supported`, `_composition_mismatch[...]`, `_reactant_priority_after_ts`.
- `test_codes_are_the_closed_set`; `test_bind_valid_plan_constructs_no_engine_and_opens_no_store`.
  No test uses `model_construct`.

## Requirement 2

`test_load_run_plan_embeds_graph_and_seeds[.yaml|.json]`: the dump holds none of `graph_path`,
`seed_xyz`, the input folder, the seed file name or the tmp path.

## Requirement 3

`tests/unit/orchestrator/test_run_plan_candidate.py` (v0.7.0 ethyl candidate).

## Requirement 4: NOT met. Offline probe (not committed)

`~/.cache/eta-rxncat-tmp/exec-080-07-parity-probe.py`, exit 0, fake engine identities, a prototype
converter, `t4_endo_exo_unmapped.yaml`:

| engine | item | spec fields | first-stage keys |
|---|---|---|---|
| xtb, uma | cyclopentadiene, cyclopropene | all equal | equal |
| xtb, uma | TS1a_n, TS1a_x | differ: `reference`, `reference_map`; core and reactant_key equal | `constrained_preopt`, `ts_opt` equal |

xtb keys: TS1a_n preopt `e24cdeab9e0e`, ts_opt `730606ad72d7`; TS1a_x `474f07f68842`,
`af8b85a9a95c`. uma: `dfcc59a08f26`, `9d9977ea5a0d`; `8ca6b738a707`, `5865b2c3d2be`.
Conformer keys: cyclopentadiene `a3292771b7d1` / `907126a62a7b`; cyclopropene `7ea476b3e85f` /
`e08b406987a6` (xtb / uma). Mapped fixture: not converted (see the handoff).

## Requirement 5 (on the committed code, before the ledger update)

`uv run ruff check .` 0; format oracle 0 (979 files); `uv run mypy` 0; `uv run pytest -q` 0:
3271 passed, 203 deselected (`ETA_RXNCAT_XTB` set).

## Ledger

`eta_rxncat_scheduler` description 467 -> 659 characters (rewritten for slice 07).
Updater ran once from `5b2764e`.

## Resume (replan 6, R58): requirement 4 met; slice built

Builder record, not a QA verdict. Code commit `0fd8789` (tests/e2e/plans.py, test_plans.py,
SPEC task boxes). Offline; no engine evaluated (fake engine identities, as
`test_stage_keys_v060.py`). The harness side is captured from `run_pair`/`run_mapped_pair`
themselves, with their runners replaced by recorders.

Compared per case: every `SpeciesSpec` field; every `TSSpec` field except
`reference`/`reference_map` (R58 exception: bound side asserted `None`, harness side asserted set);
`core_indices`, `reactant_key`, `expected_face` (None), `orientation_centers` (empty), ensemble
options, engine stage and runtime; the mapped pruning rule and the harness nodes' kind, priority
and pathway; first-stage keys byte for byte (conformer search plus opt of every pool survivor;
constrained_preopt and ts_opt of the start). Member gates are not compared (R58).

Supplied inputs (marked in the table): TS1b_n start from
`tests/fixtures/v0.4.0/m1_relaxed.{xtb|uma}.json` via `start_from_fixture`; TS1b_x start is the
**pure graft** (`exo_graft(...)[0].product`, unrelaxed, active set added), compared against the
harness keys for that same start, never a real run; P1b_x `ConformerOptions(n_embed=10,
seed=42)` (`tests/e2e/t4.py:649`).

Command: `uv run pytest tests/e2e/test_plans.py -q -s` exit 0, 8 passed. Rows (gfn2 and uma):


| engine | item | spec fields | key(s) | key(s) |
|---|---|---|---|---|
| gfn2 | cyclopentadiene | spec fields equal | conformer a3292771b7d19946edcb78b0891e093fd2126dd80bae6bb3d54357989357c8ce | opt 3: b5bb2eb4db91f527ec4e08ac9f78c5441cd0790d6a41d597deff8b986560e8e9 5b4b40b36ccb8dd3d1b3575539693197073deddad27191b2c9ff4a5e2ab945cf 8a8056f358733be6eb324924fe32b715af81188e97f71b99f92bc106188e2947 |
| gfn2 | cyclopropene | spec fields equal | conformer 7ea476b3e85fdad4d786c54ae849f332d6cefaad4c72f667fac85afaea7f7cc8 | opt 1: f282da3e64bf50911e3257e68d81e7d20efd5eba73890f8110f52478cce76805 |
| gfn2 | TS1a_n (endo; YAML start_xyz) | spec fields equal except reference/reference_map (bound None) | constrained_preopt e24cdeab9e0eee07e68fd2396d2f0a33808eb5d6131adddd26df9a7212c9b20a | ts_opt 730606ad72d7b9b728b18905ade8e3230652fa439d0883d22ecba65b2092f75f |
| gfn2 | TS1a_x (exo; YAML start_xyz) | spec fields equal except reference/reference_map (bound None) | constrained_preopt 474f07f6884270c5c4b9091e1b523117a2c82fe6b7404047013eed487e3ca1c1 | ts_opt af8b85a9a95cf942a8a39573b5c33ea275b571463f7d680345a34f6e18093e57 |
| uma | cyclopentadiene | spec fields equal | conformer 907126a62a7b880cb3bf41df78d47a69046ed01f42ff055bb546b6737bf6364a | opt 3: 2c0e3f50cd0ed824cb93bf407606d63976043ad71f50d491ed3d6af3106ae915 77a536f383866cc601a755b755030fbb7cb6e7296ffcd12adf8f2279cfe1c770 fe3a5c7d4bcd889bef441a29ccdc2af9c90501b44ae0fffb73f119b66003eda5 |
| uma | cyclopropene | spec fields equal | conformer e08b406987a62b20ac90a745e09538fce5a834e845365125a8c443c4a0f4d664 | opt 1: 3f3de5d391c3ff3fda5b241d362d69fdca114abd088f67e449a50fa7e875504d |
| uma | TS1a_n (endo; YAML start_xyz) | spec fields equal except reference/reference_map (bound None) | constrained_preopt dfcc59a08f265159487bdb1a0e7c700077971dc25e79c0e88e8bf5b2f9af3274 | ts_opt 9d9977ea5a0df8f5970d517c6f915e6292f981adc0e270aab1cc09036627460b |
| uma | TS1a_x (exo; YAML start_xyz) | spec fields equal except reference/reference_map (bound None) | constrained_preopt 8ca6b738a707d604eb4d06049cbfb9ca5fa732b73a003878b56cd0cb7afbdff9 | ts_opt 5865b2c3d2beea626a803f0d8d5769d3a7bac511191f288e77d11075a08cd267 |
| gfn2 | cyclopentadiene | spec fields equal | conformer a3292771b7d19946edcb78b0891e093fd2126dd80bae6bb3d54357989357c8ce | opt 3: b5bb2eb4db91f527ec4e08ac9f78c5441cd0790d6a41d597deff8b986560e8e9 5b4b40b36ccb8dd3d1b3575539693197073deddad27191b2c9ff4a5e2ab945cf 8a8056f358733be6eb324924fe32b715af81188e97f71b99f92bc106188e2947 |
| gfn2 | cyclobutene | spec fields equal | conformer c403ad838cbad55fde2878eaf8f2b1e4f139870d7d819b9fa066b5d852adb619 | opt 3: d6147acc6336378bcb5ce01295c1d1cbb89d397c95836a62fa2bb029d10a142a dbab8594bc6aac779deb92b968d7f25e7eb22a724c1c3366965994777aec2939 4afc991fe0300011b63841106085ede08afd5f9bbe6b964878b676c688a2009c |
| gfn2 | P1b_x | spec fields equal | conformer 976b7f6d2b8fdc2c281cc09258f0717c7fb1d76c8ffbfac779a995ae1bf33a25 | opt 5: 790b72cea7a980e2716f802061f61f2685b0585384a8151b3e66761eec6a0fef a1997262343df65ce74c8a834e169e14c9f5fe0bedeeb028e7fd487a0c39e763 387b54463a0477646e2cf169f3d6d393bc00f527d663f57782e8eaf968c4f647 54392b2a4d9c64b22a6ae3e677ee4e960d381ac99b5516c8b30e6c8e2c8e64b6 750745e79f491c8dc49c71b301ca43961136c2fd9eb4439339916e4703ede45a |
| gfn2 | TS1b_n (endo; supplied start: start_from_fixture, xtb) | spec fields equal except reference/reference_map (bound None) | constrained_preopt 87594280fc833059c73468d8beab0d536057b95863e266ac749dc146ebc24764 | ts_opt e4af70676da55b82aff4d43d5b24dccc6ad31cc5a0007897a8c14fc67ff08153 |
| gfn2 | TS1b_x (exo; SUPPLIED PURE GRAFT (unrelaxed), not a real run's start) | spec fields equal except reference/reference_map (bound None) | constrained_preopt 24f8333195faa2dc66e6529615432fd23b581a32155d4516048e0459099eda39 | ts_opt ea2b143e4832022b01a361d7b1ca12ebc32e3de4a36ab24f2871c328f7c7ea66 |
| gfn2 | P1b_x | SUPPLIED ConformerOptions(n_embed=10, seed=42) |
| uma | cyclopentadiene | spec fields equal | conformer 907126a62a7b880cb3bf41df78d47a69046ed01f42ff055bb546b6737bf6364a | opt 3: 2c0e3f50cd0ed824cb93bf407606d63976043ad71f50d491ed3d6af3106ae915 77a536f383866cc601a755b755030fbb7cb6e7296ffcd12adf8f2279cfe1c770 fe3a5c7d4bcd889bef441a29ccdc2af9c90501b44ae0fffb73f119b66003eda5 |
| uma | cyclobutene | spec fields equal | conformer ce17a70d38b887c2085bb05b2d8d9aa6e58629ea922545947d78316626c5d0ec | opt 3: 9698230956968641342a1ab903aa62cdb9684207f7ede4fb5670348b8d4224c1 b4b60e715774c9842fa3ca3e9b529193f4fe53d3012f071246c64a1e28e52193 ba0d7cfd3c2d5afe70d3bcf9f0c751a7621068239ebf9c5b4dd2258795c89f48 |
| uma | P1b_x | spec fields equal | conformer bf6f035c196128032a64d323ae2ed3696cf593cdfc93845c434e694ed7dbd038 | opt 5: 9f29016794a88b6665c944bd662bdfe914360e1494ce310f193f6b4b8b43d36a 1bb92ec31fa535da3aae187682958319223525a9e617b96ed17a2d2898e2f0e2 609ee92f9a5614456b35bc5b653d02f7e3f48a11ee39c1e893528d716bb9c0c5 5f668cd8bedc5186d9bb256b45cf758f080eb39925275339ce5564264b1693c0 6c3bc3e4ad22fe47f9c9ff0381d9e9efda56ddece1047dbe470d2bc5b410e42f |
| uma | TS1b_n (endo; supplied start: start_from_fixture, uma) | spec fields equal except reference/reference_map (bound None) | constrained_preopt b6b881cf6c69589e39e0cceec488bbb21def32d9df732fb28319a96a4a638e3c | ts_opt a8d93f2375842c1a18fde95f9ab9f77f48b4438c810046cd4677536a6faa98bf |
| uma | TS1b_x (exo; SUPPLIED PURE GRAFT (unrelaxed), not a real run's start) | spec fields equal except reference/reference_map (bound None) | constrained_preopt 220e5ca41d49417d5a7c2b28ff75d714e0d23a48b4b575be62179c86e9ab2690 | ts_opt e5aa64e3c462c975b03c113dca9e270a9a566d520737293009765b3a31cd5ddb |
| uma | P1b_x | SUPPLIED ConformerOptions(n_embed=10, seed=42) |

## Updater, second run (disclosed, replan 6)

`python3 .agents/scripts/hypergraph_updater.py --from-diff 5b2764e --apply --slice OPR.0.8.0.7
--json`: exit 0, run once after `0fd8789` without `git restore` (the first run, in `b964b1e`, is
history). Nodes dirty: cli, core, hw_probe, scaffold, scheduler, species_runner, store (same 7 as
the first run); `lore_stale_candidates: []`; stderr "no change" to statuses already set.
`unmapped`: the two .bak files, mission NOTES/SPEC/PROGRESS and slice files (07, 08, 13, 14),
spec/archive, spec/process. `hyper_codegraph.py index` exit 0 (`index: ok`) before it.

Ledger: `ensure-node --id eta_rxncat_scheduler --description-file` exit 0 (659 -> 770 chars,
files unchanged). Not run with `--from-spec`: it would add tests/e2e/plans.py to the scheduler
node, and the SPEC gives `tests/e2e/**` to species_runner (1692 chars, left unchanged).

## Required checks (on `0fd8789`'s content)

`uv run ruff check .` 0; format oracle 0 (982 files); `uv run mypy` 0;
`uv run pytest -q` 0: 3279 passed, 203 deselected, 229 s (`ETA_RXNCAT_XTB` set).

## Deviations in this round

- `progress --event executing` was recorded after the two new files were first written, not
  before; its detail says so.
- `conformer_options`: a caller entry overrides the YAML's, which overrides eta's default.
- `starts` is used only for a pathway without `start_xyz`; unused entries are ignored.
- `harness_to_plan` reads the YAML and XYZ files itself (not through `fixtures.py`); the level
  definitions come from `e2e_env.engine_for` (`gfn2` maps to its `xtb`).
- No citation added (no paper number used).

## Requirement 2: dump

```text
input keys: graph_path='inputs/graph.yaml', seed_xyz=['inputs/seed.xyz']
species[0] = {"node_id":"R","template_id":"a","component_index":0,"smiles":"[H][H]","seed_geometries":[{"symbols":["H","H"],"coordinates":[[0.0,0.0,0.0],[0.8,0.0,0.0]],"charge":0,"spin_multiplicity":1,"active_atom_indices":[],"metadata":{}}],"conformer_options":{}}
dump length 3710; path strings found in dump: []
```
