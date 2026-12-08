---
id: OPR.0.10.4.11
slice: 11-dedup-rotor-rule
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-08 against scaffold (hyper_scope slice create)"
created: "2026-12-08"
intent: "Add ADR-0098 decision 8 (TJ b', 12-08): contact-free CH3/NH3/SiH3 rotor H leave the dedup comparison in pairing.py, unwired, with unit tests (methyl 60 deg merges; agostic, OH stay distinct; contact and fail-safe refusals), and re-measure DEDUP_BODY_08.md with the rule (NHC 51, CPA 17, Ru 24/13; D 0.781 kept)."
depends_on: [OPR.0.10.4.10]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/pairing.py, "tests/unit/conformers/**", "docs/prd/v0.10.4/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The free-rotor rule (ADR-0098 decision 8, TJ b′) in `pairing.py`, with its tests and the re-measured page

`depends_on`: [OPR.0.10.4.10]. Node: `eta_rxncat_conformers`. CPU only, with no engine.

Compiled by resolve on 12-08 after TJ chose b′. Slices 08 and 10 are audited, which is terminal, so this is its own slice.

## Intent

Make dedup treat a methyl at a different angle as the same conformer, without merging anything real. The method:
- free-rotor H (contact-free CH3, NH3 or SiH3) leave the comparison;
- every other H stays in.

Then re-measure the page, so that it shows the rule and its counts: NHC 51, CPA 17, Ru 24 and 13.

**ADR-0098 is already CANON** (TJ approved it at `b60ec0a` on 12-08, decision 8 included). This slice is the audited evidence for a CANON rule, so the code, the tests and the page must match decision 8 exactly. Where this SPEC and the canon differ, the canon wins: stop and report the difference to the lead.

**Scope of the change:** `pairing.py` is new in this release and unwired, so this changes no shipped behaviour. Slice 09 wires it.

## Context the builder needs (re-derived by resolve at `6dc1c21` + this compile)

**Rulings**
- The advisor's page found that 74 of NHC TS5RR's 86 new splits had the moved atom 101, 102 or 103 (0-based). Those are the H of C100, a CH3 on aromatic C97.
- TJ, 12-08 ~00:45Z, verbatim: "Methyl decision and page reviewed. Looks good." and **"b′: contact test, D 0.781 (Rec)"**. The option he chose read: "Free-rotor CH3/NH3/SiH3 H atoms (no second contact) leave the comparison. D stays 0.781, so a 30° hydride turn still counts as the same structure, as you chose. New slice 11, about half a day."
- ADR-0098 (**CANON**, `lore/canon/ADR-0098.md`, `b60ec0a`): decision 8 states the rule, and decision 3 states the ends (0.507 and 1.026 Å) and D = 0.781 Å under it. Read both before starting.

**The rule** (ADR-0098 decision 8), which the code must implement exactly:
1. **Candidate.** A C, N or Si atom with exactly four neighbours in the reference graph: three H, each bonded only to it, and one non-H atom.
2. **Contact test.** Refuse the candidate if any of its H has a second atom (any element, other than its centre) within the perceiver cutoff, covalent-radius sum + `PERCEIVER_MARGIN` (0.45 Å), in any of the structures given (the reference and every member).
   - Why: the perceiver gives each H one bond, so an agostic CH3 is otherwise a candidate.
3. **Fail-safe.** Refuse the candidate if its centre or any of its H is in the guard's uncertain set.
4. **Count first.** Below two structures, the result is empty and nothing is evaluated.
5. **Effect.** The accepted rotors' H take no part in the partition, the assignment, the fit, the RMSD or the displacement. The result must equal building the graph on the structure with those H removed, which is how resolve measured it.
   - `moved_atom` and any mapping are reported in the original atom numbering.
   - Refusals are recorded with their reason (contact, with the atom and distance; or uncertain).

**Resolve's measurement.** These numbers are to be reproduced, not copied.
- Script: `<scratch>/v0104-qd7/rotor_measure.py` `0c19cd06…`; summary `rotor_summary.json` `08535a46…`; hard cases `rotor_cases.json` `0d42034e…`.
- It drops the rotor H from the guarded graph of slice 08's measurement.
- Its contact test refused no rotor on the four blocks. Its fail-safe was not applied; that is checked below.

| Block | Rotors (centre, 0-based) | Today's rule (D = 0.781) | Rotor rule | Lower end (pair under 0.125 Å) |
|---|---|---|---|---|
| NHC TS5RR | 46, 47, 48 (t-Bu on C45), 100 (tolyl) | 76 | **51** | 0.426 (pair 33/46, atom 82) |
| CPA TS-1-major | none | 17 | **17** | 0.507 (pair 41/53, atom 82) |
| Ru TS_cis | 8 (15, 16, 35, 38, 41, 55, 58, 61) | 24 | **24** | none under 0.125 |
| Ru TS_trans | 8 (15, 16, 35, 38, 41, 55, 58, 61) | 13 | **13** | none under 0.125 |

- **The guard.** Ru TS_cis rotor centre 41 is in that block's guard set (`after_Ru_TS_cis_g.json`), so the fail-safe refuses it. Ru cis keeps all 24 members either way. No other rotor atom is guarded.
- **The ends.** The lower end over the four blocks is **0.507 Å** (CPA, unchanged). The upper end stays 1.026 Å (the agostic frame case, kept by the contact test). D stays **0.781 Å** by TJ's word.
  - Every block count is the same for any D from 0.508 to 1.026 Å.
  - `in_gap` is a displacement above 0.507 Å.
- **Of the 86 Appendix A pairs, 58 merge under the rule.** The other 28 are split by RMSD alone (0.125–0.166 Å; largest move at most 0.597 Å).

**Hard cases** (resolve; models from `pairing_cases.py`; the rotor-blind numbers use the bare drop):

| Case | Without the rule: RMSD / displacement / verdict | With the rule |
|---|---|---|
| Ir–CH3 (from `metal_hydride()`) methyl turned 60° about Ir–C, in the frame | 0.1762 / 1.020 / different | 0.000 / 0.000 / **same** |
| hydride 30° in the frame (its CH3 is a rotor) | 0.0801 / 0.774 / same | 0.0809 / 0.766 / same |
| hydride 45° in the frame | 0.1184 / 1.145 / different | 0.1196 / 1.132 / different |
| agostic H opened, in the frame | 0.1036 / 1.026 / different | **refused by the contact test** (Ti–H 1.85 Å < 2.36 Å): unchanged, different |
| OH rotamer, 70 C | 0.1119 / 1.625 / different | 0.1127 / 1.625 / different (O–H is not a rotor; the far CH3 does not move) |

## 1. The Confidence Mandate

**Score: 9/10.** The rule is stated exactly and was measured on all four blocks and the hard cases with eta's own code. The change is one unwired module, plus tests and a page.

**Residual:** where the code puts the exclusion (a reduced graph, or masking inside the graph). The contract is the equality to the reduced graph, which the tests pin.

## Mini-requirements

1. **`pairing.py`.**
   - A function that returns the accepted rotor H, the accepted rotors and the refused ones with reasons, given:
     - the symbols, the reference bonds and the structures;
     - the guard's uncertain set.

     The name is the builder's; `free_rotor_hydrogens` is suggested.
   - A way to build a `PairingGraph` (or call `pair_rmsd`) with those H left out. Pick the smaller change:
     - a keyword on `PairingGraph.build`;
     - or a helper that builds on the reduced structure and maps back.

     `same_structure` is unchanged.
   - A docstring cites ADR-0098 decision 8 and TJ b′ (12-08).
   - With no rotor set given, the existing behaviour is byte-identical: every slice 08 and 10 test passes unchanged.
2. **Unit tests** (`tests/unit/conformers/test_pairing.py`; models in `pairing_cases.py`), each asserting values to ±0.002 Å where the table gives them:
   - **methyl turned 60° in the frame** (Ir–CH3 of `metal_hydride()`): different without the rule, same with it;
   - **agostic stays distinct:** the contact test refuses the agostic CH3 (`agostic_methyl()`), and the opened-agostic frame case stays different at D = 0.781;
   - **OH stays distinct:** the OH rotamer is different with the rule; O–H is never a candidate;
   - **t-Bu:** each of its three methyls is a rotor, and a t-Bu with one methyl turned 60° merges;
   - **contact test directly:** a rotor H placed within the cutoff of a third atom in one member only refuses that rotor;
   - **fail-safe:** a rotor whose centre is in the uncertain set is refused;
   - **candidates:** CH4 is not a rotor; CH2 is not; NH3 on a metal is; SiH3 is; CF3 is not (H only);
   - **count first:** one structure gives the empty set;
   - **equality:** on a block-sized case, with the rule equals the explicitly reduced structure (RMSD, displacement, moved atom mapped back).
3. **The page.** Extend `docs/prd/v0.10.4/pairing_measure/` (`measure.py` for the rows, run through the host line; `body.py` for the page) to re-measure the four blocks with the rule, guard applied. Regenerate `DEDUP_BODY_08.md`:
   - **Section 2:** state the rotor rule (decision 8) and TJ's b′ verbatim. Give the ends under the rule: 0.507 Å (CPA) and 1.026 Å. Give D = 0.781 Å by TJ's word, inside the gap, the formula's 0.767 Å, and that every count is the same for any D from 0.508 to 1.026 Å. `in_gap` is above 0.507 Å.
   - **Section 3:** NHC 51, CPA 17, Ru 24 and 13, with today's code (45, 17, 24, 13) and the no-rule count (76) beside them. Each block lists its rotors and refusals.
   - **Section 6:** add the rotor hard cases above.
   - **Appendix A:** add a column, "merges under the rotor rule" (yes/no).
   - **Provenance line** (the advisor asked for it): say at the top of section 7 that its oracle runs are slice 08's, unchanged since, and not re-run here.
   - **Wording:** in section 2, replace "Taking the 6-atom 0.321 A as an end was the mistake of the earlier draft" with a neutral sentence: "The 6-atom model's 0.321 A is not used as an end: RMSD alone already separates that pair."

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`.
- [x] `pairing.py`: the rotor set and the exclusion (item 1).
- [x] Tests (item 2).
- [x] Re-measure through the host line (item 3); the input rows are named by sha256.
- [x] `body.py` → `DEDUP_BODY_08.md`.
- [x] Scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** wire the rule into any site, or change a record or schema. That is slice 09.
- **DO NOT** change D (0.781), 0.125, B, B_H or the guard.
- **DO NOT** extend the rule to CF3 or any non-H rotor (v0.10.5 hard case).
- **Stop rules:** stop and report to the lead with the numbers if any of these happens:
  - the re-measured counts differ from NHC 51 / CPA 17 / Ru 24 and 13;
  - the lower end differs from 0.507 ± 0.002 Å;
  - any contact test refuses a rotor on the four blocks;
  - the agostic case does not stay different.
- **DO NOT** read any third-party code or data before its licence. Never read the iRMSD, CREST, molalignlib/conformsd, FlashRMSD, Molcomp or nMap sources. The oracles are not re-run.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] The rule as implemented, against ADR-0098 decision 8, clause by clause.
- [ ] The tests, and the table above reproduced, with commands and exits.
- [ ] The four blocks' counts, rotors, refusals and ends, with the script's sha256 and the input rows' sha256.
- [ ] `DEDUP_BODY_08.md`: the old sha256 (slice 10's) and the new one, plus the sections that changed.
- [ ] **Mutations** (auditor, in a worktree), each caught by the named test:
  - contact test removed → the agostic test fails;
  - fail-safe removed → the fail-safe test fails;
  - candidate test loosened to any three terminal H on any atom (any fourth neighbour) → the CH4 candidate test fails;
  - H-only check removed (CF3 accepted) → the CF3 candidate test fails;
  - rotor H left in the fit but out of the RMSD → the equality test fails;
  - `moved_atom` not mapped back → the equality test fails.
- [ ] ruff, the format oracle, mypy, full pytest (through the line), the scrub: each with its command and exit.

## Source material

- ADR-0098 decisions 3 and 8 (CANON at `b60ec0a`, 12-08).
- The mission NOTES entry "TJ b′: the free-rotor rule".
- `<scratch>/v0104-qd7/` (the rotor measurement and its hand-back).
- Slices 08 and 10's SPECs, proofs, `pairing_cases.py`, `pairing_measure/` and `DEDUP_BODY_08.md` at `6dc1c21`.

## Intent visual

N/A. This is a non-visual slice; the page is the advisor's, built from `DEDUP_BODY_08.md`.

## Status

- compiled

## Dependencies

- OPR.0.10.4.10 (the frame cases and the D = 0.781 page this slice re-measures).
