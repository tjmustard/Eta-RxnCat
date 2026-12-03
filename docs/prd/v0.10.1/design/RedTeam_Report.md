---
hacf_type: RedTeam_Report
hacf_status: final
target: drafts/v0.10.1-precompile/Draft_PRD.md (sha256 ce06a5438d1d79ec0de1dd3e05c3fdd648aa246871623e3e6f66f9875f5fbe98)
for: /hyper-resolve (compile mission release-0.10.1, after the v0.9.0 push)
lore_refs: [ADR-0003, ADR-0010, ADR-0014, ADR-0019, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0040, ADR-0047, ADR-0049]
---

# RedTeam Report: eta v0.10.1 (case-study harness, literature-value policy, CPA 2-aza-Cope case)

**Red team, 2026-12-01.** This report judges the v0.10.1 draft rev 1 (hash checked; it matches the
brief). It also covers the v0.9.0 planned contracts the draft builds on: the v0.9.0 Draft_PRD
`7391d163…3bd1`, Amendment 1 `6c631e1a…5f94` and the v0.9.0 RedTeam_Report `b6240303…d239`, all
hash-checked. The code was read at `feature/eta-rxncat-v0.8.0` HEAD `9702c28`.

- **Lore.** `hyper_lore.py list --json` returns 51 CANON, 20 PROPOSED (all `origin: agent`),
  1 RETIRED and 1 SUPERSEDED. The binding set is therefore the CANON set. The draft repeats no
  graveyard node.
- **Code graph.** `hyper_codegraph.py search` returned `status: ok` (backend codebase-memory-mcp).
  The findings rest on direct reads of the cited files.
- **Paper checks.** These were independent: my own `pdftotext -layout` of the article and the SI,
  my own parser, a raster of SI p. S2, and none of the architect's extracts. The scratch is under
  `<home>/.cache/eta-rxncat-tmp/v0101-rt/`. Nothing heavy was run.

## Independent check of the case numbers

Parsed from all 189 SI full-system records (each has 123 atoms). G_solv = E_sp + (G − E)(6-31G*),
in kcal/mol at 627.509474.

| Quantity | Draft | Red team | Note |
|---|---|---|---|
| Formula, all four structures | C63H52Br2NO4P | C63H52Br2NO4P, 123 atoms | ✓ |
| Printed E, G and E_sp rows (the draft's table) | — | all equal to the SI text | ✓ (U+2212 minus in the text) |
| TS-1-minor lowest frequency | "resolve reads" | 109.7759i, 1 imaginary | fill in |
| L1 ΔΔG‡ dibutyl ether (printed 1.26) | 1.259 | 1.2592 | ✓ |
| L2 ΔΔG‡ toluene (printed 1.21) | — | 1.2129 | ✓ |
| L3 ΔG‡ A-1 → TS-1-major (printed **21.9**, article p. 3658 text + Fig. S1) | 22.01 (C2), "matches 21.9" (G3) | **22.011** | **does not reproduce** (H-3) |
| L4 ΔG A-1 → B-1 (printed −11.0, Fig. S1 **raster only**) | −11.03 | −11.029 | ✓ |
| L5 / L6 / L7, gas, these 4 conformers | −0.20 / 21.3 / −11.7 | −0.198 / 21.318 / −11.660 | ✓, but conformer-specific (M-2) |
| ΔE‡ / ΔΔE‡, gas, these 4 conformers | ΔΔE 0.52 in §2 | 18.538 / −0.516 | not in the value table (M-1) |
| Gas-lowest conformers in the SI | — | A-49, TS-1-major-3, TS-1-minor-5: ΔG‡ 25.80, ΔΔG‡ −2.48 | M-2 |
| Proton position (H13) | "may fail / wrong atom" (§2.5) | **A-1: O31–H 1.020, H…N7 1.676** (neutral acid + imine). TS-1-major and TS-1-minor: N7–H 1.031/1.032, H…O 1.867/1.855. **B-1: N7–H 1.078, H…O31 1.540** | H-2 |
| Fig. S1's A | A-1 | A-1: O–H…N 1.676 Å, labelled "1.68" in the figure. A-3 (1.576) gives 21.875 for the barrier but −11.16 for ΔG(A→B) | H-3 |
| SI page spans | single pages S74/S139/S206/S335 | TS-1-major S74–S75; **TS-1-minor header on S138**, E_sp(toluene) on S139, coordinates to S140; A-1 S206–S207; B-1 S335–S337 | M-3 |
| TS-1-major vs TS-1-major-2 | — | near-duplicates (ΔE 8×10⁻⁸ Eh); -2 is lower by 0.0005 kcal/mol in G_solv | L-1 |
| SI internal defect | — | B-63 prints the 6-31G* E as −8277.56 and the SMD E as −8276.56 (swapped). Not one of the four | M-3 (policy) |
| Licences | CC-BY 3.0 banner; SI "© RSC 2021" | confirmed. The **article** PDF carries the same "This journal is © The Royal Society of Chemistry 2021" footer beside its CC-BY banner (p. 3657), so the SI's © line alone does not show a different licence | M-5, informs Q-D2 |
| Article counts | "63 TS conformers" | the article says 31 + 32 TSs were located; the SI prints 9 TS-1-major and 8 TS-1-minor full-system records | L-1 |

## Findings register (by severity)

| Id | Sev | Finding | Recommended resolution |
|---|---|---|---|
| C-1 | **C** | **The two gated quantities have no data path.** R8/T2 gate exactly two rows on UMA: ΔG‡(A-1→TS-1-major) and ΔG(A-1→B-1). R13 claims "step A-1 → TS-1-major → B-1 gives ΔG‡ and ΔG_r in `summary.json`". Neither exists. `SchedulerRun` (`core/run_plan_models.py:617-651`) holds per-node `g_hartree_by_level`, `selectivity.per_pathway[*].G_pathway_hartree` (absolute, `core/selectivity_models.py:316-329`) and `cycles`. It has no per-step ΔG‡ and no ΔG_r outside a cycle, and the draft rules out a cycle (§3). The v0.9.0 summary tables are `nodes, cycles, selectivity, topology, candidates`: there is no `steps` table, yet R4's `Selector.table` names `steps`. v0.9.0's own red team (M-4d) found that "ΔG‡" has no source in `SchedulerRun`, and v0.9.0 resolve may leave it undefined. As drafted, every gated row is `missing`, so G5 cannot pass. | Make the comparison compute what it gates from the cells that exist. Add a closed selector kind `node_difference` (`nodes` table, `level_id`, `from_node_ids`, `to_node_ids`, Δ = ΣG(to) − ΣG(from) in kcal/mol, same level enforced, unit-suffixed output). Drop `steps` from §Contracts. ΔG‡ and ΔG_r then come from `nodes.g_hartree` at the UMA opt level, ΔE‡ likewise if the record holds E (resolve checks; if not, ΔE stays PM1-only). Resolve re-derives the summary columns at the v0.9.0 release sha and pins each case row's selector field by field. Add a G1 unit test: a gated row whose node is absent yields a `missing` fail. |
| H-1 | **H** | **"Single seeded member, no ETKDG" (T3, §6) cannot be expressed in v0.8.0.** `conformers.generate` always embeds ETKDG beside the seeds (`conformers/generate.py:192-222`). `ConformerOptions.n_embed` is `ge=1` (`conformers/options.py:24`), and zero embeddings raises `EmbeddingFailedError`. `TSEnsembleOptions.n_embed`, `n_perturb` and `max_research` are all `PositiveInt` (`core/selectivity_models.py:93-119`). The TS sampler embeds each connected fragment with ETKDG; for the ion-pair TSs, `DetermineBonds(charge=0)` per fragment fails, so the embedding falls back to all-single bonds (`conformers/ts_sampler.py:197-235`). So every run optimises extra random-placement samples of a 123-atom two-fragment complex, each a 10–20 min UMA P-RFO (unmeasured), and one may win the energy window. This silently changes which conformer is compared (the SI's gas-lowest A lies 5.0 kcal/mol below A-1; see M-2). Also, `kind="ee"` refuses a multi-member pathway (`orchestrator/selectivity.py:97,117`, DV-08), so any extra validated TS member deletes the selectivity rows. This contradicts §6 "DO NOT … embed it with ETKDG" and is outside the stated blast radius. | **TJ row filed: Q-S2** (Recommended A: an opt-in, digest-neutral "seeds only" option for species and TS searches, used by the case plans). Under A, the blast radius adds `conformers/{options,generate}.py`, `core/selectivity_models.py` (`TSEnsembleOptions`), `conformers/ts_sampler.py` and the scheduler wiring. Add a test that existing plan digests and stage keys are unchanged (v0.9.0 C-1 pattern), plus an offline seeds-only test. Under B, the case records member origins and uses `kind="de"` (diastereomeric TSs, multi-member allowed); the tutorial says so. |
| H-2 | **H** | **The proton moves along the step, and B-1 is at risk of a topology exclusion.** The SI geometries settle §2.5. A-1 is a *neutral* acid–imine complex (O31–H13 1.020 Å, H…N7 1.676). Both TSs are iminium–phosphate ion pairs (N7–H13 1.03 Å). B-1 has N7–H13 1.078 with H…O31 1.540, a short, strong H-bond. So A→TS includes an O→N proton transfer, and B-1's proton sits in a shallow well. In the gas phase on UMA or GFN2, B-1's proton may move back to O during optimisation. v0.9.0 H-4 audits minima against the declared SMILES graph, and a minimum's active set is empty, so a proton shift is a spectator change. The only member is then excluded with `no_intact_member`, ΔG(A→B) becomes `missing`, and the gate fails. v0.9.0's `topology_policy` is a **plan-wide** `RunPlan` field, not per node (v0.9.0 §Contracts), so the risk table's "`topology_policy: report` exists for the node" is wrong. PM2 optimises only A-1. | PM2 adds a UMA and a GFN2 minimum optimisation of **B-1** (and keeps A-1), each followed by `perceive_bonds` before/after, and records the N7–H13/O31–H13 distances. If B-1 shifts: stop-and-report to the lead and TJ before compile. The options are a plan-wide `report` with the shift named in the Phase 3 row, or ΔG(A→B) report-only. Never hand-edit a SMILES. In R12, record the A-1 SMILES as neutral (acid O–H) and B-1 as zwitterionic (N–H⁺ / P–O⁻), each one component with a dot-disconnected SMILES (two components would be priced as separated species). The TS active set keeps N7, H13 and O31 (SI indices, 0-based) per v0.9.0 M-2. The forming/breaking bonds stay the C–C pair only: the A2 overlap is on the [3,3] mode (200.9i / 109.8i), not the proton. |
| H-3 | **H** | **The printed barrier does not reproduce, and G3 fails by construction.** From the printed SI rows, A-1 → TS-1-major gives 22.011 kcal/mol, but the paper prints 21.9 (article p. 3658 text and Fig. S1, whose A is A-1). The draft itself lists C2 = 22.01 and §2.3 says "22.0", yet G3 requires C2 to "match 21.9 to the printed precision". `case check` will exit 1 on the real data. Separately, L4 (−11.0) appears **only in the Fig. S1 raster image**, so R6's "`pdftotext` per page + fixed regex, strings copied verbatim" cannot transcribe it and it has no verbatim text quote. L3 does have one, in the article text, p. 3658: "obtained activation barrier of 21.9 kcal mol−1". | **TJ row filed: Q-S1** (Recommended A: keep 21.9 as `reported` with a TJ-confirmed `known_mismatch` check row showing 22.01; a known-mismatch value never feeds a gate; consistency tolerance = half the last printed digit, never widened). Source L3 from the article text (p. 3658), not the figure. Add `transcription.method: text\|figure` to `LiteratureValue`. A `figure` value needs both transcribers to read the same raster and needs a derived cross-check row (here C3 −11.03). It is never gated directly. Change G3 to "every C-row matches or carries a TJ-confirmed `known_mismatch`". |
| H-4 | **H** | **The measurement plan contradicts itself and sits on the critical path.** PM1's command reads `--case tests/e2e/data/cases/cpa-aza-cope-falcone2021`, a directory that slice 02 creates. The critical path says "PM1–PM3 run in parallel with slice 01, not before compile", but PM2 "decides Q-D1's fallback … before compile" and PM1 "goes to TJ before compile". PM1–PM3 need no v0.9.0 code: they use v0.8.0's engines, `fd_hessian`, thermo and TS validation. With the 12-06T02:00Z reset, waiting for the v0.9.0 push wastes the GPU idle time during v0.9.0's offline slices (01–04). | Make PM1–PM3 independent of the repo layout: they read resolve's first-pass transcription from scratch (`<scratch>/xyz/*.xyz`, sha256-pinned). Run them **during v0.9.0's offline slices**, in a GPU gap the lead arranges, under SR-2 (own host check, announced before and after). Then Q-D1's fallback, the windows and H-2's B-1 behaviour are known **before** v0.10.1 compiles, and slice 02 only commits the PM1 record (scrubbed). Order: PM2's B-1/A-1 optimisations and one UMA TS P-RFO first (they decide feasibility), then PM1, then PM3. |
| M-1 | M | **What a window gates is undefined, and the cleanest comparison is missing.** `Gate.window_kcal_mol [lo, hi]`: does it bound eta's value or the delta to the literature value? The window is built from PM1 (UMA at the SI geometries), so the gate actually tests "eta's full pipeline reproduces UMA-at-the-paper's-geometry", a self-consistency gate, not agreement with M06-2X. Several confounds also stack in ΔG: qRRHO vs the paper's Gaussian RRHO; A-1's 7.1 cm⁻¹ mode; Hessians at geometries that are not stationary on UMA's surface (small imaginary modes at the minima). The electronic barrier at the same conformers, ΔE‡ 18.54 and ΔΔE‡ −0.52 (gas, derived), has none of them, and the `dE_dagger`/`ddE_dagger` quantities already exist, but no L-row uses them. | State in §Contracts that the window bounds **eta's value** and is centred on the PM1 projection. Call the gate "UMA reproducibility at the paper's structures" in the POLICY, tutorial and page, with the literature delta shown beside it. Add derived rows L9 ΔE‡ (18.54) and L10 ΔΔE‡ (−0.52), gas, 6-31G*, report-only (or gated on TJ's word in Q-D3's follow-up). PM1 records the imaginary-mode count at each minimum on UMA, how `eta_rxncat.thermo` treats them, and RRHO vs qRRHO G separately, as drafted. |
| M-2 | M | **The gas-phase "literature" values belong to these conformers, not to the gas phase.** The four structures are the lowest by **solvated** G. The SI's gas-lowest set (A-49, TS-1-major-3, TS-1-minor-5) gives a gas ΔG‡ of 25.80 (vs L6 21.3) and a gas ΔΔG‡ of −2.48 (vs L5 −0.20). The sign conclusion holds either way: the minor TS is lower in the gas phase. The magnitudes in §2.1 and the tutorial are per-conformer. | Label L5–L7 (and L9/L10) "M06-2X/6-31G* gas, at the SMD-selected conformers A-1/TS-1-major/TS-1-minor/B-1". The tutorial and page say: "in the gas phase the minor TS is lower at these structures (−0.20) and among the SI's gas-lowest TSs (−2.48); the 1.26/1.21 preference appears only with SMD". This is the honest sign statement. Never call L6 "the gas-phase barrier". |
| M-3 | M | **The transcription procedure does not fit the SI layout.** Each record spans 2–3 pages (table above). TS-1-minor's header and first energies are on **S138**, not S139. A per-page `pdftotext -f N -l N` cuts records, and the page footers interleave. Minus signs are U+2212, so `source.quote`'s canonical-JSON sha256 depends on Unicode handling. The SI has internal defects (B-63's swapped energies), which the R3 checks would not catch on a future case. | Locators become page ranges (`S138–S140`). R6 extracts the page range, strips footer lines by a fixed regex and normalises U+2212 → `-` **only** in the parsed number. The `quote` keeps the verbatim string, NFC-normalised, and the sha256 is of the NFC UTF-8 bytes. Add a closed plausibility check to `case check`: `e_sp` and `e_opt` of one structure differ by < 0.5 % and `g_opt − e_opt` lies in (0, 2) Eh for 1–200 atoms. Fill in TS-1-minor 109.7759i. |
| M-4 | M | **Selectivity selector details.** `major_pathway` is the *computed* lowest (`orchestrator/selectivity.py`). On UMA in the gas phase eta may name `minor` as major, so a selector on `major_pathway`/`ddG_dagger_kcal_mol` (≥ 0) loses the sign. | Select `selectivity.signed_ddG_dagger_kcal_mol["minor_vs_major"]` (two pathways, sorted-name order → G_minor − G_major). Literature L1/L2/L5 use the same sign convention (positive = the major TS is lower). The page shows "eta favours the minor TS" in words when it is negative. |
| M-5 | M | **Licence and SR-1 conflict.** `SIEnergy.quote` and `LiteratureValue.source.quote` commit verbatim SI strings in `case.yaml`, while SR-1 and §6 say "No … SI text". The draft never says which wins. Committed third-party data has no home in `docs/licence-inventory.md`, which covers only "components Eta-RxnCat uses but never ships" (lines 3–5). The licence facts for Q-D2: the article has a CC-BY 3.0 banner and also carries "© RSC 2021" (p. 3657 footer), so the SI's © line is the journal's standard footer, not evidence of a different licence. Whether CC-BY covers the ESI remains unverified. | Don't re-ask: fold this into Q-D2's answer. Define "SI text" as prose, tables beyond the cited rows, and figures. A `quote` is limited to the one printed line holding the number (e.g. "M06-2X/6-31G* Energy = −8271.53713845"). Commit no figure image. Add a "Third-party data" table to `docs/licence-inventory.md` (source DOI, locator range, licence as stated, what is committed, date read). Never a PDF or PDF file name (SR-1 already). |
| M-6 | M | **The tutorial's data is not in the wheel.** `[tool.hatch.build.targets.wheel] packages = ["src/eta_rxncat"]` (`pyproject.toml:53-54`), so `tests/e2e/data/cases/` exists only in a source checkout. A pip user cannot follow `docs/tutorials/cpa-aza-cope.md` as written. | No re-ask (Q-D5 owns where data lives). The tutorial's first block states "from a source checkout" and sets `$ETA_CASES` from the repo root. If Q-D5's answer moves data into the package, the wheel's size and licence (M-5) follow. |
| M-7 | M | **The harness is not yet "data + tutorial + page" for v0.10.2+.** The closed formula set lacks a standard-state shift. NHC (v0.10.2) and Pd (v0.10.4) steps with free species have Δn ≠ 0 (v0.9.0 R17 used Δn·RT ln 24.46 test-side). The selector lacks `cycles` (span, TDI/TDTS, TOF), which an NHC catalytic cycle needs. Units are only `kcal_mol\|ratio\|percent` (many groups print kJ/mol). There is no Boltzmann-averaged literature value (common in SIs), and no figure-only values (H-3). Each gap would be a schema change in a later release. | Add now (small, offline, slice 01): formulas `standard_state_shift` (Δn, T, from/to state; constants from `eta_rxncat.thermo`) and `kj_mol_to_kcal_mol`; selector tables `nodes` (with `node_difference`, C-1), `selectivity`, `cycles`; `transcription.method` (H-3). Name what stays out (Boltzmann-averaged literature values, charged/open-shell) in POLICY.md as "needs a schema bump". The synthetic case in G1 exercises a Δn ≠ 0 row and a `cycles` row. |
| M-8 | M | **Heavy-run sizing.** The UMA FD Hessian is 6N = 738 sequential force calls (`engines/fd.py`), and P-RFO refreshes the exact Hessian every 5 steps (`hessian_refresh_steps` 5, `optimize/prfo.py:230`). A 123-atom TS search is therefore dominated by refreshes. GFN2 Hessians run through xtb at the same size under `MemoryMax=3G`. None of this is measured. For VRAM, single-structure UMA-s inference at 123 atoms should sit well under 6,979,321,856 B, but this too is unmeasured. DFT is out of scope: a 123-atom M06-2X/def2-TZVPP single point does not fit this GPU, so saying so in §3 is right. | PM2 records per-gradient wall, number of refreshes and steps, peak VRAM (`torch.cuda.max_memory_allocated`) and peak RSS for one UMA P-RFO from TS-1-major and from TS-1-minor. Both matter: the minor's 109.8i mode is soft and may take more steps. GFN2 records peak RSS under the scope. Slice 04 timeouts = 2× measured (as drafted). If a TS search is over 60 min, consider a keyed `hessian_refresh_steps` for the case plans before falling back to Q-D1 B (ask TJ with the numbers). |
| M-9 | M | **The species binding needs SMILES atom order.** `_check_atom_order` (`orchestrator/run_plan.py:265-280`) requires the graph component's state to equal `AddHs(smiles)` in element order and in `perceive_bonds` bonds. `_check_seed` reorders seeds into SMILES order (`conformers/generate.py:138-178`), but the graph's template state must already be in that order. An SI-order XYZ cannot be the A-1/B-1 template as is. TS templates have no SMILES and keep SI order. R12 sends "all indices" to TJ without saying which order. | Slice 02 writes the minima's graph templates in SMILES order through a deterministic reorder (the `_check_seed` match), keeps `xyz/*.xyz` byte-identical to the transcription (the sha256 pins), and names the order beside every index list (SI order for TSs, SMILES order for minima) in `case.yaml` and in the early TJ row. Add a test: `load_run_plan` + `bind_plan` succeed on both case plans offline. |
| L-1 | L | Small factual slips in the draft: "63 TS conformers" (the article says 31 + 32 located; the SI prints 9 + 8 full-system TS-1 records); §2.3 "22.0 solvated" vs L3 21.9 vs C2 22.01 (H-3); the TS-1-minor frequency was left open (109.7759i); TS-1-major-2 is a near-duplicate of TS-1-major. | Correct them in the mission. Say in SOURCES that TS-1-major is used and that -2 is a duplicate within 0.001 kcal/mol. |
| L-2 | L | **Citation rule coverage.** R9 cites the case paper and Grimme 2012. TJ's rule is "cite every paper … again in tutorials". The tutorial runs UMA (fairchem/OMol25) and GFN2 + ALPB, whose papers are already in README References but are not required in the tutorial. | The tutorial and the case page re-cite the UMA, GFN2-xTB and ALPB references from README References (verified DOIs, already there), plus Grimme 2012 for every ΔG. `test_references` also checks that the tutorial's DOIs are a subset of README References. |
| L-3 | L | Possible import cycle: the graph node `eta_rxncat_casestudy` "depends_on core, thermo, review", while R16 puts `CaseView` in `review/run_data.py` and `export_scheduler_run` takes the comparison. | `casestudy` must not import `review`. `review` takes the comparison as a plain mapping (or `casestudy` models only). Declare the edge as `review → casestudy`, not the reverse. |
| L-4 | L | `selectivity_kind`: the TSs are diastereomeric (a chiral catalyst), and `ee` demands single-member pathways (H-1). | Under Q-S2 A, `ee` with single members is fine; say why in the plan comment. Under B, use `de`. |
| L-5 | L | The v0.9.0 dependency table lists "Seeded TS from an SI geometry, unmapped (Tier 5)" as a v0.9.0 contract. Unmapped TS templates from a given geometry already exist in v0.8.0 (`t4_endo_exo_unmapped`, `missions/release-0.8.0/SPEC.md:149,289`). | Re-label it as v0.8.0. It is not a v0.9.0 risk. |
| L-6 | L | `family` is a closed enum (`organocatalysis\|nhc\|ru\|pd\|rh_ir\|ni`). That is fine for the roadmap, but a seventh family is a schema bump. | Keep it, and say so in POLICY.md. |

## v0.9.0 dependency judgement (what v0.10.1 relies on that v0.9.0 may not deliver)

| v0.9.0 item | Risk after v0.9.0 resolve | Effect on v0.10.1 |
|---|---|---|
| `summary.json` per-pathway ΔG‡ (v0.9.0 M-4d) | **may stay undefined**; `SchedulerRun` has no field for it | C-1: compute from `nodes` instead; v0.10.1 does not depend on it |
| A `steps` table | **not in v0.9.0 at all** | C-1 |
| `topology_policy` | plan-wide `RunPlan` field (C-1 makes it digest-neutral) | H-2: no per-node escape hatch |
| Minima audited vs the SMILES graph (H-4) | likely adopted | H-2: B-1 proton shift → exclusion |
| Digest-neutral additive fields (C-1) | Critical fix, expected | R13/R16 and Q-S2 A follow the same pattern |
| Frequency view (Amendment 1; Q-R2 open) | shape depends on Q-R2 | R17 links drop to what exists (as drafted) |
| Dual transcription (H-2) | expected | v0.10.1 makes it policy, plus M-3 and the H-3 `method` |
| `acceptance_record_v090.py` pattern | expected | R19 follows the compiled shape |
| v0.9.0 schedule | v0.8.0 is still at slice 16 (working tree); v0.9.0 is 6–7 slices plus one heavy slice | v0.10.1 cannot compile before the v0.9.0 push. H-4 moves everything measurable ahead of that |

## Section analyses

### Header, TJ decisions and lore Analysis
* **Clarifying Questions:** Does the heavy-run rule's "announce to `<seat>`" stay as roles only in slice text (SR-2 says so; the brief names the address)? Yes, roles in committed text; addresses only in seat messages.
* **What-If Scenarios:** Q-S1/Q-S2 are answered after compile → R3/R8 or the blast radius change in replan mode.
* **Points for Improvement:** Add Q-S1 and Q-S2 to the OPEN table. ADR-0040 is honoured (PM1 has UMA ΔE + qRRHO + A2), and ADR-0047 is honoured (GFN2 never gates). Every rule the brief lists is carried: SR-1 publish/scrub, R22 design export, SR-2 heavy runs, R9 Grimme 2012, ADR-0010/0014 no dependency. Add the M-5 "quote" definition to SR-1.

### 1. Introduction & Goals Analysis
* **Clarifying Questions:** G3 "derived values reproduce the reported ones to printed precision": what happens when one does not (H-3)?
* **What-If Scenarios:** G5 passes with zero gated rows because both are `missing` (C-1) and "no gated row fails".
* **Points for Improvement:** G1 asserts that a gated `missing` fails. G3 allows TJ-confirmed `known_mismatch` rows. G5 requires each gated row to be present.

### 2. Confidence Mandate Analysis
* **Clarifying Questions:** Risk 5 is now answered (H-2): A-1 has a neutral O–H, B-1 has N–H⁺. Does the score count the B-1 shift risk and the seeding gap (H-1)?
* **What-If Scenarios:** UMA moves B-1's proton to O, and the only ΔG(A→B) gate disappears.
* **Points for Improvement:** 6/10 is fair only after C-1, H-1 and H-2 are folded. As drafted it is about 4/10: neither gate has a data path, and the seeding premise is not implementable.

### 3. Scope Analysis
* **Clarifying Questions:** Is "seeds only" (Q-S2 A) in scope? It touches `conformers/` and `TSEnsembleOptions`, which §3's "no change to … the sampler" excludes.
* **What-If Scenarios:** The builder honours §3 and ships ETKDG samples, so the case no longer means "the paper's structures".
* **Points for Improvement:** Amend §3 per Q-S2's answer. Add "Boltzmann-averaged literature values" and "a seventh family" to Out of scope (M-7, L-6). Keep DFT out, with the M-8 reason.

### 4. User Stories Analysis
* **Clarifying Questions:** US-003: is the window on eta's value or the delta (M-1)?
* **What-If Scenarios:** US-006 cannot be followed from a wheel install (M-6).
* **Points for Improvement:** US-002 adds `transcription.method` and page ranges (H-3, M-3). US-005 adds the proton positions and the index order (H-2, M-9).

### 5. Technical Specifications Analysis: case choice and values
* **Clarifying Questions:** Should L3 come from the figure or from the article text? The text (p. 3658) is quotable. Where does L4's quote come from (figure only)?
* **What-If Scenarios:** A builder transcribes TS-1-minor from S139 only and misses its first three lines.
* **Points for Improvement:** H-3, M-2, M-3, L-1. The case choice (Q-D1 A) still stands. The SI's printed E/G/E_sp rows make every transcription checkable, which Wang 2020 lacks. I read the Wang article only to confirm "coordinates only, no energies", per the draft.

### 5. Technical Specifications Analysis: harness and policy (R1–R9)
* **Clarifying Questions:** How is the precision of a check row defined (half the last printed digit)? Who computes `transcription.sha256_b` for a figure value?
* **What-If Scenarios:** A later SI prints kJ/mol, Boltzmann averages or Δn ≠ 0 steps, and the closed sets need a schema bump mid-family.
* **Points for Improvement:** C-1 (selector), M-1 (window semantics), M-4 (signed key), M-7 (formulas/selectors now). R8's "unconfirmed → downgraded at compare time" is sound and keeps Q-D4's early row non-blocking.

### 5. Technical Specifications Analysis: case data (R10–R13)
* **Clarifying Questions:** Is A-1 one component with a dot-SMILES (it must be)? Which index order goes into the TJ row (M-9)?
* **What-If Scenarios:** `DetermineBonds` succeeds on the SI geometry (M1 green), but UMA moves B-1's proton (H-2). M1 cannot see that offline.
* **Points for Improvement:** H-1, H-2, M-9. Keep "nothing hand-edited; stop-and-report".

### 5. Technical Specifications Analysis: tutorial and page (R14–R17)
* **Clarifying Questions:** Does the tutorial show the solvated (SMD) and gas literature values side by side, with conformer labels?
* **What-If Scenarios:** A reader sees eta "favour the minor TS" and concludes eta is wrong. Without M-2's wording the page invites this.
* **Points for Improvement:** M-2 wording, M-6 source-checkout note, L-2 citations. R15's runner (`bash -euo pipefail`, refusing unterminated fences) is sound. Also have it refuse a block that `cd`s outside the scratch dir.

### 5. Technical Specifications Analysis: heavy E2E, Phase 3, verdict (R18–R22)
* **Clarifying Questions:** Do the 2× timeouts come from PM2 at the case's real options (seeds-only or not)?
* **What-If Scenarios:** Without Q-S2 A, slice 04 pays for extra TS P-RFOs that PM2 never sized.
* **Points for Improvement:** M-8. R20's Phase 3 body is written from scratch before the candidates-only commit (v0.9.0 M-7), as drafted. R22 is one `publish_scrub.py export` per file, as drafted.

### 5. Slice rules, measurements, blast radius, plan Analysis
* **Clarifying Questions:** Who arranges the GPU gap for PM1–PM3 during v0.9.0's offline slices (H-4)? The lead.
* **What-If Scenarios:** PM1 runs while a v0.9.0 seat holds the GPU. SR-2's own host check plus the lead's announcement prevent this.
* **Points for Improvement:** H-4 ordering. The blast radius adds `docs/licence-inventory.md` (M-5), and Q-S2 A's files (H-1) if chosen. Five slices with one heavy slice is the shortest auditable shape. What can run in parallel with v0.9.0's build: resolve's first transcription and M1 (offline, scratch, now), and PM1–PM3 (in a GPU gap). What cannot: compile (the root `SPEC.md`), any slice (one feature on the graph at a time), and anything that reads `summary.json`.

### 6. Negative Constraints Analysis
* **Clarifying Questions:** "DO NOT commit … SI text" vs the verbatim `quote` fields (M-5)?
* **What-If Scenarios:** A builder obeys "no ETKDG" but cannot meet it without changing the sampler, which §3 forbids (H-1).
* **Points for Improvement:** Add: "DO NOT gate a value marked `known_mismatch` or read from a figure only"; "DO NOT call a conformer-specific gas value 'the gas-phase' value"; "DO NOT change an existing plan's digest or stage keys (Q-S2 A is opt-in)".

### 7. Risks & Mitigation Analysis
* **Clarifying Questions:** Is "ESI licence not CC — low–medium" informed by the article also carrying "© RSC" (M-5)?
* **What-If Scenarios:** Both gated rows are missing (C-1), or B-1 is excluded (H-2).
* **Points for Improvement:** Add rows for C-1, H-1, H-2 and H-3. Correct "`topology_policy: report` exists for the node" to plan-wide.

### 8. Success Metrics Analysis
* **Clarifying Questions:** G5 "every gated row `pass` or TJ's PM1 ruling applies": what is the ruling if a gated row is `missing`?
* **What-If Scenarios:** G3 fails on 21.9 (H-3) and slice 02 stalls on a "stop-and-report" that is really a paper defect.
* **Points for Improvement:** G1 adds a `missing`-fails test and the Δn/`cycles` synthetic rows (M-7). G3 adds `known_mismatch` and page ranges. G4 adds `bind_plan` on both case plans (M-9). G5 requires both gated rows present.

## New TJ rows (`<seat>`, tagged question-for-tj)

- **Q-S1** `<queue-item>`: the printed barrier 21.9 does not reproduce from the SI (22.01). Recommended A: TJ-confirmed `known_mismatch`, never a gate input, tolerance = half the last printed digit.
- **Q-S2** `<queue-item>`: a seeds-only option so the case runs exactly the four SI structures. Recommended A: an opt-in, digest-neutral option for species and TS searches.

(The ids are Q-S\*, to avoid colliding with v0.9.0's Q-R1/Q-R2.)

**Next:** run `/hyper-resolve` to triage these findings and compile mission release-0.10.1 after the
v0.9.0 push.
