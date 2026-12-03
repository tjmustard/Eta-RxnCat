---
id: OPR.0.10.0.4
slice: 04-metal-species-cu-plans-tier-delta
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Make metal minima plannable as perceived_graph species searched by openconf, record capped sigma as provisional, write the Cu TS plans from PM4a's forming bonds and the offline-tested Cu minimum recipe, apply TJ's Tier 1 change and add the tier delta step and reported s-cis row."
depends_on: [OPR.0.10.0.2, OPR.0.10.0.3, OPR.0.10.0.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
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
- **PM4a (closed; replanned by mission T15, TJ Q-P4 A).** The lead's UMA job ran: 1 imaginary mode at
  −783.57 cm⁻¹ (the hydride H79 → C81). The old ±0.05 Å rule found 0 forming pairs, so it stopped and
  reported, and TJ ruled. Copy the record (`<home>/.cache/eta-rxncat-tmp/pm4a/PM4a-record.md`, with
  `PM4a-result.json` and `pm4a-modecheck.json` beside it) into the mission NOTES.md as this slice's
  evidence, with home paths as `<home>`. The old "ask the lead; never guess forming bonds" gate is
  satisfied by TJ's ruling.
- **Cu plans (R14, PM8).** `tests/e2e/data/openconf_cu/cu_ts.{gfn2,uma}.plan.yaml`: one TS node, TS-only
  (`reactant_node_ids: []`), the seed = the committed xyz. **Forming bonds = H79–C81 and Cu78–C80**
  (0-based, TJ Q-P4 A, named from the chemistry: (P,P)Cu–H adds across the terminal alkene
  C80H2=C81). `constrained_core` = Cu78, H79, C80, C81. `selectivity_atoms: []`: under TJ's Q-O5,
  ligand atoms that a source names as controlling facial selectivity would be frozen too, but no source
  names any for this openconf reproducibility example, so the list is empty by that rule and not by
  omission. `topology_policy: report`; explicit `openconf_max_out` (PM5); UMA `engine_runtime: {device:
  cuda}` (M-e). **Offline check (a test):** against the committed xyz (sha256 `09a88294…a604`), atoms
  78–81 are Cu, H, C, C; both named pairs are within 3.0 Å; H79–C81 is not perceived as bonded and
  C80–C81 is. The plans' forming bonds equal exactly the named pairs. The mode evidence (largest
  mover H79, moving along H79→C81, cos 0.984) is cited from NOTES and not recomputed. **PM8:** a TS-only
  plan runs end to end on the fake engine; if it does not at this slice's base, fix it here and say so.
- **Cu minimum recipe (R14b, TJ Q-R1 B; reactant side per T15).** Code + offline fake-engine test, run
  for real in slice 05: the located TS's UMA imaginary mode; the reactant side = the displaced end at
  which H79–C81 is longer (H stays on Cu: PM4a's "minus" end), defined by that bond and not by the
  old two-end rule; the offline test checks the choice both ways (a mode sign flip picks the other
  end); displace 0.10 Å (max-atom) toward it; unconstrained `geometry_opt` on UMA;
  `frequency` with 0 imaginary modes; the optimised graph equals the reactant-side displaced graph, else
  stop and report. The result seeds an `identity: perceived_graph` species (its own graph) searched by
  openconf on UMA only, plan `tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml` written by the recipe at
  run time. SOURCES gains: "derived from openconf's Rowan example; no paper".
- **SOURCES DOIs (slice 01 audit F1).** In `tests/e2e/data/openconf_cu/SOURCES.md`, add the DOIs of the
  two cited preprints: arXiv 2505.08762 → `10.48550/arXiv.2505.08762` and arXiv 2502.12147 →
  `10.48550/arXiv.2502.12147` (verified by the slice 01 auditor; re-check on doi.org before commit, SR-6).
- **TS review step (mission R13b, T16, TJ Q-C8 A).** Add `ts_review` to `tests/e2e/five_tier.py`. It is
  callable on any run's record and store (so the Cu plans too), CPU only, with no engine. Per gated TS (each
  ensemble member that passed the TS gates, under the bundle's id) it reads the stored frequency
  payload via the record's `frequency_key`, runs `normal_modes`, displaces ±0.05 Å (max-atom) along the
  normalised imaginary mode, and writes `ts_review.json` plus `<ts_id>.xyz` and `<ts_id>.mode.json`
  (geometry, every frequency, the imaginary mode's vector) into the run's output directory. Each row
  holds: the id; the imaginary frequency in cm⁻¹ and the count below −20 cm⁻¹; the pairs (i, j, 0-based,
  elements, d at the TS, d₊, d₋) for the template's forming bonds, its breaking bonds if any, and the
  3 other pairs within 3.0 Å with the largest |d₊ − d₋|; the xyz and mode paths relative to the run
  directory; the identity rule that accepted the TS (`identity_rule`: `exact` or `h_relabel`, plus
  the moved `(label, found index)` pairs, read from the member's record as slice 08 writes it; mission
  R22, T20, TJ Q-C10 B); and empty `tj_verdict` / `tj_note`. A TS without a stored Hessian gets
  `mode_unavailable`, never skipped. Offline test on fake-engine records with a fake Hessian of one
  known negative mode: the frequency, the pair distances and the files match, a missing payload gives
  `mode_unavailable`, and a member accepted by `h_relabel` shows that rule and its pairs.
- **Metal build (slice 03, mission R10c/T18).** GW-1 species are built by `build_openconf_mol` after
  slice 03 made closed-shell donor bonds dative; nothing to change here. If a GW-1 test shows a radical
  on a donor atom, report it to the lead.
- **PM5 (offline).** openconf vs v0.9.0 ETKDG pool sizes for every Tier 1–5 species and TS template (CPU),
  and each heavy command's projected wall. **Each projected wall counts openconf's second seeded search**
  (`generated_before_truncation`, run whenever a cut is possible, up to 2× openconf's wall; mission T19,
  slice 01 audit F3), and the table says per command whether a cut is possible. Tier plans keep the
  preset's `openconf_max_out` (unchanged files) unless a job would not fit its slot; only then add an
  explicit value to that plan and list its `plan_sha256` change for TJ. The Cu plans carry an explicit
  value. Each heavy command's `timeout` = 2 × its projected wall. Table in the proof and the mission
  NOTES; the lead confirms before slice 05.
- **Seat rules (mission §5 Slice rules SR-1…SR-7 are normative):** SR-1 scrub exit 0, placeholders,
  clean commit messages; SR-2 no heavy runs in this slice (PM4a is the lead's job), CPU suite via the
  host line, exit 75 = resubmit; SR-3 never read `spec/archive/` or `tests/candidate_outputs/` (v0.9.0's
  promoted fixtures are readable); SR-4 determinism and both numpy forks; SR-5 `uv run --no-sync`, index
  first, updater once, Write/Edit, named files, no push, the two footer lines, no co-author trailer;
  SR-6 verified citations, the Cu TS cites no paper; SR-7 clean room.

## 1. The Confidence Mandate

**Score: 9/10.** GW-1's contract comes from the v0.10.3 amendment with one stated change (≥ 1 seed,
openconf search); the recipe is deterministic, and the Cu TS forming bonds are TJ's named pairs
(Q-P4 A), checked offline against the committed xyz. PM4a is closed: it found a UMA saddle with one
imaginary mode. The TS review step reuses `normal_modes` on stored payloads. Residual: GW-1's size (~10
files on the species path).

## Mini-requirements

1. A metal complex binds as `perceived_graph` with a seed and is searched by openconf; a metal under
   `smiles` and `etkdg` on `perceived_graph` are refused.
2. σ at the cap is `provisional` and every dependent ΔG row carries it.
3. Tier 1's class row is unchanged (both classes); `t1_scis_supplement` reports and never gates; tier plans
   unchanged.
4. `tier_delta.json` is emitted per tier × engine from fake-engine records.
5. The Cu TS plans bind with TJ's named forming bonds (H79–C81, Cu78–C80; core Cu78/H79/C80/C81) and
   pass the offline xyz check; a TS-only plan runs on the fake engine; the Cu minimum recipe (reactant
   side by H79–C81) passes its offline test; PM4a's record is in NOTES; SOURCES carries both DOIs.
6. The `ts_review` step writes its table and per-TS xyz/mode files from fake-engine records, and lists
   `mode_unavailable` rather than skipping.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index`.
- [x] GW-1 identity, graph key, seed check, refusals, openconf search, topology report.
- [x] Capped σ + propagation.
- [x] `t1_scis_supplement` row and its offline proof.
- [x] Delta step + test.
- [x] `ts_review` step + offline test.
- [x] PM5 offline table (with the second search); PM8; copy PM4a's record into NOTES; Cu plans with the
      named pairs + offline xyz check; recipe + offline test; SOURCES line and the two DOIs.
- [x] Required checks; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `perceive_bonds` or bind charged species.
- **DO NOT** invent forming bonds, `selectivity_atoms` or reaction metadata for the Cu TS: use exactly
  TJ's named pairs (mission T15).
- **DO NOT** change any Tier 1–5 plan file or any Tier 2–5 assertion row.
- **DO NOT** run any engine heavy job (slices 05–06 and PM4a do).

## Proof contract

- [x] GW-1 tests and a fake-engine metal species record (requirement 1).
- [x] Capped-σ tests at ≥ 95 atoms (requirement 2).
- [x] Tier 1 row unchanged, `t1_scis_supplement` offline proof, plan sha256s unchanged (requirement 3).
- [x] A `tier_delta.json` from fake records (requirement 4).
- [x] PM4a's record in NOTES, the Cu plans binding with the named pairs and the xyz check, PM8, the
      recipe test (both mode signs), PM5's table with the second search, the SOURCES DOIs (requirement 5).
- [x] The `ts_review` test output and a sample `ts_review.json` row from fake records (requirement 6).

## Source material

- Mission §5 R11–R14b (R13b), R16b, T7, T9, T10, T15, T16, T18, T19, PM4a, PM5, PM8, PM10; TJ Q-P4,
  Q-C8; slice 01's QA proof (findings F1, F3, F4); v0.10.3 amendment 1 §3 (GW-1);
  `tests/e2e/five_tier.py`, `tests/unit/test_five_tier_harness.py`, `tests/e2e/data/openconf_cu/`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.2 (minima default, `sampler_used`), OPR.0.10.0.3 (frozen atoms, TS default, metal
  dedup, and the R10c dative donor bonds), OPR.0.10.0.8 (replan 2: the H-relabel identity rule and
  the `identity_rule` record the `ts_review` row reads; slice 08 builds before this one). PM4a is closed (TJ Q-P4 A); its record is copied into NOTES
  here.
