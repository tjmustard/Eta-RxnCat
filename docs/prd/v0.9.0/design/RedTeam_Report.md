---
hacf_type: RedTeam_Report
hacf_status: final
target: spec/active/Draft_PRD.md (sha256 7391d16361d24c7d8398570866737ffd2a8d96bc41aea839159bbf553c393bd1) + Amendment 1 (sha256 6c631e1a4dc9a575700b01b7fd21a87c4d4d245ec64f0efc8eb6ea45a7225f94)
for: /hyper-resolve (compile mission release-0.9.0)
lore_refs: [ADR-0003, ADR-0019, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049, ADR-0065, ADR-0070]
---

# RedTeam Report: eta v0.9.0 (topology audit, summary reports, views, Tier 5, five-tier harness)

**Red team, 2026-12-01.** This report judges the draft and Amendment 1 (TJ's Q-C1..Q-C7 answers;
Q-C5 = B adds a new frequency view). The code was read at `feature/eta-rxncat-v0.8.0` HEAD `9702c28`.
The draft cites `4ce1061`; since then only slice 15's audit-PASS chore has landed.
`missions/release-0.8.0/SPEC.md` was read as the v0.8.0 contract.

Lore: `hyper_lore.py list --json` returns 51 CANON, 20 PROPOSED (all `origin: agent`), 1 RETIRED
and 1 SUPERSEDED. No PROPOSED node has `origin: user-decision`, so the binding set is the CANON set.
Code graph: `hyper_codegraph.py search` returned `status: ok` (backend codebase-memory-mcp). The
findings below rest on direct reads of the cited files.

Nothing heavy was run. Each finding that needs a measurement names the command for resolve.

## Findings register (by severity)

| Id | Sev | Finding | Recommended resolution |
|---|---|---|---|
| C-1 | **C** | Adding `RunPlan.topology_policy` (and the binding field `spectator_rings`) with a default changes `plan_sha256` for **every existing plan**. The digest is `sha256(canonical_json(plan.model_dump(mode="json")))` (`orchestrator/scheduler.py:1391`), and that dump includes defaults. `review/export.py:1193-1196` recomputes the digest from the loaded plan and raises `ExportError` on a mismatch. So v0.9.0 could no longer export any v0.8.0 `scheduler_run.json` (the v0.8.0 Phase 3 runs, the e2e8 Tier 4 records). R9's run↔plan pairing would break the same way. That contradicts G3 ("v0.8.0 documents still read") and the draft's "existing plans load unchanged". | Make every new plan field **digest-neutral**: a `model_serializer` that omits it at its default, following the `SchedulerRun._omit_empty_review_lists` pattern (`core/run_plan_models.py:666`). Add a test that the `plan_sha256` of every committed v0.8.0 plan (`tests/e2e/data/e2e8/*.plan.yaml`, e2e5) is unchanged under v0.9.0, and one that `export` still accepts a v0.8.0 run+plan pair. Name this contract in §Contracts. |
| H-1 | **H** | PM1 as written breaks ADR-0040 (CANON). The ADR needs UMA ΔE‡ **plus the UMA quasi-RRHO correction** at the literature geometries, with the FD Hessian at each TS meeting A2. PM1 lists UMA "single points" only, and a bimolecular ΔE‡ is not comparable with the ΔG window: the entropy term is about 10 kcal/mol. The O-vs-N assertion is also likely to miss the ADR's 1 kcal/mol margin. "> 1.0" needs a projected ≥ 2.0, but the gas-phase B3LYP ΔE gap is 1.48 (§2.2), and Amendment 1 adds a second gap (dimethylamine inversion, literature −3.7). The draft asks TJ only after PM1, which itself waits for the v0.8.0 push: a critical-path stall. | PM1 computes UMA ΔE + UMA qRRHO (FD Hessian) for the enamine, PhNO, O-Anti-10, N-Anti-12, O-Syn-11, the dimethylamine enamine, O-13 and N-14. It projects the span and both signed gaps (proline N−O > 1.0; dimethylamine N−O < 0, i.e. N-major) with the 1 kcal/mol margin, plus A2 at every TS. **TJ row filed: Q-R1** (the fallback if the margin is missed; Recommended A is to assert the direction only and report the size). Fold its answer into R19/T5 before compile. Command: `timeout 3600 python3 <scratch>/pm1_t5_uma.py --out <scratch>/pm1` after a separate blocking host check (12 GiB floor). |
| H-2 | **H** | Tier 5 transcription integrity is weaker than the project's own precedent. v0.5.0 HF-1 had two independent transcriptions (spec-resolve, then execute), checked byte-equal, with the sha256s pinned in the mission (`tests/e2e/data/e2e5/SOURCES.md`, "Tier 3 (v0.5.0)"). R14 has one builder transcribing in slice 03. The checker is also circular: "SCF energy in its comment line equal to the SI's" compares the transcriber's own comment line with itself unless the SI value comes from somewhere independent. TJ confirms only at slice 05's Phase 3, after the heavy run, so an error found there invalidates the whole heavy slice. Amendment 1 (Q-C3 A) adds three more structures (dimethylamine enamine, O-13, N-14). Note: TJ's builder already has `proline_enamine_anti`, `nitrosobenzene` and two TS files, but its O-anti TS literal declares **35** atoms, not 37, so the SI is the right source for the TSs. Say this in SOURCES. | Follow HF-1: resolve transcribes first (`pdftotext` per page plus a fixed atom regex, coordinates copied verbatim) and pins each file's sha256, SI page and SI energies in the mission; slice 03 re-transcribes and must match byte for byte. The checker asserts the pinned SI energies and sha256s, not the comment line. Put the transcription-confirmation questions (indices, the N-Anti-12 H 34→36 remap, the derived SMILES) in a **non-blocking early TJ row** at slice 03's close, so a correction lands before slice 05. Still, only TJ confirms, and the data lives in `tests/e2e/data/`, never `tests/fixtures/`. |
| H-3 | **H** | M1 (R8) cannot run as written. "Every committed start/end geometry pair" does not exist: promoted runrecords hold the **final** `species[].state` and only a `start_sha256` (e.g. `tests/fixtures/v0.7.0/v070_enum_ethyl_endo_uma.json` `/reported/members[0]/start_sha256`), and `tests/e2e/data/e2e5/xyz/` holds single literature geometries. A builder following R8 measures nothing, or invents pairs. | Redefine M1 as perceived final geometry vs **declared graph**: the SMILES graph (RDKit `AddHs`, pool atom order) for species, and the template graph minus the forming bonds for TSs. Inputs are every promoted runrecord state and every e2e5/e2e8 xyz. Report the count of differing structures and which bond pairs differ, with distances. Keep the stop-and-report rule. |
| H-4 | **H** | The audit's reference and its place in the species flow are undefined, and both change energies. (a) A minimum's "start" is an ETKDG embedding or a seed geometry (`species.py:543-567`). Its ground truth is the SMILES graph, and a seed geometry can disagree with it. (b) `run_species` applies `dedup` and then `energy_window` against the lowest optimized energy (`species.py:802-808`), before frequencies and the push. If the audit runs after that, a topology-changed member that is the lowest (e.g. a proton shift) has already pushed legitimate members out of the window. "Re-deduplicated and re-weighted" (R3) hides this. (c) The default `gate` silently changes results for existing plans. | Audit each member's end against the SMILES graph (the end perceived with `perceive_bonds`; check the start's perception against the same graph too). Insert it **right after `runner.optimize`** (before `dedup`/`energy_window`) and again after each push (before `_dedup_after_push`), using a `dropped` reason. Then `build_ensemble` weights the survivors with no special re-weighting step. R4's species half is already covered: refine's `reoptimize` calls `run_species` (`refine.py:13-16`). Record in the CHANGELOG that `gate` is the new default, and list in the Phase 3 row any Tier 1–4 member it excludes. |
| H-5 | **H** | Amendment 1's frequency "spectrum": eta stores **no IR intensities**. `grep -rn intensit src/eta_rxncat --include='*.py'` finds nothing; the frequency stage keeps energy + Hessian (`species.py:7`), and UMA has no dipole. RunData `FrequencyEntry` does hold the full `frequencies_cm1` list (`review/run_data.py:402`), so a stick plot of mode positions and a mode table are buildable. An intensity spectrum is not. | **TJ row filed: Q-R2** (Recommended A: equal-height stick SVG labelled "mode positions (no intensities)", imaginary modes marked, plus the mode table). Render it as inline `<svg>` from Python: the CSP (`bundle.py:44-46`) needs no change, since inline SVG with no script is unaffected and `style-src 'unsafe-inline'` already holds. That means no JS library and no licence work. Render it for the lowest member of each species and for each chosen TS, not every member, to stay inside the export budget (`ExportBudgetError`). Contract: a `FrequencyView` built from the existing `FrequencyEntry`, with no new RunData field. |
| M-1 | M | The Tier 5 cycle is one pair: I0 = enamine + PhNO, T0 = O-Anti-10. In a one-pair cycle TDI = I0 and TDTS = T0 by construction, TOF > 0 always holds, and the span is exactly ΔG‡(O-Anti-10) relative to the separated enamine + PhNO. This matches TJ's spec, but "first computed catalytic cycle" overstates what is computed. Also: (a) Δn = −1, so the span window needs R17's 1 atm → 1 M conversion, which R19/T5 does not state. (b) `analyze_cycle` returns `not_exergonic` when ΔG_r ≥ 0 (`energetic_span.py:250-251`). R22 makes GFN2 *window* misses report-only, but a refusal is not a window, so a GFN2 refusal would fail "ΔG_r finite / span present". | Keep the cycle. Call it a "minimal one-pair cycle (span = ΔG‡ vs separated enamine + PhNO)" in docs and the Phase 3 row. Label the TDI/TDTS/TOF rows as wiring checks, and gate the physics on the span, the gaps and topology. State the span-window conversion in the T5 row. Make a GFN2 `not_exergonic` reported, not failed. |
| M-2 | M | TS records will show false spectator changes in Tier 5. The proline TSs transfer the COOH proton, and the O–H/N–H perception cutoffs are 1.261/1.326 Å at covFactor 1.3 (`(Rcov_i+Rcov_j)×1.3`, RDKit radii), right at a TS's stretched O–H. `allowed_changes` = forming bonds only (R5), and "spectator = both atoms outside the active set" (T2) means the proton H must be inside the active indices. R14's O-Anti-10 set `[1,2,3,17,18,19,20]` is not shown to contain it. | Classify any bond with ≥ 1 active atom as `active_*` (record-only for TSs). Have the slice 03 checker assert that the transferring H is in each TS's active set. T1's choice of 1.3 over the zip's 1.25 is sound (one perceiver, ADR-0036). The two factors differ only in the 1.21–1.26 Å O–H band, which is where the TS proton sits. |
| M-3 | M | `SchedulerRun.topology_audits` contract. (a) It must be omitted when empty, or v0.8.0-shaped records change bytes. (b) R7 puts it **in** `result_projection`, but v0.8.0 keeps its review lists out (`run_plan_models.py:633-634`). Including it changes every run's projection sha (slice 14 compared projection `8ab64070…`). (c) Full `bonds_start`/`bonds_end` per member × stage × level bloats the records and the bundle. | (a) Add it to the omit-when-empty serializer. (b) Keep it out of `result_projection` like `ts_units`, or state that projection shas change and why. (c) Store `changes`, counts and `fragments_*` only; the bond lists can be re-derived from the stored geometries. |
| M-4 | M | Summary contracts are under-specified. (a) `runs` order follows the CLI argument order, so the same inputs give different bytes. (b) `--plan` is paired with `RUN_JSON` by position. (c) The candidate ranking is never exercised by a real run: `RunPlan.candidate` is one per plan (`run_plan_models.py:246`), no tier plan has one, so `candidates.csv` is empty for all ten harness runs, while G2 claims "from real `scheduler_run.json`". (d) The Q-C6 key "ΔΔG‡ then ΔG‡" has no defined ΔG‡ source in `SchedulerRun` (`SelectivityResult.per_pathway` only). (e) `ranking_value` + `ranking_unit` breaks the unit-suffixed-key rule (SR-4). (f) `ratio` may be `inf` (ADR-0065 is PROPOSED, not binding). (g) `change_kinds` is a list in a cell. (h) The CSVs carry no schema version. | (a) Sort runs by `(plan_sha256, eta_version, run file sha256)`. (b) Pair by recomputed `plan_sha256` (after C-1) and refuse unmatched or duplicate runs. (c) Say that ranking is proven by unit tests over synthetic multi-run records; add one real ranking row from the v0.8.0 Tier 4 mapped runs only if they carry a candidate (resolve checks). (d) Define the key as `ddG_dagger_kcal_mol` desc, then `per_pathway[major].dG_dagger_kcal_mol` asc, then `candidate_id`. (e) Use a `ranking_value_kcal_mol` column. (f) Write `Infinity` in the CSV and JSON per the existing `SchedulerRun` serializer, and cite it as that code, not as ADR-0065. (g) Sorted, `;`-joined. (h) `summary.json` records `csv_columns` per table under `SUMMARY_SCHEMA`. |
| M-5 | M | Schedule: PM1–PM3 are heavy, serial and **before compile**. The draft says compile waits for PM1, but only Tier 5 depends on PM1. Amendment 1 grows slice 02: summary + CLI + RunData sections + three views. | Compile right after the v0.8.0 push and run PM1–PM3 in parallel with slices 01–02 (offline). PM1's verdict gates slice 03's T5 rows and slice 04, not the compile. Split 02 into 02a (reporting + `summary` CLI) and 02b (RunData sections + topology/conformer/frequency views), since each audits faster alone. Six heavy-free slices plus one heavy slice remains the shortest auditable path. |
| M-6 | M | Citations (TJ rule) are incomplete. R16 adds Cheong & Houk to README References, but no v0.9.0 E2E doc or tutorial re-cites the five tiers' papers (Liu 2013 DOI 10.1021/ja408437u, Paton 2011, Cheong & Houk 2004) or Grimme 2012. `summary.json`/CSV show ΔG and carry no reference. The Cheong & Houk DOI is left to the builder ("to be verified"). | Resolve verifies the Cheong & Houk DOI against the publisher before compile and pins it. Slice 05 (or 06) writes `docs/prd/v0.9.0/E2E_FIVE_TIER.md` re-citing all three SIs and Grimme 2012 (DOI 10.1002/chem.201200497). `summary.json` gains a `references` list (Grimme 2012 whenever a ΔG column is written). Every DOI is verified, never invented. |
| M-7 | M | R25's Phase 3 body needs "the audit's exclusions (with structures)" and cycle numbers. Those live in the candidate outputs, which SR-3 and ADR-0027 forbid any seat to read once committed. | Slice 05 derives the Phase 3 body from its own run's scratch outputs and from `ACCEPTANCE_RESULT.json` before the candidates-only commit, and says so in its proof. |
| M-8 | M | Heavy-run feasibility. (a) Tier 3 re-runs TS1b_n **mapped** on UMA, and the HF-13 graft family has a recorded UMA stall mode (v0.8.0 slice 14: stalls killed at 90 s). (b) PM2 sizes walls from v0.8.0 proofs plus one GFN2 Tier 1 run. The biggest new cost is the 37-atom Tier 5 TS ensembles on both engines, plus the Q-C3 dimethylamine pair, and none of that has been measured. (c) The run count is now 10 tier × engine runs plus the variant. | (a) Keep v0.8.0's stall budget/cap in the harness plans and count stalls in the acceptance record. (b) PM2 adds the PM3 GFN2 TS timing and a UMA TS ensemble timing at O-Anti-10 (in PM1's call), and sets per-command `timeout`s at 2× measured. (c) Slice 05 orders the runs so Tier 5 UMA goes first: it is the one most likely to need TJ. A cap kill is stop-and-report (SR-2). |
| L-1 | L | SR-2's announce path is ambiguous. The brief wants the HACF lead told before and after each heavy run; the draft routes it through "the lead". Committed SPECs must not carry seat addresses (SR-1). | Name the roles: the seat tells the eta lead, and the eta lead tells the HACF lead, before and after. No addresses in the slice text. |
| L-2 | L | R12's "optional 3Dmol highlight of changed bonds" needs JS in `eta-view.js`, contradicting "no new JS". | Drop it, or scope it as a named JS change in 02b with the CSP check. |
| L-3 | L | R4 is only partly needed. Species refinement already runs through `run_species` (H-4), and no DFT runs in v0.9.0, so R4's TS half is exercised only offline. | R4 shrinks to the TS record in `refine.py`, with a fake-engine unit test. |
| L-4 | L | The base description is stale. v0.8.0 now has slices 18–21 beyond 17, and HEAD is `9702c28`. | Resolve re-derives everything at the v0.8.0 release sha, as the draft already says. |
| L-5 | L | Amendment 1 (Q-C2 B) puts the PhNO dimer pathway out of scope, but §3 doesn't list it yet. | Add it to §3 Out of scope. |
| L-6 | L | Q-C4 was answered by the advisor as routine, yet `gate` changes energies of existing plans (H-4c). | Note for the lead: list the exclusions in the Phase 3 row so TJ sees the effect. No re-ask. |

## Section analyses

### Header, TJ decisions and lore Analysis
* **Clarifying Questions:** Which v0.8.0 slices after 17 (18–21) change APIs the draft cites, such as the refine chain or the scheduler export records? Does the Publish rule apply to `spec/active` exports only after scrubbing (R27)?
* **What-If Scenarios:** TJ's later answers (Q-R1, Q-R2) arrive after compile. A one-line change to R19/R12 would then need replan mode.
* **Points for Improvement:** Fold Amendment 1 and Q-R1/Q-R2 into the mission's TJ table verbatim. Cite ADR-0040's qRRHO clause in PM1 (H-1). The draft obeys every CANON node it lists apart from the PM1 gap. It repeats no graveyard node (ADR-0012 RETIRED, the SUPERSEDED ADR-0037).

### 1. Introduction & Goals Analysis
* **Clarifying Questions:** Does G1 "TS gates unchanged" also promise "minimum energies unchanged where no change is found"? It should, and a regression test on the v0.8.0 e2e8 projections can prove it.
* **What-If Scenarios:** A Pd–P dissociation in v0.10.x is caught, but an agostic C–H…Pd contact near the cutoff flips between conformers and excludes good members. That is out of scope for v0.9.0, but the `report` policy is the escape hatch.
* **Points for Improvement:** G3 gains the frequency view (Amendment 1) and the C-1 digest test. G4 gains the dual transcription (H-2).

### 2. Confidence Mandate Analysis
* **Clarifying Questions:** Does "projected span" in risk 2 include qRRHO? ADR-0040 says it must.
* **What-If Scenarios:** PM1 fails on both gaps, TJ is away, and compile stalls. Q-R1 removes that wait.
* **Points for Improvement:** 7/10 is fair after the fixes. Without C-1 and H-3 it is lower: the digest break and the unrunnable M1 were not counted.

### 3. Scope Analysis
* **Clarifying Questions:** Is the dimethylamine variant mapped or unmapped? Amendment: unmapped (Q-C3 A). The slice 03 data then includes three more 3D structures.
* **What-If Scenarios:** Q-R2 = B pulls engine-adapter work (xtb intensities) into a release whose Out of scope says "no change to cache payloads".
* **Points for Improvement:** Add the dimer pathway to Out of scope (L-5), and "IR intensities" too unless Q-R2 = B.

### 4. User Stories Analysis
* **Clarifying Questions:** US-003 "Infinity as in ADR-0065 context": ADR-0065 is PROPOSED. Cite the code instead (M-4f).
* **What-If Scenarios:** US-004 passes on synthetic data only (M-4c).
* **Points for Improvement:** US-005 gains the frequency view and Q-R2's wording. US-006 gains the pinned sha256s and the dual transcription. US-008 is relabelled the "minimal one-pair cycle" (M-1).

### 5. Technical Specifications Analysis: audit (R1–R8)
* **Clarifying Questions:** What reference graph does a minimum use (H-4a)? Where exactly is the audit inserted (H-4b)? Is the proton H in each TS's active set (M-2)?
* **What-If Scenarios:** A proton-shifted lowest member evicts the true conformers through the energy window before the audit sees them. Or a seed geometry (Tier 5 enamine from the SI) is perceived differently from its SMILES and every member is "changed".
* **Points for Improvement:** H-3, H-4, M-2, M-3. Keep T1 (one perceiver, 1.3). It is consistent with ADR-0036 and `ts_ensemble.py` gates, and the zip's 1.25 would make the audit disagree with `connectivity_changed`.

### 5. Technical Specifications Analysis: reports and views (R9–R12 + Amendment 1)
* **Clarifying Questions:** What is the ΔG‡ source for the ranking tiebreak (M-4d)? What does the spectrum plot show (Q-R2)?
* **What-If Scenarios:** Two runs of one plan collide on `plan_sha256`. A v0.8.0 run cannot be summarized at all (C-1). A per-member SVG pushes the bundle over budget.
* **Points for Improvement:** C-1, H-5, M-4, L-2. The frequency view needs no new RunData field, because `FrequencyEntry.frequencies_cm1` holds it. The architect's estimate of about one task holds with the per-structure limit.

### 5. Technical Specifications Analysis: Tier 5 data (R13–R16)
* **Clarifying Questions:** Where do the independent SI energies the checker compares against come from (H-2)? Which DOI, verified by whom and when (M-6)?
* **What-If Scenarios:** A sign or column slip in a 37-atom transcription passes the formula and degree checks, but the TS lands on the wrong stereoisomer. TJ catches it only after the heavy run.
* **Points for Improvement:** H-2, M-1. Never write the SI file name in a committed file; cite the DOI and page only, as the draft says.

### 5. Technical Specifications Analysis: harness (R17–R22)
* **Clarifying Questions:** Does T4 "as v0.8.0 slice 14" compare projection shas? If yes, M-3b decides whether those shas hold.
* **What-If Scenarios:** A GFN2 `not_exergonic` refusal fails T5 on GFN2 (M-1b).
* **Points for Improvement:** R21's "each row can fail" proves the machinery. Add one physics-level mutation per tier, such as a swapped O/N TS energy, so the gaps' sign assertions are shown to bite.

### 5. Technical Specifications Analysis: heavy E2E, Phase 3, verdict (R23–R27)
* **Clarifying Questions:** Who runs the M12 render check if the bundle includes candidate data the seat may not read? Run it before the candidates-only commit (M-7).
* **What-If Scenarios:** A stall cap in Tier 3 UMA ends the slice after Tier 5 has already passed. Order the runs as in M-8c.
* **Points for Improvement:** M-7, M-8. R27 matches `tools/publish_scrub.py export SRC DEST` (one file per call), so two calls are needed.

### 5. Slice rules, measurements, blast radius, plan Analysis
* **Clarifying Questions:** Does resolve run `hyper_ledger.py impact --files …` at the release sha? It should, and also for `review/export.py`, which C-1 touches.
* **What-If Scenarios:** The resolve seat runs PM1 while a v0.8.0 build seat is still on the GPU. The heavy-run rule's host check is in its own call, and the lead's announcement covers this.
* **Points for Improvement:** M-5 (decouple PM1 from compile; split slice 02), L-1. Add `review/export.py` to the blast radius (C-1).

### 6. Negative Constraints Analysis
* **Clarifying Questions:** "DO NOT change … RunPlan fields that exist" leaves `plan_sha256` stability unstated. Is it meant?
* **What-If Scenarios:** A builder adds `topology_policy` exactly as specified and breaks export (C-1) without breaking any listed constraint.
* **Points for Improvement:** Add: "DO NOT change `plan_sha256` or the projection of any existing plan or run"; "DO NOT plot intensities eta did not compute".

### 7. Risks & Mitigation Analysis
* **Clarifying Questions:** "Gating minima changes earlier tiers' results — low" rests on M1, which cannot run as written (H-3).
* **What-If Scenarios:** Both Tier 5 UMA gaps miss and the release carries a red tier.
* **Points for Improvement:** Add rows for C-1 (digest break), H-5 (spectrum with no intensities) and M-8a (UMA graft stall).

### 8. Success Metrics Analysis
* **Clarifying Questions:** G2: "two real files", whose? Name the v0.8.0 e2e8 records once C-1 holds.
* **What-If Scenarios:** G6 passes with UMA windows under "PM1's TJ ruling", which is undefined until Q-R1 is answered.
* **Points for Improvement:** G1 adds "existing projections unchanged where no exclusion". G3 adds the digest and export test (C-1) and the frequency view. G4 adds the pinned sha256s (H-2).

## New TJ rows (advisor, tagged question-for-tj)

- **Q-R1**: the Tier 5 UMA O-vs-N gap fallback if PM1 misses the ADR-0040 margin (Recommended A: assert the direction, report the size).
- **Q-R2**: what the frequency view's spectrum shows when there are no IR intensities (Recommended A: a stick plot labelled "mode positions", plus the mode table).

Row ids are in the hand-off note to the lead.

**Next:** run `/hyper-resolve` to triage these findings and compile mission release-0.9.0.
