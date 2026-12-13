---
id: OPR.0.10.6.1
slice: 01-face-breaking-partner
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-13 against scaffold (hyper_scope slice create)"
created: "2026-12-13"
intent: "The TS face check and the frozen atoms leave out a declared breaking partner when at least two other neighbours remain, so the correct GFN2 S_N2 saddle gets a face; no shipped plan's face, frozen atoms or key moves."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/run_plan.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/core/run_plan_models.py, "tests/unit/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0042, ADR-0095, ADR-0103, ADR-0107]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: a declared breaking partner is not a face reference

`depends_on`: none (first slice of v0.10.6). Node: `eta_rxncat_conformers`. The change also touches
`eta_rxncat_selectivity`, `eta_rxncat_scheduler`, `eta_rxncat_species_runner` and `eta_rxncat_core` (one docstring).
CPU only, with no engine.

## Intent

eta refuses a correct transition state when the leaving atom still sits inside the bond cutoff. This slice fixes
that. TJ committed it to v0.10.6 on 12-10.

**The defect.** `forming_bond_configuration` (`conformers/ts_sampler.py:193`) gives each forming bond a sign from the
volume of three vectors: an end's two lowest-index *others* and its forming partner. At the GFN2 S_N2 saddle
(`tests/data/bond_motion_sn2/gfn2/ts_forming_only.xyz`) both C–Cl are 2.211 Å, under the 2.23 Å cutoff. The leaving
Cl0 is perceived as bonded to C1 and becomes one of the two others. Cl0, C1 and Cl2 are in a line, so the volume is 0
and the TS ends as `seed:face_undetermined`.

| Saddle (forming C1–Cl2, breaking Cl0–C1) | C–Cl | Today | With the rule below |
|---|---|---|---|
| GFN2 | 2.211 Å | refused, volume 0 | (−1,) |
| UMA | 2.320 Å | (−1,) | (−1,) |

(Resolve re-ran both on the committed files at `18a65a4`.)

**The rule (ADR-0107, amends ADR-0042).** For an end `c`, take its others as today. Remove every atom joined to `c`
by a declared breaking bond. **If at least two remain, use those. Otherwise use today's list, unchanged.**
- The choice reads the bond graph and the declared pairs, never the geometry. A seed and its members are judged on the
  seed's graph, so they always use the same reference atoms.
- `frozen_atoms` follows the same rule, because it freezes the atoms the face reads.
- Pairs may come in either order (`(3, 0)` or `(0, 3)`). An out-of-range pair matches nothing here; the binder
  refuses it elsewhere, with the code it uses today.

**Where it goes.** `_others` (`ts_sampler.py:186`) holds the rule, and takes the breaking pairs. The public functions
take an optional `breaking_bonds`, empty by default, so a caller without any behaves exactly as today.

| Site | What it passes |
|---|---|
| `ts_sampler.py:699` and `:808`, in `search_ts_samples` | a new keyword `breaking_bonds` of `search_ts_samples` |
| `ts_ensemble.py:1003`, the call of `search_ts_samples` | the seed's breaking bonds (already in `breaking`, `:870`) |
| `ts_ensemble.py:904` (the seed) and `:1187` (each member) | the same |
| `refine.py:752` | `spec.breaking_bonds` |
| `run_plan.py:577`, the call of `frozen_atoms` | `binding.breaking_bonds` |
| `ts_fallback.py:292` and `:444` | nothing: a grafted template declares no breaking bonds |

**What must not change.** Only the two S_N2 plans and the CPA ensemble plan declare breaking bonds. CPA's breaking pair
(0, 1) shares no atom with its forming pair (5, 10). At the S_N2 plans' start geometry (C–Cl 2.3 Å) the leaving Cl is
not perceived as bonded. So every shipped plan keeps its faces, frozen atoms, `plan_sha256` and stage keys.

**Known limits (accepted; mission R-7 and R-8).**
- **A planar centre.** Two remaining neighbours are not always enough. If they lie in a plane with the centre and the
  forming partner, the volume is 0 and the face is refused, where today the breaking partner gives a sign. Close to
  that plane the sign is noise. A test states this outcome. Do not add a geometric fallback: near the limit it would
  give a seed and its member different references.
- **The orientation check** (`_orientation_volumes`, `ts_ensemble.py:518`) has the same defect and is not fixed here.

**Docstrings to correct while the files are open.**
- `core/run_plan_models.py:189` and `orchestrator/ts.py:71` say only the structure identity rule reads
  `breaking_bonds`. G-E (ADR-0103) reads it too, and after this slice so do the face and the frozen atoms.
  - Without G-E's opt-in, the P-RFO pick, the overlap and the validator still do not read it. Keep that true.
- `ts_fallback.py:81` calls ADR-0102 "PROPOSED". It is CANON.

## 1. The Confidence Mandate

**Score: 9/10.**

- Every site above was read at `18a65a4` by resolve.
- The fix was prototyped on the committed saddles and on all four shipped templates with breaking bonds. Faces and
  frozen atoms at the start geometry do not move.

Residual: the fake-engine run needs a fake that returns the stored GFN2 saddle and its Hessian. Both files are
committed, and the saddle passes G-E on them today (`test_bond_motion_wiring.py`, T7). How to wire the fake is the
builder's choice.

## Mini-requirements

1. **US-001, the rule:** a carbon with three H and both halogens perceived gives the same face as with the leaving
   halogen not perceived. Input: the GFN2 saddle. Output: (−1,).
2. **The floor:** with fewer than two others left, the breaking partner stays, and the face equals today's.
3. **The frozen atoms follow the face:** on the GFN2 saddle's graph, core [0, 1, 2], `frozen_atoms` gives
   [0, 1, 2, 3, 4], not [0, 1, 2, 3].
4. **The planar limit is stated:** the counter-example below is refused with the rule and reads (−1,) without it.
5. **The whole path:** a fake-engine run of the GFN2 plan's TS on the stored saddle returns one member with face
   [−1], not `seed:face_undetermined`.
6. **Nothing shipped moves:** every shipped plan keeps its `plan_sha256`, frozen atoms and stage keys. No byte pin
   moves.

## 3. Implementation Plan (Task List)

- [ ] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins and
  snapshot tests (SR-4).
- [ ] At Start, record for every shipped plan under `tests/e2e/data/` that binds: `plan_sha256`, each TS template's
  frozen atoms and every stage key. NHC's plans need supporting information that is not in the repository: list them as
  not bound, and note that none declares breaking bonds.
- [ ] Write `test_a_breaking_partner_inside_the_cutoff_is_no_face_reference` on the GFN2 saddle. See it fail.
- [ ] The rule in `_others`; `breaking_bonds` on `forming_bond_configuration` and `frozen_atoms`, with their
  docstrings.
- [ ] `breaking_bonds` on `search_ts_samples`, used at its two face calls.
- [ ] Pass it in `ts_ensemble.py` (three sites), `refine.py` and `run_plan.py`.
- [ ] `test_a_breaking_partner_stays_when_fewer_than_two_others_remain`, with the pair given in both orders.
- [ ] `test_a_planar_centre_is_refused_without_its_breaking_partner`, on this geometry (Å), forming (0, 4), breaking
  (0, 1), bonds (0,1), (0,2), (0,3): C0 (0, 0, 0); O1 (0, 0.3, 1.4); C2 (1.25, 0.7, 0); C3 (−1.25, 0.7, 0);
  C4 (0, −2.0, 0).
- [ ] The frozen-atom test, and `test_shipped_plans_keep_their_frozen_atoms_and_keys`.
- [ ] The fake-engine run of the GFN2 plan's TS (requirement 5), through `search_ts_samples` and the ensemble.
- [ ] One test that reaches `refine.py:752` and one that reaches `ts_ensemble.py:1187` with a breaking partner inside
  the cutoff.
- [ ] Two existing test doubles take exactly three arguments and will break: `judge` in
  `test_ts_ensemble.py::test_face_undetermined_is_excluded` and in
  `test_ts_fallback.py::test_an_undetermined_seed_face_falls_through`. Let them accept and forward the new argument.
  Change nothing else in them.
- [ ] The three docstrings.
- [ ] Record the Start table again and diff it (expect no difference).
- [ ] Mutations, one at a time: drop the argument at each of the seven passing sites (`ts_sampler.py` two,
  `ts_ensemble.py` three, `refine.py`, `run_plan.py`); drop the "at least two remain" floor; ignore the pair order.
  Each turns a named test red.
- [ ] Gates through the line (CPU suites, `--ram-mb 4096`). Commit named files. Run the updater once. Write the proof.
  Hand back to the lead.

## 4. The Negative Space (Constraints)

- **DO NOT** change `_orientation_volumes`, `perceive_bonds`, the reference graph of the dedup, G-E or
  `optimize/prfo.py`.
- **DO NOT** let the rule read coordinates, or fall back to the breaking partner because a volume is small.
- **DO NOT** add a plan field, a stage key, a closed code or a record field.
- **DO NOT** change any existing test beyond the two doubles named above. Another test that moves is a stop: report
  it.
- **DO NOT** edit a promoted fixture. `tests/fixtures/v0.10.5/` keeps the GFN2 refusal as the record of v0.10.5.
- **DO NOT** run an engine. The real GFN2 re-run is slice 04's.
- **DO NOT** edit the README, the CHANGELOG or `docs/tutorials/charged-sn2.md`. Slice 05 does.
- **DO NOT** edit or approve lore.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] The new face test red at Start and green at the end (command, exit).
- [ ] The Start and end tables of `plan_sha256`, frozen atoms and stage keys, byte-equal (command, output sha, exit),
  with the plans that could not bind named.
- [ ] The fake-engine run: one member, face [−1].
- [ ] The planar test and its stated outcome.
- [ ] Each mutation with the test that caught it.
- [ ] ruff check, the ruff format oracle, mypy, the full suite (through the line) and the scrub, each with its command
  and exit.

There is no novel output in this slice: nothing goes to `tests/candidate_outputs/`.

## Source material

- `src/eta_rxncat/conformers/ts_sampler.py` (`_others` :186, `forming_bond_configuration` :193, `frozen_atoms` :262,
  `search_ts_samples` :619, face calls :699 and :808).
- `src/eta_rxncat/orchestrator/ts_ensemble.py` (:518, :870, :904, :1003, :1187); `refine.py` (:678-685, :752);
  `run_plan.py` (`_bind_frozen`, :577); `ts_fallback.py` (:81, :292, :444); `ts.py` (:71).
- `src/eta_rxncat/core/run_plan_models.py` (:189).
- `tests/data/bond_motion_sn2/` (the two saddles, their Hessians and `SOURCES.md`).
- `tests/unit/conformers/test_ts_sampler.py`; `tests/unit/orchestrator/{test_frozen_atoms,test_bond_motion_wiring,
  test_terminal_face_ensemble,test_refine_kinds,test_stage_keys_v060}.py`.
- `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/plans/gfn2.plan.yaml`.
- The mission SPEC §5 and §7; ADR-0042, ADR-0095 and ADR-0103 (CANON); ADR-0107 (PROPOSED).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules". There is no heavy run; SR-2's line carries only the CPU suites.

## Status

- compiled

## Dependencies

- None. Slices 02, 03 and 04 depend on this slice.
