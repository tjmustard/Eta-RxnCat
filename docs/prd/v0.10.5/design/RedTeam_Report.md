# RedTeam_Report: eta v0.10.5, charged closed-shell species, G-E and the v0.10.4 dedup follow-ups

**Red team, 2026-12-10.** Row `<queue-item>`. For resolve (`/hyper-resolve`).

- **Input:** `spec/active/Draft_PRD.md`, sha256 `35ef3343948f6e45859f9c0e8bc49c09ea71c35fa2f06b8299b22cb7507a805a`
  (checked before starting; it matches the brief).
- **Code facts:** read at `ee61631` (HEAD). `git diff --stat ee61631 -- src tests` is empty, so the
  working tree's `src/` and `tests/` are that sha. Nothing in the tree was changed; this file is the only
  write.
- **Checklist:** the 12-04 report `drafts/v0.10.4-precompile/RedTeam_Report_rev1.md`. Every finding there
  was re-derived from today's code (closure table at the end), not copied.
- **Lore:** `hyper_lore.py list --json` (106 nodes). Read in full: ADR-0094, ADR-0098, ADR-0101 (all
  CANON). Statuses checked for ADR-0034/0035/0044/0047/0050/0093/0099/0100 (below).
- **Code graph:** `hyper_codegraph.py search` returned `status: stale_index` (index at `d0b3558`, HEAD
  `ee61631`), so the blast radius below comes from `git grep` plus `hyper_ledger.py impact`.
- **No engine ran.** No host job. No third-party code was read; no licence check was needed for this
  stage. Eta_Scripts/nMap, `spec/archive/` and `tests/candidate_outputs/` were not opened.
- **DOIs re-verified at Crossref (api.crossref.org, 2026-12-10):** `10.1021/jp0031000` (J. Phys. Chem. A
  105, 895–904, 2001; no licence listed), `10.1002/chem.201200497` (Chem. Eur. J. 18, 9955–9964, 2012),
  `10.1021/acs.jctc.6c00545` (J. Chem. Theory Comput. 22, 6118–6127, 2026). I did not re-open the
  Parthiban PDF; 13.61 kcal/mol rests on the 12-04 red team's reading of TJ's copy and the architect's.

## Findings register

| Id | Sev | Section | Finding | Recommended resolution |
|---|---|---|---|---|
| **H-1** | H | §5.3, §6, US-003 | **G-E as drafted edits `optimize/prfo.py`, and that file's bytes are the optimizer identity of every `ts_opt` key.** `prfo.py:60-62` `_source_identity()` hashes `Path(__file__).read_bytes()`; `identity` (`:246-248`) is that hash. Any edit at `:509-518` (the draft's "`prfo.py:513`") changes every cached `ts_opt` key of every case, neutral ones included. That breaks US-003 and §6 ("DO NOT change any neutral plan's … stage key"). CANON **ADR-0101** rejected exactly this route on 12-09 ("(A) forming-minus-breaking stretch in the pick … edits `prfo.py`, so every cached `ts_opt` key in every case invalidates") and built its pick in its own module (`optimize/prfo_single_negative.py`, keyed through `stage_key_options` only when a plan opts in). The draft names neither ADR-0101 nor that module. That module's fallback pick (`prfo_single_negative.py:82`) also calls `forming_stretch`, so the draft does not say which pick wins when a G-E TS sits in a plan with `research_initial_mode: single_negative`. | Build the signed pick in its own module on the ADR-0101 pattern: `prfo.py` byte-unchanged; the switch enters the `ts_opt` key (an `opt.initial_mode`-style entry plus the module's sha) only when a template opts in. Write the precedence rule: G-E opted in + `single_negative` → which pick, on the seed search and on a re-search. Add ADR-0034 (CANON, "initial TS mode … forming-bond stretch, refused below 0.60") and ADR-0101 to `lore_refs`. The new ADR states that G-E is a second narrow exception to ADR-0034 (as ADR-0094 item 4 already allows). Add `prfo_single_negative.py` and the new module to §5.7. Slice 02 gate: `sha256(prfo.py)` unchanged, and every shipped plan's `ts_opt` keys equal. |
| **H-2** | H | §5.3, Q-K1 | **The draft ignores TJ's 12-08 TS identity rule, which CANON ADR-0101 names as the replacement for both pick paths.** ADR-0101 l. 37: "Replaced by: v0.11.0's TS rule (TJ: imaginary mode only, exactly one, score all bonds …)". The source (`drafts/ts-validation-option-c/V0110-INPUTS.md`, "TJ's new TS identity rule (12-08)") has TJ verbatim: "We should be scoring all bonds and in the correct coordinate system". The per-bond score there is "the signed rate of change of its length along the imaginary mode, **relative to the mode's total motion**", and there is "no positive-mode comparison and no positive-mode stop rule". The draft's share (§5.3 item 3) is `\|Δr_i\| / max_j \|Δr_j\|`, a different normalisation; its coordinate system is unstated; and its item 8 keeps the positive-mode side of the two-sided rule. So TJ would approve the S_N2's share on a page (Q-T2 C) in a unit v0.11.0 is already slated to replace. Q-K1's row (`rows/Q-K1.md`) gives TJ none of this. | (a) Define the share as the 12-08 per-bond score: signed Δr_i over the mode's total motion, with the coordinate system named. Record the max-normalised share beside it, so Pd/Ni keep their comparison. The new ADR says it is the first instance of v0.11.0's per-bond score, not a parallel measure. (b) Item 8's two-sided rule stays for now: ADR-0094 item 2 is CANON, and the supersede TJ asked for is a v0.11.0 ADR. Say so in one line, so nobody drops it early. (c) The lead appends to the open Q-K1 row, before TJ answers, that G-E overlaps the 12-08 rule and that a `prfo.py` edit costs every cache (H-1). This report does not answer Q-K1. |
| M-1 | M | §5.9, R-1 | **PM-C1's stop rule is circular, and P-RFO's 0.60 floor has no per-TS path.** "PM-C1's TS fails G-E at the rule's values" cannot happen: item 8 sets the values from PM-C1's own saddle, minus 0.05. The binding checks are elsewhere. (i) P-RFO refuses at step 0 when the best overlap with the pick vector is < `min_initial_overlap` 0.60 (`prfo.py:235`, `:513`). That is global, §6 forbids changing it, and ADR-0094's per-TS threshold reaches only A2 (`orchestrator/ts.py:147`, `scheduler.py:238`), never P-RFO. (ii) The two-sided margin (≥ 0.03 above every non-reaction mode). (iii) An `undetermined` bond. A rough estimate, not a measurement: in the Cartesian displacement of the S_N2 imaginary mode, the three H move with C, so an overlap against a heavy-atom-only vector of ~0.5–0.65 is plausible, the zone ADR-0094 measured for Ru (H carried 44 % of the norm). | Replace the stop line with explicit conditions: P-RFO step-0 signed overlap < 0.60 at either level; the two-sided margin broken; any declared bond `undetermined` or wrong-signed; not one imaginary mode. PM-C1 also records the step-0 overlap on P-RFO's own Hessian eigenvectors, which can differ from A2's normal modes (lesson "P-RFO pick ≠ A2 overlap"). If (i) fails, the fix is a TJ question, never a quiet lower floor. |
| M-2 | M | §5.3 item 7 vs US-004, §8 slice 02 | **Item 7 records the forming-only overlap "always" on every TS member, unit record and `ts_review` row.** That changes CPA's records (and every TS record and dump pin), while US-004 and §8 require CPA "byte-unchanged (keys, records)" and R-7 says new fields are "omitted at default". | Record the G-E fields, including the forming-only overlap beside the signed one, only on templates that opt in. Otherwise list every pin move as pre-ruled in slice 02. Pick one; the draft says both. |
| M-3 | M | §5.5, R-4, §2 | **"Zero changes is the expected result" for the mirror move has no basis, and the reasoning points both ways.** Old check (`degeneracy.py:51-57`): RMSD over every atom, H included (`include_h_in_rmsd` default `True`, `options.py:97`). SMILES species are metal-free (`metal_requires_perceived_graph` at bind), so the T10 heavy-only branch never applies. The new check under ADR-0098 differs three ways. (a) Free-rotor H leave the comparison (decision 8): a conformer that is "chiral" only by its methyl H angles becomes mirror-equal, so g can go 2 → 1 and more partners drop. (b) The max-displacement D (0.781 Å) is added, so a near-achiral conformer whose one moving atom hides under 0.125 Å RMSD by dilution becomes chiral (1 → 2). (c) Fail-safe singletons (decision 5) can only split, so they bias towards "chiral". A plan that sets `include_h_in_rmsd: false` also changes, because ADR-0098 makes that option inert. | PM-D2 reports every changed decision with its cause, (a), (b), (c) or option inertness, so TJ sees why and not just a count. Plan for TJ seeing changes, not for zero; R-4 likelihood "low" → "medium" until PM-D2 says otherwise. State the mirror check's reference graph as `_rmsd.smiles_graph` (the SMILES graph the species dedup uses), not "seed-graph classes". |
| M-4 | M | §5.5, US-007 | **"No 100k cap" understates it: the pairing has its own caps and their error is caught nowhere.** `pairing.py:86` `MAX_TREE_NODES = 10_000` and `:94` `MAX_ASSIGN_OPTIONS = 200_000` raise `PairingError`. `git grep PairingError -- src` finds no handler outside `pairing.py`. The old mirror path's over-cap error is `DedupCappedError`, which `species.py:975-976` turns into the recorded `dedup_capped` outcome. Moving the mirror check onto the pairing swaps a recorded outcome for an uncaught raise on highly symmetric graphs, which is exactly the ML6 hard case. | Define the mirror path's outcome on `PairingError`: recorded, like `dedup_capped`, with g = 1 and partners kept (fail-safe, split-only), plus a test that forces it. The same uncaught raise exists at the five v0.10.4 dedup sites; that is a note to the lead, outside this diff. |
| M-5 | M | §5.5 hard cases II, US-008 | **Some written expectations contradict CANON ADR-0098's numbers.** "A 0.2 Å single-ligand displacement is kept apart at D": D is 0.781 Å, and 0.2 Å moves the RMSD by 0.2/√N (< 0.125 for any N ≥ 3), so the pairing **merges** it. η5→η3: the metal's shift against the ring after the fit can fall under D, and the result also depends on the M–C uncertainty guard, so "two structures" is a prediction, not a fact. | Each expectation is computed from ADR-0098's numbers (0.125 Å, D 0.781, the guard constants at `pairing.py:117-122`) before the test is written. Where CANON predicts a merge that chemistry calls distinct, that is a finding for TJ (a possible ADR-0098 amendment), never a test edited until it passes. Fix the ML6 row (e.g. "0.2 Å merges at D; a displacement past D stays apart"). |
| M-6 | M | §5.4, slice 04 | **The pre-filter's runtime guard cannot be built as written, and the slice has no ADR.** "A run that would skip a pair the pairing merges is stop-and-report" needs the pairing run on every skipped pair, which is the cost being removed. Only the offline replay (PM-D1, slice 04) can check it. The filter also changes ADR-0098 (CANON) decision 4 (one function, five sites) and decision 7 (what each run records), but §5.4 lists no lore, unlike slices 01–03. | Drop the runtime claim, or make it concrete: e.g. run the pairing on a fixed, recorded sample of skipped pairs and fail closed on a merge. Resolve picks and costs it. Add a PROPOSED ADR amending ADR-0098 decisions 4 and 7: filter, tolerance rule, recorded skip counts. List the record and pin moves, or omit the fields at default. |
| M-7 | M | §5.3 items 3–4 | **The share and the noise band have no defined basis.** (i) "First-order length change along the normalised imaginary mode": P-RFO's pick works on rigid-projected Cartesian Hessian eigenvectors (`prfo.py:509-511`), A2 on normal modes turned into Cartesian displacements (`thermo/ts.py:175-181`). The same bond gets different shares in the two, and the draft does not say which gates. (ii) The noise band is to be set "from the analytic fixtures before any saddle is measured", but an analytic Hessian has no noise; the noise is the FD Hessian's. (iii) Fixing the mode's sign "by the forming set" makes the forming direction check pass by construction when there is one forming bond (the S_N2, Ir). Only the breaking bonds' directions are tested there, and that is not stated. | Name the basis for the gate (A2's normal mode, per H-2's "correct coordinate system"), and record the P-RFO-basis values beside it. Set the band from measured FD noise: e.g. the spread of Δr_i on stored Hessians (Ru/CPA) for bonds that should not move, or two FD step sizes on `cpx`, written before PM-C1's saddle. State (iii), and rule that a forming-set sum inside the band makes the whole TS `undetermined`. |
| M-8 | M | §5.4, Q-K2 option B | **Q-K2 option B gates merges on energy, against CANON ADR-0044 and the draft's own §6.** An energy *skip* at the ensemble dedup means two members with \|ΔG\| > 0.5 never merge, however alike their shapes. ADR-0044 (CANON) says the dedup "merges on shape and face only", and §6 says "never gate a merge on energy". Option B is only valid with a supersede of ADR-0044, and neither the draft nor the row says so. | The lead appends to the open Q-K2 row that B needs an ADR superseding ADR-0044's merge clause. Under A and C the draft stands. Do not answer Q-K2. |
| L-1 | L | §5.2 C-5 | `charged_run_not_supported_v070` is raised today as a `FallbackInputError` inside `run_ts_with_fallback` (`ts_fallback.py:112-120`, called at `:255`), on the **candidate's** graph and at run time. C-5 ("a plan with a `candidate` and any charged node", "every refusal fires in `bind_plan`") is a new bind-time rule under an old name. | Specify a new `bind_plan` check raising `PlanBindingError("charged_run_not_supported_v070", …)` and keep the fallback's. Update the closed-code list `tests/unit/orchestrator/test_run_plan.py:32`. Keep `charged_run_not_supported_v080` readable where `tests/unit/review/test_lenient_v070.py:28` lists it. |
| L-2 | L | §5.2 C-8 | Making `seed:no_anchor` a template fault means adding it to `_FALL_THROUGH_REASONS` (`ts_fallback.py:74-80`), which amends CANON ADR-0050's allow-list. "Only if resolve confirms" leaves the lore step unplanned. | Decide at resolve: it has the same nature as `seed:no_embedding` (v0.9.0 slice 09, a fragment of this template's seed cannot be placed), so falling through is the consistent call. Either way, name the ADR-0050 amendment in slice 01's lore line. |
| L-3 | L | §5.3 item 6 | Keying `min_bond_motion_share` **by value** reruns the TS search whenever TJ's page changes only a verdict threshold. `allowed_h_moves` sets the precedent: "Not keyed: it changes a verdict, not a computed value" (`run_plan_models.py:196-198`). | Key the switch, not the value: the pick module and its mode (H-1). The share and threshold stay verdict-only. |
| L-4 | L | §5.6, §5.9 PM-C0, R-8 | PM-C0 is bind-only, but a monatomic `[Cl-]` node's risk is in the run: geometry optimisation of one atom, a Hessian with rank-3 rigid projection, and thermo. Bind cannot show it, so R-8 surfaces only in slice 05. | Add a one-atom opt + freq + thermo to PM-C1 (seconds on GFN2/UMA), or drop the separated nodes now. The gate needs only `cpx` and `ts`. |
| L-5 | L | §5.5 import ban | "Also scan `tests/` for `irmsd`/`molalignlib`" must be an import (AST) scan like `forbidden_imports`. `tests/oracle/oracle_tools.py` (`:5-6`, `:67-70`) and `tests/unit/conformers/data/pairing/SOURCES.md:37` name irmsd as an outside binary and a licence record, so a text scan fails on legitimate content. | Say "imports" in the spec, and add a negative test that the oracle's subprocess use passes. |
| L-6 | L | §5.7 | The file list omits `optimize/prfo_single_negative.py` and the new pick module (H-1), `conformers/_rmsd.py` (the mirror path's `smiles_graph`, `atom_subset`) and the C-5 bind check. `hyper_ledger.py impact` on each omitted file maps to nodes already in §5.1 (`_optimize`, `_conformers`, `_selectivity`), so the node set is complete. | Add the files; the nodes stand. Resolve re-runs impact at its base. |
| L-7 | L | §5.9 PM-C1 | PM-C1 runs a scratch G-E prototype over `src/`. The 12-09 CPA diag was contaminated by a main tree mid-edit. | The job imports a worktree at the named base sha (`ee61631` or the v0.10.5 cut), and the record names that sha. |
| I-1 | I | header, §5.6 | All three DOIs re-verified at Crossref (above). The draft's Q-J1/Q-X1/Q-D3 quotes match the brief. ADR-0094 item 4's opt-in wording ("for a TS that also sets its per-TS share and threshold") matches §5.3 item 1. CPA's `uma.ens.plan.yaml` declares `breaking_bonds` (`:77`, `:89`) and no `min_forming_stretch_overlap`, so it stays off. | none |
| I-2 | I | §1, §5.1 | Every §5.1 code citation I checked holds at `ee61631`: `run_plan.py:245`, `:398-404`; `prfo.py:93`, `:513`; `thermo/ts.py:175-190`; `run_plan_models.py:189-211`; `orchestrator/ts.py:367-368`; `degeneracy.py:28-102`; `species.py:975-976`, `:1043-1047`, `:1215-1218`; `ts_sampler.py:350-373`; `ts_ensemble.py:992-997`; `mace.py:198-201`. `rdkit_ff`'s refusal is now at `:97-108`. The README Roadmap v0.10.5 block lists the five follow-ups the draft carries. | none |

**Counts:** 0 C, 2 H, 8 M, 7 L, 2 I.

---

## Header and TJ decisions: analysis

* **Clarifying questions:** Is ADR-0101 (CANON, "interim until v0.11.0") meant to coexist with G-E, or does G-E's module absorb it? Which TJ statement governs G-E's measure: Q-T1/Q-T2 (12-04) or the 12-08 rule that ADR-0101 cites (H-2)?
* **What-if:** TJ answers Q-K1 A on the row as written, then learns the v0.11.0 rule redefines the share. The S_N2's approved values would be re-asked within two releases.
* **Improvement:** add ADR-0034, ADR-0101 and the 12-08 rule source to the binding table and `lore_refs` (H-1, H-2).

## §1–§2 Introduction, confidence: analysis

* **Clarifying questions:** Does 6/10 count the cache-key cost (H-1) and the measure question (H-2)? Neither is in "held down by".
* **What-if:** G-E lands by editing `prfo.py`. Every case's next run misses its cache, and every released run record names an optimizer identity that the tree no longer produces.
* **Improvement:** add H-1/H-2 to "held down by". With them fixed by design (own module, aligned measure), 6/10 is fair.

## §3 Scope: analysis

* **Clarifying questions:** Out-of-scope "100k-automorphism error … gone": true for the TS dedup, but the pairing's own caps raise uncaught (M-4). Is the uncaught `PairingError` at the v0.10.4 sites known to the lead?
* **What-if:** a symmetric organometallic species (ML6 with polyatomic ligands) reaches the mirror check after slice 03. The plan crashes where it used to record `dedup_capped`.
* **Improvement:** keep the In/Out tables. Add M-4's outcome rule to slice 03. The search-cap, capped-σ and metal-rule exclusions check out against the code and TJ's 12-09 words.

## §4 User stories: analysis

* **Clarifying questions:** US-004 "byte-unchanged" for CPA vs §5.3 item 7's "always" (M-2): which holds? US-008's ML6 assertion (M-5)?
* **What-if:** US-003 passes on `plan_sha256` while every `ts_opt` key has moved (H-1). The digest test does not look at optimizer identity.
* **Improvement:** US-003's acceptance adds "`sha256(optimize/prfo.py)` unchanged and every shipped case's stage keys equal", not digests alone.

## §5.2 Charged closed-shell support (slice 01): analysis

Re-derived at `ee61631`. The bind refusal (`run_plan.py:398-404`) iterates every template component, so C-1's change point is right. Charge already reaches CREST (`crest_sampler.py:333-352`, `:465`). `mace` and `rdkit_ff` are the only engines with a charge refusal (`EngineTag`, `core/models.py:29-30`). Multi-fragment SMILES species already bind (CPA's `B-1` is an ion pair, `uma.ens.plan.yaml:64`), so `ClC.[Cl-]` takes an existing path. TS templates must be one component (`run_plan.py:569-572`), and the S_N2 TS is.

* **Clarifying questions:** C-5: a new bind check or the run-time one (L-1)? C-8: fall-through or stop (L-2)? C-2: does any internal (non-level) use of `rdkit_ff` or MMFF touch a charged state, or are levels the only route?
* **What-if:** a charged plan with a candidate passes bind under C-5's reading and fails only at run time, after earlier nodes have spent engine time.
* **Improvement:** L-1 and L-2. The 12-04 H-1 is closed by C-4, and the 12-04 L-2 by C-6.

## §5.3 G-E (slice 02): analysis

* **Clarifying questions:** Which module holds the signed pick, and how is it keyed (H-1)? Which coordinate basis gates, and which normalisation (H-2, M-7)? Precedence with `single_negative` (H-1)? Where does the GFN2 core gate (`scheduler.py:238`) get G-E's options?
* **What-if:** (1) The S_N2's signed step-0 overlap comes out at 0.57 on P-RFO's eigenvectors. No per-TS lever exists for 0.60, so the seed search fails `no_reaction_mode` and the release has no TS (M-1). (2) The noise band, set from analytic fixtures, is 0, and FD noise on a symmetric D₃ₕ saddle flips a near-zero component's sign. (3) TJ marks share 0.95 for the S_N2 (both bonds move equally at D₃ₕ), and v0.11.0 redefines share against total motion, so the value is re-asked.
* **Improvement:** H-1, H-2, M-1, M-2, M-7, L-3. Keep item 5 (no perception required) and item 1 (opt-in as ADR-0094 item 4 words it).

## §5.4 Pre-filter (slice 04): analysis

* **Clarifying questions:** Is the 30–64× slowdown per-pair cost or pair count? ADR-0098 quoted ~0.2 ms per pair for the prototype. If the implemented per-pair cost is far above that, option A's pruning may not reach < 10 %. What happens to the recorded merge fields (ADR-0098 decision 7) when a pair is skipped?
* **What-if:** a future case's merged pair differs in moments by more than 2 × v0.10.4's largest. The filter silently keeps a duplicate, and no runtime check sees it (M-6).
* **Improvement:** M-6, M-8. PM-D1 also records the per-pair pairing time on the six blocks, so TJ can weigh A against C with a profile in hand.

## §5.5 Mirror, hard cases II, import ban (slice 03): analysis

* **Clarifying questions:** M-3's three causes: which does PM-D2 expect on the Tier fixtures? What does the mirror path do on `PairingError` (M-4)? Count-first: ADR-0098 decision 4 says nothing is built below two structures, but `assign_degeneracy` compares one conformer with its own image, so every graph-achiral SMILES species now builds a pairing. That includes seeds-only species, the path ADR-0098's Consequences calls unchanged. What is its cost on the largest shipped SMILES species?
* **What-if:** PM-D2 finds a 2 → 1 change on a shipped CPA species caused by the free-rotor rule. Released ΔG moves by RT ln 2 = 0.41 kcal/mol, and the draft's "zero expected" framing has set no time aside for TJ's page.
* **Improvement:** M-3, M-4, M-5, L-5. Write the run-record "mirror method" field as omitted at default if old records must stay byte-equal, or pre-rule the pins (the draft leaves it to resolve; fine).

## §5.6 S_N2 E2E (slice 05): analysis

Geometry sanity on the seeds (my arithmetic, not a run). In `cpx` (C–Cl⁻ 3.2 Å, ∠H–C···Cl⁻ ≈ 71.5°), H···Cl⁻ ≈ 3.0 Å, far above the H–Cl cutoff (0.31 + 1.02 + 0.45 = 1.78 Å). In `ts` (C–Cl 2.3 Å), H···Cl ≈ 2.5 Å. So neither seed has an extra contact, and CH₃ in `cpx` is a free rotor with no second contact (ADR-0098 decision 8). The TS's C–Cl sit just over the 2.23 Å cutoff, and UMA may land either side of it. The identity exemption of both declared pairs (ADR-0095) makes that harmless, as the draft says.

* **Clarifying questions:** The gate uses node E (ADR-0093), which is PROPOSED (agent), not CANON. Is the lead content to gate a release row on it? Is the `cpx` minimum's FD Hessian checked for a spurious imaginary mode from the flat ion–dipole surface (the minima gate)?
* **What-if:** UMA's `cpx` optimisation drifts the Cl⁻ off-axis (a shallow surface) and lands at a lower, non-C₃ᵥ complex. ΔE‡_cent is then measured from a different well than Parthiban's C₃ᵥ complex.
* **Improvement:** PM-C1 records the `cpx` point group (or the Cl–C···Cl angle) at both levels, and SOURCES states which complex the 13.61 refers to. L-4 for the separated nodes.

## §5.7–§5.12 Blast radius, slices, measurements, contracts, rules: analysis

* **Clarifying questions:** With H-1's own-module design, do slice 02's hours (5 + 2.5) hold? I expect about +1 h for the precedence rule and the key test.
* **What-if:** 03 + 04 build first under a split compile (R-6), and slice 02 lands later in a separate release. The import ban and mirror ADR are then CANON-pending while G-E's ADR is drafted. That is fine, but the verdict slice must not cite an unapproved node as built.
* **Improvement:** L-6, L-7. SR-2's host rule is verbatim (12-04 L-1 closed). PM-C1's `--ram-mb 7168` for UMA meets the host rule.

## §6–§8 Negative constraints, risks, success metrics: analysis

* **Clarifying questions:** §6 forbids changing P-RFO's global `min_initial_overlap`. If M-1(i) fires, is a per-TS P-RFO floor (under ADR-0094 items 1–2's rule) acceptable, or is it a TJ question? I recommend the TJ question; do not pre-decide it.
* **What-if:** R-1 is realised at P-RFO, not A2, and R-1's mitigation ("the analytic fixtures pin the measure") does not reach it.
* **Improvement:** add R-9, "a `prfo.py` edit invalidates every cache" (H-1, mitigated by design), and R-10, "G-E's measure diverges from the 12-08 rule" (H-2). §8 slice 02 adds "`prfo.py` sha unchanged; shipped `ts_opt` keys equal".

## The draft under each open TJ option (rows not answered)

| Row | A | B | C |
|---|---|---|---|
| Q-K1 | Stands, with H-1 and H-2 fixed by design. The row should carry H-2(c)'s two facts before TJ answers. | The S_N2 runs forming-only. The 12-04 H-2 ceiling (3/√12 ≈ 0.866 before the umbrella) and P-RFO's 0.60 floor apply at the **seed** search, where `single_negative` does not reach (ADR-0101 scope: ensemble re-search only). Declaring both C–Cl as forming fails `forming_bonds_in_phase` by construction. So B risks a release with no gated TS, and M-1(i) becomes the main risk. | Same as B for the S_N2. Ir then carries a core change in a 128-atom case. |
| Q-K2 | Stands, with M-6. | Needs a supersede of ADR-0044 (M-8). | Stands. PM-D1's profile (§5.4 above) is the input. |
| Q-K3 | Stands (window fixed before PM-C1). | Stands; a 2.0 window raises R-2's likelihood. | Leaves the release with no literature-facing gate (12-04 M-2), which strains Q-X1 A's "verified benchmark". The page must then say so plainly. |
| Q-K4 | Stands; the CHANGELOG `[0.10.3]` Known issue line is updated in slice 06 as the draft says. | +3 h/+1.5 h, with no E2E. The opt-in field must also be digest-neutral (omitted when empty), as `breaking_bonds` is. | — |
| Q-K5 | Stands (the CF3 test pins 120° = one, 60° = two; a 60° turn moves each F ≈ 1.25 Å > D). | Amends CANON ADR-0098 decision 8. The draft then needs a stored-block replay for CF3-bearing structures (none of the four blocks has one, per ADR-0098), or the change ships unmeasured. | — |

## 12-04 report (rev 1): closed or carried

| Rev 1 | Status at `ee61631` | Where |
|---|---|---|
| H-1 charged graph species via openconf | closed by C-4 | §5.2 |
| H-2 G-E placement for form/break TSs | carried | Q-K1; H-1, H-2, M-1 here |
| H-3 G-E passes a non-moving forming bond | closed by Q-T1 A in ADR-0094 item 4 | §5.3 item 3; M-7(iii) |
| M-1 benchmark quantity (ΔE, rows) | closed | §5.6 |
| M-2 literature-facing gate | closed under Q-K3 A/B; reopens under C | table above |
| M-3, M-4 Pd evidence and labile pairs | out (v0.10.7) | Q-K4 |
| M-5 stacked-branch ledger | lapsed: base is HEAD, no stack | — |
| L-1 host rule | closed: SR-2 verbatim | §5.12 |
| L-2 `graph_key` charge | closed by C-6 | §5.2 |
| L-3 labile opt-in wording | out (v0.10.7) | Q-K4 |
| L-4 H-1 sites in blast radius | closed (`generate.py`, `openconf_sampler.py` listed) | §5.7; L-6 adds others |
| L-5 Parthiban only | closed | §5.6 |
| L-6 Yu SI defect | out (v0.10.8) | — |

## New TJ rows

None opened. H-2(c) and M-8 are facts the lead should append to the open Q-K1 and Q-K2 rows before TJ answers them. M-1(i) becomes a TJ question only if PM-C1 measures a step-0 overlap below 0.60.

**Next:** run `/hyper-resolve` to triage these findings.
