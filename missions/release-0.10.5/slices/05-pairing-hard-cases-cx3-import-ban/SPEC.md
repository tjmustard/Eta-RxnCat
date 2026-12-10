---
id: OPR.0.10.5.5
slice: 05-pairing-hard-cases-cx3-import-ban
mission: release-0.10.5
status: active
stage: wip
verified: "2026-12-10 against scaffold (hyper_scope slice create)"
created: "2026-12-10"
intent: "Pairing hard cases II as unit tests, the CX3 free-rotor rule with a strict vdW contact test and a stored-block replay for TJ, and an AST import ban on copyleft and dev-only RMSD tools in src."
depends_on: [OPR.0.10.5.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/pairing.py, src/eta_rxncat/core/selectivity_models.py, "tests/unit/**", README.md, "docs/**"]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0098, ADR-0105]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: pairing hard cases II, the CX₃ free-rotor rule (TJ Q-K5 B), and the RMSD-tool import ban

`depends_on`: slice 04 (both edit `conformers/pairing.py`; one builder at a time). Node: `eta_rxncat_conformers`
(blast radius also `eta_rxncat_scaffold` for `tests/unit/test_package.py`). CPU only. The stored-block replay runs
through the host line (`--ram-mb 4096`).

## Intent

Three v0.10.4 follow-ups that harden the pairing (ADR-0098, CANON).

### A. Pairing hard cases II (unit tests; `tests/unit/conformers/`)

Each test builds coordinates in code, applies a rigid-frame move (a rotation and a translation that a fit must
absorb), and then asserts merge or keep.

**Red team M-5, the rule for every case:**
- Before its test is written, the builder computes the expected verdict from ADR-0098's numbers:
  - RMSD < 0.125 Å over every atom (H included, rotor H excluded);
  - D = 0.781 Å max displacement;
  - guard B 0.3063 Å / B_H 0.2487 Å;
  - the free-rotor rule.
- The proof records each computation (RMSD, max displacement, guard verdict) before the test that asserts it.
- **Where CANON predicts a merge that chemistry calls distinct,** that is a finding for TJ: a possible ADR-0098
  amendment, reported on the Phase 3 page. The test pins the CANON verdict, marked with the finding, and is never
  edited to make it pass.

| Case | Construction | Expected (to compute and record first) |
|---|---|---|
| ML₆ near-spherical (octahedral, six equal ligands) | M at origin, six L at 2.0 Å | A ligand permutation is one structure (exactness). A 0.2 Å single-ligand displacement: RMSD ≈ 0.2/√7 before the fit (< 0.125), max displacement < D, so it **merges**. A displacement past D (e.g. 0.9 Å) stays apart |
| BINOL-scale M/P atropisomer pair | a biaryl at ±70° dihedral with the 2,2′-substituents | M and P are never merged (proper rotations only; one is the other's mirror image) |
| η⁵ → η³ ring slippage | Cp on M, centred vs slipped by a computed amount | the computed displacement and the guard's verdict, not "two structures" (red team M-5) |
| μ-H bridging vs terminal H | M–H–M bridge vs M–H terminal | the bridge and the terminal form are two structures; the bridging H is never a free rotor (the contact test) |
| CX₃ rotor | per Q-K5 B (part B): an isolated CF₃ on an alkyl chain | 60° and 120° rotamers are **one structure** (the CF₃ F leave the comparison); the same CF₃ with an F in contact with an H-bond donor (a strict-test contact) keeps its F compared, so the 60° rotamer is **two** |

### B. The CX₃ free-rotor rule (TJ Q-K5, 12-10 ~04:20–04:40Z, "B: yes", against the recommendation; mission R-8)

ADR-0098 decision 8 (CANON, TJ b′ 12-08) treats a free CH₃, NH₃ or SiH₃ as a rotor whose H leave the comparison
(`pairing.py` `free_rotor_hydrogens` ~872-945, `ROTOR_CENTRES` ~843). TJ chose to extend it:
- **Candidate CX₃:** a carbon with exactly four neighbours in the reference graph: **three X of one element, X ∈ {F,
  Cl}**, each bonded only to that carbon, and one other non-H atom.
  - A carbon with three H stays under the existing CH₃ rule.
  - Mixed CF₂Cl, CX₂H and CX₄ are not candidates.
- **The strict contact test (TJ's condition: "a CF₃ in contact keeps its F compared").** The candidate is refused
  when, in any structure of the ensemble (the reference and every member, the guard's convention):
  - some X has an atom closer than the sum of the two atoms' **van der Waals radii**;
  - that atom is not within three bonds of the X in the reference graph (it is not the centre, the substituent, or
    the substituent's own neighbours).
  - Radii: RDKit's periodic table `GetRvdw` (Bondi-type values; Bondi, *J. Phys. Chem.* 1964, 68, 441–451, doi
    10.1021/j100785a001).
  - This is stricter than the CH₃ test, which uses the covalent-radius sum + 0.45 Å. F and Cl make real non-bonded
    contacts: an H-bond acceptor, or an ion pair as in CPA.
  - The record's `RotorRefusal` gets a new reason, `vdw_contact` (`atoms` = the X and the second atom, `value` the
    distance, `cutoff` the vdW sum).
- **Fail-safe:** the existing rule (decision 5) applies. A candidate with its centre or any X in the guard's
  uncertain set is refused (`uncertain`).
- **The risk TJ accepted (the ADR records it, advisor note):** merging 60° CF₃ rotamers can hide a distinct, lower
  conformer whose F makes a contact the test misses. The strict test and the replay below are the mitigation.
- **The replay.** Re-run every stored dedup block through the rule on the built code (worktree at the slice's commit,
  the host line, `--ram-mb 4096`, stores opened read-only):
  - the six v0.10.4 sampler blocks and the 40 ensemble merges of PM-D1 (`<home>/.cache/eta-rxncat-tmp/r0105/pmd1/`,
    its private store copies, `pmd1.py`'s monkeypatch approach);
  - every stored ensemble with a CX₃ in its reference graph that the builder can find (state the search). Today
    that is the e2e5 TS3a CF₃ graft fixture (`tests/e2e/data/e2e5/t3_ts4a_mapped.yaml`) if it has a store. No
    shipped case's SMILES carries a CX₃ (resolve checked the three `case.yaml` files at `ee61631`).
  - **Report:** for every block, the CX₃ candidates found, the refusals with reasons, and every merge that changes
    (before → after, with RMSD and max displacement).
  - **Every changed merge goes to TJ** on the Phase 3 page through the lead. Zero CX₃ candidates in the shipped
    blocks is the expected result, stated as such: the rule is then proven only by the unit tests.

### C. The import ban (draft US-010; red team L-5)

- Add `irmsd` and `molalignlib` to `FORBIDDEN_IMPORTS` (`tests/unit/test_package.py` ~44). They are copyleft and may
  only run as pinned binaries (rig rule 12-07).
- Add `DEV_ONLY_IMPORTS = {"spyrmsd", "rustworkx", "networkx"}`, scanned over `src/` only, so the oracle
  (`tests/oracle/`) keeps its `spyrmsd` use.
- Both scans read **imports** by AST (`import x`, `from x import …`, top-level module), as the existing
  forbidden-import scan does (~93).
- Also scan `tests/` for `irmsd`/`molalignlib` imports.
- **Negative test:** `tests/oracle/oracle_tools.py`'s `subprocess` calls to the pinned binaries, and the oracle's
  `SOURCES.md` licence record, pass both scans (a string or a subprocess argument is not an import).

**Lore:** ADR-0105, the CX₃ ADR amending ADR-0098 decision 8, PROPOSED at compile. Seats never
approve.

## 1. The Confidence Mandate

**Score: 9/10.**

Resolve read `pairing.py` (`free_rotor_hydrogens`, `RotorRefusal`, `FreeRotors`, `ROTOR_CENTRES`,
`EnsemblePairing`), ADR-0098 decisions 5 and 8, `tests/unit/test_package.py` ~40-100, and `tests/oracle/` imports, all
at `ee61631`. PM-D1's harness already replays all six blocks exactly (counts reproduce the records).

Residuals:
- **The hard-case verdicts** are computed by the builder first (M-5). A CANON-vs-chemistry disagreement is a finding
  for TJ, not a failure of this slice.
- **The CX₃ rule is exercised in production by no shipped case** (no CX₃ in their SMILES), so the evidence is the unit
  tests plus the replay's zero.

## Mini-requirements

1. **Five hard-case tests,** each verdict computed and recorded before its test.
2. **The CX₃ rule:** candidates, the strict vdW contact test (three-bond exclusion), `vdw_contact` refusals, the
   fail-safe; CH₃/NH₃/SiH₃ behaviour unchanged.
3. **The replay:** six blocks + 40 merges + any stored CX₃ ensemble, every changed merge to TJ.
4. **The import ban:** the two sets, the AST scans, the negative test.

## 3. Implementation Plan (Task List)

- [x] Run `hyper_codegraph.py index`. Set progress to `executing`. Record the Start sha. Count the byte pins
  (SR-4).
- [ ] Compute the five hard-case verdicts (a scratch script, sha recorded) and write them in the proof.
- [x] The CX₃ rule in `free_rotor_hydrogens` (and `RotorRefusal`'s reason literal, `RotorRefusalRecord`); the vdW
  radius table from RDKit.
- [x] Tests:
  - the five hard cases;
  - CX₃: a free CF₃ and CCl₃ merge at 60°;
  - an F in contact refuses with `vdw_contact`;
  - a 1,4 neighbour within three bonds does not refuse;
  - CF₂Cl and CF₂H are not candidates;
  - the uncertain fail-safe;
  - CH₃ unchanged (the existing tests green and unedited).
- [x] The import-ban sets, scans and negative test.
- [x] Mutations: drop the contact test (the contact test fails); use the covalent cutoff instead of vdW (the contact
  test fails); drop the three-bond exclusion (the 1,4 test fails); remove `irmsd` from the set (a planted import
  in a tmp file fails the scan).
- [ ] The replay through the host line; the report.
- [ ] Gates through the line. Commit named files. Run the updater once. Write the proof. Hand back, with the
  replay's changed merges (or none) for the Phase 3 page.

## 4. The Negative Space (Constraints)

- **DO NOT** change the CH₃/NH₃/SiH₃ rule, its covalent contact test, D, the 0.125 Å RMSD or the guard.
- **DO NOT** make the CX₃ test looser than the vdW sum, or extend it to mixed CX₂Y, CX₂H or other elements.
- **DO NOT** edit a hard-case test to pass a verdict that disagrees with chemistry; report it.
- **DO NOT** move a byte pin: `vdw_contact` appears only where a CX₃ is refused, and no shipped record holds one.
- **DO NOT** read third-party code for `irmsd` or `molalignlib`; the ban needs only their module names.
- **DO NOT** run an engine. **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`. **DO NOT** edit or
  approve lore.

## Proof contract

- [ ] The five computed verdicts (RMSD, max displacement, guard verdict), then each test's name and result.
- [ ] The CX₃ tests and each mutation with the test that caught it.
- [ ] The replay: command, exit, wall; per block the CX₃ candidates, refusals and changed merges; the list for TJ (or
  "none").
- [ ] The import-ban tests and the negative test.
- [ ] ruff check, the ruff format oracle, mypy, the full suite and the scrub, each with command and exit.

## Source material

- `src/eta_rxncat/conformers/pairing.py` (~843-1000, ~1039-1140); `src/eta_rxncat/core/selectivity_models.py`
  (`RotorRefusalRecord`, `DedupPairingRecord`).
- `tests/unit/test_package.py` (~40-100, ~261-270); `tests/oracle/{oracle_tools,test_oracles}.py`.
- ADR-0098 (CANON; decisions 5 and 8, l. 97, l. 109, l. 141-157).
- PM-D1: `<home>/.cache/eta-rxncat-tmp/r0105/pmd1/` (`PMD1.json`, `pmd1.py`, store copies) and
  `<planning>/v0.10.5-charged/resolve/PMD1.md`.
- Bondi 1964 (doi 10.1021/j100785a001), for the vdW radii; cite it in README References and the dedup docs.
- ADR-0105 (PROPOSED at compile).

## Intent visual

N/A (non-visual slice).

## Slice rules

SR-1…SR-8 as in the mission SPEC §5 "Slice rules", verbatim. SR-2 applies to the replay (CPU, `--ram-mb 4096`).

## Status

- compiled

## Dependencies

- Slice 04 (OPR.0.10.5.4): both edit `pairing.py`.
- Slice 06 (batch 2) depends on this slice.
