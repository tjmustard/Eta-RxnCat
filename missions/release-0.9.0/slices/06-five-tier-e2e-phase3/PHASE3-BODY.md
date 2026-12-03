# eta-rxncat v0.9.0 Phase 3: your review batch

Every number below is read from `docs/prd/v0.9.0/ACCEPTANCE_RESULT.json` (derived by
`tests/e2e/acceptance_record_v090.py` from the committed candidates) or from this slice's proof files.
Nothing under `tests/candidate_outputs/v0.9.0/` is promoted; only you promote (ADR-0027). Every dG,
dG-dagger and ddG-dagger is quasi-RRHO: Grimme, *Chem. Eur. J.* **2012**, 18, 9955, DOI
10.1002/chem.201200497. Reference structures, windows and barriers for Tiers 1-4: Liu, Paton, Kim,
Liang, Houk, *J. Am. Chem. Soc.* **2013**, 135, 15642, DOI 10.1021/ja408437u. Tier 5: Cheong and Houk,
*J. Am. Chem. Soc.* **2004**, 126, 13912, DOI 10.1021/ja0464746.

**Open the bundle:** `tests/candidate_outputs/v0.9.0/review/index.html`, offline, then each row's
link: 22 sub-bundles (one per run, both engines), 177 files listed, root manifest sha256
`540fb70f374d69124514e455c752f5d2293e4f1f5f2aa46ea8c6769f79a3b595`. Checked: every manifest verifies;
no host data; the CSP gate on 23 pages; the M12 browser smoke from `file://` in Chrome 158 and
Firefox 159, **1037 checks passed, 0 failed in each browser** (76 network nodes drawn of 76, 170 TS
modes animated of 170, 626 trajectories played of 626, 0 CSP violations, 0 console errors, no
network request). Totals over the ten tier x engine runs: 82 rows, 45 pass, **0 fail**, 21 reported,
16 not computable; stall count 0.

## Items (each: path, what you accept, answer; the Recommended one is marked)

**1. Visual audit of the bundle** (the three new views: topology, conformers, frequency-mode table,
plus the network). You accept that each TS has one imaginary mode along the forming bond, the
topology view marks intact and excluded structures correctly, and the conformer table reads right.
- A. The audit holds. **Recommended** if your visual check finds nothing.
- B. Findings: list run and node; nothing is promoted.
- C. Hold, with reasons.

**2. CONFIRM the forming-bond window for C-N and C-O: [1.55, 2.55] A** (slice 08; TJ decision 2 A,
pending your confirmation). It replaces the 1.90 A identity minimum, which rejected Tier 5's forming
bonds at 1.68-1.83 A. C-C is unchanged (1.90-2.90 A); X-H is left to v0.10.5, which measures it.
- A. Confirm [1.55, 2.55] A. **Recommended**: the converged UMA dimethylamine TS sit at 1.69-1.79 A
  (O-13 1.694, N-14 1.725, N-14' 1.792).
- B. Give another window.
- C. Hold.

**3. Tiers 1-4 on both engines** (`t1.gfn2` ... `t4.uma`). All 8 tier x engine runs exit 0, no
failed row. UMA: Tier 2 dG_r(gas) -32.01 kcal/mol (window -42.0 to -20.0); Tier 3 dG-dagger TS1a_n
19.58 (window 10.7-24.7) and TS1b_n 29.09 (window 20.0-34.0); Tier 4 major endo, ddG-dagger 4.60.
GFN2 reports (never gated, ADR-0047): Tier 2 dG_r(gas) -52.36; Tier 3 12.94 and 18.44; Tier 4
ddG-dagger 3.98, pruning fired on `downstream_exo_minor`. Tier 4's pruned TS1b_x starts from the
engine-relaxed exo graft, as v0.8.0 did (slice 10).
- A. Promote the eight runs. **Recommended**: every gated row passes.
- B. Promote the ones you list.
- C. Hold.

**4. Tier 5, dimethylamine pair (the gated result)**. On UMA the O-13 and N-14' TS both compute and
pass their gates; the gap dG(N-14') - dG(O-13) is **-6.85 kcal/mol** (gated on its sign; literature
-3.7 reported beside it, the same sign, 3.15 kcal/mol more negative);
every spectator ring is intact. TS: O-13 forming C-O 1.694 A, -505 cm-1; N-14' forming C-N 1.792 A,
-432 cm-1. N-14 (the reported pair member) computed: C-N 1.725 A, -523 cm-1. Context: the first UMA
run failed `t5.dma_O13_ts_gate` because the face descriptor could not judge a terminal-O forming end
(`face_undetermined`, a product limitation since v0.7.0); slice 12 fixes it and Tier 5 was rerun.
On GFN2 all five TS nodes fail `all_templates_failed` (seed `max_steps` for O-13 and N-14', and
`forming_overlap` for N-14), so the GFN2 gate rows are `reported`, the gap `not_computable`.
- A. Accept the gated UMA result. **Recommended**.
- B. Ask for a different margin or more nodes.
- C. Hold.

**5. Tier 5, proline pair (report-only on both engines, decision 1 A).** The O-attack TS did not
converge on either engine, so the proline gap and span (beside the literature 2.5 and 22.2 kcal/mol)
are `not_computable` on both. GFN2 `TS_proline_O`: no reaction mode at the SI start (both
templates; the largest forming-stretch overlap, 0.593, is below 0.6), not "no O TS exists". UMA
`TS_proline_O`: no O-attack saddle from O-Anti-10 or O-Syn-11 (`no_reaction_mode`), the same outcome
as the earlier UMA run before slice 12. UMA `TS_proline_N` computed from N-Anti-12 (forming C-N
1.819 A, -423 cm-1); GFN2 `TS_proline_N` failed (`max_steps`). DFT diagnostic (B3LYP/6-31G(d)): the
SI O-Anti-10 is stationary, but its -61.7 cm-1 mode is not the C-O formation (forming-bond overlap
0.33); N-Anti-12 is a proper TS at -339 cm-1; the DFT gap is +3.35 (O-major) against UMA's earlier
-3.10.
- A. Accept as report-only. **Recommended**.
- B. Ask for more DFT.
- C. Hold.

**5b. Known issue (latent): the proline-enamine fragment does not embed with a 5-atom anchor
coordinate map.** In slice 12's offline replay of the stored UMA seed, `TS_proline_N` still raised
`EmbeddingFailedError`: the fragment embeds 10 of 10 with no map or at most 3 anchor atoms and 0 of
10 with the 5-atom map `[3, 4, 6, 7, 8]` in `_embed_fragment`. It did not affect this run: the full
Tier 5 UMA run embedded the node and computed it (`computed@N_Anti_12`); the issue could show on
another seed.
- A. Ship v0.9.0; fix the anchor map in the next release. **Recommended**.
- B. Hold v0.9.0 for a fix slice.

**6. Cycle wiring rows.** All five wiring rows (`wiring_tdi_is_enamine`, `wiring_tdts_is_O_Anti_10`,
`wiring_tof_span_positive`, `wiring_tof_sos_positive`, `wiring_dG_rxn_finite`) are `not_computable`
on both engines, because no O-attack TS converged (item 5); the cycle's refusal is
`missing_state:TS_proline_O` on UMA. The node that ended the cycle is `TS_proline_O` (failed,
`all_templates_failed`). No wiring row is a failure, and none passed.

**7. Topology-audit exclusions (with structures).** The species `gate` policy excluded **no member**
in Tiers 1-5: all 523 species audits (519 after-optimise, 4 after-push) are `kept` and intact. The
exclusions are TS samples the ensemble dropped, 16 over the ten runs (`missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/excluded-samples.json.txt`):
Tiers 3-4 each have one sample 5 of TS1a_n dropped (GFN2 `pre_relax_failed:CoreDisplacementError`,
UMA `ts_search_failed:no_reaction_mode`), and Tier 5 on UMA drops 12. Nine of the 16 have a stored
TS structure, in `missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/excluded-samples.xyz.txt` (one frame each, labelled run, node, template, sample,
reason; taken from this run's scratch store through the stored TS rows): `TS_dma_O` O_13 samples 2,
6, 8, 10 (`connectivity_changed`) and 4 (`gate_failed:active_core`), and `TS_proline_N` N_Anti_12
samples 3, 4, 7, 9 (`connectivity_changed`). The other seven failed before a structure exists
(search failures, `mode_lost`, a pre-relax failure). The 9 structured samples are the only 9 TS
audits whose topology changed.
- A. Accept the exclusions. **Recommended** once the structures look right.
- B. List the ones to re-include.
- C. Hold.

**8. Window source per TS-identity verdict.** The record does not carry the validator's window; it is
a function of the forming bond's elements, so each verdict's window was recomputed with the
validator's own `forming_window_for` over the 16 TS nodes with members (`missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/windows.json.txt`): C-C
bonds use the core default 1.90-2.90 A (24 bonds, Tiers 3-4 both engines), C-N uses the element-pair
window 1.55-2.55 A (3 bonds: `TS_dma_N`, `TS_dma_N14`, `TS_proline_N`), and C-O uses the same
element-pair window (1 bond: `TS_dma_O`). No template supplies a window (TJ chose a core default).
See item 2.

**9. Findings carried from earlier batches this run can answer.** The Tier 5 UMA result is now
consistent with the earlier batch's diagnosis: the `face_undetermined` failure was the terminal-end
face descriptor, fixed in slice 12 (the gated O-13 and N-14' gates now pass). The proline O-attack
saddle is still not found on UMA from the SI starts. Tier 4's
pruned run now starts from the relaxed exo graft (slice 10).
