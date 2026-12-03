---
id: OPR.0.10.0.4
slice: 04-metal-species-cu-plans-tier-delta
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Make metal minima plannable as perceived_graph species searched by openconf, record capped sigma as provisional, write the Cu TS plans from PM4a's forming bonds and the offline-tested Cu minimum recipe, apply TJ's Tier 1 change and add the tier delta step and reported s-cis row."
depends_on: [OPR.0.10.0.2, OPR.0.10.0.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["src/eta_rxncat/**", "tests/unit/**", "tests/integration/**", tests/e2e/five_tier.py, tests/e2e/test_e2e9_five_tier.py, "tests/e2e/data/openconf_cu/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Metal species (GW-1), capped σ, the Cu TS plans and minimum recipe, and the tier delta step

## Intent

Make metal minima plannable as `identity: perceived_graph` species searched by openconf with
per-ligand bond orders, make σ at the automorphism cap a recorded provisional value, write the Cu TS
TS-only plans from PM4a's forming bonds and the deterministic Cu-minimum recipe (offline-tested),
and give the five-tier harness its `delta` step and the reported Tier 1 supplement row
(mission R11–R14b, R13, R16b's harness part; G4; US-3, US-5; TJ Q-O3 B, Q-O4 B, Q-R1 B, Q-T1b A; red
team M-3, M-9, M-d, L-a; lead ruling C-1).

Context the builder needs:
- **GW-1 (R11).** `SpeciesBinding.identity: Literal["smiles","perceived_graph"] = "smiles"`, omitted at
  default (`run_plan_models.py:144` precedent). Graph key `graph:<sha256-12>` from `perceive_bonds`
  (unchanged). Seed check by isomorphism (`seed_graph_mismatch`); σ from bonds; g = 1. Metal under
  `smiles` refused (`metal_requires_perceived_graph`); `perceived_graph` needs ≥ 1 seed; openconf
  searches from the first seed through `build_openconf_mol` (input seed kept); `sampler: etkdg` refused
  (`etkdg_needs_smiles`). Topology `report` only for metal species, flipped pairs listed (M-3). Metal
  dedup as slice 03 (T10). Sampler failure on a metal species: `openconf_failed:<code>` (T7).
- **Capped σ (R12).** σ at the cap = 1, `provisional` + reason; thermo proceeds; `provisional`
  propagates to every ΔG/ΔG‡/ΔΔG‡ row that uses it (L-a). Tested at ≥ 95 atoms.
- **Tier 1 (R13, TJ Q-T1b A).** Tier 1–5 plan files unchanged; they run openconf with slice 02's
  default `diene_v1` supplement. Tier 1's class row in `tests/e2e/five_tier.py` is **unchanged** (both
  diene classes gated). Add the reported row `t1_scis_supplement` (R16b): openconf s-cis / total for
  Tier 1's species with `diene_v1` and with `none`, default preset and window, `random_seed` 42 (a CPU
  step, no engine), plus the s-cis count among engine-optimised members; never gated; offline-proven to
  report a mutated value without failing.
- **Delta step (R13).** Per tier × engine, `tier_delta.json`: each assertion row's v0.9.0 value and
  outcome (from the promoted `tests/fixtures/v0.9.0/`) beside v0.10.0's, member counts by origin,
  `sampler_used` per node, TS ensemble sizes per template. Offline test on fake-engine records.
- **PM4a (heavy; the lead dispatches it once slice 01 lands; this slice consumes its record).** A UMA
  frequency on the as-given Cu TS, displacement ±0.05 Å (max-atom) along the normalised imaginary mode;
  forming bonds = pairs within 3.0 Å at the TS that are bonded (`perceive_bonds`) at exactly one
  displaced end. ≠ 1 imaginary mode, or 0 or > 2 such pairs: stop and report. If PM4a's record is not
  in the mission NOTES when the plans are written, ask the lead; never guess forming bonds.
- **Cu plans (R14, PM8).** `tests/e2e/data/openconf_cu/cu_ts.{gfn2,uma}.plan.yaml`: one TS node, TS-only
  (`reactant_node_ids: []`), the seed = the committed xyz; forming bonds from PM4a; `constrained_core` =
  Cu + the forming-bond atoms; `selectivity_atoms: []`; `topology_policy: report`; explicit
  `openconf_max_out` (PM5); UMA `engine_runtime: {device: cuda}` (M-e). **PM8:** a TS-only plan runs end
  to end on the fake engine; if it does not at this slice's base, fix it here and say so.
- **Cu minimum recipe (R14b, TJ Q-R1 B).** Code + offline fake-engine test, run for real in slice 05:
  the located TS's UMA imaginary mode; the reactant side = the displaced end at which the forming bonds
  are not bonded; displace 0.10 Å (max-atom) toward it; unconstrained `geometry_opt` on UMA;
  `frequency` with 0 imaginary modes; the optimised graph equals the reactant-side displaced graph, else
  stop and report. The result seeds an `identity: perceived_graph` species (its own graph) searched by
  openconf on UMA only, plan `tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml` written by the recipe at
  run time. SOURCES gains: "derived from openconf's Rowan example; no paper".
- **PM5 (offline).** openconf vs v0.9.0 ETKDG pool sizes for every Tier 1–5 species and TS template (CPU),
  and each heavy command's projected wall. Tier plans keep the preset's `openconf_max_out` (unchanged
  files) unless a job would not fit its slot; only then add an explicit value to that plan and list its
  `plan_sha256` change for TJ. The Cu plans carry an explicit value. Each heavy command's `timeout` = 2
  × its projected wall. Table in the proof and the mission NOTES; the lead confirms before slice 05.
- **Seat rules (mission §5 Slice rules SR-1…SR-7 are normative):** SR-1 scrub exit 0, placeholders,
  clean commit messages; SR-2 no heavy runs in this slice (PM4a is the lead's job), CPU suite via the
  host line, exit 75 = resubmit; SR-3 never read `spec/archive/` or `tests/candidate_outputs/` (v0.9.0's
  promoted fixtures are readable); SR-4 determinism and both numpy forks; SR-5 `uv run --no-sync`, index
  first, updater once, Write/Edit, named files, no push, the two footer lines, no co-author trailer;
  SR-6 verified citations, the Cu TS cites no paper; SR-7 clean room.

## 1. The Confidence Mandate

**Score: 9/10.** GW-1's contract comes from the v0.10.3 amendment with one stated change (≥ 1 seed,
openconf search); the recipe and forming-bond rule are deterministic. Residual: GW-1's size (~10 files on
the species path) and PM4a's outcome (a stop-and-report if the eSEN TS is not a UMA saddle).

## Mini-requirements

1. A metal complex binds as `perceived_graph` with a seed and is searched by openconf; a metal under
   `smiles` and `etkdg` on `perceived_graph` are refused.
2. σ at the cap is `provisional` and every dependent ΔG row carries it.
3. Tier 1's class row is unchanged (both classes); `t1_scis_supplement` reports and never gates; tier plans
   unchanged.
4. `tier_delta.json` is emitted per tier × engine from fake-engine records.
5. The Cu TS plans bind with PM4a's forming bonds; a TS-only plan runs on the fake engine; the Cu
   minimum recipe passes its offline test.

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`.
- [ ] GW-1 identity, graph key, seed check, refusals, openconf search, topology report.
- [ ] Capped σ + propagation.
- [ ] `t1_scis_supplement` row and its offline proof.
- [ ] Delta step + test.
- [ ] PM5 offline table; PM8; read PM4a's record; Cu plans; recipe + offline test; SOURCES line.
- [ ] Required checks; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `perceive_bonds` or bind charged species.
- **DO NOT** invent forming bonds, `selectivity_atoms` or reaction metadata for the Cu TS.
- **DO NOT** change any Tier 1–5 plan file or any Tier 2–5 assertion row.
- **DO NOT** run any engine heavy job (slices 05–06 and PM4a do).

## Proof contract

- [ ] GW-1 tests and a fake-engine metal species record (requirement 1).
- [ ] Capped-σ tests at ≥ 95 atoms (requirement 2).
- [ ] Tier 1 row unchanged, `t1_scis_supplement` offline proof, plan sha256s unchanged (requirement 3).
- [ ] A `tier_delta.json` from fake records (requirement 4).
- [ ] PM4a's record cited, the Cu plans binding, PM8, the recipe test, PM5's table (requirement 5).

## Source material

- Mission §5 R11–R14b, R16b, T7, T9, T10, PM4a, PM5, PM8, PM10; v0.10.3 amendment 1 §3 (GW-1);
  `tests/e2e/five_tier.py`, `tests/unit/test_five_tier_harness.py`, `tests/e2e/data/openconf_cu/`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.2 (minima default, `sampler_used`), OPR.0.10.0.3 (frozen atoms, TS default, metal
  dedup). PM4a (lead-dispatched heavy job) before the Cu plans are written.
