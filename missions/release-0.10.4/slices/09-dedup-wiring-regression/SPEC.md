---
id: OPR.0.10.4.9
slice: 09-dedup-wiring-regression
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-07 against scaffold (hyper_scope slice create)"
created: "2026-12-07"
intent: "Once ADR-0098 is CANON, wire the pairing into all five dedup sites (sampler pre-dedup, TS ensemble, refine, species dedup, generate pool pre-dedup) on one named reference graph with count-first and the fail-safe guard, record each merge's basis, delete ADR-0096's fallback code with the pre-ruled slice 04 test moves, and inventory every committed dedup result offline with no re-run."
depends_on: [OPR.0.10.4.8, OPR.0.10.4.10, OPR.0.10.4.11]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_conformers
parent: null
hacf_touches: ["src/eta_rxncat/**", "tests/unit/**", "docs/prd/v0.10.4/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Every dedup site uses the pairing, ADR-0096's code is removed, and every shipped result is accounted for (starts only when ADR-0098 is CANON)

**Depends on:** [OPR.0.10.4.8, OPR.0.10.4.10, OPR.0.10.4.11].

**Start condition (lead ruling F5, 12-07 12:51Z):** **ADR-0098 (the new dedup ADR) is CANON**. That condition is **met**: TJ approved ADR-0098 as CANON at `b60ec0a` (12-08), with decision 8, the rotor rule. Slice 09 starts at slice 11's PASS, its last dependency. Slice 10 records D on audited evidence, and slice 11 adds the rotor rule to `pairing.py` and the re-measured page. The builder checks `lore_hypergraph.yml` before setting `executing`.

**Node:** `eta_rxncat_conformers` (others: selectivity, scheduler, species_runner, core, review). CPU only.

Settled by resolve on 12-07 after the red team.

## Intent

Replace automorphism-table dedup with slice 08's pairing at all **five** dedup sites, metal and non-metal alike:
- the TS sampler's start pre-dedup;
- TS ensemble dedup;
- refined ensembles;
- species and minima dedup;
- the species pool pre-dedup.

Also:
- record what decided each merge;
- delete ADR-0096's fallback code;
- inventory every committed result that ran a dedup, and say for each whether it moves, with values.

## Context the builder needs

Re-derived by resolve at `99a26f8`. Re-derive any `~` line that has moved.

### Sites

| # | Site | Today | Then |
|---|---|---|---|
| 1 | `conformers/ts_sampler.py` ~746-752 | `permutations_atoms_basis` on the search graph (forming dropped, ~663); `<` | pairing on the reference graph |
| 2 | `orchestrator/ts_ensemble.py` ~852-877, ~1173, ~1276 | table on `seed_bonds`, `rmsd()`, `table_fell_back` → `dedup_atoms`; `<`; face equality | pairing on the reference graph; face equality kept |
| 3 | `orchestrator/refine.py` ~795-799 | `permutations_and_atoms`; returns early below 2 results | pairing |
| 4 | `conformers/dedup.py` ~60-82 | `check_order`, `molecule_permutations`, `min_rmsds`; `<=`; called by `orchestrator/species.py` ~1003-1007 even for one state, and ~1111 (`_dedup_after_push`, returns early below 2) | pairing; count first |
| 5 | `conformers/generate.py` ~304-341, ~408-414 | `_pre_dedup` with `molecule_permutations` + `min_rmsds`; `<=`; both the SMILES/ETKDG and `generate_graph` callers | pairing; count first |

**Reference graph (ADR Decision 1).** For TS sites, `perceive_bonds(seed_final)` ∪ the forming pairs. Build it once per TS and pass it to the sampler and the ensemble. For species, the input structure's perceived graph.

**The CREST block is stored.** It is a store stage keyed by `build_stage_key` (`ts_ensemble.py` ~702-714). Confirm that the run record carries the block's key; add it if it is missing (slice 06's replay reads the block by key).

**Stays:**
- `conformers/degeneracy.py` and `thermo/symmetry.py`, with their automorphism tables and chunked `min_rmsds`. These move next version under their own ADR (TJ, Q-D3).
- `include_h_in_rmsd` (`conformers/options.py` ~97): still accepted. It is inert for dedup and recorded when false; it keeps its meaning in the degeneracy check.

**Removed (ADR-0096 superseded, after CANON):**
- `permutations_atoms_basis`'s `heavy_only_fallback` branch and the `heavy_fallback` parameter (`_rmsd.py` ~60-112);
- `table_fell_back`;
- every caller's reliance on them.

`DedupAtomsName` (`core/selectivity_models.py` ~144) keeps its old values, for old records, and gains `pairing`.

### Shipped results

**Released case plans.** All nine v0.10.3 case plans are seeds-only for minima and TSs, so with the count-first rule they **cannot move**:
- `cpa-aza-cope-falcone2021/plans/{gfn2,uma}.plan.yaml`;
- `nhc-michael-wang2020/plans/{gfn2,uma}.plan.yaml`;
- `ru-metathesis-martinez2022/plans/{gfn2,uma}.plan.yaml`.

Checked against the v0.10.3 tag (red team F17). NHC's `uma.gate.plan.yaml` is v0.10.4's own plan, not a released one.

**Plans that sampled or searched:**
- `tests/e2e/data/e2e9/t5.crest.uma.plan.yaml`;
- `tests/e2e/data/openconf_cu/{cu_ts.crest.uma,cu_min.uma}.plan.yaml`;
- these e2e8 plans with non-seeds-only options: `hf13_ts1b_x_graft.uma`, `t3_ts1a_n_dft`, `t4_endo_exo_unmapped.{gfn2,uma}`, `t4_mapped_selectivity_pruned.gfn2`;
- any other plan with `seeds_only_bool: false` or a default conformer search. Inventory them all.

## 1. The Confidence Mandate

**Score: 9/10.**
- All five sites are named, with their lines and operators.
- The graph rule is single and stated.
- The count-first rule protects the released one-state paths.

**Residual:** the inventory, which is this slice's own work and has a stated method.

## Mini-requirements

1. **Wiring.**
   - Each site:
     - checks the count first, and does nothing more below two structures;
     - builds the slice 08 `PairingGraph` once from the reference graph;
     - applies the guard (uncertain atoms become singleton parts, Q-RT1 B, each event recorded);
     - **builds the free-rotor set once (amended 12-08, TJ b′; ADR-0098 decision 8)** with slice 11's function, from the reference graph, the reference and every member, and the guard's uncertain set. It leaves those H out of the comparison, recording each refusal;
     - compares with `same_structure(pair_rmsd(...), threshold, D, <its current operator>)`.
   - The TS ensemble keeps ADR-0044's face equality.
   - **D is one named constant (amended 12-07, TJ Q-D6 A: "A: 0.781 Å (Rec)").** `pairing.py` gains `DISPLACEMENT_MAX_ANGSTROM = 0.781`, the D of ADR-0098 decision 3, and `DISPLACEMENT_SAME_END_ANGSTROM = 0.507`, the lower end under the rotor rule and the `in_gap` threshold. That end is CPA TS-1-major's: under the rule NHC's own end falls to 0.426 Å, and the end over all four blocks is CPA's 0.507 Å (amended 12-08, TJ b′; it was 0.536 Å, an NHC rotor H). Each constant comes with a docstring line that cites ADR-0098 and slice 11's page.
     - All five sites pass `DISPLACEMENT_MAX_ANGSTROM`; no site has its own literal.
     - `in_gap` is a merge whose displacement exceeds `DISPLACEMENT_SAME_END_ANGSTROM`. `displacement_margin` is `DISPLACEMENT_MAX_ANGSTROM` minus the displacement.
     - A test pins both values. Slice 10's tests switch to the constant.
2. **Records** (additive, omitted when absent; regenerate the run data schema if it carries them):
   - per ensemble, species or sampler run: `dedup_atoms: pairing`, D, B, B_H, the class count and largest class, the uncertain atoms, `include_h_in_rmsd` when false;
   - the free-rotor H left out (decision 8), and each refused candidate rotor with its reason (contact, with the atom and distance; or uncertain);
   - per merge: RMSD, largest displacement, moved atom, `displacement_margin` and `in_gap`, beside ADR-0044's ΔG and its flag;
   - per sampler run: the pre-dedup merges, and the CREST block key.
3. **Cache.**
   - Any stored stage whose content depends on dedup gains `dedup.rule: 2` in its key, with a test. The candidates are the ensemble aggregate, the sampler's kept starts, the species ensemble and the generate pool.
   - If none stores such content, the proof says so, with the lines.
4. **Removal.**
   - Delete ADR-0096's fallback code.
   - Slice 04's tests of it are pre-ruled to be rewritten to the pairing basis or removed:
     - `tests/unit/conformers/test_dedup_fallback.py`;
     - `tests/unit/orchestrator/test_dedup_fallback_record.py`;
     - `tests/unit/orchestrator/test_refine_dedup_atoms.py`.
   - The chunked `min_rmsds` and its test stay.
5. **Regression inventory** (`docs/prd/v0.10.4/dedup_regression.md`, committed). For every committed run record, fixture or candidate tree in `tests/fixtures/**` and the case and e2e data:
   - (a) Did any dedup run (a sampled TS, a species ensemble with more than one conformer, or a generate pool)?
   - (b) If yes, re-derive the dedup decisions offline with the pairing on the members the record holds (and on the pool or `pre_dedup_survivors` where stored). Report every merge that changes, with ΔG and the resulting node G.
   - (c) If the record does not hold what (b) needs, say so, and name the re-run it would take with its projected wall time.

   - (d) **The stored blocks through the wired path** (amended 12-08): slice 08's four stored blocks, run offline through the host line with the guard and the rotor rule, reproduce slice 11's page: **NHC 51**, CPA 17, Ru 24 and 13. Any difference is stop-and-report.

   **Nothing is re-run here.** The lead and TJ decide on any re-run.
6. **Tests:**
   - each of the five sites uses pairing (spy or behaviour);
   - an OH rotamer pair at a sampled TS site is kept apart;
   - a methyl rotamer pair (CH3 turned 60°) at a sampled TS site merges, and an agostic pair there stays apart (decision 8);
   - **a one-state metal species with a near-cutoff contact (int4atrans's seed) passes unchanged**;
   - a seeds-only ensemble builds nothing;
   - the sampler and the ensemble get the same graph;
   - the shipped seeds-only case plans run byte-identically, with the existing dump-stability and snapshot pins green and unchanged.

## Pin moves (pre-ruled)

- Only the three slice 04 test files in item 4 are pre-ruled.
- Every other moved test is listed in the proof with old value, new value and why. Expected: unit tests that dedup a metal graph, an over-cap graph, or a pool on toy data.
- A moved snapshot or dump pin is **stop-and-report**. That covers:
  - `test_dump_stability` COUNTS 74/27/82/24;
  - `CASE_DUMP_SHA256`;
  - every `PLAN_SHA256*`;
  - the `assert_json_close` snapshots;
  - the `eta-view.js` pins;
  - any species-path pin.

## 3. Implementation Plan (Task List)

- [x] Confirm the ADR is CANON. Index. Set progress to `executing`. Run the pins at the base.
- [x] Wire the five sites, plus the records and the cache keys. Do the removal. Write the tests.
- [x] Write the regression inventory.
- [x] Correct the `MAX_TREE_NODES` docstring in `pairing.py` (it says "52-55 nodes on the shipped blocks"; slice 08's audit, 12-07, found 17–109 nodes, and 34–242 for `MAX_ASSIGN_OPTIONS`) to the range measured on the stored blocks for both bounds, and give the measuring command in the proof. No bound value changes.
- [x] CHANGELOG `### Changed`: name every moved result, or say "none moved" with the inventory's path.
- [x] Scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** start before the ADR is CANON.
- **DO NOT** change:
  - the mirror/degeneracy check or thermo symmetry;
  - 0.125;
  - any site's comparison operator;
  - `max_research`, the window, or any gate.
- **DO NOT** re-run a shipped plan.
- **DO NOT** read `tests/candidate_outputs/` (read records by path from proofs and blob sha) or `spec/archive/`.
- **DO NOT** read any third-party code before its licence. Never read iRMSD, CREST, molalignlib/conformsd, FlashRMSD or Molcomp source. Never open Eta_Scripts/nMap.

## Proof contract

- [x] The licence log (or "no third-party code or data read").
- [x] The pins at the base; the pre-ruled moves; every other moved test with old value, new value and why.
- [ ] Mutations (auditor, in a worktree), each of which must fail its own test:
  - a site left on the automorphism table;
  - the guard before the count check (the one-state test);
  - the sampler and the ensemble given different graphs;
  - the displacement check dropped at a site (the OH test).
- [x] The regression inventory, with every result's verdict: cannot move / unchanged / moves by X / needs a re-run.
- [x] ruff, the format oracle, mypy, full pytest (through the line) and the scrub, each with its command and exit.

## Source material

- ADR-0098, which must be CANON before this slice starts.
- ADR-0044, ADR-0096 (CANON); ADR-0083, ADR-0092 (PROPOSED).
- Slice 08's proof (B, B_H and the `pairing.py` API); slice 10's proof (D = 0.781 Å, its two ends and the frame cases); slice 11's proof (the rotor function and its API, the ends and counts under the rule).
- The mission NOTES "Dedup redesign (12-07)".
- The five site files above.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.8, OPR.0.10.4.10 (D recorded on audited evidence) and OPR.0.10.4.11 (the rotor rule, ADR-0098 decision 8). Start condition: ADR-0098 is CANON (lead ruling F5, 12-07 12:51Z).
