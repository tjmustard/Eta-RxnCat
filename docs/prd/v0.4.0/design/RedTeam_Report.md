# Red Team Report: Eta-RxnCat v0.4.0, Conserved-Core Structure Mapper

- **Reviewer:** `<seat>` (model claude-opus-5-5), fresh seat, row `<queue-item>`. **Date:** 2026-11-23.
- **Input:** `spec/active/Draft_PRD.md` sha256 `b148db22e5984f24d15b2c1bafecae0ab4ef91061c742b0238ef1a2bda248995` (verified), repo at `c3506e6`.
- **For:** `/hyper-resolve`. Every finding has an id (F1…F15); resolve answers by id.
- **Clean room:** no Eta_Scripts/nMap source was opened or searched. Behaviour came from the draft, the plan, TJ's 5-tier spec and the repo.
- **Measurements:** scratch only, under `<home>/.cache/eta-rxncat-tmp/rt-v040/` (removed afterwards). The XYZ files were extracted from the builder's `XYZ_FILES` literal with `ast.literal_eval`. The builder was never executed.

**Counts:** blocker 1 · high 3 · medium 5 · low 6.

---

## Part A: Severity ledger (most severe first)

### F1 · blocker · The M1 graft puts two H atoms 1.12 Å from Cp carbons, and no check in the draft can see it
- **What.** I reproduced the pure graft (TJ's keep/delete/alignment lists, a proper-rotation fit, then the unaligned fragment atoms [1, 2, 5, 6, 7, 8] appended). Two of the fragment's CH2 hydrogens land almost on top of the template's carbons:
  - product 17 (fragment H5) is **1.122 Å** from template C0;
  - product 20 (fragment H8) is **1.125 Å** from template C4;
  - each of those H atoms is also 1.23 Å from a template H (T8, T12).

  In Liu's TS1b_n, the shortest non-bonded H…C distance is **2.128 Å**. The endo cyclobutene CH2–CH2 bridge is bigger than cyclopropene's CH2 and runs into the diene. This almost certainly explains **H-M2**: the 23 perceived bonds in the graft against 21 in TS1b_n are these two extra C–H "bonds".
- **Where.** §5.4.1 `min_distance_angstrom = 0.5`, US-006, §5.5.2 step 5, §5.9 H-M2, US-008 (`m1_graft.json` candidate), §2 "minimum interatomic distance 1.078 Å".
- **Why it matters.**
  - A plain distance threshold cannot tell a 1.12 Å clash from a 1.08 Å C–H bond. The reported "minimum 1.078 Å" is a real bond and hides the clash.
  - So `GraftClashError` cannot fire on M1 at any threshold that still lets real C–H bonds through.
  - The unrelaxed graft that would be committed as the "TS1b_n guess" has two hydrogens practically bonded to the diene.
  - The draft calls H-M2 "not a question" and leaves it to a stop-and-report in slice 06. By then slice 04 has already built the clash contract on the wrong definition.
- **Decision it forces.**
  - What counts as a clash. A pair-type-aware definition is one option: only new template × appended pairs, scaled by covalent radii, compared against bonding in the sources.
  - Whether a clashing graft is an error, or a reported state that pre-relaxation is expected to resolve.
  - What acceptance demands of the relaxed product (see F2).
  - Resolve must settle this before compiling slice 04.

### F2 · high · The M1 gate cannot fail because of the mapper; nothing gates the grafted substituent or the relaxation
- **What.** The gated quantity (G3, US-008, §8) is the forming-core `[1, 2, 3, 5]` RMSD to TS1b_n. Those four atoms are kept template atoms, and D4 makes their coordinates bitwise TS1a_n's. So the gated value is exactly RMSD(TS1a_n[1,2,3,5], TS1b_n[map]), whatever `align`, `graft` or `relax` do.
- **It tests:** Liu's data (Hypothesis 1) and the atom map.
- **It does not test:** where the six appended atoms are placed, or what the relaxation produced.
  - The full RMSD is "reported, not gated" (§5.8).
  - G4 only requires "converges".
  - The topology audit is deferred to v0.9.0.
- **Failure scenario.** Pre-relaxation starts from F1's 1.12 Å contacts with C0 and C4 not frozen (core is `[1, 2, 3, 5]`). It converges to a structure with an H transferred to the Cp ring, or a broken forming geometry. Every v0.4.0 check still passes, and the candidate goes to TJ as a TS guess.
- **Where.** G3, G4, US-007, US-008, §5.7 tier D, §5.8 "Checks", §8.
- **Decision it forces.** Which quantity on M1 actually exercises the mapper and the relaxation. Candidates:
  - heavy-atom RMSD of the appended atoms to their TS1b_n partners after core superposition;
  - relaxed perceived connectivity equal to TS1b_n's;
  - a bound on the relaxed full RMSD.

  Any numeric bound is TJ's to set (Q6 precedent), so this is Part C question P1.

### F3 · high · The atom-map derivation cannot work as written, and as measured it is chosen by the very quantity it gates
- **What.** §5.8 derives the graft → TS1b_n map "by graph isomorphism over the perceived connectivity". The graft perceives 23 bonds and TS1b_n 21 (§2). Graphs with different edge counts have no isomorphism, so the procedure as written always fails.
- The host fact reports a full RMSD as the "best of 32 graph-isomorphic atom maps". If the map is chosen by lowest RMSD, it is optimised toward the outcome the fixture gates (F2's core RMSD depends only on the map).
- The planned tier-D test "re-derives it and asserts equality". That only proves self-consistency, not correctness.
- **Where.** §5.8 "Graft → TS1b_n atom map", §5.9 H-M2, §7 risk 1 (rated "Low").
- **Decision it forces.**
  - The derivation rule. Options: TS1b_n's own connectivity against the *sources'* connectivity (template keep + fragment), heavy atoms first; or a map TJ supplies.
  - A ban on selecting the map by minimising the gated RMSD.
  - Whether TJ confirms the map at Phase 3 (Part C question P2).

### F4 · high · US-001 and DV-10 would corrupt a correct register
- **What.** The draft says `PLAN_DISCREPANCIES.md` lists the v0.4.0 zip as `ad092dff…` and should be "corrected" to `6214b5e1…`. The column is headed **"Plan copy sha256"**: the hash of the plan file *inside* the zip, not of the zip. Row 26 records the measurement method.
- **Measured:**
  - `unzip -p PRDs/Eta-RxnCat-v0.4.0.zip Eta-RxnCat-v0.4.0/Eta-RxnCat_Living_Master_Plan.md | sha256sum` gives `ad092dff…`, so the register is right.
  - `6214b5e1…` is the hash of the whole zip (also verified).
  - The PRDs/ plan is still `ea483e29…`, matching the register header, so the register is not stale.
- **Where.** §3 in-scope item 1, US-001 acceptance criteria, §5.10 DV-10.
- **Why it matters.** An acceptance criterion would make the builder write a wrong value, and an audit would check that the wrong value is there.
- **Decision it forces.** Drop DV-10 and the hash clause from US-001, or add a separate zip-sha256 column. Never overwrite the plan-copy hash.

### F5 · medium · The fixture path collides with v0.3.0's e2e5 data, and the ownership claim in §5.2 is false
- **What.**
  - v0.3.0's e2e5 data lives at `tests/e2e/data/e2e5/`: its own `SOURCES.md`, `xyz/` (1, 2, 5, P1a_n) and the YAMLs, with `read_xyz` in `tests/e2e/fixtures.py`.
  - The draft creates `tests/data/human_fixtures/e2e5/`, a directory that does not exist, and says "`SOURCES.md` gains these three rows" without saying which one. That splits the provenance record.
  - §5.2 says `eta_rxncat_species_runner` owns `tests/data/human_fixtures/**`. Its globs in `architecture.yml` are `src/eta_rxncat/orchestrator/**, tests/unit/orchestrator/**, tests/e2e/**, tests/candidate_outputs/v0.3.0/**`, so that is false.
  - Provenance method: v0.3.0's `SOURCES.md` says the XYZ files were taken with `ast.literal_eval` and "the builder was never executed". The draft's hashes are "measured from the 5-tier builder run in scratch".
- **Where.** §5.2, §5.8 file list, §5.11 slice 06, §6 ("Never run TJ's builder script inside the repo" leaves running it elsewhere allowed).
- **Decision it forces.** One fixture tree and one `SOURCES.md`. The extraction method matches v0.3.0's.

### F6 · medium · The 1e-10 Å cross-check against SVD Kabsch fails for near-zero RMSDs, and the test reaches into thermo's private module
- **What.**
  - `thermo._geometry.kabsch_rmsd` computes `sqrt(max(e0 − 2Σs, 0)/n)`. **Measured:** on 200 exact rigid copies (random rotation and translation), it returns up to **1.69e-7 Å** instead of 0.
  - US-003's "RMSD equals `kabsch_rmsd` within 1e-10 Å on 1000 random sets" holds only when the RMSD is far from zero. Any set near a rigid fit fails, and the known-rotation case fails outright.
  - The mirror-image test fails on planar sets: a reflection of a coplanar set is reachable by a proper rotation, so its RMSD is 0. M1's own alignment set (an alkene C=C plus two vinyl H) is near-planar.
  - `tests/unit/mapping` importing `eta_rxncat.thermo._geometry` (private) creates a mapping → thermo test dependency that the graph does not record.
- **Where.** US-003, G2, §8 bullet 2.
- **Decision it forces.**
  - A tolerance rule. Options: compare rotations, compare RMSD only where it is ≥ ~1e-3 Å, or use a tolerance that scales with the RMSD.
  - Mirror tests on non-coplanar sets only.
  - Declare the thermo edge, or put an independent SVD in the test file.

### F7 · medium · The pre-relaxation has no bound on runtime or resources, and starts from a strongly repulsive geometry
- **What.**
  - `GeometricOptimizer` runs a three-step ladder (tric, tric_tight_trust, hdlc for a constrained run), each up to `maxiter` 300. That is up to about 900 engine calls, with no wall-clock limit anywhere in `Optimizer`.
  - With a dihedral constraint, frozen atoms plus a constraint already hung in v0.3.0: the `ENFORCE_THRESHOLD` docstring records "hang in 2 of 4 hash seeds". Here only `$freeze` is used.
  - The M1 start has F1's 1.12 Å H…C contacts.
  - UMA runs on the shared GPU host. The draft never states the run-record heavy-run rule (check `free -g` and other rigs' heavy jobs, run sequentially).
- **Where.** US-007, §5.5.4, §5.8 relaxation, §7 risk 2 ("`maxiter` keyed").
- **Decision it forces.**
  - An explicit `maxiter` for M1's pre-relaxation.
  - A per-test timeout (harness-level, since `optimize/` is frozen by §6).
  - The heavy-run check written into slices 05 and 06.

### F8 · medium · The core-displacement guard is underspecified and may be a bare `assert`
- **What.**
  - §5.5.4: `relax_constrained_core` "asserts that the core moved ≤ 1e-8 Å". A Python `assert` is stripped under `-O`, and the draft names no error for it.
  - It does not say how "moved" is measured: maximum per-atom displacement, with no superposition, is the only reading that matches D4.
  - The bound is 2.5× the only measurement there is (≤ 4e-9 Å, UFF water, `geometric_impl.py:58–60`). xtb and UMA are untested (H-M3).
- **Where.** US-007, G4, §5.5.4, §5.4.3 (no matching error).
- **Decision it forces.**
  - A named error, for example a `MappingError` subclass.
  - The displacement metric.
  - Whether 1e-8 Å stays as the bound or becomes "≤ 1e-8 Å, stop-and-report on a miss" (§6 forbids loosening a TJ bound, but this one is the architect's, not TJ's).

### F9 · medium · Ledger: the new node has no edges, and test files land in the wrong nodes (blast radius by reading the graph)
- **What.**
  - (a) `eta_rxncat_mapping` declares no `depends_on`. `relax.py` needs `eta_rxncat_optimize` and `eta_rxncat_engines`, `graft` needs `eta_rxncat_core`, and the tests need `eta_rxncat_thermo` if F6's import stays.
  - (b) `tests/acceptance/**` belongs to `eta_rxncat_engines`. So `test_accept_v040.py` marks engines dirty, and with it optimize, conformers and species_runner as needs_review, for a mapping feature.
  - (c) `tests/candidate_outputs/v0.4.0/**` has no owner; v0.3.0 added its glob to species_runner.
  - (d) `tests/e2e/test_m1_relax.py` falls into species_runner.
- **Where.** §5.2 "Ledger changes", §5.11 slices 06–08.
- **Decision it forces.** Edges for the new node, and the owner of each new test and candidate path.

### F10 · low · G5's wording contradicts `relax.py`
- **What.** G5 says the mapping package imports "no engine, optimizer…" at module import, but `relax.py` uses the `Optimizer` interface.
- **Measured:** `import eta_rxncat.optimize` loads only numpy among the heavy modules.
- §5.6's list (no `geometric`, `torch`, `pyscf`, `fairchem`, `rdkit`) is the testable form.
- **Decision it forces.** Make G5 read the same as §5.6.

### F11 · low · `charge_sum_rule_holds_bool` measures the wrong sum
- **What.** It compares product charge with template + fragment, counting the charges of atoms that were deleted or dropped. With a charged leaving group, a correct graft reports `False`. It is report-only (TJ Q5 "A" honoured), but a v0.7.0 reader will take it at face value.
- **Decision it forces.** Rename or document it as "whole-input sum", or drop it.

### F12 · low · `anchors` is unused, and `GraftSpec.template` duplicates `TemplateGeometry.mapping`
- **What.**
  - The graft never reads `AtomMappingSpec.anchors`.
  - `TemplateGeometry` (`core/graph.py:52`) already carries a `mapping: AtomMappingSpec`, so v0.8.0's loader will see two sources for the same surgery.
- **Decision it forces.**
  - Say that `anchors` is ignored, or reject it if non-empty.
  - State which source wins when the graph runs.

### F13 · low · The degeneracy rule is ill-posed
- **What.** "Top two eigenvalues coincide within 1e-12 relative" divides by roughly zero when all points coincide. It is also far too tight to catch near-collinear sets, which then give a rotation driven by noise.
- **Decision it forces.** An absolute-plus-relative rule, or a rank and condition test on the centred point sets.

### F14 · low · No slice owns the version bump
- **What.** `tests/unit/test_package.py:20` asserts `__version__ == "0.3.0"`, and nothing in §5.3 or §5.11 moves it to 0.4.0. v0.3.0 did this in its verdict slice.
- **Decision it forces.** Assign the bump to a slice.

### F15 · low · The error family is inconsistent
- **What.** `AtomMappingSpec.check_atom_count` raises `ValueError`, but §5.4.3 promises `GraftInputError` for out-of-range indices.
- **Decision it forces.** `graft()` wraps the check (`raise GraftInputError(...) from err`), and a test pins that.

---

## Part B: Per-section analysis

### 1. Introduction & Goals Analysis
- **Clarifying Questions:**
  - G3: which part of the mapper's output does it test? (F2)
  - G4: does "converges" include "keeps TS1b_n's connectivity"? (F2)
  - G2: is the 1e-10 Å bound absolute or relative to the RMSD? (F6)
- **What-If Scenarios:**
  - The rotation is applied as R instead of Rᵀ to the appended atoms. G1 passes (kept atoms are bitwise), G3 passes (core atoms are template atoms), and only the hand-built CH3Cl → CH3F unit test stands between the bug and TJ.
  - Pre-relaxation moves an H onto Cp: G4 passes.
- **Points for Improvement:** F2, F6, F10.

### 2. Confidence Mandate Analysis
- **Clarifying Questions:** Is H-M2 really "not a question", when its cause decides the clash contract of slice 04 and the acceptance of slice 06? (F1)
- **What-If Scenarios:** The architect's "minimum 1.078 Å" is read as "no clash" by every later seat. It is a C–H bond length.
- **Points for Improvement:** F1. Record the 1.12 Å contacts as a host fact, and score 9/10 only once F1–F3 are settled.

### 3. Scope Analysis
- **Clarifying Questions:**
  - Item 1's hash correction (F4).
  - Who reconciles PD-008 against the PRDs/ plan, which still lists enumeration at v0.7.0 (PR #14)? The draft says "the lead"; the PRDs/ plan is read-only and authoritative (Q1 "A").
- **What-If Scenarios:** US-001 is built as written: PLAN_DISCREPANCIES row 28 becomes wrong and passes audit.
- **Points for Improvement:** F4. Out-of-scope is specific and observable: no enumeration, multi-site, P-RFO, MCS or YAML loading. Sound.

### 4. User Stories Analysis
- **Clarifying Questions:**
  - US-003: the mirror-image test set and tolerance (F6).
  - US-006: the clash definition (F1).
  - US-007: the guard and its error (F8).
  - US-008: the map's provenance (F3).
- **What-If Scenarios:**
  - US-006 with the default 0.5 Å passes M1 with two 1.12 Å clashes.
  - US-008's "formula and atom count equal" is true by construction (15 + 6 = 21).
- **Points for Improvement:**
  - F1, F2, F3, F6, F8.
  - US-004's "Tests … on M1" overlaps US-008. One owner per check avoids the double-claim v0.3.0 had to unwind.

### 5. Technical Specifications Analysis
- **Clarifying Questions:**
  - §5.4.2 uses `NonNegativeFiniteFloat`, which core does not have. (`PositiveFiniteFloat` and `NonNegativeInt` exist in `core/models.py:37–38`.)
  - Is `GraftResult` in `core/mapping_models.py` too? §5.4.1 names the file; §5.4.2 says only "(core)".
  - §5.5.3 `core_rmsd_angstrom` superposes. Does the relaxed-candidate "heavy-atom RMSD ≤ 0.01 Å" regression superpose too?
- **What-If Scenarios:**
  - A seat reads §5.2's ownership claim and leaves the new fixture unmapped (F5, F9).
  - geomeTRIC hits `maxiter` on all three ladder steps under UMA: about 900 GPU calls while another rig runs (F7).
- **Points for Improvement:** F5, F7, F9, F11–F13, F15. The blast radius, derived by reading the graph (not from the updater), is under Part C.

### 6. Negative Constraints Analysis
**Each existing constraint, tested:**
- Clean-room (DO NOT open nMap): specific and observable. Sound.
- "DO NOT move, round or recompute kept template coordinates": observable (bitwise test). Sound.
- "DO NOT allow a reflection": observable (det = +1 test). Sound.
- "DO NOT change `thermo/` … `optimize/`": sound. But it rules out the only in-library home for a runtime bound (F7), so that bound has to sit at the test level.
- "DO NOT run TJ's builder script inside the repo": **loophole**. It still allows running it in scratch, which the draft did. v0.3.0 never executed it (F5).
- "DO NOT loosen a TJ bound": sound. It does not cover architect-set bounds (1e-8 Å, 1e-10 Å, 0.5 Å), which F6 and F8 show are fragile.

**Missing constraints (proposed for the resolver):**
- N1: DO NOT commit or report a graft or relaxed candidate as a TS guess without the F1 contact check result in it (definition per resolve).
- N2: DO NOT choose an atom map by minimising any RMSD the fixture gates (F3).
- N3: DO NOT execute TJ's builder script anywhere. Extract XYZ literals with `ast.literal_eval`, as v0.3.0's `SOURCES.md` does.
- N4: DO NOT import `eta_rxncat.thermo._geometry` (private) from `src/eta_rxncat/mapping/`.
- N5: DO NOT start a GPU, E2E or relaxation run without the host heavy-run check, recorded in the proof (run-record rule).
- N6: DO NOT write a second e2e5 `SOURCES.md`. One provenance register.
- N7: DO NOT edit `PLAN_DISCREPANCIES.md` plan-copy hashes (F4).

**Points for Improvement:** adopt N1–N7, or say why not.

### 7. Risks & Mitigation Analysis
- **Clarifying Questions:**
  - Risk 1, "atom map ambiguous": rated Low, but the derivation as written cannot succeed (F3).
  - Risk 3, "0.5 Å misses near-clashes": rated Low impact, but on M1 it misses a 1.12 Å H…C contact (F1).
- **What-If Scenarios:** Risk 2, drift toward a minimum, has no detection. "Reported full RMSD" detects nothing by itself (F2).
- **Points for Improvement:** re-rate risks 1 and 3, and add F7's runtime risk.

### 8. Success Metrics Analysis
- **Clarifying Questions:** Is the M1 forming-core RMSD (always 0.0498 Å once the map is fixed) a success metric for the mapper, or a re-statement of Liu's data? (F2)
- **What-If Scenarios:** Every metric is green with a relaxed product that has lost TS1b_n's topology.
- **Points for Improvement:** F2. Add the gate resolve chooses, and F14 (version string).

---

## Part C

### C1. Questions only TJ can answer (route through the lead to the operator; A/B/C/D)

**P1 (from F1, F2): what must M1 prove about the grafted CH2–CH2 bridge and its pre-relaxation?** The pure graft puts two bridge H atoms 1.12 Å from Cp carbons (Liu's TS1b_n: ≥ 2.13 Å). As drafted, nothing gates the substituent or the relaxed result.
- **A (recommended):** the pure graft records its contacts (allowed to clash). The relaxed candidates are gated on perceived connectivity equal to TS1b_n's. Full RMSDs are reported.
  Why: it catches the real failure (wrong topology) with no new numeric bound, and leaves the barrier test in v0.5.0.
- **B:** A, plus a numeric bound TJ sets on the relaxed full RMSD to TS1b_n.
- **C:** the clashing pure graft is an error, so M1 needs a different alignment set or core.
- **D:** keep the draft (report only).

**P2 (from F3): who fixes the graft → TS1b_n atom map in the fixture?**
- **A (recommended):** the team derives it by a stated rule that never minimises the gated RMSD, writes it into the provisional YAML, and TJ confirms it at Phase 3 with the candidates.
- **B:** TJ supplies it.
- **C:** derive it by rule, with no human confirmation.

### C2. Blast radius (derived by reading `architecture.yml`, not from `hypergraph_updater.py`)
- **Touched:**
  - `eta_rxncat_core`: new `core/mapping_models.py`, `core/__init__.py` exports.
  - `eta_rxncat_scaffold`: `mapping/**` glob moved, `test_package.py`, `docs/**`, README, CHANGELOG.
  - The new `eta_rxncat_mapping`.
  - `eta_rxncat_species_runner`: `tests/e2e/**`.
  - `eta_rxncat_engines`: `tests/acceptance/**` (F9).
- **Dependents walked:**
  - core → store, cli, engines, thermo, optimize, conformers, species_runner.
  - engines → optimize, conformers, species_runner.
  - `eta_rxncat_hw_probe` is not reached.
- **Data contracts:** additive only. No existing model field changes (`AtomMappingSpec`, `MolecularState`, `OptimizationResult` and `Optimizer.minimize` are reused unchanged), so no consumer breaks. The risk is mis-attributed dirtiness (F9), not broken contracts.
- **Code-graph search:** `hyper_codegraph.py search` returned `stale_index` (codebase-memory-mcp), so it was not used. I fell back to `git grep`. Consumers of `AtomMappingSpec`: `core/graph.py`, `core/__init__.py` and `tests/unit/core/test_core_mapping_thermo.py`. Consumers of `kabsch_rmsd`: thermo and its tests.

### C3. Checked and found sound
- TJ decisions honoured as written:
  - Q1 clean-room (§6, D0);
  - Q2 (b) pre-relaxation in, enumeration and Rh(I) out;
  - Q3 "B" M1 only;
  - Q4 "A" pair-list convention (D2/D3);
  - Q5 "A" explicit charge and multiplicity, sum rule reported only;
  - Q6 "A" bounds quoted exactly;
  - licence: numpy only, RDKit lazy, geomeTRIC stays in `opt-geometric`;
  - R1 "A" candidates committed, only TJ promotes.
- D2: `AtomMappingSpec` reuse fits ADR-0005 as coded. The validator enforces alignment ⊆ keep with ≥ 3 and anchors ⊆ keep; `check_atom_count` enforces the partition. M1's lists satisfy it (15 + 3 = 18 atoms).
- D3 counts verified: appended fragment atoms [1, 2, 5, 6, 7, 8], 15 + 6 = 21 atoms, TS1b_n's count.
- D1: Horn's method is sound, and leaving thermo untouched is right.
- D5: parity is already enforced by `MolecularState._check_electrons`.
- D6: freezing with `ENFORCE_THRESHOLD = 0.1` is measured at ≤ 4e-9 Å (UFF).
- D7: no caching. Non-convergence cannot pass silently, because `OptimizationResult.converged` is `Literal[True]` and failures raise `OptimizationFailedError`.
- Zip sha256 `6214b5e1…` and its 32 files verified. Plan lines 11 and 42–43 quoted correctly.
- Lore: ADR-0001 to ADR-0027 are all PROPOSED with origin `agent`, so none is binding under R23. The draft contradicts none. No REJECTED, SUPERSEDED or RETIRED node exists, so nothing is repeated from the graveyard.
- v0.3.0 lessons: R54 (unit-suffixed keys), R55 (no ordered lists compared) and R56 (real outcomes; the verdict cannot pass on pending) are designed in. R53 and R50 are not applicable (no conformer sets, no caching).

---

**Next step:** run `/hyper-resolve` on this report. Handback goes to the lead.
