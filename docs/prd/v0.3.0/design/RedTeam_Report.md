# Red Team Report: Eta-RxnCat v0.3.0 (Conformers, GS optimization, qRRHO thermochemistry, Boltzmann; HF1–2)

- **Seat:** `<seat>`. **Row:** `<queue-item>`. **Date:** 2026-11-23.
- **Draft judged:** `spec/active/Draft_PRD.md`, sha256 `45bcec7f609547bac8cf1fe18851c41ca1e8e148613067b3edc29cd8aad2d48d` (672 lines).
- **Repo state:** branch `main` at `6523be1` (v0.2.0 released). Installed stack in `.venv`: geomeTRIC 1.1.1, RDKit 2026.9.2, numpy 2.5.5; xtb 6.8.0 at `~/.local/share/eta-rxncat/xtb/6.8.0/stage/bin/xtb`.
- **For:** `/hyper-resolve`. Resolve triages these findings into the v0.3.0 mission and slices. TJ's decisions Q1–Q5 are taken as given. Findings challenge the design around them, not the decisions.
- **Method:** I read the artifacts only: the draft, the code, `architecture.yml`, AGENTS.md and the lore. Every "measured" claim below was run in a scratch directory under `$TMPDIR`, which is now removed.
  - I did not run `hypergraph_updater.py`.
  - The ledger impact uses the read-only `hyper_ledger.py impact`.
  - `hyper_codegraph.py search` reports `backend: none`, so I used globs and grep instead.
- **Binding lore (R23):** ADR-0001…ADR-0022 are all `PROPOSED`, `origin: agent`, and no CANON node exists. No lore node binds this report. Findings still cite the ADRs they rest on.

---

## Part A: Severity ledger

| # | Severity | Finding | Section |
|---|---|---|---|
| F1 | high | `engines.units` holds only Bohr, eV and kcal/mol. The h, k_B, c, N_A, amu and R the draft says to reuse do not exist, and adding them would change an engine file, which §6 forbids. | §5.5.1, §6 |
| F2 | high | geomeTRIC's `fileConfig` closes the host's log handlers. The draft's snapshot/restore cannot undo that, and its test cannot see it (measured). | §5.5.5, US-007 |
| F3 | high | Mirror degeneracy is lost. The 0.5 Å heavy-atom pre-dedup merges g⁺/g⁻ before optimization (measured), so a "found pair" rule gives the gauche conformer g = 1. | D3, §5.5.6, US-009 |
| F4 | high | Phase-3 ordering. Slice 08 cannot pass until TJ promotes and supplies references, yet §5.3 schedules TJ's review after slice 08. The audit also can't read candidates. | §5.3, §5.4.9, §8 |
| F5 | high | The P0 optimizer and conformer tests (US-007/008/009) never run in the required checks. `.venv` loses geometric, and the new marker is deselected by default. | §5.6, §5.7 |
| F6 | high | The HF1 accuracy quantity is undefined with respect to degeneracy. Per-conformer and class ΔG(g − a) differ by RT ln 2 = 0.411 kcal/mol against a 0.5 kcal/mol bound. | §5.4.10, §5.7 |
| F7 | medium | The `conformer_search` stage has no defined payload, engine call or "ranking". The counting source is inconsistent (G3 vs US-010). | §5.4.7, G3, US-010 |
| F8 | medium | Automorphism enumeration with H. RDKit truncates silently at 1000 matches by default (measured), and the 100 000 cap raises on ordinary molecules (t-Bu, hexamethylethane). | D4 |
| F9 | medium | σ and g can flip with geometry tolerance. Regression doesn't check them exactly, and the linearity test (1e-8 relative moment) misclassifies near-linear optimized molecules. | D4, §5.5.1, §5.7 |
| F10 | medium | H5 "3 reruns" measures nothing on deterministic engines (xtb is bit-stable, measured) and on cache hits. It doesn't test the variation the G bound depends on. | §5.7, H5 |
| F11 | medium | The blast radius was measured on the starter's file names. The real file list reaches `eta_rxncat_engines` (through `tests/acceptance/**`). Scaffold is at 1991/2000 characters, core at 1977, and engines at 1953, not 1922. | §5.2, §5.11 |
| F12 | medium | The zip sha256 in the draft (`ad092dff…`) is not the zip's (`eaa9638d…`). | Inputs, US-001 |
| F13 | medium | HF2 ΔG_solv is undefined for the UMA recipe, and the PySCF check can't give a ΔG_solv in one call. The ALPB state is not named. | US-012, §5.8 |
| F14 | low | The uv lock diff is more than "the moved marker": networkx and six also leave base. That would trip a spurious stop-and-report. | §5.6, §7 |
| F15 | low | Thermochemistry definitions have gaps: E_vib with or without ZPE, the free-rotor S formula, ν = 0, N = 1, units of "0.1 Å mass-weighted". D4's 1.06 kcal/mol figure is wrong. | §5.5.3, §5.5.5, D4 |
| F16 | low | Isotope labels in a SMILES (`[2H]`) are silently dropped, because masses come from symbols. | §5.5.3, D2 |
| F17 | low | The commit policy for candidate outputs is undefined. `tests/candidate_outputs/` isn't gitignored, and a committed file can't hold its own commit sha. | §5.4.8, §5.11 |
| F18 | low | Small contract slips: `created_at` vs `created_at_utc`; how the imag-mode push re-optimization is keyed; the record-matching rule for weight regression. | US-010, §5.5.5, §5.7 |
| F19 | low | The header is stale: it says the base is pending a fast-forward, but main is at 6523be1 and tagged. `hyper_spec.py lint` gives 4 errors (expected for a draft; resolve must add them). | Header |
| F20 | low | The PySCF stage is written as "C-PCM(toluene)". The real stage is `solvation.model: pcm` with option `pcm_method: C-PCM`. | US-012, §5.8 |

Totals: 0 blocker, 6 high, 7 medium, 7 low. Everything here can be fixed in resolve without TJ, except the two Part C questions.

---

## Part B: Per-section analysis

### Header, Inputs and TJ decisions: Analysis
- **Clarifying Questions:**
  - **F12.** The draft gives the zip as sha256 `ad092dff7de6f437…`, but `sha256sum PRDs/Eta-RxnCat-v0.3.0.zip` gives `eaa9638d7d77ad0dc8c51fb4ef749b7a1d08b28dd106ca5ae7312ab6a1ddb401`. `git show HEAD:PRDs/Eta-RxnCat-v0.3.0.zip | sha256sum` gives the same, and the only commit touching the file is `b83d38d`, the initial commit. Which artifact did the draft hash? `unzip -Z1` lists 30 files, which matches US-001.
  - **F19.** The base line says "v0.2.0 at `6523be1` (`feature/eta-rxncat-v0.2.0`), PENDING … fast-forwarding main". `git branch --show-current` is `main` at `6523be1`, and the lead's row says v0.1.0 and v0.2.0 are tagged. Resolve should state the base as main@6523be1.
- **What-If Scenarios:**
  - A builder following "verify inputs by sha" stops at slice 01 on F12, or worse, re-downloads a "correct" zip.
- **Points for Improvement:**
  - Fix the sha.
  - **On the title and headings** (the lead asked me to judge this): `hyper_spec.py lint spec/active/Draft_PRD.md` reports `dot_id_invalid`, `heading_missing '## Intent'`, `'## Slices'` and `'## Status'`. These are mission-level headings that resolve writes when it compiles `missions/release-0.3.0/SPEC.md`, under AGENTS.md "`# SuperPRD: <Feature>`, `## Intent` … `## Slices` (generated), `## Status`". The frontmatter `intent:` is present.
  - So the draft's "Draft PRD:" title and missing headings don't matter, provided resolve:
    - writes `# SuperPRD:`, `## Intent` (from the frontmatter), `## Slices` and `## Status`;
    - runs the lint to exit 0 on the compiled mission.

### 1. Introduction & Goals: Analysis
- **Clarifying Questions:**
  - G3 says engine calls are "counted from the store". US-010 says "counted by a counting engine wrapper". These are different instruments, so which one is the proof (F7)?
  - G4 says "HF1 and HF2 pass regression against the outputs TJ promoted". If TJ promotes the candidates the same commit produced, regression only checks the same code on the same host against itself (F4, F10). Is the intended meaning "the bounds hold for every later commit"?
- **What-If Scenarios:**
  - G5 is met, but `GeometricOptimizer()` works in the `gpu`, `mlip-mace` and `mlip-uma` envs without the extra. geomeTRIC is transitive there through `gpu4pyscf-cuda12x`; `uv.lock` line 933 lists it, and CI syncs those profiles `--extra gpu`. So "optional" holds only in base. That's fine, but say it, so nobody writes a test asserting `OptimizerUnavailableError` in those envs.
- **Points for Improvement:**
  - Name one counting source (F7).
  - Restate G4 as a reproducibility gate (F10).

### 2. Confidence Mandate: Analysis
- **Clarifying Questions:**
  - "No questions remain for TJ" is not quite true. The reference-values request (`cc83f02a…`) must tell TJ what kind of quantity to supply, per conformer or including degeneracy (F6), and that is TJ's to confirm. The candidate-output commit policy (F17) is also TJ's (Phase 3). Both are in Part C.
- **What-If Scenarios:**
  - TJ supplies a literature gauche − anti ΔH (≈0.6–0.7 kcal/mol, per conformer). The code compares it against a class ΔG that includes −RT ln 2. The 0.41 kcal/mol offset uses up 82% of the 0.5 bound before the model contributes any error.
- **Points for Improvement:**
  - Lower the score until F1–F6 are folded in.
  - Settle the format definitions (F6) before the data request is answered.

### 3. Scope: Analysis
- **Clarifying Questions:**
  - In-scope item 7 says "geomeTRIC leaves `[project].dependencies`". Its locked dependencies `networkx` (3.7) and `six` are used by nothing else in base; `six`'s only dependent in `uv.lock` is geomeTRIC, and networkx's are geomeTRIC and torch. So base loses three packages, not one (F14).
- **What-If Scenarios:**
  - The out-of-scope "store `open_timeout_s=inf` carry-forward" is right. `ArtifactStore.__init__` defaults to `open_timeout_s: float = 5.0` (`store/artifact_store.py:80`), so the runner passing a finite value is the default anyway.
- **Points for Improvement:**
  - Scope item 2 should list the CODATA constants module that F1 needs.

### 4. User Stories: Analysis
- **Clarifying Questions:**
  - **US-007.** "The root logger's handlers and level are unchanged afterwards (tested)." That test passes while the host's handler is dead (F2).
  - **US-009.** It offers "anti, g⁺ and g⁻ as distinct records, *or* anti plus one gauche with g = 2". §5.5.6 step 7 always merges mirror pairs, so the first alternative can't occur. With the specified pre-dedup, the second can only occur if g is assigned by the conformer's chirality, which the draft doesn't say (F3). One outcome must be specified.
  - **US-010.** "same keys, same `created_at`": the store column is `created_at_utc` (`artifact_store.py:37`, F18).
  - **US-012.** "C-PCM(toluene) … at `pbe0/def2-svp` … as a mechanism check" plus the "ΔG_solv per species" in §5.4.8: which species, and from which pair of calls (F13)?
  - **US-005.** "A linear molecule's thermal energy is 5/2 RT (translation + rotation)" is true of E_trans + E_rot only; the full thermal energy includes vibration. The criterion should say what it means.
- **What-If Scenarios:**
  - US-004 passes on idealized geometries, while σ on the optimizer's own output differs (F9).
- **Points for Improvement:**
  - Each P0 story whose test is marker-deselected must name the env and command that runs it (F5).

### 5.1 Architecture and trade-offs (D1–D7): Analysis
- **Clarifying Questions:**
  - **D1/§5.5.1 (F1).** "Conversions use the CODATA 2018 constants already in `engines.units` (re-exported from `thermo`, not duplicated)." `src/eta_rxncat/engines/units.py` defines only `BOHR_ANGSTROM`, `HARTREE_EV` and `HARTREE_KCAL_MOL`, plus conversions; it has no h, k_B, c, N_A, amu or R. Thermochemistry can't be written from it.
    - Adding them there is an engine-file change, which §6 forbids ("DO NOT change any engine file … Stop and report"). Slice 03 would stop on its first file.
    - Where do the constants live: `core/units.py`, `thermo/constants.py`, or an allowed edit to `engines/units.py` that touches the engines node?
  - **D3.** "Host fact H3: RDKit's built-in pruning … loses the g⁺/g⁻ factor." I measured the same loss with the draft's own pre-dedup (F3). RDKit's pruning doesn't reflect; the merge comes from the 0.5 Å heavy-atom threshold, and the draft keeps that threshold in step 2 of §5.5.6.
  - **D4.** "a wrong σ moves G by RT ln σ (1.06 kcal/mol for ethylene, σ = 4)". RT ln 4 at 298.15 K is 0.821 kcal/mol; 1.06 is RT ln 6. The argument still holds (F15).
  - **D7.** "the energy that enters G is the energy of the stage the user names." For `energy_source: single_point`, the SP must be on the same geometry as the frequency stage. Is that validated?
- **What-If Scenarios:**
  - D4 with H in the automorphisms: a ligand with three t-Bu groups has at least 162³ graph automorphisms, so σ raises `ThermoInputError` (F8). Not a v0.3.0 fixture, but D4 is a core algorithm that v0.4.0+ will inherit.
- **Points for Improvement:**
  - **F1:** put CODATA 2018 constants (h, k_B, c, N_A, amu→kg, R, cal = 4.184 J) in a non-engine module. Add a tier-D test that the shared ones derive the values in `engines.units` (for example HARTREE_KCAL_MOL from Eh·N_A/4184) within 1e-12 relative, so there is one source of truth without touching the engines node.

### 5.2 Blast radius: Analysis
- **Clarifying Questions (F11):**
  - The impact command measured `core/thermo.py`, `conformers/ensemble.py` and `optimize/gs_optimizer.py`, the starter's file names, which §5.11 never creates. I ran `hyper_ledger.py impact` on the §5.11 files and got:
    - `nodes: [eta_rxncat_cli, eta_rxncat_core, eta_rxncat_engines, eta_rxncat_scaffold]`;
    - `unmapped: [src/eta_rxncat/thermo/modes.py, tests/e2e/test_hf1_butane.py]`, which is expected for new nodes.
  - `eta_rxncat_engines` enters through `tests/acceptance/test_accept_v030.py`, because `tests/acceptance/**` is an engines glob. That contradicts "`eta_rxncat_engines` is not touched".
  - Node description lengths, measured from `spec/compiled/architecture.yml`:
    - engines is 1953 characters, not 1922;
    - scaffold is **1991/2000**;
    - core is 1977/2000.
  - Slice 04 changes seven scaffold-mapped files (`pyproject.toml`, `uv.lock`, `ci.yml`, `AGENTS.md`, `tools/licence_gate.py`, `tests/conftest.py`, `tests/unit/test_package.py`) and removes three scaffold globs. The draft budgets only core.
  - Further ledger gaps:
    - `tests/data/**` is already a core glob, so the proposed `tests/data/human_fixtures/**` on `eta_rxncat_species_runner` double-maps.
    - `tests/integration/test_incremental_stage.py` and `lore/ADRs/ADR-0023-*` are unmapped by any planned node.
- **What-If Scenarios:**
  - The slice-04 audit reconciles scaffold, and its description passes 2000 characters, so the audit stops. The same happens to engines at slice 08.
- **Points for Improvement:**
  - Re-measure on the §5.11 list.
  - Move the v0.3.0 acceptance test out of `tests/acceptance/**`, for example to `tests/acceptance_v030/**` on the species-runner node, or plan the engines split now.
  - Plan a scaffold description trim in slice 04.
  - Give `tests/integration/**` a node.
  - Pick one owner for `tests/data/human_fixtures/**`.

### 5.3 Execution checklist: Analysis
- **Clarifying Questions (F4):**
  - §8 requires `ACCEPTANCE_RESULT.json` with "regression `pass` and accuracy `pass` (UMA)", run with zero skips. §5.4.9 makes `pending_*` fail under `ETA_RXNCAT_ACCEPTANCE=1`. Yet §5.3 slice 08 ends with "After it, TJ reviews candidates; promotion and reference values are TJ's".
  - So slice 08 cannot pass its own proof until TJ acts, and TJ acts after slice 08. The build loop parks at 08 with no defined exit.
  - What does the slice-07 audit verify? The auditor may not read `tests/candidate_outputs/` (AGENTS.md lines 89 and 126, enforced by hook for Bash file commands).
- **What-If Scenarios:**
  - The builder is told to finish 08, can't, and "fixes" it by writing `tests/fixtures/` or loosening the acceptance switch. §6 forbids both, but the slice is set up to tempt exactly that.
- **Points for Improvement:**
  - Split slice 08:
    - **08a, record:** both recipes run and write `ACCEPTANCE_RESULT.json` with `pending_promotion`/`pending_reference`. Its proof is the record's completeness plus the README and CHANGELOG derivation tests. It is audited and committed.
    - **TJ gate (Phase 3):** TJ reviews and promotes, and writes `reference_values.json`.
    - **08b, verdict:** rerun with `ETA_RXNCAT_ACCEPTANCE=1`, zero skips. Audited.
    - Say explicitly that the v0.3.0 release waits on the TJ gate.
  - For 07, have the test write each candidate through one writer function. Unit-test that function against `tmp_path` (schema, determinism, `repr` floats), so the audit verifies behaviour without reading candidates.

### 5.4 Contracts: Analysis
- **Clarifying Questions:**
  - **§5.4.7 `conformer_search` (F7).** "`engine` = the ranking engine". §5.5.6 has no ranking step: embed, pre-dedup, then optimize each survivor.
    - What does the `conformer_search` row store, and which engine call does it make? Presumably the embeddings' xyz, RDKit failure counts and the survivors, with zero engine calls.
    - The key's geometry is "the SMILES's first ETKDG embedding", which is reproducible (H4, below). But it means the key depends on running RDKit before the cache lookup. That's acceptable, and should be stated as intended.
  - **§5.4.2.** "weights … sum to 1 within 1e-12 (exact arithmetic is possible)". Floating-point normalisation isn't exact; 1e-12 is fine, but drop the parenthesis.
  - **§5.4.1.** For N = 1, 3N − 6 = −3. The length validator needs an atom case (0 modes) and N = 2 always linear (F15).
  - **§5.4.3.** `OptimizerIdentity.name: Literal["geometric"]`. v0.5.0's P-RFO "behind the same interface" will have to widen this core Literal. That's acceptable, but record it so v0.5.0 isn't surprised.
  - **§5.4.8 (F18).** Weight regression is "±0.02 absolute". Records are matched across runs how: by index, or by torsion class or RMSD? An index shift from one dropped conformer would compare unrelated weights.
  - **§5.4.10 (F6).** `hf1.dG_gauche_anti` has no definition with respect to degeneracy. `hf1.gauche_population` has no bound in §5.7, so it is silently "reported" even when supplied.
- **What-If Scenarios:**
  - The store refuses a different payload on a completed row (`ArtifactConflictError`, `artifact_store.py:221`). If the imag-mode push's re-optimization reuses the original optimization's key with a new payload, the run crashes. If it uses the displaced geometry as the key, it is a new row. The draft doesn't say which (F18).
- **Points for Improvement:**
  - Define the `conformer_search` payload and state "0 engine calls".
  - Pick one counting instrument. I suggest the counting wrapper for the calls, with the store cross-checked: rows created vs hits.
  - Define record matching for regression.
  - Fix the reference-format definitions (F6).

### 5.5 Algorithms: Analysis
- **Clarifying Questions:**
  - **§5.5.3 (F15).** "H = E + ZPE + E_trans + E_rot + E_vib + RT": is E_vib the thermal excess only? Many codes, Gaussian among them, report E(vib) including ZPE, so this risks a double count that a tier-D test written from the same formula won't catch. The free-rotor entropy formula S_r = R[½ + ln √(8π³μ′kT/h²)] is not written, though tests depend on it. ν = 0 exactly divides by zero in (ω₀/ω)^α; is that an error?
  - **§5.5.1.** "Modes between −`imag_tol_cm1` and 0 are treated as real, with |ν|". So a −15 cm⁻¹ mode passes `check_ground_state` and enters ZPE and S. That's acceptable, but the record's `soft_modes_cm1` must then be a `ThermoResult` field; §5.4.1 doesn't list it.
  - **§5.5.5.** "displacement 0.1 Å mass-weighted": a mass-weighted displacement is in amu^½·Å. Which is meant?
  - **§5.5.6 step 7.** "Graph-achiral means the canonical isomeric SMILES … equals that of its mirror (tetrahedral tags inverted)". Double-bond and atropisomer stereo aren't covered. That's acceptable for HF1/HF2; record it as a limit.
- **What-If Scenarios, measured:**
  - **F2: the geomeTRIC logging sandbox fails.** I attached a host `logging.FileHandler(mode="w")` to the root logger, ran `geometric.optimize.run_optimizer(customengine=…, prefix=<tmp>/opt, coordsys="cart")` on a toy H₂ engine, restored `logging.root.handlers` from a snapshot, and logged again. Result:
    - the handler had `stream: None` (closed) and the root level was 20;
    - after "restore", the host's message after the run never reached `app.log`, whose contents were `['before']` only;
    - 95 lines went to stderr.
    - The cause: `logging.config.fileConfig` calls `_clearExistingHandlers()`, which runs `logging.shutdown(logging._handlerList[:])` and closes every existing handler. A restored list of closed handlers satisfies the draft's test ("handlers and level unchanged") while host logging is broken.
    - File side effects, by contrast, are contained: no new cwd entries, and `opt.log`, `opt.tmp` and `opt_optim.xyz` all inside the prefix directory.
  - **F3: mirror degeneracy is lost.** n-butane, ETKDGv3, seed 42, `pruneRmsThresh=-1`, `numThreads=1`, 50 embeddings:
    - the draft's step 2 (0.5 Å heavy-atom, proper-rotation `GetBestRMS`) keeps **2** survivors, at −60° and −180°. g⁺ never reaches optimization.
    - After UFF optimization of all 50 (16 anti, 16 g⁺, 18 g⁻), the heavy-atom RMSD g⁺ vs g⁻ is 0.513 Å and anti vs gauche is 0.644 Å. With H they are 1.254 and 1.184 Å.
    - So a step-7 rule that merges a pair "found" in the set gives gauche g = 1, which is G_ens off by RT ln 2 = 0.411 kcal/mol, the exact error D3 exists to prevent.
  - **F8: silent automorphism truncation.** `Chem.AddHs(MolFromSmiles("CC(C)(C)C(C)(C)C")).GetSubstructMatches(self, uniquify=False)` returns exactly **1000**, RDKit's default `maxMatches`; with `maxMatches=10**6` it returns 10⁶. An implementation that forgets `maxMatches` truncates silently, which is the "silent σ" D4 forbids. With the default cap of 100 000, hexamethylethane, an ordinary D3d molecule with σ = 6, raises.
- **Points for Improvement:**
  - **F2.** Don't call `run_optimizer`; it calls `fileConfig` unconditionally (`optimize.py:1183`, even with a custom `logIni`). Either:
    - (a) drive geomeTRIC's lower-level API (`prepare` + `Optimizer`) without its logging setup, verified as part of H6; or
    - (b) run each optimization in a child process.

    Replace the test: attach a `mode="w"` `FileHandler` and pytest's `caplog`, run, then assert that a post-run message lands in both, and that stderr is quiet.
  - **F3.** Assign degeneracy from the conformer, not from finding its partner: g = 2 iff the molecule is graph-achiral and the conformer is chiral (its own inverted geometry is not within `rmsd_dedup_angstrom` of itself under any automorphism with a proper rotation). Then drop any partner record found.
    - Either remove the 0.5 Å heavy-atom pre-dedup, or run it with H at the final threshold.
    - Test both paths: g⁺ present and g⁺ absent each give one gauche record with g = 2.
    - Correct H3's rationale: RDKit's loss comes from the threshold, not from reflection.
  - **F8.** Pass `maxMatches = max_automorphisms + 1` explicitly and raise when it's reached. Add a test with that molecule. Record the H-automorphism scaling as a known limit for v0.4.0+.
  - **F15.** Write the E_vib, free-rotor and edge-case definitions into §5.5.3, and add a tier-D test that compares one molecule's total H against an independent sum.

### 5.6 Dependencies, extras and licence gate: Analysis
- **Clarifying Questions:**
  - **H1 holds, but only because of how CI defines profiles.** `mlip-mace = ["torch", "mace-torch"]` and `mlip-uma = ["torch", "fairchem-core>=2.22"]` contain no `gpu4pyscf`. geomeTRIC is present in those gate profiles only because CI syncs them `--extra gpu --extra mlip-*` (`.github/workflows/ci.yml:40,42`). The exemption's justification ("pulled-in-by gpu4pyscf-cuda12x") must cite that profile definition, or a future CI change makes the exemption stale and fails the gate.
  - `tools/licence_gate.py:35` hard-codes `PROFILES = ("base", "gpu", "mlip-mace", "mlip-uma")`. A new profile is a code change plus a test (slice 04 lists the file, so this is fine). Is the acceptance env `.venv-accept-uma` + `opt-geometric` also gated as a profile? It isn't today.
  - **F14.** `uv lock` will also drop `networkx` and `six` from base (their only base dependent is geomeTRIC). "The only change expected is the moved marker. Anything else is a stop-and-report" will fire on a correct lock.
- **What-If Scenarios:**
  - **F5.** After slice 04, `uv sync --locked` (required check 1) removes geometric, networkx and six from `.venv`. `addopts` deselects the new `opt_geometric` marker. `uv run pytest` (required check 5) then never runs US-007/US-008 (geomeTRIC paths) or US-009 (UFF optimization needs the optimizer).
    - Three P0 stories pass the required checks with their tests unrun. This is the v0.2.0 pattern again: skipped proof read as a pass.
    - The draft's `.venv-accept-opt` is defined only for acceptance.
- **Points for Improvement:**
  - **F5.** Define an `opt` dev env (for example `.venv-opt`, `--extra opt-geometric`) and add `pytest -m opt_geometric` to AGENTS.md "Required checks" for slices 04–07. Give it a CI job with `ETA_RXNCAT_ACCEPTANCE=1`, so a skip fails.
  - **F14.** Spell out the expected lock diff: geometric, networkx and six move from base to the extra and the gpu/mlip paths, with no version changes.
  - Cite the CI profile definition in the exemption's `pulled-in-by`.
  - **Licence check, sound:** the core-import ban (geometric only inside `optimize/geometric_impl.py` functions, AST-scanned) matches the engines rule in `tests/unit/test_package.py`. TJ's licence policy holds if F5's env is dev-only and never part of base.

### 5.7 Test tiers and tolerances: Analysis
- **Clarifying Questions:**
  - **F10.** H5: "If the G spread over 3 reruns exceeds 0.05/3 kcal/mol, the build stops."
    - xtb is bit-deterministic. Butane: three runs at `OMP_NUM_THREADS=1` and three at 20 gave `TOTAL ENERGY -13.662022801032` every time (energies to 12 decimals; gradients not compared). And the engine's `threads` defaults to 1 (`xtb_subprocess.py:145`).
    - A rerun through the runner is a cache hit (G3).
    - So H5's spread is 0 by construction, which is a vacuous pass.
    - The quantity that threatens the 0.05 kcal/mol G bound is the low-mode frequency shift between two *different* converged geometries of the same minimum. I computed RRHO −TΔS for +3 cm⁻¹: 0.034 kcal/mol at 50 cm⁻¹, 0.017 at 100 cm⁻¹ and 0.008 at 200 cm⁻¹. One soft mode moving a few cm⁻¹ uses most of the bound.
  - Is UMA regression run on the same device as the promoted run? `device` is a runtime (unkeyed) option under ADR-0016, and CUDA scatter-add is nondeterministic at float32.
  - **F9.** σ and g are not in the regression table. A σ flip from 2 to 1 under the 0.05 Å `sym_tol` moves G by 0.411 kcal/mol. The linearity test ("smallest moment < 1e-8 relative to the largest") misclassifies a TRIC-optimized CO₂ bent by ~1e-3 Å: I_min/I_max ≈ 7e-7 > 1e-8 (my estimate by hand, not run). That gives 3N − 6 modes with a spurious rotational "vibration". No HF species is linear, but US-004 tests CO₂ and HCN.
- **What-If Scenarios:**
  - Accuracy for UMA is gated at 0.5 kcal/mol on Δ(g − a), but the definitional offset (F6) alone is 0.41.
- **Points for Improvement:**
  - **F10.** Redefine H5 with the cache disabled:
    - re-optimize from 3 different embeddings that converge to the same minimum (or from 0.01 Å random displacements);
    - record the spread of the lowest 3 frequencies and of G;
    - for UMA, record cuda and cpu separately.
    - Regression compares like with like (same device), and the record states the device.
  - **F9.** Add "σ and g of every record: exact" to the regression table. Test σ on optimizer-converged geometries as well as idealized ones. Define linearity by maximum atomic distance from the principal axis (for example < 1e-3 Å), with a 1e-4 Å-bent CO₂ test.

### 5.8 Human Fixtures: Analysis
- **Clarifying Questions:**
  - **F13.** "the incremental-solvation ΔG_solv per species":
    - For the UMA recipe there is no ALPB stage, so what is ΔG_solv?
    - For the PySCF check, ΔG_solv = E(pcm) − E(gas) at pbe0/def2-svp needs a gas-phase PySCF single point too. That's a second PySCF call, which contradicts "1 for the PySCF stage". Either the PySCF check reports only "1 call, 0 upstream", with no ΔG_solv, or it makes two calls.
    - The ALPB state is not named. I measured `xtb --gfn 2 --alpb toluene`, exit 0: it prints `Reference state gsolv [1 M gas/solution]` (water: Gsolv −0.002597 Eh). The engine's keyed `alpb_state` defaults to `gsolv` (`xtb_subprocess.py:136`). That is consistent with the 1 M gas G (no double count), and it should be written, keyed and recorded.
  - **F20.** "C-PCM(toluene)" must be written as `Solvation(model="pcm", solvent="toluene")` with `options.pcm_method = "C-PCM"` (`pyscf_gpu_cpu/engine.py:156`, default C-PCM), so the key is exact.
  - **H8 status.** `toluene` with ALPB on xtb 6.8.0 is verified (above). I did not run `pbe0` (libxc) or `def2-svp`.
  - **HF1.** The torsion class from the C1–C2–C3–C4 dihedral uses SMILES `CCCC` atom order 0–3, which `AddHs` preserves. This is sound.
- **What-If Scenarios:**
  - Cyclohexene half-chair, butadiene s-gauche and butane gauche are all chiral conformers of graph-achiral molecules, so every species in HF1/HF2 hits F3.
- **Points for Improvement:**
  - Define ΔG_solv per recipe; for UMA write "n/a".
  - Make the PySCF check "mechanism only".
  - Name `alpb_state: gsolv`.

### 5.9 Host facts: Analysis (what I re-ran)
| # | My result |
|---|---|
| H1 | Holds: `uv.lock` line 933 has `gpu4pyscf-cuda12x` depending on `geometric`. Profile caveat under §5.6. |
| H3 | Reproduced in spirit: the draft's own 0.5 Å pre-dedup keeps 2 (−60°, −180°). See F3. |
| H4 | **Verified.** Two runs, seed 42, `numThreads=1`, 50 embeddings: coordinates bit-identical. `numThreads=0` (all threads) also bit-identical to 1. |
| H6 | geomeTRIC 1.1.1:<ul><li>convergence sets are exactly `GAU`, `NWCHEM_LOOSE`, `GAU_LOOSE`, `TURBOMOLE`, `INTERFRAG_TIGHT`, `GAU_TIGHT`, `GAU_VERYTIGHT` (`params.py:187`; "…" in §5.5.5 should list them);</li><li>failure types are `GeomOptNotConvergedError` and `GeomOptStructureError` (subclass `LinearTorsionError`), in `errors.py`;</li><li>geomeTRIC's own `EngineError` is a different class from ours. `eta_rxncat.engines.EngineError(Exception)` is not caught by `Engine.calc` (it catches only `(geometric EngineError, CheckCoordError)` on its stored-calc path), so "engine errors propagate" holds;</li><li>`fileConfig` on every run, and it closes host handlers (F2).</li></ul> |
| H7 | Energies verified as deterministic (above); gradients not compared. |
| H8 | `--alpb toluene` verified; `pbe0` and `def2-svp` not run. |
| H9 | **Verified.** `GetMostCommonIsotopeMass` > 0 for all Z 1–118 (for example Tc 96.906365, Pm 144.912749, Og 294.21392). |
| UMA precision (extra) | The UMA water energy in `GPU_SMOKE_RESULT.json` (−76.4335787743926 Eh = −2079.8636 eV) is not a multiple of the float32 ULP at that magnitude (2.44e-4 eV = 9.0e-6 Eh). So the energy isn't float32-quantized, and the 1e-5 Eh bound is resolvable. Sound. |

### 5.10 Starter discrepancies: Analysis
- **Clarifying Questions:**
  - DV-03 says the starter's B_av is wrong. Agreed: Grimme's B_av = 1e-44 kg·m² matches `ThermoConfig.qrrho_rotor_moment_kg_m2` (`core/models.py:290`).
  - Add a DV row for the starter's mass and isotope handling vs F16.
- **Points for Improvement:**
  - None beyond adding the rows F1 and F16 create.

### 5.11 Files touched: Analysis
- **Clarifying Questions:**
  - Slice 03 must add the constants module (F1).
  - Slice 08's `tests/acceptance/test_accept_v030.py` maps to engines (F11).
  - **F17.** Slice 07 "writes to `tests/candidate_outputs/v0.3.0/`". `git check-ignore` says that path is not ignored; only `.gitkeep` is tracked.
    - Are candidates committed in slice 07's commit? They can't contain that commit's own sha.
    - Or are they left untracked for TJ? AGENTS.md's hook blocks agent reads of them, so they can't be staged by inspection.
- **Points for Improvement:**
  - Decide the commit policy (Part C Q1).
  - If candidates are committed, `commit_sha` is the parent commit plus a dirty flag, or the candidate is written after the slice commit and committed alone.

### 6. Negative Constraints: Analysis
- **Clarifying Questions:**
  - "DO NOT change any engine file" collides with F1 as drafted.
  - "DO NOT hard-code version facts in tests": the US-007 UFF reference must then derive the GAU gmax from geomeTRIC's `params.py` at runtime, not hard-code 4.5e-4.
- **Points for Improvement:**
  - Add: "DO NOT call `geometric.optimize.run_optimizer` (it reconfigures process logging)" (F2).
  - Add: "DO NOT call `GetSubstructMatches` without an explicit `maxMatches`" (F8).

### 7. Risks & 8. Success Metrics: Analysis
- **What-If Scenarios:**
  - The risk "`uv lock` re-resolution drifts other packages, mitigation stop-and-report" fires on a correct lock (F14).
  - Missing risk: "the release waits on TJ's promotion and references". It's listed as "schedule only", but it is structural (F4).
- **Points for Improvement:**
  - §8's "zero skips" should name the env and command per recipe: `.venv-accept-opt` for xtb, and `.venv-accept-uma` built with `--extra gpu --extra mlip-uma --extra opt-geometric`, which today's ADR-0019 env lacks.
  - Make the tier-D "< 60 s" metric (like ADR-0019's) state its command.

---

## Part C: Questions only TJ can answer, and what I checked

**Questions for TJ** (routed by the lead; I have not sent them):
1. **Candidate outputs in git (F17, Phase 3).** Should HF1/HF2 candidate files under `tests/candidate_outputs/v0.3.0/` be committed on the feature branch, so you review them from git, or left as untracked working-tree files that you promote by hand? The path isn't gitignored today, and agents can't read it.
2. **Kind of reference values (F6, request `cc83f02a…`).** For n-butane gauche − anti, should your value be per conformer (one gauche conformer vs anti, no RT ln 2 for the mirror pair, which is how literature ΔH values are usually quoted), or for the whole gauche class including the factor of 2? The difference is 0.41 kcal/mol, against your 0.5 kcal/mol UMA bound. The team's proposed default is per conformer for Δ values, and the class (including degeneracy) for the gauche population.

**Checked and found sound:**
- **Thermochemistry numbers:**
  - c°RT/p° = 24.465404;
  - RT ln = 1.894328 kcal/mol (the draft's 1.8943 ± 1e-4 is right);
  - Δn = −1 for HF2 gives −1.894;
  - RT ln(1.01325) = 0.0078 kcal/mol;
  - the rotational, Sackur–Tetrode and Grimme weight formulas as written;
  - `ThermoConfig` already holds every parameter the draft uses (`core/models.py:271–290`).
- **Store and keys:** `build_stage_key(state, stage, engine.identity)` exists with that signature (`store/keys.py:104`). Its geometry hash grids coordinates to 1e-5 Å and includes charge and multiplicity. Completed rows are immutable and identical re-puts are no-ops, which supports the incremental test.
- **Solvation and Hessians:**
  - `StageConfig` already restricts `alpb` to `xtb_subprocess` and `pcm` to `pyscf_gpu_cpu`;
  - xtb, UMA and RDKit-FF all produce FD Hessians from forces (`engines/fd.py`, symmetrised, step 0.005 Bohr keyed). So "any engine's Cartesian Hessian" exists without engine changes.
- **Engine errors through geomeTRIC:** they propagate unless the bridge catches them.
- **geomeTRIC file sandbox:** contained in the prefix directory.
- **RDKit:** H4, H9 and the masses.
- **Lore:** all ADRs are PROPOSED/agent, so nothing binding is contradicted. The draft cites ADR-0011 as amended by a new ADR rather than overridden, which is the right form.

---

## Part D: Rev 2 delta review

- **Row:** `<queue-item>`. **Date:** 2026-11-23.
- **Draft judged:** `spec/active/Draft_PRD.md` rev 2, sha256 `271a711f7594022794ad3c1ecde9e74b2fbdee2b407e4f9adce7f6a38580bd8d` (791 lines), diffed against rev 1 (`45bcec7f…`, the lead's pre-upgrade backup). The diff is my own; I did not rely on the architect's change list.
- **Repo:** `main` at `7993284` (HACF v0.6.1). The tracked tree is clean.
- **Method:**
  - Measurements used the repo's `.venv` (RDKit 2026.09.2), run with `-I` from a scratch directory under `$TMPDIR`, since removed.
  - TJ's XYZ files were taken from his builder by `ast.literal_eval` of its `XYZ_FILES` literal. The builder was not executed.
  - The blast radius is from the read-only `hyper_ledger.py impact --files`, plus reading the graph. I did not run `hypergraph_updater.py`.
  - `hyper_codegraph.py search` returns `status: stale_index`, so I used grep. Lore: 22 nodes, all `PROPOSED`/`agent`, so nothing binds (R23).
- **TJ's decisions** (Q-E1…Q-E5, R1, R2, licence) are taken as given. The findings attack how the draft implements them.

### D.1 Severity ledger (rev 2, new findings)

| # | Severity | Finding | Section |
|---|---|---|---|
| F21 | **blocker** | ETKDGv3 never generates the s-cis-side diene class: 0 of 500 embeddings for T1 and 0 of 500 for butadiene (measured). TJ's T1 seed is s-trans (φ = −179.9°). So US-015's gated "both diene classes present" fails on both recipes every time, H12 has nothing to measure, and HF2's expected butadiene s-cis/gauche content never appears. | US-015, §5.5.6, §5.7, §5.8.2–3, §7 |
| F22 | high | The rest of F4. The Phase 3 gate is now named after slice 08, but no slice or seat owns the post-gate work: the `ETA_RXNCAT_ACCEPTANCE=1` verdict run, and redoing the 07b/08 E2E runs when TJ corrects a SMILES (US-017). Slice 08's own PASS criterion is still §8, which needs TJ's actions first. | §5.3, US-017, §8 |
| F23 | medium | Committed candidates (R1) can be read through git. The audit's `git diff Start..<sha>` or `git show` prints their contents, which the firewall doesn't block and AGENTS.md line 89 forbids. H13 checks `git add`, the wrong permission. The commit order that makes `commit_sha` true is not stated. | §5.8 commit policy, H13, §5.11 |
| F24 | medium | The seed match ignores stereo. `GetSubstructMatch` by default accepts a Z-diene seed for the E SMILES and an exo seed for the endo P1a_n SMILES (measured: both `True`; both `False` with `useChirality=True`). The claim "the SMILES fixes … stereo" (§5.4.4) is false as specified. | §5.4.4, D2 |
| F25 | medium | The H12-conditional ordering gate is self-referential. It is decided from the first output of the code it gates, so a sampling or optimizer bug is recorded as "GFN2 doesn't reproduce it" and is never caught. | §5.7 tier table, H12 |
| F26 | medium | Escalation is ambiguous. "If a gated UMA check fails … the acceptance record lists it under `known_limits`" reads as allowing acceptance with a known limit. §6 calls the same event a stop-and-report, and §8 requires a pass. | §5.7 escalation, §6, §8 |
| F27 | medium | T2's solvated ΔG_rxn is underdefined. It doesn't say whether the 1 M or the 1 atm gas value is the base (a 1.894 kcal/mol error), `alpb_state` is still unnamed, there is no rule for species with more than one kept conformer, and the "≠ gas" gate passes on a wrong sign or a single solvated species. | §5.8.3, US-016 |
| F28 | low | The seed contract has gaps: the argument's type; the xyz-text format whose sha256 is keyed; `ConformerInputError`'s definition (line 351) omits seed failures; seeds placed after the embeddings can be removed by pre-dedup, so "the SI conformer is always in the pool" overstates it. | §5.4.4, §5.4.7, §5.8.3 |
| F29 | low | Ledger: `tests/data/human_fixtures/e2e5/**` maps today to `eta_rxncat_core` (`tests/data/**`), so it double-maps with the planned species runner. Committed candidate files map to no node (`impact`: unmapped). H13 is placed in slice 07 (§5.9) but "before 07b's first commit" (§5.8). | §5.2, §5.8, §5.9 |
| F30 | low | US-017 compares SMILES as exact strings. RDKit canonical output can change with an RDKit upgrade and break a required check, even though the molecule is the same. | US-017 |
| F31 | low | Running TJ's builder (§5.8.4) is unnecessary. Extracting the `XYZ_FILES` literal without running anything reproduces all four sha256 prefixes (measured). | §5.8.4 |
| F32 | low | T1's diene dihedral atoms are not named (HF1 names its atoms). The 2.2 kcal/mol literature value doesn't say which s-cis geometry it refers to: planar s-cis, or the gauche minimum at ≈ 41°. | §5.4.8, §5.8.3 |

Totals for F21–F32: **1 blocker, 1 high, 5 medium, 5 low.** F21 should stop resolve until a sampling fix or a gate change is chosen. It is a design decision, not TJ's, because the "both classes" gate is the architect's addition; TJ's own Tier 1 test asks only for ≥ 2 conformers.

### D.2 Status of F1–F20 under rev 2

| # | Status | Note |
|---|---|---|
| F3 | **worsened (scope)** | US-009's text is unchanged. T1's s-cis-side minima are chiral (φ ≈ ±41°, MMFF) in a graph-achiral molecule, so the mirror-degeneracy loss now also hits T1's class population, once F21 is fixed. |
| F4 | partly answered | The order (08 → Phase 3 gate → verdict) is now explicit. The missing owner and slice are F22. |
| F6 | answered | TJ R2 "A". §5.4.8 defines ΔG/ΔH/ΔE per conformer and labels the class value `class_dG_gauche_anti`. |
| F11 | still open, widened | See F29. Not re-measured by the architect for rev 2; my `impact` on the 07b paths gives nodes core and scaffold, with blast radius cli, core, engines, scaffold and store. |
| F13 | partly answered | T2's ΔG_solv is defined (E_ALPB − E_gas at the same geometry). `alpb_state` is still unnamed, and HF2's PySCF ΔG_solv is unchanged. See F27. |
| F17 | partly answered | TJ R1 "A": committed, with `commit_sha` as the producing commit. The commit sequence and the auditor-read problem are F23. |
| F19 | still open | The Hold line is updated. The Base line is now also behind `main` (`7993284`). This belongs to resolve. |
| F1, F2, F5, F7–F10, F12, F14–F16, F18, F20 | still open | Rev 2 does not touch them. |

### D.3 Per-section analysis (changed sections only)

#### TJ decisions table, §1 and §2: Analysis
- **Clarifying Questions:**
  - G6 makes T2's UMA window a release gate, but UMA on T2 is "not measured", and §2 still scores 9/10 with "no questions". Does the score account for an unmeasured gate that could fail?
- **What-If Scenarios:**
  - UMA lands at −45 kcal/mol. G6 fails, acceptance fails, and the reading of the escalation decides whether v0.3.0 ships (F26).
- **Points for Improvement:**
  - Lower the score until F21 is settled. The draft's table carries TJ's words verbatim, which is sound.

#### §4 User stories (US-011, US-012, US-015…US-017): Analysis
- **Clarifying Questions:**
  - **US-015 (F21).** How is the s-cis-side class generated? ETKDGv3's torsion preferences put the conjugated C=C–C=C at 180° in every embedding I drew, 500 of 500 at seed 42 and 40 of 40 at seeds 7 and 123. Setting `useExpTorsionAnglePrefs=False` gives 293 of 500 s-cis-side embeddings. An MMFF minimization from φ = 30° stays at 40.7°, so the class is a real minimum that the generator never visits.
  - **US-016 (F27).** Does "gas ΔG_rxn + Σν ΔG_solv" use ΔG_rxn(1 M)? xtb's default `alpb_state` `gsolv` is a 1 M → 1 M transfer, so only the 1 M base is consistent.
  - **US-017 (F30).** Is the confirmed SMILES compared as a string, or as a molecule (both canonicalized with the running RDKit, or InChI)?
- **What-If Scenarios:**
  - **F21.** Slice 07b runs T1, sees one class, and the builder either "fixes" the test or records a "class collapse" finding. The §7 risk "the XYZ seed and 40 embeddings make it present before optimization" is false: the seed is s-trans.
  - **F25.** P1a_n would also accept an exo seed (F24). No v0.3.0 input is wrong today, but `generate()` is core and v0.4.0+ inherits it.
- **Points for Improvement:**
  - **F21.** Resolve picks one of:
    - (a) torsion-driven seeds: for each rotatable conjugated single bond, add embeddings with φ set to the s-cis-side value before pre-dedup;
    - (b) a second ETKDG pass with `useExpTorsionAnglePrefs=False`, merged into the pool;
    - (c) drop the "both classes" gate and report the classes.

    With (a) or (b), H4's determinism and the `conformer_search` key must cover the new options. Correct HF2's expected content and the §7 risk row either way.

#### §5.3 Execution checklist (07b, Phase 3 gate): Analysis
- **Clarifying Questions (F22):**
  - What does the slice-08 audit PASS against, given that §8 needs promotion, references and SMILES confirmation first?
  - Which slice re-runs 07b and 08 when TJ corrects a SMILES?
  - Who runs the final `ETA_RXNCAT_ACCEPTANCE=1` verdict, and is it audited?
- **What-If Scenarios:**
  - TJ corrects the T1 SMILES. The input changes, every T1 key changes, the candidates are stale and acceptance must be redone. Nothing in §5.3 schedules this, so the loop parks.
- **Points for Improvement:**
  - Adopt Part B's 08a/08b split, and add a "09-verdict" slice (or 08b) owned by the builder after the Phase 3 gate. Its scope covers rework triggered by a SMILES correction, as a fresh MiniPRD rather than an edit to accepted ones.

#### §5.4 Contracts (seed_geometries, key, derived outputs, species_stage_cache): Analysis
- **Clarifying Questions:**
  - **F24.** Is the seed match chirality-aware? It has to be: `AssignStereochemistryFrom3D` on the seed, `GetSubstructMatch(..., useChirality=True)`, and the seed's canonical isomeric SMILES equal to the input SMILES, else `ConformerInputError`.
  - **F28.** Is a seed an XYZ block, a path or a `MolecularState`? Which xyz-text format (digits, element case, comment line) is hashed into `seed_geometries_sha256`? The store's geometry hash grids at 1e-5 Å, but this sha does not.
  - **`species_stage_cache`.** For a species with three kept conformers where one is a miss, is the species a miss? The text implies yes ("needed an engine call"). Say so.
- **What-If Scenarios:**
  - An exo seed is accepted for P1a_n. Its optimized record carries the endo SMILES, `reperceived_smiles` differs, but it is "reported only", and the Boltzmann ensemble silently mixes two diastereomers.
- **Points for Improvement:**
  - Add the seed failure cases to `ConformerInputError`'s definition.
  - Place seeds *before* the embeddings in pre-dedup order, or exempt them from it, so "always in the pool" is true.

#### §5.7 Tier gating and escalation: Analysis
- **Clarifying Questions:**
  - **F25.** Can H12 be measured independently of the pipeline under test? For example, GFN2 optimizations of two hand-built geometries (φ = 180° and φ = 41°) from TJ's XYZ, run before 07b's code exists. That gives an ordering verdict a later pipeline bug can't contaminate.
  - **F26.** Is `known_limits` for *reported* deviations only?
- **What-If Scenarios:**
  - The pre-dedup drops the lowest s-trans methoxy rotamer. H12 reads "GFN2 inverts the ordering", the gate becomes "reported", and the bug ships as chemistry.
- **Points for Improvement:**
  - Write it out: "a gated check that fails fails acceptance; the release waits on TJ; `known_limits` lists reported deviations and the escalation proposal".
  - Keep the UMA window un-widened, which the draft already does correctly.

#### §5.8 Human fixtures (R1 commit policy, 5.8.3, 5.8.4): Analysis
- **Clarifying Questions:**
  - **F23.** In what order are the commits made? `commit_sha` = the producing commit is true only if the E2E runs on a clean tree *after* the code commit (`git status --porcelain --untracked-files=no` empty), and the candidates are then committed alone.
  - How does the slice audit judge `Start..<sha>` without printing those files? Suggested: the audit and scribe use pathspec `':!tests/candidate_outputs'` on every `git diff`, `git show` and `git log -p`, and the candidate commit carries only those paths.
  - **H13.** `git add` is not a recognized file command for the firewall's Bash rules, so H13 will likely pass and prove nothing. The risk is agent *reads* through git.
  - **F27.** With n_kept > 1, is ΔG_solv per conformer (re-Boltzmann the solvated G), or taken on the lowest record? Name `alpb_state: gsolv` in the stage options and the key.
- **What-If Scenarios:**
  - The auditor runs `git show <sha>` and sees the HF1 numbers. It then judges a regression test against values it has read. That is exactly the anchoring AGENTS.md line 89 prevents.
- **Points for Improvement:**
  - **F31.** Replace "regenerate from TJ's builder script in scratch" with "extract the `XYZ_FILES` literal with `ast.literal_eval`, write UTF-8, check the full sha256". It produces the same bytes with no code execution. Also record that the builder's own sha256 (`26e92352…`) matches TJ's `MANIFEST.sha256`.
  - **F32.** Name T1's dihedral as SMILES atoms 0-1-2-3 of `C=C(/C=C/OC)OC`.
  - **F29.** Narrow core's `tests/data/**` or exclude `human_fixtures/**` from it, and give the committed candidate paths an owner or an explicit ledger exclusion.

#### §5.9 Host facts H10–H13, §5.10 DV-19/20 and §5.12: Analysis
- **Clarifying Questions:**
  - H12 as written depends on F21: with no s-cis-side record, "lowest s-cis-side" is undefined.
- **What-If Scenarios:**
  - A v0.5.0 Diels–Alder TS search starts from the reactant ensemble and needs s-cis dienes, so F21 is also a forward dependency for T3/T4 (§5.12). That is a note, not v0.3.0 scope.
- **Points for Improvement:**
  - Add F21's measurement as a host fact: ETKDGv3 s-cis-side coverage for T1 and butadiene, and coverage after the fix.

#### §6 Negative constraints, §7 Risks and §8 Success metrics: Analysis
- **Clarifying Questions:**
  - Are the seven new negatives observable? "No SI PDFs or builder in repo", "fixtures untouched", "TJ's XYZ byte-identical" and "no default-recipe switch" are, by `git ls-files`, `git diff --stat -- tests/fixtures` and sha256. "Do not read a committed candidate back" is not, because of F23.
- **What-If Scenarios:**
  - The §7 row "T1 s-cis-side class collapses … Low" understates F21: the class is never generated, so the gate fails every time.
- **Points for Improvement (constraints resolve should add):**
  - DO NOT accept a seed whose perceived stereo differs from the SMILES (F24).
  - DO NOT decide a gate from the output of the code it gates (F25).
  - DO NOT run `git diff`, `git show` or `git log -p` over `tests/candidate_outputs/` in audit or scribe work (F23).
  - DO NOT pass acceptance with a gated check listed under `known_limits` (F26).

### D.4 Questions only TJ can answer (for the lead to batch)

1. **(Optional; reported-only value, F32.)** Your Tier 1 literature value of 2.2 kcal/mol (Liu 2013 SI p. S6) is the s-trans → s-cis energy. Which s-cis does it mean?
   - **A.** The planar s-cis, the Diels–Alder-reactive conformation. The team compares against a φ ≈ 0° record or a constrained point.
   - **B.** The relaxed s-cis/gauche minimum (φ ≈ 40°). The team compares against the lowest s-cis-side record. *(Recommended: it needs no constrained calculation and matches the draft's "s-cis-side" class.)*
   - **C.** Not sure. Keep it reported only and label it "class comparison, geometry unspecified".

No other finding needs TJ. F21 is the architect's gate and sampler; F22–F31 are design.

### D.5 Checked in rev 2 and found sound
- **TJ's XYZ data:** the four sha256 prefixes in §5.8.4 match the bytes of the `XYZ_FILES` literals (12afa069…, db8390fc…, e61f12a6…, c7b9792c…). The builder's sha256 matches TJ's `MANIFEST.sha256`.
- **Derived SMILES:** they re-derive exactly with `DetermineBonds` + `AssignStereochemistryFrom3D`: T1 `C=C(/C=C/OC)OC` (E), P1a_n `C1=C[C@H]2C[C@@H]1[C@H]1C[C@H]12`, C8H10, endo (exo gives a different canonical SMILES).
- **σ and g:** σ = 1 and g = 1 for P1a_n (Cs, meso) is right, as is σ = 2 for cyclopentadiene and cyclopropene (C2v).
- **T2 window arithmetic:** TJ's window is on `standard_state_mol_l: 1.0` (his YAML), so gating ΔG_rxn(1 M) is right, and −32.28 − 1.894 = −34.17.
- **Architect choices the lead asked me to attack:**
  - **The |φ| = 90° split:** sound. The minima sit at 180° and ≈ ±41° (MMFF), far from the boundary.
  - **T2 solvation xtb-only:** sound. The incremental-stage mechanism is engine-agnostic store behaviour, proved once on xtb. A UMA-geometry/xtb-solvation composite would put ΔG_solv on a non-stationary xtb geometry, so deferring it is right.
  - **TJ's n_embed kept, his RMSD thresholds and `rdkit_ff` ranking replaced (DV-19):** sound under Q-E3 "B", and recorded. TJ's `rdkit_ff` route would have the same ETKDG gap (F21).
- **The pre-commit hook** (`.agents/scripts/pre-commit`) only blocks `spec/process/*` and ruff-lints `.py`. It cannot alter TJ's XYZ bytes, and `tests/data` is stored LF.

Next: run `/hyper-resolve` on this report (Parts A–D).
