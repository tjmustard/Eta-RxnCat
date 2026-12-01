# Red Team Report: Eta-RxnCat v0.6.0 (Selectivity Branching & Competing TS Screening, Tier 4)

**Judged:** `spec/active/Draft_PRD.md`, revision 2, sha256 `cbf0131250ed2ef91e25a4680a024bb7958f662416bf3e74e22220ee5fd63440` (496 lines). Base main `d94b9c9` (HACF 0.6.6 per `.agents/hacf-manifest.json`).
**Seat:** `<seat>`, row `<queue-item>`.
**Purpose:** the input to `/hyper-resolve`. Every finding has a stable id, a severity and a concrete fix. Findings marked *unverified* rest on reading, not on a run.

**Inputs read:**
- the draft, in full;
- the plan, l.49–51 (read only);
- `spec/compiled/architecture.yml`;
- the code the draft names:
  - `core/graph.py`, `core/models.py`
  - `orchestrator/ts.py`, `orchestrator/barrier.py`
  - `engines/errors.py`
  - `mapping/relax.py`, `optimize/*`
  - `store/keys.py`
  - `tests/conftest.py`
  - `pyproject.toml`
- the promoted v0.5.0 fixtures (`tests/fixtures/v0.5.0/t3_ts1{a,b}_n.{xtb,uma}.json`);
- `tests/e2e/data/e2e5/` (YAMLs, xyz);
- TJ's Tier 4 inputs (`<planning>`; `sha256sum -c MANIFEST.sha256` passes on both files);
- Liu 2013 SI (`si/ja408437u_SI.pdf` via `pdftotext -layout`);
- `python3 .agents/scripts/hyper_lore.py list --json`.

I did not read `spec/archive/` or `tests/candidate_outputs/`.

**Code graph:** `python3 .agents/scripts/hyper_codegraph.py search --pattern 'PruningRule|pruning_rules' --json` returned `status: stale_index` (index built at `397501d`, HEAD `d94b9c9`). The blast radius below is therefore derived **by reading** `architecture.yml` (`edges.depends_on`, `files:`), not from the code-graph backend. I did not run `hypergraph_updater.py`.

**Lore:** all 41 nodes are `PROPOSED` with `origin: agent`. None is binding under R23. Lore conflicts are cited as drift (F14), not as overrides.

---

## Part A: Severity ledger

| Id | Sev | Section | Finding (one line) | Fix (one line) |
|---|---|---|---|---|
| F1 | **blocker** | §5 P2/P4, §3 Out of scope | The pinned core `[0..5]` excludes the atom that **is** the endo/exo distinction (C7; C7/C8 for TS1b), and endo and exo share forming bonds `(1,2),(3,5)`. A sample can cross faces, re-converge to the other diastereomer's TS and pass the identity gate, which puts the wrong TS in the pathway's Boltzmann sum. | Add a per-member **diastereomer (face) check** against the seed, gated on both engines; a member on the wrong face is excluded and recorded with a reason. Optionally pin the dienophile ring's heavy atoms too. Unit-test the crossover. |
| F2 | **high** | §5 P5 | The dedup rule keeps two re-converged copies of the **same** saddle whenever \|ΔG\| ≥ 0.05 kcal/mol ("flagged, both kept"). Each kept duplicate lowers G_p by RT ln k: 0.41 kcal/mol for k = 2, 1.36 for k = 10. This is likely on Tier 4, where up to 10 re-searches per seed are expected to find 1–2 distinct TSs. | Merge on RMSD (+ same face, F1) alone. Record the ΔG spread as a convergence-noise metric. Set the flag threshold from a measured noise floor (new M6). Never sum two members that share a shape. |
| F3 | **high** | §1 Sol. 5, US-003, G3, P8 | `EngineError` includes `EngineUnavailableError` (CUDA not available, model file missing) and `EngineInputError` (`engines/errors.py:20–41`). Caching all of them as `engine_error` freezes transient or host failures into the store. With P8, those members are excluded permanently and the second run "hits" a degraded ensemble. The draft has no exclusion-asymmetry gate. | Cache only `EngineRuntimeError` (and decide whether even that is deterministic). Re-raise Unavailable/Input errors without a row. Gate: any `engine_error` exclusion, or an excluded fraction above a stated bound, fails the pathway in the acceptance record (visible to TJ), never silently. |
| F4 | **high** | §2 M1–M5, G5, §5 Gates | TJ's Q3 A says "pre-build misses come back to TJ", but no M-item measures **UMA's ΔΔG‡** before the build. M3 is the literature reference, M4 is GFN2's sign. The ADR-0040 go/no-go margin (1.0 kcal/mol) is neither cited nor replaced. UMA's endo barriers are already off by +1.84 (TS1a_n) and +3.20 (TS1b_n) kcal/mol. | Add **M6** (or extend M4): UMA ΔΔG‡ at Liu's geometries for both pairs, with the decision rule stated (ADR-0040's margin or a stated replacement). Anything inside the margin goes to TJ before slice 09. |
| F5 | medium | §5 P3/P9, Dependencies, G8, Blast radius | P3 needs `relax_constrained_core(…, optimizer, …)`, and the only `Optimizer` implementation is `GeometricOptimizer` (the `opt-geometric` extra, ADR-0023). The ensemble path therefore needs geomeTRIC, but the draft says "No new runtime dependency". `relax_constrained_core` takes no store, so P9's cached pre-relaxation needs new keyed code, yet `eta_rxncat_mapping` and `eta_rxncat_optimize` are marked read-only. | State that the `opt-geometric` extra is required by the ensemble runner (not core, not the scorer, not the sampler). Extend G8 to the sampler module. Put the cache wrapper in the ensemble runner's node, or mark mapping as written. |
| F6 | medium | §5 Reuse, §7 | The endo-seed regression uses "v0.5.0 Phase 3 tolerances (UMA barrier 0.75; xtb 0.01; energy 1e-5 Eh; geometry 0.01 Å)" without saying which applies to which quantity per recipe. For UMA, 1e-5 Eh (0.006 kcal/mol) is stricter than the 0.75 barrier tolerance, so either it never binds or the barrier tolerance is meaningless. | Give a table of quantity × recipe → tolerance (TS G, reactant G, ΔG‡(1 M), geometry RMSD), quoting TJ's "A: 0.75 all" and how each row reads it. |
| F7 | medium | §5 Pruning, G2, G6 | The pruning semantics are ambiguous: "the two pathways" are named statically, but the "minor" pathway is computed. ΔΔG‡ = minor − major is unsigned, while TJ's test key `ddg_kcal_mol["exo_vs_endo"]` is signed. Behaviour is undefined when (a) the computed major is the declared minor (a GFN2 report-only inversion), (b) the minor pathway has zero valid members, or (c) priority ≥ 2 nodes have `pathway=None` or belong to both pathways. | Rule: declare the pathway pair; prune the **computed** minor's priority ≥ 2 nodes with `pathway == minor`; record the signed ΔΔG‡ (`<a>_vs_<b>`); never prune `pathway=None` nodes; skip pruning, with a reason, if either pathway has no valid member. Unit-test (a)–(c). |
| F8 | medium | US-004/005, §5 Contracts | With ensembles and `kind="ee"`, mirror-image TS conformers belong to the **other** enantiomeric pathway. Proper-rotation dedup (ADR-0025) keeps them apart, but nothing assigns them to the right pathway. TS degeneracy (ADR-0036, g = 1) is not in the `TSEnsemble` contract. | Either refuse `kind="ee"` with ensembles in v0.6.0 (Tier 4 is de) and log it as a DV row, or add a chirality-consistency check per member. Put `degeneracy` in each member and state its use in the sum. |
| F9 | medium | §5 Lessons | The draft relies on convention (set `ETA_RXNCAT_XTB`, count skips) and never names the existing structural guard: `ETA_RXNCAT_ACCEPTANCE=1` turns skips and xfails into failures (`tests/conftest.py:1–64`, ADR-0019). | Require `ETA_RXNCAT_ACCEPTANCE=1` and `ETA_RXNCAT_XTB=…` on every E2E/verdict command, recorded in the proof. The verdict refuses a record without them. |
| F10 | medium | §0 Q1 row, P10 | The draft's gloss of TJ's "memory rule for GPU TS searches" is incomplete. The run record's rule (3) reads "swap full, both rigs build at once, NO overlapping heavy runs host-wide; clear seats between runs" (`<planning>:39`). Ensemble runs are long (P7 allows up to 80 searches per recipe), so one host check at launch does not cover a heavy run another rig starts mid-run. | Quote the rule verbatim. Run each (pair × recipe) as its own gated command. Clear seats between runs. Record each check. |
| F11 | low | §5 P7, G4/G7 | When more than 10 samples survive pre-dedup, the draft doesn't say which 10 are re-searched. Determinism and cache equality depend on it. | State the order (e.g. ETKDG embed index after pre-dedup) and that it is keyed. |
| F12 | low | G5, M3 | The mapped window [0.5, 3.8] is inclusive at 0.5 while G5's bound "ΔΔG‡ > 0.5" is strict. M3 is now measured: the header-G ΔΔG‡ is +1.849 (see Part C), so the window centre (1.8 or 1.849) needs fixing. | Say "> 0.5 and ≤ 3.8" (or similar). Centre on TJ's 1.8 as written and record 1.849 beside it. Close M3. |
| F13 | low | §0 Q-E5 line | "Measured: GFN2 endo/exo ΔE 4.86 vs M06-2X 4.79" is a ΔE at Liu's geometries, not a ΔΔG‡ at GFN2 TSs. The M06-2X 4.789 checks out (Part C); the GFN2 4.86 is *unverified* (I did not run xtb). | Label it as ΔE at the literature geometries. M4 supplies ΔΔG‡. |
| F14 | low | front matter `lore_refs` | ADR-0037 is cited but stale (`stale_reason: impact`), and it says GFN2 gates convergence and mode count only, which contradicts v0.5.0 Q-TJ4 A (the draft l.84). ADR-0040 (pre-build go/no-go) and ADR-0036 (TS degeneracy) apply but are not cited. | Resolve proposes a node superseding ADR-0037 with Q-TJ4's rule, and cites ADR-0040 and ADR-0036. |
| F15 | low | §5 Blast radius | `tests/fixtures/**` is in no node's `files:`; the new gated regression reads it. `tests/e2e/**` (species_runner) overlaps mapping's `tests/e2e/test_m1_*`. The code-graph index is stale. | The ledger writer adds `tests/fixtures/**` (read-only owner) and `tests/candidate_outputs/v0.6.0/**`. Re-index the code graph before execute. |

**Counts:** 1 blocker, 3 high, 6 medium, 5 low (15 findings).
**Stop-the-feature:** F1. Slices 05/06 must not be compiled without a diastereomer check. F2–F4 must be resolved before slice 09 runs.

---

## Part B: Per-section analysis

### §0 Intent & TJ decisions Analysis
* **Clarifying Questions:**
  - The Q1 answer reads "Mind the memory rule for GPU TS searches". Which rule text is binding: the run record's (3), quoted in F10, or the heavy-run gloss in the draft?
  - Is the 0.6.6 HACF commit (`d94b9c9`) meant to ship with v0.6.0, as the draft says? It is in fact on main.
* **What-If Scenarios:**
  - The advisor relays an answer that differs from TJ's text in the row. The draft quotes the advisor's relay as "TJ, verbatim". If the relay is a paraphrase, "binding" rests on a second-hand quote.
* **Points for Improvement:**
  - Cite the answer rows' `humanAnswers` field, not only the row ids.
  - F10, F13.

### §1 Introduction & Goals Analysis
* **Clarifying Questions:**
  - G3: is an engine crash deterministic? v0.5.0's GFN2 TS4a exit 128 is the only data point, and it was not shown to be reproducible.
  - G4: what is the "analytic or stub surface with known distinct saddles"? It needs two saddles with **the same forming bonds on opposite faces** to test F1.
  - G7: does "100 % cache hits" include the pruning decision record?
* **What-If Scenarios:**
  - The xtb binary is missing because `ETA_RXNCAT_XTB` is unset. The run records `engine_error` for every member, caches it, and the second run reports 100 % hits with zero members (F3).
  - Two near-identical endo copies survive dedup, so endo G_p drops 0.41 kcal/mol and mapped ΔΔG‡ rises from ~1.8 to ~2.2. Pruning fires on an artefact (F2).
* **Points for Improvement:**
  - G4 adds two cases: a face-crossing sample is excluded (F1), and re-converged copies of one saddle merge regardless of ΔG noise (F2).
  - G3 distinguishes the cached runtime error from the re-raised unavailable/input error (F3).

### §2 Confidence Mandate Analysis
* **Clarifying Questions:**
  - Which decision rule turns M4 into "GFN2 reproduces the sign"? The ΔE at literature geometries, the ΔΔG‡ at GFN2 TSs, or both? With what margin?
  - M2 measures distinct members. Does it also measure the G spread of re-converged duplicates (needed for F2)?
* **What-If Scenarios:**
  - Every ensemble is one member (the architect expects this). Then the E2E's Boltzmann sum is the identity, F2's bias appears only if duplicates leak, and the gated number equals v0.5.0-style single-TS ΔΔG‡ plus noise.
* **Points for Improvement:**
  - **"Decided without asking": none needs TJ.**
    - *Standard state cancels.* Verified: each TS G carries the same `standard_state_correction_hartree` (0.0030188 Eh in `t3_ts1a_n.uma.json`), and with identical reactants it cancels in G_TS,minor − G_TS,major.
    - *298.15 K* is TJ's own Tier 4 YAML value (`thermo.temperature_k: 298.15`).
    - *% de.* TJ's spec heading is "`% ee` / `% de`" (Tier 4 §4).
    - *Mismatch 4.* Settled by Q-E4, and the header-G arithmetic checks out (Part C).
  - Add M6 (UMA ΔΔG‡, F4) and the duplicate-noise measurement (F2).

### §3 Scope Analysis
* **Clarifying Questions:**
  - "Sampling of the reactive core itself … are different TSs (another pathway)". Which atoms define the reactive core for the purposes of pathway membership: `active_atom_indices` `[0..5]`, or the full dienophile? (F1)
* **What-If Scenarios:**
  - The exo ensemble admits the endo TS: its G is 4.3 kcal/mol lower (unmapped), so it dominates the exo sum and ΔΔG‡ → ~0. G5 fails, and the failure looks like a physics miss, not a bug.
* **Points for Improvement:**
  - Move "diastereomer/face consistency of members" from implicit to in-scope (slice 06).
  - Keep "ground-state conformer search changes" out of scope. Sound.

### §4 User Stories Analysis
* **Clarifying Questions:**
  - US-007 says "core atoms identical to the seed TS". Does that hold after pre-relaxation (ADR-0032 bound 1e-6 Å) **and** after P-RFO, which moves the core by design?
  - US-008: does "same reaction mode" include face (F1)?
  - US-004 refuses mixed "engine version". Does that include the code commit, given the seeds are re-searched and not read from fixtures?
* **What-If Scenarios:**
  - US-006 with a minor pathway that has zero valid members: no pruning, so its priority-2 product runs. That spends compute on a pathway with no TS (F7).
* **Points for Improvement:**
  - US-008 acceptance: "member face equals seed face (signed distance of the dienophile CH₂ carbon(s) from the diene C0/C1/C4/C5 plane, same sign)", gated on both engines. An alternative definition is fine if it is stated.
  - US-005: members carry degeneracy (F8).

### §5 Technical Specifications Analysis
* **Clarifying Questions:**
  - P2: does ETKDG get stereo from the TS's perceived graph? C2/C3 have three graph neighbours (the forming bonds are not bonds), so they are not stereocentres and ETKDG is free to place C7 on either face. *Unverified by run; structurally allowed.*
  - P5: is the 0.125 Å RMSD with H, after symmetry, below the RMSD between the seed and a re-converged copy of it? M2 should report that distribution.
  - P9: where does the cached pre-relaxation live, given `relax_constrained_core` takes no store (F5)?
  - Pruning: is `prune = "minor_pathway_priority_ge_2"` evaluated per graph or per rule, and can two rules apply to one node?
* **What-If Scenarios:**
  - **F1 in detail.** In Liu's TS1a_n (`tests/e2e/data/e2e5/xyz/TS1a_n.xyz`):
    - by covalent radius, C7 is bonded to C2, C3, H16 and H17; it is the cyclopropene CH₂ and lies outside `[0..5]`;
    - in TS1b_n, C7/C8 are the cyclobutene CH₂CH₂, also outside;
    - the forming pairs `(1,2)` and `(3,5)` are identical for endo and exo.

    So a sample whose C7 lands on the other face can pass A2 and the identity check (overlap, phase and distances are all about the forming bonds) and is kept as a "distinct conformer" because its RMSD is large.
  - **P8 + F3.** A GPU OOM halfway through the exo ensemble excludes 4 of 10 exo members as `engine_error`, and they are cached. Endo is complete, so ΔΔG‡ is biased by an asymmetric ensemble, and nothing in the record fails.
  - **Pruning near the threshold.** The mapped reference is 1.849 against TJ's 1.5. A 0.35 kcal/mol shift from F2 (one duplicate gives 0.41) flips the branch.
* **Points for Improvement:**
  - F1, F2, F5, F7, F8, F11.
  - P6: the 3.0 vs 6.0 window is immaterial to ΔΔG‡ here. A member at 3.0 kcal/mol carries weight exp(−3.0/0.5925) = 0.63 %, which shifts G_p by at most 0.004 kcal/mol per member. Keep 3.0 and record the excluded members.

### §6 Negative Constraints Analysis
* **Clarifying Questions:**
  - "DO NOT import … geomeTRIC in core, the scorer or the sampler." The ensemble runner needs it through `GeometricOptimizer`. Is that intended (F5)?
* **What-If Scenarios:**
  - A builder reads "No new runtime dependency" and runs the ensemble on a base install. `relax_constrained_core` has no optimizer, so the run raises.
* **Points for Improvement:**
  - Add "DO NOT admit a member whose face differs from its seed's" (F1).
  - Add "DO NOT cache an `EngineUnavailableError` or `EngineInputError`" (F3).

### §7 Risks & Mitigation Analysis
* **Clarifying Questions:**
  - The "distinct saddles merged by RMSD dedup" row covers the merge side. What covers the opposite risk, the same saddle kept twice (F2)?
* **What-If Scenarios:**
  - The risk table has no row for diastereomer contamination (F1) or asymmetric exclusions (F3).
* **Points for Improvement:**
  - Add three rows: F1 (contamination → face check), F2 (duplicate double count → merge on shape and measure the noise), F3 (asymmetric exclusions → exclusion gate).

### §8 Success Metrics Analysis
* **Clarifying Questions:**
  - "No failed checks in the acceptance record". Is the exclusion count per pathway a check or a report?
* **What-If Scenarios:**
  - Every metric passes with ensembles that silently lost members to cached engine errors (F3).
* **Points for Improvement:**
  - Add the metric "member counts, exclusions by reason and flagged pairs per pathway are in the record". Any `engine_error` exclusion or face mismatch fails the record.
  - Every proof shows `ETA_RXNCAT_ACCEPTANCE=1` (F9).

---

## Part C: For TJ, and what I checked and found sound

### Questions only TJ can answer
None are filed. All 15 findings are technical and resolvable by resolve, or by the measurements that are already routed to TJ (M2 one-member, pre-build window misses).

The only candidate was F10, the exact wording of the "memory rule". The run record already holds TJ's selected rule text, so resolve can quote it without asking. If the lead wants it confirmed, it is one row to `<seat>`. **No `question-for-tj` rows were created.**

### Verified and sound

- **Liu 2013 SI header G** (gas phase, M06-2X/6-31G(d); factor 627.5094740631 kcal/mol/Eh):

  | Pair | ΔG | Header G (Eh) | ΔE (Eh) | Result |
  |---|---|---|---|---|
  | TS1a_x − TS1a_n | **+4.273** kcal/mol | −310.428509 − (−310.435319) | +4.789 | Confirms TJ's +4.3 and the draft's 4.79 |
  | TS1b_x − TS1b_n | **+1.849** kcal/mol | −349.718879 − (−349.721825) | +1.661 | Confirms TJ's +1.8, so M3 is measured |

  The mapped value is 0.35 kcal/mol above TJ's 1.5 pruning threshold.
- **% de at those references** (RT = 0.59248 kcal/mol at 298.15 K): +1.849 gives r = 22.66 and 91.5 % de; +4.273 gives 99.85 % de. The starter's check (1.7 → 89.26 %) holds.
- **v0.5.0 fixtures** carry the TS G (`ts.thermo.gibbs_free_energy_hartree`), `thermo_config` (298.15 K, 1 M, Grimme qRRHO 100 cm⁻¹), the engine identity (`uma_direct` `uma-s-1p2p1@sha256:b2673b85…`, fairchem 2.26.0; `xtb_subprocess` 6.8.0) and `commit_sha` 83b2168.

  | Endo barrier ΔG‡(1 M) | UMA | GFN2 | Literature |
  |---|---|---|---|
  | TS1a_n | 19.58 | 12.94 | 17.74 |
  | TS1b_n | 29.09 | 18.44 | 25.90 |

  This is context for F4: ΔΔG‡ windows rely on error cancellation between endo and exo that is unmeasured on UMA.
- **Rev 2's re-decision of "Reuse".** Re-searching the endo seeds into the Tier 4 store with a gated regression against `tests/fixtures/v0.5.0/` is sound. It reads the promoted fixtures and never writes them, so the Phase 3 rule holds. Tolerances: see F6.
- **Core indices.** `[0..5]` with forming bonds `[[1,2],[3,5]]` matches v0.5.0's `t3_ts1a_n_unmapped.yaml`/`t3_ts1b_n_mapped.yaml` (l.26–27). The forming distances are 2.336 Å (TS1a_n) and 2.241 Å (TS1b_n), computed from the xyz files.
- **TJ's Tier 4 builder** contains only `tier4_mapped_selectivity_pruned.yaml`, which has `pathway_label`, graph-level `gating.prune_priority_2_if_ddg_gt_kcal_mol: 1.5` and `downstream_exo_minor` = `P1a_n` at priority 2. The unmapped YAML is authored by the team (Q-E3), not converted, so §3's wording is fine in rev 2.
- **Licence firewall.**
  - Core deps are numpy, scipy, pydantic, pyyaml, rdkit and pyscf.
  - geomeTRIC is only in the `opt-geometric` extra and the dev group (`pyproject.toml:27,39`).
  - ASE is in no list.
  - The scorer can be pure `math`, and the sampler uses RDKit (BSD).

  The firewall holds, subject to F5's declaration.
- **Existing free-form pruning rule** that must keep loading: `tests/data/reaction_graphs/example_reaction_graph.yaml` (`barrier_gate {max_barrier_kcal_mol: 30.0}`). The additive design in §5 "Pruning" keeps it valid. `CoreModel` is `extra="forbid", frozen=True`, so the new `pathway` field must default to `None` (the draft says so).
- **Blast radius, derived by reading.** Every node except `eta_rxncat_scaffold` and `eta_rxncat_hw_probe` lists `eta_rxncat_core` in `depends_on`. That gives the same 9 nodes as the draft's `impact` output, with F5 and F15 as the exceptions.
- **Phase 3 gate.** Candidates go to `tests/candidate_outputs/v0.6.0/`, only TJ promotes, the gate is placed before slice 12, and there are no push/tag/promote rights. Consistent with ADR-0027.
- **The heavy-run gate** as written (blocking, separate call, never echo-then-run, recorded) matches the rig's rule (see F10 for the omissions). `TMPDIR` and `python3` are stated.
- **Base.** `git log` shows `d94b9c9` (HACF 0.6.6) ← `34de2b4` (0.6.5) ← `21ece4e` (v0.5.0). Plan l.49–51 is quoted correctly. The starter zip has 36 files.

---

**Next step:** run `/hyper-resolve` to triage these findings.
