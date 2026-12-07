---
id: OPR.0.10.4.8
slice: 08-dedup-pairing
mission: release-0.10.4
status: done
stage: wip
verified: "2026-12-07 against scaffold (hyper_scope slice create)"
created: "2026-12-07"
intent: "Build ADR-0098's exact graph-consistent pairing (HNA from the TJ-approved pseudocode only; proper rotations, all atoms, deterministic starts, fail-safe singleton guard) as an unwired pure module, prove it on NHC, Ru, a designed large OH rotamer pair and the metal hard cases (licence-checked route per case, plus int4atrans), measure D, B and B_H by TJ's rules and its cost against M-6c, and write the offline before/after body TJ approves the ADR on."
depends_on: [OPR.0.10.4.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audited
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/pairing.py, "tests/unit/conformers/**", "tests/oracle/**", "docs/prd/v0.10.4/**", CHANGELOG.md, pyproject.toml, uv.lock]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The exact graph-consistent pairing (HNA), its fail-safe guard, the hard cases, the measured D, B and B_H, and the offline before/after for TJ's approval

`depends_on`: [OPR.0.10.4.5]. Node: `eta_rxncat_conformers`.
CPU only; the only engine use is any stated xtb generation job, run through the line.
Settled by resolve 12-07 after the red team (F1–F18) and TJ's Q-RT answers (all four as recommended).

## Intent

Build the ADR's comparison as one pure, tested module. **It is not wired into any dedup site** (slice 09).

- **Prove it** on:
  - NHC;
  - Ru;
  - a designed large-molecule OH rotamer pair;
  - the metal hard cases (η5-Cp, η2-alkene, metal hydride, agostic C–H), plus the shipped int4atrans.
- **Measure D, B and B_H** by TJ's rules.
- **Compare against test-only oracles** (spyrmsd; the iRMSD and molalign binaries, CLI only), giving an agreement/disagreement table. It is evidence, not a gate (amended 12-07).
- **Produce the offline before/after body** that goes to TJ with the ADR. At this slice's PASS the lead opens TJ's approval row (lead ruling F5); slice 09 starts only when the ADR is CANON.

## Context the builder needs (re-derived by resolve at `99a26f8`)

**Rulings**
- TJ, 12-07: 12:28Z (the DO); 12:12Z, 12:15Z, 12:17Z; Q-D1 A, Q-D3 B, Q-D4 B-then-A, Q-D5 A; Q-RT1 B (fail-safe singletons), Q-RT2 A (no parity), Q-RT3 keep midpoint + `in_gap`, Q-RT4 keep B-then-A + int4atrans.
- TJ's licence hard rule, 12-07 12:39Z.
- Lead, 12-07: parent-locked pairing becomes a requirement (12:35Z), which HNA meets by construction; the conformsd input (12:50Z); F5 (12:51Z). These are the rows' creation times.

**Clean room and licences (hard rules).** Read a licence before any third-party code or data, and record every check.
- **May use:**
  - the HNA pseudocode PDF, `conformsd-JCTC2026-SI3-pseudocode.pdf` (sha256 `d639834a…`), in the rig's dedup-research drafts. Its path is given in the lead's conformsd input of 12-07 12:50Z; ask the lead if it is not at hand. TJ: "Yes, PDF only (Rec)";
  - the conformsd paper text, for the method only (ACS, not open access; open preprint DOI 10.26434/chemrxiv.10002011/v8; ChemRxiv DOIs carry the version, and Crossref links v1, v2 and v6–v8 to the article as its preprint, checked 12-07);
  - the Pracht 2025 paper.
- **Never read:**
  - `qcuaeh/molalignlib` / conformsd (GPL-3.0), including any copy, the packages and SI 001;
  - `pprcht/irmsd` and CREST source (LGPL-3.0-or-later);
  - FlashRMSD (no licence);
  - Molcomp's code (*Adv. Theory Simul.* 2026, DOI 10.1002/adts.70604). It is GPL per TJ (12-07: "Molcomp paper (2026) and code is also GNU"); the advisor could not find the repo. Its paper text may be read for the method only (MaxDist/MaxTors). Record it in the licence log with TJ as the source;
  - Eta_Scripts/nMap and TJ's thesis code.

  Running the CREST **binary** is not reading its source.
- **The exact reference inside eta's own tests** is eta's `permutations_and_atoms` + `min_rmsds` (`conformers/_rmsd.py` ~89, ~215).
- **Test-only oracles (amended 12-07, TJ's DO ~13:00Z).** TJ: "Ok let's go with that plan for now. If it doesn't work out then we will restart and prioritize cleanroom." These are evidence, not a gate; see item 8. This reverses the F15 settle on TJ's word.
  - **spyrmsd (MIT):** a dev/test dependency only. Seats may read it.
  - **iRMSD (LGPL-3.0) and molalign/conformsd (GPL-3.0):** run as external pinned binaries, CLI only, like CREST.

**Code that stays.** `_rmsd.py`'s automorphism tables and chunked `min_rmsds` serve the mirror/degeneracy check and thermo. This slice adds a module and changes no caller.

**The reference graph.** Sampler (`conformers/ts_sampler.py` ~663) and ensemble (`orchestrator/ts_ensemble.py` ~852-853) build it differently today. The sampler drops forming pairs from `perceive_bonds(seed_final)`; the ensemble uses `seed_bonds = perceive_bonds(seed_final)` as perceived. The ADR's graph is `perceive_bonds(seed_final)` ∪ forming pairs, for both. This slice's functions take the graph as an argument.

**Perceiver.** `mapping/report.perceive_bonds`: a pair is bonded when closer than the covalent-radius sum + 0.45 Å; H takes one bond, to its nearest atom (`:22-23`). No uncertainty band exists in the tree.

**Prototype.** Resolve's `measurements/pairing_proto.py` (unconstrained Hungarian) and `saddle_graph_rerun.py` (saddle graph + forming) are evidence, not code to copy. They give 76 / 17 / 24 / 13 kept and 0.54 Å as the largest duplicate move, with 178/354 Ru mappings non-automorphic without a graph constraint.

## 1. The Confidence Mandate

**Score: 9/10.**
- The pseudocode is complete for S1–S3 and the outer loop (Figure S1).
- The prototype measured the data D needs.
- Every red-team ambiguity has a stated rule.

**Residual:** HNA's cost on the largest shipped classes, measured here against a stated reference rather than assumed.

## Mini-requirements

1. **`conformers/pairing.py`** (new, MIT, pure, type-checked, no module-level state). It implements ADR Decision 2 from the PDF:
   - `PairingGraph.build(symbols, bonds)`:
     - the S1 refined partition;
     - the S2 assignment tree;
     - built once and reusable across pairs.
   - `pair_rmsd(graph, reference_xyz, other_xyz) → PairResult`:
     - returns `rmsd`, `max_displacement`, `moved_atom`, `mapping`, `start`, `iterations`, `capped`;
     - S3 exact assignment per orientation, with the Figure S1 align/assign loop;
     - deterministic starts: the identity, the 4 inertia sign sets, and the 90° extras when two moments are within 1 %;
     - the identity is always a candidate;
     - a cap of 50 returns the best-seen mapping;
     - the returned mapping is asserted to be an automorphism.
   - `same_structure(result, rmsd_max, displacement_max, operator)`.
   - `uncertain_atoms(symbols, xyz, bonds, B, B_H) → UncertainAtoms` and its use: uncertain atoms become singleton parts (Q-RT1 B), each event recorded.
   - **No parity restriction** (Q-RT2 A).
   - `scipy` is already a runtime dependency; confirm it in `pyproject.toml`. **No new dependency.**
2. **Correctness tests** (`tests/unit/conformers/test_pairing.py`). Each mutation test is built so that exactly one mechanism catches it (F7).
   - **Basics:** identical → 0; rigid motion → 0; a mirror image is not matched (proper only).
   - **Symmetric groups:**
     - a methyl rotated 120° → 0;
     - a t-Bu rotated → 0, and no H is ever mapped across methyls (assert on the mapping);
     - an η5-Cp ring rotated 72° → 0, with each C–H moving together;
     - a phenyl / mesityl ring flip → 0, with ortho and meta consistent.
   - **Diastereotopic CH2:** on a chiral molecule, swapping the two H is the same point set → 0. This test records why no parity exists.
   - **Exactness:** on molecules under the cap, `pair_rmsd` equals eta's exact automorphism minimum (`permutations_and_atoms` + `min_rmsds`) after a common fit, within 1e-9, on at least 5 random rotor states each (ethane, t-butanol, toluene, a Cp-metal model).
   - **Multi-start:** a constructed case where the identity start converges to a higher local minimum and an inertia start finds the global one.
   - **Count first:** the guard is never built for one structure.
3. **Hard cases** (`tests/unit/conformers/data/pairing/`, each with a SOURCES entry).
   - **Route per case, licence first (TJ Q-D4 "B, if that fails A"; Q-RT4 keep). The **first task** of the slice is the licence and terms checks; the fallback is a defined path, never a stop.
     - **B:** a published benchmark set (TMCONF40, the conformsd set), used only after its source **and** terms are verified permissive under TJ's rule. The terms cover data: check them before downloading or reading. The conformsd SI 002 data is HELD by the lead until licence evidence is shown.
     - **A (fallback, per case):** a structure built with the method recorded. Constructed from stated geometry, or xtb 6.8.0 GFN2-optimised through the line, labelled "generated". TJ's Ir Cp*/hydride SI may be used only if its licence is verified.
     - SOURCES records, per case, the route, why the earlier route failed, and the licence evidence.
   - **The cases:**
     - **OH rotamer pair (F9):** one OH H moves d (≈ 1.59 Å for a 120° step; record the step). The molecule is big enough that the pair's all-atom RMSD, as measured, is < 0.125 Å, so N > (d/0.125)², 163 atoms or more for 120°. Record N, the RMSD and the max displacement. The test shows that RMSD alone merges the pair and the displacement check keeps it apart.
     - **η5-Cp:** the 5 ring C form one part when all M–C bonds are perceived. Uncertain M–C contacts make singletons and the result is recorded.
     - **η2-alkene; metal hydride** (M–H is its own part).
     - **Agostic C–H:** the H nearest/second-nearest gap rule fires below 2·B_H.
     - **int4atrans** (shipped, sources cleared): Ru0–H79 is 2.215 Å against a 2.22 Å cutoff.
   - Each test asserts the partition, the guard behaviour and one same/different verdict.
4. **Measure B and B_H** (Q-D5 A, sharpened by F1).
   - **B:** the largest |d_member − d_reference| over every non-H pair that is bonded (by the perceiver's cutoff) in at least one member or in the reference. Measured across each stored block against its reference: resolve's M-1 Ru TS_cis/TS_trans starts against the promoted UMA saddles; M-6 NHC TS5RR and CPA TS-1-major against theirs.
   - **B_H:** the same over H-to-heavy pairs.
   - Record the value, the source rows (pair, block, min/max) and the rule in `pairing.py`'s docstring and the proof.
   - Report which shipped-seed atoms the guard marks at these values (the Ru seeds: F1's list).
   - The slice 03 SI → eta contact changes are reported alongside for context only.
   - Tests: a pair just inside B is marked and one just outside is not; the same for the H gap.
5. **Measure D** (Q-D1 A; Q-RT3 keep, plus `in_gap`).
   - (i) The largest-displacement distribution of every pair with all-atom RMSD < 0.125 Å on the four stored blocks, by sha256 from the mission NOTES. Use the implemented function, on the reference graph (saddle + forming).
   - (ii) The smallest largest-displacement among the real distinct pairs in the hard cases, the OH pair included.
   - D = the midpoint of [max (i), min (ii)].
   - Record both ends and D, plus the methyl worst-cyclic-mismatch geometry (2·r·sin 30° ≈ 1.03 Å), so TJ sees how close D sits to it.
   - Define `in_gap` = max_displacement > max (i).
6. **Measure bias and cost.**
   - Kept counts and RMSD: the implemented function against the prototype's unconstrained variant on (i), listing every same/different flip.
   - Non-automorphic mappings: implemented = 0 (asserted); the prototype gave 178/354 on Ru.
   - ms per pair, tree size (leaves per branch) and peak RSS per block.
   - CPA's 95-start greedy pre-dedup, wall and RSS, against M-6c (1,987 s, 10,351 MB) and slice 04's chunked re-measure.
7. **Offline before/after for TJ's approval** (`docs/prd/v0.10.4/DEDUP_BODY_08.md`, handed to the lead at PASS).
   - **Before:** today's code, replayed offline with eta's `permutations_atoms_basis` + `min_rmsds` as they stand in this slice's tree, on the four stored blocks.
   - **After:** the implemented function.
   - Per block:
     - kept counts and the first ten kept;
     - every merge that differs between before and after, with RMSD, max displacement and the moved atom;
     - how many before-merges differ only in a non-equivalent H;
     - cost.
   - **NHC TS5RR's kept count, after against 45 under ADR-0096, shown prominently (TJ).**
   - Also: D, B and B_H with their ends; every singleton-class (guard) event, with its RT ln k bound; the hard-case verdicts; one plain sentence on released numbers (none moves).
   - The advisor builds the page from it.
   - It includes item 8's oracle table.
8. **Test-only oracle comparison** (amended 12-07, TJ's DO ~13:00Z: "done = agreement/disagreement table on the before/after page").

   **Where the work lands.** This slice owns the harness, the spyrmsd exact checks, and the oracle table on the stored blocks and the hard cases; that table is in `DEDUP_BODY_08.md`, the page TJ approves ADR-0098 on. Slice 06 re-runs the same harness on its real after-run ensembles for the Phase 3 page.

   The table is **evidence, not a gate**. The release gate stays on eta's own tests.

   **Licence first** (TJ's rule). Record each check in the licence log: package or binary, version, licence, where read, date.

   - **spyrmsd** (MIT): a `[dependency-groups] dev` entry, pinned.
     - Never a runtime dependency, and never imported by `src/`.
     - Use the networkx backend only (BSD-3). graph-tool (LGPL) is never installed (red team F15).
     - Check the licence of each dependency it pulls in.
     - In `uv.lock`, only the new dev packages may change. Any changed runtime pin is stop-and-report (`uv run --no-sync` always).
     - It is the exact symmetry-corrected reference on small molecules whose automorphism count is ≤ 5,000 (the stated cap).
   - **iRMSD** (`pprcht/irmsd`, LGPL-3.0-or-later) and **molalign/conformsd** (`qcuaeh/molalignlib`, GPL-3.0):
     - Each is an external binary, like CREST 3.0.2: pinned version, sha256-verified, path in an env var (`ETA_RXNCAT_IRMSD`, `ETA_RXNCAT_MOLALIGN`), installed under the user's eta-rxncat data directory.
     - **Pre-built binaries only** (a conda-forge package or a release asset). **No pip install, no build from source.**
     - If any source lands on disk, nobody opens it. Seats use only `--help`, the published docs and program output.
     - **A crash is recorded and skipped, never debugged** (tracebacks show source).
   - **Harness** (`tests/oracle/`):
     - a new default-skipped marker `oracle`, added to `[tool.pytest.ini_options]` markers and to the `addopts` exclusion, like `crest`;
     - each oracle test skips cleanly when its env var or package is absent;
     - outside the wheel (tests are not packaged; confirm);
     - heavy runs go through `hacf-host.py job run`.
   - **Per set:** the four stored blocks (NHC TS5RR, CPA TS-1-major, Ru TS_cis/TS_trans), the large-molecule OH pair and the metal hard cases. Per oracle:
     - RMSD agreement and disagreement (eta's `pair_rmsd` against the oracle, the same pairs);
     - same/different agreement at 0.125 Å (eta also applies D; say when D alone decides);
     - every disagreement, with its cause as far as outputs show (oracle symmetry handling, reflection allowed, H treatment, a different graph);
     - each case an oracle cannot run, and why (metals, size, crash, timeout).
   - **Moved pins (pre-ruled):** the `pyproject.toml` markers and `addopts` line, the dev group and `uv.lock`. Any existing test that pins them is listed with its old and new value.
   - **The stop rule:**
     - **Trigger:** no pre-built binary exists at a pinned version; or an oracle cannot be run usefully on these sets (e.g. it refuses every metal case or every 100+ atom case); or the papers do not specify behaviour eta needs.
     - **Then:** the builder **stops and reports to the lead with the evidence**. It never works around this by reading code. The lead relays to the advisor; TJ may restart under a two-machine clean room.
     - One crashed case, recorded and skipped, is not a stop.

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`.
- [x] **Licence and terms checks first** (benchmark sets, any SI), recorded. Choose the route per case.
- [x] `pairing.py`, following the PDF, plus the correctness tests.
- [x] Hard cases and their tests; B and B_H; D; bias and cost.
- [x] Oracle setup (item 8): licence checks; spyrmsd dev pin; the two pinned binaries, sha256-verified (or stop and report); the `oracle` marker; the harness.
- [x] Oracle runs on the stored blocks and the hard cases (heavy runs through the line); the agreement table.
- [x] `DEDUP_BODY_08.md`, with the oracle table.
- [x] CHANGELOG `### Added`, citing Pracht 2025, Vásquez-Pérez 2026 and Kabsch 1976. Cite scipy only with a Crossref-verified DOI.
- [x] Scrub; suites through the line; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** wire into any dedup site, or delete ADR-0096 code (slice 09, after CANON).
- **DO NOT** read any code or data before its licence. Never read the sources named above (iRMSD, CREST, molalignlib/conformsd, FlashRMSD, Molcomp, nMap).
- **DO NOT** pick D, B or B_H: compute them by the rules.
- **DO NOT** add a runtime dependency. spyrmsd is dev-only and never imported by `src/`. **DO NOT** change 0.125.
- **DO NOT** pip-install or build iRMSD or molalign, open any of their files other than `--help` and program output, or debug a crash.
- **DO NOT** gate anything on an oracle.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`.

## Proof contract

- [ ] **Licence log:** item, licence/terms, where read, date, code opened (yes/no). Record that the GPL and LGPL sources were never read.
- [ ] Tests with their commands and exits. Per hard case: the route and why.
- [ ] **Mutations** (auditor, in a worktree), each caught by exactly one test:
  - S3 replaced by per-part Hungarian → the t-Bu cross-methyl test and the automorphism assertion fail;
  - refinement step skipped → the ring-flip test fails;
  - single start → the multi-start test fails;
  - reflection allowed → the mirror test fails;
  - displacement check dropped → the OH test fails;
  - guard skipped → the near-cutoff test fails;
  - count check after guard → the one-structure test fails.
- [ ] D, B, B_H: data, rule, both ends, scripts' sha256. The bias table. Cost against M-6c. The body's path and sha256.
- [ ] Oracles:
  - each binary's source (conda-forge package or release asset), version and sha256, and its env var;
  - spyrmsd's version and its backend;
  - the `oracle` marker run's command and exit;
  - the agreement table per set and oracle, with every disagreement and every case that could not run;
  - any crash recorded with its exit (not debugged);
  - the default suite's count with the marker skipped.
- [ ] ruff, the format oracle, mypy, full pytest (through the line), the scrub: each with its command and exit.

## Source material

- ADR-0098, the new dedup ADR (PROPOSED, this compile).
- ADR-0044, ADR-0095, ADR-0096 (CANON); ADR-0083, ADR-0092 (PROPOSED).
- The mission NOTES "Dedup redesign (12-07)": the settlement and resolve's measurements with sha256.
- The HNA pseudocode PDF (path above).
- `conformers/_rmsd.py`, `mapping/report.py`, `orchestrator/ts_ensemble.py`, `conformers/ts_sampler.py`.

## Intent visual

N/A. This is a non-visual slice; the page is the advisor's, built from `DEDUP_BODY_08.md`.

## Status

- compiled

## Dependencies

- OPR.0.10.4.5 (the ensemble plans and records exist; the stored blocks are cited by sha256 from the NOTES).
