# Red Team Report: Eta-RxnCat v0.7.0 (Combinatorial Library Enumeration & Multi-Template Fallback)

**Judged:** `spec/active/Draft_PRD.md`, sha256 `d9480e8bae45b9dbd7c3bd124f8088507d7fbd7ea6dc64fbf532eefc5fc218cb` (474 lines). I judged it against `feature/eta-rxncat-v0.6.0` HEAD `097fa2a`; the mission base is the v0.6.0 release sha, still TBD.
**Seat:** `<seat>`, row `<queue-item>`.
**Purpose:** the input to `/hyper-resolve`. Every finding has a stable id, a severity and a concrete fix. Findings marked *unverified* rest on reading, not on a run.

**Inputs read:**
- the draft, in full;
- the plan (v0.7.0 entry);
- `spec/compiled/architecture.yml` (11 nodes, read with `yaml.safe_load`);
- the code:
  - `mapping/graft.py`
  - `orchestrator/ts_ensemble.py`, `orchestrator/_deadline.py`, `orchestrator/selectivity.py`, `orchestrator/ts.py`, `orchestrator/barrier.py`
  - `conformers/ts_sampler.py`
  - `core/selectivity_models.py`
- `missions/release-0.6.0/SPEC.md` (HF-10…HF-14, R2, R18, R24, R25, R28–R30);
- `python3 .agents/scripts/hyper_lore.py list --json`;
- `python3 .agents/scripts/hyper_ledger.py --help` and `ensure-node --help`.

I did not read `spec/archive/` or `tests/candidate_outputs/`, and made no GPU or engine runs.

**Blast radius, derived by reading** `architecture.yml` (`edges.depends_on`, `files:`):
- `eta_rxncat_core` is a `depends_on` target of store, cli, engines, thermo, optimize, conformers, species_runner and mapping. That gives the same 9 nodes as the draft's `impact` output.
- Description lengths: core 2000/2000 and species_runner 1994/2000, as the draft says. Scaffold is at 1995, engines 1991, optimize 1981.

**Lore:**
- All nodes are `PROPOSED`. The v0.6.0 nodes ADR-0042…0048 are stale with `stale_reason: impact`.
- ADR-0047 already supersedes ADR-0037.
- None binds under R23, so conflicts are cited as drift.

---

## Part A: Severity ledger

| Id | Sev | Section | Finding (one line) | Fix (one line) |
|---|---|---|---|---|
| F1 | **high** | G6, P5, US-006, §6 | "`EngineError` propagates and never falls through (v0.6.0 G3, ADR-0045)" is **false for a real engine crash**. ADR-0045 and `orchestrator/ts.py:220–244` cache `EngineRuntimeError` as `failed_reason="engine_error"`. The ensemble runner returns `seed:engine_error` (`ts_ensemble.py:267–268`), and the pre-relax caches `engine_error` (`ts_ensemble.py:209`). P5's rule ("stop at the first template whose ensemble has members and no `failed_reason`") therefore falls through on a crash. US-006's fake-engine test that raises a bare `EngineError` passes, while the real path is not exercised. | Classify `failed_reason`s into **template faults** (fall through) and **host/engine faults** (`engine_error`, `seed:engine_error`, and decide `scf_convergence`), which stop the node with that reason. Test with a fake engine raising `EngineRuntimeError` through `run_transition_state`, plus a cached-row replay. |
| F2 | **high** | P4/P5, G6/G7 | Nothing checks that a fallback template, or a grafted seed, is the **same face and mechanism** as the pathway it fills. Templates of a node only have to share charge and element multiset (P4). The face check (ADR-0042) compares members with **their own seed**, not with the pathway. Forming bonds come from the node and are mapped per record (P7), so a template with another atom order or another face can yield a valid ensemble of the other diastereomer under the "endo" label. | Declare per pathway an **expected** `forming_bond_configuration` (from the reference template) and gate each seed against it, failing with `seed:face_mismatch_pathway` (a template fault, so it falls through). Make forming bonds per template (`SiteTemplateMap`) and validate them against `graft`'s `index_map`. |
| F3 | **high** | P1/P3, G3, US-005, P7 | Charge, multiplicity and entry consistency **across the nodes of a candidate** is checked nowhere. Deltas are per template, and `score_selectivity` compares only a **caller-supplied** `reactant_key` (`selectivity.py:87`), with no TS composition, charge or multiplicity check. A site that covers TS1a_n but not TS1a_x gives a silent "ethyl-endo vs unsubstituted-exo" ΔΔG‡. Charge-0 unit tests never see it. | Enumerator invariant: every node in a candidate's selectivity set carries the same entry multiset, and `charge`/`multiplicity` agree with the reactant nodes. Derive `reactant_key` from the candidate's reactant nodes (`enumerated_pathway_inputs` must not take it as an argument). The scorer refuses pathways whose TS element multiset, charge or multiplicity differ. |
| F4 | **high** | Q-A2 A, M3, §7, heavy-run | HF-13 worst case is not bounded. Each ensemble guards up to 1 graft pre-relax plus `max_research` 10 sample pre-relaxes at 600 s each, so **6600 s of stall per ensemble**, over the 3600 s command `timeout` on its own. The measured rate is 3 stalled runs in 13 UMA TS1b_x(graft) runs (R28), roughly 2 % per pre-relax if each run is seed + 10. Over the proposed E2E's 8 ensembles (~88 guarded pre-relaxes), P(≥ 1 stall) ≈ 1 − 0.98⁸⁸ ≈ 83 %, with ~1.8 stalls expected. M3's "stall allowance 2 × 600 s" is about the mean, not a bound, and "keep the E2E small" is not a bound either. *(The rate on alkyl grafts is unmeasured; HF-14 saw 0 timeouts in 6 runs.)* | Add a **per-ensemble stall cap** (after k `PreRelaxTimeout`s, stop sampling and record `stall_cap`). Split commands per (R × pathway × engine) with `timeout` ≥ healthy max + k × 600. M3 reports the worst case and the projected P(stall). If Q-A2 A stands, the record states the bound. |
| F5 | medium | M3, M5, heavy-run | The cost and memory numbers are carried forward or proposed, not measured for this E2E. 8.1 GB RSS is slice 14's n-butyl UMA **per ensemble**; the peak of a command that runs 4 ensembles in one process is unmeasured. The 12 GiB floor and the 3000 s projection are guesses. The host check omits **other rigs' heavy CPU processes** (metis builds), which TJ's memory rule forbids overlapping ("NO overlapping heavy runs host-wide", `<planning>:39`), and it runs at launch only. | M5 measures the command-level peak RSS. Add `ps` for other rigs' heavy python/pytest/build processes to the blocking check. Re-check between (R × pathway) sub-commands (falls out of F4's split). |
| F6 | medium | G7, ADR-0042/0043 | A substituted TS gains a stereo element the face check does not cover: whether R sits **syn or anti** to the diene at C7. *Unverified by run; structurally allowed.* The sampler anchors the cyclopropene fragment on C2, C3 and the heavy neighbour C7 (`ts_sampler._anchor`), and in 3-R-cyclopropene C7 is not a stereocentre in the graph, so `AssignStereochemistryFrom3D` gives ETKDG no constraint, and R and H at C7 may swap. `forming_bond_configuration` uses C2/C3's lowest-index neighbours, so a swap is invisible to it. | Add a per-member **R-orientation descriptor** (signed volume at C7 of R vs C2, C3 and the diene centroid), gated like the face (`r_orientation_mismatch` exclusion). Unit-test a swapped member. |
| F7 | medium | M1, G7, §7 | M1 is unmeasured, and the draft's exo H choice is "by analogy". If the exo graft fails, G7 cannot pass, because it gates both pathways, and "ΔΔG‡ per R" does not exist. If the wrong exo H is replaced, the reported ΔΔG‡ silently compares endo-anti-R with exo-syn-R, a different selectivity. | Define the site by a **geometric rule** applied to both TSs: R replaces the C7 H on the cyclopropene face opposite the diene (TJ's slice 14 "H16, anti to Cp" generalised), and record the descriptor. Pre-agree the fallback: if M1 fails, the endo-only mechanics E2E stays gated and ΔΔG‡ is marked not computed. TJ is told, and slice 07 is not blocked. |
| F8 | medium | M6, P3, §3 Out | Charged or open-shell candidates are "unit-test-only", but nothing **stops** one from reaching an engine run. The sampler builds fragments with `rdDetermineBonds.DetermineBonds(mol, charge=0)` (`ts_sampler._fragment_mol`), so a charged fragment falls back to undetermined bond orders and no stereo, which feeds F6. | Make M6 a typed refusal in code: `run_ts_with_fallback` and `enumerated_pathway_inputs` refuse a candidate with any node at charge ≠ template charge or multiplicity ≠ 1 (`charged_run_not_supported_v070`). Unit-test it. |
| F9 | medium | G9, US-002, §5 Graph | The graph split mechanics are unstated. `ensure-node --files` refuses a path another node owns unless `--allow-shared`, and species_runner owns `src/eta_rxncat/orchestrator/**` and `tests/e2e/**`, so species_runner's globs must be **narrowed first**, which replaces its whole glob list. The order, the final glob lists and the new nodes' `depends_on` (`set-edges`, cycle-checked) are not given. `run_selectivity` calls the species runner, so selectivity → species_runner; a back-edge would cycle. `apply-review` stamps `audit:<slice>`, so it must run before the single updater run. | Resolve lists the exact command sequence: before counts → narrow species_runner → ensure-node ×2 → set-edges → apply-review → updater once → after counts. Give the final glob list for each touched node and state that it is acyclic. |
| F10 | medium | Base, §6 | v0.6.0 is still in TJ's Phase 3. Slice 01 rewrites ownership of `ts_ensemble.py`, `_deadline.py` and `selectivity.py`, which v0.6.0's verdict slice still reconciles: parallel graph writes. If Phase 3 changes any cited code, the draft's references (HF-13 guard, `run_ts_ensemble_detailed`) go stale. | Make it explicit that no v0.7.0 slice writes `architecture.yml` or `src/` before v0.6.0's release sha exists. Resolve re-verifies the cited symbols at that sha. |
| F11 | low | G4, P6, §7 | `max_candidates` is required but has no ceiling, and refusal happens only before grafting. The engine work a plan implies (N × pathways × (1 + `max_research`) × fallback templates) is neither reported nor bounded. | `EnumerationResult` reports the projected TS-search count, and the E2E gates N = 2 exactly. A ceiling can wait for v0.8.0's scheduler, stated as such. |
| F12 | low | G7, §8 | G7's gates omit ADR-0045's rule that "any `engine_error` exclusion … fails the acceptance record", which v0.6.0 applied to Tier 4 (and R29 to slice 14: "zero `face_mismatch`/`engine_error`"). | Add "zero `engine_error` / `face_mismatch` exclusions" to G7 and G8. |
| F13 | low | M4, G8 | The run-time construct (TS1a_n's forming bonds stretched) may not fail deterministically: P-RFO from a stretched start can still find the saddle. The draft already allows a unit-test fallback, but then G8 proves graft-time fallback only end to end. | Prefer a construct that fails by contract: a rank-1 template whose declared face is the opposite of the pathway's (with F2's gate, a deterministic `seed:face_mismatch_pathway`). Record the M4 result. |
| F14 | **high** | Rev 3 P16, US-014, US-009 | The embedding rules contradict each other. "Every string … HTML-escaped and JSON-encoded into `<script type=application/json>`" (P16) cannot hold together with "embedded bytes equal `run_data.json` byte for byte" (US-014). HTML-escaping the values corrupts the data contract, and plain `json.dumps` leaves a `</script>` or `<!--` inside a name free to break out of the element. The "a `<script>` label renders as text" check cannot run without a browser, and JS sinks (`innerHTML`) are untested. | Write **both** copies with JSON escaping (`<`→`<`, `>`→`>`, `&`→`&`, U+2028/2029). This is valid JSON and byte-equal, and data values are never HTML-escaped. JS writes text with `textContent`/`setAttribute` only. A Python static scan of `eta-view.js` forbids `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval`, `Function(`, string timers. Add a CSP `<meta>` (`default-src 'none'; connect-src 'none'`; scripts/styles as needed), verified in M12. |
| F15 | medium | Rev 3 P11/P16, G11/G13 | Host paths can reach the bundle. Cached failure rows store `str(exc)` (`ts.py:152–156`), which contains absolute paths: `xtb_subprocess: cannot run {argv[0]}` (`xtb_subprocess.py:258`), and mace `model file {path}` / `cannot load {path}` (`mace.py:107,135`). `redact()` scrubs only tokens (`engines/errors.py:13–17`). The no-path/username/hostname test runs on a **stub** store only. | `RunData` carries reason **codes**, not free-text messages, or applies a path/home/hostname scrubber with a test on real messages. Add the no-absolute-path, `$HOME`, username and hostname scan of the **real** slice-12 bundle as a G13 gate. |
| F16 | medium | Rev 3 P12, G10, G12 item 2, M11 | Frame capture is incomplete exactly where TJ needs it. Frames ride on `OptimizationResult`, but a failed or timed-out pre-relax (`OptimizationFailedError`, `CoreDisplacementError`, `PreRelaxTimeout`) returns no result and caches only `failed_reason`/`message`/`wall_time_s` (`ts_ensemble.py:201–220`), so its path is lost. An async `PreRelaxTimeout` can land between `engine.evaluate` and the append. `calc_new` evaluations mix trial points with accepted steps. geomeTRIC already writes an accepted-step trajectory to `params.xyzout` (`geometric_impl.py:361`), which is black-box **output**, not source. | Keep the frame list on the per-run tally, store it in failure payloads too, and make the append atomic (append after evaluate, inside a `try`). M11 compares `calc_new` frames with the `xyzout` output file (reading an output is not reading internals) and picks the one that labels accepted steps. |
| F17 | medium | Rev 3 M8, M10, bundle layout | Bundle size at enumeration scale is likely over the 25 MB ceiling. *Unverified estimate.* `run_data` is stored **twice** (the file plus the embedded copy). Each ensemble has seed + 10 samples × (a geomeTRIC pre-relax of O(10²) evaluations + a P-RFO path) at about 2 KB/frame, so megabytes per ensemble × 8 ensembles × 2 copies. "Display-only decimation" then conflicts with "run_data.json is the single contract" and with "embedded == file". The bundle is also committed per version. | Put decimation **in** `RunData` (`decimation_stride`, `n_frames_total`, full data kept in the store) so the contract stays honest. Measure M10 on a dry export before slice 08. Decide (resolve) whether the bundle ships one copy (embedded only, plus an export command that writes the file on demand). |
| F18 | medium | Rev 3 P17, M12, Risks | M12, one recorded smoke on a **stub**, is not enough for a gate TJ relies on. There is no known-answer check of mode animation (atom order, Å vs Bohr, normalisation) or of trajectory order, and the "2 imaginary modes" banner lives in JS. | Python renders a **JS-free static summary** into `index.html` (per TS: `n_imaginary`, the frequencies, gates, banners), so the audit never rests on JS alone. Compute the banner from `RunData.n_imaginary` in Python. Repeat M12 on the **real** slice-12 bundle with known-answer stubs (a mode that is a pure stretch of a named bond; a 3-frame trajectory with known coordinates), with screenshots kept in the evidence. |
| F19 | medium | Rev 3 P15, M9 | Vendored 3Dmol.js supply chain. The minified bundle may embed third-party code under other licences, so one `LICENSE-3Dmol.txt` may not cover it *(unverified)*. A self-computed sha256 proves only that the file did not change after download, not that it matches upstream. Network-reaching code paths (`$3Dmol.download`, CDN fallbacks) are not ruled out. | M9 records the npm `dist.integrity` (sha512) and verifies the vendored file against the published tarball. Inventory the licence banners in the min.js. Rely on the CSP `connect-src 'none'` (F14) plus M9's devtools network log. |
| F20 | low | Rev 3 P13, G10, G13 | Mixing cache rows across versions. `TSStep` and the new frame models are `CoreModel` (`extra="forbid"`), so v0.6.0 code reading a v0.7.0 row raises: stores are forward-only, which is loud but unstated. A reused store gives "no trajectory stored" silently in a Phase 3 bundle. v0.6.0's regression never compares `search_history` (`acceptance_record_v060.py:462`), so no fixture check breaks. | State that stores are forward-only. Add a G13 gate: every trajectory in the Phase 3 bundle has frames (no "missing" and no "no trajectory stored"). |
| F21 | medium | Rev 3 P11 versioning, US-014 | The versioning rule says "readers ignore keys they do not know", but `RunData` is pydantic with `extra="forbid"`. The Python reader (TJ's scripts, later views) therefore **refuses** an additive key from a newer v1 writer, which breaks the contract's own rule. | Keep a strict writer model and a separate **lenient reader** (`extra="ignore"`), and test that a v1 document with an unknown key loads. |
| F22 | low | Rev 3 P12, clean room | The capture point is sound: `calc_new` is the overridden engine hook (`geometric_impl.py:151–167`), and capturing there adds no new reliance on geomeTRIC internals. The existing wrapper already drives geomeTRIC's lower-level API (`GeometricLoop`, `OptParams`, coordinate classes; ADR-0024), and a comment names internal files (`geometric_impl.py:373–375`). The draft's "black box; nothing read" is stricter than the code it extends. | No change for v0.7.0 beyond capturing only in `calc_new` and reading only output files (F16). The lead may want TJ to know the ADR-0024 history. |
| F23 | low | Rev 3 slice count | The no-split call is sound: the bundle is TJ's Phase 3 instrument and cannot slip. Slice 08 is overloaded, though (components, writer, CLI, vendoring, M9, M12), and the JS half of it is not CI-testable. | Split slice 08 into 08a (vendoring, writer, CLI; Python-tested) and 08b (`eta-view.js` + M12) so each audit has one surface. Keep slice 04 in v0.7.0 unless the lead wants it lighter. |

**Counts (rev 1 + rev 3 delta):** 0 blockers, 5 high, 12 medium, 6 low (23 findings).
- Rev 1 alone: 0 blockers, 4 high, 6 medium, 3 low.
- The rev 3 delta adds F14–F23: 1 high, 6 medium, 3 low.

Folded-finding status is in Part D(a).
**Stop-the-feature:** none. F14 must be in the slice 07/08 contracts. F1–F3 belong in slices 02, 03 and 05 before any E2E. F4's residual must be decided before slice 10.

---

## Part B: Per-section analysis

### Intent & TJ decisions Analysis
* **Clarifying Questions:**
  - Q5 A reads "explicit product charge and multiplicity". Is "multiplicity is inherited unless declared" explicit enough, or must every entry state it?
  - The base is "TBD". Which v0.6.0 Phase 3 outcomes would change this draft (F10)?
* **What-If Scenarios:**
  - TJ's Phase 3 on v0.6.0 asks for a change to `ts_ensemble.py`'s exclusion reasons. P5's fall-through classification (F1) then silently changes meaning.
* **Points for Improvement:**
  - F10. Quote ADR-0045's decision text rather than paraphrasing it (F1).

### §1 Introduction & Goals Analysis
* **Clarifying Questions:**
  - G6: does "valid ensemble" include F2's pathway-face check and F12's zero-`engine_error` rule?
  - G7: which atom is the "cyclopropene CH2 site" on TS1a_x, stated as a rule (F7)?
  - G5: is an `unmappable` candidate counted toward `max_candidates`?
* **What-If Scenarios:**
  - **Rank 1 crashes.** The xtb process exits 128 on rank 1. Rank 2 runs, the candidate is `ok`, and the record says rank 1 failed `seed:engine_error`. G8's reason gate accepts it, and a host fault is now presented as a template result (F1).
  - **Mixed coverage.** The site covers only TS1a_n. The exo pathway keeps its unsubstituted template, `run_selectivity` accepts the caller's `reactant_key`, and an ethyl-vs-H ΔΔG‡ is reported (F3).
* **Points for Improvement:**
  - G3 adds the cross-node consistency invariant (F3).
  - G6 adds the fault classification (F1).
  - G7 adds the pathway face, the R orientation, and zero `engine_error`/`face_mismatch` (F2, F6, F12).

### §2 Confidence Mandate Analysis
* **Clarifying Questions:**
  - M3: are 192–819 s (slice 14, TS1a_n only) representative of the exo TS? TS1a_x ensembles at R18 sizes were never measured with a substituent.
  - M5: is the 8.1 GB RSS per ensemble or per process, and does it grow across ensembles in one pytest process?
* **What-If Scenarios:**
  - One HF-13 stall in each of two consecutive ensembles in one UMA command adds 1200 s to ~860 s of healthy work. A third stall crosses `timeout 3600`, and the E2E becomes a stop-and-report coin flip, which is the outcome R28 was written to avoid (F4).
* **Points for Improvement:**
  - **Settled without TJ: all four hold.** Schema 1 unchanged, single-component templates, no ranking and no CLI are each derivable and none needs TJ. The single-component refusal also avoids an undefined index-space rule. Sound.
  - M3 and M5 measure at the command level (F4, F5).

### §3 Scope Analysis
* **Clarifying Questions:**
  - "Any change to … the sampler or the scorer" is out of scope. Do F2, F3 and F6 (pathway face, composition check, R orientation) count as scorer or sampler changes? They are gates around them and can live in the selectivity node.
* **What-If Scenarios:**
  - Out of scope "charged or open-shell engine runs", without code that refuses them, means a library entry with `charge_delta = -1` runs anyway on the sampler's charge-0 bond perception (F8).
* **Points for Improvement:**
  - Put "the fault classification for fallback" (F1) and "pathway-level face/R-orientation gates" (F2, F6) explicitly in scope.

### §4 User Stories Analysis
* **Clarifying Questions:**
  - US-006: does the "fake engine" raise `EngineRuntimeError` (the real class) or a bare `EngineError`? Only the former tests the path that matters (F1).
  - US-002: what does "glob count" count (patterns or matched files), and per node or in total?
* **What-If Scenarios:**
  - US-004's byte-equal JSON passes while US-005's per-template charge is self-consistent and the candidate's nodes disagree (F3).
* **Points for Improvement:**
  - US-005 adds the cross-node test (F3). US-006 adds the cached-crash replay (F1). US-009's gate uses F13's deterministic construct.

### §5 Technical Specifications Analysis
* **Clarifying Questions:**
  - P5: on `graft_pre_relax_timeout` of rank 1, does the run fall through? A stall is a host/optimizer fault, not a template fault, so by F1's logic it should stop and report, not silently use rank 2.
  - P7: are forming bonds sourced from the node or from the template (F2)?
  - P8: "the fallback adds no cache rows of its own". Is `FallbackRecord` then re-derived on rerun from cached rows, including the rank-1 failure rows?
  - Heavy-run: does "no other eta E2E running" include eta seats in other rigs (metis builds are not eta; F5)?
* **What-If Scenarios:**
  - **Wrong diastereomer in the endo slot.** A rank-2 template with a re-ordered atom list maps the node's forming bonds onto the wrong atoms. The identity check measures the wrong pairs, and either fails (a harmless fall-through) or passes on a different reaction mode (F2).
  - **Index remap with fallbacks.** A multi-site graft onto rank 2 maps a later site's indices through rank 2's `index_map`, but the site was declared on rank 1's indices. P1 lists sites per (node, template), so this holds only if every fallback template has its own `SiteTemplateMap`. The draft should say so.
* **Points for Improvement:**
  - F1, F2, F3, F8, F9.
  - **Clean room: sound.** The enumerator uses eta's own `graft` and RDKit's public API. No nMap behaviour is needed, and no TS-optimizer or conformer-search source is read.
  - **Licence: sound.**
    - New core models are pydantic-only ("no numpy").
    - The enumerator lives in `mapping/`, which is not core.
    - geomeTRIC stays in the `opt-geometric` extra (ADR-0023); the ensemble pre-relax already needs it, as v0.6.0 did.
    - No ASE or Sella.

    Add an import-isolation test that `eta_rxncat.core` still loads no numpy or RDKit after `enumeration_models.py`.

### §6 Negative Constraints Analysis
* **Clarifying Questions:**
  - "DO NOT let `EngineError` / `EngineUnavailableError` fall through". As written this conflicts with ADR-0045 for `EngineRuntimeError` (F1). Which wins?
* **What-If Scenarios:**
  - "Run the updater exactly once per slice" while slice 01 needs ensure-node and apply-review first: run them in the wrong order, and the memory-noted phantom-dirty rerun recurs (F9).
* **Points for Improvement:**
  - Add "DO NOT fall through on a host/engine fault, including a cached `engine_error` or `graft_pre_relax_timeout`" (F1).
  - Add "DO NOT score pathways whose TS composition, charge or multiplicity differ" (F3).

### §7 Risks & Mitigation Analysis
* **Clarifying Questions:**
  - "Fallback hides real failures → EngineError propagates". This mitigation is not true of the code (F1). Is there another?
* **What-If Scenarios:**
  - "Combinatorial blow-up → required `max_candidates`" bounds graph count, not engine work (F11).
* **Points for Improvement:**
  - Add rows for wrong-face fallback (F2), mixed-coverage candidates (F3), R/H swap (F6), and charged candidates reaching engines (F8).

### §8 Success Metrics Analysis
* **Clarifying Questions:**
  - "E2E counts with skips = 0 under `ETA_RXNCAT_ACCEPTANCE=1`". Is `ETA_RXNCAT_XTB` asserted present in the proof too? Without it the xtb E2E skips, which the acceptance switch converts to a failure. That is good, but the proof should show both variables.
* **What-If Scenarios:**
  - Every G7 gate passes on ensembles that lost members to cached `engine_error` (F12).
* **Points for Improvement:**
  - Verdict gating on real suite counts and skips, `ETA_RXNCAT_ACCEPTANCE=1`, `ETA_RXNCAT_XTB`, `TMPDIR`, `timeout 3600` and host-check output kept in the proof are all stated. Sound, apart from F5's missing `ps` check.

---

## Part C: For TJ, and what I checked and found sound

### Questions only TJ can answer
**None filed.** Q-A1…A3 are already TJ's (rows 13b2ac08, 496e5fb7, 8c7a9c96), and I did not duplicate them.

The two items that could have been TJ's are resolvable by rule:
- the exo H choice (F7) generalises TJ's own slice 14 wording, "H16, the cyclopropene CH2 H anti to Cp";
- the HF-13 stall cap (F4) is a bound inside Q-A2 A, not an alternative to it.

If TJ answers Q-A1 = A, F1, F2 and F13 shrink to graft-time only. **No `question-for-tj` rows were created.**

### Verified and sound
- **Description lengths:** core 2000/2000 and species_runner 1994/2000 (`architecture.yml`), so the split and compression are needed.
- **HF-14 numbers** in the draft match the v0.6.0 SPEC: alignment 0.033–0.035 Å vs mirror 0.49 Å; n-propyl ETKDG clash 0.28 Å; walls 192–819 s; RSS 8.1 GB; 0 timeouts.
- **HF-13** (R28): 3 of 13 UMA TS1b_x(graft) runs; a 600 s guard via `PyThreadState_SetAsyncExc`, re-sent every 1 s, `PreRelaxTimeout(BaseException)` (`_deadline.py`). A timeout is cached with `budget_s` (`ts_ensemble.py:201–220`), so a rerun is deterministic: all hits, with the stall frozen into the record.
- **The M2 gate proposal** (0.15 Å, between 0.035 and 0.49) has a ~3× margin on both sides. It is keyed with no default. Sound, pending M2 on the exo TS.
- **The P3 rule** matches `graft`: the product charge and multiplicity come from the `GraftSpec`; `whole_input_charge_sum_holds_bool` is reported only (`graft.py:161–174`); parity is checked by `MolecularState` (pydantic `ValidationError`). Sound per template; the cross-node gap is F3.
- **`activation_free_energy`** refuses atom or charge non-conservation loudly (`barrier.py:101–109`). The silent gap is only in the scorer's ΔΔG‡ path (F3).
- **DV rows.** The DV-04 and DV-07 departures from the starter (declared rank over RMSD reordering; recorded refusal over `continue`) are the right calls.
- **Phase 3 gate:** candidates go to `tests/candidate_outputs/v0.7.0/`, the gate sits between slices 09 and 10, there is no promote right, and the draft forbids commits to the v0.6.0 branch. Consistent with ADR-0027.

---

## Part D: Rev 3 delta

**Judged:** `spec/active/Draft_PRD.md` rev 3, sha256 `28af13417a3371403a31d1bd6cfd848525ce0bc2c940ecaf434f237d92d92a0f` (821 lines), read in full. I checked the code at `feature/eta-rxncat-v0.6.0` HEAD `b67214b` (the v0.6.0 verdict, slice 12).

The architect's change-list rows were not needed: I judged the whole rev 3 text against the rev 1 findings. I did not read `spec/archive/` or `tests/candidate_outputs/`, and made no GPU or engine runs.

### D(a) Folded findings

| Id | Status | Reason |
|---|---|---|
| F1 | **closed** (in spec) | P5 has an allow-list of TS-validation reasons, and everything else stops the node with `stopped:<reason>`, including `seed:engine_error`, the `scf_convergence` class, `graft_pre_relax_timeout`, `stall_cap` and unknown reasons. US-006 uses a fake raising `EngineRuntimeError` through `run_transition_state`, plus a cached-row replay. M7 enumerates the real strings. This matches ADR-0045 and `ts.py:220–244`. |
| F3 | **partly closed** | G3, P1's `selectivity_sets` and P7's derived `reactant_key` close the enumerated path. But §6 and §7 promise a **scorer-side** refusal ("DO NOT score pathways whose TS composition …"), while §3 Out of scope forbids "any change to … the scorer". As written, the composition check can live only in `enumerated_pathway_inputs`/the runner, and a direct `score_selectivity` caller with a hand-built `reactant_key` stays unprotected (`selectivity.py:87` compares `reactant_key` only). Resolve either allows that one additive refusal in the scorer or narrows §6 to the runner path. |
| F4 | **partly closed** | The stall cap (k = 2), one unit per command and a worst case of healthy max + 600 + 2 × 600 ≈ 2619 s < 3600 s (on slice 14's 819 s max, TS1a_n only) bound the command. Two residuals: (1) the exo unit's healthy max is unmeasured (M3); (2) P5 makes `stall_cap` **stop the node** even when the ensemble kept members. With k = 2 and about 2 % per pre-relax, P(≥ 2 stalls in one 10-sample ensemble) ≈ 1.6 %, so roughly 12 % over 8 ensembles that G7 fails on a host stall. *(The rate is R28's TS1b_x-graft rate; unverified for alkyl grafts.)* Recommend: `stall_cap` with ≥ 1 valid member is recorded and reported, not a stop (Q-A2 A says "report"), and a stop only when no member is valid. |
| F5 | **closed** | `ps` for other rigs' heavy processes, the command-level RSS (M5), a re-check between units, and "No GPU use while v0.6.0's verdict or any metis heavy run is on the host". The `ps` threshold is resolve's. |
| F8 | **closed** | The typed refusal `charged_run_not_supported_v070` in `run_ts_with_fallback` (P5), §6, and the G5–G6 metric. |
| F9 | **partly closed** | There is a 10-step sequence with counts before and after, apply-review before a single updater run. Two residuals, verified by reading imports: (1) `ts_ensemble.py:21–65` imports **mapping, engines and thermo**, which the proposed selectivity edges (species_runner, core, conformers, optimize, store) omit. (2) `orchestrator/__init__.py:25,49` (which stays in species_runner) lazily re-exports `selectivity` and `ts_ensemble`, so species_runner → selectivity **and** selectivity → species_runner is a cycle, contradicting "no back-edge into selectivity". Fix: move the re-exports, or move `__init__.py` ownership to selectivity, and add the missing edges. |
| F10 | **closed** | "No v0.7.0 slice writes `src/` or `architecture.yml` before that sha exists", with a symbol re-verification list. HEAD has moved to `b67214b` (the v0.6.0 verdict). |
| F12 | **closed** | Zero `engine_error`/`face_mismatch` is gated in G7, G8 and §8. |
| F2, F6, F7, F11, F13 | open (left to resolve, as the draft says) | Consistent with rev 3. F7's pre-agreed endo-only fallback (M1) is now in the draft. |

### D(b) New parts

#### Frame capture (P12, G10, M11) Analysis
* **Clarifying Questions:**
  - Does one ladder run construct a new `Bridge` per ladder step (`geometric_impl.py:370`)? The frames must then carry `ladder_step` from the caller, not from the bridge.
  - Is "frames = `n_engine_calls`" (§8 G10) true when the tally is shared across ladder steps?
* **What-If Scenarios:**
  - A `PreRelaxTimeout` at 600 s: the most suspicious path TJ would want to see is exactly the one not stored (F16).
  - geomeTRIC evaluates trial steps that are rejected. TJ sees the path "jump back", reads it as a broken optimization, and rejects a good TS. The label helps, but an accepted-steps view is the honest one (F16).
* **Points for Improvement:**
  - F16, F22. The P-RFO side is sound: eta's own `TSStep` already records accepted and rejected steps (`core/ts_models.py:73–87`), and adding the geometry is an additive optional field.

#### Cache/payload under ADR-0016 (P13) Analysis
* **Clarifying Questions:**
  - Does any cached payload hash or byte-compare whole rows (candidate digests, `second_run_equal_payload`)? `second_run_equal_payload` is a same-code rerun gate (`tests/e2e/t3.py:230`), so it is unaffected. v0.6.0's regression skips `search_history`.
* **What-If Scenarios:**
  - A v0.7.0 E2E pointed at a store that a v0.6.0 run warmed hits every row and produces a bundle with no trajectories. Nothing fails (F20).
* **Points for Improvement:**
  - F20. The key is genuinely unchanged: frames are payload-only, and `build_stage_key` takes (state, stage, engine) (`store/keys.py:104`). Sound.

#### Run-data contract (P11, US-014) Analysis
* **Clarifying Questions:**
  - Are `RunData` floats written with fixed precision (P16) while the pydantic round-trip is "byte-equal"? Fixed-precision text does not round-trip float bytes, so the test must compare re-serialised text, not values.
  - Is `schema_version` a `Literal[1]` in the writer and an `int` in the lenient reader?
* **What-If Scenarios:**
  - TJ's script, on a v1.1 writer that added `trajectories[].kind = "irc"`, fails validation under `extra="forbid"` (F21). An additive enum value is also a meaning change for readers that switch on `kind`, so P11's rule should say whether new enum members bump the version.
* **Points for Improvement:**
  - F21. State in the versioning rule that **new enum values are a version bump**, or that readers must tolerate unknown `kind`s.
  - The drift test (committed schema == `model_json_schema()`) is sound. Pin the pydantic major in the test name or message, because schema output changes across pydantic minors.

#### HTML security (P16, US-009) Analysis
* **Clarifying Questions:**
  - Which strings come from outside TJ's own YAML? Engine version strings, model names, failure messages (F15) and library entry ids.
* **What-If Scenarios:**
  - A species label of `</script><img src=x onerror=…>`: with plain `json.dumps` it ends the data element and runs in the `file://` page. That page's privileges vary by browser; older Firefox policies gave `file://` pages same-directory read access. Practical impact is low because the inputs are TJ's own, but the page also breaks visibly (F14).
  - A failure message containing `/home/<user>/…` is committed into `tests/candidate_outputs/v0.7.0/review/` and later pushed with the release (F15).
* **Points for Improvement:**
  - F14, F15.
  - Sound: no network loads (§6), classic scripts and embedded JSON for `file://` (browsers do block `fetch` and module scripts on `file://`), and no timestamps or usernames.

#### Vendored JS (P15, P17) Analysis
* **Clarifying Questions:**
  - Is `eta-view.js` covered by the ruff/mypy exclusions only, or by any check? A Python test that it parses is impossible without a JS engine, so the F14 static scan is the one machine check.
* **What-If Scenarios:**
  - A seat re-vendors 3Dmol for a bug fix, the self-hash test is updated in the same commit, and nobody compares it with upstream (F19).
* **Points for Improvement:**
  - F19.
  - Sound: no npm, node or build step in the repo; MIT for `eta-view.js`; 3Dmol is an output asset that no Python module imports. The licence (BSD-3) is per the draft and must be re-verified at source in M9, which this seat did not do (no network).

#### Untested JS as a Phase 3 gate (M12) Analysis
* **What-If Scenarios:**
  - `modeAnimator` scales the displacements in Bohr while the coordinates are in Å, so the mode looks 1.9× too large. TJ judges amplitudes by eye and may misjudge which atoms dominate (F18).
* **Points for Improvement:**
  - F18: a JS-free static summary plus known-answer smokes on the real bundle.

#### Bundle size and frame storage (M8, M10) Analysis
* **Points for Improvement:**
  - F17. M8's "≤ 0.5 MB/row" is plausible for one TS search, but it is per **row**, and an ensemble has ~22 optimization rows (11 pre-relaxes + 11 searches). Report per ensemble and per E2E, not per row.

#### Scope (13 slices) Analysis
* **Points for Improvement:**
  - F23. The no-split call is sound, and slice 04 is the only clean deferral (P1 priority, unused by the E2E).

### D(c) TJ questions
**None filed.** All new findings are technical.

M11's labelling question ("evaluations incl. trial points" good enough?) is already routed by the draft to a TJ row if M11 fails. F16's accepted-steps alternative may remove the need for it. **No `question-for-tj` rows were created.**

---

**Next step:** run `/hyper-resolve` to triage these findings.
