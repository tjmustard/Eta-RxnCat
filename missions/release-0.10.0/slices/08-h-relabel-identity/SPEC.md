---
id: OPR.0.10.0.8
slice: 08-h-relabel-identity
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Accept TS samples and topology-audit structures whose only difference from the reference is relabelled hydrogens (same heavy-atom bonds, same H count per heavy atom), relabel their coordinates before face, orientation and dedup, and record the identity rule that accepted each one."
depends_on: [OPR.0.10.0.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: ["src/eta_rxncat/orchestrator/**", "src/eta_rxncat/core/**", "src/eta_rxncat/review/**", "src/eta_rxncat/conformers/**", "tests/unit/**", "tests/integration/**", "tests/data/ts_h_relabel/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Structure identity allows H relabelling (TJ Q-C10 B)

## Intent

Stop rejecting TS samples whose only difference from the reference graph is that hydrogens swapped
labels. A sample has the same chemistry as its reference when two things hold. Its heavy-atom bonds
match the reference's by index (forming pairs ignored), and each heavy atom has the same number of
bonded H. H labels may permute. Apply that one rule at every TS identity comparison and in the
topology audit (amending ADR-0074). Relabel an accepted sample's coordinates to the reference's H
labels before the face, orientation and dedup steps, and record which rule accepted each sample.
(Mission R22, T20, PM11; TJ Q-C10 B; architect diagnosis of O_13; lead placement: after slice 03 and
before the heavy reruns 05/06, so their reruns use it.)

Context the builder needs:
- **TJ (Q-C10, verbatim):** "B: Fix now in v0.10.x". The rule as relayed: "heavy-atom bonds must match
  and each heavy atom must keep the same number of H's, but H labels may swap."
- **The bug.** Every TS identity comparison today compares `perceive_bonds` pairs by atom index. A
  sample whose hydrogens traded parents (same chemistry, different labels) is excluded as
  `connectivity_changed`, or as `bond_changed:pre_relax` / `bond_changed:ts` under `seed_checks`. Three
  v0.9.0 O_13 UMA samples that TJ judged good were lost this way: s2 swapped H3/H23, s6 swapped H2/H23,
  s10 swapped H4/H24. Each pair is an NMe2 methyl H and an ortho ring H. The mode does not involve
  them.
- **The rule, `same_chemistry` (one function, new, in `src/eta_rxncat/orchestrator/topology_audit.py`
  beside `audit_structure`, or a new module the ledger maps):** inputs: symbols, the found bonds, the
  reference bonds, the ignored pairs (forming bonds) and the protected atoms. Output, in this order:
  1. `exact`: the found pairs equal the reference pairs. The permutation is the identity.
  2. Not the same chemistry, with a closed reason:
     - `heavy_bonds_differ`: the heavy–heavy pairs differ.
     - `h_not_single_parent`: some H has 0 or ≥ 2 heavy neighbours on either side once the ignored
       pairs are removed. No relabel is attempted.
     - `h_count_differs`: some heavy atom has a different number of bonded H.
     - `protected_h_moved`: an H that changed parent is a protected atom.
  3. `h_relabel` with a permutation `perm` (`perm[label] = found index`). Per heavy atom, its H's that
     already carry one of its reference labels keep them. Its incoming H's (ascending index) take its
     missing labels (ascending). Deterministic; no isomorphism search.
  Protected atoms are the forming-bond atoms plus the template's active atoms (`core_indices`). An H
  on the reaction coordinate is never relabelled, so a real H transfer is never relabelled away.
- **Use sites** (at slice 03's close sha; locate them by code, not by line number):
  - (a) `connectivity_changed` (`run_ts_ensemble_detailed`, the sorted-pairs comparison after the member
    gates; reference = `seed_bonds`);
  - (b) `bond_changes` for `bond_changed:ts` and `bond_changed:pre_relax` (reference = `seed_bonds`);
  - (c) `seed:bond_changed:ts` (reference = `perceive_bonds(seed.start)`).
  At every site an `h_relabel` result is accepted. Every non-exact reason keeps today's exclusion code,
  and the closed reason goes into the exclusion's `detail`.
- **What is relabelled, and what is not.** No engine input is ever permuted: the pre-relaxed state
  goes into `run_transition_state` as it is. So every stage key, cached row and G is unchanged; only
  the gate verdict changes. After an `h_relabel` acceptance at (a) or (b, ts), the sample's
  coordinates are permuted by `perm` before `forming_bond_configuration`, `_orientation_signs`,
  `rmsd_to_seed` and the merge RMSD. That is required: without it the dedup cannot see a duplicate
  (PM11: s2 and s10 are 0.72 and 0.86 Å from s7 unrelabelled, 0.0 and 4e-5 Å relabelled, against the
  0.125 Å threshold). Relabelling happens at most once per sample. Bonds are re-perceived on the final
  geometry and compared with the reference again.
- **Record.** `TSEnsembleMember` and `TSEnsembleMerge` (for the merged sample) gain
  `identity_rule: Literal["exact","h_relabel"] = "exact"` and `h_relabel: list[tuple[int,int]]` (the
  (label, found index) pairs that moved, ascending). Both are omitted from dumps at their defaults, so
  every committed fixture and plan dump stays byte-equal: extend slices 02/03's byte-equality test.
  The seed check (c) records the same two fields on the `TSEnsembleResult` (`seed_identity_rule`,
  `seed_h_relabel`), also omitted at defaults. RunData v1 (additive) carries them on the sample
  dispositions as `accepted_h_relabel` with the pairs. The bundle TS table shows "H relabel (pairs)".
  Slice 04's `ts_review` row reads them (slice 04).
- **Topology audit (ADR-0074, amended).** `audit_structure` uses the same rule: an `h_relabel`-only
  difference is `intact_bool: true`, with `identity_rule: h_relabel` and the pairs recorded (omitted at
  the default). This applies to the minima gate (`topology_policy: gate`) and the TS record-only audit.
  For a minimum, the protected set is empty and the reference is its SMILES graph. A proton shift still
  changes the H counts, so it still fails.
- **Fixtures (committed, offline).** Copy 11 v0.9.0 Tier 5 UMA TS geometries to
  `tests/data/ts_h_relabel/` as XYZ, 0-based as stored:
  - O_13 s2, s4, s6, s7, s8, s10;
  - N_Anti_12 s3, s4, s7, s8, s9.
  Source: `<planning>/drafts/ts-validation-option-c/tj-review-20261203/ts_inventory_v2.json` (sha256
  `af782109c178d1328c3f6685b9127e0b347d33785eb5d620b7ebd9ddd37cec5a`), the `atoms` of each
  `<family>@uma-v0.9.0-s<k>` row. Verify each written file against that row (symbols equal, max
  |Δ| = 0 at the written precision), and record each sha256.
  Add a `SOURCES.md`. Provenance: eta's own outputs (v0.9.0 Tier 5 UMA, `t5.uma__TS_dma_O` and
  `t5.uma__TS_proline_N`), from seeds transcribed from Cheong & Houk, *J. Am. Chem. Soc.* **2004**,
  *126*, 13912–13913, DOI `10.1021/ja0464746` (already in README References). UMA: Wood et al.
  2025, DOI `10.52202/085713-4310`. TJ's verdicts come from `tj_verdicts_v2.json` (sha256
  `1ab8c00c91e025ceaa6dbe158faf369f0083df7995179de6aeaa88c12c0f0f1d`), quoted per id.
  The copy reads only the planning file, never `tests/candidate_outputs/` (SR-3).
- **PM11 (resolve, measured, CPU only, eta `b42f3f8`).** Reference = O_13 s7's bonds (resp. N_Anti_12
  s8's), the stand-in for the seed used by the architect's diagnosis. Forming pairs C11–O13 /
  C8–N10. Results:

  | Sample | Rule | TJ (v2) |
  |---|---|---|
  | O_13 s2 | `h_relabel` (3↔23); RMSD to s7 after relabelling 0.0 Å; face equal | good |
  | O_13 s6 | `h_relabel` (2↔23); 1.875 Å (a new member); face equal | good |
  | O_13 s10 | `h_relabel` (4↔24); 4e-5 Å; face equal | good |
  | O_13 s7 | `exact` | good |
  | N_Anti_12 s8 | `exact` | good |
  | O_13 s4 | `h_count_differs` (H8 C5→N14) | bad |
  | O_13 s8 | `heavy_bonds_differ` | bad |
  | N_Anti_12 s3 | `h_count_differs` (H24 C23→O11) | bad |
  | N_Anti_12 s4, s7, s9 | `heavy_bonds_differ` | bad |

  11 of 11 agree with TJ. The script is in resolve's scratch (not committed); the tests below
  re-derive it.
- **Tier 5 counts (R17, H-D).** The fix can only admit samples: a sample rejected today for an H relabel
  is accepted. It never rejects one that passes today, because `exact` is checked first. An admitted
  sample that is a geometric duplicate merges, as s2 and s10 do onto s7. So R17(b) (distinct, unmerged
  `openconf:` members on the seed's face) can rise only by distinct relabelled samples, and R17(b′)
  (merged) by duplicate ones. Slice 05 reports both split by `identity_rule`. The `proline_n_openconf`
  criterion is unchanged.
- **Seat rules (mission §5 SR-1…SR-7 are normative):** SR-1 scrub exit 0, placeholders, clean commit
  messages; SR-2 no heavy runs, CPU suite via the host line (`--ram-mb 4096`), exit 75 = resubmit;
  SR-3 never read `spec/archive/` or `tests/candidate_outputs/`; SR-4 order-free compared lists, both
  numpy forks for any float pin; SR-5 `uv run --no-sync`, index first, updater once, Write/Edit, named
  files, no push, the two footer lines, no co-author trailer; SR-6 verified citations; SR-7 clean room.

## 1. The Confidence Mandate

**Score: 9/10.** The rule is deterministic and resolve measured it on the exact fixture geometries with
eta's own perceiver, automorphism RMSD and face descriptor (PM11: 11/11 against TJ's v2 verdicts; the
dedup merges s2/s10 only after relabelling). The call sites are known. Residual: slice 03 is
reshaping `ts_ensemble.py` (frozen atoms, metal dedup through `permutations_and_atoms`). The relabel
must sit before whichever dedup slice 03 leaves; for a metal ensemble (heavy-atom RMSD) it is harmless.
If the topology-audit change moves any committed fixture's audit field, that is a stop-and-report to
the lead, not a re-pin.

## Mini-requirements

1. `same_chemistry` returns `exact`, `h_relabel` + permutation, or one of the four closed reasons; it
   never relabels a protected H.
2. Sites (a), (b) and (c) accept `h_relabel`; every exclusion code is unchanged for every other case;
   no engine input or stage key changes.
3. An accepted sample is relabelled before the face, orientation, RMSD-to-seed and merge steps; O_13
   s2 and s10 merge onto s7 and s6 stays distinct, on the committed fixtures.
4. `identity_rule` / `h_relabel` are recorded on members, merges, the seed check, RunData and the
   bundle, omitted at defaults; every committed dump is byte-equal.
5. `audit_structure` treats an H-relabel-only difference as intact and records it; the minima gate and
   the TS audit follow; no committed fixture's audit changes (else stop-and-report).
6. The 11 fixtures are committed with SOURCES; tests reproduce PM11's table: s2, s6 and s10 accepted;
   s4, O_13 s8 and N_Anti_12 s3, s4, s7 and s9 rejected with PM11's reasons.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index`.
- [x] Copy the 11 geometries from `ts_inventory_v2.json`; verify; write `SOURCES.md`.
- [x] `same_chemistry` + unit tests: each reason, the protected-H refusal, deterministic labels for a
      methyl that receives two foreign H's.
- [x] Wire sites (a), (b), (c); relabel the coordinates before face/orientation/RMSD/merge.
- [x] Record fields + omission; RunData additive; the bundle column; extend the byte-equality test.
- [x] `audit_structure` amendment and tests (a minimum with a swapped methyl H stays intact; a proton
      shift still fails).
- [x] Fake-engine ensemble test: a sample whose TS is the seed with two H's of different heavy
      parents swapped is merged into the seed with `identity_rule: h_relabel`. The same swap of a
      forming-bond H stays `connectivity_changed`. A swap at pre-relax under `seed_checks` is accepted,
      and the TS search input is the unpermuted state (same `ts_opt` key).
- [x] Fixture tests reproducing PM11 (accept/reject, reasons, s2/s10 merge, s6 distinct, faces equal).
- [x] Required checks (CPU suite through the host line); scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `perceive_bonds`, its factor or radii, any TS gate threshold, `rmsd_dedup_angstrom`
  or the face/orientation rules.
- **DO NOT** permute any state passed to an engine, optimizer or stage key.
- **DO NOT** relabel an H in a forming bond or in the active atoms; **DO NOT** search isomorphisms or
  symmetry-equivalent sites (a v0.11.0 matter).
- **DO NOT** accept a changed H count (a proton or H transfer) under any reading of the rule.
- **DO NOT** read `tests/candidate_outputs/`; the fixtures come from the planning inventory.

## Proof contract

- [ ] The `same_chemistry` tests and their output (requirement 1).
- [ ] The site tests, with the unchanged exclusion codes and the unchanged `ts_opt` key (requirement 2).
- [ ] PM11 reproduced from the committed fixtures: the table and the RMSDs (requirements 3, 6).
- [ ] A fake-engine record and RunData excerpt with `identity_rule` / `h_relabel`; the byte-equality test
      (requirement 4).
- [ ] The topology-audit tests and the statement that no committed fixture's audit changed
      (requirement 5).
- [ ] The fixtures' sha256s and SOURCES (requirement 6).

## Source material

- Mission §5 R22, T20, PM11, R17; TJ Q-C10 B (and Q-C9 A: s4 re-judged bad, `tj_verdicts_v2.json`); the
  architect's O_13 diagnosis (`<planning>/drafts/ts-validation-option-c/V0110-INPUTS.md` item 3);
  ADR-0074 (amended by PROPOSED ADR-0085, mission lore item 8), ADR-0042, ADR-0044, ADR-0035.

## Intent visual

N/A (non-visual slice; the bundle TS table gains an identity column).

## Status

- compiled

## Dependencies

- OPR.0.10.0.3 (its `ts_ensemble.py` changes: frozen atoms, openconf samples, the metal-safe dedup the
  relabel feeds). Slice 04 depends on this slice (its `ts_review` row reads `identity_rule`), and the
  heavy slices 05/06 run with it.
