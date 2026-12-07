---
id: OPR.0.10.4.10
slice: 10-dedup-frame-evidence
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-07 against scaffold (hyper_scope slice create)"
created: "2026-12-07"
intent: "Add the rigid-frame hard cases (hydride at 15/30/45/90 degrees, the opened agostic H) and tests, compute the two ends and D = 0.781 A (TJ Q-D6 A) from committed scripts, and regenerate DEDUP_BODY_08.md so TJ approves ADR-0098 on audited evidence; no src change."
depends_on: [OPR.0.10.4.8]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_conformers
parent: null
hacf_touches: ["tests/unit/conformers/**", "docs/prd/v0.10.4/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The frame hard cases and the recorded D = 0.781 Å, from committed and audited evidence, for TJ's ADR-0098 approval

`depends_on`: [OPR.0.10.4.8]. Node: `eta_rxncat_conformers`. CPU only, with no engine.

Compiled by resolve on 12-07, after TJ answered Q-D6 A: "A: 0.781 Å (Rec)". It is slice 08's follow-on. Slice 08's audit closes it as audited, which is a terminal state, so its addendum is its own slice.

## Intent

Make the D that TJ chose rest on committed, audited evidence. TJ approves ADR-0098 on `DEDUP_BODY_08.md`, so that page must show:
- D = 0.781 Å;
- its two ends, 0.536 Å and 1.026 Å;
- how the frame is built.

Each of those must be backed by a committed test and a committed script.

**No `src/` change.** D stays the `displacement_max` parameter of `same_structure`. Slice 09 makes it a named constant and wires it.

At this slice's PASS, the lead opens TJ's approval row (lead ruling F5, as it applied to slice 08).

## Context the builder needs (re-derived by resolve at `046bebe` + this compile)

**Rulings**
- TJ, 12-07:
  - Q-D1 A: D is the data midpoint.
  - Q-RT3: keep the midpoint, plus `in_gap`.
  - **Q-D6 A, verbatim: "A: 0.781 Å (Rec)".** The option he chose read: "The midpoint of the real gap. A 30° hydride shift merges; the OH rotamer, agostic case and 45° hydride stay separate. 0.245 Å of margin to each end."
- Lead row, 12-07 19:09Z.
- ADR-0098 decision 3 now states the rule:
  - both ends are taken only over pairs under 0.125 Å RMSD;
  - each hard case is set in a rigid frame of about 100 atoms.

**Why the frame.** Slice 08's 6-atom hydride model gave the 0.321 Å end. In so small a model the Kabsch fit rotates the whole model to absorb the moved atom, and RMSD alone already separates that pair (0.211 Å). Set in a rigid frame of about 100 atoms, the same local change shows its real displacement.

**Resolve's measurement.** These numbers are to be reproduced, not copied.
- Scripts: `<scratch>/v0104-qd6/qd6_options.py` `ab2bcdda…` (its JSON is `d16ca463…`) and `qd6_hydride_angles.py`.
- Frame:
  - 94 Ar atoms at `numpy.random.default_rng(3).uniform(-6.0, 6.0, size=(94, 3)) + [12.0, 0.0, 0.0]`, identical in both structures;
  - no bonds;
  - every frame atom a singleton class (`PairingGraph.build(..., singletons=frame)`);
  - the model's own atoms first.
- Moves:
  - **hydride** (`metal_hydride()`, H index 1): turned in the yz plane to `[0, 1.6 sin t, 1.6 cos t]`;
  - **agostic** (`agostic_methyl()`, H index 2): moved to `[2.55, 0.85, 0.0]`, as in slice 08.

| Case (in frame) | Atoms | RMSD (Å) | Largest displacement (Å) | Verdict at 0.125 Å and D = 0.781 Å |
|---|---|---|---|---|
| hydride 15° | 100 | 0.0404 | 0.390 | same |
| hydride 30° | 100 | 0.0801 | 0.774 | same (TJ: merges) |
| hydride 45° | 100 | 0.1184 | 1.145 | different (displacement) |
| hydride 90° | 100 | 0.2188 | 2.116 | different (RMSD) |
| agostic H opened | 99 | 0.1036 | 1.026 | different (displacement): **the upper end** |

- The lower end is 0.536 Å: NHC TS5RR, the largest displacement of a pair under 0.125 Å in slice 08's guarded rows (`after_NHC_TS5RR_g.json` `617077be…`).
- D = (0.536 + 1.026) / 2 = **0.781 Å**.
- Any D in the range 0.536–1.026 Å keeps NHC 76, CPA 17 and Ru 24 and 13, the same as RMSD alone.

## 1. The Confidence Mandate

**Score: 9/10.** The construction is stated to the seed, the numbers were measured with eta's own `pairing.py`, and the work adds tests and a page with no `src/` change.

**Residual:** whether a frame other than this one would move the upper end. The frame is fixed here, and the stop rule covers drift.

## Mini-requirements

1. **Frame cases.** Add the frame and the five cases above to `tests/unit/conformers/pairing_cases.py`, built exactly as stated. Add tests to `tests/unit/conformers/test_pairing.py` that assert:
   - each case's verdict at 0.125 Å and D = 0.781 Å;
   - RMSD and displacement to ±0.002 Å against the table;
   - that a hydride at 90° is split by RMSD alone, whatever D is.
2. **D in the tests.** Define D = 0.781 once in the test module, citing ADR-0098 and Q-D6 A. Slice 08's tests that used another D (for example the hydride test's 0.6) switch to it, and the OH rotamer and η5-Cp and η2 verdicts still hold.
3. **The ends, computed, not typed.** A committed script under `docs/prd/v0.10.4/pairing_measure/` (extend `body.py` or `measure.py`) computes:
   - the lower end, from the stored guarded rows (pairs under 0.125 Å only);
   - the upper end: the smallest displacement among the distinct frame cases and the OH rotamer whose RMSD is under 0.125 Å;
   - D as their midpoint.
4. **The page.** Regenerate `DEDUP_BODY_08.md` with `body.py`, and rewrite section 2 so it states:
   - "D = 0.781 Å (TJ, Q-D6 A)", with both ends, their cases, and the frame construction;
   - the gap's existence, replacing "No D separates the two ends";
   - why the ends are taken over pairs under 0.125 Å only, with the 6-atom and frame numbers for the 90° hydride;
   - that a 30° hydride shift merges, as TJ chose;
   - `in_gap` as displacement above 0.536 Å.

   Sections 3 and 6 use D = 0.781, giving NHC 76, CPA 17 and Ru 24 and 13. The hard-case table gains the frame rows. Every other section is unchanged unless D changes its numbers; any section that does change is named in the proof.

## 3. Implementation Plan (Task List)

- [ ] Index. Set progress to `executing`.
- [ ] Frame and cases; tests (items 1 and 2).
- [ ] The ends script (item 3), run through the line if it re-runs pair rows; the rows it reads are named by sha256.
- [ ] `body.py` → `DEDUP_BODY_08.md` (item 4).
- [ ] Scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `src/`. The named constant and the wiring belong to slice 09.
- **DO NOT** change D away from 0.781 Å. **Stop rule:** if your re-measured ends give a midpoint outside 0.781 ± 0.005 Å, stop and report to the lead with the numbers. TJ chose the value.
- **DO NOT** change 0.125, B, B_H or the guard.
- **DO NOT** read any third-party code or data before its licence. Never read the iRMSD, CREST, molalignlib/conformsd, FlashRMSD, Molcomp or nMap sources. The oracles are not re-run here.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] The frame construction as built, and the table above reproduced, with commands and exits.
- [ ] Both ends and D, with the script's sha256 and the input rows' sha256.
- [ ] `DEDUP_BODY_08.md`: the old sha256 (`0e1f0a9f…`, slice 08) and the new one, plus the sections that changed.
- [ ] **Mutations** (auditor, in a worktree), each caught:
  - D set to 0.428 → the 30° hydride test fails;
  - D set to 1.1 → the agostic frame test fails;
  - frame atoms left unpinned (not singletons) → the frame case tests fail or the proof says why not.
- [ ] ruff, the format oracle, mypy, full pytest (through the line), the scrub: each with its command and exit.

## Source material

- ADR-0098, decision 3 (PROPOSED; its D paragraph applies Q-D6 A).
- The mission NOTES entries "D without a gap: Q-D6 drafted" and "Q-D6 A applied".
- Slice 08's SPEC, proof, `pairing_cases.py`, `pairing_measure/` and `DEDUP_BODY_08.md` at a02f733.

## Intent visual

N/A. This is a non-visual slice; the page is the advisor's, built from `DEDUP_BODY_08.md`.

## Status

- compiled

## Dependencies

- OPR.0.10.4.8 (the pairing module, the hard-case builders, the measurement scripts and the stored guarded rows).
