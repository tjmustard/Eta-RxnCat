# RedTeam_Report rev 1: eta v0.10.3, the Ru case study (Draft_PRD rev 1)

**Red team, 2026-12-04.** Row `<queue-item>`. Planning only: nothing committed, no host job and no engine run.

**Inputs (hashes checked, all match the brief):**
- `Draft_PRD_rev1.md` `f6633151ef814650432fc7a8d8cdd4e09380ad906a98d72173c12170f7884eca`
- `CONFLICTS_rev1.md` `ca1a2cbe372ffd6b9e5671678b378805e79f007b2d338ba0bf2ec4e1472f42d5`
- Context only: the 12-01 draft, amendments 1–2, rev 0 `RedTeam_Report.md` (`d7801f77…307e`), README.

**How the facts were read:**
- Code: `git show d3df4ca:<path>`, plus `git archive d3df4ca src` extracted into scratch for three offline probes. The working tree was not read.
- Records: the 12-02 and 12-03 precompute records (`<home>/.cache/eta-rxncat-tmp/precompute-v010/`), read only.
- Transcription: redone today from TJ's copies of the article and the SI. The architect's `v0103-arch/` scratch was never opened.
- DOIs: all eight checked at api.crossref.org today.
- Lore: `hyper_lore.py list --json` gives 49 CANON, 35 PROPOSED, 5 SUPERSEDED and 1 RETIRED.
- Code graph and ledger: not used. The brief keeps planning off the graph. Resolve measures the blast radius (draft §M-R).

**Scratch** (`<home>/.cache/eta-rxncat-tmp/v0103-rt/rev1/`):
- `overlap_probe.py` + `overlap_probe.json`: eta's `validate_transition_state` and `normal_modes` at `d3df4ca` on the 12-02 UMA Hessians, giving the overlap of every mode;
- `graph_probe.py`: graph key, bonds, Ru neighbours and automorphisms;
- `xyz/`: today's transcription;
- `show_headers.py`.

## Verdict

The plan is sound in shape. The "already built" claims hold. The case is real, neutral and correctly transcribed (one level label is wrong). The slice split is right: 4 before TJ's Q-F4 B, 5 with the node-E slice at the front.

The weak points are the TS identity exception (Q-F5) and the TS_cis convergence plan (G-D). Each rests on less than the draft says:
- The per-TS threshold amends two CANON ADRs, and it also lowers the GFN2 gate. Its written rule looks only one way.
- The M-R4 continuation cannot show that the E2E converges.

The 12-03 GFN2 records were not used. They show the GFN2 minimum moving the chelator N–H proton onto Ru.

**Scope update (lead, 23:26Z, from TJ via the advisor):** Q-F5 = **A** (0.35, as the draft). Q-F4 = **B**: build E into `summary.json` so the gas ΔΔE‡ gate is real. The architect proposes that as its own slice at the front of v0.10.3 (v0.10.4-precompile `Draft_PRD_rev1.md` §B, sha256 `a41996dc…fcc7`, read only), which makes 5 slices. TJ also confirmed the Ru structures by eye on the advisor's page. I judge the Q-F4 B slice in **M-7** and in "Q-F4 B slice" below. H-1 and H-2 are rewritten for TJ's answer, and L-4 is superseded.

**Counts: 0 C, 5 H, 7 M, 8 L.** No new TJ row.
- **Q-F5 A:** it can be built as TJ chose, if two conditions hold. The amendment of the two CANON nodes is approved before push (H-1). The two-sided check is applied as a **stop rule**, not as a re-tune (H-2).
- **Q-F4 B:** sound, and placed right at the front. It needs the conditions in M-7.

**Confidence:** the draft says 6/10. I agree, if H-1, H-2 and H-5 are resolved before compile.

## Findings register

| Id | Sev | Finding | Recommended resolution |
|---|---|---|---|
| **H-1** | **H** | **G-C (Q-F5 A) contradicts two CANON nodes and silently lowers the GFN2 gate.** ADR-0035 (CANON) decides "identity_passed = forming-stretch overlap ≥ 0.50". ADR-0047 (CANON) gates GFN2 on "a forming-stretch overlap ≥ 0.50". On GFN2 the scheduler's core-only gate reads `validation.options.min_forming_stretch_overlap` (`orchestrator/scheduler.py:229-233`). So a per-template threshold that reaches `TSValidationOptions` the way `with_forming_window` does also moves the GFN2 gate to 0.35. Q-F5 does not say so. The cited precedent is weaker than stated. v0.10.1 Q-V1 changed the forming **window**, and ADR-0077 (PROPOSED), which allowed that, says "The overlap, in-phase and mode-count checks stay global and unchanged" (`thermo/ts.py:118` cites it). The draft keeps the new ADR "PROPOSED, not a release gate". That ships code that contradicts CANON with no approved supersede (R23). | TJ has now chosen A (23:26Z). That decides the scope. It does not by itself amend CANON. 1. The G-C ADR **amends ADR-0035 and ADR-0047** by id and says which levels it covers. I recommend every level of the template, as `with_forming_window` does, stated in the text. 2. The release does not push until TJ has approved that amendment through `/hyper-lore-approve`. Put this in the verdict slice's acceptance. 3. The lead tells TJ, as an FYI through the advisor (not a new question), that A also lowers GFN2's overlap gate on the two Ru TSs, and that the per-TS value will be shown beside the highest non-reaction overlap (H-2). 4. Add ADR-0047 and ADR-0077 to `lore_refs`. |
| **H-2** | **H** | **The 0.35 rule looks only downward, and one of its inputs is not measured yet.** I measured every mode's overlap with the forming stretch (`overlap_probe.json`). Reaction mode: TS_trans 0.474 (SI) and 0.420 (UMA-optimised); TS_cis 0.511 (SI). The **highest real, non-reaction mode** is 0.148 (TS_trans SI), 0.283 (TS_trans optimised, 464 cm⁻¹) and **0.313 (TS_cis SI, 319 cm⁻¹)**. So 0.35 sits 0.037 above a real mode at TS_cis. ADR-0035's own justification was separation ("0.72–0.84 vs other modes ≤ 0.28"), and the rule never checks that side. Also, TS_cis has no optimised overlap (P-RFO failed). TS_trans lost 0.054 on optimisation, so the "lowest measured overlap" can still change after M-R4. What 0.35 lets through: a saddle whose one imaginary mode overlaps C1–C94 by ≥ 0.35. The KE-fraction gate (core {0, 1, 94, 95}, measured 0.81–0.92, threshold 0.60) and the phase check still apply. Together they stop an ethene-rotation or Ru–S saddle, so it is a narrowed check, not a loophole, but the margin is thin. | TJ fixed the value at 0.35. Keep it, and use the two-sided check as a **stop rule** (never a re-tune): 0.35 must lie at least 0.05 below every measured reaction-mode overlap **and** at least 0.03 above every measured non-reaction real-mode overlap, over every measured Ru TS geometry, including TS_cis after M-R4. Today's numbers allow [0.343, 0.370], so 0.35 passes. If M-R4 (or the E2E) breaks either side, stop and tell the lead and TJ; it is never re-tuned. The page and `ts_review` show, per TS, the reaction overlap, the threshold and the highest non-reaction overlap. |
| **H-3** | **H** | **The GFN2 minimum changes chemistry, and the draft does not use the records that show it.** The 12-03 GFN2 PM2 of 4atrans converged in 89 steps with `bonds_formed [[0, 79]]` and `bonds_broken [[75, 79]]`. The chelator proton H79 [H80] leaves N75 [N76] (1.055 → 2.318 Å) and binds Ru (2.215 → **1.485 Å**): a Ru–H species. A metal graph species is always record-only (`orchestrator/species.py:583-594`), so the GFN2 run keeps that member. K2g and K3g would then compare a Ru hydride with the TSs, and the page would show those numbers under TJ's name. The draft treats seed Q3 ("record-only audit") as answered, and its Measured table lists GFN2 single points only. UMA keeps the proton (N–H 1.031 Å, Ru···H 2.443 Å after PM2), so the UMA gates are unaffected. The 12-03 GFN2 P-RFO of TS_trans also hit `max_steps` at 1713 s (best max gradient 2.3e-4; its last frame lies 1.7 kcal/mol below the best frame). | 1. Add the 12-03 GFN2 rows to the Measured table. 2. Add `N75-H79` and `Ru0-H79` to `--distances` and to the start → end record on both engines. Add "the N75–H79 proton moves to Ru" to R14's UMA stop rule. 3. GFN2: drop K2g/K3g, or label them on the page and in CHANGELOG as "the GFN2 minimum is a different species (N–H → Ru–H)". Keep K1g (TS–TS). I recommend dropping them. 4. Label the GFN2 TS rows "expected `missing`" before the run (v0.10.2 L-8). |
| **H-4** | **H** | **The account of K2 and K1 does not match the physics (the v0.10.2 H-1 pattern).** (a) PM1 runs at **non-stationary** geometries on UMA's surface: max force 0.0236 (TS_trans), 0.0138 (4atrans), 0.0101 (TS_cis) Eh/bohr. Its 18.49 lies near the paper's 18.94 by coincidence of geometry, not because UMA reproduces the barrier. The E2E measures about PM2's relaxed **15.9, 3.0 below the paper**. §2's "UMA reproduces every sign and a barrier close to the paper's" is wrong framing. (b) **Is K2's window honest?** By rule, yes: POLICY/ADR-0089 builds it from the SI-geometry projection and the relaxed value, ± 1.0. But its upper 2.6 kcal/mol exist only because of PM1, and that is the only reason the paper's value lies inside. It is a reproducibility window, loose upward. (c) PM2 is the precompute's **standalone P-RFO runner at `e946532`** (157 commits before `d3df4ca`; `optimize/` is unchanged since, `thermo/` is not), not the pipeline. (d) The draft could already have read the relaxed ΔΔE‡: TS_cis's best near-converged frame (−2849.222930 Eh, max gradient 1.1e-4) minus TS_trans PM2 (−2849.227828 Eh) gives **+3.07 kcal/mol**, against +6.90 at PM1. With PM1's thermal term (+1.68), the relaxed ΔΔG‡ comes to about **+4.7**. The sign holds, with half the margin, and "4 kcal/mol below the paper" becomes about 8. | 1. Rewrite §2 item 2, §7 and the tutorial bullets. K2 = "UMA's relaxed 4atrans → TS_trans barrier; the window spans the SI-geometry projection (non-stationary on UMA) and the relaxed value". Never write "close to the paper's". 2. Name PM2 "standalone P-RFO (precompute runner, eta `e946532`)" in PM.json, SOURCES and the tutorial. 3. Add a §7 risk: K1's relaxed sign margin is about 3–5 kcal/mol, not 8.6. 4. The page shows PM1's forces beside PM1's values. |
| **H-5** | **H** | **G-D: M-R4's continuation cannot show that the E2E converges, and the fallback is left to slice 03.** M-R4 restarts from the best-gradient frame with a fresh exact Hessian. The E2E runs one P-RFO from the SI seed. Those are different trajectories, and the rule "steps used, rounded up, + 100" counts only part 2's steps. The failure mode was a gradient already under threshold (1.1e-4 vs 4.5e-4) while the **step** criteria did not settle (`prfo.py:533-541` needs all four). That fits soft-mode drift, where more steps need not help; the last frame lay 0.10 kcal/mol below the best one. If it still fails, the draft finds out in slice 03, where a missing K1 is a release fail. | 1. M-R4 = **one uninterrupted P-RFO from the pinned SI seed through eta's own TS path at the stacked base** (a one-TS seeds-only plan via `eta-rxncat run`, or `run_transition_state`), `max_steps` 400 (about 18 min at 2.65 s/step, under the 1800 s default wall). Record steps, ν, the overlap (H-2's input) and the distances. 2. N = the steps used, rounded up to 100, + 100, capped where N × 2.65 s < 1800 s (L-5). 3. If it does not converge: before compile, the lead puts one question to TJ (K1 report-only, so a missing row is `missing`, not `fail`; or hold the case). Not opened now; it exists only if M-R4 fails. |
| **M-1** | M | **The overlap shortfall is explained by the wrong mechanism.** The draft says the alkylidene C "moves toward the whole ethene" and that this caps a one-pair overlap. Measured: the mode's motion on C1/C94 is **well aligned** with the stretch (cos 0.84–0.86). What caps it is the **norm share**. Only 25–30 % of the unit Cartesian mode lies on the forming pair (bound √share = 0.549 / 0.500 / 0.661), while about **44 % lies on the four ethene H** (sp² → sp³ pyramidalisation) and 5–30 % elsewhere. Organic cycloadditions reach 0.72–0.84 because two forming bonds put more of the norm on the stretch. Ru (0.5 %) barely moves. | Correct the Q-F5 text (via the lead's append), the tutorial bullet and the proposed field note: "With one forming C–C pair, the light ethene H carry about 44 % of the Cartesian mode's norm, so a one-pair overlap is capped near √0.25–0.30 ≈ 0.50–0.55 even at a real saddle." This is also the design input for v0.10.4's metal identity rule. |
| **M-2** | M | **Egas is the M06-D3/LACV3P++\*\* single point, not B3LYP-D3/LACVP\*\*.** Table S3's header groups (bbox x-ranges): "gas-phase B3LYP-D3/LACVP\*\*" spans 200.8–313.0, over ZPE/S/H; "solvated M06-D3/LACV3P++\*\*" spans 335.0–444.1, over Egas (328.2–377.5) and Esolv. Gsolv rebuilds from the printed Egas (Egas × 627.509 + Esolv + ZPE + H − 298.15·S) with one constant offset (−1.497 kcal/mol for all three rows), and the article (p. 722) says G uses "M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\*" energies. My rev 0 report made the same mistake. Also, L1/L3d/C3/L7 write `TS_trans.g`, which is not an `Energy` quantity (`e_opt`, `g_opt`, `e_sp`, `g_corr`). | L2 and L6 operands become `e_sp`, level "M06-D3/LACV3P++\*\*//B3LYP-D3/LACVP\*\*", solvent `null` (the CPA case uses `e_sp` for single points). Name the G rows' quantity, the CPA vocabulary's choice for a composite solvated G (resolve confirms `g_corr` vs `g_opt` from the docstring). Fix Checklist 1 ("Levels", the structure table header) and the tutorial's ΔE comparison text. The −1.497 offset cancels at Δn = 0; SOURCES may note it as an observation. |
| **M-3** | M | **M-R1's equality rule can never pass as written.** The precompute inputs carry 8 decimals and the SI prints 9 (`-1.42184916` vs `-1.421849155`). Today's transcription vs the precompute inputs: element order equal, max \|Δ\| = 5.0e-9 Å on all three structures (equal to my rev 0 parse, Δ 0.0). "max \|Δ\| = 0.0 → PM records apply, else re-run PM1 + PM2" always triggers a needless UMA rerun, or forces resolve to break its own rule. The draft's "the same digit strings" is false. | M-R1: "max \|Δ\| ≤ 1e-8 Å (the precompute files round the SI's 9 decimals to 8) → the PM records apply". The pins keep the SI's 9-decimal strings. Correct the Checklist 1 sentence. |
| **M-4** | M | SR-2 says only "Exit 75 means re-submit". The host rule also has **exit 3** (in-slot host check refusal = re-submit, wake the lead). This repeats v0.10.2 M-4. | SR-2: "Exit 75 (queue) or 3 (in-slot hostcheck refusal) means re-submit, never a verdict; a chain re-submits on 3 too and wakes the lead. A timeout, cap kill or OOM is stop-and-report." |
| **M-5** | M | **The free-window plan (slices 01–02 during v0.10.2's Phase 3 wait) gives two ledger writers.** The v0.10.3 slices' audits write `architecture.yml` (apply-review) on the stacked branch. v0.10.2's verdict audit writes it on its own branch later. The draft merges the v0.10.2 release "before 04", which is after v0.10.3 slices 01–03 have written the ledger. That is the pipelined-ledger hazard. | If the lead takes the window: merge v0.10.2's verdict into the v0.10.3 branch **before any further v0.10.3 ledger write** after it lands, and re-derive the ledger with `hyper_ledger.py` rather than hand-merge. Or hold v0.10.3's apply-review until that merge. The lead rules at compile. |
| **M-6** | M | **The singlet–triplet gaps are vertical, and "416 electrons" is not evidence of neutrality.** PM1's `mult3` is a single point at the singlet SI geometry, so 15.5 / 19.2 / **6.9** are vertical gaps. The adiabatic TS_cis gap is smaller, and UMA's Ru spin-state energetics are unvalidated. A dication would have 414 electrons, also even, so the count tells nothing about charge. The PBF Esolv (−1.3 to −4.5 kcal/mol vs about −60 for a dication) is the evidence. Neutrality itself holds. | The early row (R12), SOURCES and the tutorial say "vertical UMA singlet–triplet gap (triplet single point at the singlet geometry)". Drop the electron count as charge evidence in Checklist 8. No run change: eta's runs are closed-shell singlet by contract. |
| **M-7** | M | **The Q-F4 B slice (TJ's B) is sound and placed right, but it needs five conditions.** (a) **Two definitions of "the node's energy".** The architect defines E as the electronic energy of the lowest-G member, while `g_hartree_by_level` is the ensemble G (`refine.py:311-317`). For a multi-member node, ΔE and ΔG then describe different objects. For Ru (seeds-only, one member per node) they coincide. (b) The named regression already exists: `tests/unit/test_dump_stability.py` re-dumps every committed plan, run record and summary byte-equal. (c) ADR-0075 (PROPOSED) fixes "five CSV tables"; a sixth `node_energies` table amends it. (d) **The gate it enables:** L2 (ΔΔE‡ cis − trans, 10.777, which is the gas **M06** single point per M-2) on the UMA plan. Basis: PM1 +6.902, plus M-R4's relaxed value (about +3.1, H-4 d). A sign gate is honest. A window would be about [2.0, 7.9], with the literature value outside it, which is legitimate as reproducibility but must be said. L6 (ΔE‡ 19.942) is not covered by TJ's words, which were about ΔΔE‡. (e) **The draft's Q-F4 A text is spread through it** and must all turn: §3 out of scope, Checklist 2's row, Checklist 1's L2 "report" and the note under Comparisons, Checklist 4's tutorial bullet, §6 "DO NOT gate L2/L6", R18's Known issue, Goals and the slice table (now 5). | (a) The ADR and the tutorial state both definitions. A unit test with a two-member node shows they differ there. The tie-break for equal G is fixed (lowest member index). (b) Slice 01's acceptance names `test_dump_stability.py` green with no pin edit, plus a fresh fake-engine run carrying E. (c) The slice's ADR amends ADR-0075's table list. (d) Add **K5**: `node_difference` uma [TS_trans] → [TS_cis] with `energy: e` against L2 (operands `e_sp`, M-2), **sign** gate. A window only if TJ approves it at Phase 3, as for K1. L6 stays report-only; the plan shows the E2E's E-based value beside it. (e) Resolve turns every Q-F4 A sentence in the compile, keyed to TJ's 23:26Z answer. Future re-runs of committed cases and tiers will show the new field in candidate-vs-fixture deltas; CHANGELOG calls it additive. |
| L-1 | L | "dedup_capped is not reachable: seeds-only calls no TS sampler" is half right. The TS seed path still computes heavy-atom automorphisms after the seed's search (`ts_ensemble.py:718-723`) whatever the sampler. The catch is on the path; it cannot fire at 32 automorphisms. | Reword Checklist 2's carry row. |
| L-2 | L | R19's sweep of `\.xyz\b` names would also hit the case's own repo paths (`xyz/int4atrans.xyz` …). | Replace only SI and PDF file names, not repo paths, and record both counts. |
| L-3 | L | UMA memory: PM1's FD Hessian peaked at **6,814 MiB RSS** against `--ram-mb 7168` ("the job's own peak"): 5 % headroom. The E2E runs all three nodes plus the GFN2-ALPB refine in one pytest process. Not a kill risk (no MemoryMax on UMA), but an under-reservation. | Slice 03 records peak RSS. Above 7168, it reports to the lead; it never retries larger. |
| L-4 | L | Q-F4 claim verified: summary node rows carry only `g_hartree` (`orchestrator/reporting.py:53-61, 306-311`; `casestudy/compare.py:135-140`). But the run store holds `ThermoResult.electronic_energy_hartree` per member, so report-only can show the **E2E's** ΔΔE‡ and ΔE‡, not only PM numbers. | **Superseded by TJ's Q-F4 B (23:26Z):** E now reaches the summary through M-7's slice. Keep only: the page shows the E2E ΔE‡ (L6) from the new table. |
| L-5 | L | G-D's N must fit P-RFO's default `max_wall_time_s` 1800 (`prfo.py:241`): about 2.65 s/step on UMA, so N ≤ about 600. | State the cap, or set `max_wall_time_s` with N. |
| L-6 | L | Renumbering "changes only version strings" is slightly overstated. Checklist 8 itself shows slice 01 moving to whichever metal family ships first. The base, the digest pins, the plan's bind path past `charged_run_not_supported_v080`, and the age of the `e946532` PM records also change. | Say "names, base and slice 01's ownership change; the case, the gates and the contracts do not". The Ru-neutral claim holds (M-6). |
| L-7 | L | Rev 0 L-3 carries: ADR-0035 (CANON) context still says "1.976 Å" (the real C–C cutoff is 1.97 Å). Only the ADR-0074 docstring note is carried. | Fix it in the H-1 amendment's text, or add it to the lore note for TJ. |
| L-8 | L | v0.10.2's G-1 reads the precompute `part1` records. TS_cis's PM2 will come from M-R4 (a new job or a part 2). | R6 names the record G-1 reads for TS_cis, and its sha256. |

## Answers to the lead's questions

### "Already built" claims, at `d3df4ca`
Each claim was traced to the introducing commit with `git log -S`, not to the commit messages, and read in the code.

| Claim | Verdict | Evidence |
|---|---|---|
| GW-1 shipped in v0.10.0 at `d1f03c8` | **True** | `identity: Literal["smiles", "perceived_graph"]` was introduced by `d1f03c8` (`core/run_plan_models.py:144`). `_check_identity`, `metal_requires_perceived_graph`, `perceived_graph_needs_seed`, `seed_graph_mismatch` and `etkdg_needs_smiles` are in `orchestrator/run_plan.py:333-390`. The seeds-only pool is at `conformers/generate.py:385-408`. Both commits are ancestors of `d3df4ca`. |
| Capped σ at `d1f03c8` | **True** | `def capped_sigma` was introduced by `d1f03c8` (`thermo/rrho.py:165-190`, `SIGMA_CAP_REASON = "automorphism_cap"`). The 12-02 records show `fallback_1` on all three structures. |
| dedup_capped catch at `b56e386` | **True** | `DedupCappedError` and `dedup_capped` in `ts_ensemble.py` were introduced by `b56e386` (`ts_ensemble.py:718-723`). For species: `orchestrator/species.py:926-928`. The path is `orchestrator/species.py`; the draft wrote `species.py:`, which resolve should qualify. See L-1. |
| Record-only metal audit | **True** | `orchestrator/species.py:583-594` (`report_only = self.spec.bonds is not None and contains_metal(...)`). H-3 shows what it keeps. |
| Bind probe facts | **Reproduced** | On my own transcription: key `graph:04eb66afc835`, 106 bonds, Ru neighbours C1, C24, S73, C94, C95, **32** heavy-atom automorphisms, at all three geometries (one graph, as ADR-0035's premise expects). The node-id pattern `^[A-Za-z][A-Za-z0-9_.-]*$` (`core/graph.py:100`) refuses `4atrans`. The case `Slug` allows `int4atrans` and `TS_trans`. |
| P-RFO in the pipeline | **Checked** | The first step needs a Hessian eigenvector with forming-stretch overlap ≥ 0.60, else `no_reaction_mode` (`prfo.py:508-518`). The 12-02 runner passed `forming_bonds` to `PRFOOptimizer`, and both UMA TS searches got past that step, so this is not a blocker. |

### The gates
- **K1** (ΔΔG‡ cis − trans, L1 12.594, sign): right as a sign gate. Unlike v0.10.2, the sign comes from electronics: PM1 ΔΔE‡ is +6.90, the relaxed value about +3.1 (H-4 d). The thermal term only adds. The relaxed margin is smaller than the draft implies.
- **K2** (window [14.9, 19.5], basis PM1 18.489 / PM2 15.908): honest by POLICY/ADR-0089, not fitted beyond that rule. Its account must change (H-4): the E2E sits about 1.0 above the lower edge, by construction, and the paper's value is inside only because of the non-stationary PM1.
- **Q-F4:** the draft's claim was true: no E reached `summary.json` at `d3df4ca`. TJ has chosen B, so the gate becomes real through M-7's slice. Its K-row is K5, a sign gate (M-7 d).

### Q-F5: principled rule or loophole?
A narrowed check with a thin margin, not a loophole. The KE-fraction and phase gates still discriminate (H-2). As written, though:
- it amends two CANON nodes and the GFN2 gate without saying so (H-1);
- its rule ignores the non-reaction side (H-2);
- its physics is misstated (M-1).

**TJ chose A (23:26Z).** It is buildable as chosen if:
- the amendment of ADR-0035 and ADR-0047 is approved before push (H-1);
- the two-sided check guards 0.35 as a stop rule, including TS_cis after M-R4 (H-2);
- the tutorial states the corrected physics (M-1).

If M-R4 or the E2E breaks the two-sided check, the lead and TJ hear about it before anything is re-tuned. The GFN2 side effect goes to TJ as an FYI (H-1 item 3).

**TJ's by-eye confirmation:** the case has two TSs and one minimum. The lead should record which structures TJ confirmed, and that a by-eye check of the SI geometries is not the Phase 3 verdict on eta's E2E TSs (Q-C8 still applies).

### G-D (TS_cis)
Not enough as planned (H-5). Use one uninterrupted run through eta's own path, and get the fallback decided before compile.

### Spin and charge
Neutral: confirmed (the Esolv argument). Singlet: the paper's model and eta's contract. The gaps are vertical (M-6).

**Renumbering to v0.10.6:** fine. The Ru case needs no charge support. The plan changes a little more than strings (L-6).

### Cost and GPU
- UMA: about 15–20 min for the E2E, or about 25 min with a 300-step TS_cis; 0.5–2.2 GB VRAM; peak RSS 6.8 GiB (L-3).
- GFN2: the TS P-RFO reaches 100 steps at about 1713 s, against the 1800 s wall, so both TS rows are expected `missing`. The draft's ≤ 1.5 h / 5400 s timeout is right.
- M-R4 per H-5: about 18 min of UMA.

### Transcription (independent, today)
- **Structures:** S17 left (4a trans), S17 right (5a‡ trans, 275.02i), S21 left (5a‡ cis, 419.84i). Each has 100 atoms, RuC40N6H50S2O.
- **Table S3 (p. S10):** the three rows match the draft exactly:
  - 4atrans: Egas −2847.425848, Esolv −2.4487, Gsolv −1786323.645;
  - 5a‡trans: −2847.394068, −2.0104, −1786304.709;
  - 5a‡cis: −2847.376893, −2.1328, −1786292.115.
- **Recomputed:**
  - L1 12.594;
  - L2 10.777475 (Δ 0.000475 < 0.0005);
  - L3d 18.936;
  - L6 19.942;
  - L7 31.530;
  - L4 basis 31.150;
  - solvent shares +0.438 (L3d) and −0.122 (L1).
- **Levels:** see M-2.
- **Citations:** the paper's own reference list cites Becke 1993, Lee–Yang–Parr 1988, Goerigk & Grimme 2011 (for B3LYP-D3), Hay & Wadt 1985, Zhao & Truhlar (M06), Tannor 1994 and Marten 1996 (PBF), and Bochevarov 2013 (Jaguar 9.5). That matches Checklist 3.

### Licence
- **Article:** p. 720 "© 2022 The Authors"; Crossref licence `creativecommons.org/licenses/by/4.0/`. CC BY 4.0 confirmed.
- **Peschek 2019:** Crossref gives the ACS policy URL only. Background only is right.
- **Jaguar paper:** CC BY-NC-ND 3.0. That is irrelevant to citing it.
- **DOIs (all verified):**
  - 10.1021/acs.jpca.1c09336
  - 10.1021/acscatal.8b03445
  - 10.1063/1.448975
  - 10.1039/c0cp02984j
  - 10.1021/ja00105a030
  - 10.1021/jp953087x
  - 10.1002/qua.24481
  - 10.1002/chem.201200497

### Q-F4 B slice (TJ 23:26Z): placement, scope, the K-gate it enables
- **Placement:** agreed, as its own slice at the **front** of v0.10.3 (`node-electronic-energy`), before the case-contract slice.
  - Ru is its first consumer.
  - It is not charge-related.
  - Its proof (old run records and summaries re-dump byte-equal; new runs carry E) differs in kind from the case-schema digest proof.
  - Folding it into the case-contract slice would put two `src/` blast radii (the scheduler's run record and the case schema) under one audit.
  - It must not go into the charged-species release, which would couple two independent risks. The architect says the same.
- **Scope:** the architect's six files, plus the regression `test_dump_stability.py` (M-7 b) and the ADR-0075 amendment (M-7 c). The review export stays G-only, as proposed. The refinement-level E (GFN2-ALPB single points) is reported, never gated (ADR-0047).
- **The gate:** K5, a sign gate on L2 (M-7 d). L6 stays report-only unless TJ extends it.
- **Earlier cases:** the architect's recommendation stands: CPA and NHC ΔE rows stay report-only (their records hold no E, and the NHC's UMA ΔΔE‡ has the opposite sign). That is a separate TJ question, the advisor's to ask.
- **Cost:** about 3–4 h build plus 2 h audit, CPU only. That is plausible for about 150–250 lines.

### Slices
**Keep 5 now: node-E, case contracts, data + tutorial, heavy + Phase 3, verdict.** The two `src/` slices stay apart (above). A fold of the earlier 4 into 3 would not have been safer either:
- Slice 01 is the only `src/` change. Its proof (digest neutrality, serializer mutation, and now the H-1 amendment) differs in kind from the data slice's (transcription, pins, case check).
- Its content (G-C) depends on Q-F5, and under renumbering it may move wholesale to another metal family.
- Folding saves one audit and costs that separation.
- ADR-0027's split holds either way (03 record + Phase 3, 04 verdict).

## Rev 0 findings: closed or carried

| Rev 0 | Status | Where |
|---|---|---|
| C-1 perceiver is connect-the-dots | **Closed** (Q-U1 A; no perception change; §6 "DO NOT reimplement the cutoff"; field note withdrawn). The ADR-0074 text note goes to the lead for v0.10.4 | §3, §6, lore |
| H-1 GW-1 blast radius / digests | **Closed** (built in v0.10.0; the C-1 digest pattern is carried to G-A/G-B/G-C as R4) | Checklist 2, R4 |
| H-2 smaller GW-1 / automorphism trap | **Closed** (heavy-atom dedup; 32 automorphisms, reproduced) | Checklist 2 |
| H-3 audit reference / Ru–S | **Closed** (own-graph reference, record-only; `report` kept). What record-only keeps on GFN2 → **H-3** | Checklist 2 |
| H-4 TS identity inputs | **Closed** for naming (forming bonds and core per TS; the ethene swap stated). Its "no threshold change" resolution is overtaken by Q-F5 → **H-1, H-2, M-1** | Checklist 1–2 |
| M-1 index base | **Closed** (SI 0-based with 1-based labels; SR-4) | Checklist 1 |
| M-2 export / SI names | **Closed** (one document; `.xyz`/`.zip`/`_si_` sweep). Over-match → **L-2** | R19 |
| M-3 pins by page/column/label/sha | **Closed** | R7 |
| M-4 window meaning / qRRHO vs RRHO | **Carried**: the basis rule and both PM numbers are in; the account → **H-4** | Checklist 1, 4 |
| M-5 rules on the core slices | **Closed** (SR-1…SR-7 on every slice; R4) | Slice rules |
| L-1 transcription traps | **Closed** | R7 |
| L-2 L7 label | **Closed** | Checklist 1 |
| L-3 ADR-0035 "1.976 Å" | **Carried** → **L-7** | lore |
| L-4 neutral singlet / gap in the early row | **Closed**; vertical label → **M-6** | R12 |
| L-5 slips | **Closed** | — |
| (rev 0 transcription table) Egas level "B3LYP" | **Wrong in rev 0 too** → **M-2** | — |

## Rules the mission must carry

| Rule | In the draft | Note |
|---|---|---|
| Scrub/publish gate; design export to `docs/prd/v0.10.3/design/` | SR-1, R19 ✓ | sweep over-match L-2 |
| Host queue: UMA `--ram-mb 7168`, no `--gpu`, 75/3 = resubmit; timeout, cap kill or OOM = stop-and-report | SR-2: reservations ✓, no `--gpu` ✓, stop-and-report ✓, **exit 3 missing** | M-4 |
| Verified DOIs; every ΔG cites Grimme 2012 (10.1002/chem.201200497) | SR-6, R17 ✓ (all DOIs re-verified) | — |
| MIT/BSD core, no new dependency | Checklist 3, §6 ✓ | — |
| TJ 12-04 Roadmap rule in the verdict's acceptance | Checklist 7 ✓ (README:707 currently lists Peschek + Martínez on the Planned line; Built carries Martínez only) | — |
| Lore amendment approved before push | missing | H-1 |

## Section analyses

### Header, TJ decisions and lore
- **Clarifying questions:** Does G-C apply on GFN2? The code says it would (H-1). Does "the G-C ADR stays PROPOSED" survive R23, when ADR-0035 and ADR-0047 are CANON?
- **What-if:** TJ answers Q-F5 A without knowing it moves the GFN2 gate. A later family reads the per-TS field as a general escape hatch.
- **Points for improvement:** H-1 items 1–4. Q-F5's option B text says "0.02 margin on TS_trans"; with H-2's numbers, B's 0.40 sits 0.087 above the TS_cis non-reaction mode and 0.020 below TS_trans, so the text is right.

### 1. Introduction & Goals
- **Clarifying questions:** Does G3 require the start → end record to include the N–H track? (H-3)
- **What-if:** G3 passes with K2g computed on a Ru–H minimum.
- **Points for improvement:** G1 adds "the G-C amendment is approved before push" (H-1). G3 adds "no proton transfer N75 → Ru on UMA".

### 2. Confidence Mandate
- **Clarifying questions:** none.
- **What-if:** the relaxed ΔΔG‡ is about 4.7, not 8.6 (H-4 d).
- **Points for improvement:** rewrite item 2 (H-4); hold-down item 2 needs H-5's plan; add H-3.

### 3. Scope
- **Clarifying questions:** none.
- **What-if:** none new.
- **Points for improvement:** "charged or open-shell runs" is correctly out of scope. Add that GFN2's minimum is out of the comparison if K2g/K3g are dropped (H-3).

### 4. User Stories
- **Points for improvement:** US-003 adds "the highest non-reaction overlap" (H-2). US-005 adds the non-stationary-PM1 point (H-4) and the corrected overlap physics (M-1).

### 5. Checklist 1 (case, values, provenance)
- **Clarifying questions:** Which `Energy` quantity do the G rows use? (M-2)
- **What-if:** the L2/L6 labels ship as B3LYP and the tutorial compares UMA ΔE against the wrong level.
- **Points for improvement:** M-2, M-3. The table "12-02 input sha256" column is not the pin (v0.10.2 L-5 applies the same way).

### 5. Checklist 2 (gaps, carries, measurements)
- **Clarifying questions:** none open beyond H-5.
- **What-if:** M-R4 converges in a continuation and the E2E does not (H-5).
- **Points for improvement:** add the 12-03 GFN2 rows (H-3); L-1; L-8.

### 5. Checklist 3 (licence)
Confirmed (see above). No change.

### 5. Checklist 4 (tutorial, E2E, page)
- **What-if:** the page shows K2g from a Ru hydride.
- **Points for improvement:** the page gains, per TS: reaction overlap, threshold, highest non-reaction overlap, PM1 forces, vertical S–T labels, and the N–H track (H-2, H-3, H-4, M-6). The E2E ΔE values come from the store (L-4).

### 5. Checklist 5 (cost)
- Correct within about 25 %. Add M-R4 per H-5 (about 18 min) and L-3's RSS record.

### 5. Checklist 6 (dependencies, order)
- **What-if:** two ledger writers (M-5).
- **Points for improvement:** M-5. Keep 4 slices.

### 5. Checklist 7 (Roadmap citation rule)
Correct and verified against README at `d3df4ca` (Planned line 707; Planned case studies 876–878; Peschek is not yet in References).

### 5. Checklist 8 (charge, renumbering)
Neutral confirmed. M-6 and L-6 wording fixes.

### 5. Requirements and slice rules
- **R6:** add `N75-H79` and `Ru0-H79` (H-3); name the TS_cis PM2 record (L-8).
- **R8:** `optimizer_options` with N (H-5, L-5); `min_forming_stretch_overlap` from the two-sided rule (H-2).
- **R14:** add the proton-move stop rule (H-3).
- **R19:** L-2.
- **SR-2:** M-4.

### 6. Negative Constraints
- Adding "DO NOT change ADR-0035's global threshold" is right, but G-C does change ADR-0035's decision text. Say "except by the approved amendment" (H-1).
- Add: "DO NOT report a GFN2 barrier from a minimum whose bonds changed" (H-3).

### 7. Risks & Mitigation
- Add: K1 relaxed margin about 3–5 kcal/mol (H-4).
- Add: G-C lowers the GFN2 gate (H-1).
- Add: GFN2 4atrans transfers its N–H to Ru, which is **certain** on the 12-03 record (H-3).
- Add: parallel-window ledger divergence (M-5).
- Re-rate "TS_cis does not converge" with H-5's plan.

### 8. Success Metrics
- **G1:** plus the amendment approved before push (H-1).
- **G2:** M-R1's tolerance (M-3).
- **G3:** the N–H track, and the non-reaction overlap shown (H-2, H-3).

## Notes for the lead (not this diff)
- The H-1 amendment is TJ's through `/hyper-lore-approve`. A seat only proposes it.
- v0.10.4's metal identity rule (GW-2 era) should start from M-1's norm-share finding: a mass-weighted or heavy-atom overlap is a global design question, not this release's.

*Next stage: `/hyper-resolve`. TJ has answered Q-F4 (B) and Q-F5 (A). The compile carries M-7 and H-1 to H-5.*
