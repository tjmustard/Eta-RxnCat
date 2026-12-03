---
slice: OPR.0.10.0.4
candidate_sha: d1f03c85096a0db91100b029bb479593b591e96f
artifact_type: guard
verdict: CLEAR
money_evidence: Both numpy forks green on d1f03c8 (4611 and 4608 passed); Cu TS
  plans bind TJ's forming bonds H79-C81 and Cu78-C80; no heavy engine run
---

# Execute proof: OPR.0.10.0.4 metal species (GW-1), capped sigma, Cu plans and recipe, tier delta, ts_review

Builder record, not a QA verdict. `Start` is `bf6e359`; the code commit is `d1f03c8`. The task
ticks, notes, progress rows and ledger flags follow in the closing commit. No push, no tag.
`<home>` stands for the home directory, `<tmp>` for the seat's disk scratch. All engine behaviour
here is fake-engine or offline; no heavy engine job ran.

## 1. GW-1 (requirement 1)

`tests/unit/orchestrator/test_graph_species.py`, 11 tests:
`test_the_graph_key_does_not_depend_on_the_atom_order`, `test_a_smiles_binding_keeps_its_bytes`,
`test_the_identity_fields_are_checked`, `test_a_metal_under_smiles_is_refused`,
`test_etkdg_on_a_graph_species_is_refused`, `test_a_graph_species_needs_a_seed`,
`test_a_seed_of_another_graph_is_refused`, `test_seeds_take_the_first_seeds_atom_order`,
`test_the_metal_species_is_searched_by_openconf_and_recorded`,
`test_a_metal_graph_change_is_reported_and_never_gated`, `test_a_failed_search_stops_with_the_code`.

Fake-engine metal species record ([Cu](Cl) with pyridine, spring engine), from `<tmp>/s04-metal-sample.py`:

```
{"degeneracies": [1], "intact": true, "members": 1, "node": {"reason_code": null, "status": "computed"},
 "rmsd_heavy_atom_only": true, "sampler_used": "openconf", "topology_dispositions": ["kept"]}
```

## 2. Capped sigma (requirement 2)

- `tests/unit/thermo/test_sigma_provisional.py` (C32H66, 98 atoms):
  `test_the_sigma_functions_still_raise_at_the_cap`,
  `test_a_capped_sigma_is_one_and_provisional[smiles|bond-graph]`,
  `test_a_firm_sigma_leaves_the_dump_unchanged`.
- `tests/unit/orchestrator/test_sigma_propagation.py`: `test_every_free_energy_row_of_a_run_is_marked`,
  `test_a_firm_run_carries_no_mark_and_no_column`, `test_a_cycle_notes_each_provisional_node_it_uses`,
  `test_a_reaction_energy_from_a_capped_species_is_marked`.
- The field is `sigma_provisional_reason: "automorphism_cap"`, omitted when unset; CSV tables gain
  the column only when a row has it. `test_dump_stability` records re-dump byte-equal.

## 3. Tier 1 (requirement 3)

- The diene-class row (`test_e2e5_tier1`) is not edited. `t1.scis_supplement_reported` reports and
  never gates (`test_a_report_row_changes_its_value_and_never_gates[gfn2|uma-t1.scis_supplement_reported]`,
  plus real UFF checks of the supplement in `test_five_tier_harness.py`).
- `git diff bf6e359 --stat -- tests/e2e/data/e2e8 tests/e2e/data/e2e9 tests/e2e/test_e2e5_tier1.py
  tests/fixtures`: empty. The 16 v0.9.0 YAML `plan_sha256` pins pass unchanged. File sha256
  prefixes: t1.gfn2 72fba68c92bb6c35, t1.uma de764a8e9da33611, t2.gfn2.gas 7f47dea8664fbf12,
  t2.gfn2 0cbdf8eb106c729f, t2.uma.gas 09d2c649519084d8, t2.uma fb795acd373e1cc0,
  t3.gfn2 f2cee00f780ca658, t3.uma 199712646f610f03, t5.gfn2 ff73183904878eac,
  t5.uma 0c7db08478d78698.

## 4. Tier delta (requirement 4)

`test_tier_delta_sets_v090_beside_this_run[t1-gfn2|t3-uma]`,
`test_tier_delta_without_a_v090_fixture_has_null_on_that_side`. Excerpt of a `tier_delta.json`
from fake records (t3, uma):

```
{"changed_row_ids": ["t3.TS1a_n_dG_dagger_window", "t3.TS1b_n_dG_dagger_window"], "engine": "uma",
 "rows": [{"id": "t3.TS1a_n_dG_dagger_window",
           "v0.10.0": {"status": "pass", "value": 17.700000000011155},
           "v0.9.0": {"status": "pass", "value": 19.58211063182229}}, ...], "tier": "t3"}
```

(The numbers on the v0.10.0 side are the harness's fake values, not results.)

## 5. Cu plans, PM8, recipe, PM4a, PM5, DOIs (requirement 5)

- PM4a's record is in mission NOTES ("PM4a record (R14)").
- `cu_ts.{gfn2,uma}.plan.yaml`: one TS node, no reactant, forming bonds [79,81] and [78,80], core
  [78,79,80,81], `selectivity_atoms` empty, `topology_policy: report`, `openconf_max_out: 100`,
  UMA `device: cuda`. `plan_sha256` prefixes: gfn2 `d59a7ee62b1fdfd0`, uma `ff8fcae8fddb1cf7`.
  Bound frozen atoms: 0, 1, 78, 79, 80, 81, 85.
- `test_cu_plans.py`: `test_the_named_pairs_agree_with_the_committed_xyz` (xyz sha256
  `09a88294...a604`; 78-81 are Cu, H, C, C; both pairs within 3 A; H79-C81 not bonded, C80-C81
  bonded), `test_the_plan_holds_exactly_what_r14_names[gfn2|uma]`,
  `test_a_ts_only_plan_runs_end_to_end` (PM8: passes at this slice's tree with a fake engine; no
  product change was needed for it beyond this slice's own code).
- Recipe `tests/e2e/cu_minimum.py`, `test_cu_minimum.py`:
  `test_the_reactant_side_is_where_h79_c81_is_longer_whatever_the_modes_sign` (both mode signs),
  `test_the_recipe_writes_a_perceived_graph_species_plan`,
  `test_a_minimum_of_another_graph_stops_and_reports`,
  `test_a_ts_without_exactly_one_imaginary_mode_stops`,
  `test_the_command_reads_a_ts_runs_record_and_store`.
- Slice 05 commands: `eta-rxncat run cu_ts.<engine>.plan.yaml --store <s> --out <dir>`, then
  `python tests/e2e/cu_minimum.py --record <dir>/scheduler_run.json --store <s> --out <dir>`
  (exit 3 = stop and report), then `eta-rxncat run` on the written `cu_min.uma.plan.yaml`.
- SOURCES carries the provenance line and both DOIs; `https://doi.org/10.48550/arXiv.2505.08762`
  and `.../arXiv.2502.12147` each answered 302 to their arXiv abstract on 2026-12-03. The README
  References entries gained the same DOIs.

### PM5 (full table with all pools: mission NOTES "PM5 offline table")

- Tier 1-5: no pool exceeds v0.9.0's except `TS_proline_N`'s one added sample (v0.9.0 embedded
  nothing). `TS_proline_O` falls back to ETKDG. No tier plan needs an explicit `openconf_max_out`.
- Cu TS: `rapid` gives 0 samples, `transition_metal` 36. Cu minimum species: 11 members.
- Organic and Cu-minimum searches can cut, so openconf's second seeded search runs; the Cu TS
  plans (`openconf_max_out: 100` = pool) cannot.

| command | projected s | timeout s |
|---|---|---|
| t5 gfn2 O / N / dma_O / dma_N / N14 | 200 / 220 / 170 / 150 / 110 | 400 / 440 / 340 / 300 / 220 |
| t5 uma O / N / dma_O / dma_N / N14 | 330 / 1400 / 1980 / 290 / 460 | 660 / 2800 / 3960 / 580 / 920 |
| cu_ts gfn2 / uma (estimates) | 900 / 600 | 1800 / 1200 |
| Cu minimum + species, uma (estimate) | 600 | 1200 |
| t1 gfn2 / uma | 150 / 130 | 300 / 260 |
| t2 gfn2 / uma | 70 / 100 | 140 / 200 |
| t3 gfn2 / uma | 250 / 290 | 500 / 580 |
| t4 gfn2 / uma | 480 / 420 | 960 / 840 |

The lead confirms this table, and the Cu TS preset question, before slice 05.

## 6. ts_review (requirement 6)

`test_ts_review.py`: `test_every_gated_ts_gets_a_row_and_its_files`,
`test_a_missing_hessian_is_listed_never_skipped`,
`test_a_member_accepted_by_h_relabel_is_reviewed_in_the_templates_labels` (3 passed). One row from
fake records (pairs shortened to the first forming pair):

```
{"bundle_id": "plan|endo|xtb_subprocess|fake-1|none", "h_relabel": [], "identity_rule": "exact",
 "imaginary_frequency_cm1": -400.0000000000002, "level_id": "low", "member_index": 0,
 "mode_file": "TSn.TSn1.low.m0.mode.json", "n_imaginary": 1, "node_id": "TSn",
 "pairs": [{"role": "forming", "i": 1, "j": 2, "elements": ["C", "C"],
            "d_ts_angstrom": 2.3362249431294067, "d_plus_angstrom": 2.2362249431301127,
            "d_minus_angstrom": 2.436224943128759}],
 "status": "ok", "template_id": "TSn1", "tj_note": "", "tj_verdict": "",
 "ts_id": "TSn.TSn1.low.m0", "xyz": "TSn.TSn1.low.m0.xyz"}
```

## Full checks

Run on the tree later committed as the code commit; no source or test file changed after the final
suites started.

| check | command | result |
|---|---|---|
| lint | `uv run --no-sync ruff check .` | exit 0 |
| format | `uv run --no-sync ruff format --check --extend-exclude spec/archive,spec/process .` | exit 0 (1223 files) |
| types | `uv run --no-sync mypy` | exit 0 (106 source files) |
| spec lint | `python3 .agents/scripts/hyper_spec.py lint <slice dir>` | exit 0 |
| scrub (code files staged) | `uv run --no-sync python tools/publish_scrub.py` | exit 0, 0 violations |
| suite, extras (numpy 2.4.6) | host job `exec0100-04-extras2`, `.venv`, `--ram-mb 4096` | 4611 passed, 1 skipped, 248 deselected |
| suite, no extras (numpy 2.5.5) | host job `exec0100-04-noextras2`, scratch venv | 4608 passed, 4 skipped, 248 deselected |

Each host job ran its in-slot hostcheck first. The first pair of runs failed and was not counted:
`exec0100-04-extras` 3 failed / 4606 passed (the new YAML plans unpinned, a queue row id in NOTES
caught by the scrub test, two DOIs missing from README) and `exec0100-04-noextras` 1 failed / 4605
passed (the pin test; it started before the fix). All three were fixed before the final pair.

## Ledger and progress

- Commits inside `bf6e359..` before the code commit, none from this seat's slice: `7e90c2a` (slice
  03 audit close), `fd0e22c` (slice 08 audit close), `d723506` (slice 08 findings routed into slice
  05 step 0). Nothing was rebased.
- The `executing` progress event was recorded after edits had begun (first attempt failed on an
  empty `TMPDIR`; nothing was written).
- Ledger commands and results are in the closing commit and the hand-back.

## Deviations and judgment calls for the audit

1. New binder code `perceived_graph_needs_seed` (the SPEC names the requirement, not a code).
2. A non-metal `perceived_graph` species whose openconf search fails stops `openconf_failed`; there
   is no ETKDG fallback (ETKDG needs SMILES).
3. Reaction-energy and barrier element conservation stay SMILES-only, so a graph species cannot
   enter them. Reports show the graph key where they showed SMILES, not a formula.
4. `analyze_cycle` gained `sigma_provisional_nodes`; two existing tests were amended for it
   (`test_scheduler.py` keyword list, `test_frozen_atoms.py` stub thermo).
5. The sigma flag is node-level; the cycle CSV's reason is derived from the cycle notes.
6. The five-tier harness has no diene-class row of its own; the both-classes gate stays in
   `test_e2e5_tier1`, unchanged. The report row id is `t1.scis_supplement_reported`
   (`t1_scis_supplement` is the file name).
7. The harness rows still read records only; the s-cis supplement and `ts_review` read the store.
8. No TS template declares breaking bonds, so `ts_review` has no breaking pairs. A bundle export
   refusal is recorded as `bundle_error` on the row.
9. `ts_review`'s mode reader was factored into `labelled_mode`, shared with the Cu recipe.
10. The recipe got a command-line entry (the SPEC asks for code that slice 05 runs, not for a CLI).
11. The Cu plans keep the TS default preset (`rapid`), which yields no sample on the Cu TS.
12. `test_dump_stability.py`: the two new Cu plans are pinned in a separate
    `PLAN_SHA256_V0100` (they name `openconf_max_out`, which the v0.9.0 pins forbid). Slice 05's
    run-time `cu_min.uma.plan.yaml`, if committed under `tests/e2e/data`, must be pinned there too.
13. README References: the two existing arXiv entries gained their DOIs (required by
    `test_references`; README is outside `hacf_touches`).
14. The PM4a ruling line in NOTES names TJ and the date, not the queue row id (publish scrub).
15. PM5's Tier 5 basis is v0.9.0 slice 06's largest per-node job wall; the Cu walls are estimates.
16. The recipe lives at `tests/e2e/cu_minimum.py`, which `hacf_touches` does not list.
